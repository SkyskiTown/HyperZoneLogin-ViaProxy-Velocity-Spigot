// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.spigot;

import com.mojang.authlib.properties.Property;
import io.netty.buffer.ByteBuf;
import io.netty.channel.Channel;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.ChannelInboundHandlerAdapter;
import io.netty.channel.ChannelPipeline;
import io.netty.util.ReferenceCountUtil;
import io.netty.util.concurrent.ScheduledFuture;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.util.concurrent.TimeUnit;
import net.minecraft.network.Connection;
import net.minecraft.network.PacketDecoder;
import net.minecraft.network.protocol.login.ClientboundCustomQueryPacket;
import net.minecraft.network.protocol.login.ServerboundHelloPacket;
import net.minecraft.server.network.ServerLoginPacketListenerImpl;
import org.hzlvps.bridge.ForwardingFailure;
import org.hzlvps.bridge.VerifiedForwarding;
import org.hzlvps.bridge.ClientVersionMetadata;

/** Runs exclusively on the accepted child channel's event loop. No auth bypass on the server thread. */
final class ChannelAdmission {
    static final String RAW = "hzlvps_raw_login";
    static final String DECODED = "hzlvps_decoded_login";
    private final BackendListener owner;
    private final Channel channel;
    private final Connection connection;
    private final LoginGate gate;
    private final InetSocketAddress physicalPeer;
    private ServerboundHelloPacket heldHello;
    private ServerLoginPacketListenerImpl loginListener;
    private ChannelHandlerContext decodedContext;
    private ScheduledFuture<?> deadline;
    private long deadlineGeneration;
    private boolean closing;

    static void install(BackendListener owner, Channel child) {
        ChannelPipeline p = child.pipeline();
        if (!child.eventLoop().inEventLoop() || !owner.isActive() || p.get(RAW) != null || p.get(DECODED) != null
            || !(p.get("packet_handler") instanceof Connection connection)
            || !(p.get("decoder") instanceof PacketDecoder<?>)
            || !(child.remoteAddress() instanceof InetSocketAddress physical)
            || !owner.permits(physical)) {
            child.close(); return;
        }
        var handler = new ChannelAdmission(owner, child, connection, physical);
        p.addBefore("decoder", RAW, handler.new Raw());
        p.addBefore("packet_handler", DECODED, handler.new Decoded());
    }

    private ChannelAdmission(BackendListener owner, Channel channel, Connection connection, InetSocketAddress physical) {
        this.owner = owner; this.channel = channel; this.connection = connection; this.physicalPeer = physical;
        gate = new LoginGate(owner.config(), physical.getAddress(), System::nanoTime,owner.versionMetadata());
    }

    private boolean intact() {
        return !closing && owner.isActive() && channel.isActive() && owner.permits(physicalPeer)
            && physicalPeer.equals(channel.remoteAddress()) && channel.pipeline().get(RAW) != null
            && channel.pipeline().get(DECODED) != null && channel.pipeline().get("packet_handler") == connection
            && connection.channel == channel;
    }

    private final class Raw extends ChannelInboundHandlerAdapter {
        @Override public void channelRead(ChannelHandlerContext ctx, Object message) {
            boolean consumed = true;
            try {
                if (!intact()) { reject(); return; }
                if (gate.state() == LoginGate.State.RELEASED) {
                    consumed = false; ctx.fireChannelRead(message); return;
                }
                if (!(connection.getPacketListener() instanceof ServerLoginPacketListenerImpl listener)) {
                    if (gate.state() != LoginGate.State.NEW) { reject(); return; }
                    // Native handshake and status handling remain untouched.
                    consumed = false; ctx.fireChannelRead(message); return;
                }
                if (!(message instanceof ByteBuf frame)) { reject(); return; }
                if (gate.state() == LoginGate.State.NEW) {
                    if (LoginWire.packetId(frame) != LoginWire.HELLO_PACKET) { reject(); return; }
                    consumed = false; ctx.fireChannelRead(message); return;
                }
                if (listener != loginListener || gate.state() == LoginGate.State.CLOSED) { reject(); return; }
                LoginWire.Reply reply = LoginWire.reply(frame);
                LoginGate.Outcome outcome = gate.reply(reply.transaction(), reply.accepted(), reply.payload());
                if (outcome.next() != null) send(outcome.next());
                else if (outcome.verified() != null) release(outcome.verified(),outcome.clientVersion());
                else reject();
            } catch (ForwardingFailure | IOException | RuntimeException | LinkageError failure) {
                reject();
            } finally {
                if (consumed) ReferenceCountUtil.release(message);
            }
        }
        @Override public void channelInactive(ChannelHandlerContext ctx) {
            cleanup();
            ctx.fireChannelInactive();
        }
        @Override public void handlerRemoved(ChannelHandlerContext ctx) {
            if (channel.isActive() && !closing) reject();
        }
        @Override public void exceptionCaught(ChannelHandlerContext ctx, Throwable cause) { reject(); }
    }

    private final class Decoded extends ChannelInboundHandlerAdapter {
        @Override public void channelRead(ChannelHandlerContext ctx, Object message) {
            boolean consumed = true;
            try {
                if (!intact()) { reject(); return; }
                if (gate.state() == LoginGate.State.RELEASED
                    || (!(connection.getPacketListener() instanceof ServerLoginPacketListenerImpl)
                        && gate.state() == LoginGate.State.NEW)) {
                    consumed = false; ctx.fireChannelRead(message); return;
                }
                if (gate.state() != LoginGate.State.NEW
                    || !(message instanceof ServerboundHelloPacket hello)
                    || !(connection.getPacketListener() instanceof ServerLoginPacketListenerImpl listener)
                    || listener.connection != connection || connection.spoofedUUID != null
                    || connection.spoofedProfile != null || !physicalPeer.equals(connection.address)) {
                    reject(); return;
                }
                heldHello = hello; loginListener = listener; decodedContext = ctx;
                send(gate.begin(hello.name(), hello.profileId()));
            } catch (ForwardingFailure | IOException | RuntimeException | LinkageError failure) {
                reject();
            } finally {
                if (consumed) ReferenceCountUtil.release(message);
            }
        }
        @Override public void handlerRemoved(ChannelHandlerContext ctx) {
            if (channel.isActive() && !closing) reject();
        }
        @Override public void exceptionCaught(ChannelHandlerContext ctx, Throwable cause) { reject(); }
    }

    private void send(LoginGate.Query query) {
        if (!intact() || connection.getPacketListener() != loginListener) { reject(); return; }
        cancelDeadline();
        long generation = ++deadlineGeneration;
        deadline = channel.eventLoop().schedule(() -> {
            if (!closing && deadlineGeneration == generation) reject();
        }, LoginGate.TIMEOUT.toNanos(), TimeUnit.NANOSECONDS);
        channel.writeAndFlush(new ClientboundCustomQueryPacket(query.transaction(),
            new QueryPayload(query.channel(), query.payload()))).addListener(f -> {
                if (!f.isSuccess()) reject();
            });
    }

    private void release(VerifiedForwarding profile, ClientVersionMetadata.Info metadata) {
        if (!intact() || gate.state() != LoginGate.State.RELEASED || heldHello == null || decodedContext == null
            || connection.getPacketListener() != loginListener || loginListener.connection != connection
            || !heldHello.name().equals(profile.name()) || !heldHello.profileId().equals(profile.uuid())
            || connection.spoofedUUID != null || connection.spoofedProfile != null
            || !physicalPeer.equals(connection.address)) {
            reject(); return;
        }
        // Build all values before mutating connection state. Native offline login uses
        // these existing Spigot fields to construct the game profile; no game admission
        // state or native login event is overridden.
        var properties = profile.properties().stream()
            .map(p -> new Property(p.name(), p.value(), p.signature())).toArray(Property[]::new);
        var address = new InetSocketAddress(profile.address(), physicalPeer.getPort());
        ServerboundHelloPacket hello = heldHello;
        heldHello = null;
        cancelDeadline();
        connection.spoofedUUID = profile.uuid();
        connection.spoofedProfile = properties;
        connection.address = address; // forwarded client IP; physical proxy port is not the client port.
        if(owner.versionMetadata()&&metadata!=null) {
            channel.attr(VersionRegistry.DATA).set(new VersionRegistry.SessionValue(profile.uuid(),profile.name(),metadata));
        }
        decodedContext.fireChannelRead(hello);
    }

    private void cancelDeadline() {
        ++deadlineGeneration;
        if (deadline != null) { deadline.cancel(false); deadline = null; }
    }
    private void cleanup() {
        closing = true; cancelDeadline(); gate.close(); heldHello = null;
        channel.attr(VersionRegistry.DATA).set(null);
        decodedContext = null; loginListener = null;
    }
    private void reject() {
        cleanup();
        channel.close();
    }
}

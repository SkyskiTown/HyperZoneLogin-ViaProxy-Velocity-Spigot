// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.viaproxy;

import com.viaversion.viaversion.api.protocol.packet.State;
import io.netty.channel.Channel;
import io.netty.channel.ChannelFutureListener;
import net.raphimc.netminecraft.constants.ConnectionState;
import net.raphimc.netminecraft.constants.MCPipeline;
import net.raphimc.netminecraft.packet.Packet;
import net.raphimc.netminecraft.packet.impl.login.S2CLoginApplyOptionsPacket;
import net.raphimc.netminecraft.packet.impl.login.S2CLoginGameProfilePacket;
import net.raphimc.netminecraft.packet.impl.login.S2CLoginHelloPacket;
import net.raphimc.viaproxy.proxy.packethandler.PacketHandler;
import net.raphimc.viaproxy.proxy.session.ProxyConnection;

import java.util.List;
import java.util.function.BooleanSupplier;

/** One instance per explicitly enabled 779->778 loopback session, before upstream login handling. */
final class HopKeyHandler extends PacketHandler {
    private final Channel backend;
    private final BooleanSupplier scope;
    private final HopKeyBinding.Gate gate = new HopKeyBinding.Gate();

    HopKeyHandler(ProxyConnection connection, Channel backend, BooleanSupplier scope) {
        super(connection);
        this.backend = backend;
        this.scope = scope;
    }

    private boolean valid() {
        var c = proxyConnection;
        var uc = c.getUserConnection();
        if (!scope.getAsBoolean() || c.getChannel() != backend || !backend.isActive()
            || !backend.eventLoop().inEventLoop() || c.isClosed()
            || c.getC2pConnectionState() != ConnectionState.LOGIN || c.getP2sConnectionState() != ConnectionState.LOGIN
            || !HopKeyBinding.versions(c.getClientVersion(), c.getServerVersion())
            || uc == null || uc.getChannel() != backend) return false;
        var info = uc.getProtocolInfo();
        return info != null && info.getClientState() == State.LOGIN && info.getServerState() == State.LOGIN
            && HopKeyBinding.versions(info.protocolVersion(), info.serverProtocolVersion());
    }

    private boolean reject(String reason) {
        gate.fail();
        proxyConnection.setPendingEncryption(null);
        backend.close();
        var frontend = proxyConnection.getC2P();
        if (frontend != null) frontend.close();
        System.out.println("HZLVPS_KEY_BINDING rejected reason=" + reason);
        return false;
    }

    @Override
    public boolean handleP2S(Packet packet, List<ChannelFutureListener> listeners) {
        if (!(packet instanceof S2CLoginHelloPacket) && !(packet instanceof S2CLoginApplyOptionsPacket)
            && !(packet instanceof S2CLoginGameProfilePacket)) return true;

        try {
            if (!valid()) return reject("scope-or-state");
            var pending = proxyConnection.getPendingEncryption();
            var inbound = backend.attr(MCPipeline.INBOUND_ENCRYPTION_ATTRIBUTE_KEY).get();
            var outbound = backend.attr(MCPipeline.ENCRYPTION_ATTRIBUTE_KEY).get();

            if (packet instanceof S2CLoginHelloPacket challenge) {
                var hello = proxyConnection.getLoginHelloPacket();
                var profile = proxyConnection.getGameProfile();
                if (!gate.clean(pending, inbound, outbound) || hello == null || profile == null
                    || !HopKeyBinding.fixtureName(hello.name) || !hello.name.equals(profile.name())
                    || !LegacyHello.offlineId(hello.name).equals(profile.id())) return reject("challenge-policy");

                var exchange = HopKeyBinding.prepare(proxyConnection.getClientVersion(),
                    proxyConnection.getServerVersion(), hello.name, challenge);
                if (!gate.begin(exchange.encryption)) return reject("duplicate");
                proxyConnection.setPendingEncryption(exchange.encryption);
                backend.writeAndFlush(exchange.response).addListener((ChannelFutureListener) f -> {
                    if (!f.isSuccess()) reject("write-failure");
                });
                System.out.println("HZLVPS_KEY_BINDING sent frontend=779 backend=778");
                // Only this one upstream challenge is consumed. Builtin
                // options, native verification, login profile and config remain.
                return false;
            }
            if (packet instanceof S2CLoginApplyOptionsPacket options) {
                return gate.options(options.options, pending, inbound, outbound) || reject("options");
            }
            if (!gate.finish(pending, inbound, outbound)) return reject("encryption-not-activated");
            System.out.println("HZLVPS_KEY_BINDING encryption confirmed");
            return true;
        } catch (Exception error) {
            return reject("exception");
        }
    }
}

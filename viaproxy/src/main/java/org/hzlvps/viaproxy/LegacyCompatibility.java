// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.viaproxy;

import com.viaversion.viaversion.api.protocol.packet.State;
import io.netty.buffer.ByteBuf;
import io.netty.channel.Channel;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.ChannelOutboundHandlerAdapter;
import io.netty.channel.ChannelPromise;
import io.netty.util.ReferenceCountUtil;
import net.lenni0451.lambdaevents.EventHandler;
import net.raphimc.netminecraft.constants.ConnectionState;
import net.raphimc.viaproxy.ViaProxy;
import net.raphimc.viaproxy.plugins.ViaProxyPlugin;
import net.raphimc.viaproxy.plugins.events.Proxy2ServerChannelInitializeEvent;
import net.raphimc.viaproxy.plugins.events.types.ITyped;
import net.raphimc.viaproxy.protocoltranslator.viaproxy.ViaProxyConfig;
import net.raphimc.viaproxy.proxy.session.ProxyConnection;
import net.raphimc.viaproxy.proxy.packethandler.LoginPacketHandler;

import java.util.UUID;

/**
 * Experimental loopback-only ViaProxy extension. Never changes authentication,
 * backend forwarding, encryption flags, passwords, or official plugin code.
 */
public final class LegacyCompatibility extends ViaProxyPlugin {
    private static final String HANDLER = "hzlvps-legacy-hello";
    private volatile int port;
    private volatile boolean keyBinding;

    @Override public void onEnable() {
        // Explicit isolated fixture opt-in; no default or permissive fallback.
        String value = System.getProperty("hzlvps.legacy.fixtureTargetPort", "");
        if (!"3.5.1".equals(ViaProxy.VERSION) || !value.matches("[1-9][0-9]{0,4}")) {
            System.out.println("HZLVPS_LEGACY disabled"); return;
        }
        int candidate = Integer.parseInt(value);
        if (candidate < 1024 || candidate > 65535) {
            System.out.println("HZLVPS_LEGACY disabled"); return;
        }
        port = candidate;
        keyBinding = "true".equals(System.getProperty("hzlvps.keyBinding.fixtureOnly", ""));
        ViaProxy.EVENT_MANAGER.register(this);
        if (keyBinding) System.out.println("HZLVPS_KEY_BINDING enabled loopback fixture only");
        System.out.println("HZLVPS_LEGACY enabled loopback fixture only");
    }

    @Override public void onDisable() {
        keyBinding = false;
        port = 0;
        ViaProxy.EVENT_MANAGER.unregister(this);
    }

    private boolean scope(ProxyConnection c, Channel channel) {
        return c != null && LegacyHello.versions(c.getClientVersion(), c.getServerVersion())
            && commonScope(c, channel);
    }

    private boolean commonScope(ProxyConnection c, Channel channel) {
        int target = port;
        if (target == 0 || c == null) return false;
        ViaProxyConfig cfg = ViaProxy.getConfig();
        return cfg != null
            && !cfg.getFrontend().isOnlineMode()
            && !cfg.getFrontend().useHaProxy() && !cfg.getBackend().useHaProxy()
            && cfg.getFrontend().getWildcardDomainHandling() == ViaProxyConfig.WildcardDomainHandling.NONE
            && cfg.getBackend().getAuthMethod() == ViaProxyConfig.AuthMethod.NONE
            && cfg.getBackend().getProxy() == null && !cfg.getBackend().useBetaCraftAuth()
            && cfg.getProxy().getAccount() == null && !cfg.getProxy().shouldPassthroughBungeeCordPlayerInfo()
            && c.getUserOptions() != null && c.getUserOptions().account() == null
            && LegacyHello.configuredLocal(cfg.getFrontend().getBindAddress(), 0)
            && LegacyHello.configuredLocal(cfg.getBackend().getAddress(), target)
            && LegacyHello.configuredLocal(c.getServerAddress(), target)
            && LegacyHello.local(channel.remoteAddress(), target)
            && c.getC2P() != null && LegacyHello.local(c.getC2P().remoteAddress(), 0);
    }

    @EventHandler
    public void onBackendChannel(Proxy2ServerChannelInitializeEvent event) {
        if (port == 0 || event.getType() != ITyped.Type.POST || event.isCancelled()
            || event.isLegacyPassthrough()) return;
        Channel ch = event.getChannel();
        ProxyConnection c = ProxyConnection.fromChannel(ch);
        if (c == null) return;
        if (keyBinding && HopKeyBinding.versions(c.getClientVersion(), c.getServerVersion())) {
            // POST is before connection traffic. The official login handler has
            // already been populated by Client2ProxyHandler; preserve its order.
            var handlers = c.getPacketHandlers();
            int index = -1;
            for (int i = 0; i < handlers.size(); i++) {
                if (handlers.get(i).getClass() == LoginPacketHandler.class) {
                    if (index != -1) { event.setCancelled(true); ch.close(); return; }
                    index = i;
                }
                if (handlers.get(i) instanceof HopKeyHandler) {
                    event.setCancelled(true); ch.close(); return;
                }
            }
            if (index == -1) { event.setCancelled(true); ch.close(); return; }
            handlers.add(index, new HopKeyHandler(c, ch, () -> keyBinding && commonScope(c, ch)
                && LegacyHello.local(ch.localAddress(), 0)
                && LegacyHello.local(c.getC2P().localAddress(), 0)));
            return;
        }
        if (!LegacyHello.versions(c.getClientVersion(), c.getServerVersion())) return;
        // POST initialization can occur before connect(); remoteAddress is
        // validated when the outbound packet is actually written instead.
        if (ch.pipeline().get("via-codec") == null || ch.pipeline().get(HANDLER) != null) {
            event.setCancelled(true); ch.close(); return;
        }
        // Outbound order is reversed: this sees the translated raw packet,
        // after Via's codec, before compression/framing/encryption.
        ch.pipeline().addBefore("via-codec", HANDLER, new CorrectHello(c));
    }

    private final class CorrectHello extends ChannelOutboundHandlerAdapter {
        private final ProxyConnection connection;
        private boolean seen;
        CorrectHello(ProxyConnection connection) { this.connection = connection; }

        private void reject(ChannelHandlerContext ctx, Object msg, ChannelPromise promise) {
            ReferenceCountUtil.release(msg);
            promise.tryFailure(new IllegalArgumentException("invalid legacy login hello"));
            ctx.close();
            System.out.println("HZLVPS_LEGACY rejected invalid hello");
        }

        @Override public void write(ChannelHandlerContext ctx, Object msg, ChannelPromise promise) throws Exception {
            if (!(msg instanceof ByteBuf buf) || !scope(connection, ctx.channel())
                || connection.getP2sConnectionState() != ConnectionState.LOGIN
                || connection.getUserConnection() == null
                || connection.getUserConnection().getProtocolInfo().getServerState() != State.LOGIN
                || !buf.isReadable() || buf.getUnsignedByte(buf.readerIndex()) != 0) {
                ctx.write(msg, promise); return;
            }
            var hello = connection.getLoginHelloPacket();
            var profile = connection.getGameProfile();
            if (seen || hello == null || profile == null || !profile.name().equals(hello.name)) {
                reject(ctx, msg, promise); return;
            }
            seen = true;
            UUID existing = profile.id();
            var decision = LegacyHello.inspect(buf, hello.name, existing);
            if (decision == LegacyHello.Decision.MALFORMED) {
                reject(ctx, msg, promise); return;
            }
            if (decision != LegacyHello.Decision.NORMALIZE) {
                ctx.write(msg, promise); return;
            }
            ByteBuf corrected = LegacyHello.normalizedCopy(buf, hello.name, existing);
            ReferenceCountUtil.release(msg);
            System.out.println("HZLVPS_LEGACY normalized protocol=" + connection.getClientVersion().getOriginalVersion());
            ctx.write(corrected, promise);
        }
    }
}

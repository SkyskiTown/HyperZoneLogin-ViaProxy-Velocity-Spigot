// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.viaproxy;

import com.viaversion.viaversion.api.protocol.packet.State;
import com.viaversion.viaversion.api.protocol.version.ProtocolVersion;
import com.viaversion.viaversion.api.protocol.version.VersionType;
import io.netty.buffer.ByteBuf;
import io.netty.channel.Channel;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.ChannelOutboundHandlerAdapter;
import io.netty.channel.ChannelPromise;
import io.netty.util.ReferenceCountUtil;
import net.lenni0451.lambdaevents.EventHandler;
import net.raphimc.netminecraft.constants.ConnectionState;
import net.raphimc.netminecraft.constants.MCPipeline;
import net.raphimc.viaproxy.ViaProxy;
import net.raphimc.viaproxy.plugins.ViaProxyPlugin;
import net.raphimc.viaproxy.plugins.events.Proxy2ServerChannelInitializeEvent;
import net.raphimc.viaproxy.plugins.events.Client2ProxyChannelInitializeEvent;
import net.raphimc.viaproxy.plugins.events.types.ITyped;
import net.raphimc.viaproxy.protocoltranslator.viaproxy.ViaProxyConfig;
import net.raphimc.viaproxy.proxy.session.ProxyConnection;
import net.raphimc.viaproxy.proxy.packethandler.LoginPacketHandler;

import java.util.UUID;
import org.hzlvps.bridge.VersionMetadataKey;
import java.nio.file.Path;
import java.net.InetSocketAddress;

/**
 * Experimental loopback-only ViaProxy extension. Never changes authentication,
 * backend forwarding, encryption flags, passwords, or official plugin code.
 */
public final class LegacyCompatibility extends ViaProxyPlugin {
    private static final String HANDLER = "hzlvps-legacy-hello";
    private volatile int port;
    private volatile boolean keyBinding;
    private volatile boolean preNettyStatus;
    private volatile VersionMetadataKey versionKey;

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
        preNettyStatus = "true".equals(System.getProperty("hzlvps.preNetty164.statusFixtureOnly", ""));
        String versionPath=System.getProperty("hzlvps.versionMetadata.keyFile", "");
        if(!versionPath.isBlank()) {
            try {versionKey=VersionMetadataKey.load(Path.of(versionPath));System.out.println("HZLVPS_VERSION frontend enabled loopback fixture only");}
            catch(Exception refused){System.out.println("HZLVPS_VERSION frontend disabled invalid key");}
        }
        ViaProxy.EVENT_MANAGER.register(this);
        if (keyBinding) System.out.println("HZLVPS_KEY_BINDING enabled loopback fixture only");
        if (preNettyStatus) System.out.println("HZLVPS_164_STATUS requested loopback fixture only");
        System.out.println("HZLVPS_LEGACY enabled loopback fixture only");
    }

    @Override public void onDisable() {
        keyBinding = false;
        preNettyStatus = false;
        var key=versionKey;versionKey=null;if(key!=null)key.close();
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

    private boolean nativeVersion(ProtocolVersion version) {
        return version != null && version.isKnown() && !version.isSnapshot()
            && version.getVersionType() == VersionType.RELEASE
            && version.getOriginalVersion() == PreNetty164Status.NATIVE_PROTOCOL;
    }

    private boolean preNettyConfig(ViaProxyConfig cfg) {
        int target=port;
        // Scope is narrower than the existing general legacy hello correction.
        // No passthrough, auth/forwarding changes, custom MOTD, or remote route.
        return preNettyStatus && target!=0 && cfg!=null
            && !cfg.getFrontend().isOnlineMode()
            && !cfg.getFrontend().useHaProxy() && !cfg.getBackend().useHaProxy()
            && cfg.getFrontend().getWildcardDomainHandling()==ViaProxyConfig.WildcardDomainHandling.NONE
            && !cfg.getProxy().shouldAllowLegacyClientPassthrough()
            && cfg.getBackend().getAuthMethod()==ViaProxyConfig.AuthMethod.NONE
            && cfg.getBackend().getProxy()==null && !cfg.getBackend().useBetaCraftAuth()
            && cfg.getProxy().getAccount()==null && !cfg.getProxy().shouldPassthroughBungeeCordPlayerInfo()
            && cfg.getFrontend().getMotd().getDescription().isBlank()
            && cfg.getFrontend().getMotd().getFaviconPath().isBlank()
            && LegacyHello.configuredLocal(cfg.getFrontend().getBindAddress(),0)
            && LegacyHello.configuredLocal(cfg.getBackend().getAddress(),target)
            && nativeVersion(cfg.getBackend().getVersion());
    }

    private boolean preNettyFront(Channel ch) {
        ViaProxyConfig cfg=ViaProxy.getConfig();
        return preNettyConfig(cfg) && ch.isActive()
            && LegacyHello.local(ch.remoteAddress(),0)
            && LegacyHello.local(ch.localAddress(),((InetSocketAddress)cfg.getFrontend().getBindAddress()).getPort())
            && ch.attr(MCPipeline.ENCRYPTION_ATTRIBUTE_KEY).get()==null
            && Integer.valueOf(-1).equals(ch.attr(MCPipeline.COMPRESSION_THRESHOLD_ATTRIBUTE_KEY).get());
    }

    private boolean nativeStatusScope(ProxyConnection c,Channel backend) {
        return c!=null && backend!=null && c.getChannel()==backend
            && c.getC2P()!=null && preNettyFront(c.getC2P()) && commonScope(c,backend)
            && backend.isActive() && LegacyHello.local(backend.localAddress(),0)
            && nativeVersion(c.getClientVersion()) && nativeVersion(c.getServerVersion())
            && c.getC2pConnectionState()==ConnectionState.STATUS
            && c.getP2sConnectionState()==ConnectionState.STATUS
            && c.getGameProfile()==null && c.getLoginHelloPacket()==null;
    }

    @EventHandler
    public void onFrontendChannel(Client2ProxyChannelInitializeEvent event) {
        ViaProxyConfig cfg=ViaProxy.getConfig();
        if(event.getType()!=ITyped.Type.POST || event.isCancelled() || event.isLegacyPassthrough()
                || !preNettyConfig(cfg)) return;
        Channel ch=event.getChannel();
        var pipe=ch.pipeline();
        if(pipe.get("encryption")==null || pipe.get("sizer")==null || pipe.get("packet-codec")==null
                || pipe.get("handler")==null || pipe.get(PreNetty164Status.RAW)!=null
                || pipe.get(PreNetty164Status.RESPONSE)!=null || ch.attr(PreNetty164Status.SESSION).get()!=null) {
            event.setCancelled(true);ch.close();return;
        }
        int frontend=((InetSocketAddress)cfg.getFrontend().getBindAddress()).getPort();
        var session=new PreNetty164Status.Session(ch,frontend,()->preNettyFront(ch));
        ch.attr(PreNetty164Status.SESSION).set(session);
        pipe.addBefore("encryption",PreNetty164Status.RAW,new PreNetty164Status.Front(session));
        pipe.addBefore("handler",PreNetty164Status.RESPONSE,new PreNetty164Status.Response(session,()->{
            ProxyConnection c=ProxyConnection.fromChannel(ch);
            return c!=null && nativeStatusScope(c,c.getChannel());
        }));
    }

    @EventHandler
    public void onBackendChannel(Proxy2ServerChannelInitializeEvent event) {
        if (port == 0 || event.getType() != ITyped.Type.POST || event.isCancelled()
            || event.isLegacyPassthrough()) return;
        Channel ch = event.getChannel();
        ProxyConnection c = ProxyConnection.fromChannel(ch);
        if (c == null) return;
        var session=!preNettyStatus || c.getC2P()==null?null:c.getC2P().attr(PreNetty164Status.SESSION).get();
        if (session!=null && session.waiting()) {
            if (!preNettyConfig(ViaProxy.getConfig()) || ch.pipeline().get("packet-codec")==null
                || ch.pipeline().get("handler")==null || ch.pipeline().get(PreNetty164Status.BACKEND)!=null) {
                session.reject("backend-pipeline");event.setCancelled(true);ch.close();return;
            }
            ch.pipeline().addBefore("handler",PreNetty164Status.BACKEND,
                    new PreNetty164Status.Backend(session,()->nativeStatusScope(c,ch)));
            return;
        }
        var metadataKey=versionKey;
        if(metadataKey!=null && nativeVersion(c.getServerVersion()) && ch.pipeline().get("via-codec")!=null
                && ch.pipeline().get(VersionQueryHandler.NAME)==null) {
            ch.pipeline().addBefore("via-codec",VersionQueryHandler.NAME,new VersionQueryHandler(c,metadataKey,
                    ()->versionKey==metadataKey && commonScope(c,ch) && LegacyHello.local(ch.localAddress(),0)
                    && LegacyHello.local(c.getC2P().localAddress(),0)));
        }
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

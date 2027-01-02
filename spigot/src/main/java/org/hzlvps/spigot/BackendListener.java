// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.spigot;

import io.netty.channel.Channel;
import io.netty.channel.ChannelFuture;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.ChannelInboundHandlerAdapter;
import io.netty.util.ReferenceCountUtil;
import java.io.IOException;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.server.network.ServerConnectionListener;

/** Install on the actual bound server acceptor while its auto-read is still disabled. */
final class BackendListener implements AutoCloseable {
    private static final String PARENT = "hzlvps_accept_guard";
    private static final String INSTALL = "hzlvps_install_child";
    private final ServerConnectionListener server;
    private final BackendConfig config;
    private final boolean versionMetadata;
    private final List<Channel> parents = new ArrayList<>();
    private final Set<Channel> children = ConcurrentHashMap.newKeySet();
    private volatile boolean active;

    BackendListener(ServerConnectionListener server, BackendConfig config) {
        this(server,config,false);
    }
    BackendListener(ServerConnectionListener server,BackendConfig config,boolean versionMetadata){
        this.server=server;this.config=config;this.versionMetadata=versionMetadata;
    }
    BackendConfig config() { return config; }
    boolean versionMetadata(){return versionMetadata;}
    boolean isActive() { return active; }
    boolean permits(InetSocketAddress peer) { return peer != null && !peer.isUnresolved() && config.permits(peer.getAddress()); }

    void install() throws ReflectiveOperationException, IOException {
        Field field = ServerConnectionListener.class.getDeclaredField("channels");
        field.setAccessible(true);
        Object value = field.get(server);
        if (!(value instanceof List<?> channels)) throw new IOException("Listener list incompatible");
        List<?> snapshot;
        synchronized (channels) { snapshot = List.copyOf(channels); }
        // Initial same-host deployment strategy: one explicit loopback listener,
        // no wildcard/memory/public listener and no already active acceptor.
        if (snapshot.size() != 1 || !(snapshot.getFirst() instanceof ChannelFuture cf)) throw new IOException("Expected one TCP listener");
        Channel parent = cf.channel();
        parents.add(parent);
        if (!parent.isActive() || parent.config().isAutoRead()
            || !(parent.localAddress() instanceof InetSocketAddress address)
            || address.isUnresolved() || !address.getAddress().isLoopbackAddress()) throw new IOException("Unsafe listener");
        var install = parent.eventLoop().submit(() -> {
            if (parent.config().isAutoRead() || parent.pipeline().get(PARENT) != null) throw new IllegalStateException("Listener no longer safe");
            parent.pipeline().addFirst(PARENT, new Acceptor());
        });
        install.syncUninterruptibly();
        if (parent.pipeline().get(PARENT) == null || parent.config().isAutoRead()) throw new IOException("Guard not installed before accept");
        active = true;
    }

    private final class Acceptor extends ChannelInboundHandlerAdapter {
        @Override public void channelRead(ChannelHandlerContext ctx, Object message) {
            if (!(message instanceof Channel child)) {
                ReferenceCountUtil.release(message); ctx.close(); return;
            }
            if (!active || !(child.remoteAddress() instanceof InetSocketAddress peer) || !permits(peer)) {
                child.unsafe().closeForcibly(); return;
            }
            try {
                children.add(child);
                child.closeFuture().addListener(f -> children.remove(child));
                child.pipeline().addFirst(INSTALL, new ChannelInboundHandlerAdapter() {
                    @Override public void channelRegistered(ChannelHandlerContext registered) {
                        // The upstream child's initializer completes during registration,
                        // before active/read events. Install both guards before first read.
                        registered.fireChannelRegistered();
                        try {
                            ChannelAdmission.install(BackendListener.this, child);
                            if (child.pipeline().get(ChannelAdmission.RAW) == null
                                || child.pipeline().get(ChannelAdmission.DECODED) == null) child.close();
                        } catch (RuntimeException | LinkageError refused) { child.close(); }
                        finally {
                            if (child.pipeline().context(this) != null) child.pipeline().remove(this);
                        }
                    }
                });
                if (!active) { children.remove(child); child.unsafe().closeForcibly(); return; }
                ctx.fireChannelRead(child);
            } catch (RuntimeException | LinkageError failure) {
                children.remove(child); child.unsafe().closeForcibly();
            }
        }
        @Override public void handlerRemoved(ChannelHandlerContext ctx) {
            // A removed parent guard may not leave an unguarded accepting backend.
            active = false; ctx.close();
            for (Channel child : children) child.close();
        }
        @Override public void exceptionCaught(ChannelHandlerContext ctx, Throwable cause) {
            active = false; ctx.close();
            for (Channel child : children) child.close();
        }
    }

    @Override public void close() {
        active = false;
        for (Channel c : parents) c.close();
        for (Channel c : children) { if (c.isRegistered()) c.close(); else c.unsafe().closeForcibly(); }
        config.close();
    }
}

// SPDX-License-Identifier: AGPL-3.0-or-later
package org.hzlvps.velocity;

import com.velocitypowered.proxy.connection.MinecraftConnection;
import com.velocitypowered.proxy.protocol.netty.MinecraftDecoder;
import com.velocitypowered.proxy.protocol.netty.MinecraftEncoder;
import io.netty.channel.Channel;
import io.netty.channel.ChannelHandlerContext;
import java.io.IOException;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.concurrent.CompletableFuture;
import org.slf4j.Logger;

/** Activation is explicitly test-only, never implicit on an existing deployment. */
final class IsolatedPhaseCompatibility {
    private static final String NAME = "hzlvps-phase-chat-barrier";
    private static final String OUTPRE = "icu.h2l.login.vServer.outpre.handler.bridge.OutPreClientBridgeSessionHandler";
    private static final byte[] OPT_IN = "isolated-loopback-only\n".getBytes(StandardCharsets.US_ASCII);

    static boolean enabled(Path directory) throws IOException {
        Path path = directory.resolve("phase-compatibility.conf");
        if (!Files.exists(path, LinkOption.NOFOLLOW_LINKS)) return false;
        if (!Files.isRegularFile(path, LinkOption.NOFOLLOW_LINKS) || Files.size(path) != OPT_IN.length)
            throw new IOException("invalid isolated phase opt-in");
        try (var in = Files.newInputStream(path, LinkOption.NOFOLLOW_LINKS)) {
            if (!Arrays.equals(in.readNBytes(OPT_IN.length + 1), OPT_IN))
                throw new IOException("invalid isolated phase opt-in");
        }
        return true;
    }

    private static boolean loopback(java.net.SocketAddress addr) {
        return addr instanceof InetSocketAddress inet && inet.getAddress() != null && inet.getAddress().isLoopbackAddress();
    }

    static CompletableFuture<Void> install(Channel channel, Logger logger) {
        CompletableFuture<Void> done = new CompletableFuture<>();
        Runnable task = () -> {
            try {
                // Use the actual local/peer socket addresses, not forwarding claims.
                if (!channel.isActive() || !loopback(channel.localAddress()) || !loopback(channel.remoteAddress())) {
                    done.complete(null);
                    return;
                }
                var pipeline = channel.pipeline();
                MinecraftConnection conn = pipeline.get(MinecraftConnection.class);
                if (conn == null) throw new IllegalStateException("missing connection handler");
                if (conn.getProtocolVersion().getProtocol() != 778) {
                    done.complete(null);
                    return;
                }
                if (pipeline.get(NAME) instanceof PhaseChatBarrier) {
                    done.complete(null);
                    return;
                }
                if (pipeline.get(NAME) != null) throw new IllegalStateException("phase handler collision");
                ChannelHandlerContext target = pipeline.context(conn);
                ChannelHandlerContext encoder = pipeline.context(MinecraftEncoder.class);
                ChannelHandlerContext decoder = pipeline.context(MinecraftDecoder.class);
                var names = pipeline.names();
                if (target == null || encoder == null || decoder == null ||
                    names.indexOf(encoder.name()) >= names.indexOf(target.name()) ||
                    names.indexOf(decoder.name()) >= names.indexOf(target.name()))
                    throw new IllegalStateException("unexpected pinned pipeline layout");
                pipeline.addBefore(target.name(), NAME, new PhaseChatBarrier(conn::getState,
                    () -> conn.getActiveSessionHandler() != null &&
                        OUTPRE.equals(conn.getActiveSessionHandler().getClass().getName()),
                    marker -> logger.info("HZLVPS_PHASE {}", marker)));
                logger.info("HZLVPS_PHASE armed");
                done.complete(null);
            } catch (RuntimeException | LinkageError error) {
                logger.warn("HZLVPS_PHASE failed reason=install");
                channel.close();
                done.completeExceptionally(new IllegalStateException("phase barrier install failed"));
            }
        };
        if (channel.eventLoop().inEventLoop()) task.run();
        else {
            try {channel.eventLoop().execute(task);}
            catch (RuntimeException error) {
                channel.close();
                done.completeExceptionally(new IllegalStateException("phase barrier scheduling failed"));
            }
        }
        return done;
    }

    private IsolatedPhaseCompatibility() {}
}

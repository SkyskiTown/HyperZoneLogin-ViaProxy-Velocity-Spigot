// SPDX-License-Identifier: AGPL-3.0-or-later
package org.hzlvps.velocity;

import com.velocitypowered.proxy.protocol.StateRegistry;
import com.velocitypowered.proxy.protocol.packet.chat.SystemChatPacket;
import com.velocitypowered.proxy.protocol.packet.config.FinishedUpdatePacket;
import com.velocitypowered.proxy.protocol.packet.config.StartUpdatePacket;
import io.netty.channel.ChannelDuplexHandler;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.ChannelPromise;
import io.netty.util.ReferenceCountUtil;
import java.nio.channels.ClosedChannelException;
import java.util.ArrayDeque;
import java.util.Objects;
import java.util.concurrent.ScheduledFuture;
import java.util.concurrent.TimeUnit;
import java.util.function.BooleanSupplier;
import java.util.function.Consumer;
import java.util.function.LongSupplier;
import java.util.function.Supplier;

/** Only an experimental native outpre release-to-config chat-order barrier.
 * Never changes any connection state, auth, packet ID, identity or payload. */
final class PhaseChatBarrier extends ChannelDuplexHandler {
    static final int MAX_PENDING = 32;
    static final long TIMEOUT_MS = 15000;
    private enum Phase { IDLE, WAIT_START, WAIT_CONFIG, WAIT_PLAY, CLOSED }
    private record Held(Object message, ChannelPromise promise) {}
    private final Supplier<StateRegistry> state;
    private final BooleanSupplier outpreRelease;
    private final Consumer<String> marker;
    private final LongSupplier clock;
    private final ArrayDeque<Held> pending = new ArrayDeque<>();
    private Phase phase = Phase.IDLE;
    private boolean firstAck, finalAck;
    private long deadline;
    private ScheduledFuture<?> poll;

    PhaseChatBarrier(Supplier<StateRegistry> state, BooleanSupplier outpreRelease,
                     Consumer<String> marker) {
        this(state, outpreRelease, marker, System::nanoTime);
    }

    PhaseChatBarrier(Supplier<StateRegistry> state, BooleanSupplier outpreRelease,
                     Consumer<String> marker, LongSupplier clock) {
        this.state = Objects.requireNonNull(state);
        this.outpreRelease = Objects.requireNonNull(outpreRelease);
        this.marker = Objects.requireNonNull(marker);
        this.clock = Objects.requireNonNull(clock);
    }

    private boolean holding() {return phase == Phase.WAIT_START || phase == Phase.WAIT_CONFIG || phase == Phase.WAIT_PLAY;}

    @Override
    public void write(ChannelHandlerContext ctx, Object message, ChannelPromise promise) {
        if (phase == Phase.CLOSED) {
            ReferenceCountUtil.safeRelease(message);
            promise.tryFailure(new ClosedChannelException());
            return;
        }
        advance(ctx);
        if (phase == Phase.CLOSED) {
            ReferenceCountUtil.safeRelease(message);
            promise.tryFailure(new ClosedChannelException());
            return;
        }
        if (message instanceof StartUpdatePacket && holding() && phase != Phase.WAIT_START) {
            ReferenceCountUtil.safeRelease(message);
            promise.tryFailure(new IllegalStateException("duplicate configuration transition"));
            fail(ctx, "duplicate-transition");
            return;
        }
        if (phase == Phase.WAIT_START && message instanceof StartUpdatePacket
            && (state.get() != StateRegistry.PLAY || !outpreRelease.getAsBoolean())) {
            ReferenceCountUtil.safeRelease(message);
            promise.tryFailure(new IllegalStateException("early receipt without matching transition"));
            fail(ctx, "early-transition-mismatch");
            return;
        }
        if (message instanceof StartUpdatePacket && state.get() == StateRegistry.PLAY && outpreRelease.getAsBoolean()) {
            boolean early = phase == Phase.WAIT_START;
            phase = Phase.WAIT_CONFIG;
            firstAck = finalAck = false;
            if (!early) deadline = clock.getAsLong() + TimeUnit.MILLISECONDS.toNanos(TIMEOUT_MS);
            marker.accept("start");
            // Same trusted original StartUpdate, no state changes or synthetic ACK.
            if (!promise.isVoid()) promise.addListener(f -> {
                if (!f.isSuccess() && holding()) fail(ctx, "start-write-failed");
            });
            ctx.write(message, promise);
            if (holding() && poll == null) poll = ctx.executor().scheduleAtFixedRate(() -> advance(ctx), 25, 25, TimeUnit.MILLISECONDS);
            return;
        }
        // The original login command can send its already authenticated receipt
        // while the original outpre release task is still queued. Observe only
        // that exact receipt in the pinned waiting handler and initial PLAY.
        // No receipt can cause a state change or release; original Start and both
        // real acknowledgements remain mandatory. The total bound begins here.
        if (phase == Phase.IDLE && state.get() == StateRegistry.PLAY && outpreRelease.getAsBoolean()
            && message instanceof SystemChatPacket chat && ExactLoginReceipt.matches(chat)) {
            phase = Phase.WAIT_START;
            deadline = clock.getAsLong() + TimeUnit.MILLISECONDS.toNanos(TIMEOUT_MS);
            marker.accept("early-held");
            poll = ctx.executor().scheduleAtFixedRate(() -> advance(ctx), 25, 25, TimeUnit.MILLISECONDS);
        }
        if (holding() && message instanceof SystemChatPacket) {
            if (pending.size() >= MAX_PENDING) {
                ReferenceCountUtil.safeRelease(message);
                promise.tryFailure(new IllegalStateException("phase chat queue limit"));
                fail(ctx, "queue-limit");
                return;
            }
            pending.addLast(new Held(message, promise));
            marker.accept("held");
            return;
        }
        // Unrelated packets, including opaque buffers, are never reclassified.
        ctx.write(message, promise);
    }

    @Override
    public void channelRead(ChannelHandlerContext ctx, Object message) {
        // Observation only: pass the exact original packet on to HZL/Velocity,
        // never consume it or cause a state transition. Release only once the
        // actual handler has effected the appropriate server-side state.
        if (message instanceof FinishedUpdatePacket) {
            if (phase == Phase.WAIT_CONFIG && state.get() == StateRegistry.PLAY) firstAck = true;
            else if (phase == Phase.WAIT_PLAY && state.get() == StateRegistry.CONFIG) finalAck = true;
        }
        ctx.fireChannelRead(message);
        advance(ctx);
    }

    private void advance(ChannelHandlerContext ctx) {
        if (!holding()) return;
        if (!ctx.channel().isActive()) {
            terminate(ctx, "inactive");
            return;
        }
        if (clock.getAsLong() - deadline >= 0) {
            fail(ctx, "timeout");
            return;
        }
        StateRegistry current = state.get();
        if (phase == Phase.WAIT_CONFIG && firstAck && current == StateRegistry.CONFIG) phase = Phase.WAIT_PLAY;
        if (phase != Phase.WAIT_PLAY || !finalAck || current != StateRegistry.PLAY) return;
        phase = Phase.IDLE;
        cancelPoll();
        int released = 0;
        while (!pending.isEmpty()) {
            Held held = pending.removeFirst();
            if (held.promise().isCancelled()) {
                ReferenceCountUtil.safeRelease(held.message());
                continue;
            }
            ctx.write(held.message(), held.promise());
            ++released;
        }
        if (released > 0) ctx.flush();
        marker.accept("released count=" + released);
    }

    private void cancelPoll() {
        if (poll != null) {
            poll.cancel(false);
            poll = null;
        }
    }

    private void terminate(ChannelHandlerContext ctx, String reason) {
        boolean active = holding();
        phase = Phase.CLOSED;
        cancelPoll();
        while (!pending.isEmpty()) {
            Held held = pending.removeFirst();
            ReferenceCountUtil.safeRelease(held.message());
            held.promise().tryFailure(new ClosedChannelException());
        }
        if (active) marker.accept("failed reason=" + reason);
    }

    private void fail(ChannelHandlerContext ctx, String reason) {
        terminate(ctx, reason);
        ctx.close();
    }

    @Override
    public void channelInactive(ChannelHandlerContext ctx) {
        terminate(ctx, "inactive");
        ctx.fireChannelInactive();
    }

    @Override
    public void handlerRemoved(ChannelHandlerContext ctx) {
        boolean active = holding();
        terminate(ctx, "removed");
        if (active && ctx.channel().isActive()) ctx.close();
    }
}

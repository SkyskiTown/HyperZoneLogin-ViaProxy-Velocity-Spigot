// SPDX-License-Identifier: AGPL-3.0-or-later
package org.hzlvps.velocity;

import com.velocitypowered.proxy.protocol.StateRegistry;
import com.velocitypowered.api.network.ProtocolVersion;
import com.velocitypowered.proxy.protocol.packet.chat.ChatType;
import com.velocitypowered.proxy.protocol.packet.chat.ComponentHolder;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.event.HoverEvent;
import com.velocitypowered.proxy.protocol.packet.chat.SystemChatPacket;
import com.velocitypowered.proxy.protocol.packet.config.FinishedUpdatePacket;
import com.velocitypowered.proxy.protocol.packet.config.StartUpdatePacket;
import io.netty.buffer.Unpooled;
import io.netty.channel.ChannelInboundHandlerAdapter;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.ChannelPromise;
import io.netty.channel.embedded.EmbeddedChannel;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.atomic.AtomicReference;

public final class PhaseChatBarrierTest {
    private static int passed, failed;
    @FunctionalInterface interface Test {void run() throws Exception;}
    private static void check(boolean yes) {if (!yes) throw new AssertionError("phase invariant");}
    private static void test(String label, Test t) {
        try {t.run(); ++passed; System.out.println("PASS " + label);}
        catch (Throwable failure) {++failed; System.out.println("FAIL " + label + " " + failure.getClass().getSimpleName());failure.printStackTrace(System.out);}
    }
    private static final class Fixture implements AutoCloseable {
        final AtomicReference<StateRegistry> state = new AtomicReference<>(StateRegistry.PLAY);
        final AtomicBoolean target = new AtomicBoolean(true);
        final AtomicBoolean handleAck = new AtomicBoolean(true);
        final AtomicLong time = new AtomicLong(0);
        final List<String> marks = new ArrayList<>();
        final PhaseChatBarrier gate = new PhaseChatBarrier(state::get, target::get, marks::add, time::get);
        final EmbeddedChannel channel = new EmbeddedChannel(gate, new ChannelInboundHandlerAdapter() {
            @Override public void channelRead(ChannelHandlerContext ctx,Object msg) {
                if (msg instanceof FinishedUpdatePacket && handleAck.get()) {
                    if (state.get() == StateRegistry.PLAY) state.set(StateRegistry.CONFIG);
                    else if (state.get() == StateRegistry.CONFIG) state.set(StateRegistry.PLAY);
                }
                ctx.fireChannelRead(msg);
            }
        });
        ChannelPromise write(Object packet) {
            ChannelPromise p = channel.newPromise();
            channel.pipeline().writeAndFlush(packet,p);
            channel.runPendingTasks();
            return p;
        }
        void start() {
            ChannelPromise p = write(StartUpdatePacket.INSTANCE);
            check(p.isSuccess() && channel.readOutbound() == StartUpdatePacket.INSTANCE && marks.contains("start"));
        }
        void ack() {
            channel.writeInbound(FinishedUpdatePacket.INSTANCE);
            check(channel.readInbound() == FinishedUpdatePacket.INSTANCE);
        }
        @Override public void close() {channel.finishAndReleaseAll();}
    }

    private static SystemChatPacket chat(Component component, ChatType type) {
        return new SystemChatPacket(new ComponentHolder(ProtocolVersion.MINECRAFT_26_4, component), type);
    }
    private static SystemChatPacket login() {return chat(Component.text("[HyperZoneLogin] ")
        .append(Component.text("已成功登录！")), ChatType.SYSTEM);}

    public static void main(String[] args) throws Exception {
        test("PHASE-001 absent opt-in disabled", () -> {
            check(!IsolatedPhaseCompatibility.enabled(Files.createDirectory(Path.of(args[0]).resolve("phase-absent"))));
        });
        test("PHASE-002 opt-in exact format", () -> {
            Path p=Files.createDirectory(Path.of(args[0]).resolve("phase-opt"));
            Files.writeString(p.resolve("phase-compatibility.conf"),"isolated-loopback-only\n");
            check(IsolatedPhaseCompatibility.enabled(p));
            Files.writeString(p.resolve("phase-compatibility.conf"),"invalid\n");
            try {IsolatedPhaseCompatibility.enabled(p);throw new AssertionError("invalid opt-in accepted");}
            catch (java.io.IOException expected) { }
        });
        test("PHASE-003 normal chat passes without transition", () -> {
            try (Fixture f=new Fixture()) {
                Object chat=new SystemChatPacket();check(f.write(chat).isSuccess() && f.channel.readOutbound()==chat && f.marks.isEmpty());
            }
        });
        test("PHASE-004 non-outpre start unchanged", () -> {
            try (Fixture f=new Fixture()) {
                f.target.set(false);
                check(f.write(StartUpdatePacket.INSTANCE).isSuccess() && f.channel.readOutbound()==StartUpdatePacket.INSTANCE);
                Object chat=new SystemChatPacket();check(f.write(chat).isSuccess() && f.channel.readOutbound()==chat && f.marks.isEmpty());
            }
        });
        test("PHASE-005 pre-ACK and config chat ordered after actual final ACK", () -> {
            try (Fixture f=new Fixture()) {
                f.start();
                Object a=new SystemChatPacket(), b=new SystemChatPacket();
                ChannelPromise first=f.write(a);check(!first.isDone() && f.channel.readOutbound()==null);
                f.ack();check(f.state.get()==StateRegistry.CONFIG && !first.isDone() && f.channel.readOutbound()==null);
                ChannelPromise second=f.write(b);check(!second.isDone() && f.channel.readOutbound()==null);
                // A legitimate config finish packet is not blocked by the chat queue.
                check(f.write(FinishedUpdatePacket.INSTANCE).isSuccess() && f.channel.readOutbound()==FinishedUpdatePacket.INSTANCE);
                f.ack();check(f.state.get()==StateRegistry.PLAY);
                check(f.channel.readOutbound()==a && f.channel.readOutbound()==b && f.channel.readOutbound()==null);
                check(first.isSuccess() && second.isSuccess() && f.marks.contains("released count=2"));
            }
        });
        test("PHASE-006 fake state change without real ACK never releases", () -> {
            try (Fixture f=new Fixture()) {
                f.start();ChannelPromise p=f.write(new SystemChatPacket());
                f.state.set(StateRegistry.CONFIG);
                f.state.set(StateRegistry.PLAY);
                // Nonchat pass-through without accepting a fabricated transition.
                var buf=Unpooled.buffer(1).writeByte(7);
                check(f.write(buf).isSuccess() && f.channel.readOutbound()==buf);
                buf.release();
                check(!p.isDone() && !f.marks.contains("released count=1"));
            }
        });
        test("PHASE-007 rejected ACK cannot release", () -> {
            try (Fixture f=new Fixture()) {
                f.start();ChannelPromise p=f.write(new SystemChatPacket());f.handleAck.set(false);f.ack();
                check(f.state.get()==StateRegistry.PLAY && !p.isDone() && f.channel.readOutbound()==null);
            }
        });
        test("PHASE-008 disconnect fails outstanding promise", () -> {
            try (Fixture f=new Fixture()) {
                f.start();ChannelPromise p=f.write(new SystemChatPacket());f.channel.close();f.channel.runPendingTasks();
                check(p.isDone() && !p.isSuccess() && f.marks.contains("failed reason=inactive"));
            }
        });
        test("PHASE-009 queue bound closes and fails every message", () -> {
            try (Fixture f=new Fixture()) {
                f.start();List<ChannelPromise> promises=new ArrayList<>();
                for (int i=0;i<=PhaseChatBarrier.MAX_PENDING;i++) promises.add(f.write(new SystemChatPacket()));
                check(!f.channel.isActive() && f.marks.contains("failed reason=queue-limit"));
                check(promises.stream().allMatch(p->p.isDone()&&!p.isSuccess()));
            }
        });
        test("PHASE-010 timeout fails closed", () -> {
            try (Fixture f=new Fixture()) {
                f.start();ChannelPromise p=f.write(new SystemChatPacket());
                f.time.set(TimeUnit.MILLISECONDS.toNanos(PhaseChatBarrier.TIMEOUT_MS));
                ChannelPromise q=f.write(new SystemChatPacket());
                check(!f.channel.isActive() && p.isDone() && !p.isSuccess() && q.isDone()&&!q.isSuccess());
                check(f.marks.contains("failed reason=timeout"));
            }
        });
        test("PHASE-011 duplicate start fails closed", () -> {
            try (Fixture f=new Fixture()) {
                f.start();ChannelPromise p=f.write(new SystemChatPacket());ChannelPromise dup=f.write(StartUpdatePacket.INSTANCE);
                check(!f.channel.isActive() && !p.isSuccess() && dup.isDone() && !dup.isSuccess() && f.marks.contains("failed reason=duplicate-transition"));
            }
        });
        test("PHASE-012 handler removal during transition closes", () -> {
            try (Fixture f=new Fixture()) {
                f.start();ChannelPromise p=f.write(new SystemChatPacket());f.channel.pipeline().remove(f.gate);
                check(!f.channel.isActive() && p.isDone() && !p.isSuccess() && f.marks.contains("failed reason=removed"));
            }
        });
        test("PHASE-013 exact visible bilingual receipts only", () -> {
            check(ExactLoginReceipt.matches(login()));
            check(ExactLoginReceipt.matches(chat(Component.text("[HyperZoneLogin] Login successful!"), ChatType.SYSTEM)));
            check(!ExactLoginReceipt.matches(chat(Component.text("[HyperZoneLogin] Login successful!"), ChatType.GAME_INFO)));
            check(!ExactLoginReceipt.matches(chat(Component.text("ordinary").hoverEvent(HoverEvent.showText(Component.text("[HyperZoneLogin] Login successful!"))), ChatType.SYSTEM)));
            check(!ExactLoginReceipt.matches(chat(Component.text("[HyperZoneLogin] 已成功注册，已为你自动登录"), ChatType.SYSTEM)));
            check(!ExactLoginReceipt.matches(chat(Component.text("[HyperZoneLogin] Login successful! extra"), ChatType.SYSTEM)));
            check(!ExactLoginReceipt.matches(chat(Component.translatable("[HyperZoneLogin] Login successful!"), ChatType.SYSTEM)));
        });
        test("PHASE-014 early exact receipt waits for original start and real ACKs", () -> {
            try (Fixture f=new Fixture()) {
                var login=login();ChannelPromise receipt=f.write(login);
                check(!receipt.isDone() && f.channel.readOutbound()==null && f.marks.equals(List.of("early-held","held")));
                f.start();f.ack();
                check(!receipt.isDone() && f.channel.readOutbound()==null);
                f.ack();check(receipt.isSuccess() && f.channel.readOutbound()==login && f.marks.contains("released count=1"));
            }
        });
        test("PHASE-015 non-outpre exact receipt is unchanged", () -> {
            try (Fixture f=new Fixture()) {
                f.target.set(false);var login=login();
                check(f.write(login).isSuccess() && f.channel.readOutbound()==login && f.marks.isEmpty());
            }
        });
        test("PHASE-016 early receipt cannot fabricate a transition", () -> {
            try (Fixture f=new Fixture()) {
                ChannelPromise p=f.write(login());f.state.set(StateRegistry.CONFIG);f.ack();
                check(!p.isDone() && f.channel.readOutbound()==null);
                f.time.set(TimeUnit.MILLISECONDS.toNanos(PhaseChatBarrier.TIMEOUT_MS));
                f.write(new SystemChatPacket());
                check(!p.isSuccess() && p.isDone() && !f.channel.isActive() && f.marks.contains("failed reason=timeout"));
            }
        });
        test("PHASE-017 early receipt plus later chat retain FIFO", () -> {
            try (Fixture f=new Fixture()) {
                var a=login();var b=new SystemChatPacket();
                ChannelPromise p=f.write(a), q=f.write(b);f.start();f.ack();f.ack();
                check(p.isSuccess() && q.isSuccess() && f.channel.readOutbound()==a && f.channel.readOutbound()==b);
            }
        });
        test("PHASE-018 early receipt mismatched release fails closed", () -> {
            try (Fixture f=new Fixture()) {
                ChannelPromise p=f.write(login());f.target.set(false);
                ChannelPromise start=f.write(StartUpdatePacket.INSTANCE);
                check(!start.isSuccess() && start.isDone() && !p.isSuccess() && p.isDone() && !f.channel.isActive());
            }
        });
        test("PHASE-019 early receipt retains original timeout across start", () -> {
            try (Fixture f=new Fixture()) {
                ChannelPromise p=f.write(login());
                f.time.set(TimeUnit.MILLISECONDS.toNanos(PhaseChatBarrier.TIMEOUT_MS-1));f.start();
                f.time.set(TimeUnit.MILLISECONDS.toNanos(PhaseChatBarrier.TIMEOUT_MS));f.write(new SystemChatPacket());
                check(p.isDone() && !p.isSuccess() && !f.channel.isActive());
            }
        });
        System.out.println("PHASE_RESULT passed="+passed+" failed="+failed);
        if (failed!=0) throw new AssertionError("phase unit regression failed");
    }
}

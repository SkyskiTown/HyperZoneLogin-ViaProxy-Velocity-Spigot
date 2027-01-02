// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.viaproxy;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import io.netty.buffer.ByteBuf;
import io.netty.buffer.ByteBufAllocator;
import io.netty.buffer.Unpooled;
import io.netty.channel.Channel;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.ChannelInboundHandlerAdapter;
import io.netty.channel.ChannelOutboundHandlerAdapter;
import io.netty.channel.ChannelPromise;
import io.netty.handler.codec.ByteToMessageDecoder;
import io.netty.util.AttributeKey;
import io.netty.util.ReferenceCountUtil;
import io.netty.util.concurrent.ScheduledFuture;
import net.raphimc.netminecraft.packet.impl.status.S2CStatusResponsePacket;

import java.util.List;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;
import java.util.function.BooleanSupplier;

/**
 * One strictly scoped 1.6.4 STATUS transaction. No legacy login/encryption/game
 * conversion. All outgoing old metadata must originate in a real native STATUS
 * response observed on that frontend's official ViaProxy backend connection.
 */
final class PreNetty164Status {
    static final String RAW = "hzlvps-164-status-raw";
    static final String RESPONSE = "hzlvps-164-status-response";
    static final String BACKEND = "hzlvps-164-status-origin";
    static final AttributeKey<Session> SESSION = AttributeKey.valueOf("hzlvps:164-status");
    static final int TIMEOUT_SECONDS = 5;
    static final int NATIVE_PROTOCOL = 778;
    private static final int MAX_JSON = 32767;
    enum Mode { UNDECIDED, MODERN, WAITING, RESPONDED, REJECTED, CLOSED }

    record Fields(int protocol, String version, String motd, int online, int max) {
        static Fields parse(String json) {
            if (json == null || json.isEmpty() || json.length() > MAX_JSON)
                throw new IllegalArgumentException("status size");
            JsonObject root = JsonParser.parseString(json).getAsJsonObject();
            JsonObject version = root.getAsJsonObject("version");
            JsonObject players = root.getAsJsonObject("players");
            int protocol = number(version.get("protocol"), Integer.MAX_VALUE);
            if (protocol != NATIVE_PROTOCOL) throw new IllegalArgumentException("not native status");
            String name = text(version.get("name"), 128, false);
            StringBuilder motd = new StringBuilder();
            flatten(root.get("description"), motd, 0, new int[1]);
            return new Fields(protocol, name, safe(motd.toString(), 256, true),
                    number(players.get("online"), 1000000), number(players.get("max"), 1000000));
        }
        private static int number(JsonElement e, int max) {
            if (e == null || !e.isJsonPrimitive() || !e.getAsJsonPrimitive().isNumber()
                    || !e.getAsString().matches("(0|[1-9][0-9]{0,9})"))
                throw new IllegalArgumentException("status number");
            long n = Long.parseLong(e.getAsString());
            if (n > max) throw new IllegalArgumentException("status range");
            return (int)n;
        }
        private static String safe(String value, int max, boolean allowEmpty) {
            if (value.length() > max || (!allowEmpty && value.isEmpty()))
                throw new IllegalArgumentException("status text length");
            for (int i=0;i<value.length();i++) {
                char c=value.charAt(i);
                if (c==0 || (Character.isISOControl(c) && c!='\n') || c==0xfffe || c==0xffff)
                    throw new IllegalArgumentException("status text control");
                if (Character.isHighSurrogate(c)) {
                    if (++i>=value.length() || !Character.isLowSurrogate(value.charAt(i)))
                        throw new IllegalArgumentException("status surrogate");
                } else if (Character.isLowSurrogate(c)) {
                    throw new IllegalArgumentException("status surrogate");
                }
            }
            return value;
        }
        private static String text(JsonElement value, int max, boolean empty) {
            if (value==null || !value.isJsonPrimitive() || !value.getAsJsonPrimitive().isString())
                throw new IllegalArgumentException("status string");
            return safe(value.getAsString(),max,empty);
        }
        private static void flatten(JsonElement e,StringBuilder result,int depth,int[] count) {
            if (e==null || depth>12 || ++count[0]>128)
                throw new IllegalArgumentException("description bound");
            if (e.isJsonPrimitive()) result.append(text(e,256,true));
            else if (e.isJsonArray()) {
                for (JsonElement item:e.getAsJsonArray()) flatten(item,result,depth+1,count);
            } else if (e.isJsonObject()) {
                JsonObject o=e.getAsJsonObject();
                // A literal component only. Do not invent translations, selector
                // values or other text from interactive/semantic components.
                if (!o.has("text") || o.has("translate") || o.has("selector")
                        || o.has("keybind") || o.has("score") || o.has("nbt"))
                    throw new IllegalArgumentException("unsupported description");
                result.append(text(o.get("text"),256,true));
                if (o.has("extra")) {
                    if (!o.get("extra").isJsonArray()) throw new IllegalArgumentException("description extra");
                    flatten(o.get("extra"),result,depth+1,count);
                }
            } else throw new IllegalArgumentException("description type");
            if (result.length()>256) throw new IllegalArgumentException("description length");
        }
        ByteBuf encode(ByteBufAllocator alloc) {
            // Native protocol value deliberately retained; 78 is NOT advertised
            // as playable. Extended legacy server-list response is UTF-16BE.
            String result="\u00a71\0"+protocol+"\0"+version+"\0"+motd+"\0"+online+"\0"+max;
            ByteBuf out=alloc.buffer(3+2*result.length(),3+2*result.length());
            out.writeByte(0xff).writeShort(result.length());
            for (int i=0;i<result.length();i++) out.writeChar(result.charAt(i));
            return out;
        }
    }

    record Origin(S2CStatusResponsePacket packet,Fields fields) {}

    static final class Session {
        final Channel front;
        final int port;
        final BooleanSupplier scope;
        final AtomicReference<Mode> mode=new AtomicReference<>(Mode.UNDECIDED);
        final AtomicReference<Origin> origin=new AtomicReference<>();
        volatile ScheduledFuture<?> deadline;
        Session(Channel front,int port,BooleanSupplier scope) {
            this.front=front;this.port=port;this.scope=scope;
        }
        boolean waiting() { return mode.get()==Mode.WAITING; }
        boolean inScope() { return scope.getAsBoolean(); }
        void cancelDeadline() {
            ScheduledFuture<?> f=deadline;
            if(f!=null) f.cancel(false);
        }
        void armDeadline(ChannelHandlerContext ctx) {
            if(deadline==null) deadline=ctx.executor().schedule(
                    () -> reject("deadline"),TIMEOUT_SECONDS,TimeUnit.SECONDS);
        }
        void reject(String reason) {
            Mode prev=mode.getAndSet(Mode.REJECTED);
            origin.set(null);cancelDeadline();
            if(prev!=Mode.REJECTED && prev!=Mode.CLOSED && prev!=Mode.RESPONDED)
                System.out.println("HZLVPS_164_STATUS rejected reason="+reason);
            front.close();
        }
        void finish() {
            mode.set(Mode.CLOSED);origin.set(null);cancelDeadline();
        }
        boolean capture(S2CStatusResponsePacket packet) {
            if(!waiting() || !inScope()) return false;
            try {
                Origin actual=new Origin(packet,Fields.parse(packet.statusJson));
                if(!origin.compareAndSet(null,actual)) return false;
                System.out.println("HZLVPS_164_STATUS actual-backend-response");
                return true;
            } catch(RuntimeException malformed) { return false; }
        }
    }

    /** Front decoder transports unchanged all non-target streams after their
     * first discriminating byte(s). Only the single exact extended old status
     * request is injected, no old login is ever injected into the pipeline. */
    static final class Front extends ByteToMessageDecoder {
        final Session s;
        Front(Session s) { this.s=s; }
        @Override protected void decode(ChannelHandlerContext ctx,ByteBuf in,List<Object> out) {
            Mode mode=s.mode.get();
            if(mode==Mode.MODERN) {
                out.add(in.readRetainedSlice(in.readableBytes()));return;
            }
            if(mode!=Mode.UNDECIDED) {
                in.skipBytes(in.readableBytes());s.reject("unexpected-input");return;
            }
            PreNetty164Prelude.Result result=PreNetty164Prelude.inspect(in,s.port);
            switch(result.kind()) {
                case NOT_TARGET -> {
                    s.cancelDeadline();s.mode.set(Mode.MODERN);
                    out.add(in.readRetainedSlice(in.readableBytes()));
                }
                case NEED_MORE -> {
                    if(!s.inScope()) { in.skipBytes(in.readableBytes());s.reject("scope"); }
                    else s.armDeadline(ctx);
                }
                case INVALID, LOGIN -> {
                    in.skipBytes(in.readableBytes());
                    s.reject(result.kind()==PreNetty164Prelude.Kind.LOGIN?"login-unsupported":"malformed");
                }
                case PING -> {
                    if(!s.inScope() || result.consumed()!=in.readableBytes()) {
                        in.skipBytes(in.readableBytes());s.reject("scope-or-trailing");return;
                    }
                    byte[] bytes=PreNetty164Prelude.nativeStatusPrelude(in,s.port);
                    in.skipBytes(result.consumed());
                    s.cancelDeadline();s.deadline=null;s.mode.set(Mode.WAITING);s.armDeadline(ctx);
                    System.out.println("HZLVPS_164_STATUS request-translated");
                    out.add(Unpooled.wrappedBuffer(bytes));
                }
            }
        }
        @Override protected void decodeLast(ChannelHandlerContext ctx,ByteBuf in,List<Object> out) {
            // Never convert a partial request at EOF or inject after teardown.
            in.skipBytes(in.readableBytes());
        }
        @Override public void channelInactive(ChannelHandlerContext ctx) throws Exception {
            s.finish();super.channelInactive(ctx);
        }
    }

    /** Installed only on the official backend channel linked to this frontend.
     * Its scope supplier independently checks native physical peer and states. */
    static final class Backend extends ChannelInboundHandlerAdapter {
        final Session s;
        final BooleanSupplier actual;
        Backend(Session s,BooleanSupplier actual) {this.s=s;this.actual=actual;}
        @Override public void channelRead(ChannelHandlerContext ctx,Object msg) {
            if(!(msg instanceof S2CStatusResponsePacket response)
                    || !actual.getAsBoolean() || !s.capture(response)) {
                ReferenceCountUtil.release(msg);s.reject("unproven-backend");ctx.close();return;
            }
            ctx.fireChannelRead(msg);
        }
    }

    /** Intercept the genuine typed status packet before modern framing. Send
     * raw old STATUS response only through the explicitly scoped plaintext
     * status channel. A locally-generated error status has no origin proof. */
    static final class Response extends ChannelOutboundHandlerAdapter {
        final Session s;
        final BooleanSupplier actual;
        Response(Session s,BooleanSupplier actual){this.s=s;this.actual=actual;}
        @Override public void write(ChannelHandlerContext ctx,Object msg,ChannelPromise promise) {
            Mode mode=s.mode.get();
            if(mode==Mode.UNDECIDED || mode==Mode.MODERN) {
                ctx.write(msg,promise);return;
            }
            if(mode!=Mode.WAITING) {
                ReferenceCountUtil.release(msg);s.reject("unexpected-output");
                promise.tryFailure(new IllegalStateException("status closed"));return;
            }
            Origin origin=s.origin.getAndSet(null);
            ByteBuf raw=null;
            try {
                if(!(msg instanceof S2CStatusResponsePacket response)
                        || !s.inScope() || !actual.getAsBoolean()
                        || origin==null || origin.packet()!=response
                        || !origin.fields().equals(Fields.parse(response.statusJson)))
                    throw new IllegalArgumentException("no exact backend status");
                ChannelHandlerContext head=ctx.pipeline().context(RAW);
                if(head==null || !s.mode.compareAndSet(Mode.WAITING,Mode.RESPONDED))
                    throw new IllegalArgumentException("status state");
                raw=origin.fields().encode(ctx.alloc());
                s.cancelDeadline();
                ReferenceCountUtil.release(msg);
                ChannelPromise completion=promise.unvoid();
                completion.addListener(f -> {
                    if(f.isSuccess()) System.out.println("HZLVPS_164_STATUS response-written");
                    else System.out.println("HZLVPS_164_STATUS write-failed");
                    ctx.close();
                });
                ByteBuf sending=raw;raw=null;
                head.writeAndFlush(sending,completion);
            } catch(RuntimeException invalid) {
                ReferenceCountUtil.release(raw);
                ReferenceCountUtil.release(msg);
                s.reject("unproven-response");
                promise.tryFailure(new IllegalArgumentException("invalid old status transaction"));
            }
        }
    }
    private PreNetty164Status(){}
}

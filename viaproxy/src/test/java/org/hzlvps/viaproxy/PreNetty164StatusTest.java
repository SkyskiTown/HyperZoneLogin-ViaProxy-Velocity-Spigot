// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.viaproxy;

import io.netty.buffer.ByteBuf;
import io.netty.buffer.Unpooled;
import io.netty.channel.embedded.EmbeddedChannel;
import net.raphimc.netminecraft.packet.impl.status.S2CStatusResponsePacket;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.concurrent.TimeUnit;
import java.util.function.BooleanSupplier;

/** Offline proof of the actual new handlers with the original official packet
 * class. The true ViaProxy channel/event/config checks also require live tests. */
public final class PreNetty164StatusTest {
    private static final int PORT=23456;
    private static final String HOST="127.0.0.1";
    private static final String JSON="{\"version\":{\"name\":\"Fixture backend 26.4\",\"protocol\":778},"
            +"\"players\":{\"online\":2,\"max\":17},\"description\":{\"text\":\"Fixture \",\"extra\":[{\"text\":\"status\"}]}}";
    private static final byte[] PING=ping(78,HOST,PORT,0,"MC|PingHost");
    private static int pass;

    record Harness(EmbeddedChannel channel,PreNetty164Status.Session session) implements AutoCloseable {
        @Override public void close(){channel.finishAndReleaseAll();}
    }

    private static Harness harness(BooleanSupplier allowed,BooleanSupplier response) {
        EmbeddedChannel ch=new EmbeddedChannel();
        var s=new PreNetty164Status.Session(ch,PORT,allowed);
        ch.pipeline().addLast(PreNetty164Status.RAW,new PreNetty164Status.Front(s));
        ch.pipeline().addLast(PreNetty164Status.RESPONSE,new PreNetty164Status.Response(s,response));
        return new Harness(ch,s);
    }
    private static Harness harness(){return harness(()->true,()->true);}
    private static byte[] bytes(ByteBuf b){
        if(b==null) return null;
        try{byte[] a=new byte[b.readableBytes()];b.readBytes(a);return a;}
        finally{b.release();}
    }
    private static byte[] concat(byte[] a,byte[] b){
        byte[] out=Arrays.copyOf(a,a.length+b.length);
        System.arraycopy(b,0,out,a.length,b.length);return out;
    }
    private static void oldString(ByteBuf b,String value){
        b.writeShort(value.length());for(int i=0;i<value.length();i++)b.writeChar(value.charAt(i));
    }
    private static byte[] ping(int version,String host,int port,int delta,String channel){
        ByteBuf b=Unpooled.buffer();
        b.writeByte(0xfe).writeByte(1).writeByte(0xfa);oldString(b,channel);
        b.writeShort(1+2+2*host.length()+4+delta).writeByte(version);
        oldString(b,host);b.writeInt(port);return bytes(b);
    }
    private static byte[] login(){
        ByteBuf b=Unpooled.buffer();
        b.writeByte(2).writeByte(78);oldString(b,"FixtureUser");oldString(b,HOST);b.writeInt(PORT);
        return bytes(b);
    }
    private static byte[] expectedNative(){
        ByteBuf b=Unpooled.buffer();
        // 16-byte body: packet 0, VarInt 778, 9-byte host, port, STATUS.
        b.writeByte(16).writeByte(0).writeByte(0x8a).writeByte(0x06).writeByte(9);
        b.writeCharSequence(HOST,StandardCharsets.US_ASCII);
        b.writeShort(PORT).writeByte(1).writeByte(1).writeByte(0);return bytes(b);
    }
    private static void write(Harness h,byte[] data){
        h.channel.writeInbound(Unpooled.wrappedBuffer(data));
    }
    private static boolean requested(Harness h){
        write(h,PING);
        return Arrays.equals(bytes(h.channel.readInbound()),expectedNative())
                && h.session.waiting() && h.channel.readInbound()==null;
    }
    private static boolean refused(byte[] payload){
        try(Harness h=harness()){
            write(h,payload);
            return !h.channel.isOpen() && h.channel.readInbound()==null && h.channel.readOutbound()==null;
        }
    }
    private static void check(String id,boolean ok){
        if(!ok)throw new AssertionError(id);
        ++pass;System.out.println("PASS "+id);
    }
    private static boolean fragment(){
        try(Harness h=harness()){
            for(int i=0;i<PING.length-1;i++) {
                write(h,new byte[]{PING[i]});
                if(h.channel.readInbound()!=null || !h.channel.isOpen() || h.session.waiting()) return false;
            }
            write(h,new byte[]{PING[PING.length-1]});
            return Arrays.equals(bytes(h.channel.readInbound()),expectedNative()) && h.session.waiting();
        }
    }
    private static boolean modern(byte[] data){
        try(Harness h=harness()){
            write(h,data);
            if(!Arrays.equals(bytes(h.channel.readInbound()),data))return false;
            // Do not reclassify arbitrary later bytes as a new first request.
            write(h,PING);
            if(!Arrays.equals(bytes(h.channel.readInbound()),PING))return false;
            var packet=new S2CStatusResponsePacket(JSON);
            return h.channel.writeOutbound(packet) && h.channel.readOutbound()==packet && h.channel.isOpen();
        }
    }
    private static boolean parseRejected(String json){
        try{PreNetty164Status.Fields.parse(json);return false;}
        catch(RuntimeException expected){return true;}
    }
    private static boolean outboundDenied(Harness h,S2CStatusResponsePacket packet){
        try {h.channel.writeOutbound(packet);}
        catch(RuntimeException expected){/* promise failure is expected */}
        return h.channel.readOutbound()==null && !h.channel.isOpen();
    }
    private static String oldResponse(ByteBuf b){
        if(b==null)return null;
        try {
            if(b.readUnsignedByte()!=0xff)return null;
            int chars=b.readUnsignedShort();
            if(b.readableBytes()!=2*chars)return null;
            return b.readCharSequence(2*chars,StandardCharsets.UTF_16BE).toString();
        } finally{b.release();}
    }

    public static void main(String[] args){
        try(Harness h=harness()){
            check("P164S-001 exact query becomes actual native STATUS frames",requested(h));
        }
        check("P164S-002 every input byte fragmented, no premature frames",fragment());
        check("P164S-003 ordinary modern request preserved permanently",modern(expectedNative()));
        check("P164S-004 modern 254-byte framing discriminator preserved",modern(new byte[]{(byte)0xfe,1,0,5}));
        check("P164S-005 old login not injected",refused(login()));
        check("P164S-006 wrong host refused",refused(ping(78,"localhost",PORT,0,"MC|PingHost")));
        check("P164S-007 wrong port refused",refused(ping(78,HOST,PORT+1,0,"MC|PingHost")));
        check("P164S-008 wrong version refused",refused(ping(77,HOST,PORT,0,"MC|PingHost")));
        check("P164S-009 wrong length refused",refused(ping(78,HOST,PORT,1,"MC|PingHost")));
        check("P164S-010 wrong channel refused",refused(ping(78,HOST,PORT,0,"MC|Other")));
        check("P164S-011 coalesced extra byte refused",refused(concat(PING,new byte[]{1})));
        try(Harness h=harness(()->false,()->true)){
            write(h,PING);
            check("P164S-012 scope false cannot inject",!h.channel.isOpen()&&h.channel.readInbound()==null);
        }
        try(Harness h=harness()){
            write(h,Arrays.copyOf(PING,10));
            h.channel.advanceTimeBy(6,TimeUnit.SECONDS);h.channel.runScheduledPendingTasks();
            check("P164S-013 incomplete request deadline",!h.channel.isOpen()&&h.channel.readInbound()==null);
        }
        try(Harness h=harness()){
            boolean first=requested(h);write(h,new byte[]{1});
            check("P164S-014 extra input while awaiting backend rejected",first&&!h.channel.isOpen()&&h.channel.readInbound()==null);
        }
        try(Harness h=harness()){
            boolean first=requested(h);
            check("P164S-015 no origin proof rejects local status",first&&outboundDenied(h,new S2CStatusResponsePacket(JSON)));
        }
        try(Harness h=harness()){
            boolean first=requested(h),capture=h.session.capture(new S2CStatusResponsePacket(JSON));
            check("P164S-016 different response object rejected",first&&capture&&outboundDenied(h,new S2CStatusResponsePacket(JSON)));
        }
        try(Harness h=harness()){
            boolean first=requested(h);
            var packet=new S2CStatusResponsePacket(JSON);
            boolean capture=h.session.capture(packet);
            packet.statusJson=JSON.replace("status\"","different\"");
            check("P164S-017 modified returned metadata rejected",first&&capture&&outboundDenied(h,packet));
        }
        try(Harness h=harness()){
            boolean first=requested(h);
            var packet=new S2CStatusResponsePacket(JSON);
            var backend=new EmbeddedChannel(new PreNetty164Status.Backend(h.session,()->true));
            try {
                boolean origin=backend.writeInbound(packet)&&backend.readInbound()==packet;
                h.channel.writeOutbound(packet);
                String old=oldResponse(h.channel.readOutbound());
                check("P164S-018 same actual typed packet produces exact old metadata",
                        first&&origin&&("\u00a71\0"+"778\0Fixture backend 26.4\0Fixture status\0"+"2\0"+"17").equals(old)&&!h.channel.isOpen());
            } finally{backend.finishAndReleaseAll();}
        }
        try(Harness h=harness()){
            boolean first=requested(h);
            var backend=new EmbeddedChannel(new PreNetty164Status.Backend(h.session,()->false));
            try {
                backend.writeInbound(new S2CStatusResponsePacket(JSON));
                check("P164S-019 untrusted backend observer refuses",first&&!h.channel.isOpen()&&!backend.isOpen()&&backend.readInbound()==null);
            } finally{backend.finishAndReleaseAll();}
        }
        try(Harness h=harness(()->true,()->false)){
            boolean first=requested(h);var packet=new S2CStatusResponsePacket(JSON);
            boolean capture=h.session.capture(packet);
            check("P164S-020 runtime status scope rechecked on response",first&&capture&&outboundDenied(h,packet));
        }
        check("P164S-021 native version never spoofed",parseRejected(JSON.replace("778","78")));
        check("P164S-022 negative/quoted/decimal counts rejected",
                parseRejected(JSON.replace("\"online\":2","\"online\":-1"))&&
                parseRejected(JSON.replace("\"online\":2","\"online\":\"2\""))&&
                parseRejected(JSON.replace("\"online\":2","\"online\":2.0")));
        check("P164S-023 embedded NUL refused",parseRejected(JSON.replace("status\"","bad\\u0000value\"")));
        check("P164S-024 semantic component not fabricated",parseRejected(JSON.replace("\"text\":\"Fixture \"","\"translate\":\"key\"")));
        check("P164S-025 oversized fields or JSON refused",parseRejected(JSON.replace("status\"","x".repeat(300)+"\""))&&parseRejected(" ".repeat(32768)));
        try(Harness h=harness()){
            boolean first=requested(h);
            h.channel.advanceTimeBy(6,TimeUnit.SECONDS);h.channel.runScheduledPendingTasks();
            check("P164S-026 no backend response before deadline closes",first&&!h.channel.isOpen()&&h.channel.readOutbound()==null);
        }
        System.out.println("PRENETTY164_STATUS_TESTS "+pass+"/26");
    }
}

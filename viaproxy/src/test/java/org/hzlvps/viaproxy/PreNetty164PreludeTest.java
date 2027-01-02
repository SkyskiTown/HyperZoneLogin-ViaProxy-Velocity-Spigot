// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.viaproxy;

import io.netty.buffer.ByteBuf;
import io.netty.buffer.Unpooled;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import net.raphimc.vialegacy.protocol.release.r1_6_4tor1_7_2_5.packet.ServerboundPackets1_6_4;

public final class PreNetty164PreludeTest {
    private static final int PORT = 23456;
    private static final String HOST = "127.0.0.1";
    private static int pass;

    private static byte[] bytes(ByteBuf b) {
        try {
            byte[] data = new byte[b.readableBytes()];
            b.getBytes(b.readerIndex(), data);
            return data;
        } finally { b.release(); }
    }
    private static void oldString(ByteBuf b, String s) {
        b.writeShort(s.length());
        b.writeCharSequence(s,StandardCharsets.UTF_16BE);
    }
    private static byte[] login(int ver, String name, String host, int port) {
        ByteBuf b = Unpooled.buffer();
        b.writeByte(2).writeByte(ver);
        oldString(b,name);oldString(b,host);b.writeInt(port);
        return bytes(b);
    }
    private static byte[] ping(int ver,String host,int port,int lengthDelta,String channel) {
        ByteBuf b=Unpooled.buffer();
        b.writeByte(0xfe).writeByte(1).writeByte(0xfa);
        oldString(b,channel);
        b.writeShort(1+2+2*host.length()+4+lengthDelta).writeByte(ver);
        oldString(b,host);b.writeInt(port);
        return bytes(b);
    }
    private static PreNetty164Prelude.Result inspect(byte[] data) {
        ByteBuf b=Unpooled.wrappedBuffer(data);
        try { return PreNetty164Prelude.inspect(b,PORT); }
        finally { b.release(); }
    }
    private static boolean kind(byte[] data,PreNetty164Prelude.Kind kind) {
        return inspect(data).kind()==kind;
    }
    private static void check(boolean condition,String id) {
        if(!condition) throw new AssertionError(id);
        ++pass;System.out.println("PASS "+id);
    }
    private static byte[] concat(byte[] x,byte[] y) {
        byte[] a=Arrays.copyOf(x,x.length+y.length);
        System.arraycopy(y,0,a,x.length,y.length);return a;
    }
    private static boolean prefixes(byte[] packet) {
        for(int n=0;n<packet.length;n++)
            if(!kind(Arrays.copyOf(packet,n),PreNetty164Prelude.Kind.NEED_MORE))return false;
        return true;
    }
    private static boolean officialBoundary(byte[] packet,ServerboundPackets1_6_4 type) {
        ByteBuf b=Unpooled.wrappedBuffer(concat(packet,new byte[]{99,100}));
        try {
            if (b.readUnsignedByte()!=type.getId())return false;
            type.getPacketReader().accept(null,b);
            return b.readerIndex()==packet.length && b.readableBytes()==2;
        } finally { b.release(); }
    }
    private static byte[] converted(byte[] packet) {
        ByteBuf b=Unpooled.wrappedBuffer(packet);
        try {return PreNetty164Prelude.modernPrelude(b,PORT);}
        finally {b.release();}
    }
    private static byte[] expectedModern(boolean login,String name) {
        ByteBuf out=Unpooled.buffer(), body=Unpooled.buffer();
        try {
            body.writeByte(0).writeByte(5).writeByte(HOST.length()).writeCharSequence(HOST,StandardCharsets.US_ASCII);
            body.writeShort(PORT).writeByte(login?2:1);
            out.writeByte(body.readableBytes()).writeBytes(body);
            body.clear().writeByte(0);
            if(login) {
                body.writeByte(name.length());
                body.writeCharSequence(name,StandardCharsets.US_ASCII);
            }
            out.writeByte(body.readableBytes()).writeBytes(body);
            byte[] result=new byte[out.readableBytes()];out.readBytes(result);return result;
        } finally {out.release();body.release();}
    }

    public static void main(String[] args) {
        var LOGIN=PreNetty164Prelude.Kind.LOGIN;
        var PING=PreNetty164Prelude.Kind.PING;
        var OTHER=PreNetty164Prelude.Kind.NOT_TARGET;
        var BAD=PreNetty164Prelude.Kind.INVALID;
        byte[] login=login(78,"FixtureUser",HOST,PORT);
        byte[] ping=ping(78,HOST,PORT,0,"MC|PingHost");
        check(kind(login,LOGIN)&&"FixtureUser".equals(inspect(login).name()),"P164-001 exact login");
        check(kind(ping,PING)&&inspect(ping).name()==null,"P164-002 exact extended ping");
        check(prefixes(login),"P164-003 all fragmented login prefixes wait");
        check(prefixes(ping),"P164-004 all fragmented ping prefixes wait");
        check(inspect(concat(login,new byte[600])).consumed()==login.length,"P164-005 coalesced trailing bytes not consumed");
        check(inspect(concat(ping,new byte[]{1,2})).consumed()==ping.length,"P164-006 coalesced ping boundary");
        check(kind(login(47,"FixtureUser",HOST,PORT),OTHER),"P164-007 numeric old collision not supported");
        check(kind(new byte[]{(byte)0xfe,1,0},OTHER),"P164-008 modern 254-length frame not claimed");
        check(kind(expectedModern(true,"FixtureUser"),OTHER),"P164-009 modern login unchanged");
        check(kind(login(78,"Other",HOST,PORT),BAD),"P164-010 nonfixture name refused");
        check(kind(login(78,"FixtureUser","localhost",PORT),BAD),"P164-011 nonnumeric host refused");
        check(kind(login(78,"FixtureUser",HOST,PORT+1),BAD),"P164-012 wrong fixture port refused");
        check(kind(new byte[]{2,78,(byte)0xff,(byte)0xff},BAD),"P164-013 negative UTF16 length refused");
        check(kind(new byte[]{2,78,0,17},BAD),"P164-014 oversized username refused");
        check(kind(login(78,"Fixture\u00e9",HOST,PORT),BAD),"P164-015 nonASCII refused");
        check(kind(ping(78,HOST,PORT,1,"MC|PingHost"),BAD),"P164-016 wrong declared payload refused");
        check(kind(ping(78,HOST,PORT,0,"MC|Other"),BAD),"P164-017 wrong ping channel refused");
        check(kind(ping(77,HOST,PORT,0,"MC|PingHost"),BAD),"P164-018 unknown ping version refused");
        check(officialBoundary(login,ServerboundPackets1_6_4.CLIENT_PROTOCOL),"P164-019 original reader agrees login boundary");
        check(officialBoundary(ping,ServerboundPackets1_6_4.SERVER_PING),"P164-020 original reader agrees ping boundary");
        check(Arrays.equals(converted(login),expectedModern(true,"FixtureUser")),"P164-021 exact modern 1.7.10 login prelude");
        check(Arrays.equals(converted(ping),expectedModern(false,null)),"P164-022 exact modern status prelude");
        ByteBuf shifted=Unpooled.wrappedBuffer(concat(new byte[]{9,9},login));
        try {
            shifted.skipBytes(2);
            int r=shifted.readerIndex(),w=shifted.writerIndex();
            check(PreNetty164Prelude.inspect(shifted,PORT).consumed()==login.length
                    && shifted.readerIndex()==r && shifted.writerIndex()==w,"P164-023 nonconsuming inspection");
        } finally {shifted.release();}
        try {converted(new byte[]{2,78,0,1});throw new AssertionError("partial accepted");}
        catch(IllegalArgumentException expected){check(true,"P164-024 conversion refuses partial");}
        System.out.println("PRENETTY164_TESTS "+pass+"/24");
    }
}

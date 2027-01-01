// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.spigot;

import io.netty.buffer.ByteBuf;
import io.netty.buffer.Unpooled;
import java.util.Arrays;
import java.util.UUID;
import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.protocol.login.ClientboundCustomQueryPacket;
import net.minecraft.network.protocol.login.LoginProtocols;
import net.minecraft.network.protocol.login.ServerboundCustomQueryAnswerPacket;
import net.minecraft.network.protocol.login.ServerboundHelloPacket;
import org.hzlvps.bridge.ForwardingFailure;
import org.hzlvps.bridge.ModernForwarding;
import static org.hzlvps.bridge.ForwardingFailure.Reason.*;

/** Test actual pinned NMS wire codec and our raw parser, not full HZL login. */
public final class SpigotWireTest {
    private static int passed, failed;
    @FunctionalInterface interface Case { void run() throws Exception; }
    public static void main(String[] args) throws Exception {
        test("SPW-001 actual native hello packet ID", () -> {
            ByteBuf b = Unpooled.buffer();
            try {
                LoginProtocols.SERVERBOUND.codec().encode(b, new ServerboundHelloPacket("FixtureUser", new UUID(1,2)));
                check(LoginWire.packetId(b) == LoginWire.HELLO_PACKET);
            } finally { b.release(); }
        });
        test("SPW-002 actual native declined query packet ID and wire", () -> {
            ByteBuf b = Unpooled.buffer();
            try {
                LoginProtocols.SERVERBOUND.codec().encode(b, new ServerboundCustomQueryAnswerPacket(98765,null));
                var reply = LoginWire.reply(b);
                check(reply.transaction() == 98765 && !reply.accepted() && reply.payload().length == 0);
            } finally { b.release(); }
        });
        test("SPW-003 actual native outgoing query codec writes exact data", () -> {
            ByteBuf b = Unpooled.buffer();
            try {
                LoginProtocols.CLIENTBOUND.codec().encode(b,new ClientboundCustomQueryPacket(42,
                    new QueryPayload("hzlvps:admission_v1", new byte[]{1,2,3,4})));
                FriendlyByteBuf f = new FriendlyByteBuf(b);
                check(f.readVarInt()==4 && f.readVarInt()==42 && f.readIdentifier().toString().equals("hzlvps:admission_v1"));
                byte[] data=new byte[f.readableBytes()];f.readBytes(data);
                check(Arrays.equals(data,new byte[]{1,2,3,4}));
            } finally { b.release(); }
        });
        test("SPW-004 preserve accepted raw payload and reader index", () -> {
            ByteBuf b=Unpooled.wrappedBuffer(new byte[]{2,42,1,8,9,10});
            try {
                var reply=LoginWire.reply(b);
                check(reply.accepted() && reply.transaction()==42 && Arrays.equals(reply.payload(),new byte[]{8,9,10}));
                check(b.readerIndex()==0 && b.refCnt()==1);
            } finally { b.release(); }
        });
        test("SPW-005 reject invalid flag", () -> malformed(new byte[]{2,42,2},INVALID_FORMAT));
        test("SPW-006 decline cannot contain payload", () -> malformed(new byte[]{2,42,0,1},INVALID_FORMAT));
        test("SPW-007 reject wrong ID", () -> malformed(new byte[]{3,42,1},INVALID_FORMAT));
        test("SPW-008 reject noncanonical packet ID", () -> malformed(new byte[]{(byte)0x82,0,42,1},INVALID_FORMAT));
        test("SPW-009 reject noncanonical transaction ID", () -> malformed(new byte[]{2,(byte)0xaa,0,1},INVALID_FORMAT));
        test("SPW-010 reject overflow and negative transaction", () -> {
            malformed(new byte[]{2,(byte)0xff,(byte)0xff,(byte)0xff,(byte)0xff,0x0f,1},INVALID_FORMAT);
            malformed(new byte[]{2,(byte)0x80,(byte)0x80,(byte)0x80,(byte)0x80,0x08,1},INVALID_FORMAT);
        });
        test("SPW-011 reject all truncated header prefixes", () -> {
            for(int n=0;n<4;n++) malformed(Arrays.copyOf(new byte[]{2,(byte)0x80,1,1},n),INVALID_FORMAT);
        });
        test("SPW-012 reject oversized raw payload", () -> {
            ByteBuf b = Unpooled.buffer();
            try {
                b.writeByte(2).writeByte(42).writeByte(1).writeZero(ModernForwarding.MAX_PACKET_BYTES+1);
                rejects(INVALID_SIZE,()->LoginWire.reply(b));
            } finally { b.release(); }
        });
        System.out.printf("SPIGOT_WIRE passed=%d failed=%d%n",passed,failed);
        if(failed!=0)throw new AssertionError("Spigot wire suite failed");
    }
    private static void malformed(byte[] data,ForwardingFailure.Reason reason)throws Exception {
        ByteBuf b=Unpooled.wrappedBuffer(data);
        try { rejects(reason,()->LoginWire.reply(b)); check(b.refCnt()==1); } finally { b.release(); }
    }
    private static void rejects(ForwardingFailure.Reason reason,Case c)throws Exception {
        try{c.run();}catch(ForwardingFailure f){check(f.reason()==reason);return;}
        throw new AssertionError("Expected rejection");
    }
    private static void check(boolean ok){if(!ok)throw new AssertionError("check failed");}
    private static void test(String name,Case c){
        try{c.run();passed++;System.out.println("PASS "+name);}
        catch(Exception | AssertionError | LinkageError f){failed++;System.out.println("FAIL "+name+": "+f);}
    }
}

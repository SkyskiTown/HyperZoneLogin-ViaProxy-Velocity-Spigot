// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.viaproxy;

import io.netty.buffer.ByteBuf;
import io.netty.buffer.Unpooled;
import net.raphimc.netminecraft.packet.impl.login.C2SLoginKeyPacket;
import net.raphimc.netminecraft.packet.impl.login.S2CLoginHelloPacket;
import net.raphimc.vialegacy.protocol.release.r1_6_4tor1_7_2_5.packet.ClientboundPackets1_6_4;
import net.raphimc.vialegacy.protocol.release.r1_6_4tor1_7_2_5.packet.ServerboundPackets1_6_4;

import javax.crypto.Cipher;
import java.security.KeyPairGenerator;
import java.util.Arrays;
import java.util.HexFormat;

public final class PreNetty164EncryptionBoundaryTest {
    private static int passed;
    private static final byte[] REQ = hex("0f0102616200030102ff000410203040");
    private static final byte[] OLD_REQ = hex("fd00020061006200030102ff000410203040");
    private static final byte[] OLD_RES = hex("fc00030102030003040506");
    private static final byte[] RES = hex("0b0100030102030003040506");
    private static byte[] hex(String x) { return HexFormat.of().parseHex(x); }
    private static void check(boolean yes, String label) {
        if (!yes) throw new AssertionError(label);
        passed++;
        System.out.println("PASS " + label);
    }
    private static boolean rejects(Runnable r) {
        try { r.run();return false; } catch (IllegalArgumentException e) { return true; }
    }
    private static byte[] concat(byte[] a, byte[] b) {
        byte[] result = Arrays.copyOf(a,a.length+b.length);
        System.arraycopy(b,0,result,a.length,b.length);
        return result;
    }
    private static byte[] bytes(ByteBuf b) {
        byte[] out = new byte[b.readableBytes()]; b.readBytes(out);return out;
    }
    private static byte[] framed(byte[] packet) {
        int n=packet.length;
        if(n<128)return concat(new byte[]{(byte)n},packet);
        return concat(new byte[]{(byte)((n&127)|128),(byte)(n>>>7)},packet);
    }
    private static byte[] req(String id, byte[] key, byte[] nonce, int protocol) {
        return req(new S2CLoginHelloPacket(id,key,nonce),protocol);
    }
    private static byte[] req(S2CLoginHelloPacket pkt,int protocol) {
        var b=Unpooled.buffer();
        try {b.writeByte(1);pkt.write(b,protocol);return framed(bytes(b));}
        finally {b.release();}
    }
    private static byte[] rawResponse(byte[] key,byte[] nonce) {
        var b=Unpooled.buffer();
        try {
            b.writeByte(0xfc).writeShort(key.length).writeBytes(key).writeShort(nonce.length).writeBytes(nonce);
            return bytes(b);
        }finally {b.release();}
    }
    private static C2SLoginKeyPacket readModern(byte[] wire) {
        var b=Unpooled.wrappedBuffer(wire);
        try {
            int n=b.readUnsignedByte();
            if((n&128)!=0)n=(n&127)|(b.readUnsignedByte()<<7);
            if(n!=b.readableBytes()||b.readUnsignedByte()!=1)throw new AssertionError("modern frame");
            var p=new C2SLoginKeyPacket();p.read(b,5);
            if(b.isReadable())throw new AssertionError("extra modern data");
            return p;
        }finally {b.release();}
    }
    private static boolean oldRequestReader(byte[] wire) {
        var b=Unpooled.wrappedBuffer(wire);
        try {
            var p=ClientboundPackets1_6_4.SERVER_AUTH_DATA;
            if(b.readUnsignedByte()!=p.getId())return false;
            p.getPacketReader().accept(null,b);return !b.isReadable();
        }finally {b.release();}
    }
    private static boolean oldResponseReader(byte[] wire) {
        var b=Unpooled.wrappedBuffer(wire);
        try {
            var p=ServerboundPackets1_6_4.SHARED_KEY;
            if(b.readUnsignedByte()!=p.getId())return false;
            p.getPacketReader().accept(null,b);return !b.isReadable();
        }finally {b.release();}
    }
    private static PreNetty164EncryptionBoundary start() {return new PreNetty164EncryptionBoundary(3);}
    private static PreNetty164EncryptionBoundary ready() {
        var a=start();a.oldRequest(REQ);return a;
    }
    private static byte[] at(byte[] input,int offset,int value) {
        byte[] b=input.clone();b[offset]=(byte)value;return b;
    }
    private static boolean rsaPreservation() throws Exception {
        // Local, disposable synthetic crypto oracle. No key/session output or authentication.
        var generator=KeyPairGenerator.getInstance("RSA");generator.initialize(1024);
        var pair=generator.generateKeyPair();
        byte[] secret=hex("000102030405060708090a0b0c0d0e0f");
        byte[] nonce=hex("12345678");
        var c=Cipher.getInstance("RSA/ECB/PKCS1Padding");
        c.init(Cipher.ENCRYPT_MODE,pair.getPublic());
        byte[] encryptedKey=c.doFinal(secret),encryptedNonce=c.doFinal(nonce);
        var converter=new PreNetty164EncryptionBoundary(encryptedKey.length);
        byte[] request=converter.oldRequest(req("",pair.getPublic().getEncoded(),nonce,5));
        byte[] response=rawResponse(encryptedKey,encryptedNonce);
        var decoded=readModern(converter.protocol5Response(response));
        c.init(Cipher.DECRYPT_MODE,pair.getPrivate());
        return oldRequestReader(request)&&oldResponseReader(response)
                &&Arrays.equals(decoded.encryptedSecretKey,encryptedKey)
                &&Arrays.equals(decoded.encryptedNonce,encryptedNonce)
                &&Arrays.equals(c.doFinal(decoded.encryptedSecretKey),secret)
                &&Arrays.equals(c.doFinal(decoded.encryptedNonce),nonce);
    }
    public static void main(String[] args) throws Exception {
        var a=start();
        byte[] old=a.oldRequest(REQ);
        check(Arrays.equals(old,OLD_REQ),"E164-001 independent old request bytes");
        check(oldRequestReader(old),"E164-002 official old request boundary");
        check(Arrays.equals(req("ab",hex("0102ff"),hex("10203040"),5),REQ),"E164-003 official protocol-5 request writer");
        byte[] modern=a.protocol5Response(OLD_RES);
        check(Arrays.equals(modern,RES),"E164-004 independent modern response bytes");
        var decoded=readModern(modern);
        check(Arrays.equals(decoded.encryptedSecretKey,hex("010203"))&&Arrays.equals(decoded.encryptedNonce,hex("040506")),"E164-005 official protocol-5 response reader");
        check(oldResponseReader(OLD_RES),"E164-006 official old response boundary");
        check(rsaPreservation(),"E164-007 independent local RSA payload preservation");
        check(rejects(()->start().protocol5Response(OLD_RES)),"E164-008 response before request");
        check(rejects(()->ready().oldRequest(REQ)),"E164-009 duplicate request");
        check(rejects(()->a.protocol5Response(OLD_RES)),"E164-010 duplicate response");
        var failed=start();
        check(rejects(()->failed.oldRequest(hex("0102")))&&rejects(()->failed.oldRequest(REQ)),"E164-011 terminal failure");
        check(rejects(()->start().oldRequest(at(REQ,1,2))),"E164-012 unexpected modern packet id");
        check(rejects(()->ready().protocol5Response(at(OLD_RES,0,0xfd))),"E164-013 wrong old packet id");
        check(rejects(()->start().oldRequest(Arrays.copyOf(REQ,REQ.length-1))),"E164-014 truncated request");
        check(rejects(()->start().oldRequest(concat(REQ,new byte[]{0}))),"E164-015 trailing request");
        check(rejects(()->start().oldRequest(concat(hex("8f00"),Arrays.copyOfRange(REQ,1,REQ.length)))),"E164-016 noncanonical length");
        check(rejects(()->start().oldRequest(hex("ffffffff0f")))&&rejects(()->start().oldRequest(new byte[1053])),"E164-017 invalid or oversized frame");
        check(rejects(()->start().oldRequest(at(REQ,3,255))),"E164-018 non-ASCII server-id");
        byte[] longId=req("a".repeat(21),hex("01"),hex("10203040"),5);
        check(rejects(()->start().oldRequest(longId)),"E164-019 overlong server-id");
        byte[] emptyKey=req("",new byte[0],hex("10203040"),5),longKey=req("",new byte[513],hex("10203040"),5);
        check(rejects(()->start().oldRequest(emptyKey))&&rejects(()->start().oldRequest(at(REQ,5,255)))&&rejects(()->start().oldRequest(longKey)),"E164-020 invalid key array sizes");
        byte[] shortNonce=req("",hex("01"),hex("010203"),5);
        check(rejects(()->start().oldRequest(shortNonce)),"E164-021 nonce not four bytes");
        check(rejects(()->ready().protocol5Response(Arrays.copyOf(OLD_RES,OLD_RES.length-1))),"E164-022 truncated response");
        check(rejects(()->ready().protocol5Response(concat(OLD_RES,new byte[]{0}))),"E164-023 trailing response");
        check(rejects(()->ready().protocol5Response(rawResponse(hex("0102"),hex("030405")))),"E164-024 mismatched explicit cipher size");
        check(rejects(()->ready().protocol5Response(hex("fc00000000"))),"E164-025 empty old acknowledgement not accepted as response");
        var modern778=new S2CLoginHelloPacket(0x1122334455667788L,"ab",hex("010203"),true);
        byte[] exact778=req(modern778,778);
        check(rejects(()->start().oldRequest(exact778)),"E164-026 exact 778 request shape rejected");
        check(Arrays.equals(start().oldRequest(req("",hex("01"),hex("10203040"),5)),hex("fd0000000101000410203040")),"E164-027 empty server-id retained");
        check(rejects(()->ready().protocol5Response(concat(OLD_RES,hex("cd00")))),"E164-028 coalesced old client command rejected");
        check(rejects(()->new PreNetty164EncryptionBoundary(0))&&rejects(()->new PreNetty164EncryptionBoundary(513)),"E164-029 invalid fixture cipher size");
        var finished=ready();
        byte[] only=finished.protocol5Response(OLD_RES);
        check(Arrays.equals(only,RES)&&rejects(()->finished.oldRequest(REQ))&&rejects(()->finished.protocol5Response(OLD_RES)),"E164-030 finished exchange terminal and no extra output");
        System.out.println("PRENETTY164_ENCRYPTION_BOUNDARY_RESULT passed="+passed+" failed=0 runtime=false");
    }
}

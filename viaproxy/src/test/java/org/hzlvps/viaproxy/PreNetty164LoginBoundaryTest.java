// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.viaproxy;

import io.netty.buffer.ByteBuf;
import io.netty.buffer.Unpooled;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.HexFormat;
import java.util.UUID;
import net.raphimc.vialegacy.protocol.release.r1_6_4tor1_7_2_5.packet.ClientboundPackets1_6_4;
import net.raphimc.vialegacy.protocol.release.r1_6_4tor1_7_2_5.packet.ServerboundPackets1_6_4;

public final class PreNetty164LoginBoundaryTest {
    private static final UUID ID=UUID.fromString("ab9372c1-ede3-43ab-85cf-6c91fa13eee1");
    private static final String NAME="FixtureUser";
    private static final byte[] JOIN=hex("11010000123401ff02c80764656661756c74");
    private static final byte[] OLD_JOIN=hex("0100001234000700640065006600610075006c007401ff0280c8");
    private static final byte[] BRAND=hex("103f084d437c4272616e64000400ffeeab");
    private static final byte[] OLD_BRAND=hex("fa0008004d0043007c004200720061006e0064000400ffeeab");
    private static final byte[] KEEP=hex("050080000001"), OLD_KEEP=hex("0080000001");
    private static int pass;
    private static byte[] hex(String s) {return HexFormat.of().parseHex(s);}
    private static byte[] join(byte[]... parts) {
        int n=0; for(byte[] p:parts)n+=p.length;
        ByteBuffer b=ByteBuffer.allocate(n);for(byte[] p:parts)b.put(p);return b.array();
    }
    private static byte[] str(String s) { byte[] d=s.getBytes(StandardCharsets.UTF_8);return join(new byte[]{(byte)d.length},d); }
    private static byte[] frame(byte[] body) { return join(new byte[]{(byte)body.length},body); }
    private static byte[] profile(String uuid,String name) {return frame(join(new byte[]{2},str(uuid),str(name)));}
    private static byte[] profile() {return profile(ID.toString(),NAME);}
    private static PreNetty164LoginBoundary ready(Integer height) {
        var a=new PreNetty164LoginBoundary(ID,NAME,height);a.observeProfile(profile());return a;
    }
    private static PreNetty164LoginBoundary playing() {var a=ready(128);a.clientbound(JOIN);return a;}
    private static void check(boolean b,String id) {if(!b)throw new AssertionError(id);++pass;System.out.println("PASS "+id);}
    private static boolean rejects(Runnable r) { try {r.run();return false;}catch(IllegalArgumentException e){return true;} }
    private static boolean cb(byte[] p,ClientboundPackets1_6_4 kind) {
        var b=Unpooled.wrappedBuffer(p);try {if(b.readUnsignedByte()!=kind.getId())return false;kind.getPacketReader().accept(null,b);return !b.isReadable();}finally {b.release();}
    }
    private static boolean sb(byte[] p,ServerboundPackets1_6_4 kind) {
        var b=Unpooled.wrappedBuffer(p);try {if(b.readUnsignedByte()!=kind.getId())return false;kind.getPacketReader().accept(null,b);return !b.isReadable();}finally {b.release();}
    }
    public static void main(String[] args) {
        var a=ready(128);
        check(Arrays.equals(a.clientbound(BRAND),OLD_BRAND),"L164-001 exact brand wire before join");
        check(cb(OLD_BRAND,ClientboundPackets1_6_4.CUSTOM_PAYLOAD),"L164-002 official old reader agrees brand boundary");
        check(Arrays.equals(a.clientbound(JOIN),OLD_JOIN),"L164-003 exact join wire with independently supplied height byte");
        check(cb(OLD_JOIN,ClientboundPackets1_6_4.LOGIN),"L164-004 official old reader agrees join boundary");
        check(Arrays.equals(a.clientbound(KEEP),OLD_KEEP),"L164-005 signed keepalive clientbound exact");
        check(cb(OLD_KEEP,ClientboundPackets1_6_4.KEEP_ALIVE),"L164-006 official old reader agrees clientbound keepalive");
        check(Arrays.equals(a.serverboundKeepAlive(OLD_KEEP),KEEP),"L164-007 signed keepalive serverbound exact");
        check(sb(OLD_KEEP,ServerboundPackets1_6_4.KEEP_ALIVE),"L164-008 official old reader agrees serverbound keepalive");
        byte[] alternate=OLD_JOIN.clone();alternate[alternate.length-2]=0;
        check(Arrays.equals(ready(0).clientbound(JOIN),alternate),"L164-009 explicit distinct height byte preserved, not inferred");
        check(rejects(()->ready(null).clientbound(JOIN)),"L164-010 absent height fails closed");
        check(rejects(()->new PreNetty164LoginBoundary(ID,NAME,256)),"L164-011 invalid height rejected");
        check(rejects(()->new PreNetty164LoginBoundary(new UUID(0,0),NAME,128)),"L164-012 zero expected UUID rejected");
        check(rejects(()->new PreNetty164LoginBoundary(ID,NAME,128).observeProfile(profile(new UUID(0,0).toString(),NAME))),"L164-013 zero observed UUID rejected");
        check(rejects(()->new PreNetty164LoginBoundary(ID,NAME,128).observeProfile(profile("ab9372c1-ede3-43ab-85cf-6c91fa13eee2",NAME))),"L164-014 mismatched UUID rejected");
        check(rejects(()->new PreNetty164LoginBoundary(ID,NAME,128).observeProfile(profile(ID.toString(),"OtherUser"))),"L164-015 mismatched name rejected");
        check(rejects(()->new PreNetty164LoginBoundary(ID,NAME,128).clientbound(BRAND)),"L164-016 no old output before profile observation");
        check(rejects(()->ready(128).observeProfile(profile())),"L164-017 duplicate profile rejected");
        check(rejects(()->ready(128).clientbound(KEEP)),"L164-018 keepalive before join rejected");
        check(rejects(()->playing().clientbound(JOIN)),"L164-019 duplicate join rejected");
        check(rejects(()->ready(128).clientbound(hex("0137"))),"L164-020 unknown packet rejected not swallowed");
        var fail=ready(128);check(rejects(()->fail.clientbound(hex("0137")))&&rejects(()->fail.clientbound(JOIN)),"L164-021 failed state cannot resume");
        check(rejects(()->ready(128).clientbound(hex("810037"))),"L164-022 noncanonical frame length rejected");
        check(rejects(()->ready(128).clientbound(join(BRAND,new byte[]{0}))),"L164-023 coalesced suffix rejected");
        check(rejects(()->ready(128).clientbound(Arrays.copyOf(BRAND,BRAND.length-1))),"L164-024 truncated frame rejected");
        byte[] unknown=BRAND.clone();unknown[3]='X';
        check(rejects(()->ready(128).clientbound(unknown)),"L164-025 unstudied plugin channel rejected");
        byte[] invalid=BRAND.clone();invalid[3]=(byte)0xff;
        check(rejects(()->ready(128).clientbound(invalid)),"L164-026 malformed UTF-8 rejected");
        byte[] size=BRAND.clone();size[12]=5;
        check(rejects(()->ready(128).clientbound(size)),"L164-027 plugin payload length mismatch rejected");
        check(rejects(()->playing().serverboundKeepAlive(hex("ff80000001"))),"L164-028 unstudied serverbound packet rejected");
        check(rejects(()->playing().serverboundKeepAlive(hex("008000000100"))),"L164-029 serverbound extra bytes rejected");
        check(rejects(()->ready(128).serverboundKeepAlive(OLD_KEEP)),"L164-030 serverbound keepalive before join rejected");
        check(rejects(()->ready(128).clientbound(hex("ffffffff0f"))),"L164-031 oversized or signed frame rejected");
        check(rejects(()->new PreNetty164LoginBoundary(ID,NAME,128).observeProfile(join(profile(),new byte[]{0}))),"L164-032 login success trailing bytes rejected");
        byte[] dim=JOIN.clone();dim[7]=2;check(rejects(()->ready(128).clientbound(dim)),"L164-033 unsupported dimension rejected");
        byte[] mode=JOIN.clone();mode[6]=4;check(rejects(()->ready(128).clientbound(mode)),"L164-034 unsupported game mode rejected");
        System.out.println("PRENETTY164_LOGIN_BOUNDARY_RESULT passed="+pass+" failed=0 runtime=false");
    }
}

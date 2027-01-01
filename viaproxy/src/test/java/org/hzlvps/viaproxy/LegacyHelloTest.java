// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.viaproxy;

import com.viaversion.viaversion.api.protocol.version.ProtocolVersion;
import com.viaversion.viaversion.api.protocol.version.VersionType;
import net.raphimc.vialegacy.api.LegacyProtocolVersion;
import io.netty.buffer.ByteBuf;
import io.netty.buffer.Unpooled;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.UUID;

public final class LegacyHelloTest {
    private static int count;
    private static final String NAME = "FixtureUser";
    private static final UUID CANONICAL = LegacyHello.offlineId(NAME);
    private static final UUID NIL = new UUID(0, 0);
    private static void check(boolean ok, String test) {
        if (!ok) throw new AssertionError(test);
        count++; System.out.println("PASS " + test);
    }
    private static ByteBuf hello(String name, UUID id) {
        byte[] n = name.getBytes(StandardCharsets.UTF_8);
        return Unpooled.buffer().writeByte(0).writeByte(n.length).writeBytes(n)
            .writeLong(id.getMostSignificantBits()).writeLong(id.getLeastSignificantBits());
    }
    private static void decision(ByteBuf b, String name, UUID id, LegacyHello.Decision d, String test) {
        try {
            int before = b.readerIndex();
            check(LegacyHello.inspect(b, name, id) == d && b.readerIndex() == before, test);
        } finally { b.release(); }
    }
    public static void main(String[] args) {
        ProtocolVersion target = ProtocolVersion.v26_4;
        check(LegacyHello.versions(ProtocolVersion.v1_8,target), "scope-47");
        check(LegacyHello.versions(ProtocolVersion.v1_9,target), "scope-107");
        check(LegacyHello.versions(ProtocolVersion.v1_7_6,target), "scope-5");
        check(LegacyHello.versions(ProtocolVersion.v1_12_2,target), "scope-340");
        check(LegacyHello.versions(ProtocolVersion.v1_13,target), "scope-393");
        check(LegacyHello.versions(ProtocolVersion.v1_19,target), "scope-759");
        check(!LegacyHello.versions(target,target)
            && !LegacyHello.versions(ProtocolVersion.v1_20_5,target)
            && !LegacyHello.versions(ProtocolVersion.v26_4_1,target)
            && !LegacyHello.versions(ProtocolVersion.v1_7_2,target)
            && !LegacyHello.versions(ProtocolVersion.v1_9_1,target)
            && !LegacyHello.versions(ProtocolVersion.v1_19_1,target), "scope-other-versions-denied");
        check(!LegacyHello.versions(ProtocolVersion.v1_8,ProtocolVersion.v26_4_1)
            && !LegacyHello.versions(ProtocolVersion.v1_13,ProtocolVersion.v1_9),
            "scope-wrong-target-version");
        check(LegacyProtocolVersion.r1_4_2.getOriginalVersion() == 47
            && !LegacyHello.versions(LegacyProtocolVersion.r1_4_2,target),
            "scope-real-pre-netty-47-collision-denied");
        check(LegacyProtocolVersion.PROTOCOLS.stream().noneMatch(v -> LegacyHello.versions(v,target)),
            "scope-all-legacy-registered-families-denied");
        ProtocolVersion nonModernTarget = new ProtocolVersion(VersionType.RELEASE_INITIAL,778,-1,"fixture",null);
        check(!LegacyHello.versions(ProtocolVersion.v1_8,nonModernTarget), "scope-pre-netty-target-denied");
        ProtocolVersion snap = new ProtocolVersion(VersionType.RELEASE,47,1,"fixture snapshot",null);
        check(!LegacyHello.versions(snap,target), "scope-snapshot-denied");
        check(!LegacyHello.versions(null,target) && !LegacyHello.versions(ProtocolVersion.v1_8,null)
            && !LegacyHello.versions(ProtocolVersion.unknown,target), "scope-null-and-unknown-denied");
        check(LegacyHello.local(new InetSocketAddress("127.0.0.1", 25565),25565), "scope-exact-target");
        check(!LegacyHello.local(new InetSocketAddress("127.0.0.1", 25566),25565), "scope-wrong-port");
        check(!LegacyHello.local(new InetSocketAddress("0.0.0.0", 25565),25565)
            && !LegacyHello.local(new InetSocketAddress("192.0.2.1",25565),25565), "scope-nonloopback");
        check(!LegacyHello.local(InetSocketAddress.createUnresolved("127.0.0.1",25565),25565), "scope-unresolved");
        check(LegacyHello.configuredLocal(InetSocketAddress.createUnresolved("127.0.0.1",25565),25565)
            && !LegacyHello.configuredLocal(InetSocketAddress.createUnresolved("localhost",25565),25565), "configured-numeric-only");
        decision(hello(NAME,NIL),NAME,CANONICAL,LegacyHello.Decision.NORMALIZE,"nil-detected");
        decision(hello(NAME,CANONICAL),NAME,CANONICAL,LegacyHello.Decision.PRESERVE,"canonical-preserved");
        decision(hello(NAME,UUID.randomUUID()),NAME,CANONICAL,LegacyHello.Decision.PRESERVE,"nonnil-preserved");
        decision(hello(NAME,NIL),"Mismatch",CANONICAL,LegacyHello.Decision.MALFORMED,"name-mismatch");
        decision(hello(NAME,NIL),NAME,UUID.randomUUID(),LegacyHello.Decision.MALFORMED,"existing-profile-mismatch");
        decision(hello("bad name",NIL),"bad name",LegacyHello.offlineId("bad name"),LegacyHello.Decision.MALFORMED,"invalid-name");
        decision(hello(NAME,NIL).writeByte(0),NAME,CANONICAL,LegacyHello.Decision.MALFORMED,"trailing");
        ByteBuf truncated=hello(NAME,NIL);truncated.writerIndex(truncated.writerIndex()-1);
        decision(truncated,NAME,CANONICAL,LegacyHello.Decision.MALFORMED,"truncated");
        ByteBuf overlong=hello(NAME,NIL);overlong.setByte(1,0x80|NAME.length());
        decision(overlong,NAME,CANONICAL,LegacyHello.Decision.MALFORMED,"noncanonical-length");
        decision(Unpooled.buffer().writeByte(1),NAME,CANONICAL,LegacyHello.Decision.NOT_HELLO,"not-hello");
        ByteBuf original=hello(NAME,NIL);
        try {
            ByteBuf copy=LegacyHello.normalizedCopy(original,NAME,CANONICAL);
            try {
                int p=2+NAME.length();
                check(original.getLong(p)==0 && original.getLong(p+8)==0, "source-unchanged");
                check(copy.getLong(p)==CANONICAL.getMostSignificantBits() && copy.getLong(p+8)==CANONICAL.getLeastSignificantBits(), "exact-canonical-uuid");
                check(LegacyHello.inspect(copy,NAME,CANONICAL)==LegacyHello.Decision.PRESERVE, "idempotence");
            } finally {copy.release();}
        } finally {original.release();}
        ByteBuf nonnil=hello(NAME,CANONICAL);
        try {
            boolean denied=false;
            try { LegacyHello.normalizedCopy(nonnil,NAME,CANONICAL); }
            catch (IllegalArgumentException expected) { denied=true; }
            check(denied,"no-rewrite-nonnil");
        } finally {nonnil.release();}
        System.out.println("LEGACY_HELLO_TESTS " + count + "/" + count);
    }
}

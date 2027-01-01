// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.bridge;

import java.io.ByteArrayOutputStream;
import java.io.DataOutputStream;
import java.net.InetAddress;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HexFormat;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicLong;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

import static org.hzlvps.bridge.ForwardingFailure.Reason.*;

/** Dependency-free synthetic wire and state tests. No Minecraft server or credentials. */
public final class ForwardingCoreTest {
    private static final byte[] KEY = HexFormat.of().parseHex(
        "000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f");
    private static final UUID ID = UUID.fromString("11223344-5566-4788-99aa-bbccddeeff00");
    private static final String PLAYER = "FixtureUser";
    private static final int TX = 9001;
    private static final Duration REPLY_TIMEOUT = Duration.ofSeconds(3);
    private static int passed;
    private static int failed;
    @FunctionalInterface interface Case { void execute() throws Exception; }

    public static void main(String[] args) throws Exception {
        test("CORE-001 authenticated v1 preserves properties", () -> {
            VerifiedForwarding v = verify(sign(body(1, "198.51.100.7", ID, PLAYER,
                List.of(new VerifiedForwarding.Property("textures", "sample", "sample-signature"),
                        new VerifiedForwarding.Property("custom", "非真实数据", null)))));
            check(v.address().equals(ModernForwarding.literalAddress("198.51.100.7")));
            check(v.uuid().equals(ID) && v.name().equals(PLAYER));
            check(v.properties().size() == 2);
            check(v.properties().get(0).signature().equals("sample-signature"));
            check(v.properties().get(1).value().equals("非真实数据"));
            check(v.properties().get(1).signature() == null);
            check(!v.toString().contains(PLAYER) && !v.properties().get(0).toString().contains("sample"));
            try { v.properties().clear(); throw new AssertionError("mutable properties"); }
            catch (UnsupportedOperationException expected) { /* immutable */ }
        });
        test("CORE-002 independently generated fixed wire fixture", () -> {
            byte[] fixture = HexFormat.of().parseHex(args[0]);
            VerifiedForwarding v = verify(fixture);
            check(v.name().equals(PLAYER) && v.uuid().equals(ID));
            check(v.address().equals(ModernForwarding.literalAddress("198.51.100.7")));
            check(v.properties().equals(List.of(new VerifiedForwarding.Property("textures","sample","sample-signature"))));
        });
        test("CORE-003 IPv6 numeric literal", () -> {
            VerifiedForwarding v = verify(sign(body(1,"2001:db8::1234",ID,PLAYER,List.of())));
            check(v.address().equals(InetAddress.ofLiteral("2001:db8::1234")));
        });
        test("CORE-004 wrong forwarding MAC", () -> {
            byte[] b = valid(); b[0] ^= 1;
            rejects(INVALID_MAC, () -> verify(b));
        });
        test("CORE-005 tampered forwarding bytes", () -> {
            byte[] b = valid(); b[b.length-1] ^= 1;
            rejects(INVALID_MAC, () -> verify(b));
        });
        test("CORE-006 wrong forwarding key", () -> {
            byte[] other = KEY.clone(); other[0] ^= 1;
            rejects(INVALID_MAC, () -> ModernForwarding.verify(valid(), other, PLAYER, ID));
        });
        test("CORE-007 too-short or null key", () -> {
            rejects(INVALID_CONFIG, () -> ModernForwarding.verify(valid(), new byte[31], PLAYER, ID));
            rejects(INVALID_CONFIG, () -> ModernForwarding.verify(valid(), null, PLAYER, ID));
        });
        test("CORE-008 unsupported v2 v3 v4 and zero", () -> {
            for (int version : new int[]{0,2,3,4,5}) {
                rejects(UNSUPPORTED_VERSION, () -> verify(sign(body(version,"198.51.100.7",ID,PLAYER,List.of()))));
            }
        });
        test("CORE-009 nil UUID rejected", () ->
            rejects(INVALID_IDENTITY, () -> verify(sign(body(1,"198.51.100.7",new UUID(0,0),PLAYER,List.of())))));
        test("CORE-010 mismatched authenticated-context name", () ->
            rejects(IDENTITY_MISMATCH, () -> verify(sign(body(1,"198.51.100.7",ID,"OtherName",List.of())))));
        test("CORE-011 mismatched authenticated-context UUID", () ->
            rejects(IDENTITY_MISMATCH, () -> verify(sign(body(1,"198.51.100.7",new UUID(1,2),PLAYER,List.of())))));
        test("CORE-012 malformed player names", () -> {
            rejects(INVALID_IDENTITY, () -> verify(sign(body(1,"198.51.100.7",ID,"bad name",List.of()))));
            rejects(INVALID_IDENTITY, () -> verify(sign(body(1,"198.51.100.7",ID,"",List.of()))));
            rejects(INVALID_FORMAT, () -> verify(sign(body(1,"198.51.100.7",ID,"0123456789abcdefg",List.of()))));
        });
        test("CORE-013 address parser rejects nonliteral and invalid endpoint values", () -> {
            for (String invalid : List.of("localhost","example.com","127.1","127.000.0.1","127.0.0.256",
                    "127.0.0.1:25565","fe80::1%eth0","[::1]","2001:::1","0.0.0.0","::",
                    "224.1.1.1","ff02::1","::ffff:127.00.0.1")) {
                // Literal validation directly isolates semantics from the forwarding field length.
                rejects(INVALID_IDENTITY, () -> ModernForwarding.literalAddress(invalid));
            }
        });
        test("CORE-014 invalid packet sizes", () -> {
            rejects(INVALID_SIZE, () -> verify(null));
            rejects(INVALID_SIZE, () -> verify(new byte[32]));
            rejects(INVALID_SIZE, () -> verify(new byte[ModernForwarding.MAX_PACKET_BYTES+1]));
        });
        test("CORE-015 invalid/noncanonical/overflow VarInt with valid MAC", () -> {
            for (byte[] b : List.of(new byte[]{(byte)0x81,0}, new byte[]{(byte)0xff,(byte)0xff,(byte)0xff,(byte)0xff,8},
                    new byte[]{(byte)0x80,(byte)0x80,(byte)0x80,(byte)0x80,(byte)0x80}, new byte[]{(byte)0x80})) {
                rejects(INVALID_FORMAT, () -> verify(sign(b)));
            }
        });
        test("CORE-016 invalid UTF-8 with valid MAC", () ->
            rejects(INVALID_FORMAT, () -> verify(sign(new byte[]{1,2,(byte)0xc3,0x28}))));
        test("CORE-017 every authenticated truncated prefix", () -> {
            byte[] complete = body(1,"198.51.100.7",ID,PLAYER,
                List.of(new VerifiedForwarding.Property("textures","sample","sample-signature")));
            for (int n=0;n<complete.length;n++) {
                byte[] partial = sign(Arrays.copyOf(complete,n));
                try { verify(partial); throw new AssertionError("prefix incorrectly accepted " + n); }
                catch (ForwardingFailure expected) { /* fail closed */ }
            }
        });
        test("CORE-018 trailing bytes with a valid MAC", () -> {
            byte[] b=body(1,"198.51.100.7",ID,PLAYER,List.of());
            rejects(INVALID_FORMAT, () -> verify(sign(Arrays.copyOf(b,b.length+1))));
        });
        test("CORE-019 oversized property count", () -> {
            var props = new ArrayList<VerifiedForwarding.Property>();
            for (int i=0;i<ModernForwarding.MAX_PROPERTIES+1;i++) props.add(new VerifiedForwarding.Property("x","y",null));
            rejects(INVALID_FORMAT, () -> verify(sign(body(1,"198.51.100.7",ID,PLAYER,props))));
        });
        test("CORE-020 invalid property signature flag", () -> {
            byte[] b=body(1,"198.51.100.7",ID,PLAYER,List.of(new VerifiedForwarding.Property("x","y",null)));
            b[b.length-1]=2;
            rejects(INVALID_FORMAT, () -> verify(sign(b)));
        });
        test("CORE-021 empty present signature", () -> rejects(INVALID_FORMAT, () ->
            verify(sign(body(1,"198.51.100.7",ID,PLAYER,List.of(new VerifiedForwarding.Property("x","y","")))))));
        test("CORE-022 property value character limit", () -> rejects(INVALID_FORMAT, () ->
            verify(sign(body(1,"198.51.100.7",ID,PLAYER,List.of(new VerifiedForwarding.Property("x","x".repeat(32768),null)))))));
        test("CORE-023 unknown private peer rejected before query", () -> rejects(UNTRUSTED_PEER, () ->
            ForwardingAttempt.begin(InetAddress.ofLiteral("127.0.0.2"),List.of("127.0.0.1"),TX,PLAYER,ID,KEY,REPLY_TIMEOUT,()->0L)));
        test("CORE-024 explicit IPv6 physical peer", () -> {
            try (ForwardingAttempt a = ForwardingAttempt.begin(InetAddress.ofLiteral("::1"),List.of("::1"),TX,
                    PLAYER,ID,KEY,REPLY_TIMEOUT,()->0L)) {
                check(a.response(TX,true,valid()).uuid().equals(ID));
            }
        });
        test("CORE-025 unsafe allowlist configuration fails closed", () -> {
            for (List<String> list : List.of(List.<String>of(),List.of("0.0.0.0"),List.of("localhost"),List.of("127.0.0.0/8"))) {
                rejects(INVALID_CONFIG, () -> ForwardingAttempt.begin(InetAddress.ofLiteral("127.0.0.1"),list,TX,PLAYER,ID,KEY,REPLY_TIMEOUT,()->0L));
            }
        });
        test("CORE-026 transaction mismatch consumes session", () -> {
            try (ForwardingAttempt a=attempt(new AtomicLong())) {
                rejects(TRANSACTION_MISMATCH, () -> a.response(TX+1,true,valid()));
                check(a.state()==ForwardingAttempt.State.REJECTED);
                rejects(INVALID_STATE, () -> a.response(TX,true,valid()));
            }
        });
        test("CORE-027 declined response consumes session", () -> {
            try (ForwardingAttempt a=attempt(new AtomicLong())) {
                rejects(DECLINED, () -> a.response(TX,false,null));
                rejects(INVALID_STATE, () -> a.response(TX,true,valid()));
            }
        });
        test("CORE-028 deadline boundary and duplicate", () -> {
            AtomicLong clock=new AtomicLong(80);
            try (ForwardingAttempt a=attempt(clock)) {
                clock.addAndGet(REPLY_TIMEOUT.toNanos());
                rejects(ForwardingFailure.Reason.TIMEOUT, () -> a.response(TX,true,valid()));
                check(a.state()==ForwardingAttempt.State.REJECTED);
                rejects(INVALID_STATE, () -> a.response(TX,true,valid()));
            }
        });
        test("CORE-029 scheduled expiry without reply", () -> {
            AtomicLong clock=new AtomicLong();
            try (ForwardingAttempt a=attempt(clock)) {
                clock.set(REPLY_TIMEOUT.toNanos()+1);
                rejects(ForwardingFailure.Reason.TIMEOUT,a::checkDeadline);
                check(a.state()==ForwardingAttempt.State.REJECTED);
            }
        });
        test("CORE-030 valid before deadline; duplicate invalidates metadata state", () -> {
            AtomicLong clock=new AtomicLong();
            try (ForwardingAttempt a=attempt(clock)) {
                clock.set(REPLY_TIMEOUT.toNanos()-1); a.checkDeadline();
                check(a.response(TX,true,valid()).uuid().equals(ID));
                check(a.state()==ForwardingAttempt.State.METADATA_VERIFIED_ONLY);
                rejects(INVALID_STATE, () -> a.response(TX,true,valid()));
                check(a.state()==ForwardingAttempt.State.REJECTED);
            }
        });
        test("CORE-031 close denies future response", () -> {
            ForwardingAttempt a=attempt(new AtomicLong());
            a.close();
            check(a.state()==ForwardingAttempt.State.CLOSED);
            rejects(INVALID_STATE, () -> a.response(TX,true,valid()));
        });
        test("CORE-032 defensive key copy across query", () -> {
            byte[] secret=KEY.clone();
            try (ForwardingAttempt a=ForwardingAttempt.begin(InetAddress.ofLiteral("127.0.0.1"),
                    List.of("127.0.0.1"),TX,PLAYER,ID,secret,REPLY_TIMEOUT,()->0L)) {
                Arrays.fill(secret,(byte)0);
                check(a.response(TX,true,valid()).uuid().equals(ID));
            }
        });
        test("CORE-033 failed MAC consumes query", () -> {
            try (ForwardingAttempt a=attempt(new AtomicLong())) {
                byte[] b=valid(); b[0]^=1;
                rejects(INVALID_MAC, () -> a.response(TX,true,b));
                rejects(INVALID_STATE, () -> a.response(TX,true,valid()));
            }
        });
        test("CORE-034 concurrent duplicate response only one verifies", () -> {
            try (ForwardingAttempt a=attempt(new AtomicLong()); var pool=Executors.newFixedThreadPool(8)) {
                byte[] b=valid();
                CountDownLatch start=new CountDownLatch(1);
                var futures=new ArrayList<java.util.concurrent.Future<Boolean>>();
                for (int i=0;i<32;i++) futures.add(pool.submit(()->{
                    start.await();
                    try { a.response(TX,true,b); return true; }
                    catch (ForwardingFailure ex) { check(ex.reason()==INVALID_STATE); return false; }
                }));
                start.countDown();
                int successes=0;
                for (var future:futures) if (future.get(5,TimeUnit.SECONDS)) successes++;
                check(successes==1 && a.state()==ForwardingAttempt.State.REJECTED);
            }
        });
        test("CORE-035 distinct simultaneous attempts keep identity isolated", () -> {
            try (ForwardingAttempt a=attempt(new AtomicLong());
                 ForwardingAttempt other=ForwardingAttempt.begin(InetAddress.ofLiteral("127.0.0.1"),List.of("127.0.0.1"),
                    TX+1,"OtherUser",new UUID(1,4),KEY,REPLY_TIMEOUT,()->0L)) {
                check(a.response(TX,true,valid()).uuid().equals(ID));
                byte[] correct=sign(body(1,"203.0.113.8",new UUID(1,4),"OtherUser",List.of()));
                check(other.response(TX+1,true,correct).uuid().equals(new UUID(1,4)));
                check(a.state()==ForwardingAttempt.State.METADATA_VERIFIED_ONLY);
            }
        });
        test("CORE-036 monotonic clock wraparound", () -> {
            AtomicLong clock=new AtomicLong(Long.MAX_VALUE-10);
            try(ForwardingAttempt a=attempt(clock)) {
                clock.addAndGet(20);
                check(a.response(TX,true,valid()).uuid().equals(ID));
            }
        });
        test("CORE-037 provisional UUID never authorizes game admission", () -> {
            var v=ModernForwarding.verify(valid(),KEY,PLAYER,null);
            check(v.uuid().equals(ID));
            // The parser may recover the signed UUID, but exposes only metadata.
            try (ForwardingAttempt a=ForwardingAttempt.begin(InetAddress.ofLiteral("127.0.0.1"),
                    List.of("127.0.0.1"),TX,PLAYER,null,KEY,REPLY_TIMEOUT,()->0L)) {
                a.response(TX,true,valid());
                check(a.state()==ForwardingAttempt.State.METADATA_VERIFIED_ONLY);
            }
        });
        test("CORE-038 known limit: cross-connection replay remains metadata only", () -> {
            // Velocity v1 MAC does not contain a fresh backend nonce or transaction ID.
            // Document the limitation rather than silently claiming replay protection.
            byte[] recorded=valid();
            try(ForwardingAttempt a=attempt(new AtomicLong());
                ForwardingAttempt b=ForwardingAttempt.begin(InetAddress.ofLiteral("127.0.0.1"),
                    List.of("127.0.0.1"),TX+1,PLAYER,ID,KEY,REPLY_TIMEOUT,()->0L)) {
                a.response(TX,true,recorded);
                b.response(TX+1,true,recorded);
                check(a.state()==ForwardingAttempt.State.METADATA_VERIFIED_ONLY);
                check(b.state()==ForwardingAttempt.State.METADATA_VERIFIED_ONLY);
            }
        });
        System.out.printf("SUMMARY passed=%d failed=%d%n",passed,failed);
        if (failed!=0) System.exit(1);
    }

    private static ForwardingAttempt attempt(AtomicLong clock) throws Exception {
        return ForwardingAttempt.begin(InetAddress.ofLiteral("127.0.0.1"),List.of("127.0.0.1"),
            TX,PLAYER,ID,KEY,REPLY_TIMEOUT,clock::get);
    }
    private static VerifiedForwarding verify(byte[] payload) throws Exception {
        return ModernForwarding.verify(payload,KEY,PLAYER,ID);
    }
    private static byte[] valid() throws Exception { return sign(body(1,"198.51.100.7",ID,PLAYER,List.of())); }
    private static byte[] body(int version,String ip,UUID id,String name,List<VerifiedForwarding.Property> props)
            throws Exception {
        // Fixture producer independent from the production Reader.
        ByteArrayOutputStream raw=new ByteArrayOutputStream();
        try(DataOutputStream out=new DataOutputStream(raw)) {
            varInt(out,version); str(out,ip); out.writeLong(id.getMostSignificantBits()); out.writeLong(id.getLeastSignificantBits());
            str(out,name); varInt(out,props.size());
            for(var prop:props) {
                str(out,prop.name()); str(out,prop.value());
                out.writeBoolean(prop.signature()!=null);
                if(prop.signature()!=null) str(out,prop.signature());
            }
        }
        return raw.toByteArray();
    }
    private static void str(DataOutputStream out,String value)throws Exception {
        byte[] b=value.getBytes(StandardCharsets.UTF_8);varInt(out,b.length);out.write(b);
    }
    private static void varInt(DataOutputStream out,int value)throws Exception {
        do { int b=value&127;value>>>=7;out.writeByte(value==0?b:b|128); } while(value!=0);
    }
    private static byte[] sign(byte[] body)throws Exception {
        Mac m=Mac.getInstance("HmacSHA256");m.init(new SecretKeySpec(KEY,"HmacSHA256"));
        byte[] signature=m.doFinal(body);byte[] all=Arrays.copyOf(signature,signature.length+body.length);
        System.arraycopy(body,0,all,signature.length,body.length);return all;
    }
    private static void check(boolean value) { if(!value) throw new AssertionError("check failed"); }
    private static void rejects(ForwardingFailure.Reason reason,Case c)throws Exception {
        try { c.execute(); throw new AssertionError("expected "+reason); }
        catch(ForwardingFailure f) { if(f.reason()!=reason) throw new AssertionError("expected "+reason+" got "+f.reason()); }
    }
    private static void test(String name,Case c) {
        try { c.execute(); passed++;System.out.println("PASS "+name); }
        catch(Throwable failure) { failed++;System.out.println("FAIL "+name+" "+failure.getClass().getSimpleName()+" "+failure.getMessage()); }
    }
}

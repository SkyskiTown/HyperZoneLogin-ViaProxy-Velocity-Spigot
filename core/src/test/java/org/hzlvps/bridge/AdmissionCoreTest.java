// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.bridge;

import java.time.Duration;
import java.util.Arrays;
import java.util.HexFormat;
import java.util.List;
import java.util.HashSet;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicLong;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;
import static org.hzlvps.bridge.ForwardingFailure.Reason.*;

/** Synthetic identity data only; tests do not indicate real HZL authentication. */
public final class AdmissionCoreTest {
    private static final byte[] KEY = HexFormat.of().parseHex(
        "7359fcab612048e3c60aafe2e5c949e7f6efb36b63ff32ae58a862a527bfba01");
    private static final UUID ID = UUID.fromString("11223344-5566-4788-99aa-bbccddeeff00");
    private static final String SERVER = "test-backend";
    private static final int TX = 1243;
    private static final Duration TIME = Duration.ofSeconds(2);
    private static final List<VerifiedForwarding.Property> PROPS = List.of(
        new VerifiedForwarding.Property("textures", "fiction", "signature"),
        new VerifiedForwarding.Property("other", "测试", null));
    private static int passed, failed;
    @FunctionalInterface interface Case { void run() throws Exception; }

    private static VerifiedForwarding profile() throws ForwardingFailure {
        return profile("198.51.100.8", ID, "FixtureUser", PROPS);
    }
    private static VerifiedForwarding profile(String address, UUID id, String name,
                                               List<VerifiedForwarding.Property> properties) throws ForwardingFailure {
        return new VerifiedForwarding(ModernForwarding.literalAddress(address), id, name, properties);
    }
    private static AdmissionAttempt begin(AtomicLong clock) throws ForwardingFailure {
        return AdmissionAttempt.begin(profile(), SERVER, TX, KEY, TIME, clock::get);
    }
    private static byte[] answer(byte[] request) throws ForwardingFailure {
        return AdmissionProtocol.answer(request, TX, SERVER, profile(), KEY);
    }
    public static void main(String[] args) throws Exception {
        test("ADM-001 fresh challenge authenticates proof only", () -> {
            try (var a = begin(new AtomicLong())) {
                a.response(TX, true, answer(a.request()));
                check(a.state() == AdmissionAttempt.State.PROOF_VERIFIED_ONLY);
            }
        });
        test("ADM-002 same profile and transaction, different socket challenge rejects old proof", () -> {
            try (var a = begin(new AtomicLong()); var b = begin(new AtomicLong())) {
                byte[] proof = answer(a.request());
                a.response(TX, true, proof);
                rejects(INVALID_MAC, () -> b.response(TX, true, proof));
                check(b.state() == AdmissionAttempt.State.REJECTED);
            }
        });
        test("ADM-003 same connection duplicate rejected", () -> {
            try (var a = begin(new AtomicLong())) {
                byte[] proof = answer(a.request());
                a.response(TX, true, proof);
                rejects(INVALID_STATE, () -> a.response(TX, true, proof));
                check(a.state() == AdmissionAttempt.State.REJECTED);
            }
        });
        test("ADM-004 wrong backend name cannot sign", () -> {
            try (var a = begin(new AtomicLong())) {
                rejects(IDENTITY_MISMATCH, () -> AdmissionProtocol.answer(a.request(), TX, "other", profile(), KEY));
            }
        });
        test("ADM-005 wrong event transaction cannot sign", () -> {
            try (var a = begin(new AtomicLong())) {
                rejects(TRANSACTION_MISMATCH, () -> AdmissionProtocol.answer(a.request(), TX+1, SERVER, profile(), KEY));
            }
        });
        test("ADM-006 wrong reply transaction rejects and consumes", () -> {
            try (var a = begin(new AtomicLong())) {
                byte[] proof = answer(a.request());
                rejects(TRANSACTION_MISMATCH, () -> a.response(TX+1, true, proof));
                rejects(INVALID_STATE, () -> a.response(TX, true, proof));
            }
        });
        test("ADM-007 wrong UUID", () -> mismatch(profile("198.51.100.8", new UUID(1, 2), "FixtureUser", PROPS)));
        test("ADM-008 wrong name", () -> mismatch(profile("198.51.100.8", ID, "OtherName", PROPS)));
        test("ADM-009 wrong address", () -> mismatch(profile("198.51.100.9", ID, "FixtureUser", PROPS)));
        test("ADM-010 changed property value", () -> mismatch(profile("198.51.100.8", ID, "FixtureUser",
            List.of(new VerifiedForwarding.Property("textures", "different", "signature"), PROPS.get(1)))));
        test("ADM-011 changed property signature", () -> mismatch(profile("198.51.100.8", ID, "FixtureUser",
            List.of(new VerifiedForwarding.Property("textures", "fiction", "different"), PROPS.get(1)))));
        test("ADM-012 removed signature", () -> mismatch(profile("198.51.100.8", ID, "FixtureUser",
            List.of(new VerifiedForwarding.Property("textures", "fiction", null), PROPS.get(1)))));
        test("ADM-013 property addition", () -> mismatch(profile("198.51.100.8", ID, "FixtureUser",
            List.of(PROPS.get(0), PROPS.get(1), PROPS.get(1)))));
        test("ADM-014 exact property order", () -> mismatch(profile("198.51.100.8", ID, "FixtureUser",
            List.of(PROPS.get(1), PROPS.get(0)))));
        test("ADM-015 wrong key", () -> {
            try (var a = begin(new AtomicLong())) {
                byte[] wrong = KEY.clone(); wrong[0] ^= 1;
                byte[] proof = AdmissionProtocol.answer(a.request(), TX, SERVER, profile(), wrong);
                rejects(INVALID_MAC, () -> a.response(TX, true, proof));
            }
        });
        test("ADM-016 tampered nonce produces different proof", () -> {
            try (var a = begin(new AtomicLong())) {
                byte[] changed = a.request(); changed[6 + SERVER.length()] ^= 1;
                byte[] proof = answer(changed);
                rejects(INVALID_MAC, () -> a.response(TX, true, proof));
            }
        });
        test("ADM-017 tampered profile digest cannot sign", () -> {
            try (var a = begin(new AtomicLong())) {
                byte[] changed = a.request(); changed[changed.length-1] ^= 1;
                rejects(IDENTITY_MISMATCH, () -> answer(changed));
            }
        });
        test("ADM-018 tampered proof", () -> {
            try (var a = begin(new AtomicLong())) {
                byte[] proof = answer(a.request()); proof[0] ^= 1;
                rejects(INVALID_MAC, () -> a.response(TX, true, proof));
            }
        });
        test("ADM-019 unknown response fails closed", () -> {
            try (var a = begin(new AtomicLong())) {
                rejects(DECLINED, () -> a.response(TX, false, null));
                check(a.state() == AdmissionAttempt.State.REJECTED);
            }
        });
        test("ADM-020 all truncated challenge prefixes", () -> {
            try (var a = begin(new AtomicLong())) {
                byte[] request = a.request();
                for (int n=0; n<request.length; n++) {
                    byte[] truncated = Arrays.copyOf(request, n);
                    expectRejection(() -> answer(truncated));
                }
            }
        });
        test("ADM-021 trailing bytes not accepted", () -> {
            try (var a = begin(new AtomicLong())) {
                byte[] request = a.request();
                rejects(INVALID_FORMAT, () -> answer(Arrays.copyOf(request, request.length+1)));
            }
        });
        test("ADM-022 unknown protocol version", () -> {
            try (var a = begin(new AtomicLong())) {
                byte[] request = a.request(); request[0] = 2;
                rejects(UNSUPPORTED_VERSION, () -> answer(request));
            }
        });
        test("ADM-023 invalid target lengths", () -> {
            try (var a = begin(new AtomicLong())) {
                byte[] request = a.request();
                for (byte len : new byte[]{0, 1, 65, -1}) {
                    request[5] = len;
                    rejects(INVALID_FORMAT, () -> answer(request));
                }
            }
        });
        test("ADM-024 invalid proof sizes", () -> {
            for (int n : new int[]{0, 31, 33, 1000}) {
                try (var a = begin(new AtomicLong())) {
                    rejects(INVALID_SIZE, () -> a.response(TX, true, new byte[n]));
                }
            }
        });
        test("ADM-025 deadline expired at exact boundary", () -> {
            AtomicLong clock = new AtomicLong();
            try (var a = begin(clock)) {
                byte[] proof = answer(a.request()); clock.set(TIME.toNanos());
                rejects(TIMEOUT, () -> a.response(TX, true, proof));
            }
        });
        test("ADM-026 scheduled deadline and closed state", () -> {
            AtomicLong clock = new AtomicLong();
            try (var a = begin(clock)) {
                clock.set(TIME.toNanos()+1);
                rejects(TIMEOUT, a::checkDeadline);
                rejects(INVALID_STATE, a::request);
            }
        });
        test("ADM-027 invalid clock rollback", () -> {
            AtomicLong clock = new AtomicLong(1);
            try (var a = begin(clock)) {
                clock.set(0);
                rejects(TIMEOUT, a::request);
            }
        });
        test("ADM-028 no response after close", () -> {
            var a = begin(new AtomicLong());
            byte[] proof = answer(a.request()); a.close();
            rejects(INVALID_STATE, () -> a.response(TX, true, proof));
            check(a.state() == AdmissionAttempt.State.CLOSED);
        });
        test("ADM-029 invalid and zero keys", () -> {
            for (byte[] key : new byte[][]{null, new byte[31], new byte[32], new byte[33]}) {
                rejects(INVALID_CONFIG, () -> AdmissionAttempt.begin(profile(), SERVER, TX, key, TIME, System::nanoTime));
            }
        });
        test("ADM-030 invalid config", () -> {
            for (String target : List.of("", "server/name", "a".repeat(65), "a b")) {
                rejects(INVALID_CONFIG, () -> AdmissionAttempt.begin(profile(), target, TX, KEY, TIME, System::nanoTime));
            }
            rejects(INVALID_CONFIG, () -> AdmissionAttempt.begin(profile(), SERVER, -1, KEY, TIME, System::nanoTime));
            rejects(INVALID_CONFIG, () -> AdmissionAttempt.begin(profile(), SERVER, TX, KEY, Duration.ZERO, System::nanoTime));
            rejects(INVALID_CONFIG, () -> AdmissionAttempt.begin(profile(), SERVER, TX, KEY, Duration.ofSeconds(11), System::nanoTime));
        });
        test("ADM-031 malformed Unicode property", () -> {
            var p = profile("198.51.100.8", ID, "FixtureUser", List.of(new VerifiedForwarding.Property("a", "\uD800", null)));
            rejects(INVALID_FORMAT, () -> AdmissionAttempt.begin(p, SERVER, TX, KEY, TIME, System::nanoTime));
        });
        test("ADM-032 request defensive copy", () -> {
            try (var a = begin(new AtomicLong())) {
                byte[] first = a.request(); byte[] second = a.request(); first[0] ^= 1;
                check(!Arrays.equals(first, second)); check(Arrays.equals(second, a.request()));
                a.response(TX, true, answer(second));
            }
        });
        test("ADM-033 1024 distinct sampled challenges", () -> {
            var seen = new HashSet<String>();
            for (int i=0; i<1024; i++) try (var a = begin(new AtomicLong())) {
                check(seen.add(HexFormat.of().formatHex(a.request())));
            }
        });
        test("ADM-034 concurrent duplicate responses cannot both pass", () -> {
            try (var a = begin(new AtomicLong()); var pool = Executors.newFixedThreadPool(2)) {
                byte[] proof = answer(a.request()); CountDownLatch go = new CountDownLatch(1);
                java.util.concurrent.Callable<Boolean> task = () -> {
                    go.await();
                    try { a.response(TX, true, proof); return true; }
                    catch (ForwardingFailure expected) { return false; }
                };
                var f = pool.submit(task); var g = pool.submit(task); go.countDown();
                check(f.get(5, TimeUnit.SECONDS) != g.get(5, TimeUnit.SECONDS));
                check(a.state() == AdmissionAttempt.State.REJECTED);
            }
        });
        test("ADM-035 independent Python HMAC and profile digest vector", () -> {
            check(args.length == 1);
            String[] fields = args[0].split(":");
            byte[] request = HexFormat.of().parseHex(fields[0]);
            byte[] expected = HexFormat.of().parseHex(fields[1]);
            check(Arrays.equals(expected, answer(request)));
        });
        System.out.printf("ADMISSION passed=%d failed=%d%n", passed, failed);
        if (failed != 0) throw new AssertionError("admission suite failed");
    }
    private static void mismatch(VerifiedForwarding p) throws Exception {
        try (var a = begin(new AtomicLong())) {
            rejects(IDENTITY_MISMATCH, () -> AdmissionProtocol.answer(a.request(), TX, SERVER, p, KEY));
        }
    }
    private static void check(boolean result) {
        if (!result) throw new AssertionError("check failed");
    }
    private static void rejects(ForwardingFailure.Reason reason, Case c) throws Exception {
        try { c.run(); } catch (ForwardingFailure f) { check(f.reason() == reason); return; }
        throw new AssertionError("expected rejection " + reason);
    }
    private static void expectRejection(Case c) throws Exception {
        try { c.run(); } catch (ForwardingFailure f) { return; }
        throw new AssertionError("expected rejection");
    }
    private static void test(String name, Case c) {
        try { c.run(); passed++; System.out.println("PASS " + name); }
        catch (Exception | AssertionError f) { failed++; System.out.println("FAIL " + name + ": " + f); }
    }
}

// SPDX-License-Identifier: AGPL-3.0-or-later
package org.hzlvps.velocity;

import com.velocitypowered.api.event.player.ServerLoginPluginMessageEvent;
import com.velocitypowered.api.proxy.ServerConnection;
import com.velocitypowered.api.proxy.messages.MinecraftChannelIdentifier;
import com.velocitypowered.api.proxy.server.ServerInfo;
import java.io.IOException;
import java.lang.reflect.Proxy;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.HexFormat;
import org.hzlvps.bridge.AdmissionProtocol;
import org.hzlvps.bridge.ForwardingFailure;

/** Actual pinned Velocity API event classes, synthetic connection/configuration only. */
public final class VelocityAdmissionTest {
    private static final String HEX = "7359fcab612048e3c60aafe2e5c949e7f6efb36b63ff32ae58a862a527bfba01";
    private static final byte[] FORWARD_KEY = "fixture-forwarding-key-only-not-real-1234".getBytes(StandardCharsets.US_ASCII);
    private static final String BODY = "backend=test-backend\naddress=127.0.0.1\nport=25566\nkey=" + HEX + "\n";
    private static int passed, failed;
    @FunctionalInterface interface Case { void run() throws Exception; }
    private static Path file;

    public static void main(String[] args) throws Exception {
        file = Path.of(args[0]).resolve("synthetic.conf");
        test("VEL-001 pinned target config", () -> {
            try (var config = load(BODY, FORWARD_KEY)) {
                check(config.target().equals("test-backend"));
                check(config.matches(info("test-backend", "127.0.0.1", 25566)));
                check(Arrays.equals(config.keyCopy(FORWARD_KEY), HexFormat.of().parseHex(HEX)));
            }
        });
        test("VEL-002 target name mismatch", () -> {
            try (var config = load(BODY, FORWARD_KEY)) { check(!config.matches(info("wrong", "127.0.0.1", 25566))); }
        });
        test("VEL-003 target address mismatch", () -> {
            try (var config = load(BODY, FORWARD_KEY)) { check(!config.matches(info("test-backend", "127.0.0.2", 25566))); }
        });
        test("VEL-004 target port mismatch", () -> {
            try (var config = load(BODY, FORWARD_KEY)) { check(!config.matches(info("test-backend", "127.0.0.1", 25567))); }
        });
        test("VEL-005 no hostnames or wildcard target", () -> {
            try (var config = load(BODY, FORWARD_KEY)) { check(!config.matches(info("test-backend", "localhost", 25566))); }
            rejects(() -> load(BODY.replace("127.0.0.1", "0.0.0.0"), FORWARD_KEY));
            rejects(() -> load(BODY.replace("127.0.0.1", "localhost"), FORWARD_KEY));
        });
        test("VEL-006 duplicate or unknown config field", () -> {
            rejects(() -> load(BODY + "backend=other\n", FORWARD_KEY));
            rejects(() -> load(BODY + "extra=value\n", FORWARD_KEY));
        });
        test("VEL-007 absent/invalid key and invalid port", () -> {
            rejects(() -> load(BODY.replace("key=" + HEX + "\n", ""), FORWARD_KEY));
            rejects(() -> load(BODY.replace(HEX, "0".repeat(64)), FORWARD_KEY));
            rejects(() -> load(BODY.replace(HEX, "a".repeat(63)), FORWARD_KEY));
            rejects(() -> load(BODY.replace("25566", "65536"), FORWARD_KEY));
        });
        test("VEL-008 obvious forwarding key reuse rejected", () -> {
            rejects(() -> load(BODY, HexFormat.of().parseHex(HEX)));
            rejects(() -> load(BODY, HEX.getBytes(StandardCharsets.US_ASCII)));
            rejects(() -> load(BODY, new byte[32]));
        });
        test("VEL-009 recheck forwarding key after config load", () -> {
            try (var config = load(BODY, FORWARD_KEY)) {
                rejects(() -> config.keyCopy(HexFormat.of().parseHex(HEX)));
                rejects(() -> config.keyCopy(new byte[12]));
            }
        });
        test("VEL-010 config close erases access", () -> {
            var config = load(BODY, FORWARD_KEY);
            config.close();
            rejects(() -> config.keyCopy(FORWARD_KEY));
            check(!config.matches(info("test-backend", "127.0.0.1", 25566)));
        });
        test("VEL-011 admission event denied when disabled, even if pre-filled reply", () -> {
            var event = event(AdmissionProtocol.CHANNEL);
            event.setResult(ServerLoginPluginMessageEvent.ResponseResult.reply(new byte[32]));
            AdmissionResponder.handle(event, null, null);
            check(!event.getResult().isAllowed());
        });
        test("VEL-012 unrelated channel left untouched", () -> {
            var event = event("test:unrelated");
            byte[] answer = {4, 2};
            event.setResult(ServerLoginPluginMessageEvent.ResponseResult.reply(answer));
            AdmissionResponder.handle(event, null, null);
            check(event.getResult().isAllowed() && Arrays.equals(event.getResult().getResponse(), answer));
        });
        test("VEL-013 configured but no actual Velocity runtime cannot sign", () -> {
            try (var config = load(BODY, FORWARD_KEY)) {
                var event = event(AdmissionProtocol.CHANNEL);
                event.setResult(ServerLoginPluginMessageEvent.ResponseResult.reply(new byte[32]));
                AdmissionResponder.handle(event, null, config);
                check(!event.getResult().isAllowed());
            }
        });
        test("VEL-014 malformed and oversized configuration", () -> {
            rejects(() -> load(BODY + "bad\n", FORWARD_KEY));
            rejects(() -> load(BODY + "#".repeat(2049), FORWARD_KEY));
            rejects(() -> load(BODY.replace("test-backend", "bad target"), FORWARD_KEY));
        });
        test("VEL-015 defensive configuration key copy", () -> {
            try (var config = load(BODY, FORWARD_KEY)) {
                byte[] key = config.keyCopy(FORWARD_KEY); key[0] ^= 1;
                check(Arrays.equals(config.keyCopy(FORWARD_KEY), HexFormat.of().parseHex(HEX)));
            }
        });
        System.out.printf("VELOCITY_API passed=%d failed=%d%n", passed, failed);
        if (failed != 0) throw new AssertionError("Velocity API suite failed");
    }

    private static AdmissionConfig load(String body, byte[] forwardingKey) throws Exception {
        Files.writeString(file, body);
        return AdmissionConfig.load(file, forwardingKey);
    }
    private static ServerInfo info(String name, String host, int port) {
        return new ServerInfo(name, InetSocketAddress.createUnresolved(host, port));
    }
    private static ServerLoginPluginMessageEvent event(String channel) {
        ServerConnection connection = (ServerConnection) Proxy.newProxyInstance(
            ServerConnection.class.getClassLoader(), new Class<?>[]{ServerConnection.class},
            (proxy, method, args) -> { throw new AssertionError("Unexpected synthetic connection access"); });
        return new ServerLoginPluginMessageEvent(connection, MinecraftChannelIdentifier.from(channel), new byte[0], 42);
    }
    private static void check(boolean condition) { if (!condition) throw new AssertionError("check failed"); }
    private static void rejects(Case c) throws Exception {
        try { c.run(); } catch (IOException | ForwardingFailure expected) { return; }
        throw new AssertionError("expected rejection");
    }
    private static void test(String name, Case c) {
        try { c.run(); passed++; System.out.println("PASS " + name); }
        catch (Exception | AssertionError | LinkageError f) { failed++; System.out.println("FAIL " + name + ": " + f); }
    }
}

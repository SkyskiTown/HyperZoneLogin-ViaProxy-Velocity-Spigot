// SPDX-License-Identifier: AGPL-3.0-or-later
package org.hzlvps.velocity;

import java.io.IOException;
import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HexFormat;
import java.util.Map;
import com.velocitypowered.api.proxy.server.ServerInfo;
import org.hzlvps.bridge.AdmissionProtocol;
import org.hzlvps.bridge.ForwardingFailure;
import org.hzlvps.bridge.ModernForwarding;

/** Strict, explicit one-backend configuration. No defaults or automatic secrets. */
final class AdmissionConfig implements AutoCloseable {
    private final String target;
    private final InetAddress address;
    private final int port;
    private final byte[] key;
    private boolean closed;

    private AdmissionConfig(String target, InetAddress address, int port, byte[] key) {
        this.target = target;
        this.address = address;
        this.port = port;
        this.key = key.clone();
    }

    static AdmissionConfig load(Path path, byte[] forwardingKey) throws IOException, ForwardingFailure {
        if (!Files.isRegularFile(path, LinkOption.NOFOLLOW_LINKS)) throw new IOException("Invalid config file");
        byte[] data;
        try (var in = Files.newInputStream(path, LinkOption.NOFOLLOW_LINKS)) { data = in.readNBytes(2049); }
        try {
            if (data.length > 2048) throw new IOException("Invalid config size");
            for (byte b : data) if (b < 0 || (b < 32 && b != '\n' && b != '\r')) throw new IOException("Invalid config encoding");
            Map<String,String> fields = new HashMap<>();
            for (String line : new String(data, StandardCharsets.US_ASCII).split("\\R")) {
                if (line.isBlank() || line.startsWith("#")) continue;
                int eq = line.indexOf('=');
                if (eq <= 0 || fields.putIfAbsent(line.substring(0, eq), line.substring(eq+1)) != null) {
                    throw new IOException("Invalid config fields");
                }
            }
            if (!fields.keySet().equals(java.util.Set.of("backend", "address", "port", "key"))) {
                throw new IOException("Invalid config fields");
            }
            String name = fields.get("backend");
            AdmissionProtocol.validateTarget(name);
            InetAddress address = ModernForwarding.literalAddress(fields.get("address"));
            if (!fields.get("port").matches("[1-9][0-9]{0,4}")) throw new IOException("Invalid port");
            int port = Integer.parseInt(fields.get("port"));
            if (port > 65535) throw new IOException("Invalid port");
            String hex = fields.get("key");
            if (!hex.matches("[0-9a-fA-F]{64}")) throw new IOException("Invalid admission key");
            byte[] key = HexFormat.of().parseHex(hex);
            try {
                AdmissionProtocol.validateKey(key);
                validateIndependentKey(key, forwardingKey);
                return new AdmissionConfig(name, address, port, key);
            } finally {
                Arrays.fill(key, (byte)0);
            }
        } finally { Arrays.fill(data, (byte)0); }
    }

    private static void validateIndependentKey(byte[] key, byte[] forwardingKey) throws IOException {
        if (forwardingKey == null || forwardingKey.length < 32 || forwardingKey.length > 1024) {
            throw new IOException("Invalid forwarding key");
        }
        int nonzero = 0;
        for (byte b : forwardingKey) nonzero |= b;
        if (nonzero == 0 || MessageDigest.isEqual(key, forwardingKey)) throw new IOException("Keys must be independent");
        String hex = HexFormat.of().formatHex(key);
        String text = new String(forwardingKey, StandardCharsets.US_ASCII).strip();
        if (hex.equalsIgnoreCase(text)) throw new IOException("Keys must be independent");
        // This rejects obvious reuse, but cannot establish independent entropy.
    }

    String target() { return target; }
    synchronized boolean matches(ServerInfo info) {
        if (closed || info == null || !target.equals(info.getName())) return false;
        InetSocketAddress actual = info.getAddress();
        try {
            return actual.getPort() == port
                && address.equals(ModernForwarding.literalAddress(actual.getHostString()))
                && (actual.isUnresolved() || address.equals(actual.getAddress()));
        } catch (ForwardingFailure f) { return false; }
    }

    synchronized byte[] keyCopy(byte[] currentForwardingKey) throws IOException {
        if (closed) throw new IOException("Config closed");
        validateIndependentKey(key, currentForwardingKey);
        return key.clone();
    }
    @Override public synchronized void close() { closed = true; Arrays.fill(key, (byte)0); }
}

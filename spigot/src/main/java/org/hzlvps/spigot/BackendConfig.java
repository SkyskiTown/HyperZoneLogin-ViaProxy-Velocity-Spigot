// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.spigot;

import java.io.IOException;
import java.net.InetAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.Arrays;
import java.util.HashMap;
import java.util.HexFormat;
import java.util.Map;
import java.util.Set;
import org.hzlvps.bridge.AdmissionProtocol;
import org.hzlvps.bridge.ForwardingFailure;
import org.hzlvps.bridge.ModernForwarding;

/** Initial implementation is restricted to an explicit same-host loopback peer. */
final class BackendConfig implements AutoCloseable {
    private final String target, peer;
    private final InetAddress peerAddress;
    private final byte[] forwardingKey, admissionKey;
    private boolean closed;

    private BackendConfig(String target, String peer, InetAddress peerAddress, byte[] forwarding, byte[] admission) {
        this.target = target; this.peer = peer; this.peerAddress = peerAddress;
        this.forwardingKey = forwarding.clone(); this.admissionKey = admission.clone();
    }

    static BackendConfig load(Path path) throws IOException, ForwardingFailure {
        if (!Files.isRegularFile(path, LinkOption.NOFOLLOW_LINKS)) throw new IOException("Missing or invalid configuration");
        byte[] data;
        try (var in = Files.newInputStream(path, LinkOption.NOFOLLOW_LINKS)) { data = in.readNBytes(4097); }
        try {
            if (data.length > 4096) throw new IOException("Invalid configuration size");
            for (byte b : data) if (b < 0 || (b < 32 && b != '\r' && b != '\n')) throw new IOException("Invalid configuration encoding");
            Map<String,String> fields = new HashMap<>();
            for (String line : new String(data, StandardCharsets.US_ASCII).split("\\R")) {
                if (line.isBlank() || line.startsWith("#")) continue;
                int eq = line.indexOf('=');
                if (eq <= 0 || fields.putIfAbsent(line.substring(0, eq), line.substring(eq+1)) != null) throw new IOException("Invalid configuration fields");
            }
            if (!fields.keySet().equals(Set.of("backend", "peer", "forwarding-key", "admission-key"))) throw new IOException("Invalid configuration fields");
            String target = fields.get("backend");
            AdmissionProtocol.validateTarget(target);
            String peer = fields.get("peer");
            InetAddress address = ModernForwarding.literalAddress(peer);
            if (!address.isLoopbackAddress()) throw new IOException("Only same-host loopback scoped testing supported");
            String forwardText = fields.get("forwarding-key"), admissionText = fields.get("admission-key");
            if (!forwardText.matches("(?:[0-9a-fA-F]{2}){32,1024}") || !admissionText.matches("[0-9a-fA-F]{64}")) throw new IOException("Invalid key format");
            byte[] forwarding = HexFormat.of().parseHex(forwardText), admission = HexFormat.of().parseHex(admissionText);
            try {
                AdmissionProtocol.validateKey(admission);
                int nonzero = 0;
                for (byte b : forwarding) nonzero |= b;
                if (nonzero == 0 || MessageDigest.isEqual(forwarding, admission)
                    || admissionText.equalsIgnoreCase(new String(forwarding, StandardCharsets.US_ASCII).strip())) {
                    throw new IOException("Invalid or reused keys");
                }
                return new BackendConfig(target, peer, address, forwarding, admission);
            } finally {
                Arrays.fill(forwarding, (byte)0); Arrays.fill(admission, (byte)0);
            }
        } finally { Arrays.fill(data, (byte)0); }
    }
    String target() { return target; }
    String peer() { return peer; }
    synchronized boolean permits(InetAddress address) { return !closed && peerAddress.equals(address); }
    synchronized byte[] forwardingCopy() throws IOException {
        if (closed) throw new IOException("Configuration closed");
        return forwardingKey.clone();
    }
    synchronized byte[] admissionCopy() throws IOException {
        if (closed) throw new IOException("Configuration closed");
        return admissionKey.clone();
    }
    @Override public synchronized void close() {
        closed = true; Arrays.fill(forwardingKey, (byte)0); Arrays.fill(admissionKey, (byte)0);
    }
}

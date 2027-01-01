// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.viaproxy;

import com.viaversion.viaversion.api.protocol.version.ProtocolVersion;
import com.viaversion.viaversion.api.protocol.version.VersionType;
import io.netty.buffer.ByteBuf;
import java.nio.charset.StandardCharsets;
import java.util.UUID;
import java.net.InetSocketAddress;
import java.net.SocketAddress;

/** Pure, narrowly versioned wire-format correction, not authentication. */
final class LegacyHello {
    enum Decision { NOT_HELLO, PRESERVE, NORMALIZE, MALFORMED }

    private static boolean releasedNetty(ProtocolVersion version) {
        return version != null && version.isKnown() && !version.isSnapshot()
            && version.getVersionType() == VersionType.RELEASE;
    }

    static boolean versions(ProtocolVersion client, ProtocolVersion server) {
        // Actual 0012-A2 wire evidence on both Velocity candidates. Distinguish
        // release framing type before comparing the numeric ID (pre-Netty 47
        // is Minecraft 1.4.2, not the modern VarInt-framed 1.8 family).
        if (!releasedNetty(client) || !releasedNetty(server)
            || server.getOriginalVersion() != 778) return false;
        return switch (client.getOriginalVersion()) {
            case 5, 47, 107, 340, 393, 759 -> true;
            default -> false;
        };
    }

    static boolean local(SocketAddress address, int port) {
        return address instanceof InetSocketAddress a
            && (port == 0 || a.getPort() == port)
            && a.getPort() > 0 && !a.isUnresolved()
            && a.getAddress().getHostAddress().equals("127.0.0.1");
    }

    static boolean configuredLocal(SocketAddress address, int port) {
        // Config parsers may store a numeric address unresolved. Never resolve
        // a hostname here, and still require an independently resolved actual
        // physical remote socket via local() at the write boundary.
        return address instanceof InetSocketAddress a
            && (port == 0 || a.getPort() == port) && a.getPort() > 0
            && a.getHostString().equals("127.0.0.1")
            && (a.isUnresolved() || local(a, port));
    }

    static UUID offlineId(String name) {
        return UUID.nameUUIDFromBytes(("OfflinePlayer:" + name).getBytes(StandardCharsets.UTF_8));
    }

    static boolean validName(String name) {
        return name != null && name.matches("[A-Za-z0-9_]{1,16}");
    }

    static Decision inspect(ByteBuf b, String expected, UUID existingOffline) {
        int i = b.readerIndex(), len = b.readableBytes();
        if (len == 0 || b.getUnsignedByte(i) != 0) return Decision.NOT_HELLO;
        if (len < 19 || len > 34 || !validName(expected)
            || !offlineId(expected).equals(existingOffline)) return Decision.MALFORMED;
        int n = b.getUnsignedByte(i + 1);
        // A permitted name is ASCII and at most 16 bytes, so the canonical
        // length VarInt must fit one byte. No trailing data or overlong fields.
        if (n != expected.length() || len != 2 + n + 16) return Decision.MALFORMED;
        for (int j = 0; j < n; j++)
            if (b.getUnsignedByte(i + 2 + j) != expected.charAt(j)) return Decision.MALFORMED;
        int p = i + 2 + n;
        return b.getLong(p) == 0 && b.getLong(p + 8) == 0
            ? Decision.NORMALIZE : Decision.PRESERVE;
    }

    /** Returns a new buffer only; never changes the caller's original bytes. */
    static ByteBuf normalizedCopy(ByteBuf b, String expected, UUID existingOffline) {
        if (inspect(b, expected, existingOffline) != Decision.NORMALIZE)
            throw new IllegalArgumentException("not a validated missing UUID");
        ByteBuf copy = b.copy();
        int offset = copy.readerIndex() + 2 + expected.length();
        copy.setLong(offset, existingOffline.getMostSignificantBits());
        copy.setLong(offset + 8, existingOffline.getLeastSignificantBits());
        return copy;
    }
}

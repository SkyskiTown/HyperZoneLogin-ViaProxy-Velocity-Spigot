// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.bridge;

import java.net.InetAddress;
import java.nio.ByteBuffer;
import java.nio.charset.CharacterCodingException;
import java.nio.charset.CodingErrorAction;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.UUID;
import java.util.regex.Pattern;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

import static org.hzlvps.bridge.ForwardingFailure.Reason.*;

/**
 * Independent implementation of the documented Velocity modern forwarding wire format v1.
 * Format reference: PaperMC/Velocity 3d6e969, PlayerDataForwarding and ProtocolUtils.
 * This is deliberately NOT a login plugin, authentication decision or replay-prevention service.
 */
public final class ModernForwarding {
    public static final int REQUESTED_VERSION = 1;
    static final int MAC_BYTES = 32;
    public static final int MAX_PACKET_BYTES = 262_144;
    public static final int MAX_PROPERTIES = 64;
    private static final int PROPERTY_DATA_BYTES = 98_301;
    private static final int PROPERTY_DATA_CHARS = 32_767;
    private static final Pattern NAME = Pattern.compile("[A-Za-z0-9_]{1,16}");
    private static final UUID NIL_UUID = new UUID(0, 0);
    private ModernForwarding() {}

    /** The secret must be a sufficiently long, randomly generated deployment secret, not a password. */
    static void validateSecret(byte[] secret) throws ForwardingFailure {
        if (secret == null || secret.length < 32 || secret.length > 1024) {
            throw new ForwardingFailure(INVALID_CONFIG);
        }
    }

    /** Accept numeric addresses only. No host resolution, zone IDs or bracketed endpoint syntax. */
    public static InetAddress literalAddress(String address) throws ForwardingFailure {
        if (address == null || address.isEmpty() || address.length() > 45) {
            throw new ForwardingFailure(INVALID_IDENTITY);
        }
        if (address.indexOf(':') < 0) {
            String[] fields = address.split("\\.", -1);
            if (fields.length != 4) throw new ForwardingFailure(INVALID_IDENTITY);
            for (String field : fields) {
                if (field.isEmpty() || field.length() > 3
                    || (field.length() > 1 && field.charAt(0) == '0')) {
                    throw new ForwardingFailure(INVALID_IDENTITY);
                }
                int n = 0;
                for (int i = 0; i < field.length(); i++) {
                    char c = field.charAt(i);
                    if (c < '0' || c > '9') throw new ForwardingFailure(INVALID_IDENTITY);
                    n = n * 10 + c - '0';
                }
                if (n > 255) throw new ForwardingFailure(INVALID_IDENTITY);
            }
        } else {
            for (int i = 0; i < address.length(); i++) {
                char c = address.charAt(i);
                if (!(c == ':' || c == '.' || (c >= '0' && c <= '9')
                    || (c >= 'A' && c <= 'F') || (c >= 'a' && c <= 'f'))) {
                    throw new ForwardingFailure(INVALID_IDENTITY);
                }
            }
            // IPv6 with a dotted tail must also have a strict four-octet tail.
            if (address.indexOf('.') >= 0) {
                literalAddress(address.substring(address.lastIndexOf(':') + 1));
            }
        }
        final InetAddress ip;
        try {
            ip = InetAddress.ofLiteral(address);
        } catch (IllegalArgumentException e) {
            throw new ForwardingFailure(INVALID_IDENTITY);
        }
        if (ip.isAnyLocalAddress() || ip.isMulticastAddress()) {
            throw new ForwardingFailure(INVALID_IDENTITY);
        }
        return ip;
    }

    static void validateExpected(String name, UUID expectedUuid) throws ForwardingFailure {
        if (name == null || !NAME.matcher(name).matches()
            || NIL_UUID.equals(expectedUuid)) {
            throw new ForwardingFailure(INVALID_CONFIG);
        }
    }

    /**
     * Check MAC before interpreting any fields. The peer and login transaction must be
     * independently verified by ForwardingAttempt, and authenticated admission is a separate gate.
     * expectedUuid is optional only for an explicitly provisional login context.
     */
    public static VerifiedForwarding verify(byte[] payload, byte[] secret,
                                             String expectedName, UUID expectedUuid)
            throws ForwardingFailure {
        validateSecret(secret);
        validateExpected(expectedName, expectedUuid);
        if (payload == null || payload.length <= MAC_BYTES || payload.length > MAX_PACKET_BYTES) {
            throw new ForwardingFailure(INVALID_SIZE);
        }
        byte[] wire = payload.clone();
        byte[] supplied = Arrays.copyOf(wire, MAC_BYTES);
        byte[] calculated;
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(secret, "HmacSHA256"));
            mac.update(wire, MAC_BYTES, wire.length - MAC_BYTES);
            calculated = mac.doFinal();
        } catch (GeneralSecurityException e) {
            throw new ForwardingFailure(INVALID_CONFIG);
        }
        if (!MessageDigest.isEqual(supplied, calculated)) {
            throw new ForwardingFailure(INVALID_MAC);
        }

        Reader r = new Reader(ByteBuffer.wrap(wire, MAC_BYTES, wire.length - MAC_BYTES).slice());
        if (r.varInt() != REQUESTED_VERSION) throw new ForwardingFailure(UNSUPPORTED_VERSION);
        InetAddress ip = literalAddress(r.string(45, 45));
        UUID uuid = new UUID(r.longValue(), r.longValue());
        String name = r.string(16, 16);
        if (NIL_UUID.equals(uuid) || !NAME.matcher(name).matches()) {
            throw new ForwardingFailure(INVALID_IDENTITY);
        }
        if (!expectedName.equals(name) || (expectedUuid != null && !expectedUuid.equals(uuid))) {
            throw new ForwardingFailure(IDENTITY_MISMATCH);
        }
        int count = r.varInt();
        if (count > MAX_PROPERTIES) throw new ForwardingFailure(INVALID_FORMAT);
        var properties = new ArrayList<VerifiedForwarding.Property>(count);
        for (int i = 0; i < count; i++) {
            String key = r.string(192, 64);
            if (key.isEmpty() || key.codePoints().anyMatch(Character::isISOControl)) {
                throw new ForwardingFailure(INVALID_FORMAT);
            }
            String value = r.string(PROPERTY_DATA_BYTES, PROPERTY_DATA_CHARS);
            int flag = r.u8();
            if (flag != 0 && flag != 1) throw new ForwardingFailure(INVALID_FORMAT);
            String signature = flag == 1 ? r.string(PROPERTY_DATA_BYTES, PROPERTY_DATA_CHARS) : null;
            if (flag == 1 && signature.isEmpty()) throw new ForwardingFailure(INVALID_FORMAT);
            properties.add(new VerifiedForwarding.Property(key, value, signature));
        }
        if (r.buffer.hasRemaining()) throw new ForwardingFailure(INVALID_FORMAT);
        return new VerifiedForwarding(ip, uuid, name, properties);
    }

    private static final class Reader {
        final ByteBuffer buffer;
        Reader(ByteBuffer buffer) { this.buffer = buffer; }
        int u8() throws ForwardingFailure {
            if (buffer.remaining() < 1) throw new ForwardingFailure(INVALID_FORMAT);
            return Byte.toUnsignedInt(buffer.get());
        }
        long longValue() throws ForwardingFailure {
            if (buffer.remaining() < Long.BYTES) throw new ForwardingFailure(INVALID_FORMAT);
            return buffer.getLong();
        }
        int varInt() throws ForwardingFailure {
            long value = 0;
            for (int i = 0; i < 5; i++) {
                int b = u8();
                value |= (long)(b & 0x7F) << (7 * i);
                if ((b & 0x80) == 0) {
                    if (value > Integer.MAX_VALUE || (i > 0 && (b & 0x7F) == 0)) {
                        throw new ForwardingFailure(INVALID_FORMAT);
                    }
                    return (int)value;
                }
            }
            throw new ForwardingFailure(INVALID_FORMAT);
        }
        String string(int bytesCap, int charsCap) throws ForwardingFailure {
            int size = varInt();
            if (size > bytesCap || size > buffer.remaining()) {
                throw new ForwardingFailure(INVALID_FORMAT);
            }
            ByteBuffer slice = buffer.slice();
            slice.limit(size);
            final String result;
            try {
                result = StandardCharsets.UTF_8.newDecoder()
                    .onMalformedInput(CodingErrorAction.REPORT)
                    .onUnmappableCharacter(CodingErrorAction.REPORT).decode(slice).toString();
            } catch (CharacterCodingException e) {
                throw new ForwardingFailure(INVALID_FORMAT);
            }
            if (result.length() > charsCap) throw new ForwardingFailure(INVALID_FORMAT);
            buffer.position(buffer.position() + size);
            return result;
        }
    }
}

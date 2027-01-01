// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.bridge;

import java.nio.ByteBuffer;
import java.nio.CharBuffer;
import java.nio.charset.CharacterCodingException;
import java.nio.charset.CodingErrorAction;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.Arrays;
import java.util.regex.Pattern;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import static org.hzlvps.bridge.ForwardingFailure.Reason.*;

/** Independent challenge-response wire protocol, not an authentication authority. */
public final class AdmissionProtocol {
    public static final String CHANNEL = "hzlvps:admission_v1";
    private static final byte VERSION = 1;
    private static final int HASH_BYTES = 32;
    private static final int FIXED_BYTES = 1 + 4 + 1 + 2 * HASH_BYTES;
    private static final Pattern SERVER = Pattern.compile("[a-zA-Z0-9_-]{1,64}");
    private static final byte[] PROOF_DOMAIN = "HZLVPS/admission/proof/v1\0".getBytes(StandardCharsets.US_ASCII);
    private static final byte[] PROFILE_DOMAIN = "HZLVPS/admission/profile/v1\0".getBytes(StandardCharsets.US_ASCII);

    private AdmissionProtocol() {}

    public static void validateKey(byte[] key) throws ForwardingFailure {
        // Independent 256-bit deployment key; this check cannot measure entropy.
        if (key == null || key.length != HASH_BYTES) throw new ForwardingFailure(INVALID_CONFIG);
        int nonzero = 0;
        for (byte b : key) nonzero |= b;
        if (nonzero == 0) throw new ForwardingFailure(INVALID_CONFIG);
    }

    public static void validateTarget(String server) throws ForwardingFailure {
        if (server == null || !SERVER.matcher(server).matches()) throw new ForwardingFailure(INVALID_CONFIG);
    }

    static byte[] challenge(int transactionId, String target, byte[] nonce, VerifiedForwarding profile)
            throws ForwardingFailure {
        validateTarget(target);
        if (transactionId < 0 || nonce == null || nonce.length != HASH_BYTES) {
            throw new ForwardingFailure(INVALID_CONFIG);
        }
        byte[] id = target.getBytes(StandardCharsets.US_ASCII);
        return ByteBuffer.allocate(FIXED_BYTES + id.length).put(VERSION).putInt(transactionId)
            .put((byte)id.length).put(id).put(nonce).put(profileDigest(profile)).array();
    }

    /**
     * Called ONLY by the trusted proxy after independently checking the same live
     * HyperZoneLogin session. Do not expose this method as a client-facing signing service.
     * Both target and transaction originate from the actual backend login event.
     */
    public static byte[] answer(byte[] request, int transactionId, String actualTarget,
                                VerifiedForwarding authenticatedProfile, byte[] key)
            throws ForwardingFailure {
        validateKey(key);
        validateTarget(actualTarget);
        if (request == null || request.length < FIXED_BYTES + 1 || request.length > FIXED_BYTES + 64) {
            throw new ForwardingFailure(INVALID_SIZE);
        }
        byte[] wire = request.clone();
        ByteBuffer b = ByteBuffer.wrap(wire);
        if (b.get() != VERSION) throw new ForwardingFailure(UNSUPPORTED_VERSION);
        if (transactionId < 0 || b.getInt() != transactionId) {
            throw new ForwardingFailure(TRANSACTION_MISMATCH);
        }
        int len = Byte.toUnsignedInt(b.get());
        if (len < 1 || len > 64 || wire.length != FIXED_BYTES + len) {
            throw new ForwardingFailure(INVALID_FORMAT);
        }
        byte[] target = new byte[len];
        b.get(target);
        if (!Arrays.equals(target, actualTarget.getBytes(StandardCharsets.US_ASCII))) {
            throw new ForwardingFailure(IDENTITY_MISMATCH);
        }
        b.position(b.position() + HASH_BYTES);
        byte[] expected = new byte[HASH_BYTES];
        b.get(expected);
        if (!MessageDigest.isEqual(expected, profileDigest(authenticatedProfile))) {
            throw new ForwardingFailure(IDENTITY_MISMATCH);
        }
        return mac(wire, key);
    }

    static byte[] mac(byte[] request, byte[] key) throws ForwardingFailure {
        validateKey(key);
        try {
            Mac h = Mac.getInstance("HmacSHA256");
            h.init(new SecretKeySpec(key, "HmacSHA256"));
            h.update(PROOF_DOMAIN);
            return h.doFinal(request);
        } catch (GeneralSecurityException e) {
            throw new ForwardingFailure(INVALID_CONFIG);
        }
    }

    /** Bind the complete exact forwarded identity, including ordered properties and null signatures. */
    private static byte[] profileDigest(VerifiedForwarding p) throws ForwardingFailure {
        if (p == null) throw new ForwardingFailure(INVALID_IDENTITY);
        ModernForwarding.validateExpected(p.name(), p.uuid());
        if (p.address().isAnyLocalAddress() || p.address().isMulticastAddress()
            || p.properties().size() > ModernForwarding.MAX_PROPERTIES) {
            throw new ForwardingFailure(INVALID_IDENTITY);
        }
        try {
            MessageDigest d = MessageDigest.getInstance("SHA-256");
            d.update(PROFILE_DOMAIN);
            byte[] address = p.address().getAddress();
            putInt(d, address.length);
            d.update(address);
            d.update(ByteBuffer.allocate(16).putLong(p.uuid().getMostSignificantBits())
                .putLong(p.uuid().getLeastSignificantBits()).array());
            putString(d, p.name(), 16);
            putInt(d, p.properties().size());
            int budget = ModernForwarding.MAX_PACKET_BYTES;
            for (VerifiedForwarding.Property prop : p.properties()) {
                if (prop.name().isEmpty() || prop.name().length() > 64
                    || prop.name().codePoints().anyMatch(Character::isISOControl)) {
                    throw new ForwardingFailure(INVALID_FORMAT);
                }
                budget -= putString(d, prop.name(), 64);
                budget -= putString(d, prop.value(), 32_767);
                d.update((byte)(prop.signature() == null ? 0 : 1));
                if (prop.signature() != null) {
                    if (prop.signature().isEmpty()) throw new ForwardingFailure(INVALID_FORMAT);
                    budget -= putString(d, prop.signature(), 32_767);
                }
                if (budget < 0) throw new ForwardingFailure(INVALID_SIZE);
            }
            return d.digest();
        } catch (NoSuchAlgorithmException e) {
            throw new ForwardingFailure(INVALID_CONFIG);
        }
    }

    private static int putString(MessageDigest d, String s, int charCap) throws ForwardingFailure {
        if (s.length() > charCap) throw new ForwardingFailure(INVALID_SIZE);
        try {
            ByteBuffer bytes = StandardCharsets.UTF_8.newEncoder()
                .onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT)
                .encode(CharBuffer.wrap(s));
            int length = bytes.remaining();
            putInt(d, length);
            d.update(bytes);
            return length;
        } catch (CharacterCodingException e) {
            throw new ForwardingFailure(INVALID_FORMAT);
        }
    }
    private static void putInt(MessageDigest d, int value) {
        d.update(ByteBuffer.allocate(4).putInt(value).array());
    }
}

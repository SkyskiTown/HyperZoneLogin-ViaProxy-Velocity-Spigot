// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.viaproxy;

import com.viaversion.viaversion.api.protocol.version.ProtocolVersion;
import com.viaversion.viaversion.api.protocol.version.VersionType;
import com.viaversion.viaversion.protocols.v26_3to26_4.crypto.SessionKeys26_4;
import com.viaversion.viaversion.protocols.v26_3to26_4.provider.ConnectionOptionsProvider;
import net.raphimc.netminecraft.netty.crypto.AESEncryption;
import net.raphimc.netminecraft.packet.impl.login.C2SLoginKeyPacket;
import net.raphimc.netminecraft.packet.impl.login.S2CLoginHelloPacket;

import javax.crypto.Cipher;
import java.security.GeneralSecurityException;
import java.security.interfaces.XECPublicKey;
import java.security.spec.NamedParameterSpec;

/** C6I: isolated per-hop interoperability; delegates all cryptography to the pinned library. */
final class HopKeyBinding {
    static boolean release(ProtocolVersion v, int protocol) {
        return v != null && v.isKnown() && !v.isSnapshot()
            && v.getVersionType() == VersionType.RELEASE && v.getOriginalVersion() == protocol;
    }

    static boolean versions(ProtocolVersion frontend, ProtocolVersion backend) {
        return release(frontend, 779) && release(backend, 778);
    }

    static boolean fixtureName(String name) {
        return "FixtureUser".equals(name) || "FixturePeer".equals(name);
    }

    static final class Exchange {
        final C2SLoginKeyPacket response;
        final AESEncryption encryption;
        Exchange(C2SLoginKeyPacket response, AESEncryption encryption) {
            this.response = response;
            this.encryption = encryption;
        }
    }

    static Exchange prepare(ProtocolVersion frontend, ProtocolVersion backend, String name,
                            S2CLoginHelloPacket challenge) throws GeneralSecurityException {
        // Never downgrade an authentication-requesting peer or negotiate an
        // external account. The server challenge, salt, key and name are intact.
        if (!versions(frontend, backend) || !fixtureName(name) || challenge == null
            || challenge.authenticate || !SessionKeys26_4.DEFAULT_SERVER_NAME.equals(challenge.serverId)
            || challenge.nonce != null || challenge.publicKey == null || challenge.publicKey.length != 44)
            throw new GeneralSecurityException("unsupported isolated key exchange");
        var peer = SessionKeys26_4.decodePublicKey(challenge.publicKey);
        if (!(peer instanceof XECPublicKey xec)
            || !(xec.getParams() instanceof NamedParameterSpec spec)
            || !NamedParameterSpec.X25519.getName().equals(spec.getName()))
            throw new GeneralSecurityException("unsupported isolated peer key");
        var local = SessionKeys26_4.createKeyPair();
        // This exchange terminates on the actual 778 connection, NOT on the
        // independent 779 frontend. Do not alter either negotiated version.
        var keys = SessionKeys26_4.create(false, local, name, peer, challenge.serverId,
            backend.getOriginalVersion(), challenge.salt, challenge.authenticate);
        var response = new C2SLoginKeyPacket();
        response.publicKey = local.getPublic().getEncoded();
        response.signature = keys.integrityDigest();
        return new Exchange(response, new AESEncryption(
            keys.clientboundCipher(Cipher.DECRYPT_MODE), keys.serverboundCipher(Cipher.ENCRYPT_MODE)));
    }

    /** Connection-local one-shot invariant. The official options provider alone activates encryption. */
    static final class Gate {
        private enum Phase { NEW, PENDING, APPLYING, FINISHED, FAILED }
        private Phase phase = Phase.NEW;
        private AESEncryption expected;

        boolean clean(AESEncryption pending, AESEncryption inbound, AESEncryption outbound) {
            return phase == Phase.NEW && pending == null && inbound == null && outbound == null;
        }

        boolean begin(AESEncryption value) {
            if (phase != Phase.NEW || value == null) return false;
            expected = value;
            phase = Phase.PENDING;
            return true;
        }

        boolean options(byte options, AESEncryption pending, AESEncryption inbound, AESEncryption outbound) {
            int encryption = ConnectionOptionsProvider.ENCRYPTION & 0xff;
            int compression = ConnectionOptionsProvider.COMPRESSION & 0xff;
            int bits = options & 0xff;
            if (bits == 0 || (bits & ~(encryption | compression)) != 0
                || phase == Phase.FINISHED || phase == Phase.FAILED) return false;
            // Compression-only options are still processed by ViaProxy; the
            // login success gate below will require activated encryption.
            if ((bits & encryption) == 0) return true;
            if (phase != Phase.PENDING || pending != expected || inbound != null || outbound != null)
                return false;
            phase = Phase.APPLYING;
            return true;
        }

        boolean finish(AESEncryption pending, AESEncryption inbound, AESEncryption outbound) {
            if (phase != Phase.APPLYING || expected == null || pending != null
                || inbound != null || outbound != expected) return false;
            phase = Phase.FINISHED;
            expected = null;
            return true;
        }

        void fail() { phase = Phase.FAILED; expected = null; }
    }
}

// SPDX-License-Identifier: AGPL-3.0-or-later
import com.viaversion.viaversion.protocols.v26_3to26_4.crypto.SessionKeys26_4;
import com.velocitypowered.proxy.crypto.SessionKeyExchange;

import java.security.MessageDigest;
import java.security.SecureRandom;

/**
 * Offline diagnostic only: compare two pinned libraries with ephemeral keys.
 * No sockets, key/digest serialization, real accounts, or production traffic.
 */
class VersionBindingEvidence {
    public static void main(String[] args) throws Exception {
        if (args.length != 0) throw new IllegalArgumentException("no runtime options");
        var random = new SecureRandom();
        int checks = 0, failures = 0;
        final String fixtureName = "FixtureUser";
        final String fixtureServerId = SessionKeys26_4.DEFAULT_SERVER_NAME;
        for (int round = 1; round <= 3; round++) {
            var client = SessionKeys26_4.createKeyPair();
            var server = SessionKeyExchange.generateKeyPair(random);
            long salt = random.nextLong();
            for (int sender : new int[] {778, 779}) {
                for (int receiver : new int[] {778, 779}) {
                    var via = SessionKeys26_4.create(false, client, fixtureName,
                            server.getPublic(), fixtureServerId, sender, salt, false);
                    var velocity = SessionKeyExchange.deriveServerSide(server,
                            fixtureServerId, client.getPublic(), fixtureName, receiver,
                            salt, false);
                    boolean match = MessageDigest.isEqual(via.integrityDigest(),
                            velocity.integrityDigest());
                    boolean expected = sender == receiver;
                    checks++;
                    if (match != expected) failures++;
                    System.out.printf("VERSION_BINDING round=%d sender=%d receiver=%d match=%b expected=%b%n",
                            round, sender, receiver, match, expected);
                }
            }
        }
        System.out.printf("VERSION_BINDING_RESULT checked=%d failed=%d%n", checks, failures);
        if (failures != 0) System.exit(1);
    }
}

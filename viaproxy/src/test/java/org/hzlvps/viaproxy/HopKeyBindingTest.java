// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.viaproxy;

import com.viaversion.viaversion.api.protocol.version.ProtocolVersion;
import com.viaversion.viaversion.protocols.v26_3to26_4.crypto.SessionKeys26_4;
import com.viaversion.viaversion.protocols.v26_3to26_4.provider.ConnectionOptionsProvider;
import net.raphimc.netminecraft.packet.impl.login.S2CLoginHelloPacket;

import java.security.GeneralSecurityException;

public final class HopKeyBindingTest {
    private static int count;
    private static final ProtocolVersion CLIENT = ProtocolVersion.v26_4_1, SERVER = ProtocolVersion.v26_4;

    private static void check(boolean ok, String label) {
        if (!ok) throw new AssertionError(label);
        count++;
        System.out.println("PASS " + label);
    }

    private static S2CLoginHelloPacket challenge(boolean auth) {
        return new S2CLoginHelloPacket(SessionKeys26_4.createSalt(), SessionKeys26_4.DEFAULT_SERVER_NAME,
            SessionKeys26_4.createKeyPair().getPublic().getEncoded(), auth);
    }

    private static boolean rejected(ProtocolVersion client, ProtocolVersion server, String name, S2CLoginHelloPacket hello) {
        try {
            HopKeyBinding.prepare(client, server, name, hello);
            return false;
        } catch (GeneralSecurityException expected) { return true; }
    }

    public static void main(String[] args) throws Exception {
        check(HopKeyBinding.versions(CLIENT, SERVER), "binding-exact-pair");
        check(!HopKeyBinding.versions(SERVER, SERVER), "binding-native-unchanged");
        check(!HopKeyBinding.versions(SERVER, CLIENT), "binding-reverse-unchanged");
        check(!HopKeyBinding.versions(CLIENT, CLIENT), "binding-future-native-unchanged");
        check(!HopKeyBinding.versions(ProtocolVersion.v1_20_5, SERVER), "binding-old-unchanged");
        check(!HopKeyBinding.versions(null, SERVER) && !HopKeyBinding.versions(CLIENT, null)
            && !HopKeyBinding.versions(ProtocolVersion.unknown, SERVER), "binding-unresolved-unchanged");
        check(HopKeyBinding.fixtureName("FixtureUser") && HopKeyBinding.fixtureName("FixturePeer")
            && !HopKeyBinding.fixtureName("OtherUser") && !HopKeyBinding.fixtureName(null), "binding-fixed-synthetic-names");
        check(rejected(CLIENT,SERVER,"FixtureUser",challenge(true)), "binding-external-auth-request-refused");
        check(rejected(CLIENT,SERVER,"OtherUser",challenge(false)), "binding-nonfixture-refused");
        check(rejected(SERVER,SERVER,"FixtureUser",challenge(false)), "binding-native-preparation-refused");
        check(rejected(CLIENT,SERVER,"FixtureUser",null), "binding-null-challenge-refused");
        var wrongServer=challenge(false); wrongServer.serverId="other";
        check(rejected(CLIENT,SERVER,"FixtureUser",wrongServer), "binding-unexpected-server-id-refused");
        var wrongNonce=challenge(false); wrongNonce.nonce=new byte[1];
        check(rejected(CLIENT,SERVER,"FixtureUser",wrongNonce), "binding-old-challenge-refused");
        var wrongKey=challenge(false); wrongKey.publicKey=new byte[43];
        check(rejected(CLIENT,SERVER,"FixtureUser",wrongKey), "binding-wrong-public-key-size-refused");
        wrongKey.publicKey=new byte[44];
        check(rejected(CLIENT,SERVER,"FixtureUser",wrongKey), "binding-invalid-public-key-refused");
        var hello=challenge(false);
        var one=HopKeyBinding.prepare(CLIENT,SERVER,"FixtureUser",hello);
        var two=HopKeyBinding.prepare(CLIENT,SERVER,"FixtureUser",hello);
        check(one.response.publicKey.length==44 && one.response.signature.length>0 && one.encryption!=null,
            "binding-real-library-response");
        check(!java.util.Arrays.equals(one.response.publicKey,two.response.publicKey)
            && one.encryption!=two.encryption, "binding-fresh-per-connection-keys");
        var g=new HopKeyBinding.Gate();
        var e=one.encryption; var other=two.encryption;
        byte enc=ConnectionOptionsProvider.ENCRYPTION, comp=ConnectionOptionsProvider.COMPRESSION;
        check(g.clean(null,null,null) && !g.clean(e,null,null) && !g.clean(null,e,null)
            && !g.clean(null,null,e), "binding-insist-clean-initial-state");
        check(!g.options(enc,null,null,null), "binding-encryption-before-challenge-refused");
        check(!g.finish(null,null,null), "binding-plaintext-success-refused");
        check(g.options(comp,null,null,null), "binding-compression-only-delegated");
        check(!g.options((byte)0,null,null,null) && !g.options((byte)0x80,null,null,null),
            "binding-invalid-options-refused");
        check(g.begin(e) && !g.clean(null,null,null) && !g.begin(other), "binding-one-shot-challenge");
        check(!g.finish(null,null,e), "binding-no-options-finish-refused");
        check(!g.options(enc,other,null,null) && !g.options(enc,e,e,null)
            && !g.options(enc,e,null,e), "binding-wrong-pending-or-premature-cipher-refused");
        check(g.options((byte)(enc|comp),e,null,null), "binding-original-encryption-options-delegated");
        check(!g.options(enc,e,null,null), "binding-repeated-encryption-option-refused");
        check(!g.finish(e,null,e) && !g.finish(null,e,e)
            && !g.finish(null,null,other) && !g.finish(null,null,null), "binding-exact-activation-required");
        check(g.finish(null,null,e) && !g.finish(null,null,e) && !g.begin(other), "binding-complete-once");
        var failed=new HopKeyBinding.Gate(); failed.begin(e); failed.fail();
        check(!failed.options(enc,e,null,null) && !failed.finish(null,null,e)
            && !failed.begin(other), "binding-failed-state-terminal");
        System.out.println("HOP_KEY_BINDING_TESTS "+count+"/"+count);
    }
}

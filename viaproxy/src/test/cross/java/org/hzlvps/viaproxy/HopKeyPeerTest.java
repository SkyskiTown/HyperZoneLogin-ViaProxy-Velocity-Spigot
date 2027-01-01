// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.viaproxy;

import com.viaversion.viaversion.api.protocol.version.ProtocolVersion;
import com.viaversion.viaversion.protocols.v26_3to26_4.crypto.SessionKeys26_4;
import com.velocitypowered.proxy.crypto.SessionKeyExchange;
import net.raphimc.netminecraft.packet.impl.login.S2CLoginHelloPacket;

import javax.crypto.Cipher;
import javax.crypto.spec.IvParameterSpec;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.util.Arrays;

/** Real independent pinned receiving library, ephemeral synthetic exchanges only. */
public final class HopKeyPeerTest {
    static int n;
    static void check(boolean ok, String label) {
        if (!ok) throw new AssertionError(label);
        n++; System.out.println("PASS "+label);
    }
    public static void main(String[] args) throws Exception {
        var random=new SecureRandom();
        var serverId=SessionKeys26_4.DEFAULT_SERVER_NAME;
        for(int round=1;round<=3;round++){
            var name=round==2?"FixturePeer":"FixtureUser";
            var peer=SessionKeyExchange.generateKeyPair(random);
            long salt=random.nextLong();
            var challenge=new S2CLoginHelloPacket(salt,serverId,peer.getPublic().getEncoded(),false);
            var exchange=HopKeyBinding.prepare(ProtocolVersion.v26_4_1,ProtocolVersion.v26_4,name,challenge);
            var clientKey=SessionKeyExchange.parsePublicKey(exchange.response.publicKey);
            var receiver=SessionKeyExchange.deriveServerSide(peer,serverId,clientKey,name,778,salt,false);
            var wrong=SessionKeyExchange.deriveServerSide(peer,serverId,clientKey,name,779,salt,false);
            var wrongSalt=SessionKeyExchange.deriveServerSide(peer,serverId,clientKey,name,778,salt^1,false);
            var wrongName=SessionKeyExchange.deriveServerSide(peer,serverId,clientKey,"OtherFixture",778,salt,false);
            var proof=exchange.response.signature;
            var changed=proof.clone(); changed[0]^=1;
            check(MessageDigest.isEqual(receiver.integrityDigest(),proof),"peer-778-proof-"+round);
            check(!MessageDigest.isEqual(wrong.integrityDigest(),proof),"peer-779-mismatch-"+round);
            check(!MessageDigest.isEqual(wrongSalt.integrityDigest(),proof),"peer-salt-mismatch-"+round);
            check(!MessageDigest.isEqual(wrongName.integrityDigest(),proof),"peer-name-mismatch-"+round);
            check(!MessageDigest.isEqual(receiver.integrityDigest(),changed),"peer-tampered-proof-"+round);
            var message=new byte[96]; random.nextBytes(message);
            // Independent receiving library supplies native keys and IVs.
            Cipher out=Cipher.getInstance("AES/CFB8/NoPadding");
            out.init(Cipher.ENCRYPT_MODE,receiver.serverToClient(),new IvParameterSpec(receiver.serverToClientIv()));
            byte[] encrypted=out.doFinal(message), plain=new byte[message.length];
            int read=exchange.encryption.decrypt(encrypted,0,encrypted.length,plain,0);
            check(read==message.length&&Arrays.equals(plain,message),"peer-native-to-proxy-cipher-"+round);
            Cipher in=Cipher.getInstance("AES/CFB8/NoPadding");
            in.init(Cipher.DECRYPT_MODE,receiver.clientToServer(),new IvParameterSpec(receiver.clientToServerIv()));
            byte[] sent=new byte[message.length];
            int wrote=exchange.encryption.encrypt(message,0,message.length,sent,0);
            check(wrote==message.length&&Arrays.equals(in.doFinal(sent),message),"peer-proxy-to-native-cipher-"+round);
        }
        System.out.println("HOP_KEY_PEER_TESTS "+n+"/"+n);
    }
}

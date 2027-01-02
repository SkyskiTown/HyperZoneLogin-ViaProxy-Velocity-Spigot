// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.bridge;

import java.util.Arrays;
import java.util.HexFormat;

public final class ClientVersionMetadataTest {
    private static int count;
    private static final byte[] KEY = new byte[32], NONCE=new byte[32], PROOF=new byte[32];
    static {Arrays.fill(KEY,(byte)0x12);Arrays.fill(NONCE,(byte)0x23);Arrays.fill(PROOF,(byte)0x34);}
    private static final ClientVersionMetadata.Info INFO=new ClientVersionMetadata.Info(47,"1.8.x",778,"26.4");
    private static void check(boolean ok,String name){if(!ok)throw new AssertionError(name);count++;System.out.println("PASS VM-"+name);}
    private static boolean rejects(Runnable r){try{r.run();return false;}catch(IllegalArgumentException e){return true;}}
    public static void main(String[] args){
        byte[] q=ClientVersionMetadata.challenge("FixtureUser",NONCE),a=ClientVersionMetadata.answerFront(q,"FixtureUser",INFO,KEY);
        check(ClientVersionMetadata.challengeName(q).equals("FixtureUser"),"01 challenge name");
        check(ClientVersionMetadata.verifyFront(q,a,KEY).equals(INFO),"02 valid upstream metadata");
        check(HexFormat.of().formatHex(a).equals(args[0]),"03 independent Python fixed HMAC vector");
        check(!Arrays.equals(ClientVersionMetadata.challenge("FixtureUser"),ClientVersionMetadata.challenge("FixtureUser")),"04 independent nonces");
        check(rejects(()->ClientVersionMetadata.answerFront(q,"OtherUser",INFO,KEY)),"05 wrong name");
        check(rejects(()->ClientVersionMetadata.verifyFront(ClientVersionMetadata.challenge("FixtureUser"),a,KEY)),"06 replay rejected");
        byte[] broken=a.clone();broken[3]^=1;check(rejects(()->ClientVersionMetadata.verifyFront(q,broken,KEY)),"07 tampered protocol");
        check(rejects(()->ClientVersionMetadata.verifyFront(q,a,new byte[32])),"08 zero key");
        check(rejects(()->ClientVersionMetadata.verifyFront(q,a,Arrays.copyOf(KEY,31))),"09 bad key length");
        check(rejects(()->ClientVersionMetadata.verifyFront(q,Arrays.copyOf(a,a.length+1),KEY)),"10 extra response");
        check(rejects(()->ClientVersionMetadata.verifyFront(q,null,KEY)),"11 no answer");
        check(rejects(()->ClientVersionMetadata.challengeName(Arrays.copyOf(q,q.length+1))),"12 extra challenge");
        check(rejects(()->ClientVersionMetadata.challenge("invalid name")),"13 invalid username");
        check(rejects(()->new ClientVersionMetadata.Info(47,"1.8\nfake",778,"26.4")),"14 invalid display label");
        check(rejects(()->new ClientVersionMetadata.Info(47,"1.8.x",779,"26.4.1")),"15 wrong target");
        byte[] r=ClientVersionMetadata.appendBackend(PROOF,INFO,KEY);
        check(Arrays.equals(ClientVersionMetadata.backendProof(r),PROOF),"16 original proof remains unchanged");
        check(INFO.equals(ClientVersionMetadata.readBackend(r,KEY)),"17 authenticated backend metadata");
        check(HexFormat.of().formatHex(r).equals(args[1]),"18 independent backend MAC vector");
        check(ClientVersionMetadata.readBackend(PROOF,KEY)==null,"19 missing metadata unknown");
        check(Arrays.equals(PROOF,ClientVersionMetadata.appendBackend(PROOF,null,KEY)),"20 absent metadata original response");
        byte[] swapped=r.clone();swapped[0]^=1;check(ClientVersionMetadata.readBackend(swapped,KEY)==null,"21 different proof replay rejected");
        byte[] altered=r.clone();altered[35]^=1;check(ClientVersionMetadata.readBackend(altered,KEY)==null,"22 corrupt metadata unknown");
        check(rejects(()->ClientVersionMetadata.backendProof(new byte[31])),"23 short proof rejected");
        check(rejects(()->ClientVersionMetadata.backendProof(new byte[ClientVersionMetadata.MAX_RESPONSE+1])),"24 excessive envelope rejected");
        check("1.8.x".equals(ClientVersionMetadata.value(INFO,"client_version"))&&"47".equals(ClientVersionMetadata.value(INFO,"client_protocol"))&&"26.4".equals(ClientVersionMetadata.value(INFO,"server_version")),"25 placeholders exact");
        check("unknown".equals(ClientVersionMetadata.value(null,"client_version"))&&ClientVersionMetadata.value(INFO,"bad")==null,"26 unknown not translated guess");
        check(ClientVersionMetadata.readBackend(a,KEY)==null,"27 front and backend domains separate");
        check("User".equals(ClientVersionMetadata.challengeName(ClientVersionMetadata.challenge("User",NONCE))),"28 exact alternate username");
        System.out.println("VERSION_METADATA_RESULT passed="+count+" failed=0");
    }
}

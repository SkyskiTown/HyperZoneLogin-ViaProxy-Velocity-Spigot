// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.bridge;

import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.util.Arrays;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;

/** Display-only, authenticated metadata. It is never an admission or identity authority. */
public final class ClientVersionMetadata {
    public static final String FRONT_CHANNEL = "hzlvps:client_version_v1";
    public static final String BACK_CHANNEL = "hzlvps:admission_version_v1";
    public static final int PROOF = 32;
    public static final int MAX_RESPONSE = 32 + 1 + 4 + 1 + 64 + 4 + 1 + 64 + 32;
    private static final byte FORMAT = 1;
    private static final byte[] FRONT = "HZLVPS/version/frontend/v1\0".getBytes(StandardCharsets.US_ASCII);
    private static final byte[] BACK = "HZLVPS/version/backend/v1\0".getBytes(StandardCharsets.US_ASCII);
    private static final SecureRandom RANDOM = new SecureRandom();
    private ClientVersionMetadata() {}

    /** Only modern release protocol family observations supported in this checkpoint. */
    public record Info(int protocol, String version, int targetProtocol, String targetVersion) {
        public Info {
            if (protocol < 4 || targetProtocol != 778 || !"26.4".equals(targetVersion)
                    || !label(version)) throw invalid();
        }
    }
    private static boolean label(String value) {
        return value != null && value.matches("[0-9][0-9A-Za-z. -]{0,63}");
    }
    private static boolean name(String value) {
        return value != null && value.matches("[A-Za-z0-9_]{1,16}");
    }
    private static IllegalArgumentException invalid() { return new IllegalArgumentException("Invalid version metadata"); }
    private static byte[] ascii(String text) { return text.getBytes(StandardCharsets.US_ASCII); }
    private static void writeText(ByteBuffer b, String s) { byte[] in=ascii(s); b.put((byte)in.length).put(in); }
    private static String readText(ByteBuffer b) {
        int n=b.get()&255;
        if(n<1||n>64||n>b.remaining()) throw invalid();
        byte[] value=new byte[n];b.get(value);
        for(byte x:value) if(x<32||x>126) throw invalid();
        return new String(value,StandardCharsets.US_ASCII);
    }
    private static byte[] encode(Info info) {
        var b=ByteBuffer.allocate(1+4+1+info.version().length()+4+1+info.targetVersion().length());
        b.put(FORMAT).putInt(info.protocol());writeText(b,info.version());
        b.putInt(info.targetProtocol());writeText(b,info.targetVersion());return b.array();
    }
    private static Info decode(byte[] body) {
        if (body == null || body.length < 12 || body.length > MAX_RESPONSE-2*PROOF) throw invalid();
        try {
            ByteBuffer b=ByteBuffer.wrap(body);
            if(b.get()!=FORMAT) throw invalid();
            var result=new Info(b.getInt(),readText(b),b.getInt(),readText(b));
            if(b.hasRemaining()) throw invalid();
            return result;
        } catch (java.nio.BufferUnderflowException e) {throw invalid();}
    }
    public static void requireKey(byte[] key) {
        if(key==null||key.length!=PROOF)throw invalid();
        int bits=0;for(byte x:key)bits|=x;if(bits==0)throw invalid();
    }
    private static byte[] mac(byte[] domain,byte[] context,byte[] body,byte[] key) {
        requireKey(key);
        try {
            Mac m=Mac.getInstance("HmacSHA256");m.init(new SecretKeySpec(key,"HmacSHA256"));
            m.update(domain);m.update(ByteBuffer.allocate(4).putInt(context.length).array());m.update(context);m.update(body);
            return m.doFinal();
        } catch(GeneralSecurityException e) {throw new IllegalStateException("Version metadata MAC unavailable",e);}
    }
    private static byte[] append(byte[] a,byte[] b) {
        byte[] r=Arrays.copyOf(a,a.length+b.length);System.arraycopy(b,0,r,a.length,b.length);return r;
    }
    public static byte[] challenge(String username) {
        if(!name(username))throw invalid();byte[] nonce=new byte[PROOF];RANDOM.nextBytes(nonce);
        return challenge(username,nonce);
    }
    // Package-private independent fixed vector test seam. Never network-facing.
    static byte[] challenge(String username,byte[] nonce) {
        if(!name(username)||nonce==null||nonce.length!=PROOF)throw invalid();
        int bits=0;for(byte b:nonce)bits|=b;if(bits==0)throw invalid();
        ByteBuffer b=ByteBuffer.allocate(1+PROOF+1+username.length());b.put(FORMAT).put(nonce);writeText(b,username);return b.array();
    }
    public static String challengeName(byte[] request) {
        if(request==null||request.length<35||request.length>50)throw invalid();
        ByteBuffer b=ByteBuffer.wrap(request);if(b.get()!=FORMAT)throw invalid();
        byte[] nonce=new byte[PROOF];b.get(nonce);String n=readText(b);
        if(!name(n)||b.hasRemaining()||!Arrays.equals(request,challenge(n,nonce)))throw invalid();return n;
    }
    public static byte[] answerFront(byte[] request,String actualName,Info info,byte[] key) {
        if(!challengeName(request).equals(actualName))throw invalid();
        byte[] body=encode(info);return append(body,mac(FRONT,request,body,key));
    }
    public static Info verifyFront(byte[] request,byte[] response,byte[] key) {
        challengeName(request);return verify(FRONT,request,response,key);
    }
    private static Info verify(byte[] domain,byte[] context,byte[] response,byte[] key) {
        if(response==null||response.length<=PROOF||response.length>MAX_RESPONSE-PROOF)throw invalid();
        byte[] body=Arrays.copyOf(response,response.length-PROOF);
        byte[] signature=Arrays.copyOfRange(response,body.length,response.length);
        if(!MessageDigest.isEqual(signature,mac(domain,context,body,key)))throw invalid();
        return decode(body);
    }
    /** Metadata is appended ONLY on the new negotiated backend channel. Proof is unchanged. */
    public static byte[] appendBackend(byte[] proof,Info info,byte[] admissionKey) {
        if(proof==null||proof.length!=PROOF)throw invalid();
        if(info==null)return proof.clone();byte[] body=encode(info);
        return append(proof,append(body,mac(BACK,proof,body,admissionKey)));
    }
    /** Only the original proof may feed the existing admission verifier. */
    public static byte[] backendProof(byte[] response) {
        if(response==null||response.length<PROOF||response.length>MAX_RESPONSE)throw invalid();
        return Arrays.copyOf(response,PROOF);
    }
    /** Call ONLY after original proof verification. Missing or invalid metadata means unknown. */
    public static Info readBackend(byte[] response,byte[] admissionKey) {
        try {
            byte[] proof=backendProof(response);
            if(response.length==PROOF)return null;
            return verify(BACK,proof,Arrays.copyOfRange(response,PROOF,response.length),admissionKey);
        } catch(IllegalArgumentException e) {return null;}
    }
    public static String value(Info info,String identifier) {
        return switch(identifier) {
            case "client_version" -> info==null?"unknown":info.version();
            case "client_protocol" -> info==null?"unknown":Integer.toString(info.protocol());
            case "server_version" -> info==null?"unknown":info.targetVersion();
            default -> null;
        };
    }
}

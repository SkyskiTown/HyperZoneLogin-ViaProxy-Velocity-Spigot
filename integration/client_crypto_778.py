# SPDX-License-Identifier: AGPL-3.0-or-later
"""Independent test-only client-side 26.4 encrypted handshake.
Uses X25519/HKDF/HMAC/AES-CFB8 from the established cryptography library.
Protocol constants and framing are interoperability requirements, not a new
security protocol. Anonymous transport is NOT authenticated server identity.
No external account authentication is supported by this test fixture.
"""
import hashlib
import hmac
import struct
from cryptography import __version__
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey, X25519PublicKey
from cryptography.hazmat.primitives.kdf.hkdf import HKDF
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms
from cryptography.hazmat.decrepit.ciphers.modes import CFB8

TESTED_CRYPTOGRAPHY_VERSION = "50.0.0"

def protocol_ivs(proof):
    # Exact protocol convention: Java's signed-byte array hash and specified
    # 48-bit java.util.Random stream produce the two 16-byte IVs.
    # Not used for key generation or independent security randomness.
    n=1
    for b in proof:
        n=(31*n+(b if b<128 else b-256))&0xffffffff
    if n>=2**31: n-=2**32
    state=(n^0x5deece66d)&((1<<48)-1)
    out=bytearray()
    for _ in range(8):
        state=(state*0x5deece66d+11)&((1<<48)-1)
        out.extend((state>>16).to_bytes(4,"little"))
    return bytes(out[:16]),bytes(out[16:])

def negotiate(server_name, server_public, salt, username, protocol, authenticate):
    if __version__!=TESTED_CRYPTOGRAPHY_VERSION:
        raise ValueError("unverified cryptography runtime version")
    if authenticate or protocol!=778 or server_name!="server" or len(salt)!=8:
        raise ValueError("fixture only supports approved offline protocol 778")
    public=serialization.load_der_public_key(server_public)
    if not isinstance(public,X25519PublicKey): raise ValueError("not X25519")
    private=X25519PrivateKey.generate()
    client_public=private.public_key().public_bytes(
        serialization.Encoding.DER,serialization.PublicFormat.SubjectPublicKeyInfo)
    shared=private.exchange(public)
    # Fixed protocol salt; upstream official Velocity 4.4.1/4.4.2 key exchange format.
    fixed=struct.pack(">QQQ",3195254534265565831,8302438179253405948,6794457759077931664)
    names=f"a={server_name};b={username}"
    context=f"{names};protocol={protocol}"
    def derive(info,length):
        return HKDF(algorithm=hashes.SHA256(),length=length,salt=salt+fixed,
                    info=info.encode("utf-8")).derive(shared)
    # Bind the transcript exactly as the native protocol requires.
    verify=derive("verify;"+names,32)
    transcript=b"+".join((struct.pack(">I",protocol),salt,b"\2",
                          server_name.encode(),server_public,username.encode(),client_public))
    proof=hmac.digest(verify,transcript,hashlib.sha256)
    inbound_iv,outbound_iv=protocol_ivs(proof)
    inbound=Cipher(algorithms.AES(derive("a_to_b;"+context,16)),CFB8(inbound_iv)).decryptor()
    outbound=Cipher(algorithms.AES(derive("b_to_a;"+context,16)),CFB8(outbound_iv)).encryptor()
    return client_public,proof,inbound,outbound

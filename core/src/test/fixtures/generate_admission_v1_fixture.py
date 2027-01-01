# SPDX-License-Identifier: GPL-3.0-or-later
# Deliberately fixed synthetic test values; never use this key/nonce in deployment.
import hashlib
import hmac
import ipaddress
import struct
import uuid

def field(value):
    data = value.encode("utf-8")
    return struct.pack(">I", len(data)) + data

address = ipaddress.ip_address("198.51.100.8").packed
profile = (b"HZLVPS/admission/profile/v1\0" + struct.pack(">I", len(address)) + address
           + uuid.UUID("11223344-5566-4788-99aa-bbccddeeff00").bytes
           + field("FixtureUser") + struct.pack(">I", 2)
           + field("textures") + field("fiction") + b"\x01" + field("signature")
           + field("other") + field("测试") + b"\x00")
server = b"test-backend"
challenge = (struct.pack(">BIB", 1, 1243, len(server)) + server + bytes(range(32))
             + hashlib.sha256(profile).digest())
key = bytes.fromhex("7359fcab612048e3c60aafe2e5c949e7f6efb36b63ff32ae58a862a527bfba01")
proof = hmac.new(key, b"HZLVPS/admission/proof/v1\0" + challenge, hashlib.sha256).digest()
print(challenge.hex() + ":" + proof.hex())

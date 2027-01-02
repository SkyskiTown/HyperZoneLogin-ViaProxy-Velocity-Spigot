# SPDX-License-Identifier: GPL-3.0-or-later
import hashlib, hmac, struct
key = b'\x12' * 32
challenge = b'\x01' + b'\x23' * 32 + b'\x0bFixtureUser'
proof = b'\x34' * 32
body = b'\x01' + struct.pack('>I', 47) + b'\x051.8.x' + struct.pack('>I', 778) + b'\x0426.4'
def mac(domain, ctx):
    return hmac.new(key, domain + struct.pack('>I',len(ctx)) + ctx + body, hashlib.sha256).digest()
print((body + mac(b'HZLVPS/version/frontend/v1\0',challenge)).hex(), (proof + body + mac(b'HZLVPS/version/backend/v1\0',proof)).hex())

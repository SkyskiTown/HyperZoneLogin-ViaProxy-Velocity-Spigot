# SPDX-License-Identifier: GPL-3.0-or-later
# Independently construct the documented wire format, no production code import.
import hashlib
import hmac
import uuid

def vi(n):
    out = bytearray()
    while n > 127:
        out.append((n & 127) | 128)
        n >>= 7
    out.append(n)
    return bytes(out)

def st(s):
    b = s.encode("utf-8")
    return vi(len(b)) + b

data = (vi(1) + st("198.51.100.7") + uuid.UUID("11223344-5566-4788-99aa-bbccddeeff00").bytes
        + st("FixtureUser") + vi(1) + st("textures") + st("sample")
        + b"\x01" + st("sample-signature"))
print((hmac.digest(bytes(range(32)), data, hashlib.sha256) + data).hex())

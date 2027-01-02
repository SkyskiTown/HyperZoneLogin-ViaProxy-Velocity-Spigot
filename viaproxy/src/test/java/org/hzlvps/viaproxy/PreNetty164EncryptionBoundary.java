// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.viaproxy;

import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;

/**
 * Offline framing experiment for synthetic opaque buffers only.
 * No network, cipher installation, acknowledgement, credential validation or login.
 * This class must never be packaged in a runtime JAR.
 */
final class PreNetty164EncryptionBoundary {
    private enum State { REQUEST, RESPONSE, FINISHED, FAILED }
    private static final int MAX_FRAME = 1050;
    private final int fixtureCipherSize;
    private State state = State.REQUEST;

    PreNetty164EncryptionBoundary(int fixtureCipherSize) {
        if (fixtureCipherSize < 1 || fixtureCipherSize > 512) throw invalid();
        this.fixtureCipherSize = fixtureCipherSize;
    }

    private static IllegalArgumentException invalid() {
        return new IllegalArgumentException("unsupported or invalid offline encryption frame");
    }

    private static int length(ByteBuffer b) {
        // All accepted lengths fit in a canonical one- or two-byte VarInt.
        int low = b.get() & 255;
        if (low < 128) return low;
        int high = b.get() & 255;
        if (high < 1 || high > 8) throw invalid();
        return (low & 127) | (high << 7);
    }

    private static ByteBuffer frame(byte[] wire) {
        if (wire == null || wire.length > MAX_FRAME + 2) throw invalid();
        ByteBuffer b = ByteBuffer.wrap(wire);
        int n = length(b);
        if (n < 1 || n > MAX_FRAME || n != b.remaining()) throw invalid();
        return b;
    }

    private static byte[] array(ByteBuffer b, int min, int max) {
        int n = b.getShort(); // legacy and protocol 5 both use a short array length
        if (n < min || n > max || n > b.remaining()) throw invalid();
        byte[] value = new byte[n];
        b.get(value);
        return value;
    }

    private static void array(ByteBuffer b, byte[] data) {
        b.putShort((short) data.length).put(data);
    }

    byte[] oldRequest(byte[] protocol5Frame) {
        try {
            if (state != State.REQUEST) throw invalid();
            ByteBuffer b = frame(protocol5Frame);
            if ((b.get() & 255) != 1) throw invalid();
            int n = length(b);
            if (n > 20 || n > b.remaining()) throw invalid();
            byte[] id = new byte[n];
            b.get(id);
            for (byte c : id) if ((c & 255) < 32 || (c & 255) > 126) throw invalid();
            byte[] key = array(b, 1, 512);
            byte[] nonce = array(b, 4, 4);
            if (b.hasRemaining()) throw invalid();
            ByteBuffer old = ByteBuffer.allocate(1 + 2 + n * 2 + 2 + key.length + 2 + nonce.length);
            old.put((byte) 0xfd).putShort((short) n)
                    .put(new String(id, StandardCharsets.US_ASCII).getBytes(StandardCharsets.UTF_16BE));
            array(old, key);
            array(old, nonce);
            state = State.RESPONSE;
            return old.array();
        } catch (RuntimeException e) {
            state = State.FAILED;
            throw invalid();
        }
    }

    byte[] protocol5Response(byte[] oldWire) {
        try {
            if (state != State.RESPONSE || oldWire == null || oldWire.length > 1 + 4 + 2 * fixtureCipherSize)
                throw invalid();
            ByteBuffer b = ByteBuffer.wrap(oldWire);
            if ((b.get() & 255) != 0xfc) throw invalid();
            byte[] key = array(b, fixtureCipherSize, fixtureCipherSize);
            byte[] nonce = array(b, fixtureCipherSize, fixtureCipherSize);
            if (b.hasRemaining()) throw invalid();
            int body = 1 + 2 + key.length + 2 + nonce.length;
            ByteBuffer modern = ByteBuffer.allocate(body + (body < 128 ? 1 : 2));
            if (body >= 128) modern.put((byte) ((body & 127) | 128)).put((byte) (body >>> 7));
            else modern.put((byte) body);
            modern.put((byte) 1);
            array(modern, key);
            array(modern, nonce);
            state = State.FINISHED;
            return modern.array();
        } catch (RuntimeException e) {
            state = State.FAILED;
            throw invalid();
        }
    }
}

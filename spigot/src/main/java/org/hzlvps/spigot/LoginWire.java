// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.spigot;

import io.netty.buffer.ByteBuf;
import org.hzlvps.bridge.ForwardingFailure;
import org.hzlvps.bridge.ModernForwarding;
import static org.hzlvps.bridge.ForwardingFailure.Reason.*;

/** Raw, already-framed uncompressed login packet parser for the pinned Spigot protocol. */
final class LoginWire {
    static final int HELLO_PACKET = 0;
    static final int QUERY_ANSWER_PACKET = 2;
    private LoginWire() {}
    record Reply(int transaction, boolean accepted, byte[] payload) {}

    static int packetId(ByteBuf frame) throws ForwardingFailure { return varInt(frame.duplicate()); }
    static Reply reply(ByteBuf frame) throws ForwardingFailure {
        ByteBuf b = frame.duplicate();
        if (b.readableBytes() > ModernForwarding.MAX_PACKET_BYTES + 11) throw new ForwardingFailure(INVALID_SIZE);
        if (varInt(b) != QUERY_ANSWER_PACKET) throw new ForwardingFailure(INVALID_FORMAT);
        int id = varInt(b);
        if (!b.isReadable()) throw new ForwardingFailure(INVALID_FORMAT);
        int present = b.readUnsignedByte();
        if (present != 0 && present != 1) throw new ForwardingFailure(INVALID_FORMAT);
        if (present == 0 && b.isReadable()) throw new ForwardingFailure(INVALID_FORMAT);
        if (b.readableBytes() > ModernForwarding.MAX_PACKET_BYTES) throw new ForwardingFailure(INVALID_SIZE);
        byte[] bytes = new byte[b.readableBytes()];
        b.readBytes(bytes);
        return new Reply(id, present == 1, bytes);
    }
    private static int varInt(ByteBuf b) throws ForwardingFailure {
        long value = 0;
        for (int i=0;i<5;i++) {
            if (!b.isReadable()) throw new ForwardingFailure(INVALID_FORMAT);
            int v = b.readUnsignedByte();
            value |= (long)(v & 127) << (7*i);
            if ((v & 128) == 0) {
                if (value > Integer.MAX_VALUE || (i != 0 && (v & 127) == 0)) throw new ForwardingFailure(INVALID_FORMAT);
                return (int)value;
            }
        }
        throw new ForwardingFailure(INVALID_FORMAT);
    }
}

// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.viaproxy;

import io.netty.buffer.ByteBuf;
import java.io.ByteArrayOutputStream;
import java.nio.charset.StandardCharsets;

/** Pure first-prelude parser and framing conversion. Exact synthetic loopback
 * 1.6.4 only. The runtime status hook never uses the login conversion. */
final class PreNetty164Prelude {
    enum Kind { NEED_MORE, NOT_TARGET, INVALID, LOGIN, PING }
    record Result(Kind kind, int consumed, String name) {}
    private static final int MAX_PRELUDE = 512;
    private static final int PROTOCOL = 78;
    private static final String HOST = "127.0.0.1";
    private static final String PING_CHANNEL = "MC|PingHost";

    private static final Result MORE = new Result(Kind.NEED_MORE, 0, null);
    private static final Result OTHER = new Result(Kind.NOT_TARGET, 0, null);
    private static final Result BAD = new Result(Kind.INVALID, 0, null);
    private static final class Incomplete extends RuntimeException {
        private static final long serialVersionUID = 1L;
    }
    private static final class Invalid extends RuntimeException {
        private static final long serialVersionUID = 1L;
    }

    private static final class Reader {
        final ByteBuf input;
        final int start;
        final int end;
        int i;
        Reader(ByteBuf input) {
            this.input = input;
            start = i = input.readerIndex();
            end = input.writerIndex();
        }
        private void need(int n) {
            if (n < 0 || n > MAX_PRELUDE - (i - start)) throw new Invalid();
            if (n > end - i) throw new Incomplete();
        }
        int u8() {
            need(1);
            return input.getUnsignedByte(i++);
        }
        int u16() {
            return (u8() << 8) | u8();
        }
        int i32() {
            return (u8() << 24) | (u8() << 16) | (u8() << 8) | u8();
        }
        String ascii16(int max) {
            int chars = u16();
            if (chars < 1 || chars > max) throw new Invalid();
            StringBuilder s = new StringBuilder(chars);
            for (int j = 0; j < chars; j++) {
                int c = u16();
                if (c < 0x21 || c > 0x7e) throw new Invalid();
                s.append((char)c);
            }
            return s.toString();
        }
        int consumed() { return i - start; }
    }

    static Result inspect(ByteBuf input, int fixturePort) {
        if (input == null || fixturePort < 1024 || fixturePort > 65535) return BAD;
        Reader r = new Reader(input);
        try {
            int type = r.u8();
            if (type == 2) {
                if (r.u8() != PROTOCOL) return OTHER;
                String name = r.ascii16(16);
                if (!HopKeyBinding.fixtureName(name)) return BAD;
                if (!HOST.equals(r.ascii16(64)) || r.i32() != fixturePort) return BAD;
                return new Result(Kind.LOGIN, r.consumed(), name);
            }
            if (type != 0xfe) return OTHER;
            // FE 01 is also a modern VarInt frame length. Only the following
            // exact legacy plugin-channel prefix is a candidate.
            if (r.u8() != 1 || r.u8() != 0xfa) return OTHER;
            if (!PING_CHANNEL.equals(r.ascii16(32))) return BAD;
            int declared = r.u16();
            int payloadStart = r.consumed();
            // protocol + host UTF-16 count/units + 32-bit port.
            if (declared != 1 + 2 + 2 * HOST.length() + 4) return BAD;
            if (r.u8() != PROTOCOL || !HOST.equals(r.ascii16(64)) || r.i32() != fixturePort)
                return BAD;
            if (r.consumed() - payloadStart != declared) return BAD;
            return new Result(Kind.PING, r.consumed(), null);
        } catch (Incomplete missing) {
            return input.readableBytes() >= MAX_PRELUDE ? BAD : MORE;
        } catch (Invalid malformed) {
            return BAD;
        }
    }

    private static void varint(ByteArrayOutputStream out, int value) {
        while ((value & ~0x7f) != 0) {
            out.write((value & 0x7f) | 0x80);
            value >>>= 7;
        }
        out.write(value);
    }
    private static void string(ByteArrayOutputStream out, String value) {
        byte[] bytes = value.getBytes(StandardCharsets.US_ASCII);
        varint(out, bytes.length);
        out.writeBytes(bytes);
    }
    private static void appendFrame(ByteArrayOutputStream dest, ByteArrayOutputStream body) {
        varint(dest, body.size());
        dest.writeBytes(body.toByteArray());
    }

    /** Build only the equivalent 1.7.10 framed handshake and login start or
     * status request for the exact same loopback fixture. No UUID assertion,
     * auth response, password, encryption response, or game packet generated. */
    static byte[] modernPrelude(ByteBuf input, int fixturePort) {
        Result result = inspect(input, fixturePort);
        if (result.kind() != Kind.LOGIN && result.kind() != Kind.PING) {
            throw new IllegalArgumentException("not an exact 1.6.4 fixture prelude");
        }
        return framed(result, fixturePort, 5);
    }

    /** Status-only route uses native 778, not an advertised 1.6.4 capability. */
    static byte[] nativeStatusPrelude(ByteBuf input, int fixturePort) {
        Result result = inspect(input, fixturePort);
        if (result.kind() != Kind.PING || result.consumed() != input.readableBytes()) {
            throw new IllegalArgumentException("not an exact single 1.6.4 status request");
        }
        return framed(result, fixturePort, 778);
    }

    private static byte[] framed(Result result, int fixturePort, int protocol) {
        ByteArrayOutputStream out = new ByteArrayOutputStream();
        ByteArrayOutputStream body = new ByteArrayOutputStream();
        varint(body, 0);
        varint(body, protocol);
        string(body, HOST);
        body.write((fixturePort >>> 8) & 0xff);
        body.write(fixturePort & 0xff);
        varint(body, result.kind() == Kind.LOGIN ? 2 : 1);
        appendFrame(out, body);
        body.reset();
        varint(body, 0);
        if (result.kind() == Kind.LOGIN) string(body, result.name());
        appendFrame(out, body);
        return out.toByteArray();
    }

    private PreNetty164Prelude() {}
}

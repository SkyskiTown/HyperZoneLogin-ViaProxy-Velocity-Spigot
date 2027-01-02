// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.viaproxy;

import java.nio.ByteBuffer;
import java.nio.charset.CharacterCodingException;
import java.nio.charset.CodingErrorAction;
import java.nio.charset.StandardCharsets;
import java.util.UUID;

/** Offline single-packet experiment only. Never included in a runtime JAR. */
final class PreNetty164LoginBoundary {
    private static final int MAX_FRAME = 32798;
    private final UUID expectedId;
    private final String expectedName;
    // The old height byte is absent on the modern wire: require explicit fixture data.
    private final Integer fixtureHeightByte;
    private enum Stage { PROFILE, BEFORE_JOIN, PLAY, FAILED }
    private Stage stage = Stage.PROFILE;

    PreNetty164LoginBoundary(UUID id, String name, Integer height) {
        if (id == null || id.equals(new UUID(0, 0)) || name == null || !name.matches("[A-Za-z0-9_]{1,16}")
                || (height != null && (height < 0 || height > 255))) throw bad();
        expectedId = id; expectedName = name; fixtureHeightByte = height;
    }
    private static IllegalArgumentException bad() { return new IllegalArgumentException("unsupported or invalid offline boundary"); }
    private static int v(ByteBuffer b) {
        int value = 0;
        for (int i = 0; i < 5; i++) {
            int x = b.get() & 255;
            if (i == 4 && (x & 248) != 0) throw bad();
            value |= (x & 127) << (7*i);
            if ((x & 128) == 0) {
                if (i > 0 && (x & 127) == 0) throw bad();
                return value;
            }
        }
        throw bad();
    }
    private static ByteBuffer packet(byte[] frame) {
        if (frame == null || frame.length > MAX_FRAME + 5) throw bad();
        ByteBuffer b = ByteBuffer.wrap(frame);
        int n = v(b);
        if (n < 1 || n > MAX_FRAME || n != b.remaining()) throw bad();
        return b;
    }
    private static String string(ByteBuffer b, int max) {
        int n = v(b);
        if (n < 1 || n > max * 4 || n > b.remaining()) throw bad();
        byte[] data = new byte[n]; b.get(data);
        try {
            String s = StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT)
                    .onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(data)).toString();
            if (s.length() > max || s.indexOf(0) >= 0) throw bad();
            return s;
        } catch (CharacterCodingException e) { throw bad(); }
    }
    private static void end(ByteBuffer b) { if (b.hasRemaining()) throw bad(); }
    private static void oldString(ByteBuffer b, String s) {
        b.putShort((short)s.length()).put(s.getBytes(StandardCharsets.UTF_16BE));
    }
    /** Observe a matching protocol-5 LoginSuccess; NEVER issue old login success or grant admission. */
    void observeProfile(byte[] framed) {
        try {
            if (stage != Stage.PROFILE) throw bad();
            ByteBuffer b = packet(framed);
            if (v(b) != 2 || !expectedId.toString().equals(string(b,36)) || !expectedName.equals(string(b,16))) throw bad();
            end(b); stage = Stage.BEFORE_JOIN;
        } catch (RuntimeException e) { stage = Stage.FAILED; throw bad(); }
    }
    /** Exact known small subset; all other packet types and states fail closed, no silent drops. */
    byte[] clientbound(byte[] framed) {
        try {
            if (stage != Stage.BEFORE_JOIN && stage != Stage.PLAY) throw bad();
            ByteBuffer b = packet(framed); int id = v(b);
            if (id == 0x3f) { // one explicitly studied channel only, no generic plugin forwarding
                String ch = string(b,20);
                if (!ch.equals("MC|Brand")) throw bad();
                int size = b.getShort() & 65535;
                if (size > 32767 || size != b.remaining()) throw bad();
                ByteBuffer legacy = ByteBuffer.allocate(1+2+ch.length()*2+2+size);
                legacy.put((byte)0xfa); oldString(legacy,ch); legacy.putShort((short)size).put(b);
                return legacy.array();
            }
            if (id == 1 && stage == Stage.BEFORE_JOIN) {
                if (fixtureHeightByte == null) throw bad();
                int entity = b.getInt(), mode = b.get() & 255, dim = b.get(), diff = b.get() & 255, max = b.get() & 255;
                String level = string(b,16); end(b);
                if ((mode & ~11) != 0 || dim < -1 || dim > 1 || diff > 3 || !level.equals("default")) throw bad();
                ByteBuffer legacy = ByteBuffer.allocate(1+4+2+level.length()*2+5);
                legacy.put((byte)1).putInt(entity); oldString(legacy,level);
                legacy.put((byte)mode).put((byte)dim).put((byte)diff).put(fixtureHeightByte.byteValue()).put((byte)max);
                stage = Stage.PLAY; return legacy.array();
            }
            if (id == 0 && stage == Stage.PLAY && b.remaining() == 4) {
                return ByteBuffer.allocate(5).put((byte)0).putInt(b.getInt()).array();
            }
            throw bad();
        } catch (RuntimeException e) { stage = Stage.FAILED; throw bad(); }
    }
    byte[] serverboundKeepAlive(byte[] old) {
        try {
            if (stage != Stage.PLAY || old == null || old.length != 5 || old[0] != 0) throw bad();
            return ByteBuffer.allocate(6).put((byte)5).put(old).array();
        } catch (RuntimeException e) { stage = Stage.FAILED; throw bad(); }
    }
}

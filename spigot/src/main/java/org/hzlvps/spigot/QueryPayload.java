// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.spigot;

import net.minecraft.network.FriendlyByteBuf;
import net.minecraft.network.protocol.login.custom.CustomQueryPayload;
import net.minecraft.resources.Identifier;

/** Outbound NMS login query payload; no third-party code copied. */
final class QueryPayload implements CustomQueryPayload {
    private final Identifier id;
    private final byte[] payload;
    QueryPayload(String channel, byte[] payload) {
        this.id = Identifier.parse(channel); this.payload = payload.clone();
    }
    @Override public Identifier id() { return id; }
    @Override public void write(FriendlyByteBuf buf) { buf.writeBytes(payload); }
}

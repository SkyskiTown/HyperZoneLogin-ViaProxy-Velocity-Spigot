// SPDX-License-Identifier: AGPL-3.0-or-later
package org.hzlvps.velocity;

import com.velocitypowered.proxy.protocol.packet.chat.ChatType;
import com.velocitypowered.proxy.protocol.packet.chat.SystemChatPacket;
import net.kyori.adventure.text.Component;
import net.kyori.adventure.text.TextComponent;

/** Only the two pinned HZL offline login.success visible literals, never hover,
 * arbitrary success strings, translations, actionbar or registration receipts. */
final class ExactLoginReceipt {
    private static final String EN = "[HyperZoneLogin] Login successful!";
    private static final String ZH = "[HyperZoneLogin] 已成功登录！";
    private static final int MAX_CHARS = 96;
    private static final int MAX_NODES = 32;
    private static final int MAX_DEPTH = 8;

    static boolean matches(SystemChatPacket packet) {
        if (packet.getType() != ChatType.SYSTEM || packet.getComponent() == null) return false;
        try {
            StringBuilder text = new StringBuilder();
            return append(packet.getComponent().getComponent(), text, 0, new int[]{MAX_NODES})
                && (EN.contentEquals(text) || ZH.contentEquals(text));
        } catch (RuntimeException error) {
            // A nonmatching or uninspectable component is not reclassified.
            return false;
        }
    }

    private static boolean append(Component value, StringBuilder text, int depth, int[] remaining) {
        if (depth > MAX_DEPTH || --remaining[0] < 0 || !(value instanceof TextComponent node)
            || node.content().length() > MAX_CHARS - text.length()) return false;
        text.append(node.content());
        for (Component child : node.children()) if (!append(child, text, depth + 1, remaining)) return false;
        return true;
    }

    private ExactLoginReceipt() {}
}

// SPDX-License-Identifier: AGPL-3.0-or-later
package org.hzlvps.velocity;

import com.velocitypowered.api.proxy.Player;
import com.velocitypowered.api.proxy.ProxyServer;
import com.velocitypowered.api.util.GameProfile;
import icu.h2l.api.db.InGameProfile;
import icu.h2l.api.db.User;
import icu.h2l.api.player.HyperZonePlayer;
import icu.h2l.api.profile.HyperZoneCredential;
import icu.h2l.login.HyperZoneLoginMain;
import java.net.InetAddress;
import java.util.List;
import org.hzlvps.bridge.VerifiedForwarding;

/** Read only the current HZL session and live Velocity forwarding identity. */
record LiveSession(HyperZonePlayer hzlPlayer, HyperZoneCredential credential,
                   User user, InGameProfile activeProfile, VerifiedForwarding identity) {
    static LiveSession read(ProxyServer proxy, Player player) {
        if (player == null || !player.isActive()) return null;
        HyperZoneLoginMain main = HyperZoneLoginMain.getInstance();
        if (main == null || main.getProxy() != proxy) return null;
        HyperZonePlayer hzl = main.getHyperZonePlayers().getByPlayerOrNull(player);
        if (hzl == null || hzl.getProxyPlayerOrNull() != player || !hzl.hasAttachedUser()) return null;
        User user = hzl.getAttachedUser();
        InGameProfile active = hzl.getActiveInGameProfile();
        HyperZoneCredential cached = hzl.getSubmittedCredential();
        List<HyperZoneCredential> live = hzl.getSubmittedCredentials();
        if (user == null || active == null || cached == null || live == null || live.size() != 1
            || live.getFirst() != cached || cached.getChannelId() == null
            || cached.getChannelId().isBlank() || !cached.getChannelId().equals(hzl.getAuthChannelId())
            || !user.getId().equals(hzl.getUserUUID())
            || !user.getId().equals(active.getUserUUID())
            || !active.getId().equals(user.getActiveInGameProfileId())
            || !user.getId().equals(cached.getBoundUserUUID())) return null;

        // Velocity sends its actual runtime GameProfile in modern forwarding. Do not
        // run HZL's property application pipeline again or synthesize a different UUID.
        GameProfile profile = player.getGameProfile();
        InetAddress ip = player.getRemoteAddress().getAddress();
        if (profile == null || ip == null || !active.getUuid().equals(profile.getId())
            || !active.getName().equals(profile.getName())
            || proxy.getPlayer(profile.getId()).orElse(null) != player) return null;
        var properties = profile.getProperties().stream().map(p ->
            new VerifiedForwarding.Property(p.getName(), p.getValue(), p.getSignature())).toList();
        return new LiveSession(hzl, cached, user, active,
            new VerifiedForwarding(ip, profile.getId(), profile.getName(), properties));
    }

    boolean sameSession(LiveSession newer) {
        return newer != null && hzlPlayer == newer.hzlPlayer && credential == newer.credential
            && user.getId().equals(newer.user.getId()) && activeProfile.getId().equals(newer.activeProfile.getId())
            && identity.equals(newer.identity);
    }
}

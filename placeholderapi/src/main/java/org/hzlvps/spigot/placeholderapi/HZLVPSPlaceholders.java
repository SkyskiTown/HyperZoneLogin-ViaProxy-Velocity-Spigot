// SPDX-License-Identifier: GPL-3.0-only
package org.hzlvps.spigot.placeholderapi;

import me.clip.placeholderapi.expansion.PlaceholderExpansion;
import org.bukkit.OfflinePlayer;
import org.bukkit.entity.Player;
import org.hzlvps.bridge.ClientVersionMetadata;
import org.hzlvps.spigot.SpigotAdmissionPlugin;

/** Pure synchronous/async-safe display lookup; does not resolve offline UUIDs to a new session. */
final class HZLVPSPlaceholders extends PlaceholderExpansion {
    private final SpigotAdmissionPlugin backend;
    HZLVPSPlaceholders(SpigotAdmissionPlugin backend){this.backend=backend;}
    @Override public String getIdentifier(){return "hzlvps";}
    @Override public String getAuthor(){return "HZLVPS contributors";}
    @Override public String getVersion(){return "0.0.1-experimental";}
    @Override public boolean persist(){return true;}
    @Override public String onRequest(OfflinePlayer player,String params){
        return ClientVersionMetadata.value(player instanceof Player p?backend.clientVersion(p):null,params);
    }
}

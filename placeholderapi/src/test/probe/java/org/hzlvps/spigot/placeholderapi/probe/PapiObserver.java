// SPDX-License-Identifier: GPL-3.0-only
package org.hzlvps.spigot.placeholderapi.probe;

import me.clip.placeholderapi.PlaceholderAPI;
import org.bukkit.OfflinePlayer;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.bukkit.plugin.java.JavaPlugin;

/** Isolated fixture only. Assert true PAPI string replacement; never read the admission registry directly. */
public final class PapiObserver extends JavaPlugin implements Listener {
    private static final String TEXT="%hzlvps_client_version%|%hzlvps_client_protocol%|%hzlvps_server_version%";
    private static final String UNKNOWN="unknown|unknown|unknown";
    @Override public void onEnable(){
        String empty=PlaceholderAPI.setPlaceholders((OfflinePlayer)null,TEXT);
        String other=PlaceholderAPI.setPlaceholders((OfflinePlayer)null,"%hzlvps_not_supported%");
        getLogger().info("HZLVPS_PAPI startup unknown="+UNKNOWN.equals(empty)+" unsupported="+other.equals("%hzlvps_not_supported%"));
        getServer().getPluginManager().registerEvents(this,this);
    }
    @EventHandler(priority=EventPriority.MONITOR)
    public void join(PlayerJoinEvent event){
        String value=PlaceholderAPI.setPlaceholders(event.getPlayer(),TEXT);
        // Reject unexpected characters before emitting untrusted output.
        if(!value.matches("[0-9A-Za-z. -]+\\|[0-9A-Za-z]+\\|[0-9A-Za-z. -]+"))value="INVALID";
        getLogger().info("HZLVPS_PAPI joined "+value);
    }
    @EventHandler(priority=EventPriority.MONITOR)
    public void quit(PlayerQuitEvent event){
        Player previous=event.getPlayer();
        getServer().getScheduler().runTask(this,()->getLogger().info(
            "HZLVPS_PAPI stale unknown="+UNKNOWN.equals(PlaceholderAPI.setPlaceholders(previous,TEXT))));
    }
}

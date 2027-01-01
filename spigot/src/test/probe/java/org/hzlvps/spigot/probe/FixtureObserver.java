// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.spigot.probe;

import java.util.UUID;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.player.AsyncPlayerPreLoginEvent;
import org.bukkit.plugin.java.JavaPlugin;

/** Test-only passive observer; never authenticates, allows, disallows, or mutates a login. */
public final class FixtureObserver extends JavaPlugin implements Listener {
    @Override public void onEnable(){getServer().getPluginManager().registerEvents(this,this);}
    @EventHandler(priority=EventPriority.MONITOR)
    public void preLogin(AsyncPlayerPreLoginEvent event){
        if (!event.getName().equals("FixtureUser")) return;
        boolean match=event.getUniqueId().equals(UUID.fromString("11223344-5566-4788-99aa-bbccddeeff00"))
            && event.getAddress().getHostAddress().equals("198.51.100.8");
        getLogger().info("HZLVPS_FIXTURE_OBSERVED "+(match?"MATCH":"MISMATCH"));
    }
}

// SPDX-License-Identifier: GPL-3.0-only
package org.hzlvps.spigot.placeholderapi;

import org.bukkit.plugin.java.JavaPlugin;
import org.hzlvps.spigot.SpigotAdmissionPlugin;

/** Optional separate plugin, so admission does not depend on PAPI availability. */
public final class VersionPlaceholderPlugin extends JavaPlugin {
    private HZLVPSPlaceholders expansion;
    @Override public void onEnable(){
        if(!(getServer().getPluginManager().getPlugin("HZLVPSAdmissionBackend") instanceof SpigotAdmissionPlugin backend)
                ||!backend.isEnabled()) {getServer().getPluginManager().disablePlugin(this);return;}
        var candidate=new HZLVPSPlaceholders(backend);
        if(!candidate.register()){getLogger().warning("HZLVPS PlaceholderAPI namespace not available");getServer().getPluginManager().disablePlugin(this);return;}
        expansion=candidate;getLogger().info("HZLVPS PlaceholderAPI expansion registered");
    }
    @Override public void onDisable(){if(expansion!=null){expansion.unregister();expansion=null;}}
}

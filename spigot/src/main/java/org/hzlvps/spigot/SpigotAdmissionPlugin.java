// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.spigot;

import net.minecraft.server.dedicated.DedicatedServer;
import org.bukkit.craftbukkit.CraftServer;
import org.bukkit.plugin.java.JavaPlugin;
import org.spigotmc.SpigotConfig;

/** Experimental Spigot 26.4-specific STARTUP bridge; does not modify the server JAR. */
public final class SpigotAdmissionPlugin extends JavaPlugin {
    private DedicatedServer dedicated;
    private BackendListener guard;
    private BackendConfig config;

    @Override public void onEnable() {
        try {
            if (!(getServer() instanceof CraftServer craft)) throw new IllegalStateException("Not CraftServer");
            dedicated = craft.getServer();
            if (!"26.4".equals(dedicated.getServerVersion()) || dedicated.usesAuthentication()
                || SpigotConfig.bungee || dedicated.getSingleplayerProfile() != null) {
                throw new IllegalStateException("Unsupported or unsafe backend");
            }
            config = BackendConfig.load(getDataFolder().toPath().resolve("admission.conf"));
            guard = new BackendListener(dedicated.getConnection(), config);
            guard.install();
            getLogger().info("HZLVPS backend guard installed before accept (experimental)");
        } catch (Exception | LinkageError refused) {
            getLogger().severe("HZLVPS backend guard failed: stopping server without accepting players");
            stopUnsafe();
        }
    }
    private void stopUnsafe() {
        try {
            if (guard != null) guard.close();
            else if (config != null) config.close();
            if (dedicated != null) dedicated.getConnection().stopTcpServerListener();
        } finally { getServer().shutdown(); }
    }
    @Override public void onDisable() {
        if (guard != null) guard.close();
        else if (config != null) config.close();
        // Reload/unload is not supported. Guard removal must never expose offline login.
        if (dedicated != null) dedicated.getConnection().stopTcpServerListener();
    }
}

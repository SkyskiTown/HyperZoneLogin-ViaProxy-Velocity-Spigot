// SPDX-License-Identifier: AGPL-3.0-or-later
package org.hzlvps.velocity;

import com.google.inject.Inject;
import com.velocitypowered.api.event.Subscribe;
import com.velocitypowered.api.event.EventTask;
import com.velocitypowered.api.event.player.ServerLoginPluginMessageEvent;
import com.velocitypowered.api.event.proxy.ProxyInitializeEvent;
import com.velocitypowered.api.event.proxy.ProxyShutdownEvent;
import com.velocitypowered.api.plugin.annotation.DataDirectory;
import com.velocitypowered.api.proxy.ProxyServer;
import com.velocitypowered.proxy.VelocityServer;
import com.velocitypowered.proxy.config.PlayerInfoForwarding;
import java.nio.file.Path;
import icu.h2l.api.event.connection.OpenPreLoginEvent;
import org.slf4j.Logger;

/** Experimental HZL companion. No change to HZL, server core or client-facing auth. */
public final class VelocityAdmissionPlugin {
    private static final String HZL_PIN = "26.W52.2-WEEKLY-12d55c6a";
    private final ProxyServer proxy;
    private final Path directory;
    private final Logger logger;
    private AdmissionConfig config;
    private volatile boolean isolatedPhase;

    @Inject
    public VelocityAdmissionPlugin(ProxyServer proxy, @DataDirectory Path directory, Logger logger) {
        this.proxy = proxy;
        this.directory = directory;
        this.logger = logger;
    }

    @Subscribe
    public synchronized void initialize(ProxyInitializeEvent event) {
        isolatedPhase = false;
        if (config != null) { config.close(); config = null; }
        try {
            String version = proxy.getVersion().getVersion();
            String hzl = proxy.getPluginManager().getPlugin("hyperzonelogin")
                .flatMap(p -> p.getDescription().getVersion()).orElse("");
            if (!(proxy instanceof VelocityServer runtime)
                || !("4.4.1".equals(version) || "4.4.2".equals(version))
                || !HZL_PIN.equals(hzl)
                || runtime.getConfiguration().getPlayerInfoForwardingMode() != PlayerInfoForwarding.MODERN) {
                logger.warn("Admission proof disabled: unsupported or unsafe runtime configuration");
                return;
            }
            AdmissionConfig candidate = AdmissionConfig.load(directory.resolve("admission.conf"),
                runtime.getConfiguration().getForwardingSecret());
            var target = proxy.getServer(candidate.target()).orElse(null);
            if (target == null || !candidate.matches(target.getServerInfo())) {
                candidate.close();
                logger.warn("Admission proof disabled: registered target mismatch");
                return;
            }
            try {
                isolatedPhase = IsolatedPhaseCompatibility.enabled(directory);
            } catch (Exception | LinkageError refused) {
                candidate.close();
                throw refused;
            }
            config = candidate;
            if (isolatedPhase) logger.info("HZLVPS_PHASE enabled isolated loopback only");
            logger.info("Experimental admission proof responder initialized; backend/world admission not validated");
        } catch (Exception | LinkageError refused) {
            logger.warn("Admission proof disabled: configuration or dependency validation failed");
        }
    }

    @Subscribe(priority = Short.MAX_VALUE)
    public EventTask installPhaseBarrier(OpenPreLoginEvent event) {
        if (!isolatedPhase) return null;
        return EventTask.resumeWhenComplete(IsolatedPhaseCompatibility.install(event.getChannel(), logger));
    }

    @Subscribe(priority = Short.MIN_VALUE)
    public synchronized void loginQuery(ServerLoginPluginMessageEvent event) {
        AdmissionResponder.handle(event, proxy, config);
    }

    @Subscribe
    public synchronized void shutdown(ProxyShutdownEvent event) {
        isolatedPhase = false;
        if (config != null) { config.close(); config = null; }
    }
}

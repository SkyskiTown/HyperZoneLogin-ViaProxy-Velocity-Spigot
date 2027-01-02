// SPDX-License-Identifier: AGPL-3.0-or-later
package org.hzlvps.velocity;

import com.velocitypowered.api.event.player.ServerLoginPluginMessageEvent;
import com.velocitypowered.api.proxy.Player;
import com.velocitypowered.api.proxy.ProxyServer;
import com.velocitypowered.proxy.config.PlayerInfoForwarding;
import com.velocitypowered.proxy.VelocityServer;
import java.io.IOException;
import java.util.Arrays;
import org.hzlvps.bridge.AdmissionProtocol;
import org.hzlvps.bridge.ClientVersionMetadata;
import org.hzlvps.bridge.ForwardingFailure;

/** Sole handler of our private backend login-message channel. No client signing endpoint. */
final class AdmissionResponder {
    private AdmissionResponder() {}

    static void handle(ServerLoginPluginMessageEvent event, ProxyServer proxy, AdmissionConfig config) {
        handle(event,proxy,config,null);
    }

    static void handle(ServerLoginPluginMessageEvent event, ProxyServer proxy, AdmissionConfig config,VersionSessions versions) {
        boolean versionChannel=ClientVersionMetadata.BACK_CHANNEL.equals(event.getIdentifier().getId());
        if (!versionChannel&&!AdmissionProtocol.CHANNEL.equals(event.getIdentifier().getId())) return;
        var unknown = ServerLoginPluginMessageEvent.ResponseResult.unknown();
        event.setResult(unknown);
        if (config == null || !(proxy instanceof VelocityServer runtime)) return;
        byte[] key = null;
        try {
            var connection = event.getConnection();
            var registration = proxy.getServer(config.target()).orElse(null);
            if (registration == null || connection.getServer() != registration
                || !config.matches(connection.getServerInfo())
                || !config.matches(registration.getServerInfo())
                || runtime.getConfiguration().getPlayerInfoForwardingMode() != PlayerInfoForwarding.MODERN) return;
            key = config.keyCopy(runtime.getConfiguration().getForwardingSecret());
            Player player = connection.getPlayer();
            LiveSession before = LiveSession.read(proxy, player);
            if (before == null) return;
            byte[] proof = AdmissionProtocol.answer(event.getContents(), event.getSequenceId(),
                config.target(), before.identity(), key);
            // Fail closed if credential, profile, registry or target changed during proof computation.
            LiveSession after = LiveSession.read(proxy, player);
            if (!before.sameSession(after) || connection.getPlayer() != player
                || proxy.getServer(config.target()).orElse(null) != registration
                || !config.matches(connection.getServerInfo())
                || runtime.getConfiguration().getPlayerInfoForwardingMode() != PlayerInfoForwarding.MODERN) return;
            if(versionChannel&&versions!=null){
                var info=versions.lookup(player);
                if(info!=null){proof=ClientVersionMetadata.appendBackend(proof,info,key);System.out.println("HZLVPS_VERSION backend bound");}
            }
            event.setResult(ServerLoginPluginMessageEvent.ResponseResult.reply(proof));
        } catch (ForwardingFailure | IOException | RuntimeException | LinkageError rejected) {
            // No keys, account identifiers, credentials or payloads in logs.
            event.setResult(unknown);
        } finally {
            if (key != null) Arrays.fill(key, (byte)0);
        }
    }
}

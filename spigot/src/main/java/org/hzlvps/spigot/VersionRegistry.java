// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.spigot;

import io.netty.channel.Channel;
import io.netty.util.AttributeKey;
import java.lang.reflect.Field;
import java.util.IdentityHashMap;
import java.util.Map;
import java.util.UUID;
import net.minecraft.network.Connection;
import net.minecraft.server.network.ServerCommonPacketListenerImpl;
import org.bukkit.craftbukkit.entity.CraftPlayer;
import org.bukkit.entity.Player;
import org.bukkit.event.EventHandler;
import org.bukkit.event.EventPriority;
import org.bukkit.event.Listener;
import org.bukkit.event.player.PlayerJoinEvent;
import org.bukkit.event.player.PlayerQuitEvent;
import org.hzlvps.bridge.ClientVersionMetadata;

/** A channel-bound capture at real join, immutable identity-keyed lookup for asynchronous chat. */
final class VersionRegistry implements Listener {
    static final AttributeKey<SessionValue> DATA=AttributeKey.valueOf("hzlvps:client-version-v1");
    record SessionValue(UUID uuid,String name,ClientVersionMetadata.Info info){}
    private record Live(Channel channel,ClientVersionMetadata.Info info){}
    private final Field connection;
    private final Map<Player,Live> online=new IdentityHashMap<>();
    private boolean closed;
    VersionRegistry() throws ReflectiveOperationException {
        connection=ServerCommonPacketListenerImpl.class.getDeclaredField("connection");
        if(connection.getType()!=Connection.class)throw new NoSuchFieldException("Version metadata connection incompatible");
        connection.setAccessible(true);
    }
    @EventHandler(priority=EventPriority.LOWEST)
    public synchronized void join(PlayerJoinEvent event){
        Player p=event.getPlayer();online.remove(p);if(closed||!(p instanceof CraftPlayer craft))return;
        try{
            if(!(connection.get(craft.getHandle().connection) instanceof Connection c)||c.channel==null||!c.channel.isActive())return;
            // Take once; never accept a later unsolicited, stale or transferred channel attribute.
            SessionValue value=c.channel.attr(DATA).getAndSet(null);
            if(value!=null&&value.uuid().equals(p.getUniqueId())&&value.name().equals(p.getName())){
                Live live=new Live(c.channel,value.info());online.put(p,live);
                c.channel.closeFuture().addListener(f->remove(p,live));
                System.out.println("HZLVPS_VERSION backend observed protocol="+value.info().protocol()+" version="+value.info().version());
            }else System.out.println("HZLVPS_VERSION backend unknown");
        }catch(IllegalAccessException|RuntimeException refused){System.out.println("HZLVPS_VERSION backend unknown");}
    }
    private synchronized void remove(Player p,Live expected){online.remove(p,expected);}
    @EventHandler(priority=EventPriority.MONITOR)
    public synchronized void quit(PlayerQuitEvent event){online.remove(event.getPlayer());}
    synchronized ClientVersionMetadata.Info lookup(Player p){
        if(closed||p==null)return null;Live e=online.get(p);return e!=null&&e.channel().isActive()?e.info():null;
    }
    synchronized void close(){closed=true;online.clear();}
}

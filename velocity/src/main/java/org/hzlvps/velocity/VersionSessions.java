// SPDX-License-Identifier: AGPL-3.0-or-later
package org.hzlvps.velocity;

import com.velocitypowered.api.event.connection.PreLoginEvent;
import com.velocitypowered.api.proxy.LoginPhaseConnection;
import com.velocitypowered.api.proxy.Player;
import com.velocitypowered.api.proxy.messages.MinecraftChannelIdentifier;
import java.net.InetSocketAddress;
import java.util.UUID;
import java.util.Arrays;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.TimeUnit;
import org.hzlvps.bridge.ClientVersionMetadata;
import org.hzlvps.bridge.VersionMetadataKey;

/** Bounded per-login connection metadata; never part of HZL's credential decision. */
final class VersionSessions implements AutoCloseable {
    private static final long TTL=TimeUnit.MINUTES.toNanos(30), REPLY=TimeUnit.SECONDS.toNanos(5);
    private static final int CAPACITY=4096;
    private record Entry(String name,InetSocketAddress remote,long created, ClientVersionMetadata.Info info){}
    private final Map<UUID,Entry> sessions=new HashMap<>();
    private final VersionMetadataKey key;
    private boolean closed;
    VersionSessions(VersionMetadataKey key){this.key=key;}
    private static boolean local(InetSocketAddress peer){return peer!=null&&!peer.isUnresolved()&&peer.getAddress().isLoopbackAddress();}
    private void prune(long now){sessions.values().removeIf(e->now-e.created()>TTL);}
    void request(PreLoginEvent event){
        if(!(event.getConnection() instanceof LoginPhaseConnection c)||!c.isActive()||!local(c.getRemoteAddress())
                ||c.getProtocolVersion().getProtocol()!=778||c.getSessionId()==null)return;
        byte[] request;
        try{request=ClientVersionMetadata.challenge(event.getUsername());}catch(IllegalArgumentException bad){return;}
        UUID id=c.getSessionId();InetSocketAddress peer=c.getRemoteAddress();long started=System.nanoTime();
        Entry pending=new Entry(event.getUsername(),peer,started,null);
        synchronized(this){prune(started);if(closed||sessions.size()>=CAPACITY||sessions.putIfAbsent(id,pending)!=null)return;}
        try{
            // Do NOT await in PreLoginEvent: Velocity queues login queries until that event completes.
            c.sendLoginPluginMessage(MinecraftChannelIdentifier.from(ClientVersionMetadata.FRONT_CHANNEL),request,
                    answer->receive(c,id,pending,request,answer));
            System.out.println("HZLVPS_VERSION front query queued");
        }catch(RuntimeException refused){synchronized(this){sessions.remove(id,pending);}}
    }
    private synchronized void receive(LoginPhaseConnection c,UUID id,Entry pending,byte[] request,byte[] response){
        if(closed||sessions.get(id)!=pending)return;
        if(!c.isActive()||!id.equals(c.getSessionId())||!pending.remote().equals(c.getRemoteAddress())
                ||System.nanoTime()-pending.created()>REPLY){sessions.remove(id,pending);return;}
        byte[] secret=null;
        try{
            secret=key.copy();var info=ClientVersionMetadata.verifyFront(request,response,secret);
            sessions.put(id,new Entry(pending.name(),pending.remote(),pending.created(),info));
            System.out.println("HZLVPS_VERSION front verified");
        }catch(RuntimeException invalid){sessions.remove(id,pending);System.out.println("HZLVPS_VERSION front unknown");}
        finally{if(secret!=null)Arrays.fill(secret,(byte)0);}
    }
    synchronized ClientVersionMetadata.Info lookup(Player player){
        if(closed||player==null||!player.isActive()||!local(player.getRemoteAddress()))return null;
        prune(System.nanoTime());Entry e=sessions.get(player.getSessionId());
        return e!=null&&e.remote().equals(player.getRemoteAddress())&&e.name().equals(player.getUsername())?e.info():null;
    }
    synchronized void disconnect(Player player){if(player!=null)sessions.remove(player.getSessionId());}
    @Override public synchronized void close(){closed=true;sessions.clear();key.close();}
}

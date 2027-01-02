// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.viaproxy;

import com.viaversion.viaversion.api.protocol.version.VersionType;
import com.viaversion.viaversion.api.protocol.packet.State;
import io.netty.buffer.ByteBuf;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.ChannelInboundHandlerAdapter;
import io.netty.util.ReferenceCountUtil;
import net.raphimc.netminecraft.constants.ConnectionState;
import net.raphimc.netminecraft.constants.MCPackets;
import net.raphimc.netminecraft.packet.PacketTypes;
import net.raphimc.netminecraft.packet.impl.login.C2SLoginCustomQueryAnswerPacket;
import net.raphimc.viaproxy.proxy.session.ProxyConnection;
import org.hzlvps.bridge.ClientVersionMetadata;
import org.hzlvps.bridge.VersionMetadataKey;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.function.BooleanSupplier;

/** Native backend raw LOGIN-only query, before Via translation; never forwarded to the old client. */
final class VersionQueryHandler extends ChannelInboundHandlerAdapter {
    static final String NAME="hzlvps-version-query";
    private static final int TARGET=778;
    private static final byte[] CHANNEL=ClientVersionMetadata.FRONT_CHANNEL.getBytes(StandardCharsets.US_ASCII);
    private final ProxyConnection connection;
    private final VersionMetadataKey key;
    private final BooleanSupplier scope;
    private boolean seen;
    VersionQueryHandler(ProxyConnection c,VersionMetadataKey key,BooleanSupplier scope){this.connection=c;this.key=key;this.scope=scope;}
    @Override public void channelRead(ChannelHandlerContext ctx,Object message){
        if(!(message instanceof ByteBuf original)||connection.getP2sConnectionState()!=ConnectionState.LOGIN){ctx.fireChannelRead(message);return;}
        ByteBuf b=original.duplicate();int transaction;
        try{
            if(PacketTypes.readVarInt(b)!=MCPackets.S2C_LOGIN_CUSTOM_QUERY.getId(TARGET)){ctx.fireChannelRead(message);return;}
            transaction=PacketTypes.readVarInt(b);
            if(PacketTypes.readVarInt(b)!=CHANNEL.length||b.readableBytes()<CHANNEL.length){ctx.fireChannelRead(message);return;}
            byte[] channel=new byte[CHANNEL.length];b.readBytes(channel);
            if(!Arrays.equals(CHANNEL,channel)){ctx.fireChannelRead(message);return;}
        }catch(RuntimeException malformed){ctx.fireChannelRead(message);return;}
        // The exact dedicated channel is consumed even if invalid; it must not reach the client.
        byte[] response=null,secret=null;
        try{
            var client=connection.getClientVersion();var target=connection.getServerVersion();
            var hello=connection.getLoginHelloPacket();var profile=connection.getGameProfile();var u=connection.getUserConnection();
            if(!seen&&scope.getAsBoolean()&&ctx.channel()==connection.getChannel()&&ctx.channel().isActive()
                    &&ctx.channel().eventLoop().inEventLoop()&&!connection.isClosed()
                    &&connection.getC2pConnectionState()==ConnectionState.LOGIN&&client!=null&&client.isKnown()&&!client.isSnapshot()
                    &&client.getVersionType()==VersionType.RELEASE&&target!=null&&target.getOriginalVersion()==TARGET
                    &&target.getVersionType()==VersionType.RELEASE&&u!=null&&u.getProtocolInfo().getServerState()==State.LOGIN
                    &&u.getProtocolInfo().protocolVersion().equals(client)&&u.getProtocolInfo().serverProtocolVersion().equals(target)
                    &&hello!=null&&profile!=null&&hello.name.equals(profile.name())&&b.readableBytes()<=50){
                byte[] request=new byte[b.readableBytes()];b.readBytes(request);secret=key.copy();
                var info=new ClientVersionMetadata.Info(client.getOriginalVersion(),client.getName(),TARGET,target.getName());
                response=ClientVersionMetadata.answerFront(request,hello.name,info,secret);
            }
        }catch(RuntimeException rejected){response=null;}
        finally{seen=true;ReferenceCountUtil.release(original);if(secret!=null)Arrays.fill(secret,(byte)0);}
        ByteBuf reply=ctx.alloc().buffer(128);
        try{
            PacketTypes.writeVarInt(reply,MCPackets.C2S_LOGIN_CUSTOM_QUERY_ANSWER.getId(TARGET));
            new C2SLoginCustomQueryAnswerPacket(transaction,response).write(reply,TARGET);
            ctx.writeAndFlush(reply).addListener(f->{if(!f.isSuccess())ctx.close();});
            System.out.println(response==null?"HZLVPS_VERSION front unavailable":"HZLVPS_VERSION front observed");
        }catch(RuntimeException rejected){reply.release();ctx.close();}
    }
}

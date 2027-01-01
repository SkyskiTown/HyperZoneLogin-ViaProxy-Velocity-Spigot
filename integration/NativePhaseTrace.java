// SPDX-License-Identifier: AGPL-3.0-or-later
// Private diagnostic only. No target calls, field writes, packet payloads, strings
// other than fixed enum names, usernames, addresses, credentials or production use.
import com.sun.jdi.*;
import com.sun.jdi.connect.*;
import com.sun.jdi.event.*;
import com.sun.jdi.request.*;
import java.util.*;

class NativePhaseTrace {
    static final String ROOT="com.velocitypowered.proxy.";
    static final String CONN=ROOT+"connection.MinecraftConnection";
    static final String PLAYER=ROOT+"connection.client.ConnectedPlayer";
    static final String ENCODER=ROOT+"protocol.netty.MinecraftEncoder";
    static final String DECODER=ROOT+"protocol.netty.MinecraftDecoder";
    static final String QUEUE=ROOT+"protocol.netty.PlayPacketQueueOutboundHandler";
    static final String PLAY=ROOT+"connection.client.ClientPlaySessionHandler";
    static final String LOGIN="icu.h2l.login.auth.offline.command.LoginCommand";
    static final String AUTH="icu.h2l.login.auth.offline.service.OfflineAuthService";
    static final String HZPLAYER="icu.h2l.login.player.VelocityHyperZonePlayer";
    static final Set<String> TARGETS=Set.of(CONN,PLAYER,ENCODER,DECODER,QUEUE,PLAY,LOGIN,AUTH,HZPLAYER);
    static final Set<String> ENUMS=Set.of("HANDSHAKE","HANDSHAKING","STATUS","LOGIN","CONFIG","CONFIGURATION","PLAY","CLIENTBOUND","SERVERBOUND");
    static final String CTX="Lio/netty/channel/ChannelHandlerContext;";
    static final String BUF="Lio/netty/buffer/ByteBuf;";
    static final String PACKET="L"+ROOT.replace('.','/')+"protocol/MinecraftPacket;";
    static final String STATE="L"+ROOT.replace('.','/')+"protocol/StateRegistry;";
    static final String COMPONENT="(Lnet/kyori/adventure/text/Component;)V";
    // Correlate raw UNKNOWN packet forwarding solely using object identity and
    // the decoder's already-parsed numeric ID; never read or parse a ByteBuf.
    static final Map<Long,Integer> tracked=new HashMap<>();
    static long sequence=0;

    static ObjectReference obj(Value v) {return v instanceof ObjectReference o?o:null;}
    static Value field(ObjectReference o,String name) {
        if(o==null)return null;
        Field f=o.referenceType().fieldByName(name);
        return f==null?null:o.getValue(f);
    }
    static String enumName(Value v) {
        Value n=field(obj(v),"name");
        return n instanceof StringReference s&&ENUMS.contains(s.value())?s.value():"?";
    }
    static String state(ObjectReference o) {return enumName(field(o,"state"));}
    static String pending(ObjectReference o) {
        return field(o,"pendingConfigurationSwitch") instanceof BooleanValue b?Boolean.toString(b.value()):"?";
    }
    static long id(ObjectReference o) {return o==null?-1:o.uniqueID();}
    static String packetClass(ObjectReference o) {
        return o==null?"NONE":o.referenceType().name();
    }
    static boolean related(ObjectReference o) {
        String n=packetClass(o);
        return n.equals(ROOT+"protocol.packet.chat.SystemChatPacket")
            || n.equals(ROOT+"protocol.packet.config.StartUpdatePacket")
            || n.equals(ROOT+"protocol.packet.config.FinishedUpdatePacket");
    }
    static ObjectReference channel(ObjectReference c) {return obj(field(c,"channel"));}
    static ObjectReference ctxChannel(Value c) {return channel(obj(field(obj(c),"pipeline")));}
    static int integerLocal(StackFrame f,String name) throws AbsentInformationException {
        LocalVariable variable=f.visibleVariableByName(name);
        if(variable==null||!(f.getValue(variable) instanceof IntegerValue v))
            throw new IllegalStateException("pinned numeric metadata local missing: "+name);
        return v.value();
    }
    static ObjectReference objectLocal(StackFrame f,String name) throws AbsentInformationException {
        LocalVariable variable=f.visibleVariableByName(name);
        if(variable==null)throw new IllegalStateException("pinned metadata local missing: "+name);
        return obj(f.getValue(variable));
    }
    static void arm(VirtualMachine vm,ReferenceType type) {
        for(Method m:type.methods()) {
            String t=type.name(), n=m.name(), s=m.signature();
            long bci=-1;
            if(t.equals(ENCODER)&&n.equals("encode")&&s.equals("("+CTX+PACKET+BUF+")V"))
                bci=10; // exact pinned 4.4.1 and 4.4.2: numeric packetId local initialized.
            if(t.equals(DECODER)&&n.equals("tryDecode")&&s.equals("("+CTX+BUF+")V"))
                bci=44; // exact pinned decoder: packetId and optional decoded packet locals initialized.
            if(t.equals(CONN)&&((n.equals("write")&&s.equals("(Ljava/lang/Object;)Lio/netty/channel/ChannelFuture;"))
                ||(n.equals("delayedWrite")&&s.equals("(Ljava/lang/Object;)V"))
                ||(n.equals("setState")&&s.equals("("+STATE+")V"))
                ||(n.equals("addPlayPacketQueueOutboundHandler")&&s.equals("()V"))))
                bci=0;
            if(t.equals(ENCODER)&&n.equals("setState")&&s.equals("("+STATE+")V"))bci=0;
            if(t.equals(QUEUE)&&((n.equals("write")&&s.equals("("+CTX+"Ljava/lang/Object;Lio/netty/channel/ChannelPromise;)V"))
                ||(n.equals("handlerRemoved")&&s.equals("("+CTX+")V"))))bci=0;
            if(t.equals(PLAYER)&&((n.equals("sendMessage")&&s.equals(COMPONENT))
                ||(Set.of("switchToConfigState","lambda$switchToConfigState$0").contains(n)&&s.equals("()V"))))bci=0;
            if(t.equals(PLAY)&&n.equals("handle")&&s.equals("(L"+ROOT.replace('.','/')+"protocol/packet/config/FinishedUpdatePacket;)Z"))bci=0;
            if(t.equals(HZPLAYER)&&n.equals("sendMessage")&&s.equals(COMPONENT))bci=0;
            if(t.equals(LOGIN)&&n.equals("execute")&&s.equals("(Licu/h2l/api/command/HyperChatCommandInvocation;)V"))
                bci=169; // after login/loginAs returned, immediately before result message send.
            if(t.equals(AUTH)&&n.equals("loginInternal")&&s.equals("(Lcom/velocitypowered/api/proxy/Player;Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;)Licu/h2l/login/auth/offline/service/OfflineAuthService$Result;"))
                bci=567; // verified pinned submitCredential/overVerify success branch; no locals read.
            if(bci<0)continue;
            Location location=bci==0?m.location():m.locationOfCodeIndex(bci);
            if(location==null)throw new IllegalStateException("unexpected pinned diagnostic bytecode "+t+"."+n);
            BreakpointRequest req=vm.eventRequestManager().createBreakpointRequest(location);
            req.setSuspendPolicy(EventRequest.SUSPEND_EVENT_THREAD);req.enable();
            System.out.println("ARM "+t+"."+n+" bci="+bci);
        }
    }
    static void emit(BreakpointEvent e,String message,boolean frames) throws IncompatibleThreadStateException {
        long n=++sequence;
        System.out.println("NATIVE#"+n+" thread="+e.thread().uniqueID()+" "+message);
        if(frames) {
            int index=0;
            for(StackFrame f:e.thread().frames(0,Math.min(20,e.thread().frameCount()))) {
                Location loc=f.location();String c=loc.declaringType().name();
                // Whitelist source class namespaces rather than arbitrary data.
                if(c.startsWith(ROOT)||c.startsWith("icu.h2l.")||c.startsWith("io.netty."))
                    System.out.println("FRAME#"+n+" index="+index+" "+c+"."+loc.method().name()+" line="+loc.lineNumber()+" bci="+loc.codeIndex());
                ++index;
            }
        }
    }
    static void event(BreakpointEvent e) throws Exception {
        StackFrame f=e.thread().frame(0);
        String t=e.location().declaringType().name(),n=e.location().method().name();
        ObjectReference self=f.thisObject();
        List<Value> a=(t.equals(ENCODER)||t.equals(DECODER)||t.equals(CONN)||t.equals(QUEUE))
            ?f.getArgumentValues():List.of(); // Never retrieve HZL, player-message or command invocation arguments.
        if(t.equals(ENCODER)&&n.equals("encode")) {
            ObjectReference p=obj(a.get(1));
            int packetId=integerLocal(f,"packetId");
            if(related(p)||packetId==125||packetId==121)
                emit(e,"ENCODE channel="+id(ctxChannel(a.getFirst()))+" encoder="+id(self)+" state="+state(self)+
                    " direction="+enumName(field(self,"direction"))+" packet="+id(p)+" class="+packetClass(p)+" id="+packetId,true);
        } else if(t.equals(DECODER)) {
            int packetId=integerLocal(f,"packetId");
            ObjectReference raw=obj(a.get(1)),p=objectLocal(f,"packet");
            // Update for every reuse of the raw buffer; retain only selected IDs.
            tracked.remove(id(raw));
            if(p==null&&(packetId==125||packetId==121)) tracked.put(id(raw),packetId);
            if(tracked.size()>256)throw new IllegalStateException("diagnostic buffer correlation limit");
            if(related(p)||packetId==125||packetId==121)
                emit(e,"DECODE channel="+id(ctxChannel(a.getFirst()))+" decoder="+id(self)+" state="+state(self)+
                    " direction="+enumName(field(self,"direction"))+" raw="+id(raw)+" packet="+id(p)+
                    " class="+packetClass(p)+" id="+packetId,false);
        } else if(t.equals(CONN)) {
            if(n.equals("write")||n.equals("delayedWrite")) {
                ObjectReference p=obj(a.getFirst());Integer raw=tracked.get(id(p));
                if(related(p)||raw!=null)
                    emit(e,"WRITE "+n+" channel="+id(channel(self))+" conn="+id(self)+" state="+state(self)+
                        " pending="+pending(self)+" packet="+id(p)+" class="+packetClass(p)+" parsedRawId="+(raw==null?-1:raw),true);
            } else if(n.equals("setState"))
                emit(e,"CONN_STATE channel="+id(channel(self))+" conn="+id(self)+" old="+state(self)+
                    " next="+enumName(a.getFirst())+" pending="+pending(self),true);
            else emit(e,"QUEUE_INSTALL channel="+id(channel(self))+" conn="+id(self)+" state="+state(self)+
                " pending="+pending(self),true);
        } else if(t.equals(ENCODER))
            emit(e,"ENCODER_STATE encoder="+id(self)+" old="+state(self)+" next="+enumName(a.getFirst()),false);
        else if(t.equals(QUEUE)) {
            ObjectReference p=n.equals("write")?obj(a.get(1)):null;
            Integer raw=tracked.get(id(p));
            if(n.equals("handlerRemoved")||related(p)||raw!=null)
                emit(e,"QUEUE "+n+" channel="+id(ctxChannel(a.getFirst()))+" packet="+id(p)+" class="+packetClass(p)+
                    " parsedRawId="+(raw==null?-1:raw),true);
        } else if(t.equals(PLAYER)) {
            ObjectReference c=obj(field(self,"connection"));
            emit(e,"PLAYER "+n+" channel="+id(channel(c))+" conn="+id(c)+" state="+state(c)+" pending="+pending(c),true);
        } else if(t.equals(PLAY)) {
            ObjectReference c=obj(field(obj(field(self,"player")),"connection"));
            emit(e,"PLAY_ACK channel="+id(channel(c))+" conn="+id(c)+" state="+state(c)+" pending="+pending(c),true);
        } else {
            // HZL call sites only. Never inspect invocation, Result, component,
            // player identity, password, credential, or any non-enum string.
            emit(e,"HZL "+t+"."+n+" bci="+e.location().codeIndex(),true);
        }
    }
    public static void main(String[] args) throws Exception {
        if(args.length!=1||!args[0].matches("[0-9]{1,5}"))throw new IllegalArgumentException("loopback debugger port");
        AttachingConnector connector=Bootstrap.virtualMachineManager().attachingConnectors().stream()
            .filter(c->c.name().equals("com.sun.jdi.SocketAttach")).findFirst().orElseThrow();
        var options=connector.defaultArguments();
        options.get("hostname").setValue("127.0.0.1");
        options.get("port").setValue(args[0]);options.get("timeout").setValue("10000");
        VirtualMachine vm=connector.attach(options);
        try {
            for(String target:TARGETS) {
                ClassPrepareRequest req=vm.eventRequestManager().createClassPrepareRequest();
                req.addClassFilter(target);req.setSuspendPolicy(EventRequest.SUSPEND_EVENT_THREAD);req.enable();
                for(ReferenceType type:vm.classesByName(target))if(type.isPrepared())arm(vm,type);
            }
            System.out.println("ATTACHED native phase metadata only");
            vm.resume();
            int hits=0;
            while(hits<16000) {
                EventSet events=vm.eventQueue().remove();
                try {
                    for(Event e:events) {
                        if(e instanceof ClassPrepareEvent p)arm(vm,p.referenceType());
                        if(e instanceof BreakpointEvent b){event(b);hits++;}
                        if(e instanceof VMDeathEvent||e instanceof VMDisconnectEvent)return;
                    }
                } finally {events.resume();}
            }
            System.out.println("TRACE_LIMIT");
        } catch(VMDisconnectedException ignored) {
        } finally {try{vm.dispose();}catch(VMDisconnectedException ignored){}}
    }
}

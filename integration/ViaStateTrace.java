// SPDX-License-Identifier: AGPL-3.0-or-later
// Diagnostic only; no target invocation, packet contents, field writes or deployment.
import com.sun.jdi.*;
import com.sun.jdi.connect.*;
import com.sun.jdi.event.*;
import com.sun.jdi.request.*;
import java.util.*;

class ViaStateTrace {
    static final String ROOT="net.raphimc.viaproxy.proxy.";
    static final String SESSION=ROOT+"session.ProxyConnection";
    static final String IN=ROOT+"client2proxy.Client2ProxyHandler";
    static final String OUT=ROOT+"proxy2server.Proxy2ServerHandler";
    static final String INFO="com.viaversion.viaversion.connection.ProtocolInfoImpl";
    static final Set<String> TARGETS=Set.of(SESSION,IN,OUT,INFO);
    static final Set<String> STATES=Set.of("HANDSHAKING","STATUS","LOGIN","CONFIGURATION","PLAY","TRANSFER");
    static Value field(ObjectReference o,String name) {
        if(o==null) return null;
        Field f=o.referenceType().fieldByName(name);
        return f==null?null:o.getValue(f);
    }
    static ObjectReference object(Value v) { return v instanceof ObjectReference o?o:null; }
    static String state(Value v) {
        Value name=field(object(v),"name");
        if(name instanceof StringReference s && STATES.contains(s.value())) return s.value();
        return "?";
    }
    static void arm(VirtualMachine vm,ReferenceType t) {
        for(Method m:t.methods()) {
            String type=t.name(), method=m.name();
            boolean packet=(type.equals(IN)||type.equals(OUT)) && method.equals("channelRead0") &&
                m.signature().equals("(Lio/netty/channel/ChannelHandlerContext;Lnet/raphimc/netminecraft/packet/Packet;)V");
            boolean transition=type.equals(SESSION) && Set.of("setC2pConnectionState","setP2sConnectionState").contains(method);
            boolean translator=type.equals(INFO) && Set.of("setClientState","setServerState").contains(method);
            if(!packet&&!transition&&!translator) continue;
            BreakpointRequest r=vm.eventRequestManager().createBreakpointRequest(m.location());
            r.setSuspendPolicy(EventRequest.SUSPEND_EVENT_THREAD);
            r.enable();
            System.out.println("ARM "+type+"."+method);
        }
    }
    static String states(ObjectReference session) {
        ObjectReference uc=object(field(session,"userConnection"));
        ObjectReference info=object(field(uc,"protocolInfo"));
        return "c2p="+state(field(session,"c2pConnectionState"))+" p2s="+state(field(session,"p2sConnectionState"))+
            " viaClient="+state(field(info,"clientState"))+" viaServer="+state(field(info,"serverState"));
    }
    static void event(BreakpointEvent b) throws Exception {
        StackFrame f=b.thread().frame(0);
        String type=b.location().declaringType().name(), method=b.location().method().name();
        List<Value> args=f.getArgumentValues();
        ObjectReference self=f.thisObject();
        if(type.equals(SESSION)) {
            System.out.println("SESSION#"+self.uniqueID()+" "+method+" next="+state(args.getFirst())+" "+states(self));
        } else if(type.equals(INFO)) {
            System.out.println("TRANSLATOR#"+self.uniqueID()+" "+method+" next="+state(args.getFirst())+
                " client="+state(field(self,"clientState"))+" server="+state(field(self,"serverState")));
        } else {
            ObjectReference packet=object(args.get(1));
            if(packet==null) return;
            String name=packet.referenceType().name();
            String simple=name.substring(name.lastIndexOf('.')+1);
            ObjectReference session=object(field(self,"proxyConnection"));
            if(session==null) return;
            String snapshot=states(session);
            Value raw=field(packet,"packetId");
            int id=raw instanceof IntegerValue n?n.value():-1;
            // Emit only boundary-related class/ID/state metadata, never the packet payload.
            if(snapshot.contains("=CONFIGURATION") || id==125 || id==105 ||
                simple.contains("Configuration") || simple.contains("LoginAcknowledged") ||
                simple.contains("LoginGameProfile")) {
                System.out.println("PACKET#"+session.uniqueID()+" "+(type.equals(IN)?"C2P":"P2S")+
                    " class="+simple+" id="+id+" "+snapshot);
            }
        }
    }
    public static void main(String[] args) throws Exception {
        if(args.length!=1||!args[0].matches("[0-9]{1,5}")) throw new IllegalArgumentException("port");
        AttachingConnector connector=Bootstrap.virtualMachineManager().attachingConnectors().stream()
            .filter(c->c.name().equals("com.sun.jdi.SocketAttach")).findFirst().orElseThrow();
        var options=connector.defaultArguments();
        options.get("hostname").setValue("127.0.0.1");
        options.get("port").setValue(args[0]);
        options.get("timeout").setValue("10000");
        VirtualMachine vm=connector.attach(options);
        try {
            for(String target:TARGETS) {
                ClassPrepareRequest r=vm.eventRequestManager().createClassPrepareRequest();
                r.addClassFilter(target); r.setSuspendPolicy(EventRequest.SUSPEND_EVENT_THREAD); r.enable();
                for(ReferenceType t:vm.classesByName(target)) if(t.isPrepared()) arm(vm,t);
            }
            System.out.println("ATTACHED state metadata only");
            int hits=0;
            while(hits<3000) {
                EventSet events=vm.eventQueue().remove();
                try {
                    for(Event e:events) {
                        if(e instanceof ClassPrepareEvent p) arm(vm,p.referenceType());
                        if(e instanceof BreakpointEvent b) { event(b); hits++; }
                        if(e instanceof VMDeathEvent || e instanceof VMDisconnectEvent) return;
                    }
                } finally { events.resume(); }
            }
            System.out.println("TRACE_LIMIT");
        } catch(VMDisconnectedException ignored) {
        } finally { try { vm.dispose(); } catch(VMDisconnectedException ignored) {} }
    }
}

// SPDX-License-Identifier: AGPL-3.0-or-later
// Disposable loopback-only diagnostic; never package or deploy with plugin jars.
import com.sun.jdi.*;
import com.sun.jdi.connect.*;
import com.sun.jdi.event.*;
import com.sun.jdi.request.*;
import java.util.*;

class ConnectionTrace {
    private static final String CONNECTION="com.velocitypowered.proxy.connection.MinecraftConnection";
    private static final String PLAYER="com.velocitypowered.proxy.connection.client.ConnectedPlayer";
    private static final String GUARD="org.hzlvps.spigot.ChannelAdmission";
    private static final String NATIVE="net.minecraft.network.Connection";
    private static final String HANDSHAKE="net.minecraft.server.network.ServerHandshakePacketListenerImpl";
    private static final Set<String> TARGETS=Set.of(CONNECTION,PLAYER,GUARD,GUARD+"$Raw",GUARD+"$Decoded",NATIVE,HANDSHAKE);

    static void arm(VirtualMachine vm, ReferenceType type) {
        for (Method m:type.methods()) {
            boolean connection=type.name().equals(CONNECTION) && m.name().equals("exceptionCaught")
                && m.signature().endsWith("Ljava/lang/Throwable;)V");
            boolean player=type.name().equals(PLAYER) && m.name().equals("handleConnectionException")
                && m.signature().contains("Ljava/lang/Throwable;Z");
            boolean reject=type.name().equals(GUARD) && m.name().equals("reject") && m.signature().equals("()V");
            boolean inbound=(type.name().equals(GUARD+"$Raw") || type.name().equals(GUARD+"$Decoded") || type.name().equals(NATIVE))
                && m.name().equals("exceptionCaught") && m.signature().endsWith("Ljava/lang/Throwable;)V");
            boolean handshake=type.name().equals(HANDSHAKE) && m.name().equals("handleIntention")
                && m.signature().equals("(Lnet/minecraft/network/protocol/handshake/ClientIntentionPacket;)V");
            if (handshake) {
                // Bytecode 158 is the native IGNORE_STATUS branch in the pinned Spigot 26.4.
                Location loc=m.locationOfCodeIndex(158);
                if (loc==null) throw new IllegalStateException("unexpected native status branch location");
                BreakpointRequest ignore=vm.eventRequestManager().createBreakpointRequest(loc);
                ignore.setSuspendPolicy(EventRequest.SUSPEND_EVENT_THREAD); ignore.enable();
                System.out.println("ARM native status-ignore bci=158");
            }
            if (!connection && !player && !reject && !inbound && !handshake) continue;
            BreakpointRequest r=vm.eventRequestManager().createBreakpointRequest(m.location());
            r.setSuspendPolicy(EventRequest.SUSPEND_EVENT_THREAD);
            r.enable();
            System.out.println("ARM "+type.name()+"."+m.name());
        }
    }
    static String safe(String s) { return s.replace("\r"," ").replace("\n"," "); }
    static void describe(ObjectReference t) {
        // Read fields only. Do not invoke target methods, mutate objects or inspect
        // any credentials/packets. Throwable message is local diagnostic data.
        for (int depth=0; t!=null && depth<4; depth++) {
            ReferenceType type=t.referenceType();
            Field message=type.fieldByName("detailMessage");
            Value v=message==null?null:t.getValue(message);
            System.out.println("THROWABLE "+type.name()+" "+(v instanceof StringReference s?safe(s.value()):""));
            Field cause=type.fieldByName("cause");
            Value c=cause==null?null:t.getValue(cause);
            if (!(c instanceof ObjectReference next) || next.equals(t)) break;
            t=next;
        }
    }
    static Value field(ObjectReference obj,String name) {
        if (obj==null) return null;
        Field f=obj.referenceType().fieldByName(name);
        return f==null?null:obj.getValue(f);
    }
    static void nativeStatus(StackFrame frame,long codeIndex) {
        ObjectReference instance=frame.thisObject();
        Value server=field(instance,"server");
        if (!(server instanceof ObjectReference s)) return;
        Field status=s.referenceType().allFields().stream()
            .filter(f->f.name().equals("status") && f.declaringType().name().equals("net.minecraft.server.MinecraftServer"))
            .findFirst().orElse(null);
        String readiness=status==null?"unknown":s.getValue(status)==null?"absent":"present";
        if (codeIndex==158) {
            System.out.println("NATIVE_STATUS_IGNORED status="+readiness);
            return;
        }
        List<Value> args=frame.getArgumentValues();
        if (args.size()==1 && args.getFirst() instanceof ObjectReference packet) {
            Value intent=field(packet,"intention");
            if (intent instanceof ObjectReference i && field(i,"name") instanceof StringReference n && n.value().equals("STATUS")) {
                System.out.println("NATIVE_STATUS_ENTRY status="+readiness);
            }
        }
    }
    static void guard(StackFrame f) {
        ObjectReference obj=f.thisObject();
        Value gate=field(obj,"gate");
        if (gate instanceof ObjectReference g && field(g,"state") instanceof ObjectReference state) {
            Value name=field(state,"name");
            System.out.println("GUARD_STATE "+(name instanceof StringReference s?s.value():"unknown")
                +" closing="+field(obj,"closing"));
        }
    }
    static void frames(ThreadReference thread) throws IncompatibleThreadStateException {
        for (StackFrame f:thread.frames(0,Math.min(thread.frameCount(),14))) {
            Location l=f.location();
            System.out.println("FRAME "+l.declaringType().name()+"."+l.method().name()+":"+l.lineNumber()+" bci="+l.codeIndex());
        }
    }
    public static void main(String[] args) throws Exception {
        if (args.length!=1 || !args[0].matches("[0-9]{1,5}")) throw new IllegalArgumentException("port");
        AttachingConnector c=Bootstrap.virtualMachineManager().attachingConnectors().stream()
            .filter(x->x.name().equals("com.sun.jdi.SocketAttach")).findFirst().orElseThrow();
        var a=c.defaultArguments();
        a.get("hostname").setValue("127.0.0.1");
        a.get("port").setValue(args[0]);
        a.get("timeout").setValue("10000");
        VirtualMachine vm=c.attach(a);
        for (String target:TARGETS) {
            ClassPrepareRequest r=vm.eventRequestManager().createClassPrepareRequest();
            r.addClassFilter(target); r.setSuspendPolicy(EventRequest.SUSPEND_EVENT_THREAD); r.enable();
            for (ReferenceType type:vm.classesByName(target)) if (type.isPrepared()) arm(vm,type);
        }
        System.out.println("ATTACHED private loopback diagnostic");
        vm.resume();
        try {
            while(true) {
                EventSet events=vm.eventQueue().remove();
                try {
                    for (Event e:events) {
                        if (e instanceof ClassPrepareEvent p) arm(vm,p.referenceType());
                        if (e instanceof BreakpointEvent b) {
                            System.out.println("HIT "+b.location().declaringType().name()+"."+b.location().method().name());
                            StackFrame frame=b.thread().frame(0);
                            if (b.location().declaringType().name().equals(GUARD)) guard(frame);
                            if (b.location().declaringType().name().equals(HANDSHAKE)) {
                                nativeStatus(frame,b.location().codeIndex());
                            }
                            List<Value> arguments=frame.getArgumentValues();
                            if (arguments.size()>1 && arguments.get(1) instanceof ObjectReference t) describe(t);
                            frames(b.thread());
                        }
                        if (e instanceof VMDisconnectEvent) return;
                    }
                } finally { events.resume(); }
            }
        } catch (VMDisconnectedException gone) {
            System.out.println("DETACHED");
        }
    }
}

// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.spigot;

import java.io.IOException;
import java.net.InetAddress;
import java.security.SecureRandom;
import java.time.Duration;
import java.util.Arrays;
import java.util.List;
import java.util.UUID;
import java.util.function.LongSupplier;
import org.hzlvps.bridge.AdmissionAttempt;
import org.hzlvps.bridge.AdmissionProtocol;
import org.hzlvps.bridge.ClientVersionMetadata;
import org.hzlvps.bridge.ForwardingAttempt;
import org.hzlvps.bridge.ForwardingFailure;
import org.hzlvps.bridge.ModernForwarding;
import org.hzlvps.bridge.VerifiedForwarding;
import static org.hzlvps.bridge.ForwardingFailure.Reason.*;

/** Exact connection-local state: metadata alone can never release the held hello. */
final class LoginGate implements AutoCloseable {
    enum State { NEW, FORWARDING, ADMISSION, RELEASED, CLOSED }
    static final Duration TIMEOUT = Duration.ofSeconds(5);
    static final String FORWARDING = "velocity:player_info";
    private static final SecureRandom RANDOM = new SecureRandom();
    private final BackendConfig config;
    private final InetAddress actualPeer;
    private final LongSupplier clock;
    private final boolean versionMetadata;
    private State state = State.NEW;
    private ForwardingAttempt forwarding;
    private AdmissionAttempt admission;
    private VerifiedForwarding metadata;
    private int forwardId;
    private record Secret(byte[] bytes) implements AutoCloseable {
        @Override public void close() { Arrays.fill(bytes, (byte)0); }
    }
    record Query(int transaction, String channel, byte[] payload) {
        Query { payload = payload.clone(); }
        @Override public byte[] payload() { return payload.clone(); }
    }
    record Outcome(Query next, VerifiedForwarding verified, ClientVersionMetadata.Info clientVersion) {}

    LoginGate(BackendConfig config, InetAddress actualPeer, LongSupplier clock) {
        this(config,actualPeer,clock,false);
    }
    LoginGate(BackendConfig config, InetAddress actualPeer, LongSupplier clock,boolean versionMetadata) {
        this.config = config; this.actualPeer = actualPeer; this.clock = clock;this.versionMetadata=versionMetadata;
    }
    State state() { return state; }
    Query begin(String name, UUID id) throws ForwardingFailure, IOException {
        try {
            if (state != State.NEW) throw new ForwardingFailure(INVALID_STATE);
            if (id == null || id.equals(new UUID(0,0))) throw new ForwardingFailure(INVALID_IDENTITY);
            if (!config.permits(actualPeer)) throw new ForwardingFailure(UNTRUSTED_PEER);
            forwardId = RANDOM.nextInt(Integer.MAX_VALUE);
            try (var key = new Secret(config.forwardingCopy())) {
                forwarding = ForwardingAttempt.begin(actualPeer, List.of(config.peer()), forwardId, name, id,
                    key.bytes(), TIMEOUT, clock);
            }
            state = State.FORWARDING;
            return new Query(forwardId, FORWARDING, new byte[]{ModernForwarding.REQUESTED_VERSION});
        } catch (ForwardingFailure | IOException | RuntimeException e) { close(); throw e; }
    }
    Outcome reply(int transaction, boolean accepted, byte[] payload) throws ForwardingFailure, IOException {
        try {
            if (!config.permits(actualPeer)) throw new ForwardingFailure(UNTRUSTED_PEER);
            if (state == State.FORWARDING) {
                metadata = forwarding.response(transaction, accepted, payload);
                forwarding.close(); forwarding = null;
                // Native Spigot 26.4 only accepts this property-name grammar.
                // Reject rather than silently discard authenticated identity properties.
                for (var property : metadata.properties()) {
                    if (!property.name().matches("[A-Za-z0-9_]{1,16}")) throw new ForwardingFailure(INVALID_FORMAT);
                }
                int id;
                do { id = RANDOM.nextInt(Integer.MAX_VALUE); } while (id == forwardId);
                try (var key = new Secret(config.admissionCopy())) {
                    admission = AdmissionAttempt.begin(metadata, config.target(), id, key.bytes(), TIMEOUT, clock);
                }
                state = State.ADMISSION;
                return new Outcome(new Query(id, versionMetadata?ClientVersionMetadata.BACK_CHANNEL:AdmissionProtocol.CHANNEL, admission.request()), null,null);
            }
            if (state == State.ADMISSION) {
                // Original challenge proof and verifier are unchanged, even on the new negotiated channel.
                admission.response(transaction, accepted, versionMetadata?ClientVersionMetadata.backendProof(payload):payload);
                ClientVersionMetadata.Info info=null;
                if(versionMetadata)try(var key=new Secret(config.admissionCopy())){
                    info=ClientVersionMetadata.readBackend(payload,key.bytes());
                }
                admission.close(); admission = null;
                VerifiedForwarding proof = metadata; metadata = null;
                state = State.RELEASED;
                return new Outcome(null, proof,info);
            }
            throw new ForwardingFailure(INVALID_STATE);
        } catch (ForwardingFailure | IOException | RuntimeException e) { close(); throw e; }
    }
    @Override public void close() {
        state = State.CLOSED;
        if (forwarding != null) { forwarding.close(); forwarding = null; }
        if (admission != null) { admission.close(); admission = null; }
        metadata = null;
    }
}

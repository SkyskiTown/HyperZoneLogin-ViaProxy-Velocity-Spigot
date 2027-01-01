// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.bridge;

import java.security.MessageDigest;
import java.security.SecureRandom;
import java.time.Duration;
import java.util.Arrays;
import java.util.function.LongSupplier;
import static org.hzlvps.bridge.ForwardingFailure.Reason.*;

/** A single backend-connection proof. Never use it as a reusable login token. */
public final class AdmissionAttempt implements AutoCloseable {
    public enum State { WAITING, PROOF_VERIFIED_ONLY, REJECTED, CLOSED }
    private static final SecureRandom RANDOM = new SecureRandom();
    private final int id;
    private final byte[] challenge;
    private final byte[] expectedProof;
    private final LongSupplier clock;
    private final long started;
    private final long timeoutNanos;
    private State state = State.WAITING;

    /**
     * Must be created independently for each actual backend socket, after its
     * ForwardingAttempt verified metadata. Only accept its response from that socket.
     * Key must be independent of the forwarding key, unique per registered backend.
     */
    public static AdmissionAttempt begin(VerifiedForwarding profile, String target, int transactionId,
                                         byte[] key, Duration timeout, LongSupplier monotonicClock)
            throws ForwardingFailure {
        AdmissionProtocol.validateKey(key);
        if (timeout == null || timeout.isNegative() || timeout.isZero()
            || timeout.compareTo(Duration.ofSeconds(10)) > 0 || monotonicClock == null) {
            throw new ForwardingFailure(INVALID_CONFIG);
        }
        byte[] nonce = new byte[32];
        RANDOM.nextBytes(nonce);
        byte[] challenge = AdmissionProtocol.challenge(transactionId, target, nonce, profile);
        return new AdmissionAttempt(transactionId, challenge, AdmissionProtocol.mac(challenge, key),
                                    timeout.toNanos(), monotonicClock);
    }

    private AdmissionAttempt(int id, byte[] challenge, byte[] proof, long timeoutNanos, LongSupplier clock) {
        this.id = id;
        this.challenge = challenge;
        this.expectedProof = proof;
        this.clock = clock;
        this.started = clock.getAsLong();
        this.timeoutNanos = timeoutNanos;
    }

    public synchronized State state() { return state; }
    public synchronized byte[] request() throws ForwardingFailure {
        checkDeadline();
        return challenge.clone();
    }
    public synchronized void checkDeadline() throws ForwardingFailure {
        if (state != State.WAITING) throw new ForwardingFailure(INVALID_STATE);
        long elapsed = clock.getAsLong() - started;
        if (elapsed < 0 || elapsed >= timeoutNanos) {
            reject();
            throw new ForwardingFailure(TIMEOUT);
        }
    }

    /** Exactly one successful MAC comparison; close the actual socket on any failure. */
    public synchronized void response(int replyId, boolean accepted, byte[] proof) throws ForwardingFailure {
        if (state != State.WAITING) {
            if (state == State.PROOF_VERIFIED_ONLY) reject();
            throw new ForwardingFailure(INVALID_STATE);
        }
        try {
            checkDeadline();
            if (replyId != id) throw new ForwardingFailure(TRANSACTION_MISMATCH);
            if (!accepted) throw new ForwardingFailure(DECLINED);
            if (proof == null || proof.length != expectedProof.length) {
                throw new ForwardingFailure(INVALID_SIZE);
            }
            if (!MessageDigest.isEqual(expectedProof, proof.clone())) throw new ForwardingFailure(INVALID_MAC);
            state = State.PROOF_VERIFIED_ONLY;
        } catch (ForwardingFailure f) {
            reject();
            throw f;
        } finally {
            Arrays.fill(expectedProof, (byte)0);
        }
    }

    private void reject() {
        state = State.REJECTED;
        Arrays.fill(expectedProof, (byte)0);
    }
    @Override public synchronized void close() {
        state = State.CLOSED;
        Arrays.fill(expectedProof, (byte)0);
    }
}

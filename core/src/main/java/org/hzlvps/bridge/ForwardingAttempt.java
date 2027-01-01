// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.bridge;

import java.net.InetAddress;
import java.time.Duration;
import java.util.Arrays;
import java.util.Collection;
import java.util.HashSet;
import java.util.Set;
import java.util.UUID;
import java.util.function.LongSupplier;

import static org.hzlvps.bridge.ForwardingFailure.Reason.*;

/** One-shot connection-local forwarding query. This state machine cannot grant game admission. */
public final class ForwardingAttempt implements AutoCloseable {
    public enum State { WAITING_FOR_REPLY, METADATA_VERIFIED_ONLY, REJECTED, CLOSED }

    private final int transactionId;
    private final String expectedName;
    private final UUID expectedUuid;
    private final byte[] secret;
    private final LongSupplier monotonicNanos;
    private final long startedAt;
    private final long timeoutNanos;
    private State state = State.WAITING_FOR_REPLY;

    /**
     * Construct only from the actual private transport socket peer, not the forwarded address.
     * Exactly one explicit numeric peer allowlist entry must match; no CIDR/hostname/wildcard.
     * Integration must close the socket on any failure and enforce an independent scheduled timeout.
     */
    public static ForwardingAttempt begin(InetAddress actualPeer, Collection<String> peerLiterals,
                                          int transactionId, String expectedName, UUID expectedUuid,
                                          byte[] secret, Duration timeout, LongSupplier clock)
            throws ForwardingFailure {
        if (actualPeer == null || peerLiterals == null || peerLiterals.isEmpty()
            || peerLiterals.size() > 64 || transactionId < 0 || clock == null
            || timeout == null || timeout.isZero() || timeout.isNegative()
            || timeout.compareTo(Duration.ofSeconds(30)) > 0) {
            throw new ForwardingFailure(INVALID_CONFIG);
        }
        ModernForwarding.validateExpected(expectedName, expectedUuid);
        ModernForwarding.validateSecret(secret);
        Set<InetAddress> allowed = new HashSet<>();
        for (String literal : peerLiterals) {
            try {
                allowed.add(ModernForwarding.literalAddress(literal));
            } catch (ForwardingFailure f) {
                throw new ForwardingFailure(INVALID_CONFIG);
            }
        }
        if (!allowed.contains(actualPeer)) throw new ForwardingFailure(UNTRUSTED_PEER);
        return new ForwardingAttempt(transactionId, expectedName, expectedUuid, secret,
                                     timeout.toNanos(), clock);
    }

    private ForwardingAttempt(int transactionId, String expectedName, UUID expectedUuid,
                              byte[] secret, long timeoutNanos, LongSupplier clock) {
        this.transactionId = transactionId;
        this.expectedName = expectedName;
        this.expectedUuid = expectedUuid;
        this.secret = secret.clone();
        this.timeoutNanos = timeoutNanos;
        this.monotonicNanos = clock;
        this.startedAt = clock.getAsLong();
    }
    public int transactionId() { return transactionId; }
    public synchronized State state() { return state; }

    /** Called by the actual channel's deadline scheduler. No sleeping or network I/O here. */
    public synchronized void checkDeadline() throws ForwardingFailure {
        if (state != State.WAITING_FOR_REPLY) throw new ForwardingFailure(INVALID_STATE);
        long elapsed = monotonicNanos.getAsLong() - startedAt;
        if (elapsed < 0 || elapsed >= timeoutNanos) {
            reject();
            throw new ForwardingFailure(TIMEOUT);
        }
    }

    /** Any first failure consumes the attempt; any duplicate is rejected. */
    public synchronized VerifiedForwarding response(int replyId, boolean accepted, byte[] payload)
            throws ForwardingFailure {
        if (state != State.WAITING_FOR_REPLY) {
            if (state == State.METADATA_VERIFIED_ONLY) reject();
            throw new ForwardingFailure(INVALID_STATE);
        }
        try {
            checkDeadline();
            if (replyId != transactionId) throw new ForwardingFailure(TRANSACTION_MISMATCH);
            if (!accepted) throw new ForwardingFailure(DECLINED);
            VerifiedForwarding result = ModernForwarding.verify(payload, secret, expectedName, expectedUuid);
            state = State.METADATA_VERIFIED_ONLY;
            return result;
        } catch (ForwardingFailure f) {
            reject();
            throw f;
        } finally {
            Arrays.fill(secret, (byte)0);
        }
    }

    private void reject() {
        state = State.REJECTED;
        Arrays.fill(secret, (byte)0);
    }

    @Override public synchronized void close() {
        state = State.CLOSED;
        Arrays.fill(secret, (byte)0);
    }
}

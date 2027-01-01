// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.bridge;

/** Safe failure classification. No key, user identity or packet content is included. */
public final class ForwardingFailure extends Exception {
    private static final long serialVersionUID = 1L;
    public enum Reason {
        INVALID_CONFIG, UNTRUSTED_PEER, INVALID_STATE, TIMEOUT, TRANSACTION_MISMATCH,
        DECLINED, INVALID_SIZE, INVALID_MAC, INVALID_FORMAT, UNSUPPORTED_VERSION,
        INVALID_IDENTITY, IDENTITY_MISMATCH
    }
    private final Reason reason;
    public ForwardingFailure(Reason reason) {
        super(reason.name());
        this.reason = reason;
    }
    public Reason reason() { return reason; }
}

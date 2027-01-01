// SPDX-License-Identifier: GPL-3.0-or-later
package org.hzlvps.bridge;

import java.net.InetAddress;
import java.util.List;
import java.util.Objects;
import java.util.UUID;

/** MAC-validated forwarding metadata, NOT authentication or permission to enter a world. */
public record VerifiedForwarding(InetAddress address, UUID uuid, String name,
                                List<Property> properties) {
    public VerifiedForwarding {
        Objects.requireNonNull(address);
        Objects.requireNonNull(uuid);
        Objects.requireNonNull(name);
        properties = List.copyOf(properties);
    }
    public record Property(String name, String value, String signature) {
        public Property {
            Objects.requireNonNull(name);
            Objects.requireNonNull(value);
        }
        @Override public String toString() { return "Property[redacted]"; }
    }
    @Override public String toString() { return "VerifiedForwarding[redacted]"; }
}

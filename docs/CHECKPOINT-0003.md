# 0003 — per-connection admission proof (pre-test checkpoint)

Status: source and synthetic tests only; actual run results are separate and must not be inferred from this file.

## Scope and remaining gates

Checkpoint 0002 preserves MAC-validated forwarding metadata but CORE-038 establishes that the same valid forwarding packet is accepted by two independent synthetic attempts. This checkpoint adds an independent, one-use challenge-response protocol to prevent reuse of an old admission proof. It does not change Velocity forwarding v1 or replace HyperZoneLogin. It does not perform authentication, authorize world access, add a real Spigot login-channel handler, support legacy protocols, protect the public client transport, or prove safety of any deployed configuration. All those tests remain open.

The backend must create exactly one attempt for each physical accepted backend connection, only after successful transport trust and forwarding metadata validation. Use a fresh 32-byte SecureRandom nonce, dedicated random 32-byte key per registered backend separate from the Velocity forwarding secret, exact registered backend name, fresh login transaction and a maximum ten-second monotonic challenge deadline. The proxy must obtain the identity from the actual authenticated live HyperZoneLogin session and actual server connection; no client-facing signing API, external authentication flag, or reusable ticket. Compare the entire identity, including exact property ordering, not just UUID. An independent scheduled socket timeout and closure on rejection are mandatory in integration. A valid proof is not an authorization to enter the world until all actual lifecycle and authentication gates complete. This model does not protect a compromised trusted proxy/backend or prevent an active relay on unauthenticated transport; network isolation and authenticated ingress are separate security requirements.

Wire v1: challenge = version u8 | transaction i32 big endian | target size u8 | ASCII target 1..64 bytes | nonce 32 bytes | SHA-256 profile digest 32 bytes. Exact length; no trailing bytes. Proof = HMAC-SHA256(dedicated key, ASCII domain "HZLVPS/admission/proof/v1" followed by NUL and exact challenge). Profile digest = SHA-256(ASCII domain "HZLVPS/admission/profile/v1" followed by NUL, i32 address length, address bytes, UUID 16 bytes big endian, i32 UTF-8 name length and bytes, i32 property count, each ordered property name/value length+bytes, signature-present byte, optional signature length+bytes). Strict encoding and bounded property payloads. Test fixture values are artificial and must never be deployed.

## Actual upstream API investigation (not tests)

- Both pinned local Velocity 4.4.1 and 4.4.2 JARs expose `ServerLoginPluginMessageEvent` in `com.velocitypowered.api.event.player`, with contents, exact backend `ServerConnection`, sequence ID and reply/unknown result. Official [Velocity source](https://github.com/PaperMC/Velocity/blob/3d6e9690ffdde2d7a995a10a5a927ae1516c897d/proxy/src/main/java/com/velocitypowered/proxy/connection/backend/LoginSessionHandler.java) sends modern forwarding from the live player's profile and fires this event for other backend login messages.
- HZL weekly `12d55c6a` exposes the current player accessor, current credentials, attached user and active game profile. In the pinned [LoginManager](https://github.com/HyperZoneLogin/HyperzoneLogin/blob/12d55c6adaa7bffdcf3c79d377dd427b7e56a7e1/velocity/src/main/kotlin/icu/h2l/login/manager/LoginManager.kt) resetVerify clears credentials without necessarily clearing the attached user. Therefore attached-user presence alone is not proof of current login. Integration must fail closed on missing or inconsistent live credentials, account identity, active profile, target and session.
- Local Spigot 26.4 inspection: native login query answer's unknown-payload decoder discards contents; an implementation must use an actual login-phase raw query interception with strict per-channel transaction state and socket gating, not assume a Bukkit plugin message handler can receive these bytes.
- No upstream source code or third-party JAR is included here.

## Test plan

Run the existing 38 cases plus 35 new ADM cases via the updated local Java 25 script; independently authored Python HMAC/profile fixture, cross-connection and same-connection replay, target/transaction/identity binding, malformed lengths, proof failure, deadline, concurrency and challenge sampling. Record every actual result and binary SHA in a separate immutable run record. Real Velocity, HyperZoneLogin, Spigot, ViaProxy, old clients and registration/login flows are NOT RUN in this checkpoint. No GitHub Actions.

The previous artifact and all preceding test records remain immutable.

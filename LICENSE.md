# Component licensing

Owner approved this licensing plan on 2027-01-01 for newly authored components in this repository, without changing the previous repository.

- `core/` (independent forwarding library, parser and tests), future Spigot bridge and ViaProxy extension: GPL-3.0-or-later. See [GPL text](LICENSES/GPL-3.0-or-later.txt).
- Velocity component directly integrated with the HyperZoneLogin API: AGPL-3.0-or-later. See [AGPL text](LICENSES/AGPL-3.0-or-later.txt). Checkpoint 0004 adds this component; its JAR includes the original GPL core under the GPLv3/AGPLv3 section 13 combined-work provisions and both license texts.
- Shared source must remain compatible with actual module dependencies. No upstream code or third-party JAR is included in the first core. Verify actual API license terms before introducing external dependencies. All corresponding own source, tests, build scripts and notices remain available in the repository, according to the applicable license.

Protocol-format references are factual interoperability references, not copied implementation. Upstream projects retain their respective copyright and licensing. The license texts are reproduced verbatim as permitted in each text.

---
name: homelab TOR storage server build
description: TOR (SYS-003) being set up as a Debian/Ubuntu + ZFS + Samba storage server for STL files — plan agreed, execution not started
type: project
---

Checklist saved at `input/lab/tor-storage-setup-checklist.md` (2026-09-18, from a Claude Code
session). Plan, not yet executed — the user said "we give it a go after dinner," so check whether
Phase 0 (physical access) has actually happened before assuming any of this is done.

**The decision, in brief**: user was running out of local Mac storage for STL files (50GB / 712
files at `~/Documents/STL`). Considered buying a consumer NAS, then was reminded the garage
homelab (`content/homelab/`) already has the hardware — landed on **TOR** (SYS-003, IBM x3650 M1):
already has an IT-mode flashed HBA (CTRL-003) and 8× 146GB SAS drives populated, zero purchases
needed. Bare-metal Ubuntu Server + ZFS (RAIDZ2) + Samba, not TrueNAS, not virtualized under
Proxmox — chosen for consistency with how the user manages the rest of the lab (config-as-code
habits) and because it's simpler to reason about than HBA passthrough.

**Scope deliberately cut for v1** (user's call, not a constraint discovered later): no UPS
(SURTR-01/02 sit unused in inventory but wiring them in was explicitly deferred), no backup
(important files already live in S3; revisit once this is stable), no NFS/K8s integration for
ODEN yet, no photos/Immich, no external publishing. Just download/sort/print STL files from the
Mac over SMB.

**How to apply**: if a future session picks this up, read the checklist file first to see how far
execution got (it has checkboxes). If TOR is fully built and this file still says "not started,"
this memory is stale — update or delete it. Once done, this also becomes the natural source
material for a `content/homelab/` narrative post (same pattern as the other builds there).

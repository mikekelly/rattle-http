# rattle-http

The programme index and shared design for **rattle-cat**, a tracer bullet for post-quantum
HTTPS in [Rattle](https://github.com/anthropics/rattle). The tracer bullet works like this:

1. An ephemeral private ACME CA, in the style of Pebble, issues an ML-DSA certificate over a
   post-quantum TLS 1.3 profile.
2. A second HTTPS server proves that the issued credential works.
3. Every boundary in between carries evidence of the
   [rattle-crypto](https://github.com/mikekelly/rattle-crypto#the-method) kind.

**Status, 20 December 2026: design frozen (Wave 0, revision 2, after an Astra review). Nothing is built yet.** This repository
holds no protocol code. It is a private local draft and has not been pushed.

## Documents

| Document | What it freezes |
|---|---|
| [docs/PROFILE.md](docs/PROFILE.md) | The one phase-1 profile: TLS 1.3 (0x1302, 0x11EC, 0x0905/0x0906), ACME, JOSE, PKI, HTTP/1.1, size limits checked against measured worst cases, pinned specifications, deviations, and what phase 2 gets |
| [docs/INTERFACES.md](docs/INTERFACES.md) | I0 shared types; I1 signing and verification through a runtime `CryptoLog`, with the three obligations at each crypto boundary; I2 PKI (`ValidatedPeer`); I3 sans-IO engines; I4 ACME model, the five issuance counters and history invariants H1–H11; I5 evidence |
| [docs/THEOREM.md](docs/THEOREM.md) | The stage-5 composition theorems (safety) and conditional progress, their owned implications, the boundary items with per-scenario coverage, and the assumption ledger |
| [docs/ACME.md](docs/ACME.md) | Retry and refusal semantics, failure injection points, and newOrder's non-idempotence |
| [docs/MANIFEST.md](docs/MANIFEST.md) | Donors, pins, licences, and what may be copied where |
| [docs/CONVENTIONS.md](docs/CONVENTIONS.md) | Repositories, Bazel modules and the pin set, proved drivers, claims tables, planted bugs, host rules, Astra reviews, and the change procedure |
| [docs/WORKSTREAMS.md](docs/WORKSTREAMS.md) | Workstreams A, B, C, D1, D2, E and F: scope, milestones, exit criteria, waves and briefs. Changes affecting running workstreams are at the top. |
| [docs/REVIEWS.md](docs/REVIEWS.md) | Independent reviews of this package and their dispositions |

## Repositories

| Repo | Workstreams | Status |
|---|---|---|
| [rattle-cat](../rattle-cat) | A (ACME lifecycle) and F (integration, evidence) | acceptance harness and evidence schema v1, running against fixtures |
| rattle-pki | B | not started |
| rattle-jose (plus a `sha256` worktree of rattle-sha2) | C | not started |
| [rattle-tls](../rattle-tls) | D1 and D2 | D1 in progress |
| rattle-http1 | E | not started |

## Tools

`tools/slice-lock SLICE -- COMMAND` runs a build on one 8-core slice at the lowest priority,
holding an exclusive lock on that slice (CONVENTIONS.md, "Host rules").

## Licence

MIT ([LICENSE](LICENSE)).

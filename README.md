# rattle-http

The programme index and shared design for **rattle-cat**, a tracer bullet for post-quantum
HTTPS in [Rattle](https://github.com/anthropics/rattle). The tracer bullet works like this:

1. An ephemeral private ACME CA, in the style of Pebble, issues an ML-DSA certificate over a
   post-quantum TLS 1.3 profile.
2. A second HTTPS server proves that the issued credential works.
3. Every boundary in between carries evidence of the
   [rattle-crypto](https://github.com/mikekelly/rattle-crypto#the-method) kind.

**Status, 21 December 2026, after the final reviews (CR-9), the re-review (CR-10) and the final
check (CR-11).** The design is frozen: Wave 0 revision 3, with the change rulings CR-1–CR-11 in
[WORKSTREAMS.md](docs/WORKSTREAMS.md). Every workstream has built its repository, and the
phase-1 gate passed its three scenarios at the final pins. Both final Astra reviews found that
the programme **does not conform** as it stood at those pins. CR-9 records the dispositions.
Astra's re-review after CR-9 still found "Does not conform": 8 of the 10 blocking findings are
resolved, and C3, C6 and the evidence versioning remain (CR-10). Astra's final consistency check
rated those three "Partly"; CR-11 rules on what remained, ahead of one final gate. This
repository holds the frozen documents and the shared crate `shared/` (I0 and I1), and no
protocol code. It is a private local draft and has not been pushed.

## Documents

| Document | What it freezes |
|---|---|
| [docs/PROFILE.md](docs/PROFILE.md) | The one phase-1 profile (revision 7): TLS 1.3 (0x1302, 0x11EC, 0x0905/0x0906), ACME, JOSE, PKI, HTTP/1.1, size limits checked against measured worst cases, pinned specifications, the 27 deviations, and what phase 2 gets |
| [docs/INTERFACES.md](docs/INTERFACES.md) | I0 shared types; I1 signing and verification through a runtime `CryptoLog`, with the three obligations at each crypto boundary; I2 PKI (`ValidatedPeer`); I3 sans-IO engines; I4 ACME model, the five issuance counters and history invariants H1–H12; I5 evidence (schema v3 since CR-10) |
| [docs/THEOREM.md](docs/THEOREM.md) | The stage-5 composition theorems (safety) and conditional progress, their owned implications with their status at the final pins, the boundary items with per-scenario coverage, and the assumption ledger, including the open implementation refinements (CR-9) |
| [docs/ACME.md](docs/ACME.md) | Retry and refusal semantics, failure injection points, and newOrder's non-idempotence |
| [docs/MANIFEST.md](docs/MANIFEST.md) | Donors, pins, licences, and what may be copied where |
| [docs/CONVENTIONS.md](docs/CONVENTIONS.md) | Repositories, Bazel modules and the pin set, proved drivers, claims tables, planted bugs, host rules, Astra reviews, and the change procedure |
| [docs/WORKSTREAMS.md](docs/WORKSTREAMS.md) | Workstreams A, B, C, D1, D2, E and F: scope, milestones, exit criteria, waves and briefs. Change rulings are at the top. |
| [docs/REVIEWS.md](docs/REVIEWS.md) | Independent reviews of this package and their dispositions, including the final reviews |
| [shared/README.md](shared/README.md) | The I1 crate `rattle_http_shared`: its claims table, the I1 demonstrator and its last result |

## Repositories

The **final pin** is the revision that the phase-1 gate and the two final reviews used. Each
repository's own README and `docs/REVIEWS.md` hold its claims table and review record.

| Repo | Workstreams | Final pin | Status |
|---|---|---|---|
| [rattle-cat](https://github.com/mikekelly/rattle-cat) | A (ACME lifecycle), F (integration, evidence) | `d4e4335` | A: H1–H12 and RETRY proved over the twin, and `transition` proved equal to the twin's step; A0 released (A-R5). F: the `ca` and `enroll` drivers, the launcher and evidence schema v2 (CR-8; v3 from CR-10). CR-9: F narrows its claims and fixes the evidence (WORKSTREAMS.md). |
| [rattle-pki](https://github.com/mikekelly/rattle-pki) | B | `ef67e27` | I2 built (B-CR1–B-CR9); reviews B-R1–B-R3. CR-9: `issue_by_*`'s binding becomes a biconditional, and B's records are corrected. |
| [rattle-jose](https://github.com/mikekelly/rattle-jose), with rattle-sha2's `sha256` worktree | C | `804f7a6`; `cd39a31` | JOSE, the codecs and one-shot SHA-256 built (C-CR1–C-CR4, CR-7); reviews C-R1–C-R3. CR-9: planted bugs rerun in disposable copies; the RFC 9964 code-component notice. |
| [rattle-tls](https://github.com/mikekelly/rattle-tls) | D1, D2 | `52af737` | D1's records and key schedule; D2's engines, handed over under CR-6 with the I3 history theorems partly Open; F-CR7 and part of F-CR9 delivered (CR-8). CR-9: the record known answers join the driver's closure; the Open lists and NOTICE completed. |
| [rattle-http1](https://github.com/mikekelly/rattle-http1) | E | `1216dc8` | Engines, serialization and the partition theorems; E-R2 and its re-review; E-CR4 (CR-4). CR-9: two README phrases. |
| rattle-http (this repository), `shared/` | F | `a4a8f03` | The I1 demonstrator passed (F-I1-GATE); F-R1 "conforms with changes", fixed at `fbe939b`. `shared/` is unchanged since `fbe939b`. |

## Results: historical and at the final pins

- **Historical.** Each repository's README records its last results: driver hashes, test
  counts and planted-bug outcomes. Most were measured at revisions earlier than its final pin.
  Read them as historical unless the README says they are at the final pin.
- **The phase-1 gate at the final pins.** The trusted build, its build manifest, then
  `acceptance/run.py --provider command --require-integration` passed `success`, `deny` and
  `lost_reply`: 30/30, 21/21 and 24/24 required items, and 5/5, 3/3 and 4/4 external checks.
  The report and observation files the composition review read are in
  `/home/ubuntu/code/rattle/logs/astra-final-composition/runs/`. A rerun on the clean pinned
  checkouts in `/home/ubuntu/code/verify-final/` (`gate2.log`) gave the same three passes.
- **What the gate does not yet show.** Some items were credited on refusal paths, against I5's
  emitter contract, and the retained report does not archive the merged evidence (composition
  findings 3 and 16). The item counts are the launcher's, not yet I5-conformant evidence.
- **The final reviews** (REVIEWS.md, `astra-final-2026-12-20`). Static and read-only, at the
  final pins: "Does not conform", for the composition and for the libraries. Their findings are
  dispositioned in CR-9. The re-review (`astra-final-rereview`) read the revisions after CR-9's
  fix round, in `/home/ubuntu/code/verify-final2/`; its remaining findings are in CR-10.

## Change rulings

| Ruling | Time (UTC, 20 Dec) | What |
|---|---|---|
| CR-1 | 17:32 | E-CR1–E-CR3, B-CR1–B-CR8, F-CR1–F-CR4 and A-CR1 approved as built; H-TAKEONCE; PROFILE revision 5 |
| CR-2 | 17:50 | A-CR2 (D-A6, lifetimes) and A-CR3 (the orders list) |
| CR-3 | 17:59 | F-CR5 (H-WRAP-SIGN's wording); the shared-crate change protocol |
| CR-4 | 18:51 | E-CR4: the generated status line "< 48" |
| CR-5 | 19:31 | B-CR9: `IssuedCertificate::signature` |
| CR-6 | 19:43 | D2's conditional handoff to F; the I3 history theorems stay Open |
| CR-7 | 19:51 | C-CR1–C-CR4, including deviation D-J1 |
| CR-8 | 20:55 | F-CR6 (schema v2), F-CR7, F-CR8 and F-CR9 in part |
| CR-9 | 22:50 | The final reviews' dispositions: I-5 and I-6 tested only; R-TLS-HIST and R-APP; T5-lost's prefix safety; I-9; I2 and I4 as built; ACME.md; PROFILE revision 6 |
| CR-10 | 23:41 | The re-review's remaining findings: C3, C6 (with R-POLICY), schema v3 and the PROFILE revision in the evidence, PROFILE revision 7 (D-T9's injected loss), small should-fixes, L13 in rattle-tls |
| CR-11 | 00:07 (21 Dec) | The final check: success observations split into proved and tested only; R-POLICY propagated; `quiet` narrowed; schema v3 amended before release; one final gate |

## Paths in these documents

The programme ran on one build host. Paths under `/home/ubuntu/code` in these documents (review
logs under `rattle/logs/`, the donor checkouts, the `verify-final*` reproduction trees) refer to that
host and are not published; the review verdicts' substance and dispositions are recorded here and in
each repository's `docs/REVIEWS.md`. To build `shared/` elsewhere you need only a sibling checkout of
[Rattle](https://github.com/anthropics/rattle) at `3237c1496bb7566637d2bacf51c67d8c984d4e56` next to
this repository (its MODULE uses `../../rattle/rattle`); the other dependencies are fetched by Bazel
from their pinned GitHub commits.

## Tools

`tools/slice-lock SLICE -- COMMAND` runs a build on one 8-core slice at the lowest priority,
holding an exclusive lock on that slice (CONVENTIONS.md, "Host rules").

## Licence

MIT ([LICENSE](LICENSE)).

# Programme status and results

The state of the rattle-cat programme after its last review round, the revision each repository
was reviewed at, the phase-1 gate's results, and the list of change rulings. The rulings
themselves are at the top of [WORKSTREAMS.md](WORKSTREAMS.md), and the reviews are in
[REVIEWS.md](REVIEWS.md).

## Status

**Status, 21 December 2026, after the final reviews (CR-9), the re-review (CR-10) and the final
check (CR-11).** The design is frozen: Wave 0 revision 3, with the change rulings CR-1–CR-11 in
[WORKSTREAMS.md](WORKSTREAMS.md). Every workstream has built its repository, and the
phase-1 gate passed its three scenarios at the final pins. Both final Astra reviews found that
the programme **does not conform** as it stood at those pins. CR-9 records the dispositions.
Astra's re-review after CR-9 still found "Does not conform": 8 of the 10 blocking findings are
resolved, and C3, C6 and the evidence versioning remain (CR-10). Astra's final consistency check
rated those three "Partly"; CR-11 rules on what remained, ahead of one final gate. This
repository holds the frozen documents and the shared crate `shared/` (I0 and I1), and no
protocol code.


## Repositories

The **final pin** is the revision that the phase-1 gate and the two final reviews used. Each
repository's own README and `docs/REVIEWS.md` hold its claims table and review record.

| Repo | Workstreams | Final pin | Status |
|---|---|---|---|
| [rattle-cat](https://github.com/mikekelly/rattle-cat) | A (ACME lifecycle), F (integration, evidence) | `d4e4335` | A: H1–H12 and RETRY proved over the twin, and `transition` proved equal to the twin's step; A0 released (A-R5). F: the `ca` and `enroll` drivers, the launcher and evidence schema v2 (CR-8; v3 from CR-10). CR-9: F narrows its claims and fixes the evidence ([WORKSTREAMS.md](WORKSTREAMS.md)). |
| [rattle-pki](https://github.com/mikekelly/rattle-pki) | B | `ef67e27` | I2 built (B-CR1–B-CR9); reviews B-R1–B-R3. CR-9: `issue_by_*`'s binding becomes a biconditional, and B's records are corrected. |
| [rattle-jose](https://github.com/mikekelly/rattle-jose), with rattle-sha2's `sha256` worktree | C | `804f7a6`; `cd39a31` | JOSE, the codecs and one-shot SHA-256 built (C-CR1–C-CR4, CR-7); reviews C-R1–C-R3. CR-9: planted bugs rerun in disposable copies; the RFC 9964 code-component notice. |
| [rattle-tls](https://github.com/mikekelly/rattle-tls) | D1, D2 | `52af737` | D1's records and key schedule; D2's engines, handed over under CR-6 with the I3 history theorems partly Open; F-CR7 and part of F-CR9 delivered (CR-8). CR-9: the record known answers join the driver's closure; the Open lists and NOTICE completed. |
| [rattle-http1](https://github.com/mikekelly/rattle-http1) | E | `1216dc8` | Engines, serialization and the partition theorems; E-R2 and its re-review; E-CR4 (CR-4). CR-9: two README phrases. |
| [rattle-http](https://github.com/mikekelly/rattle-http) (this repository), `shared/` | F | `a4a8f03` | The I1 demonstrator passed (F-I1-GATE); F-R1 "conforms with changes", fixed at `fbe939b`. `shared/` is unchanged since `fbe939b`. |


## Results: historical and at the final pins

- **Historical.** Each repository's README records its last results: driver hashes, test
  counts and planted-bug outcomes. Most were measured at revisions earlier than its final pin.
  Read them as historical unless the README says they are at the final pin.
- **The phase-1 gate at the final pins.** The trusted build, its build manifest, then
  `acceptance/run.py --provider command --require-integration` passed `success`, `deny` and
  `lost_reply`: 30/30, 21/21 and 24/24 required items, and 5/5, 3/3 and 4/4 external checks.
  The composition review read that run's report and observation files (kept with its run log
  `astra-final-composition`, not published). A rerun on clean checkouts at the same pins gave
  the same three passes.
- **What the gate does not yet show.** Some items were credited on refusal paths, against I5's
  emitter contract, and the retained report does not archive the merged evidence (composition
  findings 3 and 16). The item counts are the launcher's, not yet I5-conformant evidence.
- **The final reviews** ([REVIEWS.md](REVIEWS.md), `astra-final-2026-12-20`). Static and read-only, at the
  final pins: "Does not conform", for the composition and for the libraries. Their findings are
  dispositioned in CR-9. The re-review (`astra-final-rereview`) read clean checkouts of
  the revisions after CR-9's fix round; its remaining findings are in CR-10.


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
| CR-12 | 21 Dec 2026 | THEOREM.md's H-SHA256: rattle-sha2 proves one-shot SHA-256 against its twin for inputs of at most 2^61 − 1 bytes; the twin is reviewed against FIPS 180-4 |

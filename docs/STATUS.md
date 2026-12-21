# Programme status and results

The state of the rattle-cat programme at publication: the revisions that the final reviews read
(history), the published pins and the phase-1 gate at them, and the list of change rulings. The
rulings themselves are at the top of [WORKSTREAMS.md](WORKSTREAMS.md), and the reviews are in
[REVIEWS.md](REVIEWS.md).

## Status

**Update, 21 December 2026 (later the same day).** The repositories' `main` branches have moved
past the published pins described below. On those branches: rattle-mlkem proves ML-KEM-768 and
ML-KEM-1024 key generation, encapsulation and decapsulation against its FIPS 203 twin, and
rattle-x25519mlkem768 states its exchange in those terms; rattle-tls proves the client's and the
server's transcript decomposition, the application keys and the application-data stream over
runs of its step contract (the wire link for handshake messages and an exact step twin are
open); rattle-http1 proves server response completion; rattle-pki proves the round trip over
its producers; and rattle-cat proves parts of the dispatcher's run invariant and passed its gate
again at `4104c40` (28/28, 19/19 and 22/22 items crossed by checked code; 2/2 observed by the
adapter in each case). ML-DSA's Verify, KeyGen and Sign are still tested only. **THEOREM.md has
not been revised for any of this**: its statuses, and the tables below, are those of the
published review round. Each repository's `docs/CLAIMS.md` and rattle-cat's `docs/HANDOFF.md`
say what is proved there now. No review has read these branches.


**Status, 21 December 2026, at publication, after the final reviews (CR-9), the re-review
(CR-10) and the final check (CR-11).** The design is frozen: Wave 0 revision 3, with the change
rulings CR-1–CR-12 in [WORKSTREAMS.md](WORKSTREAMS.md). Every workstream has built its
repository. Both final Astra reviews found that the programme **does not conform** as it stood
at the revisions they read. CR-9 records the dispositions. Astra's re-review after CR-9 still
found "Does not conform": 8 of the 10 blocking findings are resolved, and C3, C6 and the evidence
versioning remain (CR-10). Astra's final consistency check also found "Does not conform", and
rated those three "Partly"; CR-11 rules on what remained, ahead of one final gate. That gate ran
at the published pins and passed its three scenarios ([below](#the-phase-1-gate-at-the-published-pins)).
No review has read the published pins, and CR-11's changes have not been re-reviewed. This
repository holds the frozen documents and the shared crate `shared/` (I0 and I1), and no
protocol code.

Two sets of revisions are recorded below. The final reviews' revisions and the published pins
differ for every repository:

- **The revisions the reviews read** are history. The final reviews' revisions are the *final
  pins* named in CR-9's records; the gate also passed there.
- **The published pins** are the commits that rattle-cat's `MODULE.bazel` takes from GitHub at
  publication. The authoritative gate ran at them.

Each repository's `docs/CLAIMS.md` holds its claims table, and its `docs/REVIEWS.md` its review
record. rattle-sha2 has no `docs/REVIEWS.md`: its SHA-256 reviews are C-R2 and C-R3, recorded in
rattle-jose's and in [REVIEWS.md](REVIEWS.md). For `shared/`, the claims table is in
[shared/README.md](../shared/README.md#claims).

## Revisions the reviews read

| Repo | Final reviews (`astra-final-2026-12-20`) | Re-review (`astra-final-rereview`) | Final check (`astra-final-check`) |
|---|---|---|---|
| rattle-cat | `d4e4335` | `8a3450f` (the gate at `080745a`) | `db9e3e3` (and its gate archive) |
| rattle-pki | `ef67e27` | `f257f54` | `f257f54` |
| rattle-jose | `804f7a6` | `aa11b0d` | `aa11b0d` |
| rattle-sha2, branch `sha256` | `cd39a31` | `917a2f2` | `917a2f2` |
| rattle-tls | `52af737` | `136dce7` | `c7d6e09` |
| rattle-http1 | `1216dc8` | `8a6b907` | `8a6b907` |
| rattle-http (this repository) | `a4a8f03` | `6a0c7b5` | `73887f8` |

Each of these revisions is its repository's published pin or an ancestor of it. The final reviews
were static and read-only; the composition review also read the gate's report and observation
files at `d4e4335`. The verdicts and what each review read are in [REVIEWS.md](REVIEWS.md).

## Published pins

rattle-cat `c8eff20` takes every library from GitHub by `git_override` at the commit below
(rattle-cat `MODULE.bazel`; `docs/HANDOFF.md`, "Pins" and "Publication"). At publication each
commit was its repository's GitHub `main` and the checkout the gate was built from. Each `main`
has since moved on with documentation, comments, and changes to tests and helper scripts only.

| Repo | Workstreams | Published pin | Status |
|---|---|---|---|
| [rattle-cat](https://github.com/mikekelly/rattle-cat) | A (ACME lifecycle), F (integration, evidence) | `c8eff20` (the gate's revision) | A: H1–H12 and RETRY proved over the twin, and `transition` proved equal to the twin's step; A0 released (A-R5). F: the `ca` and `enroll` drivers, the launcher and evidence schema v3 (v2 under CR-8; v3 from CR-10, amended in place in CR-11). CR-9: F narrows its claims and fixes the evidence. CR-10: the dispatcher's success clauses proved, `ca:signer` credited only from a successful production, and the six HTTPS and socket items narrowed to observed by tested adapter code. CR-11: R-POLICY in the claims, the claims matrix, `ca`'s emitted claims and the schema; `quiet` narrowed. |
| [rattle-pki](https://github.com/mikekelly/rattle-pki) | B | `3806e5d` | I2 built (B-CR1–B-CR9); reviews B-R1–B-R3, and the final libraries review (B-R4 in rattle-pki's records). CR-9: `issue_by_*`'s binding becomes a biconditional (`1b15d58`), and B's records are corrected. |
| [rattle-jose](https://github.com/mikekelly/rattle-jose) | C | `eef5c6a` | JOSE and the codecs built (C-CR1–C-CR4, CR-7); reviews C-R1–C-R3. CR-9: planted bugs rerun in disposable copies; the RFC 9964 code-component notice. |
| [rattle-sha2](https://github.com/mikekelly/rattle-sha2) | C | `917a2f2` | One-shot SHA-256, built on the `sha256` branch and reviewed there (C-R2, C-R3); on `main` since `917a2f2`. CR-9: the SHA-256 planted bugs re-measured in a disposable copy. |
| [rattle-tls](https://github.com/mikekelly/rattle-tls) | D1, D2 | `0bb89a1` | D1's records and key schedule; D2's engines, handed over under CR-6 with the I3 history theorems partly Open; F-CR7 and part of F-CR9 delivered (CR-8). CR-9: the record known answers join the driver's closure; the Open lists and NOTICE completed. CR-10: L13 marked partly fixed (`c7d6e09`). |
| [rattle-http1](https://github.com/mikekelly/rattle-http1) | E | `f7a7c0d` | Engines, serialization and the partition theorems; E-R2 and its re-review; E-CR4 (CR-4). CR-9: two README phrases. |
| [rattle-http](https://github.com/mikekelly/rattle-http) (this repository), `shared/` | F | `bfbd2d4` (`rattle_http_shared`, `strip_prefix = "shared"`) | The I1 demonstrator passed (F-I1-GATE); F-R1 "conforms with changes", fixed at `fbe939b`. `shared/`'s code is unchanged since `fbe939b`. The frozen documents carry CR-9 to CR-11; PROFILE.md is revision 7. |

The crypto modules keep the programme's pin set ([CONVENTIONS.md](CONVENTIONS.md#pin-set)):
`rattle_mldsa` `f36032f`, `rattle_mlkem` `da3d2c7`, `rattle_sha3` `74185fa`, `rattle_x25519`
`4999802` and `rattle_x25519mlkem768` `0d2f618`. `rattle_sha2` is the exception: the programme
takes `917a2f2`, with SHA-256, in place of the pin set's `c8a2f37`. rattle-cat's root restates
these for the whole graph, so every module builds against them.

### The PROFILE.md checkout for the gate

The acceptance launcher reads PROFILE.md's revision from a rattle-http checkout beside rattle-cat
(`../rattle-http`), and refuses to start the drivers (`profile_not_at_the_pinned_commit`) unless
that checkout's `HEAD` is exactly the `rattle_http_shared` pin,
`bfbd2d467a771b83264cb9a32ebc3b33198af12c`, with `docs/PROFILE.md` unmodified (rattle-cat
`acceptance/run.py`, `profile_pinned`). This repository's `main` has moved past `bfbd2d4`: its
later commits change documentation, comments and the optional `tools/slice-lock`, not
`docs/PROFILE.md` (still revision 7) and not the shared crate's Rattle sources. A checkout of
`main` is therefore refused. To run the gate, check out the pinned commit:

```sh
# in the directory that holds rattle-cat
git clone https://github.com/mikekelly/rattle-http.git
git -C rattle-http checkout --detach bfbd2d467a771b83264cb9a32ebc3b33198af12c
```

Read the current records on `main`, on GitHub or in a second clone.

## The phase-1 gate at the published pins

This is the authoritative run (rattle-cat `docs/HANDOFF.md`, "Last result", 21 December, 00:29
UTC). The trusted build and its build manifest, which binds every pinned commit, remote and
fetched source, then `acceptance/run.py --provider command --require-integration`, at rattle-cat
`c8eff20` with every library taken from its GitHub commit. The launcher exited 0. The evidence is
schema v3 and records PROFILE revision 7, read from PROFILE.md at the `rattle_http_shared` pin.
The claims carry R-POLICY on T5-deny and I-D.

| Case | Trace | Integration | Crossed by checked code | Observed by tested adapter code | External checks |
|---|---|---|---|---|---|
| `success` | PASS | PASS | 24/24 | 6/6 | 5/5 |
| `deny` | PASS | PASS | 17/17 | 4/4 | 3/3 |
| `lost_reply` | PASS | PASS | 20/20 | 4/4 | 4/4 |

- **The adapter items.** `ca:socket`, `enroll:socket`, `ca:http_server`, `enroll:http_client`,
  `enroll:http_server_origin` and `enroll:health` are observed by tested adapter code, not
  crossed by checked code (CR-10, F's choice (c); CR-11 ruling 1). Proving them is Open.
- **The archive.** `acceptance/archive/2026-12-21T002929Z/` in rattle-cat holds the three
  validated merged v3 evidence files, the checked build manifest, the completed build log and
  the launcher's report. It is git-ignored, so it is not published.
- **Reproduced.** A fresh clone from GitHub, with rattle-http at the pinned commit and Rattle
  beside it, reproduced the gate: three passes, with the same `ca` and `enroll` hashes.
- **The rest of the record.** The other checks at `c8eff20`, the full pin commits, the
  executables' SHA-256s and the compiler are in rattle-cat `docs/HANDOFF.md`. Earlier gates (CR-9
  at `080745a`; CR-10 at `546f6d6` and `db9e3e3`) are superseded.
- **Not reviewed.** No review has read this gate or its pins.

## History: the gate at the revisions the final reviews read

- **Historical results.** Each repository's own records give its last results: driver hashes,
  test counts and planted-bug outcomes, each at the revision it names. Read them as historical
  unless they say they are at the published pin.
- **The phase-1 gate at the final pins** (rattle-cat `d4e4335`). The trusted build, its build
  manifest, then `acceptance/run.py --provider command --require-integration` passed `success`,
  `deny` and `lost_reply`: 30/30, 21/21 and 24/24 required items, and 5/5, 3/3 and 4/4 external
  checks. The composition review read that run's report and observation files (kept with its
  run log `astra-final-composition`, not published). A rerun on clean checkouts at the same pins
  gave the same three passes.
- **What that gate did not show.** Some items were credited on refusal paths, against I5's
  emitter contract, and the retained report did not archive the merged evidence (composition
  findings 3 and 16). Its item counts were the launcher's, not I5-conformant evidence. rattle-cat
  `docs/HANDOFF.md` records the dispositions: finding 3 was partly fixed in CR-9 and completed in
  CR-10, and finding 16 was fixed, so each gate now archives its merged evidence, manifest and
  completed build log. The number of required items per case is unchanged (30, 21 and 24); since
  CR-10 the launcher counts the six HTTPS and socket items apart, as the table above shows.
- **The final reviews** ([REVIEWS.md](REVIEWS.md), `astra-final-2026-12-20`). Static and
  read-only, at the final pins: "Does not conform", for the composition and for the libraries.
  Their findings are dispositioned in CR-9. The re-review (`astra-final-rereview`) read clean
  checkouts of the revisions after CR-9's fix round; its remaining findings are in CR-10. The
  final check (`astra-final-check`) read the CR-10 round; CR-11 rules on what remained.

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

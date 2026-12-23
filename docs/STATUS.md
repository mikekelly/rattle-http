# Programme status and results

## Status

**23 December 2026.** The current command gate passed all three scenarios
with the published [CAT pin set](https://github.com/mikekelly/rattle-cat/blob/b16d10291760a6725951e493ef09ba11063e9b4c/MODULE.bazel).
The [review record](REVIEWS.md) identifies which revisions the independent
reviews examined. The [CR-13 decisions](PROPOSALS.md) align the HTTPS and TLS
observations with the gate. The [composition theorem](THEOREM.md) keeps the
existing implication labels and run-level hypotheses.

**Independent checks.** The [CR-13 review](REVIEWS.md#cr-13-consistency-review-23-december-2026)
closed C3 and evidence versioning. The [CR-14 follow-up](REVIEWS.md#cr-14-follow-up-23-december-2026)
closed C6 after I4 was corrected. That resolves all three remaining findings of
the December 21 consistency check. Programme-wide conformance remains open.

## Latest recorded gate

The launcher passed at 14:04 UTC on 23 December at rattle-cat
[`b16d102`](https://github.com/mikekelly/rattle-cat/commit/b16d10291760a6725951e493ef09ba11063e9b4c)
and again at 14:06 UTC at [`41515eb`](https://github.com/mikekelly/rattle-cat/commit/41515eba242293ef4f282b914906dfc4054cb799)
after the evidence notes were added. Both gates used TLS `567e629`, HTTP/1.1
`4f92740` and ML-DSA `5e0d88b`. The two local archives are
`2026-12-23T140431Z` and `2026-12-23T140643Z`. The executable hashes and
counts matched. All six records passed the v3 validator.

The build manifest attested both drivers. The launcher used the command provider
and required integration. The evidence uses schema v3 and PROFILE revision 7.

| Case | Trace | Integration | Crossed by checked code | Observed by tested adapter code | External checks |
|---|---|---|---|---|---|
| `success` | PASS | PASS | 28/28 | 2/2 | 5/5 |
| `deny` | PASS | PASS | 19/19 | 2/2 | 3/3 |
| `lost_reply` | PASS | PASS | 22/22 | 2/2 | 4/4 |

The required items are the same as at [the first published gate](#the-phase-1-gate-at-the-published-pins).
Four HTTPS observations now count as checked in `success`, two in each other case. Only
`ca:socket` and `enroll:socket` stay with the tested adapter. The drivers also take failure
origins from TLS. [CR-13](PROPOSALS.md#cr-13) explains both changes and the
limits of these observations. The [claims matrix](https://github.com/mikekelly/rattle-cat/blob/4104c4095fab7d7ac1a542871b537671d584ccee/acceptance/claims-matrix.json)
is unchanged since `c8eff20`. I-1, I-2 and I-4 through I-7 still carry `tested_only`.
T5, T5-deny and T5-lost still assume R-TLS-HIST and R-APP, with R-POLICY also on T5-deny
and I-D.

The [test record](https://github.com/mikekelly/rattle-cat/blob/41515eba242293ef4f282b914906dfc4054cb799/docs/HANDOFF.md)
also reports 16 HTTPS checks, 173 harness tests, 100 matching mutation
patches and eleven rejected connection-history mutations.

| Executable | SHA-256 |
|---|---|
| `ca` | `ed0809eb9aa4f39e0e13c7d0259ef790565405582c56837b24ac448d0e085b98` |
| `enroll` | `7056b69357531581326faf78ecc48693ee9495bf1504131472822f19d3a77279` |

## Earlier gates on 23 December

The 09:32 UTC gate at [`99b1144`](https://github.com/mikekelly/rattle-cat/commit/99b114483035a9befa37219cd295e7624d93c6e8)
and its documentation rerun passed the same three cases. The earlier
[build and test record](https://github.com/mikekelly/rattle-cat/blob/0acbd2ca2434a641944081a0e81ca3e8ae558b2f/docs/HANDOFF.md)
covers the input proof, HTTP/1.1 streams and ML-DSA KeyGen. The local archive is
`2026-12-23T093223Z`. The gate ran again at 09:37 UTC on
[`0acbd2c`](https://github.com/mikekelly/rattle-cat/commit/0acbd2ca2434a641944081a0e81ca3e8ae558b2f)
after the documentation update. The rerun (`2026-12-23T093713Z`) had the same
counts and executable hashes. All six evidence records passed the v3 validator.

| Executable | SHA-256 |
|---|---|
| `ca` | `5eccb5a8e50f05eed6cca1bccee3d1af036982ca673eb9cd926ccef4395bb85c` |
| `enroll` | `bfd529a311125938171c6fbd51e7c9affe0ed2ffb3d51bb52c5f98e1a33c43f2` |

The 06:12 UTC gate at [`7a95078`](https://github.com/mikekelly/rattle-cat/commit/7a950787720672963852f5cff30d10b5f2831150)
passed the same three cases with the same counts and earlier executable hashes.
The gate used rattle-tls [`5427985`](https://github.com/mikekelly/rattle-tls/blob/54279850c72e94258abe7ea7dd01ac2d3475ceb2/docs/CLAIMS.md)
and rattle-mldsa [`eac8947`](https://github.com/mikekelly/rattle-mldsa/blob/eac8947830fab2b43ca2c3da35cb9355e585bef8/docs/CLAIMS.md).
The other nine library revisions are the 21 December merge commits below.
At those revisions ML-DSA Verify matched its bounded twin for both parameter sets. KeyGen and
Sign were tested only as whole operations. The TLS engine accounted for
consumed handshake bytes through completion under its stated conditions.
At that pin, the link to the completion witness and the correspondence of
outbound flights with the queue were open.

The gate ran again at the CAT documentation revisions `2b00af4` and
[`09ac44d`](https://github.com/mikekelly/rattle-cat/commit/09ac44d5d7b5efbb2f8d0d1a5017668f26609f56)
with identical counts and executable hashes. All nine v3 records from these
three runs passed the validator. The later archives are `2026-12-23T061848Z`
and `2026-12-23T062004Z`.

The local archive `acceptance/archive/2026-12-23T061253Z` contains the report,
three evidence records, manifest and build log. The build used Rattle `3237c14`,
a shared disk cache with all outputs materialized and the pinned profile checkout.

| Executable | SHA-256 |
|---|---|
| `ca` | `48d30cc106909914d27220b42b4bc0077af0e5e26d2485bd3b8ed762f339bd3e` |
| `enroll` | `c52e1c0200da1271dbe19894275076311369d67e55d64e03972eef9bceac8132` |

Earlier 23 December gates at `aa21c53` and `c5195f3` used TLS `d92678e` and
ML-DSA `6982375`. They had the same counts and executable hashes. The
[21 December gate at `4104c40`](https://github.com/mikekelly/rattle-cat/blob/7bac3af29dd147206498ecc2ccd4d36a6764db5d/docs/HANDOFF.md)
had the same counts with different executables. Its 13:32 UTC run used TLS
`d565eac` and the original PROFILE checkout at `bfbd2d4`.

## Provider proofs on 23 December

The earlier gate at `99b1144` used TLS `0d2f9d0` and ML-DSA `4bba3e0`.
The later gate at `b16d102` uses the stronger results below. R-TLS-HIST and R-APP
remain open under the [composition theorem](THEOREM.md).

**TLS.** At [`0d2f9d0`](https://github.com/mikekelly/rattle-tls/blob/0d2f9d09ba5c476b54324fcb0685ec69680bab20/docs/CLAIMS.md),
`handshake-run` covers runs of the step contracts for either role from its
initial phase, empty reassembler and plaintext read epoch through completion.
Each step starts with the handshake incomplete and
leaves the engine running with the write side open. One list of message segments
accounts for the received handshake content of the consumed records and the
transcript extension. The single completion uses that same decomposition for
its facts, log and secrets. The reassembler is empty at completion.

At [`567e629`](https://github.com/mikekelly/rattle-tls/blob/567e6298e11c144d9b6435052f9f78b94fbc1026/docs/CLAIMS.md),
`flight-history` also matches the ordered outbound handshake records and
write epochs to that same witness. The prefixes acknowledged by the transport
followed by the queue at completion give the generated bytes. The transcript
and log retain the witness through later operations, even retirement.
The full functional refinement of `step` remains open.

**HTTP/1.1.** At [`4f92740`](https://github.com/mikekelly/rattle-http1/blob/4f9274000793f3510a10e2b1c306f7c9340f4b89/docs/CLAIMS.md),
under the read invariants, a parse decision leaves the unconsumed part of the
last chunk followed by every later byte, even on refusal. For successful
encodings, [`stream-exchange`](https://github.com/mikekelly/rattle-http1/blob/4f9274000793f3510a10e2b1c306f7c9340f4b89/docs/HANDOFF.md#stopping-after-one-message)
assumes both read invariants at server dispatch and client decision, the server
write invariant for that method and prefix delivery of acknowledged bytes in
each direction. Both messages are then fully acknowledged and consumed. Every
matching partition dispatches the submitted request once and delivers the
corresponding response once, with the HEAD rule. This excludes the fallback 500.

**CAT.** The [input wrappers](https://github.com/mikekelly/rattle-cat/blob/99b114483035a9befa37219cd295e7624d93c6e8/docs/PROOFS.md#f1-tenth-round-tls-plaintext-and-http-streams)
preserve action order and explain how a received batch divides into admitted
and omitted plaintext. A final unconsumed suffix inside an admitted chunk
stays distinct from the chunks never offered to HTTP. Given the two connected
TLS histories, routing, HTTP invariants and peer prefix conditions,
`opened-exchange` identifies the plaintexts of both record sequences with
the request and response serializations for a completed exchange.

The [connection history](https://github.com/mikekelly/rattle-cat/blob/b16d10291760a6725951e493ef09ba11063e9b4c/docs/PROOFS.md#f1-eleventh-round-connection-history)
at `b16d102` now starts at construction for both TLS owners. When the completing
snapshot is running with writes open, the flight proof and later record reads
share one trace. Checked buffer calls keep the exact unconsumed suffix.
`peer-exchange` derives the HTTP plaintext prefixes given matched epochs,
aligned complete records and ciphertext delivery. It allows a final protected
`close_notify` in the same input. R-APP still needs the actual driver's event
order, application dispatch and response selection, and the proof that these
transport conditions hold for both peers. The client read interval starts at
submission.

**ML-DSA.** At [`4bba3e0`](https://github.com/mikekelly/rattle-mldsa/blob/4bba3e01f55173e9b1780b80059f7ec7afe050ac/docs/CLAIMS.md),
both public key generators produce both outputs of the bounded FIPS 204 twin
for every 32-byte seed. RejBoundedPoly stops after 2^64 bytes per polynomial.
The [signing proof](https://github.com/mikekelly/rattle-mldsa/blob/5e0d88b5c39bbae434aeb791908c11a0920e0ad0/docs/CLAIMS.md)
at `5e0d88b` covers both signing paths. All generated signing keys pass the
expanded-key check. For keys and contexts that pass the checks, the output
agrees byte for byte with the first accepted candidate within 814 attempts.
If those attempts all fail the proof identifies the exact continuation in
the twin. Neither signing success within that limit nor the wrapper hypotheses
follow from the library contracts alone.

## Merged revisions

The second column follows rattle-cat's
[`MODULE.bazel`](https://github.com/mikekelly/rattle-cat/blob/4104c4095fab7d7ac1a542871b537671d584ccee/MODULE.bazel).
The third gives each phase-1 repository's `main` after the 21 December merge and links
to its claims table. Only the HTTP/1.1 and TLS library pins changed between the two
21 December gates. This table is a historical snapshot.

| Repository | Gate at 13:32 UTC | Merged revision | What to read there |
|---|---|---|---|
| rattle-cat | `4104c40` | [`7bac3af`](https://github.com/mikekelly/rattle-cat/blob/7bac3af29dd147206498ecc2ccd4d36a6764db5d/docs/CLAIMS.md) | Dispatcher history, canonical targets and HTTPS observations were in the gate. Only HANDOFF and README changed afterwards. No rerun at the merge. |
| rattle-http1 | `035478d` | [`035478d`](https://github.com/mikekelly/rattle-http1/blob/035478dda4948a3703af4dfe3f744a85e7e7af43/docs/CLAIMS.md) | Server response completion, loop lemmas, drained client and sufficient sendability conditions |
| rattle-tls | `d565eac` | [`d92678e`](https://github.com/mikekelly/rattle-tls/blob/d92678ebffc75171feda600599b1ddb3b0c05630/docs/CLAIMS.md) | M6 at the gate exports failure origin and byte counts. The later client and server history proofs are over runs of the step contract. |
| rattle-pki | `3806e5d` | [`c397699`](https://github.com/mikekelly/rattle-pki/blob/c397699e8e8e5fb0b684b622d5660b69b40fd33e/docs/CLAIMS.md) | Round trip over the producers, serial bound and issuer-key binding |
| rattle-jose | `eef5c6a` | [`9c8db97`](https://github.com/mikekelly/rattle-jose/blob/9c8db978c969e6a30785cb92b8c6140b9b7dd19c/docs/CLAIMS.md) | JWS contracts for calls that return |
| rattle-http | `bfbd2d4` | [`db9a61c`](../shared/README.md#claims) | Unchanged shared Rattle sources and PROFILE revision 7. CR-12 records the SHA-256 proof. |
| rattle-sha2 | `917a2f2` | [`70a0029`](https://github.com/mikekelly/rattle-sha2/blob/70a002959287cd83a1b39a1c555673dd54606d7e/docs/CLAIMS.md) | One-shot SHA-256 up to 2^61 − 1 bytes |
| rattle-sha3 | `74185fa` | [`745f759`](https://github.com/mikekelly/rattle-sha3/blob/745f7592404bb44cf12e1ea9e576c299af7a7482/docs/CLAIMS.md) | SHA-3 and SHAKE |
| rattle-x25519 | `4999802` | [`ea26aec`](https://github.com/mikekelly/rattle-x25519/blob/ea26aec2742b2e7912277d69ffac4de0197cc6a7/docs/CLAIMS.md) | X25519 |
| rattle-mlkem | `da3d2c7` | [`fbf0383`](https://github.com/mikekelly/rattle-mlkem/blob/fbf0383b2637807169bbbc6c19354f45c2ae088e/docs/CLAIMS.md) | Total ML-KEM-768 and -1024 against the bounded FIPS 203 twin |
| rattle-x25519mlkem768 | `0d2f618` | [`c8c8d2d`](https://github.com/mikekelly/rattle-x25519mlkem768/blob/c8c8d2d246a15495bbecc78ee3558d9aa4800c10/docs/CLAIMS.md) | The three exchange functions now state their results in the ML-KEM twin's terms. |
| rattle-mldsa | `f36032f` | [`6982375`](https://github.com/mikekelly/rattle-mldsa/blob/69823756d10ff24c7a8e2e420477f68d9b54f634/docs/CLAIMS.md) | Parts of Verify proved. Whole Verify, KeyGen and Sign still tested only. |

The CAT root overrides the standalone TLS pins for the hybrid and ML-KEM.
The [latest gate](#latest-recorded-gate) exercised that combined graph.

## First publication

At first publication the design was frozen at Wave 0 revision 3 with
[rulings CR-1 through CR-11](WORKSTREAMS.md). CR-12 followed later on 21 December.
Both final Astra reviews found that the programme **does not conform** as it stood
at the revisions they read. CR-9 records the dispositions. Astra's re-review after CR-9 still
found "Does not conform": 8 of the 10 blocking findings are resolved, and C3, C6 and the evidence
versioning remain (CR-10). Astra's final consistency check also found "Does not conform", and
rated those three "Partly"; CR-11 rules on what remained, ahead of one final gate. That gate ran
at the published pins and passed its three scenarios ([below](#the-phase-1-gate-at-the-published-pins)).
No review has read the full set of published pins or re-reviewed CR-11's changes. This
repository holds the frozen documents and the shared crate `shared/` (I0 and I1), and no
protocol code.

For the historical tables below, the final reviews' revisions and the first published pins
differ for every repository.

- **The revisions the reviews read** are history. The final reviews' revisions are the *final
  pins* named in CR-9's records; the gate also passed there.
- **The published pins** are the commits that rattle-cat's `MODULE.bazel` takes from GitHub at
  publication. The first published gate ran at them.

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
commit was its repository's GitHub `main` and the checkout the gate was built from. These
rows record the earlier state, before the roadmap merge.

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
that checkout's `HEAD` matches the root's `rattle_http_shared` pin with
`docs/PROFILE.md` unmodified. Use a separate sibling for the gate and keep the
current records on `main`. For CAT `b16d102`, `99b1144` and `7a95078`, use the following commands in the
directory containing rattle-cat.

```sh
git clone https://github.com/mikekelly/rattle-http.git
git -C rattle-http checkout --detach db9a61c1eaf11a0dce33649e9496be0790ca571a
```

For the 21 December gates at `c8eff20` and `4104c40`, use
`bfbd2d467a771b83264cb9a32ebc3b33198af12c` instead.

## The phase-1 gate at the published pins

At 00:29 UTC on 21 December the first published gate passed at rattle-cat `c8eff20`
(`docs/HANDOFF.md`, “Last result”). The trusted build's manifest bound every pinned commit,
remote and fetched source. The launcher
`acceptance/run.py --provider command --require-integration` exited 0. The evidence
uses schema v3 and records PROFILE revision 7, read from PROFILE.md at the `rattle_http_shared` pin.
The claims carry R-POLICY on T5-deny and I-D.

| Case | Trace | Integration | Crossed by checked code | Observed by tested adapter code | External checks |
|---|---|---|---|---|---|
| `success` | PASS | PASS | 24/24 | 6/6 | 5/5 |
| `deny` | PASS | PASS | 17/17 | 4/4 | 3/3 |
| `lost_reply` | PASS | PASS | 20/20 | 4/4 | 4/4 |

- **The adapter items at first publication.** The tested adapter observed `ca:socket`,
  `enroll:socket`, `ca:http_server`, `enroll:http_client`, `enroll:http_server_origin` and
  `enroll:health` at `c8eff20` (CR-10, F's choice (c) and CR-11 ruling 1).
- **The archive.** `acceptance/archive/2026-12-21T002929Z/` in rattle-cat holds the three
  validated merged v3 evidence files, the checked build manifest, the completed build log and
  the launcher's report. It is git-ignored, so it is not published.
- **Reproduced.** A fresh clone from GitHub, with rattle-http at the pinned commit and Rattle
  beside it, reproduced the gate: three passes, with the same `ca` and `enroll` hashes.
- **The rest of the record.** The other checks at `c8eff20`, the full pin commits, the
  executables' SHA-256s and the compiler are in rattle-cat `docs/HANDOFF.md`. Earlier gates (CR-9
  at `080745a`; CR-10 at `546f6d6` and `db9e3e3`) are superseded.
- **Review coverage.** No review has read this gate and its complete set of pins.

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
  completed build log. The number of required items per case is unchanged (30, 21 and 24). At
  `c8eff20` the launcher counted the six HTTPS and socket items apart. At `4104c40` only the
  sockets remained in that group.
- **The final reviews** ([REVIEWS.md](REVIEWS.md), `astra-final-2026-12-20`). Static and
  read-only, at the final pins: "Does not conform", for the composition and for the libraries.
  Their findings are dispositioned in CR-9. The re-review (`astra-final-rereview`) read clean
  checkouts of the revisions after CR-9's fix round; its remaining findings are in CR-10. The
  final check (`astra-final-check`) read the CR-10 round; CR-11 rules on what remained.

## Change rulings

| Ruling | Time (UTC, 20 Dec unless specified) | What |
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
| CR-13 | 23 Dec 2026 | Four checked HTTPS observations, two tested sockets, TLS failure origins in schema v3 and updated evidence at the published pins |
| CR-14 | 23 Dec 2026 | Distinguish the driver reporting dispatch from the five success fields and record refusal isolation in I4. |

The [CAT](https://github.com/mikekelly/rattle-cat/blob/7a950787720672963852f5cff30d10b5f2831150/docs/REVIEWS.md)
and [JOSE](https://github.com/mikekelly/rattle-jose/blob/b27da05593de6283475845f15c19329fea1dbbf4/docs/REVIEWS.md)
records acknowledge CR-12. CAT also records CR-13 and CR-14.

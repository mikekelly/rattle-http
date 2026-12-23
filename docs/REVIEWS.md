# Reviews

Independent reviews of the Wave 0 package, and what was done about each finding.

A *run log* named below (`astra-…`) is one review's question, event stream and verdict
(`question.md`, `events.jsonl`, `verdict.md`). The run logs are not published; each verdict's
substance and its dispositions are recorded here.

## W0-R1: Astra 6.3 (high), design and conformance review of the Wave 0 package

**What was reviewed.** `rattle-http@72f6020` and `rattle-cat@60ed106`, with both working trees
clean.

**The run.** The question, events and verdict are in run log `astra-w0`
(`question.md`, `events.jsonl`, `verdict.md`). The command was the read-only `codex exec`
command in CONVENTIONS.md. Astra made no changes and ran no builds. It did run seven read-only,
in-memory checks against the acceptance code.

**Verdict:** "Reopen Wave 0 before parallel implementation. The architecture is sound enough
to retain. The frozen contracts are not yet sufficient to establish T5." Astra recommended
continuing D1, allowing A's abstract twin and B's read-only design, and making four things the
exit criteria of a short Wave 0 revision:

- the I1 demonstrator;
- the corrected issuance history;
- the revised composition table;
- a strengthened acceptance gate.

**Disposition:** a Wave 0 revision 2, committed as listed at the end of this section. Where a
detailed table belongs in a lead's plan, revision 2 freezes the requirements and makes that
table the lead's first Astra-reviewed deliverable. Each such case is marked **deferred to plan**
below.

### Blocking findings

| # | Finding | Disposition |
|---|---|---|
| 1 | `Seen` cannot establish provenance: it owns nothing, so a proof can pick what it saw | **Fixed by redesign.** I1 now uses a runtime, append-only `CryptoLog` whose entries only the wrapper code can create. Decisions are proved against entries appended in the current operation. `Seen` is never used as evidence (INTERFACES.md I1; THEOREM.md, trusted base). **F's I1 demonstrator is a gate** before B, C or D2 implement against I1. It must refuse unconditional acceptance, a verdict for a different message, and a forged entry. The fallback is an owned ghost resource. |
| 2 | Unnamed wrapper hypothesis | **Fixed.** H-WRAP-VERIFY, H-WRAP-SIGN and H-WRAP-KEYGEN are named and reviewed bridges (THEOREM.md). H-MLDSA-* are restated on the original message with ctx = ε, for calls that return. Termination of sign, verify and keygen is noted as unproved. `ContextTooLong` is no longer claimed unreachable. |
| 3 | I-4 to I-7 skip intermediate authentication and commitment | **Fixed.** I-R adds root signing: the root signs exactly two TBSs, and pathLen separates them. The credential is now tied to the **authenticated download** with exact DER equality at health acceptance (`check_enrolled(peer, D_P, K)`). C's certificate resource serves only committed DER (I-5). The download's authenticity is the paper step I-8. The SUF-CMA argument is gone. B owns the encoding and injectivity lemmas, A the store invariants, and F the signer's confinement. |
| 4 | JWS, CSR and policy not bound to one operation | **Fixed.** `verify_jws` ensures that `decode body` equals the returned header and payload. `AuthenticatedRequest` carries a ghost invariant binding it to the decoded envelope. Finalize requires `VerifiedCsr.der ≡ payload.csr_der`. The policy request is stored immutably, and the reservation is built from the stored request. H7 is restated over these values (INTERFACES.md I4). |
| 5 | Signing counters contradictory, and signer execution unobservable | **Fixed.** There are five counters: emitted, actions, successes, signatures, commits. `SignExecuted` and `SignNotExecuted` are inputs. `SignAuthorization` is a linear token consumed once by the signer. Reconcile's guards are defined (H1, H3, H4; ACME.md). |
| 6 | Finished specified with the wrong key | **Fixed.** I3 now uses `finished_key = HKDF-Expand-Label(hs secret, "finished", "", 48)` with the correct transcript checkpoints, as D1's `verify_finished` does. The CertificateVerify obligation includes the signature and scheme. |
| 7 | HTTP/TLS composition too weak for `Accepted(b)` | **Fixed.** `AppData` exactness is in order, with no omission or duplication. There are serializer round-trip contracts and the client's response equation, the adapter works in both directions, and the health driver's predicate is defined. E owns I-2. |
| 8 | T5-deny and T5-lost stronger than their implications | **Fixed.** The theorems are now safety statements with explicit premises: finalize reached, `Recovered(D)` reached. Progress is a separate conditional claim, tested only. A-RUN is explicit. Computational conclusions carry the usual qualification. The deny origin guard is mechanized in P. |
| 9 | The command provider does not attest execution | **Fixed by redesign.** `run.py --provider command` is now a launcher. It starts both drivers itself from their Bazel verdict outputs (in Rattle, the executable), requires exit 0 and a fresh run token, and merges per-role observation files. It fills revisions, pins and compiler from git and the files themselves. It counts an item as checked only if its owning process reported it and the executable lies in a Bazel output tree. It runs the external checks itself. **The old positive test is replaced** by negative regression tests with stand-in drivers, which must never integrate. Remaining trust is stated as A-LAUNCH. |
| 10 | Case checks too weak: seven counterexamples passed | **Fixed.** The checks are correlated: client and server records per connection, HTTP on its own authenticated connection, transitions that chain, exact credential sets and observation points, the ordered recovery sequence, outcome and claims. The schema bounds numbers and requires non-empty revisions, pins and claims. All seven counterexamples are regression tests and are now refused. |
| 11 | The exit gate is internally impossible | **Fixed.** Boundaries are split into `process:operation` items, with a per-scenario coverage matrix and per-scenario external checks (THEOREM.md). The recovery endpoint is `Recovered(D)` with `check_enrolled_download`. The gate command includes `--require-integration`. |

### Should fix

| # | Finding | Disposition |
|---|---|---|
| 12 | CCS and SNI against normative requirements | **Fixed** in PROFILE.md: a dummy CCS after ServerHello for a non-empty session id, every permitted CCS dropped, an empty SNI acknowledgement in EncryptedExtensions, and `missing_extension` or `unrecognized_name` |
| 13 | TLS acceptance matrix | **Deferred to plan.** Its required coverage is listed in INTERFACES.md I3 as D2's first deliverable. "Drain after Failed" now excludes application data. |
| 14 | ACME error dispositions | **Fixed.** ACME.md has an ordered error table: `badSignatureAlgorithm` with `algorithms`, `badPublicKey`, a 401 with `WWW-Authenticate` for URL and signature failures, `415`, `badNonce` and malformed nonces, `405` with `Allow`, and `200` with `Location` for a known key. The schema has `badPublicKey`. |
| 15 | Nonce consumption and the retry theorem | **Fixed.** Nonces are invalidated on receipt, after a bounded protected-header parse. Freshness is a probabilistic premise. Retry equivalence is stated on the lifecycle projection. A proves lifecycle, and F proves nonces and composition. |
| 16 | A complete transition and fault model | **Partly fixed, deferred to plan.** Fixed: the immutable policy request, stale and reordered inputs (H3), reconcile authority (H4), injection points as fault inputs *between* transitions, expiry processed first, ownership before disclosure, the authorization `pending` while its challenge is `processing`, and expiry not applying to processing or valid orders. **The full table is A's first deliverable.** |
| 17 | Wire resources incomplete, deviations undeclared | **Fixed** for deviations: simulated http-01, the orders list, the client CSR-key check, and unknown members ignored where RFC 8555 requires. **Deferred to plan** for the complete typed representations, with the required fields listed in ACME.md. |
| 18 | PKI contracts weaker than the profile | **Fixed.** `prepare_root`, `prepare_intermediate` and `prepare_leaf` are distinct, with validity, issuer and serial in their ensures. `assemble` requires the issuer key's log entry. `validate_server` constrains every returned field. The path predicate requires exact extension sets, KU, pathLen, AKI/SKI and exactly one SAN. Positive completeness and the issuance-to-validation round trip are required. **Deferred to plan:** the encoder's exact DER. |
| 19 | Key separation and DNS identity | **Fixed.** H11 defines staged key-set invariants, including the bootstrap TLS leaf. The DNS predicate refuses hyphen-edged labels, `xn--` labels and all-digit TLDs. Identity comparison is case-insensitive through `dns_name_from_wire`, while signed bytes are unchanged. |
| 20 | HTTP receive and error behaviour | **Fixed** in PROFILE.md: the dispositions (400, 413, 414, 431, 501), `Date`, `Allow`, HEAD, 1xx and 204, refusal of close-delimited bodies, and absolute-form and chunked declared as deviations. I3's error path queues a bounded error response without dispatching. The partition theorem compares non-`NeedInput` actions and cumulative consumption. **Deferred to plan:** E's exact check order. |
| 21 | Size table mixes samples and maxima | **Fixed.** The columns now separate limit, generated maximum and measured example. The corrected figures are a Certificate body of 14,473 and a maximum list of 16,394. The JWS payload limit is lowered to 12,288 decoded, which is consistent with the 16,384-byte JSON string limit. The measurement is labelled conservative, with 20-octet serials. The missing bounds are added: reassembly, pending output, adapter buffers, status line, JSON arrays and nodes, PEM, resource counts, the log, and evidence. |
| 22 | The schema cannot guarantee secret exclusion | **Fixed where possible.** Numbers are bounded, diagnostics are redacted, and no seed is recorded in live runs. The emitter's contract is extended to every observation record, with serialization as the reviewed and tested bridge. The fingerprint-field limitation is stated. Kept as v1, revised before any consumer existed, instead of introducing v2. |
| 23 | Licence model | **Fixed.** MANIFEST.md now has a mixed-licence model with Apache §4 obligations, and the HACL*/libcrux entry. NIST and IETF are treated per document. D1's reference copy of `simd/aes.rs` is distinguished from a port. The `AND MIT` is attributed to JSON and not HTTP. The base64 dependencies are listed. |
| 24 | Schedule and resources | **Fixed.** B uses SHA-384 SKIs (RFC 7093), so it no longer depends on C. A uses local abstract types, not shared stubs. Slices are handed over at milestones. F's stage-3 milestone is explicit. The budget is four output bases programme-wide. `slice-lock` rechecks free space after locking, and the Bazel server's affinity is documented. The launcher defaults to one CPU set. |
| 25 | W0-1 inconsistent with D1's plan | **Fixed by notice W0-2** in WORKSTREAMS.md: exactly 2^24 seals with the last reserved by D2, KeyUpdate cut from D2, the twin crate names, and the mandatory plants |

### Minor

| # | Finding | Disposition |
|---|---|---|
| 26 | Citations | **Fixed.** CertificateVerify is §4.5.2 and Finished §4.5.3. The draft is Informational, and its category is kept apart from project maturity. **Not done:** a checked-in IANA extract. Its date (2026-11-05) is recorded instead. |
| 27 | PEM and erratum 5983 | **Fixed.** The final line may be a full 64 characters, the erratum is pinned, the receive restriction is declared, and fixtures are required |
| 28 | OpenSSL interoperability early | **Fixed.** OpenSSL sends no `signature_algorithms_cert`, so the fallback is documented. An OpenSSL checkpoint is scheduled before extensive D2 proof work. The launcher's `s_client` checks are strict. |

### Owner decisions raised by Astra

These are carried to the orchestrator's report.

- **Decided in revision 2, under the architect role:** decisions 1–4 and 6–10 (I1 architecture
  and gate, the scope of T5, five counters, safety against progress, the TLS fixes, the evidence
  trust boundary, scenario coverage, ownership of codecs and PKI, and the build-resource budget).
- **Still needs the maintainer:**
  - decision 5, the ACME subset: whether the orders list and challenge polling are omissions or
    implemented;
  - decision 11, approval of mixed-licence distribution.

**Commits.** rattle-http `82977dc` (revision 2) and rattle-cat `60d9251`.

**Correction after W0-R2.** The disposition table above marked findings 1, 3, 4, 5, 8, 9 and 10
"Fixed". Astra's re-review judged them **partly resolved**. Revision 3, below, carries what
remained.

## W0-R2: Astra 6.3 (high), focused re-review of revision 2

**What was reviewed.** `rattle-http@82977dc` and `rattle-cat@60d9251`.

**The run.** The question, events and verdict are in
run log `astra-w0-r2`. The run was read-only, with no builds and no tests
executed.

**Verdict:** "Conditional release of Wave 1." Release the limited Wave 1: A's abstract twin and
transition table, F's shared crate and I1 demonstrator, B's read-only design, and D1 under W0-2.
First issue a short corrective notice, W0-3, with four decisions. Do **not** yet authorize
implementation against I1 downstream, or accept the harness as the final integration gate.

The blocking findings of W0-R1, as Astra assessed them after revision 2:

- **Resolved:** 2, 6, 7 and 11.
- **Partly resolved:** 1, 3, 4, 5, 8, 9 and 10.
- **Not resolved:** none.

The `CryptoLog` design is sound as a direction under Rattle's semantics: ordinary runtime
vectors have a list model, while only `Seen` lets a proof choose. But it needed exact
append-only equations and operation provenance, and the demonstrator gate needed strengthening.

**Disposition: revision 3 (W0-3).** It covers the four release decisions and the cheap
corrections. The larger harness work is carried as explicit F obligations, each needing
regression tests before the integration gate can count.

| W0-R2 item | Disposition |
|---|---|
| Finding 1: the `CryptoLog` contract | **Fixed in the documents.** There are per-operation logs with unique ids (`new_log`), exact old-to-new list equations on every return path of every wrapper (key generation included), and capacity-guarded appends. A full log preserves the old log and fails closed. Decisions refer to the operation's own log and id. **The demonstrator gate is strengthened** to Astra's table: a two-sided, non-vacuous consumer contract; real positive and negative verifications in a linked driver; and refusals of predating entries, other operations' entries, log replacement, forged entries and capacity. Each is classified as a compiler, proof or test failure. It is still a **hard gate**. |
| B1: exclusive `cat.test` | **Fixed.** H12 reserves `cat.test`, so ACME issues only for `example.test` (`rejectedIdentifier` otherwise). The bootstrap leaf is pinned through A-BOOT, P checks every CA connection against it, and I-8 now rests on the pin. |
| B2: five-counter events | **Fixed in the documents.** The signer appends `Invoked` or `NotInvoked` to its own history, and its per-execution log entry is the production record. `sign_successes` is counted from it. `SignExecuted`, `SignCompleted`, `Reconcile(FoundSignature)` and `Reconcile(NotSigned)` are each accepted only against that evidence. The transition reads the signer history as state. |
| B3: denial and recovery premises | **Fixed.** H8 is a `DenyAll` history invariant, and `invalid` by denial requires an accepted `Deny`. `Downloaded`, `Installed` and `Recovered` are separate states. Recovery is HEAD newNonce, then POST-as-GET of the order, then of the certificate. Progress requires successful primitive outcomes and lifetimes measured from creation. |
| B4: build provenance | **F obligation (W0-3)**, a manifest bound to the build, checked before launch. **Done now:** the compiler digest must equal the pinned digest (all zeros is refused), and the `sha256` worktree is in the repo list. The pathname check is labelled a placeholder. |
| B5: observation attribution | **F obligation (W0-3).** Split server-produced from client-observed facts, have `enroll` report both sides of the origin, and validate fragment ownership per category. This needs schema v2. |
| B6: contradictory histories | **Done now, as regression tests:** delivery and method checks, required lifecycle transitions per scenario, anchor equality with the run root, serials grouped by actual issuer, the HEAD-first recovery, the finalize method and policy, the deny transition, and H12. 36 tests pass. **F obligation:** resource references tying the poll and download to the finalized order, in schema v2. |
| S1: I2 completeness and bootstrap | **Fixed.** Completeness is qualified by capacity and the primitive's result, there is a CSR-less `prepare_bootstrap_leaf`, the preparation postconditions are stated, and `ApprovedLeafProfile` is the unique phase-1 profile |
| S2: EUF-CMA wording | **Fixed.** I-R concludes the TBS and key, I-9 the signed CertificateVerify input, and H-MLDSA-SIGN is qualified by `Ok` |
| S3: ACME refusal and retry | **Fixed.** A missing nonce is `badNonce`, a challenge response is any object with members ignored, the authentication order matches the error table, and retry is compared at the retry's own time |
| S4: schema v2 | **F obligation (W0-3)**, through the change procedure |
| S5: external checks | **F obligation (W0-3)**: the version check, negotiated-parameter checks, fingerprint correlation and the recipe |
| S6: launcher and slice | **Done now.** The launcher inherits `RATTLE_SLICE` and reports `not_run_under_slice_lock`, and the gate command runs through `slice-lock` |
| Minor items | **Fixed:** SKI removed from H-SHA256, serials at most 8 octets, the request-target limit separated from the request line, H1–H12 used consistently, the gate command includes `--require-integration`, the mutation wording is log-based, and the manifest admission wording fits the mixed-licence model |
| Deferred to plan (13, 16, 17, 18, 20) | **Accepted by Astra.** For 16 and 17 it set conditions, now met in W0-3: the signer events, the reserved identity and the denial premises are frozen. The ACME resource surface still needs the maintainer's subset decision before A and F freeze their shared types. |

**Not re-reviewed.** Revision 3 has not had a third Astra pass. The final programme review
covers it, and so do A's and F's plan reviews, which take W0-3 as a binding input.

## B-R1: Astra 6.3 (high), plan review of rattle-pki (workstream B)

**What was reviewed.** `rattle-pki@d97e058`, `docs/PLAN.md` revision 1, against this
repository at `8c65fc0`. **The run:** run log `astra-pki-plan`
(`question.md`, `events.jsonl`, `verdict.md`), read-only `codex exec` per CONVENTIONS.md.

**Verdict:** "Revise before code": the encoder design substantially correct, decode-by-re-encoding
sound for the subset, findings 1–7 blocking. **Disposition:** rattle-pki `docs/PLAN.md` revision 2
(`bb70e92`); every finding's disposition is in rattle-pki `docs/REVIEWS.md` ("B-R1"). In short:
finding 1 (Wave 1 authorization) is answered by DECISIONS.md item 7, and no I1-consuming code was
written before F-I1-GATE; re-encoding is now paired with explicit field well-formedness
predicates (2); span and round-trip theorems are frozen with offsets and envelope/model separation
(3); I2's result fields and executable completeness with exact log suffixes, including capacity,
are restated (4, 5); serial tokens carry their issuer, one counter per issuer, bootstrap
decomposed (6); the validator uses set semantics and EKU membership, and the fixed-order and
singleton-EKU requests are withdrawn (7); the serial-padding statement, SAN lengths, the time
domain, the validator domain and the OpenSSL recipe are corrected (8–14). B also acknowledged
W0-D2-1 and agreed PLAN-D2 §4.5's alert mapping unchanged (rattle-pki `docs/REVIEWS.md`).
**Not re-reviewed:** revision 2 had no second Astra pass; the conformance review at hand-off covers
it.

## E-R1: Astra 6.3 (high), plan review of rattle-http1 (workstream E)

**What was reviewed.** `rattle-http1@9eef202`, `docs/PLAN.md` revision 1, against this
repository at `680b107`. **The run:** run log `astra-http1-plan`
(`question.md`, `events.jsonl`, `verdict.md`), read-only `codex exec` per CONVENTIONS.md.

**Verdict:** "Revise": the architecture and the zero-consumption strategy approved; blocking
findings on target and framing dispositions (B1, B2), Connection-option separation (B3),
outbound profile requirements (B4), the I3 input precondition (B5), the engine theorem set and
I-2 (B6), and failure and acknowledgement semantics (B7). **Disposition:** rattle-http1
`docs/PLAN.md` revision 2 (`5c52f70`), before any twin or code; every finding's disposition is in
rattle-http1 `docs/REVIEWS.md` ("E-R1"). In short: a method-aware target classifier with percent
triplets validated (B1); four check stages with Transfer-Encoding parsed as a list (`chunked`
last and once is 501, otherwise 400) and token-list validity for Connection, Expect and Upgrade
(B2); Connection options separated in the twin (B3); send predicates for both directions,
mandatory Date (B4); the engine consumes as it reads into bounded state, so no history
precondition is needed and every claim is about the bytes consumed (B5); T-AGREE, T-PART,
T-SUFFIX, T-NODISPATCH and T-BOUND restated (B6); total transition tables (B7). Change requests
E-CR1–E-CR3 are proposed in WORKSTREAMS.md. **Not re-reviewed:** revision 2 had no second Astra
pass; the conformance review at hand-off covers it.

## A-R1 and A-R2: Astra 6.3 (high), plan review and re-review of rattle-cat (workstreams A and F)

**What was reviewed.** A-R1: `rattle-cat@9efd9e9`, `docs/PLAN.md` revision 1 with A's complete
transition table, against this repository after F-I1-GATE. A-R2: `rattle-cat@cc60c75`, revision 2
together with the twin, the laws, the Rattle model and the driver built against it, against this
repository at `d653070`. **The runs:** run log `astra-cat-plan` and
run log `astra-cat-plan-r2` (`question.md`, `events.jsonl`, `verdict.md`),
read-only `codex exec` per CONVENTIONS.md.

**Verdicts.** A-R1: "Revise first" (the design, the signer separation, the immutable policy
request and the five-counter history retained; B1 a reachable false-uncertainty path at P8, B2
incomplete resource contracts, B3 laws weaker than I4 and H10 false as written, B4 A-CR1, B5
provider refinement relations). A-R2: "A0 not released", while crediting the corrected P8, the
ownership-qualified H10, operation uniqueness, the historical witnesses and the whole-state
refinement; remaining blockers: A-CR1's approval (B1), resource contracts against PROFILE (B2), an
emission-step theorem tying `Sign` effects to issuance facts (B3), the preparation domain and
assembly semantics (B4), a real denial plant and implementation plants (B5), injection and
recovery coverage (B6). F1 (the I1 gate) stood in both.

**Disposition.** rattle-cat `docs/PLAN.md` revisions 2 (`cc60c75`) and 3 (`9516f1b`) and the work
they describe; every finding's disposition is in rattle-cat `docs/REVIEWS.md` ("A-R1", "A-R2").
Change requests: A-CR1 (counter reading; Astra recommends approval), A-CR2 (valid authorizations
do not expire), A-CR3 (the orders list is implemented), and A's acknowledgement of B-CR1, B-CR4,
B-CR5 and B-CR6, in WORKSTREAMS.md. **Not re-reviewed:** revision 3 has had no third Astra pass;
A0 is not yet released, and A-CR1 needs the orchestrator.

**A-R3 (17:51–17:55 UTC, run log `astra-cat-plan-r3`), on `rattle-cat@7ee3dee`:
"A0 not released"**, with narrower blockers: the plan's table lagged twin revision 3, two
implementation plants did not exercise their behaviour, the injection matrix was incomplete, and
some contracts overstated what is frozen. A-R2's counter, effect, law and refinement-domain
findings are resolved; no reachable duplicate issuance, successful finalize before commit, or
denial-generated signing effect was found. Disposition: rattle-cat `docs/PLAN.md` revision 4
(`61af617`) and rattle-cat `docs/REVIEWS.md` "A-R3".

## F-R1: Astra 6.3 (high), conformance review of `shared/` (the I1 crate)

**What was reviewed.** `rattle-http@edd4e79` (shared code as at `406fc52`). **The run:**
run log `astra-shared-review`, read-only. **Verdict:** "conforms with
changes": the wrappers are sound against I1 and H-WRAP-* hold as written; unconditional sign-off on
F-I1-GATE withheld for three evidence gaps (B1–B3). **Disposition:** all findings fixed at
`fbe939b`, rebuilt and retested by the A/F lead (WORKSTREAMS.md F-I1-GATE); S5 filed as F-CR5.

**A-R4 (18:09–18:15 UTC, run log `astra-cat-plan-r4`), on `rattle-cat@a84091f`:
"A0 not released"**, on one material condition: the injection matrix requires nonce invalidation
for `before_authenticate`, where the frozen behaviour leaves the nonce usable. Astra would release
A0 after a short corrective revision of three items (authentication columns and delivery-loss
witnesses; §R/vocabulary synchronization including a problem+json 415; current claims and approval
records). Recorded in rattle-cat `docs/REVIEWS.md` "A-R4"; no further round was started at that point.

**A-R5 (18:19–18:21 UTC, run log `astra-cat-plan-r5`), on `rattle-cat@00efd36`,
scoped to A-R4's release conditions and the orphan-order fix: "A0 released with conditions".** The
three focused conditions were applied in rattle-cat `0b5125c` (wording and residual claims) and
`fda4642` (order policy agrees with finalize; orphan records carry no effects). **A0 released**
(WORKSTREAMS.md). Recorded in rattle-cat `docs/REVIEWS.md` "A-R5".

## E-R2: Astra 6.3 (high), conformance review of rattle-http1 (workstream E)

**What was reviewed.** `rattle-http1@f9e240f` against PROFILE revision 5, INTERFACES I3 with
CR-1, WORKSTREAMS E, CONVENTIONS and THEOREM I-2. **The run:**
run log `astra-http1-conformance`, read-only `codex exec`.

**Verdict:** "Not conformant for phase-1 sign-off at `f9e240f`": four blocking items, with the core
framing, ownership strategy, suffix preservation and Input partition results "sound on review".
**Disposition** (rattle-http1 `docs/REVIEWS.md`, "E-R2"; final revision `3c13fa5`): B1 (HEAD and
205 Content-Length on sending) fixed in the twin and encoder; B2 the theorem and known-answer crates
are public and checked in the driver's verdict; B3 errors never dispatch for every event class and
any trace (at most one dispatch, of the request the consumed bytes parse to; nothing after a Fail);
B4 the I-2 bridge from a successful submit through acknowledgements to delivery iff
`parse_response` of the request's method completes, also interleaved. Should-fix items fixed
(date names, outgoing TE/Trailer/Connection rules both ways, client Transfer-Encoding
classification, a 253-byte host bound, T-BOUND proved, Connection separation implemented), except
S6, proposed as **E-CR4** (WORKSTREAMS.md). A focused Astra re-review of the dispositions is
recorded in rattle-http1 `docs/REVIEWS.md`.

## C-R1: Astra 6.3 (high), plan review of rattle-jose (workstream C)

**What was reviewed.** `rattle-jose@7673a04`, `docs/PLAN.md` revision 1, against this
repository at `6b82fbb`. **The run:** run log `astra-jose-plan`
(`question.md`, `events.jsonl`, `verdict.md`), read-only `codex exec` per CONVENTIONS.md.

**Verdict:** "Revise": the core design sound (original signing input, AKP, canonical base64,
exact log-append equations); findings 1–8 blocking. **Disposition:** rattle-jose `docs/PLAN.md`
revision 2 (`b89e15c`); every finding's disposition is in rattle-jose `docs/REVIEWS.md` ("C-R1").
In short: row 6 is the literal frozen row (`alg` exactly `ML-DSA-65`, else
badSignatureAlgorithm) (1); the key-form refusal sits after the url check, before account
lookup (2, C-CR2); one `read_protected` twin step defines both `check` and `protected_nonce`,
with twin lemmas tying them (3); the body and url limits are in the twin (4); the contract is
scoped, two-sided and stated for calls that return (5); F-side obligations recorded (6, C-note);
the RFC 9964 JWS is checked through the I1 wrapper and refused by the profile verifier (7); all
three thumbprints by hashlib (8); C-CR1 and C-CR3 proposed. **Not re-reviewed:** revision 2 had no
second Astra pass; the conformance review at hand-off covers it.


## C-R2: Astra 6.3 (high), conformance review of rattle-jose (workstream C) and rattle-sha2 `sha256`

**What was reviewed.** A clean snapshot of `rattle-jose@6edd051` and rattle-sha2 branch
`sha256@bdeba18`, against this repository at `8d2d303`. **The run:**
run log `astra-jose-conformance`, read-only per CONVENTIONS.md.

**Verdict:** "Does not conform" at `6edd051`: three blocking gaps — the nonce lemmas and the JWS
planted bugs were claimed but not yet committed at that revision (both since landed), and R4's
scope: a body outside the bounded JSON subset identifies no nonce, which Astra asks to be ruled
on rather than called a spelling. Astra found `verify_jws`'s successful-return contract sound
(O1 and O2 above the wrapper adequately expressed; no vacuous clause, other body or earlier
entry) and SHA-256 conforming (recommends promoting H-SHA256 for the bounded one-shot contract).
**Disposition:** rattle-jose `docs/REVIEWS.md` ("C-R2"): findings 1, 2, 4–11 fixed in
rattle-jose; finding 3 proposed as **C-CR4** and finding 10 as **C-CR3 / D-J1** (WORKSTREAMS.md,
`0da3bdb`). **Not re-reviewed.**

## C-R3: Astra 6.3 (high), narrow re-review of rattle-jose (workstream C), run by the orchestrator

**What was reviewed.** rattle-jose `cae79a7`, rattle-sha2 `sha256` `cd39a31`, scoped to C-R2's
blockers and fixes; logs in run log `astra-jose-conformance-r3`.
**Verdict:** "Conforms with changes". The one blocking change (a mandatory M3 plant that reaches
acceptance with both `jwk` and `kid`) is made as **M3b**, measured in a disposable worktree:
refused by the proof (`key_ref` goal `returns`) and by `tests/jws.py` (4 failures). The
non-blocking corrections (the `jwk-extra` premises, plant bookkeeping, evidence counts and
reproduction, D-J1 as frozen, 17 direct whole-body KATs) are made. **Disposition:** rattle-jose
`docs/REVIEWS.md` ("C-R3"), commits `fb32517`, `890a3e6`, `ff76859` and the record commit. The
driver is unchanged (josecli `abaf3354…`).

## Final reviews (`astra-final-2026-12-20`): Astra 6.3 (high), final programme conformance reviews of the composition and the libraries

**What was reviewed.** Clean checkouts at the gate's pinned revisions:
rattle-http `a4a8f03` (the frozen documents with CR-1–CR-8,
and `shared/`), rattle-cat `d4e4335`, rattle-pki `ef67e27`, rattle-jose `804f7a6`, rattle-sha2
`sha256` `cd39a31`, rattle-tls `52af737`, rattle-http1 `1216dc8`, and Rattle's threat model at
`3237c1496`. The composition review also read the phase-1 gate's report and observation files.
Both were read-only: no builds, tests or network commands. Both finished at about 22:16 UTC.

| Review | Scope | The run | Verdict |
|---|---|---|---|
| Composition (1 of 2) | T5, T5-deny, T5-lost and their implications against the code; F's integration code; the evidence and the gate | run log `astra-final-composition` (`question.md`, `events.jsonl`, `verdict.md`, `runs/`) | **"Does not conform"**: findings 1–6 blocking, 7–16 should fix, 17 a note |
| Libraries (2 of 2) | each library's claims table; the shared interfaces as amended by CR-1–CR-8; planted bugs; licences, donor records and reproduction | run log `astra-final-libraries` (`question.md`, `events.jsonl`, `verdict.md`) | **"Does not conform"**: findings 1–4 blocking, 5–15 should fix, 16 a note |

**What they confirm.** The three gate runs are credible integration successes. I-3 is supported,
and I-1, I-2, I-4, I-7 and the composed RETRY are appropriately conservative at tested only. The
signer's linear token, issuer binding, fresh-log result cases and serial agreement are
substantive. All six requested pins matched. The sampled I1 equations, JOSE verification and
nonce lemmas, SHA-256's input bound, the HTTP partition proofs and PKI validation framing agree
with their contracts. No copied reference-only code was found.

**What they find.** The composition claims are stronger than their evidence (I-5, I-6, and the
paper composition's implementation premises), the I5 evidence contract is not met on every path,
and there are observable departures from the frozen profile (JSON payloads, the signer's
accounting, deviations). The libraries' issuer-binding contract, the TLS driver's known-answer
closure, two mutation campaigns' isolation and a redistribution notice block conformance; the
rest are claims-table, record and reproduction corrections.

**Disposition:** CR-9 (WORKSTREAMS.md) rules on the findings. The frozen-document changes are
applied in THEOREM.md, INTERFACES.md, ACME.md, PROFILE.md revision 6, README.md and
`shared/README.md`. The code and record changes go to the leads (A/F, B, C, D and E), who record
their dispositions in their own `docs/REVIEWS.md`. F's claims cite these reviews as
`astra-final-2026-12-20`. **Not re-reviewed.**

## Re-review (`astra-final-rereview`): Astra 6.3 (high), re-review of the CR-9 fix round

**What was reviewed.** Clean checkouts: rattle-cat
`8a3450f` (the gate ran at `080745a`; the later commits are docs and a test-fixture fix),
rattle-http `6a0c7b5`, rattle-pki `f257f54`, rattle-jose `aa11b0d`, rattle-tls `136dce7`,
rattle-http1 `8a6b907`, rattle-sha2 `sha256` `917a2f2`, and Rattle; and the gate archive.
Read-only: no builds, tests or network commands. **The run:**
run log `astra-final-rereview` (`question.md`, `events.jsonl`,
`verdict.md`, `gate-archive/`), finished at about 23:37 UTC.

**Verdict:** **"Does not conform".** Eight of the ten blocking findings are resolved: C1, C2,
C4, C5 and L1–L4. C3 (success-only observations) and C6 (the dispatcher's claims) are partly
resolved. The evidence versioning is a remaining blocker: CR-9 changed required schema fields
while keeping version 2, and the launcher records PROFILE revision 5. The three archived
integration passes are credible, and all 28 claims in each case match the published matrix.
Should-fix notes: C9 fixed, with THEOREM.md's I-L and `ClientTls` text stale; C11 and C15 partly
fixed (failure origin, the enrollment timeout, D-T9); C12–C14 and C16 substantially fixed; L5,
L6 and L9 resolved by accurate qualification; L13 partly fixed. No sampled claim relies solely on
`prove!`. **Disposition:** CR-10 (WORKSTREAMS.md): C3, C6 and the versioning remain. **Not
re-reviewed.**

## Final check (`astra-final-check`): Astra 6.3 (high), final consistency check of the CR-10 round

**What was reviewed.** Clean checkouts: rattle-cat
`db9e3e3`, rattle-http `73887f8`, rattle-tls `c7d6e09`, rattle-pki `f257f54`, rattle-jose
`aa11b0d`, rattle-http1 `8a6b907`, rattle-sha2 `sha256` `917a2f2`; and the gate archive at
`db9e3e3` (schema v3 evidence, manifest, build log, report). Read-only. **The run:**
run log `astra-final-check` (`question.md`, `events.jsonl`, `verdict.md`,
`gate-archive/`), finished at about 00:06 UTC on 21 December.

**Verdict:** **"Does not conform"**, with C3, C6 and the versioning each **"Partly"**. C3: both
positive log-entry implications are established and signer credit requires a successful
production, but INTERFACES.md I5 and THEOREM.md still claimed universal proved success
observations. C6: the clock, rendering, refusal and policy qualifications are substantially
corrected, but R-POLICY was missing from rattle-cat's claims, matrix, emitter and archived claims,
schema v3 could not express it, and rattle-cat README:93 overstated `quiet`. Versioning: the v3
bump and change record are present, and the archived passes correctly record PROFILE 6 at
`3631242`, but a fresh gate would fail validation, because `run.py` reads 7 while schema v3
required exactly 6. The should-fixes (I-L, `ClientTls`, the enrollment timeout, D-T9) are
corrected; no dispatcher postcondition was weakened. **Disposition:** CR-11 (WORKSTREAMS.md),
the last consistency round before publication. **Not re-reviewed.**

## CR-13 consistency review, 23 December 2026

Astra 6.3 (high) independently rechecked the three “Partly” findings from
`astra-final-check`. This was a headless, read-only review of the hub at
`935ce40`, [CAT at `7a95078`](https://github.com/mikekelly/rattle-cat/commit/7a950787720672963852f5cff30d10b5f2831150),
its pinned libraries and archive `2026-12-23T061253Z`. The reviewer read the
report, manifest, build log and all three merged v3 records. The review log
`astra-cr13-consistency` is kept outside the repositories.

| Finding | Verdict at `935ce40` | Evidence |
|---|---|---|
| C3, success observations | Resolved | I5 and THEOREM distinguish four checked HTTPS observations from the two tested socket items. Signer credit requires a successful production. |
| C6, dispatcher claims | Partly resolved | R-POLICY appears on I-D and T5-deny throughout, including all three archived claim sets. The CAT README no longer overstates `quiet`. I4 still said an authentication refusal crossed no boundary and left isolation of dropped refusals open. |
| Evidence versioning | Resolved | The launcher checks the pinned PROFILE. The v3 schema permits revisions 1–999, and the cases require the actual revision. All three archived records carry revision 7. |

All 28 claims per case agreed with the matrix. The reviewer also checked the
CR-13 failure-origin table against source. The gate's failure arrays were empty,
so those runs did not exercise the mapping. The review found no corresponding
weakening of the dispatcher contract. [CR-14](WORKSTREAMS.md) corrects I4.

## CR-14 follow-up, 23 December 2026

**C6 resolved.** Astra 6.3 (high) independently rechecked I4 at
[`f6c3823`](https://github.com/mikekelly/rattle-http/commit/f6c3823e5e05733acb72f03e5d63e4cae16db6ad)
against [CAT `09ac44d`](https://github.com/mikekelly/rattle-cat/commit/09ac44d5d7b5efbb2f8d0d1a5017668f26609f56).
The headless, read-only follow-up confirmed both corrections.

- `quiet` and `quiet_fault` describe the five `Crossed` fields on their respective paths.
  The driver independently records `ca:dispatch` before examining the outcome.
  Authentication and signing credit depend on their own observations.
- A recorded authentication refusal leaves the transition trace empty, the core
  unchanged and the transition counter unchanged. This includes a failed nonce
  draw after refusal. A dropped response alone does not establish a refusal.

The differences from hub `935ce40` and CAT `7a95078` were documentation only.
The reviewer compared the original archive with `2026-12-23T061848Z` at CAT
`2b00af4`. Policies, counters, transitions, observations and claims agreed.
R-POLICY applied to exactly T5-deny and I-D. The review log `astra-cr14-c6`
is kept outside the repositories.

**Scope.** The two checks close C3, C6 and evidence versioning, the three findings
left partly resolved by `astra-final-check`. They do not issue a programme-wide
verdict. The [open implementation refinements](THEOREM.md#assumption-ledger)
and remaining nonce, clock and driver obligations stand.

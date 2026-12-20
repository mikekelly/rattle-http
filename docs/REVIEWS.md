# Reviews

Independent reviews of the Wave 0 package, and what was done about each finding.

## W0-R1: Astra 6.3 (high), design and conformance review of the Wave 0 package

**What was reviewed.** `rattle-http@72f6020` and `rattle-cat@60ed106`, with both working trees
clean.

**The run.** The question, events and verdict are in `/home/ubuntu/code/rattle/logs/astra-w0/`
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
| 24 | Schedule and resources | **Fixed.** B uses SHA-384 SKIs (RFC 7093), so it no longer depends on C. A uses local abstract types, not shared stubs. Slices are handed over at milestones. F's stage-3 milestone is explicit. The budget is four output bases programme-wide. `slice-lock` rechecks free space after locking, and the Bazel server's affinity is documented. The launcher defaults to slice 8-15. |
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
  trust boundary, scenario coverage, ownership of codecs and PKI, and the host budget).
- **Still needs Mike:**
  - decision 5, the ACME subset: whether the orders list and challenge polling are omissions or
    implemented;
  - decision 11, approval of mixed-licence distribution.

**Commits.** rattle-http `docs: Wave 0 revision 2` and rattle-cat `harness: launcher,
correlated cases`. See each repository's `git log`.

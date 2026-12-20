# The stage-5 composition theorem

**Frozen by Wave 0, 20 December 2026, revision 3.** Revision 3 followed Astra's re-review
(W0-R2). It pins the bootstrap leaf for CA connections, reserves `cat.test`, separates
`Downloaded`, `Installed` and `Recovered`, and corrects the premises of the denial theorem and
of progress. Revision 2 followed Astra's Wave 0 review (W0-R1), with these main changes:

- Safety is separated from conditional progress.
- The credential is tied to the authenticated download by exact DER equality.
- A root-signing implication is added.
- E owns implications.
- Every wrapper bridge is named.

This is the claim that phase 1 exists to establish, broken into implications. Each implication
is owned by a workstream and is one of three kinds:

- **⇒m**, mechanized: it follows from a proved Rattle program's verdict, under the stated bridges;
- **⇒p**, on paper: a reviewed argument over mechanized results and named assumptions;
- **⇒t**, tested only.

## The run

One run has two processes, with private per-run state, and every socket is on `127.0.0.1`.
Both are proved Rattle executables.

- **C (`ca`).** It holds the root, intermediate and `cat.test` seeds, the ACME state and the
  `cat.test:P1` HTTPS server.
- **P (`enroll`).** It holds the account seed and the `example.test` seed `K`, the ACME client,
  the origin `example.test:P2`, and the health client.

Before P starts, C writes the root certificate **and the `cat.test` bootstrap leaf** into the
run's private directory (A-BOOT). P's client accepts a `cat.test` connection only if
`check_enrolled(peer, bootstrap_leaf_der, bootstrap_public)` holds. The CA identity is
therefore pinned to the exact bootstrap leaf, not just to any `cat.test` certificate under the
root. H12 also reserves `cat.test` from ACME issuance. The
acceptance launcher starts both processes, runs the external checks and assembles the evidence
(rattle-cat `acceptance/run.py`).

## The theorems

**Notation.**

- `root_R` is the root that C generated in this run.
- `D_P` is the leaf DER that P downloaded for its order `O_P` and installed on the origin.
- "C's committed DER for O" is the store entry of H5.

Every statement is about runs in which the named processes reach the named events. None claims
that a run makes progress. Progress is stated separately and conditionally.

**T5 (success, safety).** Assume Rattle's trusted base, A-ENT, A-CLK, A-RES, A-KEY, A-BOOT and
A-RUN, the bridges H-WRAP-*, and the hypotheses H-MLDSA-* and H-MLKEM. Assume also the
computational assumptions, read as usual: except with negligible probability, over the run's
fresh entropy. Then, if P's health client reports `Accepted(b)`, all of the following hold.

1. **Authenticated transport.** `b` is the body of a 200 response associated with P's `GET /health`
   on one fresh TLS connection to `example.test:P2`.
   - The connection's `HandshakeFacts` are exactly the profile's.
   - Its `ValidatedPeer` `p` was produced by `validate_server(root_R, chain, example.test, now)`.
   - The server's CertificateVerify and Finished verified as in I3.
2. **Exact credential.**
   - `p.leaf_der = D_P` and `p.leaf_public = K`.
   - `D_P` is C's committed DER for the order `O_P`, and `O_P`'s identifiers are exactly
     `{example.test}`.
   - `K` is outside every key that C knew at CSR acceptance (H11).
3. **One issuance.**
   - For `O_P`, C's history has `sign_effects_emitted = sign_actions = sign_successes =
     signatures = commits = 1`.
   - The one signing came from a finalize whose JWS verified under `O_P`'s account key, over
     the received bytes, at `O_P`'s finalize URL, with a nonce invalidated on receipt.
   - That finalize carried a CSR whose exact DER produced the `VerifiedCsr`, with names
     `{example.test}` and key `K`, under an `Approve` decision for that operation.
   - Under EUF-CMA for ML-DSA-65 and A-KEY, that finalize was signed by P.
4. **Possession.** Under H-MLDSA-VERIFY, EUF-CMA for ML-DSA-65 and A-KEY, the origin's
   CertificateVerify was produced by P, which holds `K`'s seed.

**T5-deny (safety).** Assume the same, and a run whose C is configured with `DenyAll`. Then:

- **Counters.** For **every** order, C's five counters are 0, by H8 as a history invariant with no premise.
- **Certificates.** C never sends a 200 from any ACME certificate resource.
- **Denied orders.** Every order for which C accepted a `PolicyResult(op, Deny)` is `invalid`.
  Orders refused earlier, by `badCSR` or `orderNotReady`, keep their state under H10.
- **The origin.** P never reaches `Installed`, so it never starts the origin. P starts the
  origin only from `Installed(D)`, which requires `Downloaded(D, K, O_P)`.

**P's states.**

- **`Downloaded(D, K, O)`.** P received D in a 200 POST-as-GET response from O's certificate URL,
  on a pinned `cat.test` connection, and `check_enrolled_download` holds: D's chain validates
  under `root_R` for `example.test`, its leaf key is `K`, and its leaf is D.
- **`Installed(D)`.** The origin is configured with exactly D's chain and `K`'s seed. This
  requires `Downloaded`.
- **`Recovered(D)`.** `Downloaded(D, K, O_P)` was reached after a lost finalize reply, through
  exactly this sequence: HEAD newNonce, then POST-as-GET of `O_P` (repeated while
  `processing`), then POST-as-GET of its certificate.

**T5-lost (safety).** Assume the same, and a run in which the finalize reply for `O_P` is lost
after commit (`response_delivery`). Then:

- P sends no further finalize for `O_P`. After the loss, its ACME requests are exactly the
  recovery sequence.
- C's counters for `O_P` stay at 1.
- If P reaches `Recovered(D)`, then D is byte-identical to C's committed DER for `O_P`.

**Progress (conditional, tested).** Assume additionally the following:

- every later loopback connection succeeds (A-TRANS-PROGRESS);
- every primitive call terminates **and succeeds**: no `RejectionSamplingError`, no hybrid
  failure outcome and no `LogFull`. Termination is not proved for ML-DSA or ML-KEM;
- no resource abort happens;
- every order and authorization is used within 1 h **of its creation**, measured from creation,
  not between steps.

Then the success run reaches `Accepted`, and the lost-reply run reaches `Recovered`. This is
**tested** on every acceptance run (⇒t). It is not proved.

## Boundaries and scenario coverage

The launcher computes `boundaries` in the evidence from the **items** that each driver reports
crossing. An item is recorded only on the path where the checked function returned success
(I5's emitter contract). An integration case passes only when every item that it requires was
reported by the right process, and that process was launched by the launcher from the pinned
executable.

| Id | Boundary | Owner | Items (process:operation) |
|---|---|---|---|
| B1 | `jose.verify` | C | `ca:verify_jws` |
| B2 | `acme.model` | A | `ca:transition` |
| B3 | `pki.csr` | B | `enroll:build_csr`, `ca:verify_csr` |
| B4 | `pki.issue` | B | `ca:bootstrap`, `ca:issue_leaf` |
| B5 | `pki.path` | B | `enroll:path_ca`, `enroll:check_enrolled_download`, `enroll:check_enrolled_health` |
| B6 | `sig.mldsa` | F (shared) | `ca:mldsa`, `enroll:mldsa` |
| B7 | `kem.hybrid` | D2 | `ca:kem_server`, `enroll:kem_client`, `enroll:kem_origin` |
| B8 | `tls.record` | D1 | `ca:record`, `enroll:record` |
| B9 | `tls.client` | D2 | `enroll:tls_client_ca`, `enroll:tls_client_origin` |
| B10 | `tls.server` | D2 | `ca:tls_server`, `enroll:tls_server_origin` |
| B11 | `http1.client` | E | `enroll:http_client` |
| B12 | `http1.server` | E | `ca:http_server`, `enroll:http_server_origin` |
| B13 | `cat.app` | F | `ca:authenticate`, `ca:dispatch`, `ca:signer`, `enroll:acme_client`, `enroll:health` |
| B14 | `transport.loopback` | F | `ca:socket`, `enroll:socket` |

**What each scenario requires.**

| Scenario | Required items | External checks (run by the launcher, OpenSSL 3.5.5) |
|---|---|---|
| `success` | all | `s_client` to `cat.test:P1` and to `example.test:P2`, both verifying against `root_R` with a hostname check; `verify` of the downloaded chain |
| `deny` | all except `ca:issue_leaf`, `ca:signer` (ACME), the two `check_enrolled_*`, every `*_origin` item and `enroll:health` | `s_client` to `cat.test:P1` |
| `lost_reply` | all except every `*_origin` item, `check_enrolled_health` and `enroll:health`. The recovery endpoint is `Recovered(D)` with `check_enrolled_download`. | `s_client` to `cat.test:P1`; `verify` of the recovered chain |

## The implications

| # | Implication | Kind | Owner | Rests on |
|---|---|---|---|---|
| I-1 | `Accepted(b)` ⇒ one fresh client connection κ to `example.test:P2` with `HandshakeComplete(f)`, I3 client conditions (a)–(d) on κ, and `check_enrolled(f.peer, D_P, K)` | ⇒m in P | D2 (TLS client), F (health driver) | D1's record and schedule contracts, I1, H-WRAP-VERIFY |
| I-2 | On κ: the HTTP client serialized exactly `GET /health` for `example.test:P2`. The bytes that reached its engine are exactly κ's in-order `AppData`. Its `Response(id, 200, b)` is associated with that request by the twin's `parse_response GET`. | ⇒m in P | E (engine, serializer round trip, response equation), D2 (AppData exactness), F (adapter both ways) | — |
| I-3 | `validate_server` returning `Ok p` ⇒ `specs.path.Valid` and the two `ok` CertIssue log entries over the exact TBS spans | ⇒m in P | B | H-WRAP-VERIFY |
| I-4 | **`Downloaded(D_P, K, O_P)`.** D_P is the leaf of the chain in the 200 body of P's POST-as-GET to `O_P`'s certificate URL, on a connection κ′ to `cat.test:P1`. κ′ satisfies I-1 and I-2's analogues, and its `ValidatedPeer` equals the pinned bootstrap leaf. **Origin.** `Installed(D_P)` configures the origin with exactly that chain. **The CSR.** P built it from `K` and finalized `O_P` once. **After a loss,** P's requests are exactly the recovery sequence. | ⇒m in P | F (enrollment driver), E, D2 | A-BOOT |
| I-5 | C's certificate resource answers 200 for order O only to O's owner, and only with C's committed DER chain for O | ⇒m in C | A (H6, H9), F (dispatcher: the store is the only source of certificate bytes) | — |
| I-6 | C's committed DER for O is `encode_cert(r.tbs, alg87, s)`, where `r` is O's unique reservation, `r.tbs = prepare_leaf(r.csr, intermediate, r.serial, …)`, `r.csr.der` is the CSR in the authenticated finalize for O, `r.csr.names = O.names`, and `r.csr.public ∉ known_keys`. The five counters for O are 1. | ⇒m in C | A (H1, H2, H5, H7, H11), B (`prepare_leaf`, `assemble`, encoding lemmas), F (signer protocol) | H-WRAP-SIGN for the log entry of `s` |
| I-7 | The finalize for O was an `AuthenticatedRequest`: `verify_jws` returned `Ok` with an `ok` Jws log entry under O's account key, over the received signing input, at O's advertised finalize URL, and its nonce was invalidated on receipt | ⇒m in C | C (`verify_jws`, `decode`), F (`authenticate`, `NonceStore`) | H-WRAP-VERIFY |
| I-R | **Root signing.** C's `RootKey` signs exactly two TBSs: the root's self-certificate and the intermediate (⇒m: the signer confines `RootKey`; the root serial domain). Under EUF-CMA, any TBS that verifies under `root_R`'s key is one of those two **messages**. pathLen 1 against 0, and `specs.path.Valid`, exclude the self-certificate's TBS. So a validated intermediate's **TBS, and with it its public key**, is C's intermediate's. The conclusion is about the TBS and key, not the certificate's exact DER. | ⇒m in C (confinement), ⇒p (the rest) | F, B | H-MLDSA-VERIFY, EUF-CMA of ML-DSA-87, A-KEY |
| I-8 | **Authentic download.** κ′'s CertificateVerify verified under the **pinned** bootstrap leaf key (I-4). Only C holds that key's seed (A-KEY), and H12 means no other `cat.test` credential is ever issued. Under EUF-CMA, the CertificateVerify input, which binds κ′'s transcript, was signed by C. TLS 1.3 under this profile then protects κ′'s application data. So the bytes P received on κ′ are bytes that C sent on that connection. With I-4 and I-5, `D_P` is C's committed DER for `O_P`. | ⇒p | programme (final review) | EUF-CMA of ML-DSA-65, TLS 1.3 handshake security, AEAD security, A-KEY |
| I-9 | **Possession.** An `ok` CertificateVerify entry under `K` on κ means that **the signed CertificateVerify input**, which binds κ's transcript, was signed by a holder of `K`'s seed. Only P holds it, and P signs only CertificateVerify inputs of its own origin connections. | ⇒p | programme | H-MLDSA-VERIFY, EUF-CMA of ML-DSA-65, A-KEY |
| I-D | **Deny.** Under `DenyAll`, H8 gives 0 for every order, so no committed ACME DER exists. Through I-5, no 200 comes from any certificate resource. P reaches `Installed` only through `Downloaded` (⇒m in P), and with I-8 it cannot obtain a download. A `PolicyResult` is accepted only as the configured policy's output on the stored `PolicyRequest` (⇒m in C, F). | ⇒m in C and in P, ⇒p via I-8 | A, F | — |
| I-L | **Lost reply.** C (H5, H6): the order stays `valid` with the same DER. P: after the loss, exactly the recovery sequence, and never a finalize. `Recovered(D)` requires `Downloaded`. With I-8, D is the committed DER. | ⇒m in C and in P, ⇒p via I-8 | A, F | — |

**How the implications give each conclusion of T5.**

| Conclusion | From |
|---|---|
| (1) Authenticated transport | I-1, I-2, I-3 |
| (2) Exact credential | I-1 (`check_enrolled` with `D_P` and `K`), I-4, I-8, I-5, I-6 |
| (3) One issuance | I-6, I-7, plus EUF-CMA and A-KEY for "signed by P" |
| (4) Possession | I-9 |

The evidence's fingerprint observations repeat the check of (2) on every run, at four points:
the commit, the download, the origin configuration, and the health client's validation.

**Where the mechanized part ends.**

- **The wrapper bridges.** Inside each I1 wrapper, H-WRAP-* (reviewed) connect a log entry to
  the primitive call. H-MLDSA-* then connect that call to FIPS 204.
- **The paper steps.** Every step marked ⇒p is a reviewed paper argument.
- **Outside every verdict.** Transport delivery and process launch are outside every verdict.

## Assumption ledger

**Bridges.** These are reviewed and tested, and named in every claims table that relies on them.

| Name | Statement |
|---|---|
| H-WRAP-VERIFY | In each `verify_*` wrapper of `rattle_http_shared`, the recorded `ok` is `is_ok()` of the one call `rattle_mldsa::ml_dsa_{65,87}::verify(entry.public, entry.message, [], entry.signature)` |
| H-WRAP-SIGN | Below capacity, each `sign_*` wrapper of `rattle_http_shared` makes exactly one call `sign_from_seed(seed, entry.message, [], rnd, out)`, with the key's own seed. On every return of that call the recorded `ok` is its `is_ok()`. If it returned `Ok`, the recorded signature and the returned `Sig65`/`Sig87` are exactly the bytes it wrote to `out`. If it returned an error, the entry records the signature `[]` and `ok = false`, and the wrapper returns that error mapped to `SignError`, never `LogFull`. (CR-3, F-CR5; at capacity the wrapper makes no call and returns `LogFull`, which is proved.) |
| H-WRAP-KEYGEN | Each role key's `public` is what `generate_key_pair(seed)` wrote for that key's own seed (the one call sits in `generate_*_from`) |
| H-TAKEONCE | `LogIds::take` and `IssuerIds::take` each succeed at most once per process (a run-time `TakeOnce` guard), so log ids and issuer ids never repeat within a process (CR-1, F-CR1) |

**Functional hypotheses.** Each says that an implementation equals its standard, for calls that
return. They are tested only, per the published READMEs.

| Name | Statement | Source |
|---|---|---|
| H-MLDSA-VERIFY | `verify(pk, M, [], σ)` returns `Ok` iff FIPS 204 ML-DSA.Verify(pk, M, σ, ctx = ε) accepts. Termination is not proved. | rattle-mldsa README: the top level has no functional contract |
| H-MLDSA-SIGN | When `sign_from_seed` returns `Ok`, it has written ML-DSA.Sign(sk(seed), M, ctx = ε) with randomness `rnd` (Algorithm 2). Termination is not proved. | same |
| H-MLDSA-KEYGEN | `generate_key_pair(seed)` is ML-DSA.KeyGen_internal(seed). Termination is not proved. | same |
| H-MLKEM | ML-KEM-768 KeyGen, Encaps and Decaps as wholes, and the hybrid's forwarding of them (`rattle-x25519mlkem768/README.md`). Termination is not proved. | rattle-mlkem and rattle-x25519mlkem768 READMEs |
| H-SHA256 | SHA-256 (JWK thumbprints and evidence fingerprints; SKIs use SHA-384) | Whatever C's rattle-sha2 extension proves. Tested until then. |
| H-AESGCM, H-HKDF | AES-256-GCM and the HKDF-SHA-384 schedule | D1's targets are proved. Each is tested until its claims table says otherwise. |
| (none) | SHA-384, HMAC-SHA-384, X25519 and SHA-3 | Proved in their repositories |

**Computational assumptions.** These are never proved here, and they are read in the usual way:
except with negligible probability, over fresh randomness.

- EUF-CMA of ML-DSA-65 and ML-DSA-87.
- IND-CCA of ML-KEM-768, and RFC 10024's combiner.
- AEAD security of AES-256-GCM within RFC 9846 §5.5's limits.
- HMAC and HKDF over SHA-384 as PRFs.
- Collision resistance of SHA-256 and SHA-384.
- The published security analyses of the TLS 1.3 handshake, for I-8. Phase 1 mechanizes conformance to the profile, not those analyses.

**Environment.**

| Name | Assumption | Used by |
|---|---|---|
| A-ENT | getrandom returns fresh, uniform and independent bytes. Fixture entropy is only in fixture runs. | Every computational step. Nonce freshness is a probabilistic premise. |
| A-CLK | `OsClock` is close enough to real time for the validity windows | Validity checks |
| A-TRANS | Loopback TCP delivers bytes in order or reports an error or EOF. **A-TRANS-PROGRESS**: later connections succeed. | Liveness only. Never authenticity. |
| A-RES | In-process resolution maps `cat.test` and `example.test` to 127.0.0.1 and this run's ports | Which socket is dialled. Identity comes from certificates. |
| A-KEY | A seed is never read outside its owning process (Rattle's machine model: no debugger, no foreign writes). Nothing is erased. | I-R, I-8, I-9, T5 (3) and (4) |
| A-BOOT | The run's private directory (0700) carries `root_R` and the bootstrap leaf from C to P unchanged, before P's first connection | I-1, I-4, I-8 |
| A-RUN | Per-run isolation: fresh ports, directories and entropy; no global trust store | All three theorems |
| A-LAUNCH | The acceptance launcher, Python and OpenSSL are trusted test code. The executables launched are those that Bazel built as the drivers' verdict targets. | Evidence attestation only. Never a theorem. |

**Rattle's trusted base** ([threat model at 3237c1496](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md)).

- **Trusted components.** AnTT's kernel, elaborator and caches; the front end; MIR semantics,
  the program logic and the standard library's contracts; the x86-64 and Linux model; the
  driver; the `rattle` executable's bootstrap, AnTT and musl; Bazel and the build rules.
- **Known holes that bind this programme.**
  - Stale caches.
  - Custom axioms: none are allowed.
  - Editing during a build.
  - Misleading contracts.
  - Unlinked libraries.
  - `Seen` and similar snapshots, which own nothing, so a proof by hand can choose them. They are
    never used as evidence (INTERFACES.md I1).
- **Outside every verdict.**
  - Resource-exhaustion aborts at any call.
  - The runtime's own memory, thread and wait calls.
  - Timing, memory use and side channels.
  - What a peer receives: I/O contracts describe system calls.
  - What a driver prints, which has no contract.

## What T5 does not claim

- **Domain control.** Challenge validation is simulated.
- **Uniqueness across restarts.** It holds within one issuer lifetime only.
- **Timing and secrets.** No constant time, and no erasure of secrets.
- **Progress.** Progress is tested, not proved.
- **Revocation.** None.
- **Conformance and interoperability.** No conformance to TLS, ACME, X.509 or HTTP beyond
  PROFILE.md's declared subset, and no interoperability beyond what the launcher's external
  checks record.
- **Wider acceptance.** Nothing about browser or WebPKI acceptance.

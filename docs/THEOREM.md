# The stage-5 composition theorem

**Frozen by Wave 0, 20 December 2026, revision 3. Change rulings CR-1, CR-3, CR-9, CR-10,
CR-11, CR-12 and CR-13(a) applied.** On 23 December 2026 CR-13(a) moved four HTTPS
observations to checked. The [component evidence](#component-evidence-on-23-december-2026)
and [assumption ledger](#assumption-ledger) distinguish the revisions behind each result.
The theorem statements, implication statuses and run-level hypotheses are unchanged.

CR-12 (21 December 2026) restates H-SHA256's source in the assumption ledger:
rattle-sha2 proves one-shot SHA-256 against its twin for inputs of at most 2^61 − 1 bytes, and the
twin is reviewed, not proved, against FIPS 180-4. CR-11 splits the boundary items' success
observations into proved and tested only. CR-9 (WORKSTREAMS.md) followed Astra's final reviews (REVIEWS.md,
`astra-final-2026-12-20`). It gives each implication a status at the final pins, with I-5 and
I-6 tested only. It names the open implementation refinements R-TLS-HIST and R-APP, on which
I-8, I-D, I-L, T5, T5-deny and T5-lost are conditional (I-9 on R-TLS-HIST). It states T5-lost's
prefix safety, names both of P's uses of `K` in I-9, adds H-TAKEONCE to T5's assumptions and
corrects H-WRAP-SIGN's capacity clause. CR-10 followed the re-review: it adds R-POLICY, on which
I-D and T5-deny are also conditional, and updates I-L and R-TLS-HIST to the revised code.
Revision 3 followed Astra's re-review (W0-R2). It pins the bootstrap leaf for CA connections,
reserves `cat.test`, separates `Downloaded`, `Installed` and `Recovered`, and corrects the
premises of the denial theorem and of progress. Revision 2 followed Astra's Wave 0 review
(W0-R1), with these main changes:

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
A-RUN, the bridges H-WRAP-* and H-TAKEONCE, and the hypotheses H-MLDSA-* and H-MLKEM. Assume the
open implementation refinements R-TLS-HIST and R-APP (assumption ledger, CR-9). Assume also the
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
   - Under EUF-CMA for ML-DSA-65 and A-KEY, that finalize was signed by P, **provided** `O_P`'s
     account key is the account key that P generated. That association of the order's account
     with P's key is a premise of this clause. No implication below establishes it yet: it is
     **Open**, owner F (CR-9).
4. **Possession.** Under H-MLDSA-VERIFY, EUF-CMA for ML-DSA-65 and A-KEY, the origin's
   CertificateVerify was produced by P, which holds `K`'s seed.

**T5-deny (safety).** Assume the same, and a run whose C is configured with `DenyAll`. Assume
also R-POLICY: the launch-selected policy is preserved across the run (assumption ledger,
CR-10). Then:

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

- **No second finalize.** P sends no further finalize for `O_P`.
- **Prefix safety.** After the loss, P's ACME requests in every run, interrupted or not, are a
  prefix of the recovery sequence: HEAD newNonce, then POST-as-GET of `O_P`, repeated, then one
  POST-as-GET of a certificate, and nothing after it. A run can stop inside the sequence: another
  lost reply during recovery stops the client (CR-9).
- **Exact recovery, only on `Recovered`.** If P reaches `Recovered(D)`, its requests after the
  loss are exactly the recovery sequence, and D is byte-identical to C's committed DER for
  `O_P`. A run that does not reach `Recovered` has prefix safety only.
- C's counters for `O_P` stay at 1.

**Progress (conditional, tested).** Assume additionally the following:

- every later loopback connection succeeds (A-TRANS-PROGRESS);
- every primitive call terminates **and succeeds**: no `RejectionSamplingError`, no hybrid
  failure outcome and no `LogFull`;
- no resource abort happens;
- every order and authorization is used within 1 h **of its creation**, measured from creation,
  not between steps.

Then the success run reaches `Accepted`, and the lost-reply run reaches `Recovered`. This is
**tested** on every acceptance run (⇒t). It is not proved. At the final review pins,
termination was open for both ML-DSA and ML-KEM. The ledger records which primitives
are now total. ML-DSA key generation, signing and the I1 wrappers still lack termination
proofs. A total call can still return a failure.

**Status at the final pins (CR-9, CR-10).** T5, T5-deny and T5-lost are **reviewed, conditional
on R-TLS-HIST and R-APP**, and T5-deny also on R-POLICY. Two things are kept apart.

- **The reviewed argument.** Given the implications as stated below, the conclusions follow by
  the paper steps I-R, I-8, I-9, I-D and I-L. Astra reviewed that argument in W0-R1 and W0-R2,
  and re-checked it at the final pins (`astra-final-2026-12-20`, composition findings 2, 9 and
  10). CR-9 corrected the text. The [re-review and final check](REVIEWS.md) examined
  successive fixes. Their verdicts apply to the revisions they read.
- **Its implementation premises.** I-1, I-2, I-4, I-5, I-6 and I-7 are **tested only** at the
  final pins, and R-TLS-HIST, R-APP and R-POLICY are open. The conclusions hold of the built
  programme only as far as those premises do. Published TLS 1.3 security analyses are cited for
  the protocol, not for this implementation.

## Component evidence on 23 December 2026

“Final pins” means the [revisions read by the final reviews](STATUS.md#revisions-the-reviews-read)
(`astra-final-2026-12-20`). The final reviews, re-review and final check each returned
**“Does not conform”** at their respective revisions. The [focused CAT reviews][reviews]
address individual contracts. They give no new programme verdict.

- The 21 December gate at rattle-cat `4104c40` used TLS `d565eac`. The 23 December
  [gate at `aa21c53`][gate] used the [21 December merge pins][pins], including ML-DSA
  `6982375` and TLS `d92678e`. The [CAT claims at `c5195f3`][cat] describe the dispatcher
  and adapter results below and the unchanged claims emitted by the drivers.
- The later 23 December command gate at [rattle-cat `7a95078`][repin] passed with
  [ML-DSA `eac8947`][verify] (public Verify) and [TLS `5427985`][wire] (`wire-run`).
  In order, `success`, `deny` and `lost_reply` passed 28, 19 and 22 checked items,
  both tested socket observations in each case and 5, 3 and 4 external checks.
  These passes leave the run-level hypotheses in place.

[repin]: https://github.com/mikekelly/rattle-cat/blob/7a950787720672963852f5cff30d10b5f2831150/MODULE.bazel

[reviews]: https://github.com/mikekelly/rattle-cat/blob/c5195f3aae03453b0de5c937113f72330e9b7864/docs/REVIEWS.md
[gate]: https://github.com/mikekelly/rattle-cat/blob/c5195f3aae03453b0de5c937113f72330e9b7864/docs/HANDOFF.md
[pins]: https://github.com/mikekelly/rattle-cat/blob/c5195f3aae03453b0de5c937113f72330e9b7864/docs/REPRODUCING.md#library-pins
[cat]: https://github.com/mikekelly/rattle-cat/blob/c5195f3aae03453b0de5c937113f72330e9b7864/docs/CLAIMS.md
[verify]: https://github.com/mikekelly/rattle-mldsa/blob/eac8947830fab2b43ca2c3da35cb9355e585bef8/docs/CLAIMS.md
[wire]: https://github.com/mikekelly/rattle-tls/blob/54279850c72e94258abe7ea7dd01ac2d3475ceb2/docs/CLAIMS.md

## Boundaries and scenario coverage

The launcher computes `boundaries` in the evidence from the **items** that each driver reports
crossing. An integration case passes only when every item that it requires was reported by the
right process, and that process was launched by the launcher from the pinned executable. At the
final pins some items were also credited on refusal paths (composition finding 3).
CR-9 through CR-11 distinguished the dispatcher's proved observations from six tested
adapter items. Under [I5](INTERFACES.md) and CR-13(a), an item can leave `ADAPTER_ITEMS`
only when a proved function computes the observation and its contract states what
success establishes. The required items per case are unchanged.

- **Dispatcher.** The implications for `authenticated`, `csr_verified`, transitions,
  signer runs and leaves are **Proved** within `dispatch`'s postconditions.
- **HTTPS.** Four items now use `crossed_by: checked` on attested runs. The following
  local implications are **Proved** by the [adapter contracts][adapter].
- **Sockets.** Only `ca:socket` and `enroll:socket` remain **Tested only** in
  `ADAPTER_ITEMS`, reported as `crossed_by: tested_adapter`.
- **Other items.** `crossed_by: checked` records a report from the owning, attested
  process. That label alone establishes no implication of T5.

| Items | Success condition | What follows |
|---|---|---|
| `ca:http_server`, `enroll:http_server_origin` | `ServerWrite::responded` returns true | The admitted bytes complete a request of the given method. The HTTP server is closed and the entire response queue has been acknowledged. The sent bytes equal the supplied response's serialization for that method. |
| `enroll:http_client` | `ClientRead::answer` returns `Some q` | The submitted request encoding is fully acknowledged. The client is `Done` and the parser reads `q` from the admitted bytes. |
| `enroll:health` | `ClientRead::health` returns true | The same client properties hold for a parsed response with status 200 and body `specs.HEALTH_BODY`. |

`Completes` and `Submitted` witness a request. Selecting `GET /health` on the intended
connection, associating that exchange with the peer's authenticated bytes in order,
and transcribing observations through `conn.rs` and the drivers remain **Tested only**.

[adapter]: https://github.com/mikekelly/rattle-cat/blob/c5195f3aae03453b0de5c937113f72330e9b7864/app/https/src/lib.rt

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

**Kind** gives the intended proof method. **Status** retains the run-level labels from
CR-9 and CR-10. The explanations use the [23 December evidence](#component-evidence-on-23-december-2026).
For the earlier gaps see the [pre-update theorem](https://github.com/mikekelly/rattle-http/blob/db9a61c1eaf11a0dce33649e9496be0790ca571a/docs/THEOREM.md).
A ⇒p row's "Rests on" lists the hypotheses it inherits, or the implication they come from.

| # | Implication | Kind | Status and scope | Owner | Rests on |
|---|---|---|---|---|---|
| I-1 | `Accepted(b)` ⇒ one fresh client connection κ to `example.test:P2` with `HandshakeComplete(f)`, I3 client conditions (a)–(d) on κ, and `check_enrolled(f.peer, D_P, K)` | ⇒m in P | **Tested only.** D2 proves completion facts over runs of its step contract. F's `ClientTls` tracks a client completion. Linking the received handshake messages to the completion on κ remains open (R-TLS-HIST). | D2 (TLS client), F (health driver) | D1's record and schedule contracts, I1, H-WRAP-VERIFY, A-BOOT; R-TLS-HIST |
| I-2 | On κ: the HTTP client serialized exactly `GET /health` for `example.test:P2`. The bytes that reached its engine are exactly κ's in-order `AppData`. Its `Response(id, 200, b)` is associated with that request by the twin's `parse_response GET`. | ⇒m in P | **Tested only.** E proves parsing, serialization and response association in the engine. F proves the read and write loop contracts and the local health check. R-APP must identify the request and associate the ordered bytes with this exchange on κ. | E (engine, serializer round trip, response equation), D2 (AppData exactness), F (adapter both ways) | R-APP |
| I-3 | `validate_server` returning `Ok p` ⇒ `specs.path.Valid` and the two `ok` CertIssue log entries over the exact TBS spans | ⇒m in P | **Proved, given H-WRAP-VERIFY** | B | H-WRAP-VERIFY |
| I-4 | **`Downloaded(D_P, K, O_P)`.** D_P is the leaf of the chain in the 200 body of P's POST-as-GET to `O_P`'s certificate URL, on a connection κ′ to `cat.test:P1`. κ′ satisfies I-1 and I-2's analogues, and its `ValidatedPeer` equals the pinned bootstrap leaf. **Origin.** `Installed(D_P)` configures the origin with exactly that chain. **The CSR.** P built it from `K` and finalized `O_P` once. **After a loss,** P's requests are a prefix of the recovery sequence, and exactly that sequence if P reaches `Recovered` (CR-9). | ⇒m in P | **Tested only.** Proved parts: F's client states (`Downloaded`, `Installed`, the pin, one finalize, the recovery prefix). Request–response association over sockets is the driver's, tested (R-APP); κ′ is as I-1 (R-TLS-HIST). | F (enrollment driver), E, D2 | A-BOOT; I-1 and I-2 for κ′; R-TLS-HIST, R-APP |
| I-5 | C's certificate resource answers 200 for order O only to O's owner, and only with C's committed DER chain for O | ⇒m in C | **Tested only.** Given `authed = Some(TCert k, a)`, a 200 response implies `served = Some k` by `certificate_only`. The dispatcher proves ownership by the authenticated account and the exact PEM chain of the committed leaf and intermediate (`certificate`). Routing and early or unauthenticated responses remain tested. | A (H6, H9), F (dispatcher) | — (the raw URL and status alone do not establish the classification) |
| I-6 | C's committed DER for O is `encode_cert(r.tbs, alg87, s)`, where `r` is O's unique reservation, `r.tbs = prepare_leaf(r.csr, intermediate, r.serial, …)`, `r.csr.der` is the CSR in the authenticated finalize for O, `r.csr.names = O.names`, and `r.csr.public ∉ known_keys`. The five counters for O are 1. | ⇒m in C | **Tested only.** For a present core and successful `Ca::committed(k)` lookup, `specs.I6` relates the model finalize and approval, stored CSR, reservation, preparation, one successful production and committed DER, with all five counters at 1. The model history is existential. Identifying that finalize with its authenticated dispatch remains open. | A (H1, H2, H5, H7, H11), B (`prepare_leaf`, `assemble`, encoding lemmas), F (signer protocol) | H-WRAP-SIGN for the log entry of `s` |
| I-7 | The finalize for O was an `AuthenticatedRequest`: `verify_jws` returned `Ok` with an `ok` Jws log entry under O's account key, over the received signing input, at O's advertised finalize URL, and its nonce was invalidated on receipt | ⇒m in C | **Tested only.** The per-dispatch proofs cover refusal isolation, exact JOSE refusal mapping, `Keys::of` account rows, the canonical authenticated target, the account's JWS entry and nonce invalidation. The history still has to identify the dispatch and its evidence for this finalize. | C (`verify_jws`, `decode`), F (`authenticate`, `NonceStore`) | H-WRAP-VERIFY |
| I-R | **Root signing.** C's `RootKey` signs exactly two TBSs: the root's self-certificate and the intermediate (⇒m: the signer confines `RootKey`; the root serial domain). Under EUF-CMA, any TBS that verifies under `root_R`'s key is one of those two **messages**. pathLen 1 against 0, and `specs.path.Valid`, exclude the self-certificate's TBS. So a validated intermediate's **TBS, and with it its public key**, is C's intermediate's. The conclusion is about the TBS and key, not the certificate's exact DER. | ⇒m in C (confinement), ⇒p (the rest) | **Reviewed** (the paper step; the confinement is by encapsulation, reviewed) | F, B | H-WRAP-SIGN (the root's two signing calls), I-3 (H-WRAP-VERIFY), H-MLDSA-VERIFY, EUF-CMA of ML-DSA-87, A-KEY |
| I-8 | **Authentic download.** κ′'s CertificateVerify verified under the **pinned** bootstrap leaf key (I-4). Only C holds that key's seed (A-KEY), and H12 means no other `cat.test` credential is ever issued. Under EUF-CMA, the CertificateVerify input, which binds κ′'s transcript, was signed by C. TLS 1.3 under this profile then protects κ′'s application data. So the bytes P received on κ′ are bytes that C sent on that connection. With I-4 and I-5, `D_P` is C's committed DER for `O_P`. That κ′'s held transcript and application keys are the connection's own is R-TLS-HIST. That the bytes P's HTTP client parsed are κ′'s authenticated application data is R-APP. | ⇒p | **Reviewed, conditional on R-TLS-HIST and R-APP** | programme (final review) | I-4 (A-BOOT) and I-1 for κ′ (H-WRAP-VERIFY: the `ok` TlsServerCv entry), I-5; H-MLDSA-VERIFY, EUF-CMA of ML-DSA-65, the published TLS 1.3 handshake analyses (for the protocol only), AEAD security, A-KEY, H12 (A); R-TLS-HIST, R-APP |
| I-9 | **Possession.** P signs two kinds of message with `K`, each through I1 under its own purpose: its CSR's CertificationRequestInfo (`CsrSelf`, in `build_csr`) and the server CertificateVerify inputs of its own origin connections (`TlsServerCv`, `sign_tls_cv`). The formats are distinguishable: a CertificationRequestInfo is DER and begins with the SEQUENCE tag 0x30, and a CertificateVerify input begins with 64 octets 0x20 (`specs.msg`). An `ok` `TlsServerCv` entry under `K` on κ (I-1) means that its signature verifies under `K` for **the CertificateVerify input**, which binds κ's transcript. Under EUF-CMA, a holder of `K`'s seed signed that input. Only P holds it, and the input is not a CertificationRequestInfo, so P signed it as the CertificateVerify input of one of its origin connections. | ⇒p | **Reviewed, conditional on R-TLS-HIST.** Which connection's transcript the input binds is R-TLS-HIST (through I-1). | programme | I-1 (H-WRAP-VERIFY), H-WRAP-SIGN (P's signing calls sign exactly the logged messages), H-MLDSA-VERIFY, EUF-CMA of ML-DSA-65, A-KEY; key typing (a `TlsLeafKey` reaches only `sign_csr` and `sign_tls_cv`) |
| I-D | **Deny.** Under `DenyAll`, H8 gives 0 for every order, so no committed ACME DER exists. Through I-5, no 200 comes from any certificate resource. P reaches `Installed` only through `Downloaded` (⇒m in P), and with I-8 it cannot obtain a download. A `PolicyResult` is accepted only as the configured policy's output on the stored `PolicyRequest` (⇒m in C, F). | ⇒m in C and in P, ⇒p via I-8 | **Reviewed, conditional on R-TLS-HIST, R-APP** (through I-8) **and R-POLICY** (CR-10). Preservation of the selected policy is proved for each `Ca`. Reuse of that instance across the run rests on inspection. I-5 remains tested only. | A, F | H8 (A); the dispatcher's configured-policy clause and H8 (F); R-POLICY; I-5; P's `Installed` guard (F); I-8 and its premises |
| I-L | **Lost reply.** C (H5, H6): the order stays `valid` with the same DER. P: after the loss, a prefix of the recovery sequence and never a finalize; exactly the recovery sequence if it reaches `Recovered(D)`. `Recovered(D)` requires `Downloaded`. With I-8, D is the committed DER. | ⇒m in C and in P, ⇒p via I-8 | **Reviewed, conditional on R-TLS-HIST and R-APP** (through I-8). P's side is the client's proved trace theorems (CR-10): `t5-lost` gives prefix safety, and `t5-recovered` gives, once P reaches `Recovered`, exactly the recovery sequence, with the final certificate URL bound to a `valid`-order reply in the trace that the client acted on (rattle-cat `app/client/specs/Trace.antt`); `fin-once` excludes a second finalize. | A, F | H5, H6 (A); the client's `t5-lost`, `t5-recovered` and `fin-once` (F); I-4, I-5; I-8 and its premises |

**How the implications give each conclusion of T5.**

| Conclusion | From |
|---|---|
| (1) Authenticated transport | I-1, I-2, I-3 |
| (2) Exact credential | I-1 (`check_enrolled` with `D_P` and `K`), I-4, I-8, I-5, I-6 |
| (3) One issuance | I-6, I-7, plus EUF-CMA and A-KEY for "signed by P", given the association of `O_P`'s account with P's key (CR-9) |
| (4) Possession | I-9, with I-1 |
| T5-deny | I-D |
| T5-lost | I-L |

The evidence's fingerprint observations repeat the check of (2) on every run, at four points:
the commit, the download, the origin configuration, and the health client's validation.

**Where the mechanized part ends.**

- **The wrapper bridges.** Inside each I1 wrapper, H-WRAP-* (reviewed) connect a log entry to
  the primitive call. H-MLDSA-* then connect that call to FIPS 204.
- **The paper steps.** Every step marked ⇒p is a reviewed paper argument. Its "Rests on" lists
  the hypotheses it inherits, or the implication they come from.
- **The open implementation refinements.** R-TLS-HIST and R-APP (the ledger) connect the
  concrete connections to the premises of I-1, I-2, I-4 and I-8. Until they are proved, every
  conclusion through those implications is conditional on them (CR-9). R-POLICY connects the
  launched policy to the dispatcher's, for I-D and T5-deny (CR-10).
- **Outside every verdict.** Transport delivery and process launch are outside every verdict.

## Assumption ledger

**Bridges.** Source review connects the wrapper contracts to the primitive calls.
The [shared claims](../shared/README.md#claims) and [CAT provider reviews][reviews]
give the scope of these checks.

- **H-WRAP-\*.** Reviewed in F-R1 (REVIEWS.md) at rattle-http `edd4e79`, whose shared code is
  `406fc52`: all 13 primitive calls hold, signing with the qualification that F-CR5 adopted.
- **The KeyGen refactor.** The one call moved to `generate_*_from` at `e8a4c65`, tested
  at `fbe939b`. On 23 December Astra reviewed all four roles at rattle-http `db9a61c`.
  With room, each seeded wrapper calls KeyGen once with the stored seed, keeps the public
  output and logs it. At capacity neither API generates a key. The entropy-taking API
  can also fail to draw a seed. The seed relation and call count rest on inspection.
  Only the seeded API's contract excludes `None` below capacity.
- **H-TAKEONCE.** Its guards were checked in the final composition review (finding 10).

| Name | Statement |
|---|---|
| H-WRAP-VERIFY | In each `verify_*` wrapper of `rattle_http_shared`, the recorded `ok` is `is_ok()` of the one call `rattle_mldsa::ml_dsa_{65,87}::verify(entry.public, entry.message, [], entry.signature)` |
| H-WRAP-SIGN | Below capacity, each `sign_*` wrapper of `rattle_http_shared` makes exactly one call `sign_from_seed(seed, entry.message, [], rnd, out)`, with the key's own seed. On every return of that call the recorded `ok` is its `is_ok()`. If it returned `Ok`, the recorded signature and the returned `Sig65`/`Sig87` are exactly the bytes it wrote to `out`. If it returned an error, the entry records the signature `[]` and `ok = false`, and the wrapper returns that error mapped to `SignError`, never `LogFull`. At capacity it makes no call (CR-3, F-CR5). What is **proved** at capacity is only the postcondition: `Err(LogFull)`, exactly then, with the log unchanged. That no signing call is made there is this bridge's reviewed call behaviour, not a theorem (CR-9). |
| H-WRAP-KEYGEN | Each role key's `public` is what `generate_key_pair(seed)` wrote for that key's own seed (the one call sits in `generate_*_from`) |
| H-TAKEONCE | `LogIds::take` and `IssuerIds::take` each succeed at most once per process (a run-time `TakeOnce` guard), so log ids and issuer ids never repeat within a process (CR-1, F-CR1) |

**Functional hypotheses.** Each row states what the programme uses for returning calls.
The sources distinguish implementation proofs against executable specifications (twins)
from review of those specifications against the standards. A library proof alone does
not discharge the wrapper bridges or change the hypotheses in CAT's emitted claims.

| Name | Statement | Evidence and limits |
|---|---|---|
| H-MLDSA-VERIFY | `verify(pk, M, [], σ)` returns `Ok` iff FIPS 204 ML-DSA.Verify(pk, M, σ, ctx = ε) accepts. | **Tested only** as a whole at [`6982375`][oldverify]. **Proved** and total against the twin at [`eac8947`][verify] for ML-DSA-65 and -87, all fixed-size keys and signatures and all byte messages and contexts. `Ok` corresponds to true, `VerificationContextTooLongError` to ⊥ and every other error to false. Twin agreement with FIPS 204 is **Reviewed** for the specified sizes when the samplers finish within 2^64 passes. |
| H-MLDSA-SIGN | When `sign_from_seed` returns `Ok`, it has written ML-DSA.Sign(sk(seed), M, ctx = ε) with randomness `rnd` (Algorithm 2). Termination is not proved. | **Tested only** as a whole at both [`6982375`][oldverify] and [`eac8947`][verify]. The proved limit of 814 attempts does not ensure the samplers terminate or that signing succeeds. |
| H-MLDSA-KEYGEN | `generate_key_pair(seed)` is ML-DSA.KeyGen_internal(seed). Termination is not proved. | **Tested only** as a whole at both [`6982375`][oldverify] and [`eac8947`][verify]. |
| H-MLKEM | ML-KEM-768 KeyGen, Encaps and Decaps and the hybrid's forwarding of them | **Proved** against the FIPS 203 twin at [ML-KEM `fbf0383`][kem] and [hybrid `c8c8d2d`][hybrid]. Both crates are total. The contracts include the encapsulation-key check and `dk_accepted`, which adds modulus checks on ŝ and t̂ to the decapsulation-key hash check. Twin agreement with FIPS 203 is **Reviewed** for correctly sized inputs and byte randomness when SampleNTT finishes within 2^64 steps. Equality of the two shared secrets remains **Tested only**. |
| H-SHA256 | SHA-256 (JWK thumbprints and evidence fingerprints; SKIs use SHA-384) | [rattle-sha2 `70a0029`][sha2], on `main` since `917a2f2` (CR-12). **Proved:** one-shot `sha2::sha256` computes the twin's SHA-256 (`fips180/specs/Sha256.antt`) for every input of at most 2^61 − 1 bytes, a precondition each caller proves; `sha2` is total. **Not proved:** that the twin is FIPS 180-4's SHA-256, which is **Reviewed** (line by line, and in C-R2), with 9 known answers proved by evaluation. Streaming SHA-256, HMAC-SHA-256 and SHA-224 are not ported. |
| H-AESGCM | AES-256-GCM | [D1][tls] proves total `seal` and `open` against the twin for 96-bit IVs, including refusals. Agreement with FIPS 197 and SP 800-38D is **Reviewed**. |
| H-HKDF | The profile's HKDF-SHA-384 schedule | [D1][tls] proves the total 1-RTT schedule without PSK against its twin, including Expand-Label and Derive-Secret refusals. Agreement with RFC 5869 and RFC 9846 is **Reviewed**. |
| (none) | SHA-384, HMAC-SHA-384, X25519 and SHA-3 | **Proved** against their twins in [SHA-2 `70a0029`][sha2], [X25519 `ea26aec`][x25519] and [SHA-3 `745f759`][sha3]. |

[oldverify]: https://github.com/mikekelly/rattle-mldsa/blob/69823756d10ff24c7a8e2e420477f68d9b54f634/docs/CLAIMS.md
[kem]: https://github.com/mikekelly/rattle-mlkem/blob/fbf0383b2637807169bbbc6c19354f45c2ae088e/docs/CLAIMS.md
[hybrid]: https://github.com/mikekelly/rattle-x25519mlkem768/blob/c8c8d2d246a15495bbecc78ee3558d9aa4800c10/docs/CLAIMS.md
[tls]: https://github.com/mikekelly/rattle-tls/blob/d92678ebffc75171feda600599b1ddb3b0c05630/docs/CLAIMS.md
[sha2]: https://github.com/mikekelly/rattle-sha2/blob/70a002959287cd83a1b39a1c555673dd54606d7e/docs/CLAIMS.md
[x25519]: https://github.com/mikekelly/rattle-x25519/blob/ea26aec2742b2e7912277d69ffac4de0197cc6a7/docs/CLAIMS.md
[sha3]: https://github.com/mikekelly/rattle-sha3/blob/745f7592404bb44cf12e1ea9e576c299af7a7482/docs/CLAIMS.md

**Provider contracts.** I-3 remains **Proved, given H-WRAP-VERIFY**. The I1 wrappers
are partial. [PKI `c397699`][pki] covers `validate_server`, `verify_csr`, `build_csr`,
`issue_by_root` and `issue_by_intermediate` for calls that return. The same qualification
applies to [JOSE `9c8db97`][jose] for `verify_jws` and `sign_jws`. Callers must associate
the log entries with the current operation.

- Successful preparers give serials of at most eight octets (`serial8`). Total `assemble`
  requires the matching Sign entry, numeric issuer id and recorded issuer key (`bound`).
  The `issue_by_*` functions check the role.
- Given the producer contracts, the leaf's name, a time inside both validities and room
  for two entries, `round-trip-producers` gives either a validated peer with both checks
  successful or `BadSignature` at the first failed check. Successful signing alone does
  not establish successful verification.

[pki]: https://github.com/mikekelly/rattle-pki/blob/c397699e8e8e5fb0b684b622d5660b69b40fd33e/docs/CLAIMS.md
[jose]: https://github.com/mikekelly/rattle-jose/blob/9c8db978c969e6a30785cb92b8c6140b9b7dd19c/docs/CLAIMS.md

**Open implementation refinements (CR-9, CR-10).** These are not hypotheses about the world. Each is a
theorem about this implementation that is not yet proved, and each conclusion that needs one
says so. The behaviour they describe is tested on every acceptance run (⇒t).

| Name | What must be proved | Component evidence and remaining gap on 23 December | Owner |
|---|---|---|---|
| R-TLS-HIST | **The concrete TLS connection's history.** For each client connection that the adapter runs from `Client::new` (κ and κ′): one transcript decomposition, ClientHello through client Finished, shared by `ValOk`, `CertEnd`, `CvOk` and `DoneOk`; the application keys as those of that transcript through the server Finished (I3 (4)); a named validation time, the `now` of the step that validated, in place of an existential one; and the link from the wire input that the engine consumed to its state and transcript. | [TLS `d92678e`][tls] proves one decomposition per role (`CHist`, `SHist`) with application secrets through server Finished over runs of the step contract. Client `Pm` includes `CFacts2` at `validated_at`, tied to the validating step by `validated-run`. F's `ClientTls` keeps the client role, configuration and log identity, at most one completion with `Pm`, and no early application data. The correspondence with the connection's received messages and outbound flights remains open even with `wire-run` below. | D, with F for the fold |
| R-POLICY | **Preservation of the launch-selected policy across the run (CR-10).** The policy that `ca` selected at launch (`DenyAll` for `deny`) is the configuration's policy at every step: `bootstrap`, `step_plain`, `resolve` and `dispatch` preserve it. | **Proved for each `Ca`.** The proved `launch` selects the policy by case. Bootstrap records it, `dispatch` preserves it through the internal steps, and `reach` and `Decides` constrain every `PolicyResult` in the model history. The driver's use of the same bootstrapped `Ca` throughout `app/ca/src/main.rs` rests on inspection. | F |
| R-APP | **The association of authenticated application bytes with HTTP on that connection.** The bytes E's engine received are exactly the connection's admitted `AppData` plaintexts, in order; the bytes TLS accepted to send are exactly E's output; and the request and its response are that connection's. | [TLS `d92678e`][tls] supplies `admits-run` and `sends`. [CAT][cat] proves read and write loop contracts and conditional byte accounting. Connecting all the ordered bytes and the request and response to one actual connection through `conn.rs` and the drivers remains **Tested only**. | F, with D for the exports |

- **Consequences.** I-1, I-2 and I-4 stay **tested only** until R-TLS-HIST and R-APP are
  proved. I-8, I-D, I-L, T5, T5-deny and T5-lost are **reviewed, conditional on R-TLS-HIST and
  R-APP**, and I-D and T5-deny also on **R-POLICY** (CR-10). I-9 is **reviewed, conditional on
  R-TLS-HIST**.

**Handshake input at [TLS `5427985`][wire].** For either role, `wire-run` relates the
consumed prefixes to the received handshake bytes and reassembly buffer through completion
if reached. Each step starts running, incomplete and outside `Connected`, and leaves the
engine running with writes open. Record splits, CCS and partial-message flags and choices of
read-state reset are witnesses. Matching the received segments to individual messages in the
completion witness, proving the handshake flight queue correspondence and giving an exact
functional step twin remain open. On the server, `complete_server` requires the server role
but `SFacts2` alone does not establish that field.

**Application data.** From a running, completed `Connected` engine, `admits-run` equates
ordered deliveries with admitted plaintexts over runs of the step contract. Record boundaries
and partial-message flags are existential. F's `ClientTls::step` preserves delivered bytes
through completion filtering and carries `EvAdmits`, the stopped-engine guarantee and
monotone completion. `received-run` composes the receive equation over step lists.
When TLS accepts a send and stays running, the offered HTTP prefix is sealed onto the
queue. The send counts agree modulo 2^64. These contracts still require the driver to
supply the corresponding event sequence.

**Remaining dispatcher and account obligations (F).**

- **I-5** needs authenticated certificate classification for every 200 at a raw
  certificate URL, including coverage of the early and unauthenticated paths.
- **I-6 and I-7** need each historical request linked to its concrete dispatch,
  verification log and nonce invalidation. The relation between the issued nonce and
  the response field, general rendering and clock call history also remain open.
- **T5 (3)** still assumes the account-key association. The CA's `account_key` links
  the JWS entry to A's key. P signs with one key and takes the account URL from the
  newAccount reply's `Location`. The proof must still link that field and A's account
  row to P's `jwk` and associate the received reply with P's request (R-APP).

**Computational assumptions.** These are never proved here, and they are read in the usual way:
except with negligible probability, over fresh randomness.

- EUF-CMA of ML-DSA-65 and ML-DSA-87.
- IND-CCA of ML-KEM-768, and RFC 10024's combiner.
- AEAD security of AES-256-GCM within RFC 9846 §5.5's limits.
- HMAC and HKDF over SHA-384 as PRFs.
- Collision resistance of SHA-256 and SHA-384.
- The published security analyses of the TLS 1.3 handshake, for I-8. They are cited for the protocol, not for this implementation: that this implementation meets their premises is R-TLS-HIST and R-APP. Phase 1 mechanizes conformance to the profile, not those analyses.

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
- **The implementation refinements.** R-TLS-HIST, R-APP and R-POLICY are open, and T5's
  conclusions are conditional on them as stated (CR-9, CR-10).
- **Revocation.** None.
- **Conformance and interoperability.** No conformance to TLS, ACME, X.509 or HTTP beyond
  PROFILE.md's declared subset, and no interoperability beyond what the launcher's external
  checks record.
- **Wider acceptance.** Nothing about browser or WebPKI acceptance.

# The stage-5 composition theorem

Frozen by Wave 0, 20 December 2026. This is the claim that phase 1 exists to establish, broken
into implications. Each implication is owned by one workstream and is either **mechanized** (a
proved Rattle program's verdict) or **composed on paper** (a reviewed argument over mechanized
results and named hypotheses). Without this decomposition, the workstreams could each prove
something respectable that nobody can join up (Astra review §2).

## The run

One run has two kinds of process, with private per-run state, and every socket is on
`127.0.0.1`:

- **C, the CA process.** It holds the root, intermediate and `cat.test` seeds, the ACME state
  and the HTTPS server for `cat.test:P1`.
- **P, the enrollment process.** It holds the account seed and the `example.test` leaf seed, the
  ACME client, the second HTTPS server `example.test:P2`, and the health client.

C writes the root certificate into the run's private directory before P starts. That is the
bootstrap channel, A-BOOT. Each process is a proved Rattle executable whose verdict covers it.

## The theorem

**T5 (success).** Assume A-ENT, A-CLK, A-TRANS, A-RES, A-KEY, A-BOOT, Rattle's trusted base, and
the hypotheses H-MLDSA-* and the computational assumptions below. Take any run in which P's
health client reports `Accepted(b)` for `GET https://example.test:P2/health`, with `b` the known
body. Then:

1. **Authenticated transport.** `b` is the plaintext of records received on a TLS connection
   whose `HandshakeFacts` are exactly the profile's: 0x0304, 0x1302, 0x11EC, 0x0905 and 0x0906,
   with ALPN `http/1.1` and SNI `example.test`. The connection's `ValidatedPeer` `p` is
   `validate_server(root_R, chain, example.test, now)`, where `root_R` is the root that C
   generated in this run. The server's CertificateVerify verified under `p.leaf_public` over
   this connection's transcript.
2. **Exact credential.**
   - `p.leaf_public` is the public key `K` that P generated for this enrollment. `K` differs from
     every account key and issuer key known to C.
   - `p.leaf_der` is byte-identical to the certificate that C committed for exactly one order
     `O`, whose identifiers are exactly `{example.test}`.
3. **One issuance.**
   - C's history for `O` has `sign_actions = signatures = commits = 1`.
   - The one `Sign` effect came from an authenticated `Finalize` request for `O`. That request was
     signed with `O`'s owning account key and sent to `O`'s advertised finalize URL with a
     single-use nonce.
   - It was issued under an `Approve` decision for that operation and a `VerifiedCsr` whose names
     are exactly `{example.test}` and whose key is exactly `K`.
4. **Possession.** Under H-MLDSA-VERIFY and the unforgeability of ML-DSA-65, the CertificateVerify
   in (1) was produced by a holder of `K`'s seed. Under A-KEY, that is P.

**T5-deny.** Take a run with the denying policy. For the order `O` it finalizes, C's history has
`sign_actions = signatures = commits = 0` and `O` is `invalid`. No certificate for `O` is
available from any resource, and P never starts the second server.

**T5-lost.** Take a run in which the finalize reply is lost after commit, injected at
`response_delivery`. Then P recovers by POST-as-GET of the order with a fresh nonce, and never by
another finalize. It downloads DER byte-identical to the certificate committed for `O`, and C's
counters for `O` stay at 1/1/1. A repeated finalize, if one is sent, gets `orderNotReady` (H10)
and changes nothing.

## Boundaries

The evidence reports, for each boundary that a run crosses, whether a fixture, an external
implementation or checked code crossed it (I5 `boundaries`). An integration case passes only
when every boundary that it requires was crossed by checked code. The acceptance harness in
rattle-cat enforces this.

| Id | Boundary | Owner | Required by |
|---|---|---|---|
| B1 | `jose.verify`: JWS envelope verification (C) | C | success, deny, lost |
| B2 | `acme.model`: `transition` and the history counters | A | all |
| B3 | `pki.csr`: `verify_csr` | B | all |
| B4 | `pki.issue`: `prepare_issue`, `assemble` and `bootstrap` | B | all |
| B5 | `pki.path`: `validate_server` and `check_enrolled` | B | all |
| B6 | `sig.mldsa`: the I1 wrappers over rattle-mldsa | F (shared) | all |
| B7 | `kem.hybrid`: rattle-x25519mlkem768 in the handshake | D2 | all |
| B8 | `tls.record`: AES-256-GCM, HKDF-SHA-384 and record protection | D1 | all |
| B9 | `tls.client` | D2 | all |
| B10 | `tls.server` | D2 | all |
| B11 | `http1.client` | E | all |
| B12 | `http1.server` | E | all |
| B13 | `cat.app`: authenticate, nonces, dispatcher, the HTTPS adapter and the enrollment driver | F | all |
| B14 | `transport.loopback`: real sockets on 127.0.0.1 | F | all |

## The implications

Here `⇒m` marks an implication that a named program's verdict mechanizes, and `⇒p` one that is
composed on paper and reviewed.

| # | Implication | Kind | Owner | Rests on |
|---|---|---|---|---|
| I-1 | `Accepted(b)` ⇒ `b` = in-order `AppData` of one TLS client connection after `HandshakeComplete(f)`, with `f` in the profile, `f.peer` = `validate_server(cfg.anchor, chain, example.test, now)`, the CertificateVerify verdict valid over `tls_cv(TH_cert)` with `f.peer.leaf_public`, and the server Finished verified | ⇒m in P | D2 (client contract), F (the health client consumes only `AppData`) | D1 record contract; I1 O1/O2; H-MLDSA-VERIFY for reading the verdict as FIPS 204 |
| I-2 | `validate_server` returns `Ok p` ⇒ `specs.path.Valid` with both issuer verdicts valid over the exact original TBS spans; `p.leaf_public` and `p.identity` are as stated in I2 | ⇒m in P | B | I1; H-MLDSA-VERIFY for reading the verdicts as FIPS 204 |
| I-3 | The health client's anchor is the root read from the bootstrap channel, its expected name is `example.test`, and its expected key is `K` (`check_enrolled`) | ⇒m in P | F | A-BOOT |
| I-4 | The leaf verifies under the intermediate key ⇒ C performed a `CertIssue` signing over exactly that leaf's TBS | ⇒p | programme (THEOREM review) | H-MLDSA-VERIFY, EUF-CMA of ML-DSA-87, A-KEY (the intermediate seed exists only in C) |
| I-5 | In C, every signing with the intermediate key is either a bootstrap signing, whose TBS names `cat.test`, or the execution of a `Sign(op, prepared)` effect for a reservation `r` with `prepared.tbs = r.tbs = prepare_issue(r.csr, …)` | ⇒m in C | F (`IssuerKey` is moved into the one signer, which accepts only `Sign` effects and bootstrap requests), A (H2), B (`prepare_issue`) | typing and ownership |
| I-6 | The leaf's SAN contains `example.test` (I-2), so it is not the bootstrap leaf. It is therefore `r.tbs` for an order `O` with `O.names = {example.test}`. | ⇒p, over I-2, I-5 and B's model | B | `specs.x509` injectivity of `encode_tbs` on names |
| I-7 | C emits certificate bytes only from committed certificates. Signature bytes flow only into `assemble`, then into the store. P installs on server 2 exactly the downloaded chain. So `p.leaf_der` = the committed DER for `O`. | ⇒m in C (the output paths), ⇒m in P (the configuration), and ⇒p for "the only signature over `r.tbs` is the committed one" | F, A (H5, H6) | SUF-CMA of ML-DSA-87 with H1 (one signing per order). Checked again in every run by fingerprint equality in the evidence. |
| I-8 | `O` committed ⇒ H7 holds for its one `Sign`, and H5 gives 1/1/1 | ⇒m in C | A | — |
| I-9 | The `Finalize` was an `AuthenticatedRequest` ⇒ `verify_jws` returned `Ok` with a valid verdict over the received signing input under `O`'s account key, at the advertised finalize URL, with a nonce consumed once | ⇒m in C | C (`verify_jws`), F (`authenticate`) | I1; H-MLDSA-VERIFY |
| I-10 | `VerifiedCsr.public` = the CSR's key, and C's `known_keys` excluded it. P built the CSR from `LeafKey.public = K`, and `check_enrolled` requires `p.leaf_public = K`. | ⇒m in C (B's `verify_csr`), ⇒m in P (the enrollment driver) | B, F | — |
| I-11 | The CertificateVerify in I-1 is valid under `K` ⇒ a holder of `K`'s seed signed this transcript | ⇒p | programme | H-MLDSA-VERIFY, EUF-CMA of ML-DSA-65, A-KEY |
| I-D | Deny ⇒ H8 (zero `Sign`), and no output path for an uncommitted certificate | ⇒m in C | A, F | — |
| I-L | A lost finalize reply ⇒ the order is still `valid` with the same `CertId` (H5, H6). P's recovery issues only POST-as-GET of the order. | ⇒m in C and in P | A, F | — |

Together, I-1 to I-11 give T5's four conclusions:

- (1) from I-1, I-2 and I-3;
- (2) from I-3, I-6, I-7 and I-10;
- (3) from I-8 and I-9;
- (4) from I-11.

Fingerprint equality is computed from actual bytes at both ends. It is the executable
cross-check on I-4, I-6 and I-7: C's committed DER, P's downloaded DER, the DER that P's health
client validated, and the SPKI equal to `K`.

## Assumption ledger

**Functional hypotheses.** These say that an implementation equals its standard. They are tested,
not proved. They come from the published READMEs and are named in every claims table that
depends on them.

| Name | Statement | Status (source) |
|---|---|---|
| H-MLDSA-VERIFY | `rattle_mldsa` `verify` returns `Ok` exactly when FIPS 204 Algorithm 3 accepts (M′ = 0 ‖ 0 ‖ M) | Tested only: ACVP, Wycheproof, OpenSSL 3.5. The kernels are proved, but the top level has no functional contract (rattle-mldsa README). |
| H-MLDSA-SIGN | `sign_from_seed` writes FIPS 204 Algorithm 2's signature. Its termination is not proved (rejection sampling, at most 814 attempts, bounded attempts proved). | Tested only (same) |
| H-MLDSA-KEYGEN | `generate_key_pair(seed)` is KeyGen_internal | Tested only (same) |
| H-MLKEM | ML-KEM-768 KeyGen, Encaps and Decaps as wholes, and the hybrid forwarding them correctly | Tested only. The kernels are proved. Termination of SampleNTT and its callers is not proved (rattle-mlkem and rattle-x25519mlkem768 READMEs). |
| H-SHA256 | SHA-256 for thumbprints and fingerprints | Whatever rattle-sha2's extension proves when C lands it. Tested until then. |
| H-AESGCM, H-HKDF | AES-256-GCM and HKDF-SHA-384 | D1's targets are **proved** against FIPS 197, SP 800-38D and RFC 5869 twins. Each is tested only until its claims table says otherwise. |
| (none) | SHA-384, HMAC-SHA-384, X25519, SHA-3 and SHAKE | Proved (rattle-sha2, rattle-x25519, rattle-sha3) |

**Computational assumptions.** These are the standards' security. They are never proved here.

- EUF-CMA and SUF-CMA of ML-DSA-65 and ML-DSA-87.
- IND-CCA of ML-KEM-768, and the security of RFC 10024's concatenation combiner.
- AEAD security of AES-256-GCM within RFC 9846 §5.5's limits.
- HMAC and HKDF over SHA-384 as PRFs.
- Collision resistance of SHA-256 and SHA-384 (transcript hashes, thumbprints, fingerprints).
- The published analyses of TLS 1.3's handshake. Phase 1 mechanizes conformance to the profile, not the protocol's security proof.

**Environment.**

| Name | Assumption | What depends on it |
|---|---|---|
| A-ENT | `OsEntropy` (getrandom) returns fresh, uniform and independent bytes. Fixture entropy is used only in fixture runs and is declared in `run.fixture`. | Key, nonce, share and `rnd` freshness: every security conclusion. Not functional correctness. |
| A-CLK | `OsClock` is close enough to real time for the validity windows. It is not monotonic by proof. | Validity checks mean what they say |
| A-TRANS | Loopback TCP delivers bytes in order or reports an error or EOF | Liveness only. Authenticity in T5 does not rely on the transport. |
| A-RES | In-process resolution maps `cat.test` and `example.test` to `127.0.0.1` and the run's ports | Which socket is dialled. Identity comes from certificates, so a wrong mapping fails closed. |
| A-KEY | A seed is never read outside its owning process. Rattle's machine model assumes no debugger and no foreign writes to memory. No erasure is claimed. | I-4, I-11 and T5 (4) |
| A-BOOT | The run's private directory (0700) carries the root certificate from C to P unchanged, before P's first connection | I-3 |
| A-RUN | Per-run isolation: ports, state and temp directories. No global trust store is touched. | Fresh runs |

**Rattle's trusted base** ([threat model at 3237c1496](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md)).

- **Trusted components.** AnTT's kernel, elaborator and caches; the front end (source to MIR); MIR semantics, the program logic and the standard library's contracts; the x86-64 and Linux model; the driver; the `rattle` executable's bootstrap, AnTT and musl; Bazel and the build rules.
- **Known holes that bind this programme.**
  - Stale caches: expunge after moving libraries.
  - Custom axioms: none are allowed.
  - Editing during a build: never edit during one.
  - Misleading contracts: each claims table reviews its contracts' wording.
  - Unlinked libraries: a contract counts only in a proved program, here the drivers P and C.
- **Outside every verdict.**
  - An abort for lack of a resource is allowed at any call, and the backend theorem leaves out the runtime's own memory, thread and wait calls.
  - Rattle makes no claim about timing, memory use or side channels.
  - I/O contracts describe system calls, not what a peer receives.
  - What a driver prints has no contract. Tests check its output.
- **The Python harness.** It is test code. Its verdicts are test results, outside the theorem.

## What T5 does not claim

- **Domain control.** Challenge validation is simulated.
- **Uniqueness across restarts.** It holds within one issuer lifetime only.
- **Timing and secrets.** No constant time, and no erasure of secrets.
- **Termination.** Signing and ML-KEM termination are not proved. T5 is a safety statement about runs that reach `Accepted`.
- **Conformance and interoperability.** No conformance to TLS, ACME, X.509 or HTTP beyond the profile, and no interoperability beyond what the evidence's `external_checks` record.
- **Wider acceptance and confidentiality.** Nothing about browser or WebPKI acceptance, or the confidentiality of application data. Confidentiality would need the computational analysis that is listed above as assumed.

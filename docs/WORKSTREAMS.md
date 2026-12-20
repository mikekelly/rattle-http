# Workstreams

Frozen by Wave 0, 20 December 2026. There are seven workstreams. Each lead is an Opus 5.5 lead
at extra-high effort, writes its own plan, has that plan reviewed by Astra before executing, and
gets a conformance review on a fixed revision at the end. These documents are the shared
starting point. Read them before planning: PROFILE, INTERFACES, THEOREM, ACME, MANIFEST and
CONVENTIONS.

## Changes affecting running workstreams

Newest first. Each entry names the document, the section, and the workstreams that must act.

**W0-1 (20 Dec, Wave 0 freeze): for D, which is running D1 in `~/code/rattle-tls`.** Nothing in
the frozen package changes D1's plan (`rattle-tls/docs/PLAN.md`). The following are frozen
**consistently with it**, and D1 should treat them as programme decisions rather than local ones.

1. **Records** (PROFILE.md "Records").
   - Senders use padding 0, so `seal(.., padding = 0)` in phase 1, and fragments of at most 2^14.
   - The sender refuses at seq ≥ 2^24 (`KeyLimit`). Phase 1 has **no KeyUpdate**: D2 closes the connection with `close_notify` instead. `next_traffic_secret` may exist but is unused.
   - The receiver checks 2^14 + 256 before decryption and 2^14 + 1 for the inner plaintext.
   - One unprotected CCS of value 0x01 is dropped before the peer's Finished. This is a D2 rule, and `split_record(protected = false)` must therefore pass type 20 up.
2. **The pin set** (CONVENTIONS.md "Pin set") is exactly the set that rattle-tls already uses. No change.
3. **Crate names.** D1's names are registered as they are in CONVENTIONS.md.
4. **For D2, later.**
   - CertificateVerify signing and verification go **only** through I1's `sign_tls_cv` and `verify_tls_cv` in `rattle_http_shared`, never by calling `rattle_mldsa` directly.
   - Chain validation is I2's `validate_server`, which returns `ValidatedPeer`.
   - The engine shape is I3.
   - Handshake message bodies are at most 32,772 bytes. The certificate list has exactly two entries.
   - ALPN `http/1.1` and SNI are required. KeyUpdate is `unexpected_message`.
5. **Slice.** D keeps cores **16-23**. Use `rattle-http/tools/slice-lock 16-23 -- bazel …` so that the slice is never shared.

## Overview

| WS | Repo | Scope | Provides | Consumes | Wave | Slice |
|---|---|---|---|---|---|---|
| **A**: ACME lifecycle | `rattle-cat` (`acme/`) | Twin and checked transition function for accounts, orders, authorizations, challenges, reservations and signing completions. The H1–H10 history invariants. | I4 | I0/I1 types; I2 `VerifiedCsr`, `PreparedCertificate`, `prepare_issue` and `assemble` (abstract in the twin, B's later) | 1 | 8-15 |
| **B**: PKI and issuance | `rattle-pki` | Strict DER, X.509 and PKCS#10 subset twin; `verify_csr`, `prepare_issue`, `assemble`, `bootstrap`, `validate_server` and `check_enrolled` | I2 | I0/I1 | 1 (read-only design pass), 2 (build) | 24-31 |
| **C**: JOSE and codecs | `rattle-jose`, plus a `sha256` worktree of `rattle-sha2` | SHA-256 one-shot (HACL*), base64url and PEM (Verilith `text`), bounded JSON, AKP JWK, RFC 9964 thumbprint, `verify_jws` and `sign_jws` | JOSE result (`JwsVerified`), codecs | I0/I1 | 3 | 8-15 after E's first milestone |
| **D1**: TLS crypto substrate | `rattle-tls` | AES-256-GCM, HKDF-SHA-384 key schedule, record protection | record and schedule contracts to D2 | rattle-sha2 | 0 (**running**) | 16-23 |
| **D2**: TLS peers | `rattle-tls` | Restricted client and server engines, negotiation, reassembly, authentication, Finished and closure | I3 (TLS), `HandshakeFacts` | D1, I1, I2 `validate_server`, rattle-x25519mlkem768 | 3 | 16-23 |
| **E**: HTTP/1.1 | `rattle-http1` | Request and response twin, incremental engines (client and server) and serialization | I3 (HTTP) | `DnsName` (Host) | 2 | 8-15 |
| **F**: CAT integration and evidence | `rattle-cat` (`app/`, `evidence/`, `acceptance/`) and `rattle-http/shared` | The I0/I1 crate; the harness; nonces, `authenticate` and the dispatcher; the HTTPS adapter; the `ca` and `enroll` drivers; the two-server scenario; evidence | I0, I1, I5, the HTTPS adapter | everything | 1 (shared crate, harness), then 3–4 | with A's slice; any free slice in Wave 4 |

**Concurrency.** At most three heavy builds at once.

- Wave 1 runs two of them, A and D1, while B designs read-only.
- Wave 2 runs three: B, D, and E once A's model milestone lands.
- Wave 3 runs three: C, D2 and B.
- Wave 4 is F's integration and the remaining proof work.

A and F share one lead and one checkout, with coordinated ownership of separate packages
(Astra §4). D1 and D2 have one design owner and separate milestones.

**Ordering rules.**

- **B before C.** B is the critical dependency: the first offline mixed chain is the
  programme's earliest real checkpoint (Astra §5), so it is not delayed behind JOSE or HTTP.
- **D2 needs both D1 and B.** It starts when D1's M1–M4 are done and B's `validate_server`
  signature exists. Its contract can be compiled against before B's proofs close.

## Day-one view

| Work | Can start |
|---|---|
| A's lifecycle twin; F's shared crate and harness | now (Wave 1) |
| B's DER, CSR and path twins | now, read-only design. It builds in Wave 2. |
| D1 | running |
| E's framing twin | Wave 2 |
| C's SHA-256 and base64 | Wave 3, or earlier into a free slice |
| D2's message and state twins | after D1 M4 |
| Authenticated ACME in memory (stage 3) | after A, B and C's contracts are executable |
| End-to-end TLS authentication | after B's `validate_server` and D1 |
| Socket-level CAT (stage 5) | after every acceptance-critical path |

## Briefs

Each brief is the minimum that a cold lead needs, beyond the frozen documents. Every lead:

- holds the **Implementing** role with lead responsibilities, at Senior level;
- plans, then has the plan reviewed by Astra (CONVENTIONS.md "Astra reviews"), then executes;
- owns its repository's claims table, mandatory planted bugs and handoff;
- commits locally with `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`;
- never pushes;
- never edits a frozen document. Changes go through the change procedure.

### A: ACME lifecycle (Wave 1, `rattle-cat/acme`, slice 8-15)

**Why.** A defines the programme's meaning of "issued once". At-most-one *outstanding*
operation is weaker than at-most-one *issuance* (Astra §3). The proof must count signing
actions, signatures and commits separately, because counting stored certificates can hide a
duplicate signing.

**Scope.**

- An independent AnTT twin of the I4 state machine and of ACME.md's table and injection points.
- A Rattle `transition` proved to refine the twin.
- H1–H10 proved over every finite input sequence of the twin.
- A checked driver that runs the success, deny, overlapping-finalize, lost-reply, uncertain and expiry traces.
- `VerifiedCsr`, `PreparedCertificate` and the signer are abstract parameters in the twin. In the implementation they are B's types, through `rattle_http_shared` stubs until B lands.

**First milestone.** The twin, with H1, H5 and H8 proved, and the three acceptance traces running
in the driver over fixtures.

**Phase-1 exit criteria.**

- H1–H10 are proved. The refinement is proved.
- The mandatory plants are recorded.
- The `badNonce` retry equivalence is proved.
- The claims table is complete. The Astra conformance review has been run and its findings dispositioned.

**Traps.**

- The serial domain includes bootstrap issuance.
- The finalize dispatcher passes the `VerifiedCsr` in, and the transition must re-check names and key against current state.
- `Uncertain` must never re-sign.
- Do not model nonces here. They are F's `NonceStore`.

**Holds.** Do not promise idempotent newOrder.

### B: PKI and issuance (Wave 1 design, then Wave 2, `rattle-pki`, slice 24-31)

**Why.** TLS and enrollment can be proved only if validation returns an authenticated key with
its provenance, not a Boolean (Astra §7). The CA's only promise is that it signs exactly the TBS
that the profile and the reservation determine.

**Scope.**

- **The twin.** The DER subset twin: exact lengths, minimal encodings, every byte consumed, the signed span preserved. Then the X.509 and PKCS#10 profile twins from PROFILE.md "PKI profile".
- **The functions.** `verify_csr`, `prepare_issue`, `assemble`, `bootstrap`, `validate_server` and `check_enrolled`, as in I2. ML-DSA goes only through I1.

**First milestone.**

- Exact signed-span extraction, proved.
- An **offline mixed chain**: root and intermediate ML-DSA-87, leaf ML-DSA-65, generated by B's proved driver. It must be validated by OpenSSL 3.5.5 (`openssl verify`, `openssl req -verify`, `openssl x509 -text`) and by B's own `validate_server`.
- An OpenSSL-generated chain validated by B's driver. The Wave 0 recipe is in PROFILE.md "Worst-case sizes".

**Phase-1 exit criteria.**

- Every I2 contract is proved, with O1 and O2 proved and O3 under H-MLDSA-*.
- All of these are refused, each with its `CsrError` or `ValidationError` kind:
  - a CSR for a different name, a wrong signature, a requested CA extension, a CSR key equal to an account key;
  - an expired chain, a wrong anchor, a wrong DNS name, an unknown critical extension, a three-certificate chain.
- Sizes are within the limits.
- The mandatory plants are recorded. The Astra review is done.

**Traps.**

- **rattle-x509's contracts.** `CanonicalDerLength` is too weak (MANIFEST.md). Use its techniques only.
- **The ML-DSA-87 key size.** RFC 9881 Appendix A says 2602, a typo. The correct value is 2,592.
- **The empty subject** requires a critical SAN.
- **Names.** Compare Names byte for byte.

**Holds.** Composite issuance is phase 2.

### C: JOSE and codecs (Wave 3, `rattle-jose` and the `rattle-sha2` `sha256` worktree)

**Why.** The account is authenticated only if verification uses the *original* encoded components
and the exact advertised URL, and only if the decision consumes the verdict.

**Scope.**

- **SHA-256.** One-shot SHA-256 in a `sha256` branch worktree of rattle-sha2, ported from the HACL* source already in `third_party/libcrux/sha2-hacl.rs`. Prove it against a FIPS 180-4 / HACL* twin with the 2^61 − 1-byte bound. Never merge it to `main` or publish it without Mike.
- **Codecs.** base64url and PEM from Verilith `text` (scalar). The bounded JSON subset.
- **Keys and verification.** The AKP JWK; the thumbprint; `verify_jws` as in INTERFACES.md; `sign_jws` for the client. JOSE stays pure: no nonce store and no account lookup beyond the `KeyLookup` parameter.

**First milestone.** The RFC 9964 §6 thumbprint vectors, computed independently with Python
hashlib over the specified bytes, and original-byte JWS verification.

**Phase-1 exit criteria.**

- `verify_jws` and its O1/O2 are proved.
- Each of these is refused: a duplicate member, `jwk` together with `kid`, a wrong `url`, a non-canonical base64url, `priv`, `b64` or `crit`, and a POST-as-GET distinguished from `{}`.
- JWS signatures cross-checked with OpenSSL's ML-DSA-65 over the signing input.
- SHA-256's claims table. The mandatory plants are recorded. The Astra review is done.

### D1: TLS crypto substrate (running, `rattle-tls`, slice 16-23)

**Status.** Running to its own plan (`rattle-tls/docs/PLAN.md`, milestones M1–M4). The frozen
package confirms that plan: see W0-1 above.

**Exit criteria.**

- M1–M4 are proved against the FIPS 197, SP 800-38D and RFC 9846 twins.
- CAVP and Wycheproof AES-GCM vectors pass, and so do the key-schedule vectors from tls13.xargs.org.
- A full-size, fragmented server flight is sealed and opened.

### D2: TLS peers (Wave 3, `rattle-tls`, slice 16-23)

**Why.** T5 (1) is the client contract in I3. It is easy to finish a state machine whose
handshake "works" while CertificateVerify is checked over the wrong transcript, or while
application data is accepted early.

**Scope.**

- **Engines.** Client and server engines per I3, with handshake reassembly across records and multiple messages per record.
- **Profile enforcement** exactly as in PROFILE.md.
- **Authentication.** `HandshakeFacts` from actual messages. CertificateVerify through I1. `validate_server` from B.

**First milestone.** A fixed-profile handshake model and checked message transitions.

**Phase-1 exit criteria.**

- **Proved.** The I3 client and server contracts.
- **Handshakes that must work.** Rattle client to Rattle server, Rattle client to `openssl s_server`, and `openssl s_client` to Rattle server, all with the full-size ML-DSA chain over the fragmented flight, bound to 127.0.0.1.
- **Handshakes that must fail** with the stated alert: a classical-only peer, a 0x1303-only peer, no 0x0906 in `signature_algorithms_cert`, a wrong anchor, a wrong DNS name, and KeyUpdate.
- The mandatory plants are recorded. The Astra review is done.

**Traps.**

- The CertificateVerify context string goes inside the message, and the FIPS 204 ctx is empty.
- OpenSSL as a client sends CCS and a 32-byte session id.
- A handshake message must not span a key change.

### E: HTTP/1.1 (Wave 2, `rattle-http1`)

**Why.** CAT depends as much on response framing and association as on request parsing
(Astra §9).

**Scope.**

- **The twin.** An independent twin of PROFILE.md "HTTP/1.1 profile", from RFC 9110 and RFC 9112, with every strict choice cited by section.
- **The engines.** Client and server I3 engines, and serialization.
- **The partition theorem** (INTERFACES.md I3).

**First milestone.** Checked request and response framing, including HEAD, 204, EOF and suffix
preservation.

**Phase-1 exit criteria.**

- The partition theorem and suffix preservation are proved, as is "errors never dispatch".
- Each limit is tested on both sides of its boundary.
- Every split of the fixtures, EOF at every position, and concatenated messages are tested. A truncated body at real EOF is tested separately from concatenated complete messages (Astra §9).
- Compatibility is checked against Python's `http.client` and `http.server` on loopback, recorded as compatibility evidence only.
- The mandatory plants are recorded. The Astra review is done.

**Holds.** No chunking, persistence, layers or proxy.

### F: CAT integration and evidence (Wave 1 shared work, then Waves 3–4, `rattle-cat`)

**Why.** F owns the claim that the composition holds: actual authenticated bytes, the actual
issuance decision and the actual presented credential, with every remaining assumption visible.

**Wave 1 scope.**

- Create `rattle-http/shared` (`rattle_http_shared`) exactly per INTERFACES.md §0–I1, with its proved driver and a test that a wrapper ignoring the primitive's result is caught.
- Keep the harness and evidence v1 in step with A's traces.

**Waves 3–4 scope.**

- `NonceStore`, `authenticate` and the dispatcher, with "no protected action after refusal" proved.
- The HTTPS adapter.
- The `ca` and `enroll` drivers. The `ca` driver owns `IssuerKey`, which only `Sign` effects and bootstrap may use (I-5).
- Fault injection.
- The documented one-command run: `acceptance/run.py --provider command`.

**First milestone (already met by Wave 0).** Executable trace fixtures and evidence validation.

**Phase-1 exit gate.** Three fresh runs pass, `success`, `deny` and `lost_reply`, each with
**every** boundary B1–B14 crossed by checked code. Each run also needs:

- **External checks.** `openssl s_client` against both servers, and `openssl verify` of the issued chain.
- **Evidence.** It validates against schema v1, with no excluded material.
- **The final review.** A final programme-wide Astra conformance review on fixed revisions.

## Handoff (every lead)

At each handoff, leave the following in the repository's README or `docs/HANDOFF.md`:

- the exact command that reproduces the last result;
- the first open proof obligation and its file;
- any profile change requests;
- the next smallest useful claim.

Expunge finished output bases.

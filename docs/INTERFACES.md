# Frozen interfaces I0–I5

Frozen by Wave 0, 20 December 2026.

- **What is frozen.** The semantic contracts and the ownership rules. A change goes through
  [CONVENTIONS.md, "Changing a frozen document"](CONVENTIONS.md#changing-a-frozen-document).
- **What is not.** Each lead chooses internal representations, proof tactics and exact Rattle
  spellings. The sketches below are in Rattle syntax with `ensures` in AnTT-like notation. They
  fix **what** a contract states, not how it is spelled. A lead may strengthen a contract
  freely. Weakening one is a change to this document.

The governing rule comes from Astra's review §2. A checked program can call the right function
with valid arguments and still decide wrongly about its result. So every cryptographic boundary
has three obligations, and every interface below says who discharges each:

| | Obligation | Default status |
|---|---|---|
| O1 | The right inputs are built and the right key is selected | **Proved** in the consumer |
| O2 | The primitive's actual result decides the protocol decision | **Proved** above the I1 wrapper. **Reviewed and tested** inside the wrapper's one call, until the primitive has a functional contract. |
| O3 | The primitive is mathematically correct | **Named hypothesis**, inherited from the crypto repository's README ([THEOREM.md, "Assumption ledger"](THEOREM.md#assumption-ledger)) |

A `verified: bool` handed to a proved state machine discharges none of these. A decision
consumes a **verdict value** whose construction records what was checked.

## Who provides and who consumes

| Interface | Provider (workstream, crate) | Consumers |
|---|---|---|
| I0 shared types and I1 signatures | F creates `rattle_http_shared` in `rattle-http/shared/` at the start of Wave 1, exactly as specified here | A, B, C, D2, E (`DnsName` only), F |
| I2 PKI | B, `rattle-pki` | A (`VerifiedCsr`, `PreparedCertificate`), D2 (`validate_server`), F (bootstrap, enrollment check) |
| I3 engines | E (HTTP/1.1), D2 (TLS), F (the adapter) | F |
| I4 ACME model | A, `rattle-cat/acme` | F (binding, dispatcher, evidence) |
| I5 evidence | F, `rattle-cat/evidence` (schema v1 is in rattle-cat now) | every run, the acceptance harness and the final review |
| D1 record and key-schedule contracts | D1, `rattle-tls` | D2 only. Internal to D. Its contract lives in rattle-tls's `docs/PLAN.md` and must satisfy [PROFILE.md](PROFILE.md#tls-13-both-handshakes-and-every-connection-in-a-run). |

## 0. Shared types (`rattle_http_shared`)

There is one small crate, because three things would otherwise be defined three times and
drift: the DNS name type, the typed ML-DSA keys and verdicts, and the signed-message
constructors. It is a Bazel module at `rattle-http/shared/`. Its specs are in AnTT and its code
is a thin Rattle layer over `rattle_mldsa`. It holds nothing else. In particular it has no
protocol logic and no ACME, X.509 or TLS types.

```rust
// rattle_http_shared::dns
pub struct DnsName { bytes: Vec<u8>, ghost ok: { specs.dns.Canonical bytes } }
pub fn dns_name(b: &[u8]) -> Option<DnsName>
    ensures { result ≡ Some n ↔ specs.dns.Canonical b.now }   -- PROFILE.md "DNS names"
    ensures { result ≡ Some n → n.bytes ≡ b.now }
pub fn eq(a: &DnsName, b: &DnsName) -> bool   ensures { result ≡ eqb a.bytes b.bytes }
pub struct DnsNameSet { names: Vec<DnsName>, ghost sorted_unique: { .. } }  // phase 1: length 1
```

`specs.dns.Canonical` is total on bytes. It holds for lower-case ASCII LDH, labels of 1 to 63
octets, at least two labels and at most 253 octets, with no trailing dot and no `*`. The crate
ships known-answer theorems for it, including `cat.test`, `example.test`, refusals of
upper-case, empty labels and 64-octet labels, and the 253/254 boundary.

```rust
// rattle_http_shared::keys. Exact lengths are in the types, and fields are private.
pub struct Public65([u8; 1952]);  pub struct Public87([u8; 2592]);
pub struct Sig65([u8; 3309]);     pub struct Sig87([u8; 4627]);
pub struct AccountKey { seed: [u8; 32], public: Public65 }   // ML-DSA-65, JWS only
pub struct LeafKey    { seed: [u8; 32], public: Public65 }   // ML-DSA-65, CSR + TLS CV only
pub struct IssuerKey  { seed: [u8; 32], public: Public87 }   // ML-DSA-87, TBS only (root, intermediate)
pub fn account_key(seed: Seed32) -> AccountKey   // and leaf_key, issuer_key. Public = KeyGen_internal(seed).
pub struct Seed32([u8; 32]);  pub struct Rnd32([u8; 32]);    // only `entropy` (below) makes these in live code
```

**Roles are types.** A role key can be passed only to its own purpose's functions. So "the JWS
was signed with the leaf key" does not type-check, and O1's key selection holds by typing.
Runtime inequality of public keys across roles is still checked where it matters: at bootstrap,
and in `verify_csr` (I2).

## I1. Role-specific signing and verification

There is one function per purpose. Each builds the signed message itself from structured inputs,
so no caller can hand arbitrary bytes to a purpose. `Purpose` never adds bytes to the message.
The FIPS 204 context is always empty (RFC 9881 §3, RFC 9964, draft-ietf-tls-mldsa-06 §3.2).

| Purpose | Key | Message M (the input to ML-DSA.Sign/Verify, ctx = empty) |
|---|---|---|
| `Jws` | `AccountKey` / `Public65` | ASCII(original `protected`) ‖ `.` ‖ ASCII(original `payload`), as received (RFC 7515 §5.2) |
| `CsrSelf` | `LeafKey` / `Public65` | the original DER of `CertificationRequestInfo` |
| `CertIssue` | `IssuerKey` / `Public87` | the original DER of `TBSCertificate` |
| `TlsServerCv` | `LeafKey` / `Public65` | 0x20 × 64 ‖ "TLS 1.3, server CertificateVerify" ‖ 0x00 ‖ TH, where TH is the 48-byte SHA-384 transcript hash through Certificate (RFC 9846 §4.5.3) |

```rust
// rattle_http_shared::sig
pub struct Signature65 { bytes: Sig65, at: Seen<SignRecord> }   // Seen: a zero-size snapshot (Rattle REFERENCE)
pub struct Verdict65  { valid: bool, at: Seen<VerifyRecord> }   // and Signature87, Verdict87
// SignRecord   = (purpose, public key, message M, rnd)
// VerifyRecord = (purpose, public key, message M, signature)

pub fn sign_tls_cv(k: &LeafKey, th: &[u8; 48], rnd: Rnd32) -> Result<Signature65, SignError>
    ensures { result ≡ Ok s → s.at ≡ (TlsServerCv, k.public, specs.msg.tls_cv th.now, rnd) }
pub fn verify_tls_cv(pk: &Public65, th: &[u8; 48], sig: &Sig65) -> Verdict65
    ensures { result.at ≡ (TlsServerCv, pk.now, specs.msg.tls_cv th.now, sig.now) }
// The same shape for sign_jws / verify_jws (AccountKey, signing input),
// sign_csr / verify_csr_sig (LeafKey, CRI span) and sign_tbs / verify_tbs (IssuerKey, TBS span).
pub enum SignError { InvalidSigningKey, RejectionSampling }   // ContextTooLong is proved unreachable
```

**O1 in the wrapper (proved).** The `at` record equals the purpose's message built from the
caller's inputs, with the caller's key. `specs.msg.*` are AnTT functions with known-answer
theorems, among them RFC 9846's CertificateVerify construction and RFC 7515's signing input.

**O2 in the wrapper (reviewed and tested).**

- The wrapper sets `valid` from `rattle_mldsa::ml_dsa_6x::verify(pk, M, [], sig)` returning `Ok`, and returns the signature bytes that `sign_from_seed` wrote. It is one call and one comparison per wrapper.
- A test planted in each wrapper, ignoring the primitive's result, must be caught by the wrapper tests: the Wycheproof and ACVP verification vectors, rejected.
- When rattle-mldsa gains functional contracts for `verify` and `sign`, these become proved `ensures` (`valid ≡ specs.fips204.verify …`). No consumer changes.

**O2 in consumers (proved).** Every accepting decision downstream is proved to require a verdict
`v` with `v.valid ≡ true`. Its `v.at` must equal the purpose, key and message that the decision
is about: the resolved account key and the received signing input, or the peer leaf key and this
connection's transcript hash. The mandatory planted bug for every consumer is to replace
`v.valid` by `true`, or to check a verdict computed over a different message. The proof must
refuse both.

**O3 (hypothesis).**

- **H-MLDSA-VERIFY:** `rattle_mldsa`'s `verify` returns `Ok` exactly when FIPS 204 ML-DSA.Verify (Algorithm 3) accepts with M′ = 0 ‖ 0 ‖ M.
- **H-MLDSA-SIGN:** the bytes that `sign_from_seed` writes are ML-DSA.Sign (Algorithm 2) of that M′ under the key that KeyGen_internal(seed) gives, with `rnd`.
- Both are tested only, per rattle-mldsa's README: ACVP, Wycheproof and OpenSSL 3.5. Neither appears as a Rattle axiom. Both are named in the claims tables and in THEOREM.md.

**Entropy and time.** These are not I1, but every I1 caller depends on them, so they are fixed here.

```rust
// rattle_http_shared::env
pub trait Entropy { fn seed(&mut self) -> Seed32; fn rnd(&mut self) -> Rnd32; fn fill(&mut self, out: &mut [u8]); }
pub struct OsEntropy;        // getrandom(2). Live runs only. Assumption A-ENT.
pub struct FixtureEntropy;   // SHAKE-256 of a named seed. Fixtures only. Its use is recorded in the evidence (`run.fixture`).
pub struct UnixTime(u64);    // seconds. OsClock is assumption A-CLK. FixedClock is fixtures only.
```

## I2. PKI (provider B)

There are three distinct contracts: CSR verification, certificate preparation and assembly, and
path validation. Each result type's constructor is private to `rattle-pki`. Each is proved
against B's twins: the DER and X.509 subset model, the CSR profile model and the path profile
model in PROFILE.md.

```rust
pub struct VerifiedCsr {
    public: Public65, names: DnsNameSet, der_sha256: [u8; 32],
    at: Seen<(List u8 /*csr der*/, Verdict65 /*self-signature*/)>,
}
pub fn verify_csr(der: &[u8], order_names: &DnsNameSet,
                  prohibited: &KeySet /* every known account key, every issuer key */)
    -> Result<VerifiedCsr, CsrError>
  ensures { result ≡ Ok c →
      specs.csr.Accepts der.now                                  -- exact DER, whole input, PROFILE.md CSR rules
    × c.public ≡ specs.csr.spki_key der.now
    × c.names  ≡ order_names.now                                 -- set equality, exact bytes
    × c.at.1.valid ≡ true × c.at.1.at ≡ (CsrSelf, c.public, specs.csr.cri_span der.now, specs.csr.sig der.now)
    × c.public ∉ prohibited.now }                                -- RFC 8555 §11.1
  ensures { specs.csr.Accepts der.now × names match × key allowed × verdict valid → result is Ok }  -- completeness on the profile
```

`CsrError` distinguishes `Malformed`, `UnsupportedProfile`, `NameMismatch`, `KeyProhibited` and
`BadSignature`. ACME maps all five to `badCSR`, and the evidence records which one.

```rust
pub struct PreparedCertificate { tbs: Vec<u8>, serial: Serial, at: Seen<TbsModel> }
pub fn prepare_issue(csr: &VerifiedCsr, issuer: &IssuerInfo /* name, key id, notAfter */,
                     serial: Serial, validity: Validity, profile: &LeafProfile)
    -> Result<PreparedCertificate, IssueError>
  ensures { result ≡ Ok p → p.tbs ≡ specs.x509.encode_tbs (specs.x509.leaf_model profile issuer serial validity csr.public csr.names)
                          × specs.x509.cert_len87 (length p.tbs) ≤ 8,192 }   -- DER limit (tbs + 13 + 4,632 + header), decided before signing

pub struct IssuedCertificate { der: Vec<u8>, at: Seen<(PreparedCertificate, Signature87)> }
pub fn assemble(p: PreparedCertificate, s: Signature87) -> Result<IssuedCertificate, IssueError>
  requires { s.at.message ≡ p.tbs × s.at.purpose ≡ CertIssue }        -- O1 at the assembly seam
  ensures  { result ≡ Ok c → c.der ≡ specs.x509.encode_cert p.tbs alg87 s.bytes }
```

The leaf's extensions come from `LeafProfile` alone, and the model has no input from which a CSR
could add one. Root, intermediate and the `cat.test` bootstrap leaf come from
`bootstrap(entropy, clock) -> CaMaterial`. That function uses the same `prepare_issue` and
`assemble`, with root and intermediate profiles, and allocates serials from the same per-issuer
counters that A's model uses ([I4](#i4-acme-model)).

```rust
pub struct ValidatedPeer {
    leaf_public: Public65, identity: DnsName, leaf_der: Vec<u8>, intermediate_der: Vec<u8>,
    anchor: AnchorId /* SHA-256 of the root SPKI */, not_before: UnixTime, not_after: UnixTime,
    at: Seen<(Verdict87 /*intermediate by anchor*/, Verdict87 /*leaf by intermediate*/)>,
}
pub fn validate_server(anchor: &TrustAnchor, chain: &[&[u8]], expected: &DnsName, now: UnixTime)
    -> Result<ValidatedPeer, ValidationError>
  ensures { result ≡ Ok p →
      specs.path.Valid anchor.now chain.now expected.now now        -- PROFILE.md path rules, exactly two certs
    × p.leaf_der ≡ chain[0] × p.leaf_public ≡ specs.x509.spki_key65 chain[0] × p.identity ≡ expected.now
    × p.at.0.valid ≡ true × p.at.0.at ≡ (CertIssue, anchor.key, specs.x509.tbs_span chain[1], specs.x509.sig chain[1])
    × p.at.1.valid ≡ true × p.at.1.at ≡ (CertIssue, specs.x509.spki_key87 chain[1], specs.x509.tbs_span chain[0], specs.x509.sig chain[0]) }

pub fn check_enrolled(p: &ValidatedPeer, generated: &Public65) -> Result<EnrolledCredential, EnrollError>
  ensures { result ≡ Ok e → p.leaf_public ≡ generated.now × e.peer ≡ p.now }
```

The parsers must preserve signed spans. `tbs_span` and `cri_span` are proved to be the exact
original byte ranges that the decoded fields came from. Decoding and re-encoding never stands in
for them.

## I3. Sans-IO engines (providers E and D2, adapter F)

Neither engine owns a socket, a clock or an entropy source. Each is a state machine.

```rust
pub fn step(&mut self, ev: Event) -> Step   // Step { consumed: usize, actions: Actions }
```

**Buffer ownership (both engines).**

- **Input.** The adapter owns the input buffer. `Input(buf)` always presents the whole unconsumed input: the previous unconsumed suffix, unchanged, followed by any new bytes. This is a precondition, held in a `Seen` snapshot.
- **Consumption.** The engine reports `consumed ≤ len(buf)`. The adapter drops exactly that prefix. The engine may keep a scan cursor into the unconsumed suffix, so that it never rescans, but it keeps no copy of input bytes beyond its bounded message state.
- **Suffix preservation.** This is proved. Bytes after the end of the current message are never consumed by it.
- **Output.** The engine owns a bounded output queue. `Write(n)` asks the adapter to write the queue's first n bytes, which the adapter reads through `pending_output()`. `WriteCompleted(k)` with `k ≤ n` acknowledges and drops k bytes. Bytes count as delivered to the transport only when acknowledged, and no stronger I/O claim is made.
- **Terminal states.** `Closed` (clean) and `Failed(e)` are absorbing. After either, `step` returns no actions except draining queued output, which includes a fatal alert for TLS.

**HTTP/1.1 engine (E).** Separate client and server roles share one framing twin.

```rust
enum HttpEvent<'a> { Input(&'a [u8]), Eof, WriteCompleted(usize),
                     SubmitRequest(Request) /*client*/, SubmitResponse(ReqId, Response) /*server*/ }
enum HttpAction    { NeedInput, Write(usize), Request(ReqId, Request) /*server: one complete accepted request*/,
                     Response(ReqId, Response) /*client: complete, associated*/, Close, Fail(HttpError) }
```

- **Server.** `Request` is emitted only when the consumed bytes are exactly one message that the twin accepts: `specs.http1.parse_request buf ≡ Complete(req, consumed)`. Incomplete input gives `NeedInput`, and invalid input gives `Fail` with the twin's error, so there is no dispatch.
  - Every `Request(id, _)` receives exactly one `SubmitResponse(id, _)`. The engine serializes it with `Connection: close` and then closes.
- **Client.** One outstanding request. The engine records its method, and response framing follows RFC 9112 §6.3 for that method (HEAD, 204 and 304 have no body). `Response` is emitted only on complete framing, and `Eof` before that gives `Fail(Truncated)`.
- **Partitions.** For every partition of a byte string into `Input` events, the decisions, the message, the consumed lengths and the unconsumed suffix equal those of one `Input` of the whole string. This is the I3 fragmentation theorem, owed by E.

**TLS 1.3 engine (D2).** Client and server roles.

```rust
enum TlsEvent<'a> { NetInput(&'a [u8]), NetEof, NetWriteCompleted(usize), AppSend(&'a [u8]), AppClose }
enum TlsAction    { NeedInput, NetWrite(usize), HandshakeComplete(HandshakeFacts),
                    AppData(Vec<u8>), AppEof { close_notify: bool }, Close, Fail(Alert) }
pub fn client(cfg: ClientConfig /* anchor, expected: DnsName, now */, ent: HandshakeEntropy) -> TlsClient
pub fn server(cfg: ServerConfig /* name: DnsName, chain: [leaf, intermediate], key: LeafKey */, ent: HandshakeEntropy) -> TlsServer
pub struct HandshakeEntropy { random: [u8; 32], kem_seed: [u8; 64], x25519: [u8; 32], cv_rnd: Rnd32 }  // used once
```

`HandshakeFacts` has a private constructor. It holds the role, version 0x0304, suite 0x1302,
group 0x11EC, CertificateVerify scheme 0x0905, certificate signature scheme 0x0906, ALPN
`http/1.1`, SNI, a `Seen` of the transcript hash, and, on the client, the `ValidatedPeer`. Every
field is taken from the handshake's actual messages, never from configuration.

The client's contract has four parts:

1. `HandshakeComplete(f)` is emitted only after all of the following hold:
   - (a) ServerHello's parameters are the profile's.
   - (b) `f.peer` is `validate_server(cfg.anchor, received chain, cfg.expected, cfg.now)`'s `Ok`.
   - (c) There is a `Verdict65` `v` with `v.valid ≡ true` and `v.at ≡ (TlsServerCv, f.peer.leaf_public, tls_cv(TH_cert))`, where `TH_cert` is the SHA-384 of this connection's transcript through Certificate.
   - (d) The server Finished equals HMAC-SHA-384 under the server handshake traffic secret over `TH_cv`, compared in full.
2. Every `AppData(b)` comes after `HandshakeComplete`, and `b` is the plaintext of records opened under the server application traffic key derived (D1) from this transcript and the shared secret that `rattle_x25519mlkem768` returned for this connection's share.
3. No `AppSend` byte is sealed before the client Finished is queued.
4. Any failure is `Fail(alert)` and is absorbing.

The server's contract is the mirror image: it never accepts application data before the
client's Finished verifies. Its CertificateVerify uses `sign_tls_cv(cfg.key, TH_cert)`, and
the signature bytes it sends are `s.bytes` of that `Signature65`.

**The HTTPS adapter (F).**

- **What it does.** It composes `TlsAction::AppData` into `HttpEvent::Input`, and HTTP output into `TlsEvent::AppSend`. It moves `NetWrite` and `NetInput` to and from a loopback socket.
- **Proof obligation.** The HTTP engine's input is exactly the concatenation of `AppData` in order, and it receives nothing before `HandshakeComplete`.
- **What stays unproved.** Socket delivery is assumption A-TRANS. Rattle's I/O contracts describe system calls, not what the peer receives.

## I4. ACME model (provider A)

**Identifier types.** `AccountId`, `OrderId`, `AuthzId`, `ChallengeId`, `OperationId`, `CertId`,
`IssuerId` and `Serial` are distinct newtypes. A nonce is a `Nonce` value with no conversion
from or to any id.

**The authenticated request.** It is constructed only by F's `authenticate` (below), and A
consumes it.

```rust
pub struct AuthenticatedRequest {
    principal: Principal,          // Account(AccountId) | NewAccountKey(Public65)
    op: Operation,                 // NewAccount | NewOrder | GetAuthz | AckChallenge | GetOrder | Finalize | GetCert
    resource: ResourceId,          // typed: AuthzId | ChallengeId | OrderId | CertId | None
    url: ExternalUrl,              // the advertised absolute URL that dispatched it
    payload: Payload,              // Empty (POST-as-GET) | Ack ({}) | NewAccount | NewOrder(DnsNameSet) | Finalize(csr_der)
    at: Seen<JwsVerified>,         // C's result, whose verdict this request rests on
}
```

**The transition function.** It is pure and owns all ACME state, apart from nonces.

```rust
pub fn transition(s: &mut AcmeState, input: Input, now: UnixTime) -> (Effects, Option<Reply>)
enum Input  { Request(AuthenticatedRequest, Option<Result<VerifiedCsr, CsrError>> /* finalize only */),
              ChallengeResult(ChallengeId, Valid | Invalid),
              PolicyResult(OperationId, Approve(LeafProfile) | Deny(Reason)),
              SignCompleted(OperationId, Signed(Signature87) | Failed(SignError) | Uncertain),
              Reconcile(OperationId, FoundSignature(Signature87) | NotSigned) }
enum Effect { ValidateChallenge(ChallengeId, KeyAuthorization),
              EvaluatePolicy(OperationId, AccountId, OrderId, VerifiedCsr, LeafProfile),
              Sign(OperationId, PreparedCertificate) }       // the only signing effect
```

**Reservation.** A `Reservation` is
`(OrderId, AccountId, OperationId, IssuerId, Serial, VerifiedCsr, LeafProfile, tbs bytes)`. It
is created atomically with the serial allocation, in the same transition as `prepare_issue`
(I2). Its state is `Signing`, `Committed(CertId)`, `Failed` or `Uncertain`.

**Finalize.**

- **Preparation.** The dispatcher calls `verify_csr(der, order.names, known_keys(s))` from a read of the state, and passes the result in. The transition **re-checks** that `c.names ≡ order.names` and that `c.public ∉ known_keys(s)`, so a CSR verified against other names or an older key set cannot be used.
- **Signing completion.** `SignCompleted(op, Signed(sig))` is accepted only when `op` names a reservation in `Signing` and `sig.at.message ≡ reservation.tbs`.
- **Commit.** `assemble` (I2) produces the DER, which is stored. The order becomes `valid`, and only then is the finalize reply produced, in the same transition.

**History invariants.** These are proved over every finite input sequence, with A's model as the
twin. The state carries three counters for each order and globally: `sign_actions` (`Sign`
effects emitted), `signatures` (accepted `Signed` completions) and `commits` (certificates
stored).

| # | Invariant |
|---|---|
| H1 | For each order, `sign_actions ≤ 1`, ever |
| H2 | Each `Sign` effect is emitted in the transition that creates a fresh reservation. Serials are unique for each `IssuerId` across bootstrap and ACME issuance. |
| H3 | Each `SignCompleted` or `Reconcile` changes state only for its matching reservation in `Signing` or `Uncertain`. A stale or duplicate completion is a no-op. |
| H4 | `Uncertain` never leads to another `Sign` for that order. The order stays `processing` until `Reconcile`. `NotSigned` makes the order `invalid`, and it is never re-signed. |
| H5 | For each order, `commits ≤ signatures ≤ sign_actions ≤ 1`. A success reply for a finalize, or a `valid` order, implies `commits = 1` in that state. |
| H6 | Committed certificate bytes and `valid` orders never change |
| H7 | A `Sign` effect for order O implies five things: O was `ready` and owned by the request's principal; every authorization of O was `valid` and unexpired at `now`; there is a `VerifiedCsr` for exactly O's names, with a key outside every known account key and issuer key; a `PolicyResult(op, Approve)` arrived for this `op`; and the request was a `Finalize` for O's finalize URL |
| H8 | `Deny` means zero `Sign` effects for that order. The order becomes `invalid`. |
| H9 | Every reply that discloses an order, authorization, challenge or certificate goes to its owning account |
| H10 | A finalize on an order that is not `ready` returns `orderNotReady` and has no effect. A `badCSR` leaves the order `ready`. |

## F's binding: nonces, authentication and dispatch

- **`NonceStore`.**
  - `issue()` returns 16 fresh bytes (A-ENT).
  - `consume(n)` is atomic, and succeeds at most once for each issued nonce.
  - It holds at most 1,024 outstanding nonces and evicts the oldest first.
- **`authenticate(http_request, route) -> Result<AuthenticatedRequest, Problem>`** checks, in this order:
  1. the body limit;
  2. C's `verify_jws(bytes, expected_url = advertised URL of route, key resolution)` returning `Ok`;
  3. `NonceStore::consume`;
  4. `kid` resolving to an existing account, or `jwk` only on newAccount;
  5. the typed payload decode.
- **No action after a refusal.** A failure at any step reaches no transition (proved). Any response carries a fresh nonce.
- **Dispatcher.** Exactly one logical response for each dispatch, and one finalization path that adds the `Replay-Nonce`. A route that matches does not authorize anything by itself: H7 has to hold.

C's result, for reference:

```rust
pub struct JwsVerified { protected: ProtectedHeader /* alg, nonce, url, Kid|Jwk */, payload: Vec<u8>,
                         signing_input: Seen<List u8>, verdict: Verdict65 }
pub fn verify_jws(body: &[u8], expected_url: &[u8], resolve: impl KeyLookup) -> Result<JwsVerified, JwsError>
  ensures { result ≡ Ok j → j.verdict.valid ≡ true
            × j.verdict.at ≡ (Jws, resolved key, specs.jws.signing_input body.now, specs.jws.sig body.now)
            × j.protected.url ≡ expected_url.now × j.protected.alg ≡ "ML-DSA-65"
            × specs.jws.Accepts body.now }                       -- the exact JOSE profile, duplicate-free
```

## I5. Evidence schema, version 1

The machine-checkable schema and its validator are in `rattle-cat/evidence/` (`schema-v1.json`,
`validate.py`). The schema is an **allowlist**: `additionalProperties: false` at every level,
exact value patterns, and no free-text field that could carry a secret. It has these records:

- `run`: scenario, revisions, pins, compiler digest, profile id and deviations, provider (`fixture` or `command`).
- `boundaries`: for each boundary B1–B14 of THEOREM.md, `crossed_by` (`fixture`, `external:<impl>` or `checked`), with the driver and verdict SHA-256s.
- `connections`: server role, observed SNI, version, suite, group, CertificateVerify and certificate schemes, ALPN, identity outcome and close_notify, all from `HandshakeFacts`.
- `credentials`: DER, SPKI and chain SHA-256 fingerprints, serial, issuer and algorithms.
- `acme`: opaque resource ids, transitions, policy verdict, and the counters H1/H5 for each order.
- `http`: method, path template and status of each exchange.
- `claims`, `external_checks` and `outcome`.

**Excluded, and never representable:**

- private keys, seeds and `rnd` values;
- JWS bodies, protected headers and signatures;
- raw nonces, challenge tokens and key authorizations;
- traffic secrets, transcript hashes and shared secrets;
- any HTTP body other than the known `/health` body's SHA-256.

Negotiated facts must come from `HandshakeFacts` and model transitions. A value copied from
configuration does not qualify, and the schema's `source` field records which one each fact
came from.

**The emitter's contract (F).**

- **What it must prove.** Every `*_sha256` field is the SHA-256 of the named public object's
  bytes at the named observation point. Every counter is read from the model state. This is
  proved in the `ca` and `enroll` drivers.
- **Why this matters.** The schema cannot tell a fingerprint from 32 secret bytes encoded as hex.
  The emitter's contract is the only guard against a seed appearing in a fingerprint field.
- **What the harness checks.** It validates the schema and the cases' cross-field checks. It does
  not check provenance claims inside the evidence: provenance comes from how the harness
  obtained the evidence (`rattle-cat/README.md`).

# Frozen interfaces I0–I5

**CR-14, 23 December 2026.** I4 distinguishes refusal isolation and success
observations from the driver reporting a dispatch.

**23 December 2026. CR-13 (a) and (b) applied.** I5 records the four checked HTTPS
observations and TLS failure origins within schema v3. Separately, I2 records the
issuer-key premise of `assemble` and the scope of the PKI contracts at `c397699`.

**Frozen by Wave 0, 20 December 2026, revision 3; W0-D2-1 and the change rulings CR-1 applied** (CR-1, WORKSTREAMS.md: I1 log ids, entropy failure and KeyGen roles; I2 fallible preparation, `CsrError`, issuer binding and `issue_by_*`; I3 HTTP error responses; I4 `sign_actions`. I3 TLS client (3) reads "admitted" plaintexts; `LOG_LIMIT` prose; I2 `validate_server` log framing and `LogFull`, below). **CR-9 applied** after the final reviews: I2 preparation as built, `assemble`'s scope and `issue_by_*`'s two-sided binding (rattle-pki `1b15d58`); I4 and F's signer. **CR-10 applied** after the re-review: what F proves of authentication refusals, and I5 schema v3. **CR-11 applied:** I5's success observations split into proved and tested only; schema v3's profile revision. Revision 2 followed Astra's Wave 0 review
(REVIEWS.md, W0-R1). Revision 3 followed its re-review (W0-R2) and adds four things:

- per-operation `CryptoLog`s with exact list equations;
- the signer's production record as the evidence for `sign_successes`;
- reserved bootstrap names;
- corrected denial and recovery premises. The main changes are listed below.

- **The verdict records.** Verdicts are no longer `Seen` snapshots, which own nothing and can be
  chosen by a proof by hand. Every cryptographic result is now an entry in a **runtime,
  append-only `CryptoLog`**, and decisions are proved against that log.
- **The issuance history.** It counts five things separately.
- **Binding.** Requests, CSRs, policy decisions and reservations are bound to one operation by
  carried values.

**What is frozen.** The semantic contracts and the ownership rules. A change goes through
[CONVENTIONS.md, "Changing a frozen document"](CONVENTIONS.md#changing-a-frozen-document).

**What is not frozen.**

- **Spellings and representations.** The sketches below are Rattle-like, with `ensures` in
  AnTT-like notation. They fix **what** a contract states. Each lead chooses representations,
  proof tactics and exact spellings.
- **Contract strength.** A lead may strengthen a contract freely. Weakening one is a change to
  this document.
- **What a lead's plan must freeze.** Where a section says "frozen in the lead's plan", Wave 0
  fixes the requirements and the lead freezes the detailed table as its first, Astra-reviewed
  deliverable.

Every cryptographic boundary has three obligations (Astra review §2):

| | Obligation | How it is discharged |
|---|---|---|
| O1 | The right inputs are built and the right key is selected | **Proved**: the I1 wrapper builds the message itself from structured inputs, and keys are role-typed |
| O2 | The primitive's actual result decides the protocol decision | **Proved** from the wrapper's `CryptoLog` entry up to the decision. Inside the wrapper, the one call to `rattle_mldsa` is the **reviewed** bridge H-WRAP-* (THEOREM.md). |
| O3 | The primitive is mathematically correct | **Named hypothesis** H-MLDSA-*, inherited from rattle-mldsa's README |

A `verified: bool`, or a ghost snapshot, handed to a proved state machine discharges none of
these.

## Who provides and who consumes

| Interface | Provider | Consumers |
|---|---|---|
| I0 shared types and I1 signatures | F creates `rattle_http_shared` in `rattle-http/shared/` at the start of Wave 1. **Gate: the I1 demonstrator (below) passes before B, C or D2 implement against I1.** | A (types only), B, C, D2, E (`DnsName`), F |
| I2 PKI | B, `rattle-pki` | A, D2 (`validate_server`), F (bootstrap, CSR building, enrollment checks) |
| I3 engines | E (HTTP/1.1), D2 (TLS), F (adapter, health driver) | F |
| I4 ACME model | A, `rattle-cat/acme` | F (binding, signer, dispatcher, evidence) |
| I5 evidence | F, `rattle-cat` (schema v3 since CR-10, and the launcher) | the harness and the final review |
| D1 record and key schedule | D1, `rattle-tls` (`docs/PLAN.md`) | D2 only. It must satisfy PROFILE.md. |

**Abstract types before providers land.** A and others use their own local abstract types
for B's and C's results, with an explicit refinement obligation once the provider lands.
`rattle_http_shared` holds no PKI, ACME, JOSE or TLS types, ever.

## 0. Shared types (`rattle_http_shared`)

One small crate holds the DNS name type, role-typed ML-DSA keys, the `CryptoLog` and the
signed-message constructors. It is a Bazel module at `rattle-http/shared/`, with AnTT specs
and a thin Rattle layer over `rattle_mldsa`.

```rust
// rattle_http_shared::dns
pub struct DnsName { bytes: Vec<u8>, ghost ok: { specs.dns.Canonical bytes } }   // invariant proved at construction
pub fn dns_name(b: &[u8]) -> Option<DnsName>            // exact: Some iff Canonical b
pub fn dns_name_from_wire(b: &[u8]) -> Option<DnsName>  // ASCII-lowercases A–Z first (RFC 9525 §6 comparison), then Canonical
pub struct DnsNameSet { names: Vec<DnsName>, ghost sorted_unique: { .. } }   // phase 1: exactly one name
```

**`specs.dns.Canonical b`** is total. It holds exactly when all of these are true:

- b is lower-case ASCII letters, digits, `-` and `.`;
- labels are 1 to 63 octets and do not begin or end with `-`;
- no label begins with `xn--` (A-labels are refused in phase 1);
- there are at least two labels, and the last label is not all digits (this excludes IP literals);
- the total is at most 253 octets, with no trailing dot and no `*`.

Signed bytes, CSRs and URLs keep their exact bytes. Identity comparison uses canonical forms.
Known-answer theorems cover `cat.test`, `example.test` and each refusal.

```rust
// rattle_http_shared::keys. Exact lengths are in the types, fields are private, and nothing is Clone.
pub struct Public65([u8; 1952]);  pub struct Public87([u8; 2592]);
pub struct Sig65([u8; 3309]);     pub struct Sig87([u8; 4627]);
pub struct AccountKey { seed: [u8; 32], public: Public65 }   // JWS only
pub struct TlsLeafKey { seed: [u8; 32], public: Public65 }   // CSR self-signature and TLS CertificateVerify only
pub struct RootKey    { seed: [u8; 32], public: Public87 }   // root self-signature and intermediate TBS only
pub struct IntermediateKey { seed: [u8; 32], public: Public87 }  // leaf TBS only
pub fn generate_account(log: &mut CryptoLog, e: &mut impl Entropy) -> Option<AccountKey>  // and the other three
pub struct Rnd32([u8; 32]);    // made only by `Entropy`
```

**Role checks.**

- A role key can be passed only to its own purpose's functions, so O1's key selection is by
  typing.
- Distinctness of public keys across roles is a runtime check. The **staged key-set invariants**
  are in I4.
- KeyGen entries record a purpose, not a role (CR-1, F-CR2): root and intermediate key generation
  look alike in a log, and the TLS leaf key's records `TlsServerCv`. Role separation rests on the
  key types (O1 by typing) and the staged key-set checks, never on KeyGen entries.

## I1. Signing and verification through a `CryptoLog`

```rust
// rattle_http_shared::sig
pub struct CryptoLog { id: LogId, entries: Vec<Entry> }   // private fields; not Clone; only this crate appends
pub struct Entry { op: Op /* KeyGen | Sign | Verify */, purpose: Purpose, public: PublicKey /* 65 or 87 */,
                   message: Vec<u8>, signature: Vec<u8>, ok: bool }
pub struct LogIds { next: u64 }                           // one per process (LogIds::take), owned by main; ids never repeat
pub fn new_log(ids: &mut LogIds) -> CryptoLog
  ensures { result.entries ≡ [] × result.id ≡ ids.old.next × ids.new.next ≡ ids.old.next + 1 }
pub const LOG_LIMIT: usize = 256;                         // per operation
```

**Per-operation logs.**

- **Opening.** Every operation opens its own log with `new_log` when it starts, and records the
  log's `id`. An operation is one TLS connection, one ACME request dispatch, one signer
  execution or bootstrap.
- **Ownership.** The operation's state owns the log by move. Logs are never shared, cloned or
  transferred.
- **What decisions are proved against.** "An `ok` entry for exactly (purpose, key, message,
  signature) in the operation's own log, whose `id` is the one recorded at the start". A fresh
  log is empty, so an entry that predates the operation, or belongs to another operation, cannot
  satisfy this. Replacing the log changes the `id`.
- **Uniqueness of ids (CR-1, F-CR1).** `LogIds` has no public constructor; `LogIds::take` hands it
  out once per process under a run-time guard. Id uniqueness within a process rests on that guard
  (bridge H-TAKEONCE in THEOREM.md, reviewed and tested), not on a contract. The owned ghost
  resource route at the end of I1 is not required in phase 1.

**Why a runtime log.** A `Seen` owns nothing, and a proof by hand in any crate can pick what it
saw (Rattle THREAT_MODEL_DETAILS). An `Entry` is a runtime value. Only the wrapper functions'
code can create one, so no proof can fabricate it. Its cost is memory: at most `LOG_LIMIT` = 256 entries per operation,
each holding the message and signature. That is acceptable for a test CA, and it is bounded.

| Purpose | Key | Message M (ML-DSA input, ctx = empty) |
|---|---|---|
| `Jws` | `AccountKey` / `Public65` | ASCII(original `protected`) ‖ `.` ‖ ASCII(original `payload`), as received (RFC 7515 §5.2) |
| `CsrSelf` | `TlsLeafKey` / `Public65` | the original DER of `CertificationRequestInfo` |
| `CertIssue` | `RootKey` or `IntermediateKey` / `Public87` | the original DER of `TBSCertificate` |
| `TlsServerCv` | `TlsLeafKey` / `Public65` | 0x20 × 64 ‖ "TLS 1.3, server CertificateVerify" ‖ 0x00 ‖ TH, where TH is the SHA-384 of the transcript through Certificate (RFC 9846 §4.5.2) |

Every wrapper gives an **exact old-to-new equation on every return path**. Appending happens
only below capacity.

```rust
pub fn verify_tls_cv(log: &mut CryptoLog, pk: &Public65, th: &[u8; 48], sig: &Sig65) -> bool
  ensures { log.new.id ≡ log.old.id }
  ensures { length log.old.entries < LOG_LIMIT →
              log.new.entries ≡ log.old.entries ++ [Entry(Verify, TlsServerCv, pk.now, specs.msg.tls_cv th.now, sig.now, result)] }
  ensures { length log.old.entries ≥ LOG_LIMIT → log.new.entries ≡ log.old.entries × result ≡ false }
pub fn sign_tls_cv(log: &mut CryptoLog, k: &TlsLeafKey, th: &[u8; 48], rnd: Rnd32) -> Result<Sig65, SignError>
  ensures { log.new.id ≡ log.old.id }
  ensures { result ≡ Ok s → length log.old.entries < LOG_LIMIT
            × log.new.entries ≡ log.old.entries ++ [Entry(Sign, TlsServerCv, k.public, specs.msg.tls_cv th.now, s, true)] }
  ensures { result ≡ Err LogFull ↔ length log.old.entries ≥ LOG_LIMIT }
  ensures { result ≡ Err LogFull → log.new.entries ≡ log.old.entries }
  ensures { result ≡ Err e × e ≢ LogFull → log.new.entries ≡ log.old.entries ++ [Entry(Sign, TlsServerCv, k.public, specs.msg.tls_cv th.now, [], false)] }
// Same shape: sign_jws / verify_jws, sign_csr / verify_csr_sig, sign_tbs_root / sign_tbs_intermediate / verify_tbs,
// and generate_* (Entry(KeyGen, purpose, public, [], [], ok)).
pub enum SignError { InvalidSigningKey, RejectionSampling, ContextTooLong /* not proved unreachable */, LogFull }
```

**O1 (proved).** The entry holds the purpose's message as built by `specs.msg.*` from the
caller's inputs, and the caller's key. `specs.msg.*` have known-answer theorems.

**O2 above the wrapper (proved).** Each accepting decision is proved to imply a log entry with
`ok ≡ true` whose purpose, key, message and signature are the ones the decision is about. The
entry must also have been appended during the current connection or operation: its index is at
least the log length recorded at the operation's start.

**O2 inside the wrapper (reviewed bridge).** H-WRAP-VERIFY, H-WRAP-SIGN and H-WRAP-KEYGEN
(THEOREM.md):

- the recorded `ok` is `is_ok()` of the one call to `rattle_mldsa` in the wrapper body, on exactly the recorded key, message, empty context and signature;
- the returned signature is the bytes that call wrote.

**O3.** H-MLDSA-* name FIPS 204 ML-DSA.Sign, Verify and KeyGen on the *original* message M
with ctx = empty. Algorithms 2 and 3 form M′ = 0 ‖ 0 ‖ M internally, once. These hold **only
for calls that return**: termination of `sign`, `verify` and key generation is not proved
(rattle-mldsa marks all eight public functions `#[partial]`).

**The I1 demonstrator** is F's Wave-1 gate. **No consumer implements against I1 until it
passes.**

- **The program.** A proved Rattle program, `cli/demo`, links the shared crate and a consumer,
  `accept(op: &mut Operation, pk, M, sig) -> bool`.
- **The consumer's contract.** It is two-sided and non-vacuous: `result ≡ true` exactly when the
  operation's own log, with its recorded `id`, gained an `ok` Verify entry for exactly
  (pk, M, sig) during this call.
- **What it must observe.** The linked driver runs genuine successful and unsuccessful
  verifications, on ACVP vectors and a changed signature, and must report both correctly.
- **What must be refused.** Each row is recorded as a compiler diagnostic, a proof failure or a
  test failure:

| Change | Must be refused by |
|---|---|
| `accept` returns `true` unconditionally | proof |
| an entry for a different message, key, signature or purpose | proof |
| an identical `ok` entry that predates the operation (from an earlier log) | proof |
| an `ok` entry from another operation's log | proof |
| replacing, truncating or altering the log inside a call | proof (the list equations) |
| constructing or pushing an `Entry` from outside the crate | compiler (privacy) |
| reaching `LOG_LIMIT` on verify and on sign | test, plus proof that it fails closed with the old log kept |
| a wrapper that ignores the primitive's result | test: Wycheproof and ACVP rejection vectors (this is the reviewed bridge) |

If operation-specific provenance cannot be established with runtime logs, F switches to an
owned ghost resource with a shared identity and composition laws (`std::algebra`,
`library/core/src/algebra.rt`). A bare ghost value is not enough. The switch is recorded in
REVIEWS.md.

**Entropy and time.**

- `OsEntropy` (getrandom) is used for live runs and is assumption A-ENT.
- `FixtureEntropy` (SHAKE-256 of a public, named seed) is for fixtures only, declared in `run.fixture`.
- `UnixTime(u64)` comes from `OsClock` (A-CLK) or `FixedClock` (fixtures only).
- The time used by a transition is sampled once, at its start, by F, and passed in.
- When entropy fails, `generate_*` returns `None` with the log unchanged and no primitive call
  (CR-1, F-CR3). That is the frozen behaviour.

## I2. PKI (provider B)

There are four contracts: CSR building and verification, certificate preparation and assembly,
path validation, and enrollment checks.

**Scope at [rattle-pki `c397699`](https://github.com/mikekelly/rattle-pki/blob/c397699e8e8e5fb0b684b622d5660b69b40fd33e/docs/CLAIMS.md).**
The contracts of `build_csr`, `verify_csr`, `issue_by_root`, `issue_by_intermediate`
and `validate_server` hold for calls that return. Callers must tie the log entries to
the current operation.

- **Construction.** Result types have private constructors. Each carries **runtime** copies of
  what it was built from (DER bytes, keys, log indices) and ghost *invariant* fields, which are
  proved at construction.
- **Twins.** B's twins are the DER subset, the X.509, CSR and path profile models of
  PROFILE.md, and `encode_tbs`.
- **Encoding.** B freezes in its plan the exact DER of the TBS encoder: field order, extension
  order, SKI derivation (the leftmost 160 bits of SHA-384 of the subjectPublicKey BIT STRING value, RFC 7093 §2, so B needs no SHA-256), and the
  CSR attribute encoding (`[0]` IMPLICIT SET OF, extensionRequest).
- **Lemmas.** B owns the decoding and encoding lemmas: `decode_cert (encode_cert t a s) ≡ (t, a, s)`,
  injectivity of `encode_tbs` on every field, and exact spans.

```rust
pub fn build_csr(log: &mut CryptoLog, k: &TlsLeafKey, names: &DnsNameSet, rnd: Rnd32) -> Result<Vec<u8>, IssueError>
  ensures { result ≡ Ok d → specs.csr.Accepts d × specs.csr.spki_key d ≡ k.public × specs.csr.names d ≡ names.now }

pub struct VerifiedCsr { der: Vec<u8>, public: Public65, names: DnsNameSet, sig_entry: usize,
                         ghost ok: { specs.csr.Accepts der × public ≡ specs.csr.spki_key der × names ≡ specs.csr.names der } }
pub fn verify_csr(log: &mut CryptoLog, der: &[u8], order_names: &DnsNameSet, prohibited: &KeySet)
    -> Result<VerifiedCsr, CsrError>
  ensures { result ≡ Ok c → c.der ≡ der.now × c.names ≡ order_names.now × c.public ∉ prohibited.now
            × log.new[c.sig_entry] ≡ Entry(Verify, CsrSelf, c.public, specs.csr.cri_span der.now, specs.csr.sig der.now, true) }
  ensures { completeness: an Accepts CSR with matching names and an allowed key, given log capacity, gives Ok
            exactly when the CsrSelf Verify entry that it appends is ok (no hidden refusal) }
```

`prohibited` is every public key that C knows: all account keys, both issuer keys, and the
`cat.test` TLS leaf key. `CsrError` is one of `Malformed` (not the exact DER
CertificationRequest envelope), `UnsupportedProfile` (any refusal inside a well-formed envelope,
inner DER included), `NameMismatch`, `KeyProhibited`, `BadSignature` or `LogFull` (CR-1, B-CR4,
B-CR8). The first five are reported as `badCSR`, and the evidence records which. A full log is
never reported as `BadSignature`: `LogFull` maps to `serverInternal`.

```rust
pub struct PreparedCertificate { tbs: Vec<u8>, issuer: IssuerId, serial: Serial, subject_public: PublicKey,
                                 issuer_public: Public87, role: u8,
                                 ghost ok: { tbs ≡ specs.x509.encode_tbs (model …) } }
pub fn prepare_root(pub87: &Public87, run_id, serial: SerialAlloc, now) -> Result<PreparedCertificate, IssueError>
pub fn prepare_intermediate(root: &IssuerInfo, pub87: &Public87, run_id, serial: SerialAlloc, now) -> Result<PreparedCertificate, IssueError>
pub fn prepare_leaf(csr: &VerifiedCsr, issuer: &IssuerInfo /* name, SKI, public key, role, notAfter, IssuerId */, serial: SerialAlloc,
                    now: UnixTime, profile: &ApprovedLeafProfile) -> Result<PreparedCertificate, IssueError>
  ensures { result ≡ Ok p → p.tbs ≡ specs.x509.encode_tbs (specs.x509.leaf_model issuer serial
                 (now − 60, min (now + 86400) issuer.not_after) csr.public csr.names)
            × p.serial ≡ serial.value × p.issuer ≡ issuer.id × specs.x509.cert_len87 (length p.tbs) ≤ 8192 }
  ensures { now + 86400 ≤ issuer.not_after is not required, but notBefore < notAfter is: else Err }
pub struct IssuedCertificate { der: Vec<u8>, prepared: PreparedCertificate, sig_entry: usize }
pub fn assemble(log: &CryptoLog, p: PreparedCertificate, sig: &Sig87, sig_entry: usize, issuer_public: &Public87, issuer: u64)
    -> IssuedCertificate
  requires { log[sig_entry] ≡ Entry(Sign, CertIssue, issuer_public, p.tbs, sig.now, true) × p.issuer ≡ issuer }
  requires bound { p.issuer_public ≡ issuer_public.now }
  ensures  { result.der ≡ specs.x509.encode_cert p.tbs alg87 sig.now }
pub fn issue_by_root(log: &mut CryptoLog, k: &RootKey, p: PreparedCertificate, issuer: u64, rnd: Rnd32)
    -> Result<IssuedCertificate, IssueRefusal>
pub fn issue_by_intermediate(log: &mut CryptoLog, k: &IntermediateKey, p: PreparedCertificate, issuer: u64, rnd: Rnd32)
    -> Result<IssuedCertificate, IssueRefusal>
pub enum IssueRefusal { Binding, Signing(SignError) }
```

**Preparation and issuer binding (CR-1, B-CR1, B-CR5, B-CR6; CR-9).** As built at rattle-pki
`1b15d58`, on rattle-pki `main` since `4f8c976`. Each preparation refuses with the first check that
fails, in the order given.

- **`prepare_root`.** `Validity` exactly when `t0 < 60` or `t0 + 86400` ≥ 2050 (UTCTime,
  D-X3); then `RunId`; then `Serial` when the token's value is not 1. Its issuer id comes from
  its token, so it has no `WrongIssuer`. Role 0. Its issuer key is its own key. It has an SKI
  and no AKI.
- **`prepare_intermediate`.** `WrongIssuer` when the token is another issuer's; then `RunId`;
  then `Validity`, an empty window included. Role 1. Its issuer key and AKI are the root's.
- **`prepare_leaf`.** `WrongIssuer`, then `Validity`.
- **`prepare_leaf_tbs` and the bootstrap leaf.** `Name` follows `WrongIssuer`. Names are at
  most 253 octets.
- **`bootstrap_prepare`.** `Validity`, then `RunId`, then `Ids`. The ids are unchanged on every
  refusal.
- `IssuerInfo` carries the issuer's public key and role, with `key_id ≡ ski public`. Each
  preparation records its role and its issuer's key.
- **At `c397699`.** Successful `prepare_root`, `prepare_intermediate`, `prepare_leaf_tbs`
  and `prepare_leaf` also give `serial8`. The serial is positive, below 2⁶³ and encodes
  in at most eight octets.
- **`assemble` at `c397699`.** This total function requires the `ok` Sign/CertIssue
  entry under `issuer_public` over `p.tbs` with `sig`, and `p.issuer ≡ issuer`. The caller
  must also establish that the preparation's recorded issuer key equals `issuer_public`
  (`bound`). The result retains that key and the 4,627-octet signature. Only
  `issue_by_*` checks the role.
- **`issue_by_*`.** Each makes one `sign_tbs_*` call and the assembly, with the exact log
  suffix, and requires `same_issuer` (`p.issuer ≡ issuer`).
  - It refuses with `Binding` **exactly** on a key or role mismatch (`ensures mismatch`:
    `Err(Binding)` ↔ mismatch). Nothing is signed, and the log is unchanged. A match means the
    signing key is the preparation's issuer key and the role is one that key signs (the root:
    its self-certificate and intermediates; the intermediate: leaves).
  - Every `Ok` and every `Signing(e)` implies the binding (`binds`, `signing_bound`).
  - Then `Signing(LogFull)` exactly at `LOG_LIMIT`, with the log unchanged; any other
    `Signing(e)` with the one failed entry; `Ok` with the one `ok` entry at the recorded index.
  - F's signer uses `issue_by_*`, so the binding is proved rather than left to
    `validate_server` (which does not compare the intermediate's AKI with the anchor). At the
    final pins (`ef67e27`) only one direction was proved (final libraries review, finding 1).

`SerialAlloc` is a linear token from the issuer's serial counter, and it is consumed. There is
one counter per issuer, shared by bootstrap and ACME issuance (H2).

**Bootstrap uses no CSR.** It calls `prepare_root`, `prepare_intermediate` and
`prepare_bootstrap_leaf`. The last takes the `cat.test` `TlsLeafKey`'s public key and the
reserved name directly. Each of the three has the same postconditions as `prepare_leaf`: the
`encode_tbs` equation of its own model, the serial from its token, the issuer, the validity
window of PROFILE.md's table, and the DER cap. `ApprovedLeafProfile` is the **unique** phase-1
leaf profile, a unit type, so `leaf_model` needs no further profile input.

```rust
pub struct ValidatedPeer { leaf_der: Vec<u8>, intermediate_der: Vec<u8>, leaf_public: Public65, identity: DnsName,
                           anchor: [u8; 48] /* SHA-384 of root SPKI */, leaf_validity: (UnixTime, UnixTime),
                           entries: (usize, usize), ghost ok: { … all of the below … } }
pub fn validate_server(log: &mut CryptoLog, anchor: &TrustAnchor, chain: &[&[u8]], expected: &DnsName, now: UnixTime)
    -> Result<ValidatedPeer, ValidationError>
  ensures { result ≡ Ok p →
      specs.path.Valid anchor.now chain.now expected.now now
    × length chain ≡ 2 × p.leaf_der ≡ chain[0] × p.intermediate_der ≡ chain[1]
    × p.leaf_public ≡ specs.x509.spki_key65 chain[0] × p.identity ≡ expected.now
    × p.anchor ≡ sha384 (anchor.spki) × p.leaf_validity ≡ specs.x509.validity chain[0]
    × log.new[p.entries.0] ≡ Entry(Verify, CertIssue, anchor.key, tbs_span chain[1], sig chain[1], true)
    × log.new[p.entries.1] ≡ Entry(Verify, CertIssue, spki_key87 chain[1], tbs_span chain[0], sig chain[0], true) }
  ensures { completeness: for an issued chain under the producer contracts and its root anchor,
            at the leaf's name, within both validities, with two free log slots →
            Ok with both Verify entries ok, or BadSignature at the first failed verification }
pub fn check_enrolled(p: &ValidatedPeer, expected_der: &[u8], expected_public: &Public65) -> bool
  ensures { result ≡ true ↔ p.leaf_der ≡ expected_der.now × p.leaf_public ≡ expected_public.now }
```

`round-trip-producers` at `c397699` gives this completeness result for the issued
chain and anchor. Successful signing alone does not establish successful verification.

**`specs.path.Valid`** fixes the following. The anchor is provisioned by name and key.

- **Shape.** Exactly [leaf, intermediate]. Both are v3, and there are no duplicate extension OIDs.
- **Extensions.** Each certificate has **exactly** the extension set in PROFILE.md's table for
  its role, with the stated criticality and bit values. Anything else is refused, critical or
  not: the validator implements no extension that it does not require.
- **Intermediate.** cA TRUE, pathLen 0, keyUsage exactly keyCertSign and cRLSign.
- **Leaf.** cA FALSE, keyUsage exactly digitalSignature, EKU containing serverAuth.
- **Linkage.** AKI of the leaf equals SKI of the intermediate. The intermediate's issuer is
  byte-equal to the anchor subject, and the leaf's issuer is byte-equal to the intermediate's
  subject.
- **Subject and identity.** The leaf subject is empty and the SAN is critical with **exactly
  one** dNSName, equal to `expected` after `dns_name_from_wire`.
- **Algorithms.** Exact algorithm identifiers.
- **Time.** `now` is inside both validities, inclusive.
- **No revocation.** This is a private PKI, a declared deviation.

**W0-D2-1 addition to I2 (owner B, consumer D2).** `validate_server` states its `CryptoLog`
framing on every return path, errors included: which entries it appended, in order. A full log
is a distinct error (`ValidationError::LogFull`), never folded into a validation failure. The
`ValidationError` → TLS alert mapping is the one agreed between B and D2 in rattle-tls
docs/PLAN-D2.md §4.5; B records its acknowledgement in rattle-pki docs/REVIEWS.md.

## I3. Sans-IO engines (providers E and D2, adapter F)

`step(&mut self, ev: Event) -> Step { consumed, actions }`. No engine owns a socket, a clock or
entropy.

**Buffer ownership (both engines).**

- **Input.** The adapter owns input. `Input(buf)` always presents the whole unconsumed input:
  the previous unconsumed suffix unchanged, then new bytes. This is a precondition stated
  against the engine's runtime record of the length that it has already scanned.
- **Consumption and suffix.** The engine reports `consumed`, keeps no input copies beyond its
  bounded message state, and never consumes bytes after the end of the current message.
- **Output.** The engine owns a bounded output queue. `Write(n)` exposes the queue's first n
  bytes, and `WriteCompleted(k)` with k ≤ n drops k of them.
- **Terminal states.** `Closed` and `Failed(e)` are absorbing. After `Failed`, only an
  already-queued fatal alert (TLS) or a bounded error response (HTTP, below) may still be
  drained. Queued **application data is discarded** on failure.

**HTTP/1.1 engine (E).** The client and server roles share one framing twin.

- **Server.**
  - `Request(id, r)` is emitted only if `specs.http1.parse_request buf ≡ Complete(r, consumed)`.
  - Invalid or unsupported input moves the engine to `Failed` *after* queueing the twin's
    bounded error response, `specs.http1.error_response e head date`: 400, 413, 414, 431 or 501
    (CR-1, E-CR1). It carries `Date`, the IMF-fixdate F passes to `Server::open(auth, date)`, which
    refuses another shape. When the received bytes begin with `HEAD SP`, only the head is written,
    with the GET form's `Content-Length`. A response that cannot be encoded is replaced by the
    same form's 500. No request is dispatched.
  - The serializer satisfies `specs.http1.parse_response m (serialize_response resp) ≡ Complete(resp, |bytes|)`.
- **Client.**
  - `serialize_request(req)` satisfies `specs.http1.parse_request (serialize_request req) ≡ Complete(req, |bytes|)`.
  - `Response(id, resp)` is emitted only if
    `specs.http1.parse_response method_of(id) buf ≡ Complete(resp, consumed)`.
  - There is one outstanding request.
  - 1xx interim responses are refused in phase 1, as a declared deviation.
  - A body-bearing response without Content-Length is refused, never read as close-delimited.
- **Partitions.** For every partition of a byte string into `Input` events, the sequence of
  **non-`NeedInput`** actions, the final cumulative consumption and the final state's observable
  projection equal those of one `Input` of the whole string. EOF outcomes are compared
  separately.

**TLS 1.3 engine (D2).**

```rust
enum TlsEvent<'a>  { NetInput(&'a [u8]), NetEof, NetWriteCompleted(usize), AppSend(&'a [u8]), AppClose }
enum TlsAction     { NeedInput, NetWrite(usize), HandshakeComplete(HandshakeFacts), AppData(Vec<u8>),
                     AppEof { close_notify: bool }, Close, Fail(Alert) }
pub struct ClientEntropy { random: [u8; 32], mlkem_seed: [u8; 64], x25519: [u8; 32] }               // rattle_x25519mlkem768::client_share
pub struct ServerEntropy { random: [u8; 32], mlkem_m: [u8; 32], x25519: [u8; 32], cv_rnd: Rnd32 }   // ::server_respond, sign_tls_cv
```

Each entropy value is consumed once, by move. `HandshakeFacts` has a private constructor. It
holds the role, version, suite, group, CertificateVerify scheme, certificate signature scheme
(from `ValidatedPeer`), ALPN and SNI, all as received or sent in this handshake's messages,
plus the client's `ValidatedPeer` and the log index of the CertificateVerify entry.

**The client contract.**

1. **`HandshakeComplete(f)`** is emitted only when all of the following hold:
   - (a) ServerHello and EncryptedExtensions carry exactly the profile's values.
   - (b) `f.peer` is `validate_server(log, cfg.anchor, chain, cfg.expected, cfg.now)`'s `Ok`, on the chain received in this connection.
   - (c) The log has an entry `Entry(Verify, TlsServerCv, f.peer.leaf_public, tls_cv(TH_cert), sig_cv, true)`. It was appended in this connection. `TH_cert` is the SHA-384 of this connection's transcript through Certificate, `sig_cv` is the received signature, and the received scheme is 0x0905.
   - (d) The received server `verify_data` equals `HMAC-SHA-384(finished_key, TH_cv)`, compared in full. Here `finished_key = HKDF-Expand-Label(server_handshake_traffic_secret, "finished", "", 48)` and `TH_cv` runs through the server's CertificateVerify (RFC 9846 §4.5.3, D1's `verify_finished`).
2. **The client Finished** is `HMAC-SHA-384(client finished_key, TH_sfin)`, with `TH_sfin` through the server Finished.
3. **Application data.** The concatenation of all `AppData` payloads, in order, equals the concatenation of the *admitted* application_data plaintexts opened under the server application traffic key (W0-D2-1: those the engine accepted, in record order, before any failure or closure; see rattle-tls docs/PLAN-D2.md §5.1). That key derives (D1) from this transcript through server Finished and the 64-byte secret that `client_finish` returned for this connection's share. There is no omission, duplication or reordering, and nothing arrives before `HandshakeComplete`.
4. **Sending.** `AppSend` bytes are sealed in order under the client application key, only after the client Finished is queued.

**The server contract** mirrors this:

- Its CertificateVerify carries `s` from `sign_tls_cv(log, cfg.key, TH_cert)`.
- Its Finished uses the server `finished_key` over `TH_cv`.
- It emits no `AppData` before the client Finished verifies, using the client `finished_key` over `TH_sfin`.

**The detailed acceptance matrix is frozen in D2's plan.** It must cover:

- unknown parameters and extensions, which are ignored;
- duplicate extensions and placement (`illegal_parameter`);
- unsolicited server extensions (`unsupported_extension`);
- session-ID echo, legacy compression, empty versus absent `key_share`, and wrong share lengths;
- the hybrid library's distinct outcomes and alerts (`rattle_x25519mlkem768::alert`);
- record boundaries at key changes, and no interleaving inside a fragmented handshake message;
- an alert length of exactly 2 bytes;
- directional `close_notify` against transport EOF, `user_canceled`, and immediate fatal closure.

**The HTTPS adapter and the health driver (F).**

- **Both directions.** HTTP engine input is exactly the in-order concatenation of `AppData`.
  TLS `AppSend` input is exactly the HTTP engine's output, in order. Nothing passes before
  `HandshakeComplete`.
- **The health driver** reports `Accepted(b)` exactly when all of the following hold on **one
  fresh** client connection to `example.test:P2`:
  - `HandshakeComplete(f)` with `check_enrolled(f.peer, D_P, K)`, where D_P is the DER that it downloaded and installed and K is its generated key;
  - it submitted exactly `GET /health HTTP/1.1` with `Host: example.test:P2`;
  - it received `Response(id, 200, body b)` associated with that request, with `b` equal to the known body.
- **What stays unproved.** Socket delivery is assumption A-TRANS.

## I4. ACME model (provider A)

**Identifiers.** `AccountId`, `OrderId`, `AuthzId`, `ChallengeId`, `OperationId`, `CertId`,
`IssuerId` and `Serial` are distinct newtypes. Nonces are not in A's model: they are F's
`NonceStore`.

**The authenticated request.** F's `authenticate` builds it. A ghost *invariant* field, proved
at construction, ties every field to the decoded envelope.

```rust
pub struct AuthenticatedRequest {
    jws: JwsVerified,              // C's result, carried at runtime: decoded header, payload bytes, the log entry index
    principal: Principal,          // Account(AccountId) | NewAccountKey(Public65)
    op: Operation, resource: ResourceId, url: Vec<u8>, payload: Payload,
    ghost bound: { url ≡ jws.header.url × payload ≡ specs.acme.decode op jws.payload
                   × principal ≡ resolve jws.header.(kid|jwk) × op, resource ≡ route_of url },
}
```

**The transition function.** It is pure. Time `now` is sampled once by F, at the start of each
transition.

```rust
pub fn transition(s: &mut AcmeState, input: Input, now: UnixTime) -> (Effects, Option<Reply>)
enum Input  { Request(AuthenticatedRequest, Option<Result<VerifiedCsr, CsrError>>),
              ChallengeResult(ChallengeId, Attempt, Valid | Invalid),
              PolicyResult(OperationId, Approve(ApprovedLeafProfile) | Deny),
              PolicyLost(OperationId),                                   // injection: before_reservation
              SignExecuted(OperationId),                                 // the signer called sign_tbs_intermediate
              SignCompleted(OperationId, Signed(Sig87, entry) | Failed(SignError) | Uncertain),
              SignNotExecuted(OperationId),                              // the token was dropped unexecuted (after_reservation)
              Reconcile(OperationId, FoundSignature(Sig87, entry) | NotSigned) }  // operator input, never from HTTP
enum Effect { ValidateChallenge(ChallengeId, Attempt, KeyAuthorization),
              EvaluatePolicy(PolicyRequest),                            // stored immutably in s, by OperationId
              Sign(SignAuthorization) }                                 // a linear token: not Clone, consumed by the signer
```

**Binding one operation end to end.**

- **Finalize.** A `Finalize` request is accepted only if the supplied `VerifiedCsr` has
  `c.der ≡ payload.csr_der` (the CSR bytes inside *this* authenticated request),
  `c.names ≡ order.names`, and `c.public ∉ known_keys(s)` re-checked against current state.
- **The policy request.** The transition then stores
  `PolicyRequest { op, account, order, csr: c, profile }`. It is immutable.
- **Policy results.** `PolicyResult(op, _)` is accepted only for an outstanding `PolicyRequest`.
- **Approval.** The reservation is built from the **stored** request:
  `Reservation { op, order, account, issuer, serial, csr, profile, tbs = prepare_leaf(csr, issuer, serial, now, profile).tbs }`.
  The serial is allocated in the same transition.
- **The signing effect.** `Sign` carries a `SignAuthorization { op, tbs }`, which only this
  transition can create.
- **The signer.** It is F's proved component, owning the issuer keys. Its only entry point
  consumes one token, opens the signer execution's own `CryptoLog`, and **appends
  `Invoked(op)` to its `SignerHistory`** before calling `sign_tbs_intermediate` once. The
  history is append-only and private, like the log. The call's log entry is **the production
  record**: an `ok` `(Sign, CertIssue, intermediate.public, tbs, sig)` entry exists exactly
  when the primitive returned a signature.
  **This rule stands (CR-9).** `Invoked(op)` is recorded no later than the signing call (with
  `issue_by_intermediate`, its one `sign_tbs_intermediate`). At the final pins F's signer called
  `issue_by_intermediate` first and appended `Invoked` afterwards (final composition review,
  finding 5). F changes its signer to comply in CR-9.
- **Dropping a token.** A token that the signer drops without calling appends
  `NotInvoked(op)`. Only the signer's own code path can append it.
- **What A's transition sees.** It reads the `SignerHistory` and the signer logs as part of its
  state. Every signing input is accepted only against them:
  - **`SignExecuted(op)`** only if `Invoked(op)` is recorded.
  - **`SignCompleted(op, Signed(sig, e))`** only if `e` is that operation's `ok` production
    record with `tbs = reservation.tbs` and signature `sig`.
  - **`Reconcile(op, FoundSignature(e))`** only for that same recorded production entry.
  - **`Reconcile(op, NotSigned)`** only if `NotInvoked(op)` is recorded. The absence of a
    delivered notification is never evidence of non-execution.
- **Commit.** Then `assemble` builds the DER, the store inserts it, and the reply is produced
  in the same transition.

**Counters.** They are kept per operation, per order and globally, and they replace the
earlier three-counter accounting.

| Counter | Incremented when |
|---|---|
| `sign_effects_emitted` | the transition emits `Sign(token)` |
| `sign_actions` | the signer records `Invoked(op)` in its own history, no later than its call to `sign_tbs_intermediate` (CR-1, A-CR1) |
| `sign_successes` | an `ok` production record exists in the signer's log for the operation. It is counted from that record, independently of whether any completion is delivered. |
| `signatures` | a matching signature is accepted, by `SignCompleted(Signed)` or `Reconcile(FoundSignature)`, at most once per operation |
| `commits` | DER is inserted in the immutable certificate store |

Accepted `SignExecuted(op)` inputs are counted separately as `executed_acks`, which is not one of
the five counters: `executed_acks ≤ sign_actions` always, with equality at every dispatch boundary
under F's signer protocol (CR-1, A-CR1). Read as "`SignExecuted` accepted", H1's
`sign_successes ≤ sign_actions` would fail between the signer's call and the delivery of
`SignExecuted`.

**History invariants.** These are proved over every finite input sequence. A's twin is the
specification.

| # | Invariant |
|---|---|
| H1 | For each order: `commits ≤ signatures ≤ sign_successes ≤ sign_actions ≤ sign_effects_emitted ≤ 1`, ever (`sign_successes` is bounded by F's signer protocol, which refines A's history) |
| H2 | Each `Sign` is emitted in the transition that creates a fresh reservation. `(IssuerId, Serial)` is unique across bootstrap and ACME issuance. Each `SignAuthorization` is consumed at most once. |
| H3 | Each input naming an `OperationId` changes state only if it matches that operation's outstanding stage: policy pending, signing, or uncertain. Stale, duplicate or reordered challenge, policy, sign and reconcile inputs are no-ops, recorded as such. |
| H4 | `Uncertain` never leads to another `Sign` for that order. `Reconcile(NotSigned)` is accepted only when no `SignExecuted` was recorded. Otherwise only `FoundSignature`, matching the reservation's TBS and the intermediate key, resolves it, and the order otherwise stays `processing`. |
| H5 | A success reply for a finalize, or a `valid` order, implies `commits = 1` in that state, with the committed DER equal to `encode_cert(reservation.tbs, alg87, sig)` |
| H6 | Committed DER never changes. A `valid` order never changes status. Issuance facts never change, while availability can. |
| H7 | A `Sign` for order O implies all of the following: a `Finalize` for O was accepted while O was `ready`, from O's owner; every authorization of O was `valid` and unexpired at that finalize's `now`; the stored `PolicyRequest` holds a `VerifiedCsr` whose DER is the finalize payload's CSR, with exactly O's names and a key outside `known_keys`; and the accepted `PolicyResult` for that request was `Approve` |
| H8 | Under the `DenyAll` policy configuration, ACME `sign_effects_emitted` is 0 for every order, ever. That is a history invariant with no premise. An order becomes `invalid` by denial only when a matching `PolicyResult(op, Deny)` is accepted. |
| H9 | Ownership is checked **before** any status is disclosed. Replies about an order, authorization, challenge or certificate go only to its owner. |
| H10 | A finalize on an order that is not `ready` returns `orderNotReady` and changes nothing except expiry processing, which is applied first at `now`. A `badCSR` leaves the order `ready`. |
| H11 | **Staged key sets.** At bootstrap, the root, intermediate and `cat.test` keys are pairwise distinct. At newAccount, the key ∉ the issuer keys ∪ the TLS leaf keys ∪ every CSR key already accepted. At CSR acceptance, the key ∉ the account keys ∪ the issuer keys ∪ the TLS leaf keys. So no key ever serves two roles in C's lifetime. |
| H12 | **Reserved names.** `cat.test` belongs to bootstrap only. newOrder for a reserved name is refused (`rejectedIdentifier`), and no reservation, `PolicyRequest` or `prepare_leaf` input ever names one. Phase 1 issues ACME certificates only for `example.test`. |

**Expiry.** Pending and ready orders, and pending authorizations, expire 1 h after creation and
become `invalid`. `processing` (including Uncertain) and `valid` orders, and `valid`
authorizations, do not expire (D-A6, CR-2); their `expires` is informational. A `valid` order's
certificate stays available for the issuer's lifetime.

**The complete transition table is frozen in A's plan.** It covers input × pre-state × guard ×
state change × effect × reply, including fault inputs and out-of-state inputs. A's first
deliverable is that table, reviewed by Astra.

## F's binding: nonces, authentication, dispatch and the signer

- **`NonceStore`.**
  - Nonces are 16 bytes from `OsEntropy`.
  - Outstanding nonces are limited to 1,024, oldest evicted first.
  - Freshness is a **probabilistic premise**: 128-bit random values under A-ENT, not a
    proved global invariant.
  - `invalidate(n)` is atomic and makes `n` permanently unusable, by keeping a bounded record
    of recently consumed nonces. A nonce older than that record is unknown, and unknown means
    `badNonce`.
- **`authenticate(http_request, route)`.** It works in this order:
  1. the body limit;
  2. a **bounded parse of the protected header only**: base64url and JSON within the PROFILE
     limits. Its `nonce` is **invalidated immediately**, whatever happens next
     (RFC 8555 §6.5). An unparseable protected header is `malformed`, and no nonce can be
     identified;
  3. C's `verify_jws(log, body, advertised URL, key lookup)`. This runs, in ACME.md's error order,
     the algorithm and key checks, then the header and URL checks, then key resolution through
     `KeyLookup` (`kid` gives `accountDoesNotExist` when unknown, and `jwk` is allowed only on
     newAccount), then the signature;
  4. the typed payload decode.

  The ordered error table is in ACME.md. **Refusals and observations (CR-14).**
  The [dispatcher](https://github.com/mikekelly/rattle-cat/blob/7a950787720672963852f5cff30d10b5f2831150/app/dispatch/src/lib.rt)
  records five `Crossed` fields per dispatch. These are `authenticated`,
  `csr_verified`, `transitions`, `signer_runs` and `leaves`.

  - **Proved.** For a returned `Response` on the `Refused`, `Directory` or `NewNonce`
    path, `quiet` gives two false flags and three zero counts. `quiet_fault` gives
    the same result for `Faulted`. CSR verification and transitions are credited
    only after authentication (`ordered`).
  - **Proved.** A recorded authentication refusal implies those five values
    (`refusal`). With authentication false, `isolated` gives an empty transition
    call trace, an unchanged core (ACME state, signer and configuration) and an
    unchanged transition counter. This includes a refusal whose response was
    dropped after a failed nonce draw. A `Dropped` result alone says nothing
    about whether authentication succeeded or transitions took place.
  - **Driver observation.** The [CA driver](https://github.com/mikekelly/rattle-cat/blob/7a950787720672963852f5cff30d10b5f2831150/app/ca/src/main.rs)
    records `ca:dispatch` when it dispatches the request, independently of the
    outcome. This observation gives no credit for authentication or signing.
  - **Remaining scope.** The one `Replay-Nonce` field on a returned non-directory
    response is proved. Its value's relationship to the issued nonce, the clock
    call history and the link from model requests across the run to the
    dispatches that authenticated them remain open.
- **The dispatcher.** It produces exactly one logical response per dispatch, with one
  finalization path that adds `Replay-Nonce`.
- **The signer.**
  - It owns `IntermediateKey` and `RootKey` by move, and nothing else can reach them.
  - It accepts only `SignAuthorization` tokens and bootstrap requests.
  - Each token is used at most once, and F's signer record counts its executions and successes.
  - Signature bytes flow only into `assemble`.
  - **The stand-in signer is test-only (CR-9).** It belongs in a test-only target, and the
    production `ca` driver must not link it. At the final pins `cat_acme` exported both the
    signer and the stand-in, and `ca` depended on `cat_acme` directly (final composition review,
    finding 5).

**C's result** (`rattle-jose`):

```rust
pub struct JwsVerified { header: ProtectedHeader /* alg, nonce, url, Kid(Vec<u8>) | Jwk(Public65) */,
                         payload: Vec<u8>, entry: usize,
                         ghost ok: { (header, payload) ≡ specs.jws.decode body × specs.jws.Accepts body } }
pub fn verify_jws(log: &mut CryptoLog, body: &[u8], expected_url: &[u8], keys: &impl KeyLookup)
    -> Result<JwsVerified, JwsError>
  ensures { result ≡ Ok j → (j.header, j.payload) ≡ specs.jws.decode body.now
            × j.header.url ≡ expected_url.now × j.header.alg ≡ "ML-DSA-65"
            × log.new[j.entry] ≡ Entry(Verify, Jws, key_of j.header keys, specs.jws.signing_input body.now,
                                       specs.jws.sig body.now, true) }
```

`specs.jws.decode` is the exact decoder of the JOSE profile: original components, duplicate-free
members, and `jwk` xor `kid`.

**As built (CR-7).** `JwsError = Refused(Refusal) | LogFull | BadSignature`, with `Refusal` one of
`Unreadable`, `BadSignatureAlgorithm`, `BadPublicKey`, `Malformed`, `WrongUrl`, `WrongKeyForm`,
`AccountDoesNotExist` (ACME.md rows 4 and 6–10). `LogFull` is returned when the pre-signature
verdict passed and the log is at `LOG_LIMIT`, with the log unchanged and no signature check; F
maps it to `500 serverInternal` (C-CR1). Whether the protected header, and so the nonce, is
identified is decided by the same bounded parser as the verdict (C-CR4, ACME.md row 4): a body
outside the JSON subset identifies no nonce, and a defect the subset accepts does not prevent
identification.

## I5. Evidence

The machine-checkable schema (v3 since CR-10: CR-9 changed required fields, so v2 is not reused; v3 was amended in place before its release in CR-11, so that the profile revision is a bounded integer that the cases check against PROFILE.md's exact revision; v2 was CR-8's, rattle-cat `evidence/SCHEMA-V2.md`; v1 was revised before first use in Wave 0 revision 2) and the
validator are in `rattle-cat/evidence/`. The launcher that produces integration evidence is
`rattle-cat/acceptance/run.py --provider command`.

**What the schema represents.**

- **Origin.** Evidence is **assembled by the launcher** from per-driver observation files that
  it collected from drivers it launched itself.
- **An allowlist.** Every object is closed, every string pattern is exact, numbers are bounded,
  and strings are at most 64 characters.
- **Records.** `run`, `boundaries` (computed by the launcher), `connections`, `credentials`,
  `fingerprint_observations`, `enrollment`, `acme` (transitions, orders with all five counters,
  issuers, injections), `http`, `health`, `claims`, `external_checks` (run by the launcher) and
  `outcome`.

**Excluded, with no field that can hold them:**

- private keys, seeds and `rnd`;
- JWS material, nonces, challenge tokens and key authorizations;
- traffic secrets, transcript hashes and shared secrets;
- every HTTP body except the known health body's SHA-256.

**Residual risk.** A fingerprint field could still carry 32 secret bytes if an emitter is wrong.

**The emitter's contract (F).**

- **Proved observations.** Each `*_sha256` is the SHA-256 of the named public object's
  bytes at the named point, and each counter is read from model state. The contract of
  `dispatch` covers `authenticated`, `csr_verified`, the transitions, signer runs and leaves.
- **Success observations (CR-11, CR-13 (a)).** An item may leave `ADAPTER_ITEMS` only
  when a proved function computes the observation and its contract states what it means.
  The [case definitions](https://github.com/mikekelly/rattle-cat/blob/c5195f3aae03453b0de5c937113f72330e9b7864/acceptance/cases.py)
  keep the required items per case unchanged. For items reported by the owning, attested
  process, the launcher sets `crossed_by: tested_adapter` for `ca:socket` and `enroll:socket`
  and `crossed_by: checked` for all others. Proof of the socket observations remains
  **Open**. The label `checked` alone attests only to the owner's report.
- **Reviewed and tested.** The final serialization and the write to the run directory. Driver
  output has no Rattle contract (THEOREM.md).
- **Live runs.** They never write seeds, `rnd` or entropy anywhere. Only fixture runs may name
  their public fixture seed.

**HTTPS observations (CR-13 (a)).** Four items meet the rule above. F's
[adapter contracts](https://github.com/mikekelly/rattle-cat/blob/c5195f3aae03453b0de5c937113f72330e9b7864/app/https/src/lib.rt)
use E's HTTP results and D2's TLS interface.

| Item | Function | What success establishes |
|---|---|---|
| `ca:http_server`, `enroll:http_server_origin` | `ServerWrite::responded` | The admitted bytes complete a request of the dispatched method. The HTTP server is closed and TLS accepted the complete response queue, exactly the intended serialization. |
| `enroll:http_client` | `ClientRead::answer` | TLS accepted the whole submitted encoding of a request with the client's method and authority. The HTTP client is done and the parser reads the returned response from the admitted stream. |
| `enroll:health` | `ClientRead::health` | The same client guarantees hold and the response has status 200 and body `specs.HEALTH_BODY`. |

[`Completes` and `Submitted`](https://github.com/mikekelly/rattle-cat/blob/c5195f3aae03453b0de5c937113f72330e9b7864/app/https/specs/Model.antt)
each quantify over a request. Neither identifies a particular application operation.
Transcription by `conn.rs` and the drivers, event order and the link to that
connection's authenticated bytes still rely on tests.

**TLS failure origin (CR-13 (b)).** F uses the proved `failure_view` to map D2's
`Client::failure` or `Server::failure` and the presence of a validation error to
existing v3 values. Observer and peer each denote the corresponding `client` or
`server`. An alert number alone cannot identify the origin.

| Origin | `failures[].decided_by` | `failures[].category` |
|---|---|---|
| `RefusedRecord` | observer | `record` |
| `RefusedHandshake` | observer | `handshake_message` |
| `RefusedMessage` with `validation_error` | observer | `certificate` |
| Other `RefusedMessage` or `Local` | observer | `unknown` |
| `PeerAlert` | peer | `unknown` |
| `TransportEof` | `unknown` | `unknown` |

The cases allow a known side with an unknown category. D2 gives the message's phase
without identifying its exact refusal stage. Encoding strings and assembling the
record remain tested. Adding categories for local failures, peer alerts or transport
EOF would require a separate ruling and a new schema version. CR-13 leaves the schema,
validator and composition claims unchanged.

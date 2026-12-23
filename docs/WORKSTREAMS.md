# Workstreams

Frozen by Wave 0, 20 December 2026, **revision 3**. Revision 2 followed Astra's Wave 0 review (REVIEWS.md W0-R1), and revision 3 its re-review (W0-R2). There are seven workstreams. Each lead is an Opus 5.5 lead
at extra-high effort, writes its own plan, has that plan reviewed by Astra before executing, and
gets a conformance review on a fixed revision at the end. These documents are the shared
starting point. Read them before planning: PROFILE, INTERFACES, THEOREM, ACME, MANIFEST and
CONVENTIONS.

## Changes affecting running workstreams

Newest first. Each entry names the document, the section, and the workstreams that must act.

**CR-14 (23 December 2026, F).** The focused Astra recheck at `935ce40`
found that INTERFACES I4 still extended `quiet` to all boundary items and
listed dropped refusal isolation as open. F proposed narrowing the statement
to the five fields in `Crossed` and citing `refusal` and `isolated` separately.
Approved and applied in I4. The driver's `ca:dispatch` observation remains
independent. No code, contract, schema or claim label changed.

**CR-13 (23 December 2026).** The programme coordinator accepts the two
[proposed corrections](PROPOSALS.md#cr-13) to the evidence description. These
document behaviour already present at rattle-cat `4104c40`. They preserve the
schema, required items, emitted hypotheses and implication labels.

1. **(a) INTERFACES I5 and THEOREM, “Boundaries and scenario coverage” (F, E, D2).**
   A checked HTTPS observation requires a proved function stating its meaning and
   an attested owner. Four local observations meet that condition. Both sockets
   remain tested. Transcription, ordering and the correspondence between TLS and
   HTTP on the same connection remain separate obligations.
2. **(b) INTERFACES I5, failure records (F, D2).** Use D2's proved failure origin
   within v3's existing values, including a known endpoint with an unknown category.
   More detailed failure categories would require a separate schema decision.

**CR-13 evidence and pin update (23 December, A, B, C, D1, D2, E and F).**
The same review of the [status proposals](PROPOSALS.md#proposed-status-changes)
updates the evidence behind THEOREM's existing claims, states I2's issuer-key
precondition and records the published root overrides in CONVENTIONS. The new
CAT pin set takes TLS `5427985` and ML-DSA `eac8947` after compatibility builds
at `e400506` and `aa21c53`. The current integration result must come from a fresh
gate. PROFILE and the I5 schema stay unchanged. No I0, AKI, routing or schema
expansion is decided here.

**CR-3 notice (23 Dec 2026, B, C, D2 and F).** The edits under `shared/` affect only its README.
They distinguish the review and gate revisions and record the follow-up KeyGen review. No sources, tests or build inputs change.

**CR-12 (21 Dec 2026): H-SHA256 after rattle-sha2's SHA-256 proof.** THEOREM.md's assumption
ledger still gave H-SHA256's source as "Whatever C's rattle-sha2 extension proves. Tested until
then." C's extension is proved and published: rattle-sha2's `main` has one-shot SHA-256 since
`917a2f2`, the commit that rattle-cat and rattle-jose pin, and rattle-sha2 `docs/CLAIMS.md` states
what is proved. CR-7 and C-R2 had already noted that H-SHA256 could be promoted for the bounded
one-shot contract.

**Ruling on the frozen documents** (applied in this round):

1. **(a) THEOREM.md, "Assumption ledger", "Functional hypotheses", H-SHA256's source.** It now
   states what rattle-sha2 proves and what it does not. Proved: `sha2::sha256` computes the
   twin's SHA-256 (`fips180/specs/Sha256.antt`) for every input of at most 2^61 − 1 bytes, a
   precondition that each caller proves; `sha2` is total. Not proved: that the twin is FIPS
   180-4's SHA-256. That agreement is **Reviewed** (line by line, and in C-R2), and the twin's 9
   known answers are proved by evaluation. Streaming SHA-256, HMAC-SHA-256 and SHA-224 are not
   ported. The row's statement and every other row are unchanged.

**Workstreams affected.** None must change code: C and F already call the proved `sha2::sha256`.
C and F acknowledge the change in their `docs/REVIEWS.md` (rattle-jose's thumbprints; rattle-cat's
SHA-256 fingerprints, which its claims give as "Proved, given H-SHA256").

**CR-11 (21 Dec, 00:07 UTC): the final consistency check.** Astra's final check (REVIEWS.md,
`astra-final-check`; clean checkouts, rattle-cat `db9e3e3`, rattle-http
`73887f8`) found **"Does not conform"**, with C3, C6 and the versioning each **"Partly"**. This
is the last consistency round before publication.

- **What stands.** Both positive log-entry implications of `dispatch` are established, signer
  credit requires a successful production, and the six adapter items are separated in the
  launcher and the archived evidence. I-L, `ClientTls`, the enrollment timeout and D-T9 are
  corrected, an unavailable failure origin is honestly `unknown`, and L13 is accurately marked
  partly fixed. No dispatcher postcondition was weakened.
- **What remained.** INTERFACES.md I5 and THEOREM.md still claimed universal proved success
  observations (C3). R-POLICY was missing from rattle-cat's claims, claims matrix, CA emitter and
  archived claims, schema v3 could not express it, and rattle-cat README:93 overstated `quiet`
  for authentication refusals generally (C6). A fresh gate would fail validation: `run.py` reads
  PROFILE revision 7, while schema v3 required exactly 6 (versioning).

**Rulings:**

1. **The success observations, split (INTERFACES.md I5, THEOREM.md "Boundaries"; applied).**
   Proved: the dispatcher's observations (`authenticated`, `csr_verified`, the transitions,
   signer runs and leaves), per `dispatch`'s ensures. Tested only: the six HTTPS and socket
   items `ca:socket`, `enroll:socket`, `ca:http_server`, `enroll:http_client`,
   `enroll:http_server_origin` and `enroll:health`, observed by tested adapter code
   (`crossed_by: tested_adapter`); proving them is Open.
2. **R-POLICY propagated (F).** Into rattle-cat's claims, the claims matrix, the CA's emitter and
   the schema, so that I-D and T5-deny carry it everywhere they are claimed.
3. **`quiet` narrowed (F).** rattle-cat README:93 states `quiet` for its proved result paths only.
4. **Schema v3 amended in place (F).** It was never released, so it is amended rather than
   bumped: the profile revision becomes a bounded integer, and `cases.py` checks that it equals
   PROFILE.md's revision exactly. CONVENTIONS.md's change procedure and INTERFACES.md I5 say so
   (applied).
5. **One final gate (F).** After publication's pin conversion, with its archive retained.

**CR-10 (20 Dec, 23:41 UTC): the re-review's remaining findings.** Astra's re-review of the CR-9
fix round (REVIEWS.md, `astra-final-rereview`; clean checkouts, rattle-cat `8a3450f` with the gate at `080745a`) found
**"Does not conform"**. Eight of the ten blocking findings are resolved (C1, C2, C4, C5, L1–L4).
C3 and C6 are partly resolved, and the evidence versioning is a new blocker. The three archived
integration passes are credible, and all 28 claims in each case match the published matrix.

**Rulings on the frozen documents** (applied in this round):

1. **INTERFACES.md, F's `authenticate` (C6).** The assertion that every authentication refusal
   provably reaches no transition is removed. What is proved is stated: `refused`, `quiet` and
   `ordered`; refusal paths cross nothing. Every-refusal isolation and the full dispatch trace
   are **Open**.
2. **THEOREM.md, R-POLICY (C6; owner F).** Preservation of the launch-selected policy across the
   run is an open implementation premise. I-D and T5-deny are also conditional on it. The
   dispatcher proves that each stepped decision equals `decide cfg.policy` of the `Pair`'s own
   configuration, not that this configuration is the one launched.
3. **THEOREM.md, I-L and R-TLS-HIST (C9, C8).** Updated to the revised code. `t5-lost` gives
   prefix safety, and `t5-recovered` binds the final certificate URL to a `valid`-order reply in
   the trace. The `ClientTls` fold keeps the client role, configuration and log identity; the
   accepted-send equation is still missing.
4. **Evidence schema v3 (blocker 3).** CR-9 changed required fields while keeping version 2, so
   F renames the changed schema v3. INTERFACES.md I5, the exit gate below and CONVENTIONS.md
   ("any change to I5's required fields bumps `schema_version`") say so.
5. **PROFILE.md revision 7, D-T9 (C11, C15).** D-T9 said that the injected loss omits
   `close_notify`, but the implementation sends it (rattle-cat `app/https/src/conn.rs`,
   `close_without_response`). Corrected from F's description: after A's commit `ca` drops the
   finalize response, so no response bytes are written; the CA sends its own `close_notify`;
   the client reads it without a response, ends the exchange and sends its own. The connection
   closes in order with the response missing, as the archive records (server ending
   `injected_loss`, client `orderly`, `close_notify` sent and received both true on each side).
   D-T9 still covers driver timeouts and a broken adapter as unclean ends. The launcher reads
   PROFILE's revision from PROFILE.md; the gate is rerun after publication's pin conversion.

**Rulings sent to the leads:**

- **F (A/F lead).**
  - **C3 (blocker 1).** Prove the positive, operation-specific success implications against
    the relevant results or log entries, HTTP delivery and response completion included, and
    credit `ca:signer` from a successful execution, not from `Invoked`. Otherwise narrow the
    HTTPS items with honest labels. Correct `docs/HANDOFF.md:134` until then. **F's choices:**
    (a) the dispatcher's success clauses are proved; (b) the signer is credited only from `ok`
    production records; (c) six HTTPS and socket items are narrowed to
    `crossed_by: tested_adapter`, with their proof Open.
  - **C6 (blocker 2).** Finish the narrowing: README:90's clock-sample and rendering language
    (`Clock::now` has no call-history contract; `cert_der` proves a lookup relation, and
    rendering is tested), and PROOFS.md:209–211's policy pin; R-POLICY as above.
  - **Versioning (blocker 3).** The changed schema becomes v3, the launcher reads PROFILE's
    revision from PROFILE.md (it hard-coded 5; PROFILE is now revision 7), and a matching gate
    archive is kept.
  - **Small should-fixes (C11, C15).** Export the failure origin explicitly instead of
    inferring it from alert numbers; set `timed_out` on the enrollment timeout; the exact
    injected-loss closure description for D-T9 (ruling 5).
- **D (TLS lead; L13).** Dispose of L13 in rattle-tls: the D2 plant records still in prose get
  their exact replacements and diagnostics, or rattle-tls `docs/REVIEWS.md` records why not.

**CR-9 (20 Dec, 22:50 UTC): the final reviews and their dispositions.** Astra's two final
programme conformance reviews (REVIEWS.md, `astra-final-2026-12-20`: the composition, findings
1–17, and the libraries, findings 1–16) both found **"Does not conform"** at the gate's pins.
The three gate runs are credible integration successes. The findings concern the strength of
the claims, the evidence contract and departures from the frozen profile. Below, "comp. n" and
"lib. n" are the reviews' finding numbers.

**Rulings on the frozen documents** (applied in this round):

1. **I-5 and I-6 (comp. 1).** Both complete implications are **tested only**, pending (a) a
   dispatcher postcondition connecting a successful certificate response to the authenticated
   owner, the requested certificate and the exact chain, and (b) a dispatcher history refinement
   connecting the authenticated finalize, the stored CSR, the signer's execution and the commit.
   The component proofs stay Proved as separate statements: F's DER-store invariant and lookup
   relation, and B's encoding. THEOREM.md's implications table gains a status column.
2. **I-8 and the T5 composition (comp. 2).** THEOREM.md's ledger gains "Open implementation
   refinements", which are not hypotheses about the world:
   - **R-TLS-HIST**, the concrete TLS connection's history: one transcript decomposition shared
     by `ValOk`, `CertEnd` and `DoneOk`, the application keys, a named validation time, and the
     link from wire input to the engine's state (D's open items under CR-6);
   - **R-APP**, the association of authenticated application bytes with HTTP requests and
     responses on that connection (F's adapter ordering).

   I-1, I-2 and I-4 stay tested only. I-8, I-D, I-L, T5, T5-deny and T5-lost are **reviewed,
   conditional on R-TLS-HIST and R-APP**, and I-9 is **reviewed, conditional on R-TLS-HIST**,
   with the reviewed argument stated apart from its tested implementation premises. Published TLS security analyses are cited for the protocol,
   not for this implementation.
3. **T5-lost (comp. 9).** Prefix safety for interrupted runs; the exact recovery sequence only
   when P reaches `Recovered`.
4. **I-9 (comp. 10).** P signs two kinds of message with `K`: its CSR's CertificationRequestInfo
   and TLS CertificateVerify inputs. The formats are distinguishable and the I1 purposes
   (`CsrSelf`, `TlsServerCv`) distinct, so the signed-message conclusion stands. Attributing the
   finalize to P needs the association of the order's account with P's generated key, now a
   stated premise of T5 (3) and **Open**, owner F. I-9's status is reviewed, conditional on
   R-TLS-HIST. Each paper step lists its inherited hypotheses or the implication
   they come from. H-TAKEONCE joins T5's assumptions.
5. **H-WRAP-SIGN and the bridge record (lib. 9).** The wrappers' postconditions prove `LogFull`
   with the log unchanged; "no signing call at capacity" is H-WRAP-SIGN's reviewed call
   behaviour, not proved. H-WRAP-* were reviewed in F-R1 at `edd4e79` (shared code `406fc52`).
   The later `generate_*_from` KeyGen refactor (`e8a4c65`, measured at `fbe939b`) is recorded
   separately: no review has recorded a verdict on it. THEOREM.md and `shared/README.md` now
   agree with REVIEWS.md.
6. **INTERFACES.md I2 (lib. 1 and 7).** `assemble` proves the supplied signing entry and
   numeric issuer equality only; key and role binding live only in `issue_by_*` (CR-5). The
   per-function refusals are recorded as built: root preparation can return `RunId` or
   `Serial` and takes its issuer id from its token; intermediate preparation can return
   `RunId`; raw leaf preparation requires a name of at most 253 bytes. `issue_by_*`'s
   intended contract, as B lands it in CR-9: `Binding` exactly when the key or role does not
   match, log unchanged; `Signing(e)` only with a valid binding. **Built** at rattle-pki
   `1b15d58`, on rattle-pki `main` since `4f8c976`; I2 now carries B's as-built text.
7. **INTERFACES.md I4, the signer (comp. 5).** The frozen rule stands: `Invoked` is recorded no
   later than the signing call. F changes its signer to comply in this round. The stand-in
   signer is test-only, and production `ca` must not link it.
8. **ACME.md (comp. 15).** A lost newOrder reply ends enrollment: the client stops and the
   orphan order expires. Injection by point is the in-memory harness `memrun`'s, which covers
   all seven points; the command drivers inject only their scenario's own point
   (`response_delivery` for `lost_reply`).
9. **PROFILE.md revision 6 (comp. 15; still 27 identifiers, wording only).** D-T9 also covers
   intentional unclean transport loss (the injected dropped finalize) and driver timeouts,
   separately from the fatal-alert case, against RFC 9846 §6.1's `close_notify` requirement.
   D-H2 adds `Upgrade`. D-H4 adds the 2,100-octet request line against RFC 9112 §3's
   recommendation. The adapter row states the limits as built: 98,304 admitted bytes, 34,314
   pending network bytes and 16,384 per `AppSend`, with F's tested driver limits beside the
   table. D-A1 stays (simulated validation); the key authorization is computed and passed to
   the policy, which F fixes in this round.
10. **README.md (lib. 14).** The repository matrix with the final pins, H1–H12, schema v2 and
    CR-1–CR-9, with historical results kept apart from the final-pin results.

**Rulings sent to the leads** (code and records; each lead records its dispositions in its own
`docs/REVIEWS.md`):

- **F (A/F lead).**
  - **I5 success-path observations (comp. 3).** The dispatcher and HTTPS components return
    proved, operation-specific success observations, accumulated directly; negative cases show
    that refusals cannot earn the items.
  - **Payloads (comp. 4).** Decoded payloads go through C's bounded JSON parser, and row 12 is
    implemented over its parsed objects: no byte templates, and no account-path bypass of the
    payload parse.
  - **The signer (comp. 5).** `Invoked` before the call; the stand-in in a test-only target.
  - **The dispatcher's claims (comp. 6).** Narrowed to what is proved; the full run invariant
    and dispatch trace are **Open**.
  - **Evidence integrity and operational promises (comp. 11–16).** Observed connection facts
    and distinguished closures (11); a bijection between successful external checks and server
    records (12); correlated checks that refuse contradictions (13); transition evidence
    without silent loss or misattribution (14); the key authorization passed to the policy
    (15); the merged v2 evidence, manifest and completed build log archived with each gate
    result (16).
  - **I-7 (comp. 7).** Complete the reason for its status, which stays tested only.
  - **The `ClientTls` fold (comp. 8).** Its invariant keeps the client role, configuration and
    log identity, and the send relation is exported; otherwise README:92 is narrowed to the
    established equations.
  - **T5-lost's certificate URL (comp. 9).** Carry the valid order's certificate URL through the
    trace theorem if that is cheap; otherwise record it as Open.
  - **The account association (comp. 10).** That `O_P`'s account key is the key P generated is
    **Open**, owner F.
  - **The client's nonce (comp. 15).** A response without `Replay-Nonce` can leave the client
    holding the preceding, stale nonce: implement WIRE.md's documented recovery, or revise it.
  - **WIRE.md.** Its `--inject POINT` section is retitled to match ACME.md (ruling 8).
  - **Claims.** The emitted claims and rattle-cat's README follow THEOREM.md's statuses,
    including I-9's (rulings 1–4). The review id becomes `astra-final-2026-12-20` (comp. 17).
- **B (PKI lead; lib. 1, 7).** The binding biconditional: `issue_by_*` prove `Binding` ↔ key or
  role mismatch, with the log unchanged, and `Signing(e)` only with a valid binding, with a
  plant that signs on mismatch. Records: the `same_issuer` precondition and the root AKI
  wording in the README, and the other record findings that name rattle-pki (lib. 8, 9,
  12–14).
- **C (JOSE lead; lib. 3, 4, 11, 14).** Rerun the affected mutation plants in disposable copies
  and make the scripts refuse the shared checkout; add the RFC 9964 BSD code-component notice for
  the three extracts. Also lib. 11 (the PEM equivalence's premise in the README) and lib. 14
  (sibling-relative `tools/b` paths; both differential seeds' commands).
- **D (TLS lead; lib. 2, 5, 6, 13–15).** Add the record known answers to `tlscli`'s closure;
  name the proved client result `CFacts` throughout; list the remaining obligations as Open (they
  are R-TLS-HIST's content); complete NOTICE and the donor register. Also lib. 13 (the exact plant
  diffs kept in the repository, with the surrogate executable experiment separated from the proof
  plants) and lib. 14 (both seeds' commands; `tools/b` paths).
- **E (HTTP/1.1 lead; lib. 10).** Two README phrases: "exactly once" on arbitrary traces
  becomes the conditional theorem, and "nothing after a Fail" becomes "no subsequent dispatch
  or delivery".

**CR-8 (20 Dec, 20:55 UTC): rulings on F-CR6–F-CR9.**

- **F-CR6, approved.** Evidence schema v2 as built (rattle-cat `evidence/SCHEMA-V2.md`,
  `2bef90f`, `1c3930e`) replaces v1 in I5 and in F's exit gate. Its deviation registry must carry
  all **27** identifiers, D-J1 (CR-7) included.
- **F-CR7, approved; D implements it in rattle-tls.** The D lead, who owns the engine proofs,
  makes the smaller-delta change: `Server::new` borrowing an immutable `ServerConfig`, or an
  additive `Server::retire(self) -> ServerConfig` on every terminal path. Either way `ConfigOk`
  is preserved and proved, each connection gets fresh entropy and a fresh empty log, every D2
  proof and suite stays green, and the change is recorded in rattle-tls REVIEWS. F integrates
  whichever lands; the orchestrator re-verifies rattle-tls afterwards.
- **F-CR8, resolved by C as built.** The frozen text of "C's result" is C's built contract
  (rattle-jose `jws/src/lib.rt`, CR-7): two-sided against `jws.verdict`, `Refused r` with the log
  unchanged, `LogFull`, and `Ok`/`BadSignature` appending exactly one entry at `length log.old`
  (which gives F's `appended` and `kept`); `protected_nonce`'s four classes with the agreement
  lemmas; the verdict's row order; `sign_jws`'s log equations. F's trait is derived from that
  contract in F-M5. Any clause F still needs that C's contract does not give is raised at once.
- **F-CR9, approved in part.** D adds, in the same pass as F-CR7, additive public projections of
  state it already proves (facts, log identity, the failure category beyond the alert,
  directional closure observations, admitted `AppData` and accepted sends where they are already
  invariants). New history theorems beyond CR-6 (a) are not required for phase 1: F claims I-1
  from CR-6's client-history theorems and these projections, and keeps the rest Open.

**Proposed changes from F (A/F lead), Waves 3–4, awaiting the orchestrator** (rattle-cat
`docs/PLAN-F.md` revision 2, after Astra's plan review F-R2, run log `astra-cat-f-plan`).

- **F-CR7 (INTERFACES.md I3, D2's server constructor; affects D2, F; blocks stage 5 at the second
  connection).** `ServerConfig::new` consumes the `TlsLeafKey` and `Server::new` consumes the
  configuration, so neither the CA (`cat.test`, which serves the launcher's `s_client` and every
  ACME request: one request per connection under `Connection: close`) nor the origin can serve a
  second connection. Proposed: `Server::new(cfg: &ServerConfig, log, e)` borrowing an immutable
  configuration (preferred), or `Server::retire(self) -> ServerConfig` on every terminal path,
  failure included, with a proof that the configured credential and key are preserved. Each
  connection keeps fresh entropy and a fresh empty log.
- **F-CR8 (INTERFACES.md "C's result"; affects C, F).** The frozen `verify_jws` sketch gives only
  the success implication. F's `authenticate` needs (and F's trait states, rattle-cat `62544ce`):
  `appended` (the entry index ≥ the log's old length) and `kept` (the old entries unchanged), the
  preliminary `protected_nonce` parse (`Unparseable | Missing | NotText | Nonce`) and its
  consistency with the successful decode, refusal clauses for ACME.md rows 6–11 in order, a
  route-dependent `KeyLookup` returning the account index, and `sign_jws`'s log equation. Proposed:
  adopt C's planned §4 contract (C-CR1/C-CR2) with these clauses.
- **F-CR9 (INTERFACES.md I3 TLS engine, D2's exports; affects D2, F).** For I-1/I-2 as a mechanized
  implication, F needs D2's public API to export: observable step/history equations, facts
  projections, log identity, admitted `AppData` and accepted sends, credential provenance, failure
  categories beyond the alert (several validation failures share `bad_certificate`), and directional
  closure observations. Until delivered, F claims I-1 only from CR-6's exported invariants and keeps
  the rest Open.
- **F-CR6 (I5, evidence schema v2; affects F, the final review).** The full text is in rattle-cat
  `evidence/SCHEMA-V2.md` (26 deviation identifiers, `maxItems` 32; the TLS failure, closure and
  handshake records of W0-D2-1; B5's server/client split; B6's resource references; S4's claims
  and hypothesis registry; S5's observed external checks; the missing-manifest refusal). It also
  replaces the exit gate's "validates against schema v1" with "schema v2" and I5's version
  reference. Built and tested in rattle-cat (`2bef90f`, `1c3930e`; 140 harness tests).

**CR-7 (20 Dec, 19:51 UTC): C-CR1–C-CR4 approved as built.** Applied in INTERFACES.md
("C's result", as built), ACME.md rows 4 and 10, and PROFILE.md (deviation D-J1; 27 identifiers
now, within schema v2's 32).

- **C-CR1.** `JwsError::LogFull` → `500 serverInternal`, decided after the verdict and before the
  signature, log unchanged (as B-CR4).
- **C-CR2.** Row 10 names the wrong key form, `400 malformed`, after row 9 and before the lookup.
- **C-CR3.** Deviation **D-J1**, closed JOSE member sets.
- **C-CR4.** One bounded parser decides both the verdict and whether a nonce is identified, so F's
  nonce handling cannot disagree with C. F adds C's listed integration cases to its traces.

**CR-6 (20 Dec, 19:43 UTC): D2 handoff and two PLAN-D2 §4 corrections.**

- **Conditional handoff.** D2 at rattle-tls `acb9b6e` (driver `b2a91866…`; Astra D2 review accepted
  at `4ffe8ce`) is handed to F for integration. The I3 obligations proved as state invariants and
  emitter preconditions (client ShOk, EeOk, ValOk, CertEnd, CvOk, DoneOk; server SignOk,
  ClientFinOk, ConfigOk; the write epoch; no AppData before completion) are what F's I-1 cites.
  The I3 *history* theorems (a functional `step` postcondition and refinement) stay **Open**;
  D continues on them until 00:30. Phase-1 exit does not wait for them: whatever is proved by
  the final review is claimed, and the rest is reported as Open, never as proved.
- **PLAN-D2 §4 corrections acknowledged** (both from Astra review findings, both bring the plan
  into line with frozen text): §4.2 row 8 is checked after row 9 (PROFILE and RFC 9846 §9.2);
  §4.8's pre-completion EOF lets our own queued `close_notify` drain (D-note 2).

**Proposed changes from C (JOSE lead), 20 Dec about 19:50 UTC** (rattle-jose `docs/PLAN.md`
revision 2, §5′, after Astra's plan review C-R1; rattle-jose `be16fe1`). C implements as below;
each is reversible. None changes a running workstream's code except F's error mapping.

- **C-CR1 (INTERFACES.md "C's result"; ACME.md "Request errors"; affects F).** `verify_jws`
  returns `JwsError::LogFull` when the pre-signature verdict passed and the operation's log
  was already at `LOG_LIMIT` (log unchanged, no signature check). F maps it to `500
  serverInternal`, as B-CR4 does for `CsrError::LogFull`. A full log is never reported as a bad
  signature.
- **C-CR2 (ACME.md row 10; affects F).** Row 10's key resolution also refuses the wrong key form
  (RFC 8555 §6.2: `jwk` only on newAccount, `kid` elsewhere) as `400 malformed`, before the
  account lookup and after row 9's url check — the position INTERFACES' F section already
  gives it. C returns `Refused(WrongKeyForm)`, decided through `KeyLookup::expects_jwk`.
- **C-CR3 (PROFILE.md "Deviations"; affects F's evidence registry; strengthened after C-R2
  finding 10).** The profile's closed member sets refuse members that the RFCs **require** a
  recipient to ignore: RFC 7515 §4 (unrecognised non-critical header parameters), §7.2.1–7.2.2
  (other members of the flattened JSON serialization) and RFC 7517 §4 (unrecognised JWK members).
  Proposed: a deviation identifier **D-J1** "Closed JOSE member sets: the envelope exactly
  `protected`/`payload`/`signature`, the protected header exactly `alg`/`nonce`/`url` and one of
  `jwk`/`kid`, the AKP `jwk` exactly `kty`/`alg`/`pub`; any other member is refused (rows 7–8)",
  in PROFILE's registry and F's evidence. Acceptance behaviour unchanged.
- **C-CR4 (INTERFACES.md F's `authenticate` step 2; ACME.md row 4; affects F; C-R2 finding 3).**
  State exactly when the protected header — and so the nonce — is identified: the body is at most
  32,768 bytes and is a document of the bounded JSON subset (PROFILE "JOSE profile", JSON bullet)
  whose value is an object with a `protected` member that is a string, canonical base64url of at
  most 4,096 bytes, whose bytes are a document of the subset that is an object. So a defect
  **outside** `protected` that the subset refuses (a duplicate member name anywhere, a number, an
  over-long string, invalid UTF-8, a depth/size limit, trailing bytes) prevents identification:
  `400 malformed`, no nonce invalidated. Defects the subset accepts (extra or non-string envelope
  members, a bad `alg`/`jwk`, header shape, url, key form) do not: the nonce is identified and
  invalidated, then rows 6–11 decide. Why: one bounded parser decides both, so F's nonce handling
  and C's verdict cannot disagree (twin theorem `unreadable-unparseable`); a duplicate member makes
  "the" protected header ambiguous; a nonce left unconsumed by a refused request stays
  single-use. The alternative (a second, lenient outer parser) is not proposed. F should add
  integration cases: duplicate `payload` with a valid header (nonce not consumed), extra
  `header` member (nonce consumed, `malformed`), bad `alg` (nonce consumed, row 6).
- **C-note (for F, no frozen change; spellings).** `jose_jws::verify_jws<K: KeyLookup>(log,
  body, expected_url, keys) -> Result<JwsVerified, JwsError>`, with `JwsError = Refused(Refusal)
  | LogFull | BadSignature` and `Refusal = Unreadable | BadSignatureAlgorithm | BadPublicKey |
  Malformed | WrongUrl | WrongKeyForm | AccountDoesNotExist` (rows 4, 6, 7, 8, 9, 10, 10).
  `KeyLookup` has `account_key(&self, kid) -> Option<Public65>` and `expects_jwk(&self) -> bool`
  with ghost members `accounts` and `expects`; F's obligations: `accounts` is the current
  account-URL → key map, `expects` is exactly "this route is newAccount", the log is the
  operation's own, `expected_url` the advertised URL of the dispatched resource. **Row 4:**
  `jose_jws::protected_nonce(body) -> ProtectedNonce = Unparseable | Missing | NotText |
  Nonce(bytes)` is the same R4 step (`Unparseable` exactly when `verify_jws` would refuse
  `Unreadable`, a twin theorem); a body the JSON subset refuses anywhere — a duplicate member,
  a number, invalid UTF-8, over 32,768 bytes — is unreadable, so no nonce is identified. F
  validates the nonce's form (22 base64url characters) at row 5; C requires only a string.
  `KeyRef = Jwk(Public65) | Kid(Vec<u8>)`. The url limit (256 bytes) is checked by C at row 8.
  The 2-certificate chain check after `jose_pem::decode_chain` is F's. SHA-256 for
  fingerprints: rattle-sha2 branch `sha256` (`bdeba18`), `sha2::sha256(data, out)` with
  `requires length data ≤ 2^61 − 1`, proved (H-SHA256 can move to Proved for one-shot SHA-256).
  **Refinement of INTERFACES' `JwsVerified` (C-R2 finding 5).** `JwsVerified` carries no body
  and no ghost `ok`, and `ProtectedHeader` no `alg` field (only `ML-DSA-65` is accepted). F
  obtains the frozen invariant from `verify_jws`'s `ok` clause for the very `body` it passed —
  `verdict body url accounts expects ≡ Ok (c, k)`, `decode body ≡ Some (header, payload)`, the
  url, `entry ≡ length log.old` and the exact appended entry — and from the twin lemmas in
  rattle-jose `jws/lemmas/Accepts.antt` (`verdict-parts`, `check-accepts` (gives `Accepts body`),
  `check-alg` (the received `alg` is the string ML-DSA-65), `resolve-key` (the key is the
  header's selection)). F keeps that `body` as the ghost witness when it builds
  `AuthenticatedRequest`.

**CR-5 (20 Dec, 19:31 UTC): B-CR9 approved as built** (rattle-pki `ef67e27`, `pki/` only,
additive; outside D2's build closure). F's signer calls `issue_by_intermediate` and reads
`.signature()`; the issuer binding stays proved only inside `issue_by_*`.

**CR-4 (20 Dec, 18:51 UTC): E-CR4 approved.** PROFILE.md's generated maximum for the
status line is now "< 48": E keeps RFC 6585's standard reason phrase for 431 (44 bytes without
CRLF). Editorial; the accepted limit (512) and every known answer are unchanged.

**D-note 2 (20 Dec, about 19:30 UTC; D2 lead; for F, no frozen change).** After the D2
conformance review (rattle-tls 57d9877, `docs/DESIGN-D2.md` decision 11), five I3 behaviours an
adapter relies on:
- **Consumption after the end.** `NetInput`'s `consumed` counts only the whole records the engine
  processed, including the one that failed or closed the read side. After `Fail`, `Close` or
  `AppEof`, later input gives `consumed = 0`, and the adapter drops the unconsumed suffix itself.
- **Fresh log.** `new` requires an empty `CryptoLog`. A non-empty one queues no ClientHello, and
  the first step emits `Fail(80)` then `Close`.
- **Entropy and queue.** `ClientEntropy` is consumed by move; it is no longer `Clone` or `Copy`.
  The pending-output queue is PROFILE's 49,920 bytes, so on an empty queue the largest accepted
  `AppSend` is 49,808 bytes.
- **SNI fact.** The server's `sni` fact is the canonical lower-case `dns_name_from_wire` name.
- **Closing before completion.** If our `close_notify` is queued and the transport then reports
  EOF, the `close_notify` still drains before `Close`. A client `AppClose` before any key sends a
  plaintext `close_notify` after the ClientHello. The server refuses that with
  `unexpected_message`, because its read epoch is already protected (PLAN-D2 §4.8), so the
  in-order abandonment works only after the ServerHello.

**D-note (20 Dec, about 18:30 UTC; D2 lead; for F, no change).** D2's I3 TLS spellings as built
(rattle-tls `tls/engine/src/lib.rt`, `docs/DESIGN-D2.md`): `Client::new(cfg, log, e)` and
`Server::new(cfg, log, e)` take `ClientConfig`/`ServerConfig` **by value** (a `TlsLeafKey` is not
`Clone`, so build one `ServerConfig` per connection) and the connection's own `CryptoLog` by move
(W0-3); `step(&mut self, ev: TlsEvent, now: u64) -> Step { consumed, actions }`. `consumed` is
the number of input bytes consumed, **whole records only**, for `NetInput`, and |b| or 0 for
`AppSend` (all or nothing). A `NetInput` step that emits `HandshakeComplete` **stops after that
record** (no `NeedInput`), so the adapter steps again at once with the unconsumed rest before
waiting on the socket. `output()` exposes the queue; `NetWrite(n)` allows its first n bytes and
`NetWriteCompleted(k)` (k ≤ n) drops them. `Fail(a)` gives the deciding alert; it was sent iff a
`NetWrite` follows in the same step. `HandshakeFacts` accessors: `role`, `version`, `suite`,
`group`, `cv_scheme`, `cert_scheme`, `alpn`, `sni`, `peer` (client: the `ValidatedPeer`),
`cv_index`. The CertificateVerify randomness is a `Rnd32` from the shared crate's `Entropy`; the
other entropy is raw bytes in `ClientEntropy`/`ServerEntropy`.

**A0 released (20 Dec, about 18:23 UTC; A/F lead; affects F, and E/C/D2 for information).** A's
complete ACME transition table (rattle-cat `docs/PLAN.md` revision 5, §A.4, with the twin
`acme/twin` normative) is released on Astra's A-R5 verdict "released with conditions"; the three
conditions were applied in rattle-cat `0b5125c` and `fda4642`. At `fda4642`: the twin's laws
H1–H12 and RETRY are proved over every finite input sequence; the Rattle `transition` is proved
equal to the twin's `step` on every representable timed input; the proved driver `acmecli`
(SHA-256 `4268b4d276adb7fc1ad4c7c5ba2cbb9ebd99e93c4d75b6c1fb07e51bfc6d3df0`, rebuilt by the lead)
runs 34 traces (497 checks); 23 planted bugs are refused. F's binding obligations (signer
simulation and cross-state association, verified-input provenance, configured policy, production
configuration, AUTH-BEFORE/AUTH-AFTER, rendering per §R, schema v2) are Open for Waves 3–4.

**Proposed change from E (HTTP/1.1 lead), awaiting the orchestrator** (Astra's conformance review
E-R2, finding S6; rattle-http1 `docs/REVIEWS.md`).

- **E-CR4 (PROFILE.md "Size limits", the generated maximum of the HTTP status line; editorial,
  affects no code).** The row says "< 40" for the status line, but E's own 431 is
  `HTTP/1.1 431 Request Header Fields Too Large`, 44 bytes without CRLF (RFC 6585's reason
  phrase; the encoders' output was measured). Proposal: "< 48" (E's longest generated status line
  is the 431's). The accepted limit (512) is unchanged and respected. Alternative, if the
  generated maximum must stay below 40: shorten the reason phrase (it is optional text), which
  changes E's error responses and their known answers.

**CR-3 (20 Dec, 17:59 UTC).** F-CR5 approved: THEOREM.md's H-WRAP-SIGN now has F-CR5's
wording, and H-WRAP-KEYGEN names `generate_*_from`. **Shared-crate protocol from now on:**
B, C, D2 and F consume `rattle-http/shared` through a `local_path_override` to the live tree, so
a change there is an edit under their builds. Any further change to `shared/` is first announced
here and to the orchestrator, lands between builds, and is never only a docs change in disguise.
The F-R1 fixes (`e8a359b..fbe939b`) are additive: the new `generate_*_from` functions, tests,
plants and documents; no existing contract changed. Consumers rebuild against `fbe939b`.

**CR-2 (20 Dec, 17:50 UTC): A-CR2 and A-CR3 approved as built.** Applied in ACME.md,
INTERFACES.md I4 "Expiry" and PROFILE.md revision 5.

- **A-CR2.** New deviation **D-A6 Lifetimes**: `valid` authorizations and `processing` or `valid`
  orders never expire within a run; their advertised `expires` is informational. Runs are
  ephemeral, so nothing observable outlives the advertised time. 26 deviation identifiers now.
- **A-CR3.** The account `orders` list is implemented (DECISIONS.md 1): owner-only POST-as-GET,
  the orders that are not `invalid`, in creation order, 16 per page with `Link: rel="next"`.
  D-A2 no longer lists it.

**CR-1 (20 Dec, 17:32 UTC): the orchestrator's rulings on E-CR1–3, B-CR1–8, F-CR1–4 and
A-CR1.** All approved as built, with the wording below. Applied in INTERFACES.md (CR-1 marks),
PROFILE.md revision 5 and THEOREM.md's ledger. No running workstream has to change code.

- **Recorded as built.** E-CR1 (`error_response e head date`, I3); B-CR1 (fallible `prepare_root`
  and `prepare_intermediate`); B-CR4 (`CsrError::LogFull` → `serverInternal`); B-CR5 (`assemble`
  spelling, `issue_by_*`); B-CR6 (issuer binding; `IssueRefusal { Binding, Signing(SignError) }`);
  B-CR8 (`Malformed` is the envelope, everything inside it `UnsupportedProfile`); F-CR3 (entropy
  failure is `None`, log unchanged); A-CR1 (`sign_actions` counts the signer's `Invoked(op)`;
  accepted `SignExecuted` inputs are `executed_acks`, equal at dispatch boundaries).
- **F-CR1.** Id uniqueness rests on the one-per-process run-time guard, a new reviewed bridge
  H-TAKEONCE (it also covers B's `IssuerIds::take`). The owned ghost resource route is not
  required in phase 1. The final review checks the guard.
- **F-CR2.** No log change: role separation rests on the key types and the staged key-set
  checks, never on KeyGen entries. Changing the shared crate after the I1 gate would cost B and
  D2 rework for no gain in what is proved.
- **F-CR4.** Fixed in `tools/slice-lock`: the command now runs as a child with fd 9 closed, so a
  Bazel server never inherits the lock; slice-lock exits with the command's status. The file was
  replaced atomically, so running copies were unaffected. Existing `9>&-` workarounds stay
  harmless.
- **Deviations (PROFILE revision 5).** B-CR2 and B-CR7 become D-X3 (UTCTime, 1970–2049), D-X4 (CN
  values) and D-X5 (key identifier, pathLen and keyUsage encodings). E-CR2 extends D-H3 (client:
  obs-fold, other 1.x status lines) and adds D-H4 (server: empty leading lines, 501 for other
  versions). E-CR3 becomes D-H5: the 400/501 split is claimed exact only where it is, and
  coarser elsewhere, as a declared deviation. That answers Astra's E-R1 B1 request for owner
  agreement. There are now 25 deviation identifiers; I5 schema v2's `maxItems` of 32 still fits.
  These additions all *narrow* what is accepted or change a status code; none accepts input the
  standards refuse. They are reported to the maintainer with the phase-1 results, since the maintainer's acceptance (20
  Dec) covered the earlier set.
- **B-CR3.** Editorial; serial wording corrected (at most 8 content octets, counting any `00`).

**Proposed changes from E (HTTP/1.1 lead); ruled in CR-1** (rattle-http1
`docs/PLAN.md` revision 2, §11, after Astra's plan review E-R1). E implements each as proposed;
each is reversible.

- **E-CR1 (INTERFACES.md I3, server error path; PROFILE "Origin responses"; affects F).** I3's
  `specs.http1.error_response e` cannot carry `Date` (RFC 9110 §6.6.1: required on 4xx from an
  origin with a clock; PROFILE: on every response) or drop content for a HEAD request (RFC 9110
  §9.3.2 MUST NOT). Proposal: `error_response e head date`, where `date` is an IMF-fixdate that F
  supplies when it opens the connection (`Server::open(auth, date)` refuses a date of the wrong
  shape) and `head` is true when the received bytes begin with `HEAD SP`. The HEAD form keeps the
  GET form's Content-Length. Also the 500 that replaces an unencodable response.
- **E-CR2 (PROFILE.md "Deviations", D-H3; affects F's evidence registry).** Add to D-H3: the
  client refuses obs-fold in responses (RFC 9112 §5.2 asks a user agent to replace it with SP).
  Recorded as strict choices (not MUST deviations): the client accepts only `HTTP/1.1` status
  lines; the server answers any other version with 501 (RFC 9110 §15.6.6's 505 is outside I3's
  set); leading empty request lines are not skipped (RFC 9112 §2.2 SHOULD).
- **E-CR3 (PROFILE.md "Dispositions": 400 versus 501).** The split is exact for origin-form,
  asterisk-form (OPTIONS only), the Transfer-Encoding coding order (`chunked` last and once →
  501, else 400) and the token lists, and narrower than RFC 3986/9110 for the inner grammar of
  absolute- and authority-form targets (some invalid ones get 501, not 400) and for
  parameterised transfer codings and expectations (400, not 501). Neither is ever accepted or
  dispatched. Astra (E-R1 B1) asked for owner agreement before the distinction is claimed proved.
- **E-note (for F, no change).** E's I3 spellings: per-event methods `input(buf)`, `eof()`,
  `respond(&Response)` / `submit(&Request)`, `written(k)`, each returning `Step { consumed,
  actions }`, and `output()` exposing the whole queue; `Server::open(auth, date)` and
  `Client::open(auth)` check that `auth` is `host ":" port` (lower-case, 1–5 port digits).
  While reading, the engine consumes every presented byte up to the end of the current message,
  so F's adapter keeps only the suffix after a decision. Outgoing messages must satisfy E's send
  predicates: requests carry `Connection: close`; responses carry one Date, `Connection: close`,
  Allow on 405, and for HEAD F passes the GET representation (the engine writes the head only).

**Proposed changes from B (PKI lead); ruled in CR-1** (rattle-pki `docs/PLAN.md`
revision 2, §13). None blocks a running workstream.

- **B-CR1 (INTERFACES.md I2, `prepare_root` and `prepare_intermediate`; affects F).** Return
  `Result<PreparedCertificate, IssueError>`: UTCTime cannot represent a time from 2050, so an
  infallible signature needs a `requires` on `now`. Built: `Err(Validity)` **exactly** when
  `now < 60`, `now` is from 2050, or the window is empty; `Err(WrongIssuer)` exactly when the serial
  token is another issuer's. Astra (B-R1) recommended approval through change control.
- **B-CR2 (PROFILE.md "Deviations", X.509; affects all).** Declare D-X3: validity input limited to
  1970-01-01 – 2049-12-31 (POSIX seconds; UTCTime years 1950–1969 are refused), and D-X4: CN
  attribute values of printable ASCII, at most 64 octets (a subset of UTF8String's 64 characters).
  Generated certificates are unaffected.
- **B-CR3 (PROFILE.md line 179 and line 299, editorial).** "Values below 2^63 never need a leading
  zero octet" is wrong: 128 is `02 02 00 80`. The 8-octet maximum stands, including any `00`.
  Line 299's "at most 9 octets" should read 8.
- **B-CR4 (INTERFACES.md I2, `CsrError`; affects A, F).** Add `LogFull` to `CsrError`, mirroring
  W0-D2-1 for `ValidationError`: a full log in `verify_csr` is never reported as `BadSignature`.
  A and F map it to `serverInternal`, not `badCSR`.
- **B-CR5 (INTERFACES.md I2, `assemble` spelling; affects F).** B's `assemble` takes the issuer's
  public key and id (`issuer_public: &Public87, issuer: u64`) instead of an `IssuerInfo` that
  carries the key, and returns `IssuedCertificate` (it cannot fail: the precondition is the whole
  condition). B also provides `issue_by_root` and `issue_by_intermediate` (one `sign_tbs_*` call
  and the assembly, with the exact log suffix), which F's signer may use.
- **B-CR6 (INTERFACES.md I2/I4, issuer binding; affects F; after Astra B-R2 finding 5).** B binds
  every serial token to a numeric issuer id (`IssuerIds`, one counter per id) and every prepared
  TBS to the `IssuerInfo` it was prepared under, and its `issue_by_*` record the signing key's
  public key. B does not yet prove that the signing key is the key whose identifier the
  `IssuerInfo` carries. Proposed split: B adds the issuer's public key to `IssuerInfo` and
  requires `k.public ≡ issuer.public` in `issue_by_*` (in progress; Astra B-R3 finding 1).
  Until it lands it is an explicit F obligation that the signer pairs each key with its own
  `IssuerInfo`. **Correction (B-R3):** a mismatch is *not* always caught by `validate_server`:
  an intermediate prepared with the right root Name but another key's identifier and signed by
  the real root key validates, because I2 does not compare the intermediate's AKI with the
  anchor. The binding must be proved, not left to validation. **Landed (rattle-pki `55d0200`,
  merged at `209c4c9`):** `IssuerInfo` carries the issuer's public key and role with
  `key_id ≡ ski public`; each preparation records its role and issuer key; `issue_by_*` refuse
  with `IssueRefusal::Binding` (before signing, log unchanged) unless the signing key is the
  preparation's issuer key and the role is theirs. The F obligation above is discharged; the
  `IssueRefusal{Binding, Signing}` error type is the interface change still needing sign-off.
- **B-CR7 (PROFILE.md "Deviations", X.509; extends B-CR2; affects all; B-R2 finding 14).** Also
  declare, as accepted-input restrictions of the validator: CN attribute values only as
  UTF8String (not PrintableString); key identifiers (SKI, AKI keyIdentifier) of exactly 20 octets;
  basicConstraints pathLenConstraint below 128; keyUsage of one octet. None affects a certificate
  B or a conforming OpenSSL configuration generates.
- **B-CR8 (INTERFACES.md I2 `CsrError` meanings; affects A, F; B-R2 finding 15).** As built,
  `Malformed` is "not the exact DER CertificationRequest envelope" and every refusal inside a
  well-formed envelope (inner DER included) is `UnsupportedProfile`. All four map to `badCSR`,
  so A and F are unaffected; B proposes recording these meanings rather than splitting inner DER
  errors out.
- **B-CR9 (INTERFACES.md I2 `IssuedCertificate`, additive; affects F; 20 Dec, requested by the
  orchestrator for F's signer).** `IssuedCertificate::signature(&self) -> &[u8]`, `ensures
  result ≡ self.signature` and `assembled { der ≡ encode_cert prepared.tbs 87 result × length
  result ≡ 4627 }` (from the struct's own invariant). The link to the `ok` Sign entry at
  `sig_entry` is `issue_by_*`'s `issued` clause, which names the same component. F's signer calls
  `issue_by_intermediate` once and passes `.signature()` to A's `SignerRun(Produced sig)`, so the
  issuer binding (B-CR6) stays proved only inside `issue_by_*`. Built in rattle-pki
  `pki/src/lib.rt`, outside D2's build closure (D2 links only validate, decode and spec). Plant: the
  accessor returning the DER is refused (rattle-pki `docs/PROOFS.md`).
- **B-note (slice lock, as F-CR4).** B's builds use `rattle-pki/tools/b`, which runs Bazel under
  `slice-lock` with `9>&-`, so the server does not inherit the lock.

**F-I1-GATE (20 Dec, about 15:23 UTC; independently rebuilt and retested by the A/F lead at
15:46 UTC): the I1 demonstrator passes. B, C and D2 may now implement against I1.**

- **What passed.** `rattle-http/shared` at `e8a359b` (crate `rattle_http_shared`, consumer
  `shared_demo`, proved driver `cli/demo`). `bazel build //rattle_http_shared
  //consumer:shared_demo //cli:demo` exits 0; compiler `f33002fb…47e0`; pins `rattle_mldsa`
  `f36032f`, `rattle_sha3` `74185fa`; driver SHA-256 `835e3af7…b953`. Tests on that driver:
  255 ML-DSA-65 vectors (Wycheproof and ACVP, empty context) plus changed signatures and
  sign-then-verify, 12 capacity checks, 12 operations with distinct log ids, every purpose, 2,024
  DNS names, 15 malformed protocol lines.
- **The refusal table (INTERFACES.md I1).** 30 exact plants in `shared/tests/mutations.py`,
  recorded in `shared/docs/PROOFS.md`: unconditional acceptance, a different message, key,
  signature or purpose, a predating entry, another operation's entry, log replacement,
  truncation and alteration, and capacity are refused by **proof**; constructing an `Entry` or
  a `CryptoLog`, editing entries, reading a seed, making an `Rnd32` and a wrong-role key are
  refused by the **compiler**; a wrapper that ignores the primitive's result is caught by the
  **tests** (the reviewed bridge H-WRAP-*). None is caught by neither.
- **How consumers use it.** Read `shared/README.md` (claims table) and the contracts in
  `shared/rattle_http_shared/src/sig.rt`. Spellings that differ from the I1 sketch (all
  strengthenings or additions): `generate_*<E: Entropy>` also return `None`, log unchanged and
  no primitive call, when entropy fails; `LogIds` has no public constructor and is handed out
  once per process (`LogIds::take`); public keys are recorded in entries as bytes; every
  wrapper is `#[partial]` (from rattle-mldsa).
- **Astra's conformance review (F-R1, 17:35 UTC, run log `astra-shared-review`):
  "conforms with changes".** The wrappers are sound against I1: no incorrect primitive argument,
  substituted signature, mismatched seed, or wrong DNS or message constructor; H-WRAP-* hold as
  written (with a wording qualification for signing failure, S5). Astra withholds *unconditional*
  sign-off on the gate's **evidence**: the predating-entry plant does not carry an entry across
  operations (B1), plants 4 and 5a cannot reach their advertised paths in the driver (B2), and
  the README overstates the KeyGen contract (B3: below capacity, `None` is also possible). **No
  contract that B, C or D2 compile against changes.** **Resolved at `fbe939b` (17:54 UTC; F's
  worker, measured in a disposable worktree; rebuilt and retested by the A/F lead at 17:58 UTC: build exit 0, `cli/demo` SHA-256 `4490aafa85a5b872d4037de9c3675152b113135005f5b7e70f7548c815fea0c3`, all six test suites pass):** B3 (the README states KeyGen's three
  implications exactly; new `generate_*_from(log, Rnd32)` never return `None` below capacity,
  proved; `generate_*` call them), B1 (plant 3c: an earlier operation's verdict for the same tuple,
  through the new proved `consumer::accept_next`, refused by proof), B2 (plants 4 and 5a rewritten
  on `accept_next` with the driver's real `LogIds`, both refused by proof, their runtime paths
  observed), S1 (CRI and TBS known answers and the full 146-octet CertificateVerify input), S2
  (plant 2e changes only the purpose: proof-only), S3 (every public conversion in the driver), S4
  (a literal external `entries.push`, a compiler error; 8a/8b measured on their proved mutant
  executables per vector source; the disposable-worktree procedure), and the minors;
  `shared/docs/SPEC-REVIEW.md` covers the DNS and message twins. 35 plants: 7 refused by the
  compiler, 2 caught by tests (the bridge), the rest by proof, none by neither. **Additions only:**
  `generate_*_from` and `consumer::accept_next` are new; no existing contract changed. S5 is
  filed as F-CR5 below.

**Proposed change from F (A/F lead); approved in CR-3.**

- **F-CR5 (THEOREM.md assumption ledger, H-WRAP-SIGN; after Astra F-R1 S5; affects B, C, D2, F).**
  The primitive clears its fixed-size output buffer before signing, so on an error the recorded
  `[]` is not "the bytes written by the call". Proposed wording: "In each `sign_*` wrapper of
  `rattle_http_shared` there is exactly one call `sign_from_seed(seed, entry.message, [], rnd, out)`,
  with the key's own seed. On every return of that call: the recorded `ok` is its `is_ok()`; if it
  returned `Ok`, the recorded signature and the returned `Sig65`/`Sig87` are exactly the bytes it
  wrote to `out`; if it returned an error, the entry records the signature `[]` and `ok = false`,
  and the wrapper returns that error mapped to `SignError`, never `LogFull`." H-WRAP-KEYGEN's
  wording still holds; its one call now sits in `generate_*_from`.

**Proposed changes from F (A/F lead); ruled in CR-1.** None blocks the gate.

- **F-CR1 (INTERFACES.md I1, "Per-operation logs"; affects B, C, D2, F).** Id uniqueness is a
  run-time fact, not a theorem: with two `LogIds`, a log carrying an operation's recorded id
  and older entries could be moved in, and the frozen predicate would still hold. The crate now
  enforces one `LogIds` per process at run time (`TakeOnce`). Proposed text: "`LogIds` is
  obtained once per process (`LogIds::take`); id uniqueness across a process rests on that
  run-time guard (reviewed), not on a contract", or else decide that the owned ghost resource
  route of I1's last paragraph is required.
- **F-CR2 (INTERFACES.md I1, the `generate_*` row; affects B, D2, F).** KeyGen entries record a
  purpose, not a role: root and intermediate key generation are indistinguishable in a log, and
  the TLS leaf key (two purposes) records `TlsServerCv`. Proposed: add a `role` to KeyGen
  entries, or state that role separation rests on the key types (O1 by typing) only.
- **F-CR3 (INTERFACES.md I1, "Entropy and time").** The frozen equations do not say what
  happens when entropy fails. Built: `None`, log unchanged, no primitive call. Proposed: record
  that as the frozen behaviour.
- **F-CR4 (`tools/slice-lock`; affects every lead).** A Bazel server started under `slice-lock`
  inherits fd 9 and holds the slice lock until `bazel shutdown` (it held the lock for about five minutes). Proposed fix: run the command as a child with `9>&-` instead of `exec`, or start
  the server outside the lock first (`bazel info` under the same CPU pinning), as F now does.
- **A-CR1 (INTERFACES.md I4, the `sign_actions` row; affects A, F).** See rattle-cat
  `docs/PLAN.md` §A.3: A counts `sign_actions` from the signer's `Invoked(op)` records, and
  accepted `SignExecuted(op)` inputs separately (`executed_acks ≤ sign_actions`, equal at
  every dispatch boundary under F's signer protocol). Read literally ("SignExecuted accepted"),
  H1's `sign_successes ≤ sign_actions` fails between the signer's call and the delivery of
  `SignExecuted`, so it could hold only at dispatch boundaries.
  **Astra recommends approval** (rattle-cat `docs/REVIEWS.md` A-R1 B4, and again in A-R2 B1); until
  then rattle-cat's claims table keeps "H1 under frozen I4" Open.
- **A-CR2 (ACME.md "Statuses", INTERFACES.md I4 "Expiry"; PROFILE.md deviations; affects A, F).**
  Orders and authorizations advertise `expires = created + 3600`, but in phase 1 a `valid`
  authorization never expires, and `processing` and `valid` orders never expire (frozen). RFC 8555
  §7.1.6 lets a valid authorization expire. Proposed: declare "valid authorizations do not expire"
  as a phase-1 deviation (a new D-A id), and say that a `processing` or `valid` order's `expires`
  is informational.
- **A-CR3 (ACME.md "Resources and representations" line on the orders list; PROFILE.md D-A2;
  affects A, F).** DECISIONS.md 1 implements the account's `orders` URL (POST-as-GET, ownership
  checked), but ACME.md still calls it an omission that returns `405`, and PROFILE.md D-A2 lists it.
  Proposed: ACME.md and PROFILE.md say that the list is implemented, lists the account's orders that
  are not `invalid` (RFC 8555 §7.1.2.1), in creation order, at most 16 per page (PROFILE's
  JSON-array limit) with `Link: rel="next"` (rattle-cat `docs/PLAN.md` §R).
- **A-ack (B-CR1, B-CR4, B-CR5, B-CR6; affects A).** A adopts B-CR1's exact preparation domain in
  its twin (`tbs_window` refuses exactly when `now < 60`, `now` is from 2050, or the window is
  empty: row P1b), B-CR4's `CsrError::LogFull` as `500 serverInternal` with the order kept `ready`
  (not `badCSR`), B-CR5's infallible `assemble` (so P6 and P9 need no failure row), and B-CR6's
  issuer binding as discharged by B. A's twin and plan follow these proposals now; if any is
  refused, A reverts the corresponding row.

**W0-D2-1 (20 Dec, proposed by D in rattle-tls docs/PLAN-D2.md §11; approved by the orchestrator).**
The TLS deviations fall within the test subset the maintainer accepted (no HRR, PSK, early data, tickets,
KeyUpdate or client authentication); D-T6, D-T8 and D-T9 are engineering consequences of the
fixed profile and limits. Applied:

1. **PROFILE.md revision 4.** TLS deviations reworded as D-T1–D-T9 (table); identifiers for all
   deviations (D-A1–D-A5, D-X1–D-X2, D-H1–D-H3, D-P1: 20 in all); ticket and PSK rows qualified;
   handshake-body limit marked D-T8; `CryptoLog` limit is 256 **per operation** (`LOG_LIMIT`),
   replacing the stale "4,096 per process".
2. **INTERFACES.md.** I3 TLS client (3) reads "admitted application_data plaintexts"; I2 gains
   `validate_server`'s `CryptoLog` framing on every return path and a distinct `LogFull` error;
   the `ValidationError` → alert mapping is PLAN-D2 §4.5, to be agreed by B and D2.
3. **Actions.**
   - **F (A/F lead):** fold into I5 schema v2: deviation identifiers as above with `maxItems`
     ≥ 20 (use 32); the connection-alert enumeration covering every alert in PLAN-D2 §4 plus
     "failure with no alert sent"; failed connections record the deciding endpoint and the
     refusal category; separate proved observations for failures and closure (HandshakeFacts
     covers successes only); no transcript hash, secret or signature randomness in I5.
     Acknowledge in rattle-cat docs/REVIEWS.md.
   - **B (PKI lead):** implement I2's framing and `LogFull`; agree the alert mapping with D2;
     acknowledge in rattle-pki docs/REVIEWS.md.
   - **D:** acknowledge in rattle-tls docs/REVIEWS.md; the §4/§4.5/§5.1/§5.5 items are no longer
     provisional.

**W0-3 (20 Dec, Wave 0 revision 3, after Astra's re-review W0-R2).** Astra released the limited
Wave 1 on four decisions. They are now frozen, and they bind A's and F's plans.

1. **`cat.test` is reserved for bootstrap (H12).** ACME issues only for `example.test`. The
   bootstrap leaf is issued without a CSR (`prepare_bootstrap_leaf`), and is carried in the
   bootstrap channel. P pins every CA connection to it.
2. **The I1 demonstrator gate is strengthened.**
   - **The logs.** Each operation has its own `CryptoLog` with a unique id. Every wrapper
     return path has an exact list equation. Appending is capacity-guarded.
   - **The tests.** The demonstrator table (INTERFACES.md I1) adds entries that predate the
     operation, entries from other operations, log replacement and capacity.
   - **The gate.** No consumer implements against I1 until it passes.
3. **The five-counter event semantics are frozen.**
   - The signer appends `Invoked` or `NotInvoked` to its own history.
   - Its per-execution log entry is the **production record** behind `sign_successes`.
   - `Reconcile(FoundSignature)` must cite that record, and `Reconcile(NotSigned)` requires
     `NotInvoked`.
4. **The denial and recovery premises are corrected.**
   - H8 is a history invariant under `DenyAll`. `invalid` by denial requires an accepted `Deny`.
   - `Downloaded`, `Installed` and `Recovered` are distinct states, and recovery is
     HEAD newNonce, then POST-as-GET of the order, then of the certificate.
   - Progress needs primitive outcomes that succeed, and lifetimes measured from creation.

**F obligations before the integration gate can count.** These are carried from W0-R2. Each
needs regression tests.

- **Build provenance (B4).** A build manifest, produced by the trusted build, binds each driver
  executable's digest to its source revisions, effective overrides, compiler digest (required
  to equal `f33002fb…`, and never all zeros) and proof configuration. The launcher checks it
  for equality before launching. The pathname heuristic is then removed. The `rattle-sha2`
  `sha256` worktree joins the repo list.
- **Observation attribution (B5).**
  - Server-produced response facts are split from client-observed delivery facts, correlated
    by connection, operation and resource.
  - `enroll` reports both sides of the origin connection.
  - Fragment ownership is validated per category before merging.
- **Trace adequacy (B6).** Every W0-R2 §3 B6 example becomes an independent regression test:
  - delivery and method checks on every step;
  - required reservation and commit transitions;
  - anchor equality;
  - serials grouped by actual issuer;
  - the HEAD-first recovery;
  - resource references tying the poll and download to the finalized order.
- **Schema v2 (S4), through the change procedure.** It has the complete deviation registry
  (simulated validation, HTTP framing, strict PEM, and the rest), the hypothesis registry
  (H-WRAP-*, I-R and others), and scenario-specific claim requirements, with `open` allowed
  only for fixtures.
- **External checks (S5).**
  - Check OpenSSL's actual version, and use the run's anchor only.
  - Check negotiated parameters explicitly, including ALPN.
  - Compare the external chain's DER fingerprints with the observations.
  - Check in the reproducible mixed-chain recipe.
- **Slices (S6).** The launcher runs only under `slice-lock` and inherits `RATTLE_SLICE`.

**W0-2 (20 Dec, Wave 0 revision 2): for D.** These follow from Astra's conformance check of the
package against `rattle-tls/docs/PLAN.md`. They are **changes**, not confirmations.

1. **The seal count.** D1's limit is exactly 2^24 seals per key (sequence 0 to 2^24 − 1),
   unchanged. PROFILE.md previously said "fewer than", and now says this. **D2 reserves the
   last permitted seal for `close_notify`.**
2. **KeyUpdate.** D2's outline included receiving and answering KeyUpdate. Phase 1 refuses it
   (`unexpected_message`, a declared deviation). This is a D2 scope cut. D1's
   `next_traffic_secret` may stay, but nothing uses it.
3. **Twin crate names.** They are `rfc9846keys` and `rfc9846record`, not `rfc9846`
   (CONVENTIONS.md now says so).
4. **Planted bugs.** The nonce-offset and padding-scan plants are **mandatory** programme-wide.
   They were optional in D1's plan.
5. **For D2.**
   - **CCS and SNI.** The server sends a dummy CCS after ServerHello when the client's session
     id is non-empty. Every CCS of value 0x01 in the window is dropped. The server sends an
     empty SNI acknowledgement in EncryptedExtensions. An absent SNI is `missing_extension`.
   - **Finished.** Finished uses `finished_key` (HKDF-Expand-Label of the handshake traffic
     secret) as in D1's `verify_finished`. I3 previously named the wrong key.
   - **Entropy.** It is per role: `ClientEntropy` and `ServerEntropy`.
   - **Cryptographic checks.** CertificateVerify and chain checks go through the `CryptoLog`
     wrappers.
   - **The acceptance matrix.** It is D2's first deliverable, reviewed by Astra.
   - **OpenSSL.** The OpenSSL client sends no `signature_algorithms_cert`, so the fallback to
     `signature_algorithms` must work.

**W0-1 (20 Dec, Wave 0 freeze): for D, which is running D1 in `rattle-tls`.** Nothing in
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
5. **Slice.** D keeps its build slice (slice 2). Use `rattle-http/tools/slice-lock CPUS -- bazel …` so that the slice is never shared.

## Wave 0 revision gate

Astra's first review (W0-R1) reopened Wave 0. Its re-review of revision 2 (W0-R2)
**conditionally released the limited Wave 1** on the four W0-3 decisions, which revision 3
freezes. The following hold.

- **D1 continues** unchanged, apart from W0-2.
- **A starts** with its abstract twin and its first deliverable, the complete transition table
  (INTERFACES.md I4). It uses local abstract types for B's and C's results.
- **B continues read-only design.** That covers the twins, the encoder's exact DER and the plan.
- **F's first task is the I1 demonstrator** (INTERFACES.md I1). **No workstream implements
  against I1 until it passes.** I1 is consumed by B's code, C's `verify_jws` and D2's
  CertificateVerify.
- **The first deliverables.** A's transition table, D2's TLS acceptance matrix, E's framing
  algorithm and dispositions, and the ACME resource contracts (A and F) are each frozen in that
  lead's plan and reviewed by Astra before code.

## Overview

| WS | Repo | Scope | Provides | Consumes | Wave | Slice |
|---|---|---|---|---|---|---|
| **A**: ACME lifecycle | `rattle-cat` (`acme/`) | Twin and checked transition function for accounts, orders, authorizations, challenges, reservations and signing completions. The H1–H12 history invariants, the five counters, and the complete transition table. | I4 | I0 types; I2 `VerifiedCsr`, `PreparedCertificate`, `prepare_leaf` and `assemble`, and C's `JwsVerified` (A-local abstract types, refined when B and C land) | 1 | slice 1 |
| **B**: PKI and issuance | `rattle-pki` | Strict DER, X.509 and PKCS#10 subset twin; `build_csr`, `verify_csr`, `prepare_root`, `prepare_intermediate`, `prepare_leaf`, `assemble`, `bootstrap`, `validate_server` and `check_enrolled`. SKIs use SHA-384 (RFC 7093), so B does not depend on C. | I2 | I0/I1 (after the demonstrator) | 1 (read-only design pass), 2 (build) | slice 3 |
| **C**: JOSE and codecs | `rattle-jose`, plus a `sha256` worktree of `rattle-sha2` | SHA-256 one-shot (HACL*), base64url and strict PEM (Verilith `text`), bounded JSON, AKP JWK, RFC 9964 thumbprint, `verify_jws` with `decode`, `sign_jws` | JOSE result (`JwsVerified`), codecs, SHA-256 for F's fingerprints | I0/I1 | 3 | slice 1, handed over from E at E's first milestone |
| **D1**: TLS crypto substrate | `rattle-tls` | AES-256-GCM, HKDF-SHA-384 key schedule, record protection | record and schedule contracts to D2 | rattle-sha2 | 0 (**running**) | slice 2 |
| **D2**: TLS peers | `rattle-tls` | Restricted client and server engines, negotiation, reassembly, authentication, Finished and closure | I3 (TLS), `HandshakeFacts` | D1, I1, I2 `validate_server`, rattle-x25519mlkem768 | 3 | slice 2 |
| **E**: HTTP/1.1 | `rattle-http1` | Request and response twin, incremental engines (client and server) and serialization | I3 (HTTP) | `DnsName` (Host) | 2 | slice 1 |
| **F**: CAT integration and evidence | `rattle-cat` (`app/`, `evidence/`, `acceptance/`) and `rattle-http/shared` | The I0/I1 crate and **I1 demonstrator**; the launcher and evidence; nonces, `authenticate` and the dispatcher; the signer; the HTTPS adapter and health driver; the `ca` and `enroll` drivers; trust-anchor loading; fingerprints | I0, I1, I5, the HTTPS adapter | everything | 1 (shared crate and demonstrator), then 3–4 | slice 1 with A in Wave 1. The first slice handed over in Wave 3–4. |

**Concurrency.** At most three heavy builds at once, and at most four live output bases
programme-wide. Slices pass between leads only at recorded milestone handoffs.

- Wave 1 runs two of them, A and D1, while B designs read-only.
- Wave 2 runs three: B, D, and E once A's model milestone lands.
- Wave 3 runs three: C on slice 1 (from E), D2 on slice 2 and B on slice 3.
  - F's **stage-3 milestone**, authenticated ACME in memory over A, B, C and E, starts on the
    first slice that B or C hands over.
  - That milestone runs the original negative cases: a repeated request, a wrong account,
    mismatched CSR names and a wrong issuer.
- Wave 4 is F's socket-level integration and the remaining proof work.

A and F share one lead and one checkout, with coordinated ownership of separate packages
(Astra §4). D1 and D2 have one design owner and separate milestones.

**Ordering rules.**

- **B before C.** B is the critical dependency: the first offline mixed chain is the
  programme's earliest real checkpoint (Astra §5), so it is not delayed behind JOSE or HTTP.
  B needs no SHA-256, because SKIs use SHA-384. SHA-256 is needed by C's thumbprints and F's
  fingerprints, both in Wave 3.
- **OpenSSL first.** The OpenSSL interoperability checkpoint comes **before** extensive D2 proof
  work (Astra W0-R1 §28). As soon as D2 has a fixed-profile handshake executable, run both
  directions against OpenSSL 3.5.5 with the mixed chain, recorded as a measured peer
  limitation or confirmed.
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

### A: ACME lifecycle (Wave 1, `rattle-cat/acme`, slice 1)

**Why.** A defines the programme's meaning of "issued once". At-most-one *outstanding*
operation is weaker than at-most-one *issuance* (Astra §3). The proof must count signing
actions, signatures and commits separately, because counting stored certificates can hide a
duplicate signing.

**Scope.**

- An independent AnTT twin of the I4 state machine and of ACME.md's table and injection points.
- A Rattle `transition` proved to refine the twin.
- H1–H12 proved over every finite input sequence of the twin.
- A checked driver that runs the success, deny, overlapping-finalize, lost-reply, uncertain and expiry traces.
- `VerifiedCsr`, `PreparedCertificate`, `JwsVerified` and the signer are abstract parameters in the twin. In the implementation they are **A-local abstract types**, never `rattle_http_shared` stubs, with a refinement obligation discharged when B and C land.

**First milestone.**

- The complete transition table (INTERFACES.md I4), reviewed by Astra.
- The twin, with H1, H5, H8 and H11 proved.
- The three acceptance traces running in the driver over fixtures.

**Phase-1 exit criteria.**

- H1–H12 are proved. The refinement is proved, including F's signer protocol refining the
  five-counter history.
- The mandatory plants are recorded.
- The `badNonce` retry equivalence is proved.
- The claims table is complete. The Astra conformance review has been run and its findings dispositioned.

**Traps.**

- The serial domain includes bootstrap issuance.
- The finalize dispatcher passes the `VerifiedCsr` in, and the transition must re-check names and key against current state.
- `Uncertain` must never re-sign.
- Do not model nonces here. They are F's `NonceStore`.

**Holds.** Do not promise idempotent newOrder.

### B: PKI and issuance (Wave 1 design, then Wave 2, `rattle-pki`, slice 3)

**Why.** TLS and enrollment can be proved only if validation returns an authenticated key with
its provenance, not a Boolean (Astra §7). The CA's only promise is that it signs exactly the TBS
that the profile and the reservation determine.

**Scope.**

- **The twin.** The DER subset twin: exact lengths, minimal encodings, every byte consumed, the signed span preserved. Then the X.509 and PKCS#10 profile twins from PROFILE.md "PKI profile".
- **The functions.** `build_csr`, `verify_csr`, `prepare_root`, `prepare_intermediate`, `prepare_leaf`, `assemble`, `bootstrap`, `validate_server` and `check_enrolled`, as in I2. ML-DSA goes only through I1, after F's demonstrator passes.
- **The proofs.** The encoding and decoding lemmas, and the issuance-to-validation round trip.
- **The plan.** Before code, it freezes the TBS encoder's exact DER: field order, extension order, SKI by SHA-384 (RFC 7093) and CSR attribute encoding.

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

- **SHA-256.** One-shot SHA-256 in a `sha256` branch worktree of rattle-sha2, ported from the HACL* source already in `third_party/libcrux/sha2-hacl.rs`. Prove it against a FIPS 180-4 / HACL* twin with the 2^61 − 1-byte bound. Never merge it to `main` or publish it without the maintainer's decision.
- **Codecs.** base64url and PEM from Verilith `text` (scalar). The bounded JSON subset.
- **Keys and verification.** The AKP JWK; the thumbprint; `verify_jws` as in INTERFACES.md; `sign_jws` for the client. JOSE stays pure: no nonce store and no account lookup beyond the `KeyLookup` parameter.

**First milestone.** The RFC 9964 §6 thumbprint vectors, computed independently with Python
hashlib over the specified bytes, and original-byte JWS verification.

**Phase-1 exit criteria.**

- `verify_jws` and its O1/O2 are proved.
- Each of these is refused: a duplicate member, `jwk` together with `kid`, a wrong `url`, a non-canonical base64url, `priv`, `b64` or `crit`, and a POST-as-GET distinguished from `{}`.
- JWS signatures cross-checked with OpenSSL's ML-DSA-65 over the signing input.
- SHA-256's claims table. The mandatory plants are recorded. The Astra review is done.

### D1: TLS crypto substrate (running, `rattle-tls`, slice 2)

**Status.** Running to its own plan (`rattle-tls/docs/PLAN.md`, milestones M1–M4). The frozen
package confirms that plan: see W0-1 above.

**Exit criteria.**

- M1–M4 are proved against the FIPS 197, SP 800-38D and RFC 9846 twins.
- CAVP and Wycheproof AES-GCM vectors pass, and so do the key-schedule vectors from tls13.xargs.org.
- A full-size, fragmented server flight is sealed and opened.

### D2: TLS peers (Wave 3, `rattle-tls`, slice 2)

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

- Create `rattle-http/shared` (`rattle_http_shared`) exactly per INTERFACES.md §0–I1, with
  its proved driver.
- **The I1 demonstrator gate.** This is the full table in INTERFACES.md I1: a non-vacuous
  two-sided consumer contract; real successful and unsuccessful verifications in a linked proved
  driver; and refusals of unconditional acceptance, mismatched entries, an entry that predates
  the operation, an entry from another operation, log replacement, forged entries and capacity
  overflow. It also shows that a wrapper ignoring the primitive's result is caught by tests.
- Keep the launcher, the cases and evidence v1 in step with A's traces.

**Waves 3–4 scope.**

- `NonceStore`, `authenticate` and the dispatcher, with "no protected action after refusal" proved.
- The HTTPS adapter.
- The `ca` and `enroll` drivers. The `ca` driver's signer owns `RootKey` and `IntermediateKey` by move, and uses them only for bootstrap and for `SignAuthorization` tokens (I-5, I-R). The drivers follow the launcher protocol in the rattle-cat README.
- Trust-anchor loading, and SHA-256 fingerprints (from C).
- Fault injection.
- The documented one-command run, through the slice lock: `rattle-http/tools/slice-lock CPUS -- python3 -I acceptance/run.py --provider command --require-integration`.

**First milestone (already met by Wave 0).** Executable trace fixtures and evidence validation.

**Phase-1 exit gate.**
`python3 -I acceptance/run.py --provider command --require-integration` passes the three
fresh runs, `success`, `deny` and `lost_reply`.

- **Boundary items.** Each run has **every item that its scenario requires** (THEOREM.md,
  "Boundaries and scenario coverage"), reported by the right process, which the launcher started
  itself from the pinned executable.
- **External checks.** The scenario's external checks were run by the launcher and passed.
- **Evidence.** It validates against schema v3 (CR-10; v2 was CR-8's), with no excluded material.
- **The final review.** A final programme-wide Astra conformance review on fixed revisions.

## Handoff (every lead)

At each handoff, leave the following in the repository's README or `docs/HANDOFF.md`:

- the exact command that reproduces the last result;
- the first open proof obligation and its file;
- any profile change requests;
- the next smallest useful claim.

Expunge finished output bases.

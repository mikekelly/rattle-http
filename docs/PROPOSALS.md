# Proposed changes after the 21 December merge

**Pending ratification.** The last ruling is [CR-12](STATUS.md#change-rulings). This note
compares [the recorded gate and the merged revisions](STATUS.md#merged-revisions) with
[THEOREM.md](THEOREM.md) and [INTERFACES.md](INTERFACES.md). It leaves the frozen documents,
the schema and the claims emitted by rattle-cat unchanged.

## CR-13

Two implementation choices in rattle-cat `4104c40` already carry this name. The proposal is
limited to those choices. Neither would promote a composition claim.

**(a) HTTPS observations.** In INTERFACES I5, “The emitter's contract”, and THEOREM,
“Boundaries and scenario coverage”, allow an item to leave `ADAPTER_ITEMS` only when a
proved function computes the observation and its contract states what the observation
means. Apply this to four items in F, using E's HTTP results and D2's TLS interface.
The [adapter contracts](https://github.com/mikekelly/rattle-cat/blob/4104c4095fab7d7ac1a542871b537671d584ccee/app/https/src/lib.rt)
give the following implications on success.

| Item | Function | What success establishes |
|---|---|---|
| `ca:http_server`, `enroll:http_server_origin` | `ServerWrite::responded` | The admitted bytes complete the dispatched request, the server is closed and TLS accepted the complete response queue, exactly the intended serialization. |
| `enroll:http_client` | `ClientRead::answer` | TLS accepted the whole submitted request, the client is done and the parser reads this response from the admitted stream. |
| `enroll:health` | `ClientRead::health` | The response also has status 200 and body `specs.HEALTH_BODY`. |

For these items the launcher reports `crossed_by: checked` on attested runs.
`ca:socket` and `enroll:socket` remain `tested_adapter`. The item lists required by each
case stay fixed. Transcription by `conn.rs` and the drivers, the order of events and the link
to that connection's authenticated bytes still rely on tests.

**(b) TLS failure origin.** In INTERFACES I5, allow F to populate the existing
`failures[].decided_by` and `category` from D2's `Client::failure` or `Server::failure`
through `failure_view`. Use the validation error for certificate refusals. The alert number
alone gives no origin. In this table “observer” and “peer” mean the corresponding `client`
or `server` value.

| Origin | Decided by | Category |
|---|---|---|
| `RefusedRecord` | observer | `record` |
| `RefusedHandshake` | observer | `handshake_message` |
| `RefusedMessage` with a validation error | observer | `certificate` |
| Other `RefusedMessage` or `Local` | observer | `unknown` |
| `PeerAlert` | peer | `unknown` |
| `TransportEof` | `unknown` | `unknown` |

The [case checks](https://github.com/mikekelly/rattle-cat/blob/4104c4095fab7d7ac1a542871b537671d584ccee/acceptance/cases.py)
now allow a known side with an unknown category. The
[v3 notes](https://github.com/mikekelly/rattle-cat/blob/4104c4095fab7d7ac1a542871b537671d584ccee/evidence/SCHEMA-V3.md)
still describe the earlier checks and six adapter items. The JSON schema and its validator
are unchanged. Encoding strings and assembling the record are tested. D2 gives the message's
phase but cannot identify its exact refusal stage. Adding categories for local failures,
peer alerts or transport EOF would require a separate decision and a new schema version.

## Proposed status changes

Keep THEOREM's “final pins” as [the revisions the final reviews read](STATUS.md#revisions-the-reviews-read).
Add a dated account of the stronger contracts below. The proposed status changes apply only
at the stated scope. Keep the existing run-level labels for I-5 and I-6 until the stronger
statements and their scope are agreed separately from CR-13 (a) and (b).

### At the gate

The [dispatcher contracts](https://github.com/mikekelly/rattle-cat/blob/4104c4095fab7d7ac1a542871b537671d584ccee/app/dispatch/src/lib.rt)
and [A and F's handoff](https://github.com/mikekelly/rattle-cat/blob/7bac3af29dd147206498ecc2ccd4d36a6764db5d/docs/HANDOFF.md)
support these changes to THEOREM's implications and open implementation refinements.

| Entry | Proposed status and scope | What remains |
|---|---|---|
| R-POLICY | **Proved for each `Ca`**. `launch`, bootstrap, `launched`, `configured` and `Core`'s `reach` keep the selected policy through every step and every `PolicyResult` in the history. | The Rust driver loop's use of the one bootstrapped `Ca` rests on inspection. Retain R-POLICY for I-D and T5-deny at run scope. |
| I-5 | **Proved at the dispatcher**. For an authenticated certificate request a 200 implies `served` for that id, ownership by the authenticated account and the exact PEM chain of the committed DER and bootstrap intermediate (`certificate_only`, `certificate`, `canonical`). | The route parser itself and the rendering of other responses remain tested. |
| I-6 | **Proved at the dispatcher given H-WRAP-SIGN** for the signing call. `Ca::committed` and `specs.I6` link the accepted finalize in A's history, stored CSR, approval, reservation, one successful production and committed DER. The five counters are 1. | The run still needs to associate each historical `Request` with the dispatch that authenticated it. |
| I-7 | **Tested only** for the whole implication. **Proved per dispatch** are refusal isolation (including `Dropped`), the `Jose` refusal equations, `from_jws`'s exact mapping, `Keys::of`'s rows, canonical target and the account's JWS log entry. H-WRAP-VERIFY connects the verdict to the call. | The same history link as I-6, the issued-nonce relation and the connection association remain open. |
| T5 (3) | **Open** for the account-key premise. The CA's `account_key` links the JWS entry to A's key. P signs under its one key and sets its account URL from the newAccount reply's `Location`. | Link A's NewAccount row and the rendered `Location` to P's `jwk`, and the reply P received to that request (R-APP). |

**Behaviour to confirm separately.** When `route` yields an ACME resource and the target
differs from `paths::path_of` for that resource and cursor, the dispatcher now answers
404 before authentication. The proved canonical check applies to authenticated requests.

**I4 and H1.** A proves `H1-sign-events-exact` and `H1-acks`. An operation at `Signing` has
zero acknowledgements. Every other operation has `acks = sign_actions` and no outstanding
token. The dispatch-boundary claim still needs to exclude operations left at `Signing`
and account for the transition counter saturating at `u64::MAX`. Clock samples beyond the
dispatch trace also remain open.

**I-1, I-2 and I-4 stay Tested only.** At M6, D2 exports `consumed`, failure origin and
application byte counts modulo 2^64. E proves response completion, the loop lemmas and
`client-i2-drained`. Its sendability predicates are sufficient conditions. The adapter's
`ClientTls` fold and the ordering in `conn.rs` still need to connect these results to the
concrete connection. Keep I-8, I-D, I-L and all three T5 arguments conditional on
R-TLS-HIST and R-APP, and I-9 conditional on R-TLS-HIST. Progress stays tested.

### At the merged library revisions

Use the [claims tables at the merged revisions](STATUS.md#merged-revisions) as sources.
These results do not extend the gate to new pins.

- **R-TLS-HIST and R-APP remain Open.** At rattle-tls `d92678e`, `CHist` and `SHist` give
  one transcript decomposition per role, the application keys and, for the client, the
  validation step's time. `admits-run` relates the delivered stream to admitted plaintexts
  from a connected, completed engine. `sends` relates accepted sends to sealed output.
  These results use the step contract. The exact step twin, the link from consumed records
  to reassembled handshake messages across key changes and the queue for handshake flights
  remain open. F must still carry the stronger history and byte relations through its fold.
- **I2 and I-3.** Keep I-3 **Proved given H-WRAP-VERIFY**. At rattle-pki `c397699`,
  `round-trip-producers` covers the issued chain at the leaf's name, within both validities,
  with two log slots free and the producer contracts satisfied. The result is success with
  both verifications or `BadSignature` at the first failed verification. The theorem does
  not establish that signing implies successful verification. Add `serial8` (at most eight
  octets) and total `assemble` with its issuer-key precondition `bound`. Role binding stays
  with `issue_by_*`. Restrict `validate_server`, `verify_csr`, `build_csr`, `issue_by_root`
  and `issue_by_intermediate` to calls that return. Callers still need to tie the log entries
  to the current operation. I0 API changes and comparing the intermediate's AKI to the anchor
  are separate decisions.

### Assumption ledger and pins

Replace the blanket “tested only” description with sources and scope for each row.

- **H-AESGCM and H-HKDF.** In [D1 at M6](https://github.com/mikekelly/rattle-tls/blob/d565eacc089d2a1548793c5a4135100a06d78596/docs/CLAIMS.md),
  AES-256-GCM seal/open and the profile's HKDF-SHA-384 schedule without PSK are **Proved**
  against their twins. Agreement with the standards is **Reviewed**. Keep CR-12's bounded
  H-SHA256 wording.
- **H-MLKEM.** Retain this hypothesis at the gate. At rattle-mlkem `fbf0383` and
  rattle-x25519mlkem768 `c8c8d2d` the implementation and forwarding are **Proved** against
  the FIPS 203 twin, including key checks and the stricter `dk_accepted` import policy.
  Both crates are total with SampleNTT bounded at 2^64 steps. Agreement with FIPS 203 is
  **Reviewed** within that bound. The hybrid does not prove equality of the two secrets.
  Revisit the termination wording for these pins only. Progress still requires success.
- **H-MLDSA-VERIFY, H-MLDSA-KEYGEN and H-MLDSA-SIGN.** Keep **Tested only** even at
  `6982375`. The proved steps of Verify still need composition. Termination of the I1
  wrappers and their callers remains open. C's `verify_jws` and `sign_jws` likewise cover
  calls that return. Keep the [wrapper bridges](../shared/README.md#claims) separate from
  primitive correctness.

In CONVENTIONS, retain the 20 December pin set as history. Record SHA-256 on rattle-sha2's
`main` since `917a2f2` and the gate's GitHub overrides, with only Rattle local. A move to
new pins calls for a coordinated build and gate. If status revisions are approved, align
the affected frozen sections, rattle-cat's claims table, matrix and emitter, and record
acknowledgements under the [change procedure](CONVENTIONS.md#changing-a-frozen-document).

# ACME retry and refusal semantics

**Frozen by Wave 0, 20 December 2026, revision 3.** Revision 2 followed Astra's Wave 0 review
(W0-R1). Revision 3 followed its re-review (W0-R2) and covers reserved names, signer evidence,
the recovery sequence, `badNonce` for a missing nonce, challenge acknowledgements, and retry at
the same time. **CR-9** (WORKSTREAMS.md, after the final reviews): a lost newOrder reply ends
enrollment, an interrupted recovery is a prefix of the recovery sequence, and injection by
point is the in-memory harness's.

This is the observable behaviour that A's model and F's binding implement and prove. It is
based on Astra's review §4, RFC 8555 §§6–8 (with verified errata) and Pebble `e06fce8` as a
behavioural reference (MPL-2.0, read only). A's plan freezes the complete transition table:
input × pre-state × guard × change × effect × reply (INTERFACES.md I4).

## States (phase 1)

```text
order:  pending ──(all authz valid)──► ready ──(finalize: CSR ok)──► processing ──(commit)──► valid
           │                            │  ▲                             │
           │ (authz invalid / expiry)   │  └──(badCSR: stays ready)      ├──(policy Deny / PolicyLost)──► invalid
           ▼                            ▼                                ├──(Failed / SignNotExecuted)──► invalid
        invalid                      invalid (expiry)                    └──(Uncertain)── processing … (Reconcile)
authz:  pending ──(challenge valid)──► valid      pending ──(challenge invalid / expiry)──► invalid
chall:  pending ──(ack {})──► processing ──(ValidateChallenge result)──► valid | invalid
```

**Statuses.**

- While a challenge is `processing`, its authorization is still `pending` (RFC 8555 §7.1.6).
- Pending and ready orders, and pending authorizations, expire 1 h after creation and become
  `invalid`, with `expires` set at creation.
- `processing` and `valid` orders, and `valid` authorizations, do not expire (D-A6, CR-2). Their
  `expires` is informational. A valid order's certificate stays available for the issuer's
  lifetime.
- Expiry is applied first in any transition, at the `now` that F sampled.

**Within one dispatch.**

- Phase 1 runs each finalize within one dispatch: `EvaluatePolicy`, then `PolicyResult`, then
  `Sign`, then `SignExecuted`, then `SignCompleted`, then commit. The finalize response
  therefore normally carries `valid` or `invalid`.
- The model treats each of those as a separate input. That is how interleavings and faults are
  modelled and proved.
- Challenge validation also runs within the acknowledgement's dispatch. The client still polls
  the authorization if the reply shows `pending`.

## Required observable outcomes

| Scenario | HTTP and problem | Order afterwards | Five counters (emitted / actions / successes / signatures / commits) | Client's next step |
|---|---|---|---|---|
| Finalize, success | `200`, order `valid` with `certificate` URL | `valid` | 1/1/1/1/1 | POST-as-GET the certificate |
| **Finalize reply lost after commit** | (the client sees an I/O error) | `valid` | 1/1/1/1/1, unchanged by recovery | Exactly the recovery sequence: HEAD newNonce, then POST-as-GET of the order (repeated while `processing`), then POST-as-GET of the certificate. Identical DER. **Never another finalize.** Another lost reply during recovery stops the client, so an interrupted run sends a prefix of the sequence (THEOREM.md T5-lost, CR-9). |
| Finalize while `processing` or `valid` | `403 orderNotReady` | unchanged | unchanged | Poll the order |
| Finalize on `pending` | `403 orderNotReady` | `pending` | 0 | Complete the challenge, then poll |
| CSR names ≠ order identifiers, prohibited key, bad CSR signature, extension requested, malformed DER, CSR DER ≠ the finalize payload's | `400 badCSR` (the evidence records the `CsrError` kind) | **stays `ready`** | 0 | Fix the CSR and finalize again |
| Challenge result invalid (`AlwaysInvalid`) | the ack reply shows challenge `invalid` with error `unauthorized`. The authorization and order become `invalid`. | `invalid` | 0 | New order |
| Issuance policy denies (an accepted `PolicyResult(op, Deny)`) | `403 unauthorized`, `detail` "issuance policy denied" | `invalid` with `error` | 0/0/0/0/0. Under `DenyAll`, H8 makes this hold for every order. | Final for this order |
| newOrder for a reserved name (`cat.test`, H12) | `400 rejectedIdentifier` | no order created | 0 | — |
| Policy result lost (`before_reservation`) | `500 serverInternal` | `invalid` | 0, no serial | New order |
| Sign token not executed (`after_reservation`) | `500 serverInternal` | `invalid` | 1/0/0/0/0, serial burned | New order |
| Signing fails definitely (`SignError`) | `500 serverInternal` | `invalid` | 1/1/0/0/0 | New order |
| Signing outcome uncertain (`after_signing`) | `500 serverInternal` | stays `processing` (H4) | 1/1/1/0/0. The success is counted from the signer's production record, not from any delivered message. | Poll. It resolves only by an operator `Reconcile(FoundSignature(e))`, with `e` that same production record, which brings `signatures` and `commits` to 1. `NotSigned` is refused: it needs a recorded `NotInvoked(op)`. |

### Request errors, in dispatch order

The first check that fails decides the response. Every row carries a fresh `Replay-Nonce`.

| # | Check (owner) | Failure response |
|---|---|---|
| 1 | Method allowed on the route (F). Resources that need authentication refuse GET. | `405` with `Allow` (`malformed` problem for ACME resources) |
| 2 | `Content-Type: application/jose+json` (F) | `415` |
| 3 | Body within limits (F) | `413` |
| 4 | Bounded parse of the protected header (F, through C's decoder): the body is at most 32,768 bytes and a document of the JSON subset whose value is an object with a `protected` string, canonical base64url of at most 4,096 bytes, whose bytes are a subset document that is an object (CR-7, C-CR4) | `400 malformed`. No nonce identified. |
| 5 | **Nonce invalidated now** (F). A missing, unknown or already-used nonce. A malformed base64url nonce. | `400 badNonce`, with a fresh usable nonce, for missing, unknown or used. `400 malformed` for a malformed nonce. |
| 6 | `alg` is `ML-DSA-65` (C) | `400 badSignatureAlgorithm`, with `algorithms: ["ML-DSA-65"]` |
| 7 | `jwk` is a valid AKP ML-DSA-65 public key (C) | `400 badPublicKey` |
| 8 | Header and envelope well-formed, with exactly one of `jwk` or `kid` (C) | `400 malformed` |
| 9 | Protected `url` equals the advertised URL exactly (C) | `401 unauthorized`, with `WWW-Authenticate: ACME` per RFC 9110 §11.6.1 / §15.5.2 |
| 10 | The key form is right (`jwk` only on newAccount, `kid` elsewhere; RFC 8555 §6.2), then `kid` resolves to an existing account (F, through C's `KeyLookup`) | `400 malformed` for the wrong form (CR-7, C-CR2); `400 accountDoesNotExist` |
| 11 | Signature verifies (C, through I1) | `401 unauthorized` (with `WWW-Authenticate`) |
| 12 | Typed payload decode (F):<br>• POST-as-GET is exactly the empty payload.<br>• A challenge response is **any JSON object**, its members ignored (§7.5.1). Our client always sends `{}`.<br>• newOrder and finalize refuse unknown members.<br>• newAccount for a known key ignores every field. | `400 malformed` |
| 13 | The principal owns the resource, checked before any status is disclosed (A, H9) | `403 unauthorized` (`404` for an unknown resource id) |
| 14 | A known `jwk` on newAccount | `200` with the existing account URL in `Location`. Submitted account fields are ignored (RFC 8555 §7.3.1). |

**Unknown members.** Phase 1 refuses unknown members in newOrder and finalize payloads. It
ignores the fields of a newAccount with a known key, and the members of a challenge response
object, as RFC 8555 §7.3.1 and §7.5.1 require.

**Retry after `badNonce`.** A retry of the **same logical request** with the nonce from the
`badNonce` response has the same lifecycle effect as a first successful request **evaluated at
the retry's own `now`**. Equivalence is stated on the **lifecycle projection** of the state:
accounts, orders, authorizations, challenges, reservations, store and counters, with values
derived from `now` (expiry, validity) computed at that retry time. A proves this over its model,
with nonces outside the model, and F proves the nonce side. The client always uses the nonce
from the latest response.

## newOrder is not idempotent

Each `newOrder` creates a new order, as in Pebble (`pebble/README.md`, "Order Reuse"). RFC 8555
permits reuse, and Boulder reuses `pending` and `ready` orders. Phase 1 promises **no**
idempotency.

- A lost newOrder reply ends enrollment (CR-9). The client stops, as it does for every lost
  reply except the finalize's, and creates no other order. The orphan order, if C created one,
  is never finalized and expires 1 h after creation.
- Acceptance cases never assume reuse. The harness warns, without failing, when
  `orders_created > orders_finalized + 1`.

newAccount *is* idempotent on the key (§7.3.1).

## Failure injection points

**Who injects (CR-9).** The in-memory harness `memrun` (rattle-cat `app/memrun`) injects any
one of the seven points below, named on its `config` line, and `tests/memrun.py` checks each.
The command drivers take no injection option. Each injects only its scenario's own point:
`ca --case lost_reply` injects `response_delivery`, and `success` and `deny` inject none.

Each point is a **fault input between atomic transitions**, never a point inside one. A's
tests enumerate every point for every operation. Only `response_delivery` must recover in
phase 1. Every other point must fail closed with the counters shown.

| Point | Fault input or action | Expected for finalize (counters as above) |
|---|---|---|
| `before_authenticate` | the request is dropped after HTTP parse | no state change. The nonce is not invalidated. |
| `after_nonce_invalidate` | dropped after step 5 | no lifecycle change. A retry with the old nonce gets `badNonce`, then succeeds with the fresh one. |
| `before_reservation` | `PolicyLost(op)` | `invalid`, 0/0/0/0/0, no serial |
| `after_reservation` | `SignNotExecuted(op)`: the token is dropped | `invalid`, 1/0/0/0/0, serial burned |
| `after_signing` | the signature was produced, then `SignCompleted(op, Uncertain)` | `processing`, 1/1/1/0/0 |
| `response_delivery` | the reply was produced after commit, and the connection is closed before it is written | **T5-lost**, 1/1/1/1/1 |
| `challenge_validation` | `ChallengeResult(…, Invalid)` | authorization and order `invalid` |

## Nonces

- **Format.** 16 bytes from `OsEntropy`, base64url, 22 characters. Freshness is a probabilistic
  premise under A-ENT.
- **Lifetime.**
  - A nonce is **invalidated as soon as it is read** from a parseable protected header, whether
    or not the request later fails (RFC 8555 §6.5).
  - At most 1,024 nonces are outstanding, oldest evicted first.
  - A bounded record of recently invalidated nonces is kept. Unknown means `badNonce`.
- **Where nonces are issued.**
  - Every response to a POST carries exactly one fresh nonce, success or error. So do HEAD
    (200) and GET (204) newNonce.
  - GET directory carries none.
  - The response hook is in the dispatcher's one finalization path, so early refusals carry one
    too.

## Resources and representations

A's and F's plans freeze the typed request and response contracts, with canonical examples.
These must include the following:

- **The account object.** `status`, and an `orders` URL. The orders list is implemented (DECISIONS.md 1, CR-2): POST-as-GET by the owner only; the account's orders that are not `invalid` (RFC 8555 §7.1.2.1), in creation order, at most 16 per page with `Link: rel="next"` (rattle-cat `docs/PLAN.md` §R).
- **Order creation.** `Location` on newOrder.
- **The order object.** `status`, `expires`, the immutable `identifiers` and `authorizations` arrays, `finalize`, `certificate` and `error`.
- **The authorization object.** `identifier`, `status`, `expires` and `challenges`.
- **The challenge object.** `type`, `url`, `status`, `token`, `validated` and `error`.
- **Links.** `Link: <directory>;rel="index"` on responses, and `rel="up"` from a challenge to its authorization.
- **Media types.** `application/json`, `application/problem+json` and `application/pem-certificate-chain`.
- **Client behaviour.** The client sends a `User-Agent` (RFC 8555 §6.1). The client also checks that its CSR key is not its account key (§11.1).

PROFILE.md's deviation list names every omission of mandatory behaviour.

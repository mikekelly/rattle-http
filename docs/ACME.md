# ACME retry and refusal semantics

Frozen by Wave 0, 20 December 2026. This is the observable behaviour that A's model and F's
binding must implement and prove. It builds on Astra's review §4, RFC 8555 §§7–8 and Pebble
`e06fce8` as a behavioural reference (MPL-2.0, read only).

## Order and authorization states (phase 1)

```text
order:  pending ──(all authz valid)──► ready ──(finalize: CSR ok)──► processing ──(commit)──► valid
           │                            │  ▲                             │
           │ (authz invalid / expiry)   │  └──(badCSR: stays ready)      ├──(policy Deny)──────────► invalid
           ▼                            ▼                                ├──(SignCompleted Failed)─► invalid
        invalid                      invalid (expiry)                    └──(Uncertain)── processing … (Reconcile)
authz:  pending ──(challenge valid)──► valid      pending ──(challenge invalid)──► invalid
chall:  pending ──(ack {})──► processing ──(ValidateChallenge result)──► valid | invalid
```

- **The finalize dispatch.** Phase 1 completes every effect of a finalize within one dispatch: `EvaluatePolicy`, then `PolicyResult`, then `Sign`, then `SignCompleted`, then commit. The finalize response therefore carries the final order, `valid` or `invalid`.
  - The model still treats each effect as a separate input. That is how interleavings, such as a second finalize arriving while `processing`, are modelled and proved, and how faults are injected.
- **Expiry.**
  - Orders and authorizations expire 1 h after creation.
  - An expired authorization fails H7's precondition. Finalize on an order with an expired authorization moves it to `invalid` (`unauthorized`).
- **Challenge validation.** It runs within the acknowledgement's dispatch, so the reply to `{}` already shows `valid` or `invalid`. RFC 8555 allows asynchrony, and the client must still poll the authorization if it is `processing`.

## Required observable outcomes

| Scenario | HTTP and problem | Order afterwards | Signing | Client's correct next step |
|---|---|---|---|---|
| Finalize, success | `200`, order `valid` with `certificate` URL | `valid` | exactly 1 `Sign`, 1 signature, 1 commit | POST-as-GET the certificate |
| **Finalize reply lost after commit** | (the client sees an I/O error) | `valid` | 1 / 1 / 1, unchanged by recovery | Fresh nonce (HEAD newNonce), POST-as-GET the order, then download. The certificate is **identical**. |
| Finalize repeated while `processing` or `valid` | `403 orderNotReady` | unchanged | none | Poll the order |
| Finalize on `pending` (authorizations not done) | `403 orderNotReady` | `pending` | none | Complete the challenge, then poll |
| CSR names ≠ order identifiers, CSR key = an account or issuer key, bad CSR signature, CA or other extension requested, malformed DER | `400 badCSR` (the evidence records the `CsrError` kind) | **stays `ready`** | none | Fix the CSR and finalize again |
| Challenge denied (`AlwaysInvalid`) | the ack reply shows challenge `invalid`, error `unauthorized` | authz `invalid`, order `invalid` | none | New order |
| Issuance policy denies | `403 unauthorized`, `detail` = "issuance policy denied" | `invalid`, with `error` set | **none** (H8) | Final for this order. A new order gets the same decision from a denying policy. |
| Signing fails definitely (`SignError`) | `500 serverInternal` | `invalid` | 1 `Sign`, 0 signatures, 0 commits | New order |
| Signing outcome uncertain | `500 serverInternal` | stays `processing` (H4) | 1 `Sign`, then no more signing for this order, ever | Poll. The order stays `processing` until an operator `Reconcile`. Phase 1 exercises `Reconcile` only in the model's tests. |
| JWS bad (signature, `url`, `alg`, header members) | `400 malformed` or `401 unauthorized` (bad signature), with a fresh nonce | unchanged | none | — |
| Nonce unknown or reused | `400 badNonce`, with a fresh `Replay-Nonce` | unchanged | none | Retry the **same logical request** with the new nonce |
| `kid` unknown, or the account does not own the resource | `401 accountDoesNotExist` / `403 unauthorized` | unchanged | none | — |
| POST-as-GET on directory or newNonce | `405` with `Allow` (deviation from §6.3) | — | — | Use GET or HEAD |

**Retry with a new nonce preserves the logical operation.** Retrying an idempotent operation
after `badNonce` gives the same effect as one success. Those operations are POST-as-GET, the
challenge acknowledgement on an already-acknowledged challenge, and finalize, which is guarded
by H10. The model proves that a sequence `request(n1) → badNonce → request(n2)` reaches the same
state as `request(n2)` alone.

## newOrder is not idempotent

Each `newOrder` creates a new order, as in Pebble (`pebble/README.md`, "Order Reuse": Pebble does
not reuse orders). RFC 8555 permits reuse but does not require it, and Boulder reuses
`pending`/`ready` orders. Phase 1 promises **no** idempotency for newOrder.

- A client that loses a newOrder reply creates another. The orphan order is never finalized,
  expires, and has no signing.
- The acceptance cases must not assume that a newOrder retry returns the same order, and the
  harness flags any `orders_created > orders_finalized + 1` as a warning, not a failure.
- Idempotent newOrder would need a separately specified mechanism, such as a client-supplied
  key, and its own state model. It is deferred.

newAccount *is* idempotent on the key. A second newAccount with a known `jwk` returns `200` and
the existing account (RFC 8555 §7.3.1).

## Failure injection points

F's driver accepts `--inject POINT[:ACTION]`. The model's test suite enumerates every point
for every operation. Only `response_delivery` after commit must recover successfully in
phase 1. Every other point must fail closed, with the counters stated.

| Point | Where | Expected (finalize) |
|---|---|---|
| `before_authenticate` | after HTTP parse, before JWS checks | no state change, nonce not consumed |
| `after_nonce_consume` | after the nonce is consumed, before the transition | no state change. The client's retry gets `badNonce` and then succeeds with a fresh nonce. |
| `before_reservation` | after `PolicyResult(Approve)`, before the serial is allocated | order `invalid` (`serverInternal`). 0 / 0 / 0. No serial consumed. |
| `after_reservation` | serial allocated, `Sign` effect not executed | `SignCompleted(Failed)`, so `invalid`. 0 / 0 / 0, since `sign_actions` counts executed `Sign` effects. The serial is burned, never reused. |
| `after_signing` | the signature is returned, completion not delivered | `SignCompleted(Uncertain)`, so `processing`. 1 / 0 / 0. Never re-signed. |
| `after_commit` | committed, reply not yet produced | the reply is generated from the committed state. 1 / 1 / 1. |
| `response_delivery` | reply produced, connection dropped before the bytes are sent | **T5-lost**: the client polls and recovers the identical certificate. 1 / 1 / 1. |
| `challenge_validation` | ValidateChallenge returns invalid | authz and order `invalid` |

**Counters, exactly.**

- `sign_actions` counts `Sign` effects that the signer **executed**, meaning `sign_tbs` was called.
- `signatures` counts `Signed` completions accepted.
- `commits` counts certificates stored.

The model also keeps `sign_effects_emitted`. Over every trace it proves `sign_actions ≤ sign_effects_emitted ≤ 1` for each order.

## Nonce rules

- **Format.** 16 bytes from `OsEntropy`, base64url, 22 characters.
- **Lifetime.** Single use: `consume` is atomic, and the server is the one serialized state owner in phase 1.
- **Where nonces are issued.**
  - Every response to a POST, success or error, carries exactly one fresh nonce. So do HEAD and GET newNonce.
  - Responses to GET directory carry none.
  - The response hook is applied in the dispatcher's one finalization path, so early refusals carry a nonce too (Astra §8).

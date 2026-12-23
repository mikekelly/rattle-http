# rattle-http/shared: `rattle_http_shared`

The shared crate of the rattle-http programme (INTERFACES.md §0 and I1), in Rattle: canonical
DNS names, role-typed ML-DSA keys and entropy, and the **per-operation `CryptoLog`** through
which every ML-DSA signing, verification and key generation of the programme goes. It also
holds the **I1 demonstrator**: a consumer crate outside the shared crate (`consumer/`,
`shared_demo`) and the proved driver `cli/demo` that links both.

It is part of [rattle-http](../README.md), the hub of the rattle-cat programme. MIT
([LICENSE](LICENSE)); see [NOTICE](NOTICE).

## Layout

| Path | What |
|---|---|
| `rattle_http_shared/src/sig.rt` | `CryptoLog`, `Entry`, `LogIds`, `new_log`, and every wrapper: `verify_jws`/`sign_jws`, `verify_csr_sig`/`sign_csr`, `verify_tbs`/`sign_tbs_root`/`sign_tbs_intermediate`, `verify_tls_cv`/`sign_tls_cv`, `generate_account`/`generate_tls_leaf`/`generate_root`/`generate_intermediate`; the message builders |
| `rattle_http_shared/src/keys.rt` | `Public65`, `Public87`, `Sig65`, `Sig87`; `AccountKey`, `TlsLeafKey`, `RootKey`, `IntermediateKey`; `Rnd32`, `Entropy`, `OsEntropy`, `FixtureEntropy` |
| `rattle_http_shared/src/dns.rt` | `DnsName`, `dns_name`, `dns_name_from_wire`, `DnsNameSet` |
| `rattle_http_shared/specs/` | `Sig.antt` (what contracts see of a log), `Msg.antt` (the messages M), `Dns.antt` (`Canonical`), `Kats.antt` (known answers, by kernel evaluation) |
| `consumer/` | `shared_demo`: `Operation` (owns its log, records its id), `accept` and `accept_next` |
| `cli/` | `demo`, the proved driver |
| `tests/` | `vectors.py`, `capacity.py`, `operations.py`, `purposes.py`, `dns.py`, `protocol.py`; `mutations.py` (the planted bugs) |
| `docs/PROOFS.md` | How the proofs go, and every planted bug with what caught it |
| `docs/SPEC-REVIEW.md` | The DNS and message twins read against INTERFACES.md §0 and I1 |
| `testdata/SOURCES.md` | The pinned vectors the tests read |

## Reproducing

You need a checkout of [Rattle](https://github.com/anthropics/rattle) at
`3237c1496bb7566637d2bacf51c67d8c984d4e56` next to the rattle-http checkout, with its compiler
built (`MODULE.bazel` uses `../../rattle/rattle`). Bazel fetches the other dependencies from their
pinned GitHub commits. Run from this directory:

```sh
sha256sum ../../rattle/rattle/build/rattle   # f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0
bazel build //rattle_http_shared //consumer:shared_demo //cli:demo
for t in vectors capacity protocol operations purposes dns; do python3 -I tests/$t.py; done
```

An optional, untracked `user.bazelrc` holds machine settings (the two lines of CONVENTIONS.md),
and a build may be run under the optional CPU lock `../tools/slice-lock CPUS -- bazel …`. Plant
bugs only in a disposable worktree (`tests/mutations.py`, `docs/PROOFS.md`).

**Last result (20 December 2026, revision `e8a4c65` and its documentation).** Rattle `3237c149`, compiler SHA-256 `f33002fb…47e0`;
`rattle_mldsa` `f36032f3`, `rattle_sha3` `74185faa`. The build exits 0; `bazel-bin/cli/demo`
has SHA-256 `4490aafa85a5b872d4037de9c3675152b113135005f5b7e70f7548c815fea0c3`. The shared
Rattle sources stayed unchanged from `fbe939b` through the final reviews at `a4a8f03`, the
[gate pin](../docs/STATUS.md#merged-revisions) `bfbd2d4` and the merge at `db9a61c`. The
measurements below are from the earlier run.

| Test | Result |
|---|---|
| `vectors.py` | 255 vectors (79 valid, 176 invalid; 33 of the invalid are published-valid signatures with a non-empty context, 7 have lengths the types refuse), 79 changed signatures, 9 sign-then-verify, 18 rechecks |
| `capacity.py` | 12 checks: the 257th verification answers false and the log stays at 256; the 256th entry's next signing is `LogFull` and the log stays at 256 |
| `operations.py` | 12 operations, 24 logs: each log's id is its operation's recorded id; a reopened operation has a fresh, empty log; ids never repeat |
| `purposes.py` | 9 runs of all four purposes and five signing wrappers (108 verifications, the byte conversions), 2 `OsEntropy` keys |
| `dns.py` | 2024 names: 24 known answers and 2000 random (seed 1), against an independent reading of §0 |
| `protocol.py` | 15 malformed lines (exit 2), 6 well-formed, a stop, one `LogIds` per process |

Public test seeds: the fixture-entropy names in the tests (`demo-1`, `demo-2`, the empty name,
`capacity`, `operations`, `purposes-1`, `purposes-2`) and `dns.py`'s seed 1. Nothing is skipped.

## The I1 demonstrator

`accept(op: &mut Operation, pk: &Public65, cri: &[u8], sig: &Sig65) -> bool` (consumer/src/lib.rt):

```
ensures accepted { result ≡ true → specs.Gained op.old op.new pk.now cri.now sig.now }
ensures refused  { result ≡ false → specs.Gained op.old op.new pk.now cri.now sig.now → ⊥ }
ensures recorded { op.new.recorded ≡ op.old.recorded }

Gained old new pk m s =
  (new.recorded ≡ old.recorded) × (new.log.id ≡ new.recorded)
  × ((i : ℕ) × (length old.log.entries ≤ i)
     × (get_elem? new.log.entries i ≡ Some (entry Verify CsrSelf pk m s true)))
```

So it returns true exactly when the operation's own log, still carrying the id that the
operation recorded when it opened, gained an ok Verify entry for exactly (pk, M, sig) at an
index the log did not have before the call. `Operation`'s invariant is `log.id ≡ recorded`.
Every row of INTERFACES.md I1's refusal table is refused (docs/PROOFS.md):

| Change | Refused by |
|---|---|
| `accept` returns `true` unconditionally (1) | proof |
| an entry for a different message (2a), key (2b) or signature (2c); a different purpose alone, with key, message, signature and verdict the same (2e); purpose and message both (2d) | proof |
| an identical ok entry that predates the operation: the previous operation's ok verification of exactly (pk, cri, sig), accepted in a fresh operation without an entry there (3c); also a Boolean remembered within one operation (3a) and a `reopen` that keeps the previous operation (3b) | proof |
| an ok entry from another operation's log, opened from the same `LogIds` (4) | proof |
| a fresh log moved into the operation, which keeps its recorded id (5a); truncating (5b), changing the id of (5c), altering an entry of (5d) or appending twice to (5e) the log inside a call | proof (the operation's invariant, the list equations) |
| constructing an `Entry` (6a) or a `CryptoLog` (6b), editing an entry (6c) or pushing one (6g) from outside the crate; reading a seed (6d); making an `Rnd32` (6e); a key of the wrong role (6f) | compiler |
| reaching `LOG_LIMIT` on verify (7a), on sign (7b), or checking it off by one (7c) | proof, and the capacity test on a build without proofs |
| a wrapper that ignores the primitive's verdict (8a) or discards its signature (8b) | test (the reviewed bridge: both still prove) |

## Claims

Statuses as in CONVENTIONS.md. For each crypto row, **O1** (the right inputs and key), **O2**
(the primitive's actual result decides) and **O3** (the primitive is correct) are as stated.

| Claim | Status | Where |
|---|---|---|
| Every **verify and sign** wrapper's log equation on every return path: the id is unchanged; below `LOG_LIMIT` the log gains exactly one entry at its end — (op, purpose, the key's public bytes, M built by `specs.msg` from the caller's inputs, the signature, ok) — with ok the verify result, or (s, true) for `Ok s` and ([], false) for a signing error other than `LogFull`; at `LOG_LIMIT` the log is unchanged and verify returns false, sign returns `Err LogFull` (exactly then). These are the proved postconditions. That no primitive call is made at `LOG_LIMIT` is reviewed call behaviour (H-WRAP-SIGN), not proved. O1: **Proved** (messages built inside the wrapper; keys role-typed). O2 inside the wrapper: H-WRAP-VERIFY, H-WRAP-SIGN. O3: H-MLDSA-VERIFY, H-MLDSA-SIGN. | Proved | `sig.rt` contracts; linked by `cli/demo` |
| **KeyGen**, `generate_*(log, e)`: exactly three implications — `Some k` → the log was below `LOG_LIMIT` and gained exactly one entry `(KeyGen, purpose, k, [], [], true)`; `None` → the log is unchanged; a full log → `None`; the id is unchanged. Below the limit alone nothing is promised: `None` there is allowed. O1: Proved (role-typed result). O2 inside: H-WRAP-KEYGEN. O3: H-MLDSA-KEYGEN. | Proved | `sig.rt` |
| **KeyGen from a drawn seed**, `generate_*_from(log, seed)`: below `LOG_LIMIT` the result is never `None`, and `Some k` gained exactly that one entry; at `LOG_LIMIT`, `None` with the log unchanged. `generate_*` call it after a successful draw. | Proved | `sig.rt` |
| `generate_*` return `None` below the limit only when the entropy's `draw` fails, with no primitive call and the log unchanged (frozen by CR-1, F-CR3) | Reviewed (Astra, F-R1 at `edd4e79`, shared code `406fc52`, as implementation behaviour; not a contract). The KeyGen refactor that followed (`e8a4c65`, measured at `fbe939b`) restructured these bodies; no review has recorded a verdict on it. | `sig.rt` `generate_*` bodies |
| `accept`'s two-sided contract above: true exactly when its own log, with its recorded id, gained an ok Verify entry for exactly (pk, M, sig) during the call. O1: Proved (from the wrapper). O2 above the wrapper: **Proved**. O2 inside: H-WRAP-VERIFY. O3: H-MLDSA-VERIFY. | Proved | `consumer/src/lib.rt`, `consumer/proofs/Lib.antt` |
| `accept_next(prev, ids, pk, cri, sig)`: the new operation's recorded id is `ids.old.next`, and the result is true exactly when that operation's own log, with that id, holds an ok Verify entry for exactly (pk, cri, sig) (`GainedFresh`): nothing from `prev` counts | Proved | `consumer/src/lib.rt` |
| `new_log`: a fresh, empty log whose id is `ids.next`, which advances by one; at the last id it never returns | Proved | `sig.rt` |
| One `LogIds` per process (`LogIds::take` gives it once) | Tested only | `protocol.py` (`takeids`); the contract cannot say "first call" |
| `Operation::open` and `reopen`: a fresh, empty log with the next id, recorded | Proved | `consumer/src/lib.rt` |
| Outside the crate, no code can construct an `Entry`, a `CryptoLog` or an `Rnd32`, access a log's fields (to push onto or edit its entries), or read a role key's seed | Tested only | the compiler's privacy diagnostics on plants 6a–6e and 6g |
| A signing key of one role cannot be passed to another role's wrapper (O1's key selection); public keys are typed by parameter set only | Tested only | the type checker's diagnostic on plant 6f |
| **The bridges H-WRAP-\*, as call behaviour.** The recorded ok is `is_ok()` of the wrapper's one `rattle_mldsa` call on the recorded key, M, `[]` and signature (H-WRAP-VERIFY). Below `LOG_LIMIT` a signing wrapper makes one call with the key's own seed; a successful one's signature is recorded and returned exactly as written, and an unsuccessful one records `[]` and returns the mapped error, never `LogFull`; at `LOG_LIMIT` it makes no call (H-WRAP-SIGN, CR-3 wording). A role key's public key and seed are those of its one `generate_key_pair` call (H-WRAP-KEYGEN). This is distinct from the proved log equations (rows above) and from the functional hypotheses H-MLDSA-* (next row). | **Reviewed** in F-R1 (REVIEWS.md; Astra, at rattle-http `edd4e79`, shared code `406fc52`): all 13 primitive calls hold, signing with the S5 qualification that F-CR5 adopted (CR-3). **Not covered by F-R1:** the later KeyGen refactor (`e8a4c65`, measured at `fbe939b`), which moved H-WRAP-KEYGEN's four calls into `generate_*_from`. It was rebuilt and retested by the A/F lead (WORKSTREAMS.md F-I1-GATE). No review has recorded a verdict on it: the final libraries review had the crate in scope but gave no verdict on that call's new place, and its finding 9 asks for this separation. Also Tested. | each wrapper's one `// H-WRAP-…` line; plants 8a, 8b; `purposes.py` |
| ML-DSA-65 verification as FIPS 204 with ctx = empty, on the vectors used (H-MLDSA-VERIFY); sign-then-verify and key generation through the wrappers (H-MLDSA-SIGN, H-MLDSA-KEYGEN) | Tested only | `vectors.py`, `purposes.py` |
| The record of a signature and the signature returned are the same bytes | Proved | `record_sign65`, `record_sign87`; plant 10 |
| `specs.msg`: Jws = protected ‖ `.` ‖ payload; CsrSelf and CertIssue = the DER as given; TlsServerCv = 0x20 × 64 ‖ "TLS 1.3, server CertificateVerify" ‖ 0x00 ‖ TH, written out in full (146 octets) for a TH of 48 distinct octets | Proved (known answers, kernel evaluation) | `specs/Msg.antt`, `specs/Kats.antt` |
| `jws_message`, `tls_cv_message` build exactly `specs.msg.*` | Proved | `sig.rt` |
| `dns_name(b)` is `Some b` exactly when `specs.dns.Canonical b`, and `None` otherwise; `dns_name_from_wire(b)` the same for `b` with A–Z lowered; a `DnsName` holds only canonical bytes (its invariant) | Proved | `dns.rt` |
| `specs.dns.Canonical` accepts `cat.test`, `example.test`, 63-octet labels and 253-octet names, and refuses upper case, `-` at a label's edge, `xn--`, one label, an all-digit last label (and an IPv4 literal), an empty label, the empty name, a trailing dot, `*`, `_`, a 64-octet label and 254 octets | Proved (known answers) | `specs/Kats.antt` |
| The implementation agrees with an independent reading of §0 on random names | Tested only | `dns.py` |
| `FixtureEntropy` is reproducible: one name gives the same keys and signatures (the SHAKE-256 input encoding is read, not independently tested) | Tested only | `keys.rt`; `vectors.py` (the same name gives the same key and signature) |
| `OsEntropy` draws give working, distinct keys (successful draws only; a short or failed getrandom is not forced in any test) | Tested only | `keys.rt`; `purposes.py`; A-ENT |
| The driver never panics | Proved | `cli/src/main.rt` (`#![never_panics]`) |

## What is not claimed

- **ML-DSA's correctness and termination.** H-MLDSA-* are named hypotheses (rattle-mldsa's top
  level has no functional contract, and its eight public functions are `#[partial]`); every
  wrapper is therefore `#[partial]` too, and its contract holds only when it returns.
- **The bridge as a theorem.** That the recorded ok, signature and public key are the
  primitive's is H-WRAP-*: one line per wrapper, reviewed (F-R1, at `edd4e79`) and tested, never
  proved. The KeyGen calls' current place in `generate_*_from` has no recorded review verdict.
  That ML-DSA itself is correct is H-MLDSA-*, tested only.
- **Uniqueness of `LogIds` as a theorem.** It is a run-time fact (`TakeOnce`), not a contract.
  `new_log` at the last of 2^64 ids never returns rather than repeat an id.
- **Distinct public keys across roles.** A run-time check in I4's staged key-set invariants,
  not here.
- **Secrecy.** Seeds are unreadable outside the crate by the language's privacy, not erased
  (A-KEY); no constant time.
- **The entropy.** A-ENT for `OsEntropy`; `FixtureEntropy`'s output is public.
- **DNS beyond phase 1.** No IDNA (A-labels are refused), no IP literals, one name per set.
- **The demonstrator's purpose.** `accept` covers `CsrSelf`; the other purposes have the same
  wrapper shape and equations, and are exercised by `purposes.py`, but no consumer contract is
  proved over them here.

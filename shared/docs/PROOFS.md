# Proofs and planted bugs

## What is proved, and how

- **The wrappers** (`rattle_http_shared/src/sig.rt`). Each wrapper's contract follows from the
  contracts of three small helpers, `is_full` (the capacity test), `append` (pushes one entry;
  requires room; keeps the id) and `record_verify` / `record_sign65` / `record_sign87` /
  `record_keygen` (build the entry and append it), with the default tactic
  (`auto, append-nil, append_assoc`). `rattle_mldsa`'s calls have no functional contract, so
  each wrapper's equation holds for *any* `ok` and any signature bytes: what ties them to the
  primitive is the one line under `// H-WRAP-…` in each wrapper (THEOREM.md, the reviewed
  bridge). Entries are built only by the private `entry`; logs only by `new_log`.
- **The message builders.** `copy`, `jws_message` and `tls_cv_message` are proved by loop
  invariants of the form "built so far ++ what is left ≡ the spec" (`proofs/Invariants.antt`),
  plus one lemma, `replicate 64 32` by evaluation (`proofs/Lib.antt`).
- **DNS** (`dns.rt`). `split_labels`, `all_ldh`, `all_digits`, `labels_ok` and `lowered` by
  loop invariants; `is_at` by a short proof on its two branches; the rest by the tactic. The
  twin `specs/Dns.antt` is a direct reading of INTERFACES.md §0 (split at `.`, then the
  conditions per label and on the whole); `specs/Kats.antt` proves 21 DNS known answers, the
  lowering, and four layouts of the messages, each by `refl` (kernel evaluation).
- **The consumer** (`consumer/`). `Operation`'s invariant is `log.id ≡ recorded`. `accept`'s two
  clauses are proved by hand in `consumer/proofs/Lib.antt` from `verify_csr_sig`'s contract and
  two list lemmas (`found_at_end`, `found_past_end`): below the limit the entry at the old
  length is the new one, whose ok is the result; at the limit nothing exists at or past the old
  length (`get_elem?-eq-none`).
- **The driver** (`cli/`) is `#![never_panics]`; its verdict covers the consumer and the shared
  crate, and through them rattle-mldsa and rattle-sha3.

There are no axioms, no `unproved`, no `proved = False` in committed text, no raised limits, and
no `prove!`.

## Planted bugs

`tests/mutations.py N` applies bug N as exact patches. Each was measured on revision `952faa4`
(plus the README): apply; `slice-lock 8-15 -- bazel build //rattle_http_shared
//consumer:shared_demo //cli:demo`; restore with `git checkout --`, and check that `git status`
is clean. Then, separately, each bug that is not a compiler error was built again **without
proofs** (`proved = False` in the three rules: temporary, never committed) and the six tests run
on that executable, to see whether the tests alone would notice. "Proof" names the goal left
open, or the proof step that no longer checks.

| Bug | Where | Caught by (proved build) | Tests on a build without proofs |
|---|---|---|---|
| 1 `accept` returns true unconditionally | consumer | proof: `accept`'s accepted clause (`result` is `true`, not the wrapper's verdict) | vectors, capacity, protocol, operations fail |
| 2a entry for a different message | consumer | proof: accepted clause (the entry's message is another constant) | vectors, capacity, operations, purposes fail |
| 2b entry for a different key | consumer | proof: accepted clause (key) | vectors, capacity, operations, purposes fail |
| 2c entry for a different signature | consumer | proof: accepted clause (signature) | vectors, capacity, operations, purposes fail |
| 2d entry for a different purpose (`verify_jws`, so M is `cri ‖ .` too) | consumer | proof: `accept`'s proof no longer checks; the clause is false (below) | vectors, capacity, operations, purposes fail |
| 3a an identical ok verdict remembered from an earlier call | consumer | proof: as 2d | vectors, capacity, operations fail |
| 3b `reopen` keeps the earlier log | consumer | proof: `reopen`'s goal (empty log, next id) | operations fails |
| 4 entry in another operation's log | consumer | proof: as 2d, and the refused clause left open | vectors, capacity, protocol, operations, purposes fail |
| 5a log replaced by a fresh one | consumer | proof: `Operation`'s invariant (`log.id ≡ recorded`) and the accepted clause | vectors, capacity, protocol, operations, purposes fail |
| 5b log truncated | `verify_csr_sig` | proof: `returns-clause-room` | vectors, capacity, operations, purposes fail |
| 5c id changed | `verify_csr_sig` | proof: `returns-clause-id` | operations fails |
| 5d previous entry altered | `append` | proof: `append`'s list equation | **none** (no request shows an entry's fields) |
| 5e entry appended twice | `verify_csr_sig` | proof: `returns-clause-room` (both paths) | vectors, capacity, protocol, operations, purposes fail |
| 6a `Entry { .. }` outside the crate | consumer | compiler: "`Entry` has no visible field `op`" | — |
| 6b `CryptoLog { id: recorded, .. }` outside | consumer | compiler: "`CryptoLog` has no visible field `id`" | — |
| 6c an entry of the log changed outside | consumer | compiler: "`CryptoLog` has no visible field `entries`" | — |
| 6d a seed read outside | consumer | compiler: "`&TlsLeafKey` has no visible field `seed`" | — |
| 6e an `Rnd32` made outside | consumer | compiler: "expected a value" (the tuple constructor is private) | — |
| 6f a key of the wrong role | consumer | compiler: "expected `&TlsLeafKey`, found `&AccountKey`" | — |
| 7a no capacity check on verify | `verify_csr_sig` | proof: `record_verify-requires`, `returns-clause-full` | capacity fails |
| 7b no capacity check on sign | `sign_csr` | proof: `record_sign65-requires`, `-signed`, `-full` | capacity fails |
| 7c capacity off by one | `is_full` | proof: `is_full`'s `returns` | capacity fails |
| 8a verify ignores the primitive (ok = true) | `verify_csr_sig` | **builds** (the bridge) | vectors, capacity, protocol, operations, purposes fail |
| 8b sign discards the primitive's signature | `sign_csr` | **builds** (the bridge) | vectors, capacity, operations, purposes fail |
| 9 `new_log` does not advance the ids | `new_log` | proof: `new_log`'s `returns` | operations fails |
| 10 one signature recorded, another returned | `record_sign65` | proof: `returns-clause-signed` | vectors, capacity, operations, purposes fail |
| d1 a 64-octet label accepted | `dns.rt` `label_ok` | proof: `label_ok`'s `returns` | dns fails |
| d2 an A-label accepted | `label_ok` | proof: `label_ok`'s `returns` | dns fails |
| d3 twin: 64-octet labels allowed (implementation following) | `specs/Dns.antt` | proof: the known answer `refuses_64_octet_label` | dns fails |
| d4 twin: all-digit last label allowed (implementation following) | `specs/Dns.antt` | proof: `refuses_digits_last`, `refuses_ipv4` | dns fails |

**No bug is caught by neither.** 5d is caught only by the proof; 8a and 8b only by the tests,
as INTERFACES.md I1 requires of the bridge. Plant 8b shows that the bridge covers signing too:
the proof ties the recorded signature to the returned one (bug 10), not either to the
primitive.

### Why the consumer's failures are refusals, not brittle proofs

For bugs 1, 2a–2c and 5a the build names the clause, or shows the wrong value where the right
one was needed. For 2d, 3a and 4 the hand proof of `accept` no longer matches the code's
shape, so the build fails before it reaches the clause; that alone would show only that the
proof was written for the right code. Each clause is, however, **false** under the facts that
any proof could use, so no proof exists:

- **2d.** `verify_jws`'s contract allows result `true` with the log gaining exactly
  `entry Verify Jws pk (cri ++ [46]) sig true`. `Gained` needs an entry at or past the old
  length with purpose `CsrSelf`; the only one there has `Jws`. The accepted clause fails.
- **3a.** After an earlier call set the remembered flag, `verify_csr_sig`'s contract allows
  result `false` (entry with ok `false`), and `accept` returns `true`; the only entry past the
  old length has ok `false`. The accepted clause fails.
- **4.** The operation's log is not touched, so nothing is at or past its old length; the
  other log's verdict may be `true`. The accepted clause fails.

The tests on builds without proofs confirm each with a run (the table's last column).

## Reproducing the measurements

```sh
python3 -I tests/mutations.py 5b
../tools/slice-lock 8-15 -- bazel build //rattle_http_shared //consumer:shared_demo //cli:demo
git checkout -- rattle_http_shared consumer cli && git status --short
```

# Proofs and planted bugs

## What is proved, and how

- **The wrappers** (`rattle_http_shared/src/sig.rt`). Key generation is split: `generate_*`
  draw the seed and call `generate_*_from`, which holds the one primitive call. Each wrapper's contract follows from the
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
- **The consumer** (`consumer/`). `Operation`'s invariant is `log.id ≡ recorded`. `accept_next`
  (the next operation of a connection: reopen, then accept) is proved by the tactic from
  `reopen`'s and `accept`'s contracts. `accept`'s two
  clauses are proved by hand in `consumer/proofs/Lib.antt` from `verify_csr_sig`'s contract and
  two list lemmas (`found_at_end`, `found_past_end`): below the limit the entry at the old
  length is the new one, whose ok is the result; at the limit nothing exists at or past the old
  length (`get_elem?-eq-none`).
- **The driver** (`cli/`) is `#![never_panics]`; its verdict covers the consumer and the shared
  crate, and through them rattle-mldsa and rattle-sha3.

There are no axioms, no `unproved`, no `proved = False` in committed text, no raised limits, and
no `prove!`.

## Planted bugs

`tests/mutations.py N` applies bug N as exact patches. Revision `e8a4c65` (branch `shared-r1`, rebased unchanged in `shared/` from `189eaac`)
was measured in a disposable worktree, `/home/ubuntu/code/rattle-http-shared-w`, with its own
output base (removed afterwards):

```sh
git -C ~/code/rattle-http worktree add -b shared-r1 /home/ubuntu/code/rattle-http-shared-w HEAD
cd /home/ubuntu/code/rattle-http-shared-w/shared && cp ~/code/rattle-http/shared/user.bazelrc .
python3 -I tests/mutations.py N
../tools/slice-lock 8-15 -- bazel build //rattle_http_shared //consumer:shared_demo //cli:demo
git checkout -- . && git status --short        # clean between plants; a plant is never committed
# afterwards: bazel clean --expunge; git worktree remove; git branch -D
```

"Proved build" is that build: the goal it leaves open, or the proof step or compiler
diagnostic that stops it. For 8a and 8b, which build, the tests ran on that **proved mutant
executable**. "Build without proofs" is a second measurement for some bugs: `proved = False`
in the three rules (temporary, never committed) and the six tests on that executable, to show
whether the tests alone notice, and that the planted path runs.

| Bug | Where | Proved build | Build without proofs |
|---|---|---|---|
| 1 `accept` returns true unconditionally | consumer | proof: `accept`'s accepted clause (`result` is `true`, not the wrapper's verdict) | vectors, capacity, protocol, operations fail (406fc52) |
| 2a entry for a different message | consumer | proof: accepted clause (the entry's message is another constant) | vectors, capacity, operations, purposes fail (406fc52) |
| 2b entry for a different key | consumer | proof: accepted clause (key) | as 2a (406fc52) |
| 2c entry for a different signature | consumer | proof: accepted clause (signature) | as 2a (406fc52) |
| 2d different purpose **and** message (`verify_jws`: M is `cri ‖ .`) | consumer | proof: `accept`'s proof no longer checks; the clause is false (below) | as 2a (406fc52) |
| 2e **purpose only**: the wrapper records `Jws` for a CSR verification, key, M, signature and verdict unchanged, its own contract changed to match | `verify_csr_sig` | proof: `accept`'s accepted clause ("differ only where one has `Jws` … the other `CsrSelf`"); the mutant wrapper itself proves | all pass: no request shows an entry's purpose |
| 3a a Boolean remembered from an earlier ok verification in the same operation (not the tuple, not across operations) | consumer | proof: as 2d | vectors, capacity, operations fail (406fc52) |
| 3b `reopen` returns the previous operation unchanged instead of a fresh one | consumer | proof: `reopen`'s `returns` (empty log, next id) | operations fails (406fc52) |
| 3c **an identical ok entry from an earlier operation**: `accept_next` verifies exactly (pk, cri, sig) in the previous operation's log, opens a genuinely fresh operation, and accepts on that earlier verification without appending to the new log | consumer `accept_next` | proof: `accept_next`'s `returns-clause-accepted` (tactic) | operations fails: the new log's length is 0 where 1 is expected, with the verdict still reported, so the earlier verification decided |
| 4 an ok entry from **another operation's log**: `accept_next` opens a second operation from the same `LogIds`, verifies in its log, and returns that verdict for the new operation | consumer `accept_next` | proof: `accept_next`'s `returns-clause-accepted` (tactic) | operations fails: the new log's length is 0, the verdict coming from the other log |
| 5a a fresh log **moved into** the new operation, which keeps its recorded id | consumer `accept_next` | proof: `Operation`'s invariant `log.id ≡ recorded` at the move (`invariant_of-next`) | operations fails: "a log's id differs from its operation's recorded id" |
| 5b log truncated | `verify_csr_sig` | proof: `returns-clause-room` | vectors, capacity, operations, purposes fail (406fc52) |
| 5c id changed | `verify_csr_sig` | proof: `returns-clause-id` | operations fails (406fc52) |
| 5d previous entry altered | `append` | proof: `append`'s list equation | **none** (no request shows an entry's fields) (406fc52) |
| 5e entry appended twice | `verify_csr_sig` | proof: `returns-clause-room` (both paths) | vectors, capacity, protocol, operations, purposes fail (406fc52) |
| 6a `Entry { .. }` outside the crate | consumer | compiler: "`Entry` has no visible field `op`" | — |
| 6b `CryptoLog { id: recorded, .. }` outside | consumer | compiler: "`CryptoLog` has no visible field `id`" | — |
| 6c an entry of the log edited outside | consumer | compiler: "`CryptoLog` has no visible field `entries`" | — |
| 6d a seed read outside | consumer | compiler: "`&TlsLeafKey` has no visible field `seed`" | — |
| 6e an `Rnd32` made outside | consumer | compiler: "expected a value" (the tuple constructor is private) | — |
| 6f a key of the wrong role | consumer | compiler: "expected `&TlsLeafKey`, found `&AccountKey`" | — |
| 6g **`entries.push(e)`** outside, for an `Entry` the consumer is given | consumer `forge` | compiler: "`CryptoLog` has no visible field `entries`" | — |
| 7a no capacity check on verify | `verify_csr_sig` | proof: `record_verify-requires`, `returns-clause-full` | capacity fails (406fc52) |
| 7b no capacity check on sign | `sign_csr` | proof: `record_sign65-requires`, `-signed`, `-full` | capacity fails (406fc52) |
| 7c capacity off by one | `is_full` | proof: `is_full`'s `returns` | capacity fails (406fc52) |
| 8a verify ignores the primitive (ok = true) | `verify_csr_sig` | **builds** (the bridge). On the proved mutant: Wycheproof — 126 of 133 rejection vectors answered valid (the 7 others have lengths the types refuse, so no call), 77 of 77 changed signatures answered valid; ACVP — sigVer 15 of 15 rejections and sigGen 28 of 28 context-bound rejections answered valid, 2 of 2 changed signatures answered valid; capacity, operations and purposes fail too | — |
| 8b sign discards the primitive's signature (zeros) | `sign_csr` | **builds** (the bridge). On the proved mutant: every sign-then-verify fails (`signverify`: `invalid invalid`; capacity, operations; purposes' CsrSelf pair). The Wycheproof and ACVP verification vectors pass, as they should: they do not sign | — |
| 9 `new_log` does not advance the ids | `new_log` | proof: `new_log`'s `returns` | operations fails (406fc52) |
| 10 one signature recorded, another returned | `record_sign65` | proof: `returns-clause-signed` | vectors, capacity, operations, purposes fail (406fc52) |
| d1 a 64-octet label accepted | `dns.rt` `label_ok` | proof: `label_ok`'s `returns` | dns fails (406fc52) |
| d2 an A-label accepted | `label_ok` | proof: `label_ok`'s `returns` | dns fails (406fc52) |
| d3 twin and implementation: 64-octet labels allowed | both | proof: the known answer `refuses_64_octet_label` | dns fails (406fc52) |
| d4 twin and implementation: all-digit last label allowed | both | proof: `refuses_digits_last`, `refuses_ipv4` | dns fails (406fc52) |
| d3t **twin only**: 64-octet labels allowed | `specs/Dns.antt` | proof: the known answer `refuses_64_octet_label` | — |
| d4t **twin only**: all-digit last label allowed | `specs/Dns.antt` | proof: `refuses_digits_last`, `refuses_ipv4` | — |

Every proved-build result above is from `e8a4c65` (= `189eaac` before the rebase). Results marked (406fc52) in the last column
were measured on that revision, where those plants and the code they touch are the same.

**No bug is caught by neither.** 5d and 2e are caught only by proofs; 8a and 8b only by the
tests, as INTERFACES.md I1 requires of the bridge. Plant 10 shows that the proof ties the
recorded signature to the returned one; 8b, that nothing but the bridge ties either to the
primitive.

### Why the consumer's remaining structural failures are refusals

For 1, 2a–2c, 2e, 3c, 4 and 5a the build names the clause or the invariant, or shows the wrong
value where the right one was needed. For 2d and 3a the hand proof of `accept` no longer
matches the code's shape, so the build stops before the clause; that alone would show only
that the proof was written for the right code. Each clause is, however, **false** under the
facts any proof could use:

- **2d.** `verify_jws`'s contract allows result `true` with the log gaining exactly
  `entry Verify Jws pk (cri ++ [46]) sig true`. `Gained` needs an entry at or past the old
  length with purpose `CsrSelf`; the only one there has `Jws`. The accepted clause fails.
- **3a.** After an earlier call set the remembered flag, `verify_csr_sig`'s contract allows
  result `false` (entry with ok `false`), and `accept` returns `true`; the only entry past the
  old length has ok `false`. The accepted clause fails.

The builds without proofs confirm each with a run (the table's last column).

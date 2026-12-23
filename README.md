# rattle-http

The hub of the **rattle-cat** programme: an experiment in building post-quantum HTTPS from
proved parts. The programme's test scenario is an ephemeral private ACME CA, in the style of
Pebble, that issues an ML-DSA certificate over a post-quantum TLS 1.3 profile; a second HTTPS
server then serves with the issued credential, and a fresh authenticated connection fetches
`GET /health` from it.

Everything is written in [Rattle](https://github.com/anthropics/rattle), a Rust dialect whose
programs carry machine-checked proofs, checked by its proof assistant AnTT. The protocol code is
in the sibling repositories listed below. This repository holds what they share:

- the **frozen design documents** in [`docs/`](docs): the profile, the interfaces, the
  composition theorem, the ACME semantics, the conventions, and the review and change records;
- the **shared crate** [`shared/`](shared/README.md) (`rattle_http_shared`): canonical DNS
  names, role-typed ML-DSA keys, and the per-operation `CryptoLog` through which every ML-DSA
  signing, verification and key generation of the programme goes;
- [`tools/slice-lock`](tools/slice-lock), an optional build helper.

**Status: research code. Not audited. No constant time, and no erasure of secrets. The final
independent reviews found that the programme "does not conform" as it stood at the revisions
they read; change rulings CR-9 to CR-11 record the dispositions. Read
[docs/STATUS.md](docs/STATUS.md) and [docs/THEOREM.md](docs/THEOREM.md) before relying on
anything here.**

## At a glance

- **The latest recorded gate** passed `success`, `deny` and `lost_reply` at rattle-cat
  `4104c40` on 21 December 2026. Checked code crossed 28/28, 19/19 and 22/22 required items.
  The tested adapter observed both socket items in every case. External checks passed 5/5,
  3/3 and 4/4. The evidence uses schema v3 and PROFILE revision 7. The merge to `main`
  included two more documentation commits in rattle-cat. The gate did not run at that head
  (`7bac3af`) or against every [merged library revision](docs/STATUS.md#merged-revisions).
- **End-to-end safety.** T5, T5-deny and T5-lost are reviewed paper arguments conditional
  on R-TLS-HIST and R-APP. T5-deny also assumes R-POLICY. The
  [frozen theorem](docs/THEOREM.md#the-theorems) gives the status at the final reviews.
  The latest gate still reports I-1, I-2 and I-4 through I-7 as **Tested only**.
- **What changed.** The dispatcher proves policy preservation for each `Ca`, the certificate
  reply for an authenticated request and the history from a finalize event to the commit.
  The adapter computes four HTTPS observations with proved contracts. Linking each recorded
  request to its authentication and the HTTP exchange to the TLS connection remains open.
  [Proposed revisions](docs/PROPOSALS.md) separate those obligations from the proved parts.
- **Proved, per library.** Each repository has a proved driver and a claims table whose statuses
  are Proved, Proved given named hypotheses, Reviewed, Tested only and Open. In `shared/`, the
  wrappers' log equations, the demonstrator's two-sided `accept` contract and the DNS-name check
  are **Proved**; ML-DSA's own behaviour (H-MLDSA-\*) is **Tested only**, and the
  wrapper-to-primitive bridges (H-WRAP-\*) are **Reviewed**, with one later refactor that no
  review has recorded a verdict on ([shared/README.md](shared/README.md#claims)).
- **Progress is tested, not proved.** The theorems are safety statements.
- **A declared test subset.** One TLS suite, group and signature scheme; simulated challenge
  validation; no revocation. The 27 deviations from the standards are listed in
  [docs/PROFILE.md](docs/PROFILE.md#deviations-from-the-standards).
- **Review record.** Astra 6.3 (GPT-6.3) reviewed the design, the plans, the libraries and the
  composition. The two final reviews, the re-review and the final consistency check found "Does
  not conform". The final check rated the three remaining findings "Partly". Neither published
  gate has been reviewed. Verdicts and dispositions are in [docs/REVIEWS.md](docs/REVIEWS.md).

## Repositories

| Repository | Workstreams | What it holds |
|---|---|---|
| [rattle-cat](https://github.com/mikekelly/rattle-cat) | A, F | The ACME lifecycle model and its history laws; the `ca` and `enroll` drivers, the launcher, the evidence schema and the acceptance gate. Go here to run the scenario. |
| [rattle-pki](https://github.com/mikekelly/rattle-pki) | B | Strict DER, the X.509 and PKCS#10 subset, issuance and path validation |
| [rattle-jose](https://github.com/mikekelly/rattle-jose) | C | base64url and PEM, bounded JSON, AKP JWK, thumbprints, JWS verification and signing |
| [rattle-sha2](https://github.com/mikekelly/rattle-sha2) | C | One-shot SHA-256, on that repository's `main` since `917a2f2` |
| [rattle-tls](https://github.com/mikekelly/rattle-tls) | D1, D2 | AES-256-GCM, the key schedule and record protection; the restricted TLS 1.3 client and server engines |
| [rattle-http1](https://github.com/mikekelly/rattle-http1) | E | The HTTP/1.1 twin, and the request and response engines |
| rattle-http (this repository) | programme, F | The frozen documents and the shared crate |

[Programme status](docs/STATUS.md) distinguishes the final reviews' revisions (the *final
pins*), the first published gate at `c8eff20`, the later gate at `4104c40` and the merged
revisions of each library.

## Quick start

This repository's only code is the shared crate and its demonstrator. To run the whole
scenario, go to [rattle-cat](https://github.com/mikekelly/rattle-cat).

**For rattle-cat's gate, check out the pinned commit, not `main`.** The acceptance launcher reads
`docs/PROFILE.md` from a rattle-http checkout beside rattle-cat, and refuses to start unless that
checkout is at exactly the `rattle_http_shared` pin,
`bfbd2d467a771b83264cb9a32ebc3b33198af12c`, with PROFILE.md unmodified. This repository's `main`
has moved past `bfbd2d4` with commits that leave PROFILE.md unchanged (documentation, comments
and `tools/slice-lock`), so clone it next to rattle-cat and run
`git -C rattle-http checkout --detach bfbd2d467a771b83264cb9a32ebc3b33198af12c`
([docs/STATUS.md](docs/STATUS.md#the-profilemd-checkout-for-the-gate)).

**Prerequisites.** x86-64 Linux, Bazel (the version in `shared/.bazelversion`), Python 3, and a
checkout of [Rattle](https://github.com/anthropics/rattle) at commit
`3237c1496bb7566637d2bacf51c67d8c984d4e56` next to this repository, with its compiler built
(`shared/MODULE.bazel` uses `../../rattle/rattle`). Bazel fetches the other dependencies from
their pinned GitHub commits.

```sh
cd shared
sha256sum ../../rattle/rattle/build/rattle   # f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0
bazel build //rattle_http_shared //consumer:shared_demo //cli:demo
for t in vectors capacity protocol operations purposes dns; do python3 -I tests/$t.py; done
```

The build checks the proofs and exits 0. Each test runs the proved driver `bazel-bin/cli/demo`
and reports its counts; the last recorded counts and the driver's hash are in
[shared/README.md](shared/README.md#reproducing).

`tools/slice-lock CPUS -- COMMAND` is an optional helper for machines that run several builds at
once: it pins COMMAND to a `taskset` CPU list at the lowest priority, under an exclusive lock
named after that list.

## Documentation

A suggested reading order:

| # | Document | What it freezes or records |
|---|---|---|
| 1 | [docs/PROFILE.md](docs/PROFILE.md) | The one phase-1 profile (revision 7): TLS 1.3 (0x1302, 0x11EC, 0x0905/0x0906), ACME, JOSE, PKI, HTTP/1.1, size limits checked against measured worst cases, pinned specifications, the 27 deviations, and what phase 2 gets |
| 2 | [docs/THEOREM.md](docs/THEOREM.md) | The stage-5 composition theorems (safety) and conditional progress, their owned implications with their status at the final pins, the boundary items with per-scenario coverage, and the assumption ledger, including the open implementation refinements (CR-9) |
| 3 | [docs/INTERFACES.md](docs/INTERFACES.md) | I0 shared types; I1 signing and verification through a runtime `CryptoLog`, with the three obligations at each crypto boundary; I2 PKI (`ValidatedPeer`); I3 sans-IO engines; I4 ACME model, the five issuance counters and history invariants H1–H12; I5 evidence (schema v3 since CR-10) |
| 4 | [docs/ACME.md](docs/ACME.md) | Retry and refusal semantics, failure injection points, and newOrder's non-idempotence |
| 5 | [shared/README.md](shared/README.md) | The I1 crate `rattle_http_shared`: its claims table, the I1 demonstrator and its last result. Its proofs and planted bugs are in [shared/docs/PROOFS.md](shared/docs/PROOFS.md), and its specification review in [shared/docs/SPEC-REVIEW.md](shared/docs/SPEC-REVIEW.md). |
| 6 | [docs/STATUS.md](docs/STATUS.md) | Both gates, merged revisions, review history, the PROFILE.md checkout the gate needs and the list of rulings CR-1–CR-12 |
| 7 | [docs/REVIEWS.md](docs/REVIEWS.md) | Independent reviews of this package and their dispositions, including the final reviews |
| 8 | [docs/WORKSTREAMS.md](docs/WORKSTREAMS.md) | Workstreams A, B, C, D1, D2, E and F: scope, milestones, exit criteria, waves and briefs. Change rulings are at the top. |
| 9 | [docs/CONVENTIONS.md](docs/CONVENTIONS.md) | Repositories, Bazel modules and the pin set, proved drivers, claims tables, planted bugs, build rules, Astra reviews, and the change procedure |
| 10 | [docs/MANIFEST.md](docs/MANIFEST.md) | Donors, pins, licences, and what may be copied where |
| 11 | [docs/DECISIONS.md](docs/DECISIONS.md) | The decisions taken on Wave 0's open questions |
| 12 | [docs/PROPOSALS.md](docs/PROPOSALS.md) | CR-13 (a) and (b) pending ratification, proposed status changes and remaining work |

The documents are the programme's working records, frozen under a change procedure
([docs/CONVENTIONS.md](docs/CONVENTIONS.md#changing-a-frozen-document)). For publication, file
paths and build-machine details were removed from them; no claim, ruling or result was changed.
The review run logs that the records name (`astra-…`) are not published.

## Related projects

- [rattle-crypto](https://github.com/mikekelly/rattle-crypto): the index of the proved
  cryptography this programme builds on, and
  [the method](https://github.com/mikekelly/rattle-crypto/blob/8b8fcf9092ea540a9a393321814043a8d1351d9a/docs/METHOD.md) whose kind of evidence
  every boundary here carries.
- [rattle-mldsa](https://github.com/mikekelly/rattle-mldsa) and
  [rattle-sha3](https://github.com/mikekelly/rattle-sha3): the shared crate's dependencies. The
  programme's pin set of 20 December is in [docs/CONVENTIONS.md](docs/CONVENTIONS.md#pin-set),
  and the later gate pins are in [docs/STATUS.md](docs/STATUS.md#merged-revisions).
- The programme's repositories, listed [above](#repositories).

## License

MIT ([LICENSE](LICENSE)). The shared crate carries its own [LICENSE](shared/LICENSE) and
[NOTICE](shared/NOTICE), which records the material taken from Rattle (Apache-2.0,
[shared/third_party/rattle](shared/third_party/rattle)).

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

**Status, 23 December 2026.** All three integration scenarios passed. Independent
[follow-up reviews](docs/REVIEWS.md#cr-13-consistency-review-23-december-2026)
closed the three outstanding findings from the December 21 consistency check.
Full programme conformance remains open.

This is research code. It has no security audit, constant-time guarantee or secret erasure.

## What passed

The [CAT gate](docs/STATUS.md#latest-recorded-gate)
used the two TLS flight proofs, the HTTPS connection histories and the
ML-DSA exact signing result. The launcher
checked the build manifest, the two executables and the evidence from each run.
The two socket observations in each case come from tested adapter code.

| Scenario | Checked items | Socket observations | OpenSSL checks |
|---|---:|---:|---:|
| Certificate issued and used for `GET /health` | 28/28 | 2/2 | 5/5 |
| Issuance denied | 19/19 | 2/2 | 3/3 |
| Finalize reply lost | 22/22 | 2/2 | 4/4 |

The [provider proofs](docs/STATUS.md#provider-proofs-on-23-december) link the
handshake messages received and the records generated locally to one completion
for both TLS roles. CAT's owners keep the history through later traffic. The
paired HTTP proof derives plaintext delivery from matched epochs and framed
ciphertext delivery, including a final protected close.

For ML-DSA-65 and ML-DSA-87, a generated signing key always passes the key
check. Given a valid expanded key and a context of at most 255 bytes, the
signer returns the first accepted FIPS 204 twin candidate within 814 attempts
or reports exhaustion. The twin can continue beyond that bound.

## What remains open

The [composition theorem](docs/THEOREM.md) still requires the live driver
to establish the scheduling and transport premises on the same connection
and link the response to the application. The exact TLS step refinement
remains open. The dispatcher preserves policy within one `Ca`. Reuse of that
same instance throughout the driver loop rests on inspection. Progress is
tested. The [profile](docs/PROFILE.md#deviations-from-the-standards) covers a
single TLS suite and group, simulated challenge validation and no revocation.

**Review history.** The December 20–21 reviews returned “Does not conform”
for the revisions they examined. The December 23 checks closed the findings
on success observations (C3), dispatcher claims (C6) and evidence versioning.
They covered those findings only. See the [verdicts](docs/REVIEWS.md#cr-14-follow-up-23-december-2026)
and [change rulings](docs/WORKSTREAMS.md).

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

[Programme status](docs/STATUS.md) records the exact revisions behind the reviews,
the published gates and the current proof claims.

## Quick start

This repository's only code is the shared crate and its demonstrator. To run the whole
scenario, go to [rattle-cat](https://github.com/mikekelly/rattle-cat).

**For the CAT gate**, the launcher reads PROFILE revision 7 from a sibling
rattle-http checkout at the exact `rattle_http_shared` pin. For CAT `b16d102`,
use a separate clone beside rattle-cat and run

```sh
git -C rattle-http checkout --detach db9a61c1eaf11a0dce33649e9496be0790ca571a
```

See [the checkout instructions](docs/STATUS.md#the-profilemd-checkout-for-the-gate)
for older runs. Read the latest review and proof records on `main`.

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
| 6 | [docs/STATUS.md](docs/STATUS.md) | Gate results, merged revisions, review history, the PROFILE.md checkout and rulings CR-1–CR-14 |
| 7 | [docs/REVIEWS.md](docs/REVIEWS.md) | Independent reviews of this package and their dispositions, including the final reviews |
| 8 | [docs/WORKSTREAMS.md](docs/WORKSTREAMS.md) | Workstreams A, B, C, D1, D2, E and F: scope, milestones, exit criteria, waves and briefs. Change rulings are at the top. |
| 9 | [docs/CONVENTIONS.md](docs/CONVENTIONS.md) | Repositories, Bazel modules and the pin set, proved drivers, claims tables, planted bugs, build rules, Astra reviews, and the change procedure |
| 10 | [docs/MANIFEST.md](docs/MANIFEST.md) | Donors, pins, licences, and what may be copied where |
| 11 | [docs/DECISIONS.md](docs/DECISIONS.md) | The decisions taken on Wave 0's open questions |
| 12 | [docs/PROPOSALS.md](docs/PROPOSALS.md) | CR-13 decisions, evidence and remaining work |

The documents are the programme's working records, frozen under a change procedure
([docs/CONVENTIONS.md](docs/CONVENTIONS.md#changing-a-frozen-document)). For publication, file
paths and build-machine details were removed from them; no claim, ruling or result was changed.
The review run logs that the records name (`astra-…`) are not published.

The [HTTP/2 and HTTP/3 proposal](docs/HTTP-VERSIONS.md) outlines a phase 2
health exchange over HTTP/2 and a separate QUIC stream model for HTTP/3.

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

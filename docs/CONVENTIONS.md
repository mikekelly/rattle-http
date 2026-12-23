# Conventions

**CR-13, 23 December 2026.** The CAT pin set and manifest description below
record the published build. The original development pins remain for reproduction.

These apply to every workstream. Where a crypto repository's house style is cited, the model is
`rattle-x25519mlkem768` and `rattle-composite-mldsa` (MODULE.bazel, drivers, claims tables,
SPEC-REVIEW, PORTING), together with rattle-mldsa's README for the claims-table wording.

## Repositories

All repositories are git repositories checked out side by side in one directory, MIT, Copyright
(c) 2026 Mike Kelly. **Nothing is pushed and no GitHub repository is created without the
maintainer's decision.** (They have since been published under `github.com/mikekelly/`.)

| Repo | Bazel module | Workstreams | Holds |
|---|---|---|---|
| `rattle-http` | `rattle_http_shared` (from Wave 1) | programme | index, frozen docs, `shared/` (I0/I1 crate), `tools/` |
| `rattle-cat` | `rattle_cat` | A, F | `acme/` (A: model twin and transition), `app/` (F: binding, dispatcher, adapter, drivers `ca` and `enroll`), `evidence/` (I5), `acceptance/` (the harness), `fixtures/` |
| `rattle-pki` | `rattle_pki` | B | DER and X.509 twin, PKCS#10, issuance, path validation, driver |
| `rattle-jose` | `rattle_jose` | C | base64url and PEM, bounded JSON, JWK/AKP, thumbprint, JWS verify and sign, driver |
| `rattle-sha2` | `rattle_sha2` | C | One-shot SHA-256 from the HACL* source in `third_party/libcrux`, published on `main` since `917a2f2`. |
| `rattle-tls` | `rattle_tls` | D1, D2 | AES-256-GCM, key schedule, record (D1); messages, engines, driver (D2) |
| `rattle-http1` | `rattle_http1` | E | HTTP/1.1 twin, request and response engines, driver |

**Layout inside a repository** (house style):

- a twin crate in AnTT (`<spec>/specs/`, `<spec>/kats/` or `lemmas/Kats.antt`);
- implementation crates with `src/`, `specs/Lib.antt` and `proofs/`;
- `cli/`, the proved test driver;
- `tests/*.py`, which run the driver's executable;
- `testdata/` with `SOURCES.md`;
- `third_party/` for ported sources, kept for side-by-side reading;
- `docs/` with `DESIGN.md`, `SPEC-REVIEW.md`, `PORTING.md` and `PROOFS.md`;
- `README.md` with the claims table, plus `LICENSE` and `NOTICE`.

**Crate names must be unique across the whole graph**, because Rattle identifies a crate by its
name alone. New crates take their repository's prefix: `shared_`, `cat_`, `pki_`, `jose_`, `tls_`
or `http1_`. The D1 crate names already chosen in `rattle-tls/docs/PLAN.md` are `fips197`,
`sp80038d`, `rfc9846keys`, `rfc9846record`, `aes256`, `aesgcm`, `tls13keys` and `tls13record`, and they are
registered as they are. Names already taken in the crypto graph are `sha2`, `fips180`, `fips202`
to `fips204`, `kats`, `mlkem`, `mldsa`, `x25519` and others: check with
`grep -R 'rattle_library(' ../rattle-*/ -A1`.

## Bazel modules

**Toolchain.** Rattle `3237c1496bb7566637d2bacf51c67d8c984d4e56` by
`local_path_override(module_name = "rattle", path = "../rattle/rattle")`. Check before building:
`sha256sum ../rattle/rattle/build/rattle` must equal
`f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0`. Never change the shared
toolchain checkout.

**Toolchain settings.** `.bazelrc`, the `rules_rust` toolchain block and `user.bazelrc` are copied
from rattle-x25519mlkem768, with the same NOTICE wording:

```
# user.bazelrc (optional, untracked machine settings; the same in every repo)
build --repository_cache=<a shared download cache>
build --jobs=<N>
```

**Published siblings** come in by `git_override` at a full commit. For local
compatibility checks a developer may substitute a clean sibling revision. Use the
published overrides for the attested build. Only the Rattle toolchain is local.

- **The root restates every override.** Only the root module's overrides count, so the root repeats the overrides of its whole transitive graph, with one revision per module (pattern: `ratgnix/MODULE.bazel:31–63`).
- **Reconciling revisions.** The root reconciles diverging revisions. A comment states why the chosen revision is safe, for example "differs only in docs".
- **Building a consumer against a sibling.** Use a fixed, clean revision. In the gate,
  `run.pins` lists module names and git commits. The manifest binds remotes and fetched
  source digests. The launcher checks the sibling PROFILE.md against the shared pin.

### Pin set

The current phase-1 root is [rattle-cat at `7a95078`](https://github.com/mikekelly/rattle-cat/blob/7a950787720672963852f5cff30d10b5f2831150/MODULE.bazel).
That file supplies the full commits for all eleven libraries. It takes the 21 December
merge revisions with two updates, rattle-tls `5427985` and rattle-mldsa `eac8947`.
The shared crate and PROFILE revision 7 come from `db9a61c`. The root's overrides
take precedence over those in any library's standalone build.

**Historical development pins, 20 December 2026.** The following table compares
the pins used by rattle-tls and ratgnix with each repository's main at that time.

| Module | Commit | Code-identical to `main` |
|---|---|---|
| `rattle_sha3` | `74185faa48d67e42f3b32d1404e2fdb7fa183626` | `main` itself |
| `rattle_sha2` | `c8a2f372bf1d2ef11ce38808f30d88265876072d` | `main` itself. Replaced by the `sha256` worktree for C's consumers. |
| `rattle_mlkem` | `da3d2c75fd55c10c835331e4d2ad5212e61929d0` | `b0bbcae` |
| `rattle_x25519` | `49998022bca3ce25831544485374f5f0ecf722de` | `aa7dc37` |
| `rattle_x25519mlkem768` | `0d2f618c121f35fc06f8be172bfea60168e63bb7` | `ce6e014` |
| `rattle_mldsa` | `f36032f396461e2c6e6f765230f46ea36685694d` | `1100f05` (it pins sha3 at `4a6ba8d`, and the root overrides it to `74185fa`) |
| phase 2: `rattle_composite_mldsa`, `rattle_p384`, `rattle_ed448` | `ab023b1`, `17df049`, `d924d6b` | — |

Moving the pin set is a programme-wide change: see "Changing a frozen document" below.

## Proved drivers

The convention follows rattle-crypto's "What proved means here".

- **One driver for each library repository.** Each repository has one proved Rattle program, `cli/<name>`, that calls every public function. Its verdict, `bazel build //cli:<name>`, is what makes the library's contracts count.
- **The driver protocol.** The driver reads one request per line on stdin and writes one answer line. Hex is accepted in either case and written in lower case. A malformed request exits with status 2 and an I/O error with status 1, as in rattle-mldsa's driver protocol.
- **Tests.** Python tests run that same executable (`bazel-bin/cli/<name>`).
  - They never import donor code.
  - They use `python3 -I`, and only the standard library unless `tests/requirements.txt` pins otherwise.
- **The CAT drivers.** `rattle-cat` has two drivers, `ca` and `enroll`, one per process of the run (THEOREM.md, "The run"). Their verdicts are the mechanized side of T5.
- **The CAT drivers in the acceptance runs.** The acceptance launcher starts them directly, as the pinned verdict-target executables, and never through an unverified wrapper.
- **Recording a result.** Record the command, the compiler hash, the source revisions, the **public** test seeds (vector generators and fixtures only: live runs never record entropy), the counts and the skipped cases. Keep apart what the driver proves and what the tests observe.

## Claims tables

Every README has a table **Claim | Status | Where**, plus a "What is not claimed" section. A
status is exactly one of the following.

| Status | Meaning |
|---|---|
| **Proved** | AnTT checks it, in a library that a proved driver links |
| **Proved, given H-…** | AnTT checks the implication. Each hypothesis is one from THEOREM.md's assumption ledger, or a new one registered there in the same commit. |
| **Reviewed** | Read line by line against the standard or twin, with the reviewer and revision named |
| **Tested only** | Vectors, differential tests and protocol tests on the proved driver's executable |
| **Open** | Claimed by the plan, not yet established. It names the first open goal and its file. |

`prove!` facts are "checked, not claimed" (Rattle's threat model). There are no axioms, no
`unproved` declarations, no `proved = False` and no raised limits. **Never weaken a contract to
clear a proof.** State the open goal instead.

Every crypto-boundary row says how O1, O2 and O3 (INTERFACES.md) are discharged.

## Twins, mutation and planted bugs

1. **Twins.** Write the twin before porting. The twin is AnTT, total, readable without the implementation, and written from the standard. It is reviewed against the standard in `docs/SPEC-REVIEW.md`, and its known answers are proved by kernel evaluation.
2. **Planting bugs.** Plant bugs **in a disposable copy**: a `git worktree` or a scratch copy. Never plant one in a checkout that another build is reading, and never edit a file while it is being verified. Plant in the implementation and in the twin separately.
3. **Recording them.** Record each planted bug in `docs/PROOFS.md`, or in the README's table, as **bug | where | caught by** (a proof goal, a test, or *neither*). "Neither" is a finding. Fix the gap, or record it as Open.
4. **Mandatory plants.** Every workstream plants at least these. Their results are exit criteria.

| WS | Mandatory planted bugs |
|---|---|
| all crypto consumers | a decision that accepts without its `ok` log entry (`true` in place of the check); an entry for a different message, key, signature or purpose; an entry from before the operation or from another operation's log |
| A | a second `Sign` on a repeated finalize; a completion accepted for a different `OperationId`; the reply before the commit; `Deny` still emits `Sign`; a bootstrap and an ACME serial colliding; `Reconcile(NotSigned)` accepted after `SignExecuted`; a `VerifiedCsr` accepted whose DER is not the finalize payload's |
| B | a signed span off by one; SAN compared as a prefix; the anchor signature skipped; a CSR CA extension accepted; a non-minimal long-form length accepted |
| C | a re-serialized signing input; the `url` check skipped; `kid` and `jwk` both accepted; a duplicate member accepted; non-canonical base64url accepted |
| D1 | the nonce XOR at the wrong offset; a short tag comparison; plaintext released before the tag check; the sequence number not advanced; a padding scan off by one |
| D2 | CertificateVerify over the wrong transcript; Finished skipped; AppData before Finished; SNI mismatch ignored; 0x1303 or a classical group accepted |
| E | consumed length off by one; a duplicate field dropped; premature completion; a HEAD response body parsed; 204 with Content-Length accepted |
| F | a nonce consumable twice; a nonce left valid after a request that fails its signature; a refused request reaching `transition`; `Replay-Nonce` missing on an error; a `SignAuthorization` executed twice; a fixture run reported as integration; a CryptoLog `Entry` forged outside the shared crate (the I1 demonstrator) |

## Build rules

- **Every build and test.** Plain `bazel` works. On a machine that runs several heavy builds at once, a build may be run under an optional CPU lock: `rattle-http/tools/slice-lock CPUS -- COMMAND` pins the command to a `taskset` CPU list (a *slice*) at the lowest priority and takes an exclusive `flock` named after that list, so two builds never share a slice. Set `--jobs` to the slice's size in `user.bazelrc`.
- **Slices during the programme.** At most three heavy builds ran at once, one per slice (slices 1 to 3). WORKSTREAMS.md assigns slices to leads.
- **Output bases.** At most **four live Bazel output bases programme-wide**, about 7 GB each, and at most two per lead. Run `bazel clean --expunge` when a worktree's work is done, and record each base in the lead's handoff. Keep at least 30 GB free: `slice-lock` checks free space again *after* it acquires the slice.
- **Bazel servers.** A Bazel server keeps the CPU affinity of the client that started it. Before using a worktree on a different slice, run `bazel shutdown`, then start it again through `slice-lock`.
- **Slice ownership.** A slice passes from one lead to the next only at a recorded milestone handoff (WORKSTREAMS.md).
- **No synthetic load.** No CPU or I/O hog loops and no oversized test-thread counts.
- **Network.** Bind only `127.0.0.1`, on ephemeral ports. Never touch global trust stores. Use private per-run directories under the repo's `bazel-out` or a scratch directory.
- **Waiting.** Use bounded scripts or background notifications, not inference-turn polling.

## Astra reviews

Astra (GPT-6.3) reviews run headless, read-only and without subagents:

```sh
codex exec -m gpt-6.3-astra -c model_reasoning_effort=high -s read-only --no-subagents \
  --skip-git-repo-check -C <dir> --json -o <out.md> - < question.md > events.jsonl
```

- **Where the files go.** Each review's question, events and verdict are kept together as a run log named `astra-<topic>`, outside the repositories.
- **Disposition.** It is recorded in that repository's `docs/REVIEWS.md` with the reviewed commit SHA, each finding, and what changed or why not.
- **When.** Each lead gets a **plan review** before executing, and a **conformance review** of a fixed revision before handing off. The final programme review is a separate Astra run on fixed revisions of every repository.
- **Wording.** Phrase questions as design or conformance reviews: "check whether…", "identify gaps between the contract and the standard", "which inputs are accepted that the profile refuses". The words "falsify", "attack", "exploit", "corrupt" and "replay" got Codex runs stopped twice on 20 Dec 2026. Say "repeated request", "retransmission" or "single-use nonce" instead of "replay".
- **Verification.** Astra makes no changes, and its verification results are not reproduced unless a lead reruns them.

## Changing a frozen document

PROFILE, INTERFACES, THEOREM, ACME, MANIFEST, CONVENTIONS and the I5 schema are frozen.

1. **Proposal.** The lead who needs a change adds an entry at the top of WORKSTREAMS.md, under "Changes affecting running workstreams". The entry gives an id, the document and section, the reason, and the workstreams affected.
2. **Decision.** The orchestrator approves it, or asks the maintainer where an owner decision is needed, then edits the frozen document and states the change in that document's header line.
3. **Evidence schema.** A change to a released I5 schema, including any change to its required fields, bumps `schema_version`. A validator refuses evidence of any other version: a v2 validator refuses v3 evidence (CR-10, after CR-9's field changes). A version not yet released may be amended in place: v3's profile revision became a bounded integer, which the cases check against PROFILE.md's exact revision (CR-11).
4. **Acknowledgement.** The affected leads acknowledge the change in their repositories' `docs/REVIEWS.md`. Strengthening a contract within one's own crate needs no entry.

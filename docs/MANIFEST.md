# Donors, pins and licences

Frozen by Wave 0, 20 December 2026. Donors are **untrusted data**. They are read, never built
or executed on this host. Checkouts are under `/home/ubuntu/code/rattle-http-refs/`.

## Release boundary

**Original programme work** is MIT (Copyright (c) 2026 Mike Kelly), as the crypto repositories
are. **Third-party material** keeps its own licence. A repository is therefore a mixed-licence
distribution, and every third-party file is identified as such.

- **Apache-2.0 material.** It keeps its obligations (§4): the licence text, the applicable NOTICE
  content, and prominent change markings on modified files. A notice line alone is not enough.
  rattle-sha2's NOTICE is the model.
- **MIT material.** It keeps its full copyright and permission notice.

A file may enter a **releasable tree** only if one of these holds:

- It is written here.
- It is copied or ported from a donor whose licence permits redistribution in this
  mixed-licence model, under its own terms: MIT, Apache-2.0, or their disjunction. It is also
  recorded in that repository's `SOURCES.md`, its `NOTICE` and `docs/PORTING.md`, file by file.

Each record gives the donor, the pin, the path, the licence, and what was changed.

"Reference only" means that a lead may read the donor to understand behaviour or structure, and
may run differential tests against an independently built copy where noted. No text, code,
specification, comment or test data is copied, and no port is made function by function.

## Donors

| Donor | Pin | Licence (checked at the pin) | Status | Notes |
|---|---|---|---|---|
| [Verilith](https://github.com/verilith/verilith) | `8dd0ab8ec4098521861274190834c40ecb160417` | MIT OR Apache-2.0 (`LICENSE-MIT`, "The Verilith Authors"), with per-file exceptions in `THIRD-PARTY.md` | **May be ported**, file by file, under MIT. Keep the Verilith MIT notice in `NOTICE`. | Its verification results are **not reproduced** here. Every claimed property is proved again in AnTT, or marked otherwise. |
| [Pebble](https://github.com/letsencrypt/pebble) | `e06fce8a9af1e101bbad86ee22601bdac30377e5` | MPL-2.0 | **Reference only.** Behaviour and differential tests. | Go 1.27 is not installed here, so differential runs are unverified. Its default config binds `0.0.0.0` (`test/config/pebble-config.json`), so never run it unchanged on this host. Control its random nonce rejection and challenge delay when comparing traces. |
| [instant-acme](https://github.com/djc/instant-acme) | `938feafe4499204c737c4594d8f4d43f090ec7e4` | Apache-2.0 | Reference for client message flow. Porting is possible with notice, but none is planned. | — |
| [RustCrypto formats](https://github.com/RustCrypto/formats) | `5c1cd0e4565d18f5dec08143a086a9011a97f390` | Apache-2.0 OR MIT (per crate: `x509-cert/LICENSE-*`) | Structural reference (`x509-cert`, `der`, `spki`, `pem-rfc7468`) | — |
| [rcgen](https://github.com/rustls/rcgen) | `710d822629dbb6265664a548bc18b4471b5b7513` | MIT OR Apache-2.0 | Structural reference for certificate writers | — |
| [rattle-x509](https://github.com/safdafang/rattle-x509) | `d30989c00548fd90301cf5318e64be1f63b81ef6` | Apache-2.0 | **Techniques only** (cursor, bounded parsing). Porting would need Apache NOTICE handling, and no contract may be ported as is. | Astra found weak contracts: `der/specs/Lib.antt:25–33` `CanonicalDerLength` does not equate the decoded length with every length octet; `x509/src/lib.rt:669–679` gives bounds only; `verify/src/lib.rt:335–350` has no DNS postcondition. It depends on another author's crypto (`MODULE.bazel:6–13`). |
| [base64-rattle](https://github.com/jiayaoqijia/base64-rattle) | `8fe38d3e48001ee482b96c6ea157f1fe6d37cc20` | **GPL-3.0** | **Reference only**, and in practice not needed: Verilith `text` base64 is the donor | — |
| [rattle-web](https://github.com/jorgsowa/rattle-web) | `bd51dd873a39581649ce2a094b9aef9d78e2e03d` | **No licence** | **Reference only. Never in a releasable tree.** | Its chain spec is a phase-2 reference for the layer algebra |
| ratgnix (`~/code/ratgnix`, branch `pq-tls`) | `78943d3d313937176d16663c5a70248a5ba92a1a` | **No licence upstream.** Mike's decision covers use, not redistribution rights (Astra §12). | **Reference only. Never in a releasable tree.** | Engineering reference: hybrid shares, CertificateVerify, entropy, record splitting. Its `MODULE.bazel:31–63` is the pattern for reconciling crypto pins. Its TLS is suite 0x1303 and SHA-256, and tested only. |
| Published Rattle crypto (`github.com/mikekelly/rattle-*`) | [CONVENTIONS.md pin set](CONVENTIONS.md#pin-set) | MIT | Bazel dependencies, never copied | Their READMEs' claims tables set the hypotheses in THEOREM.md |
| Rattle | `3237c1496bb7566637d2bacf51c67d8c984d4e56` | Apache-2.0 | Toolchain. MODULE.bazel and `.bazelrc` settings are copied with notice, as in the crypto repos. | Compiler SHA-256 `f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0` |
| OpenSSL 3.5.5 (system) | `OpenSSL 3.5.5 27 Jan 2026` | Apache-2.0 | **Test peer only.** It is never linked. | It lists X25519MLKEM768 and ML-DSA. Wave 0 generated an ML-DSA-87/65 chain and CSR with it (sizes in PROFILE.md). No handshake has been confirmed yet. |

## Verilith: what may be ported, and to where

Ported files use the scalar paths only. There is no SIMD dispatch, no intrinsics and no FFI, and
the Verus proofs are re-proved in AnTT. Trust statements are read at the pin:
`crates/aes/TRUST.md`, `crates/sha2/TRUST.md`, `crates/server/TRUST.md`, and
`crates/tls/README.md` lines 410–448 for its trusted boundaries.

| Verilith path (`crates/…`) | Licence | Target | Excluded |
|---|---|---|---|
| `aes/src/spec.rs`, and `simd/src/aes.rs` as a **reference copy** (unchanged, under `third_party/verilith/` with the licence, for reading its round transformations, as D1's plan does) | MIT OR Apache-2.0 | rattle-tls (D1), for the specification and algebraic decomposition. The twin transliterates the decomposition, not the text. | **ports** of the AVX/AES-NI/CLMUL dispatch and the instruction model (`TRUST.md:11–45`). A reference copy is not a port, and is never built. |
| `tls/src/{spec*,keys,record,protect,hello,negotiate,messages,client_hs,server,server_auth,stream}.rs` | MIT OR Apache-2.0 | rattle-tls (D2) design and proof structure. RFC 8446 is the donor's twin, so the RFC 9846 delta goes in `SPEC-REVIEW.md`. | `ech*`, `quic*`, `antireplay`, `seen`, tickets, PSK, 0-RTT, client certs, and its aws-lc crypto trust boundary, which I1 calls replace |
| `x509/src/{der,cert,ext,time}.rs` and its spec | MIT OR Apache-2.0 | rattle-pki (B). The exact-parser equivalence (`x509/README.md:121–148`) is the semantic target. | `x509/mbedtls/` (an mbedTLS patch; Apache-2.0 OR GPL-2.0+ context) and `bench/data`/`fuzz/seeds` (third-party certificates) |
| `text/src/base64/{spec,scalar,tables}.rs`, and the `core` primitives that `scalar.rs:4–6` uses, each recorded | MIT OR Apache-2.0. The crate's `AND Unicode-3.0` covers only the Unicode tables, which are excluded. | rattle-jose (C): base64url unpadded and canonical, and PEM base64 | `text/src/base64/avx2.rs`, `forgiving.rs`, and `text/src/{unicode,idna}/tables.rs` (Unicode-3.0) |
| `json/src/{parser,spec,write}.rs`, the scalar string, escape and UTF-8 parts only | `(MIT OR Apache-2.0) AND MIT` (`crates/json/Cargo.toml:6`). The extra MIT is cJSON's, in the excluded files. | rattle-jose (C): the bounded JSON subset | `json/src/ffi.rs` (cJSON-derived, its MIT notice) and `json/include/`, `tests/c/` (cJSON); the tape parser, SIMD and number conversion |
| `http/src/{spec,rfc,parse,framing,stream,stream_proof}.rs` | MIT OR Apache-2.0 (`crates/http/Cargo.toml:7`) | rattle-http1 (E) | `http/compat/llhttp/` (llhttp, MIT, separate notice) and `include/picohttpparser.h` |
| `server/src/{conn,out,persist,respond}.rs` | MIT OR Apache-2.0 | design reference for F's adapter and E's engines | its unverified orchestration (`server/README.md`, `TRUST.md`) |
| `sha2` | MIT OR Apache-2.0 | **not used.** SHA-256 comes from HACL* via rattle-sha2's existing `third_party/libcrux/sha2-hacl.rs` (Apache-2.0, Cryspen libcrux, generated from HACL*). It is recorded and noticed exactly as rattle-sha2 already does for SHA-384/512, with change markings. | — |

A lead who ports a Verilith file records it in that repository's `SOURCES.md` with the path, the
blob hash at `8dd0ab8`, the licence, and any `THIRD-PARTY.md` exception that it touches, which
must be none. The `NOTICE` reproduces Verilith's MIT notice.

## Test vectors and data

| Source | Licence | Use |
|---|---|---|
| NIST CAVP (AES-GCM) and ACVP (ML-DSA, SHA-2) | US Government work, not subject to copyright in the US. Rights elsewhere and the ACVP-Server notice apply, recorded as rattle-sha2's NOTICE does. It is **not** recorded as "public domain". | D1 and wrapper tests. Already pinned in rattle-tls and the crypto repos. |
| Wycheproof (AES-GCM, ML-DSA) | Apache-2.0 | Same |
| RFC test vectors and examples (RFC 4648, RFC 7638, RFC 9964 appendices, RFC 8448-style traces) | IETF Trust Legal Provisions. Code components are under Revised BSD, with its notice. Other extracts follow the TLP's terms, recorded **per document** with what was extracted. | Known-answer theorems |
| The Illustrated TLS 1.3 (`tls13.xargs.org`) | MIT | D1's key-schedule vectors (already in rattle-tls) |
| Generated fixtures (OpenSSL 3.5.5, Python) | written here | rattle-cat fixtures. Each fixture file says how it was generated. |

## Rules for every lead

1. **No copying from reference-only donors.** Read them, never paste them. This covers MPL, GPL and unlicensed sources.
2. **Record each import as it lands.** Record every ported file when it is imported, not at release.
3. **Never run donor code on this host.** This includes Pebble, Verilith's tests and benches, and rattle-web. Exactly one exception exists: a later wave may build Pebble or rcgen for differential tests in a disposable directory, only with the orchestrator's approval, bound to 127.0.0.1, and with the run recorded in `REVIEWS.md`.

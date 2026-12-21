# Phase-1 profile

Frozen by Wave 0, 20 December 2026, **revision 7** (CR-10 in WORKSTREAMS.md, after the re-review: D-T9's injected loss corrected, an orderly close with the response missing; still 27 deviation identifiers). Revision 6 (CR-9 in WORKSTREAMS.md, after the final reviews: D-T9, D-H2 and D-H4 extended; D-A1's key authorization; the HTTPS adapter's limits as built and F's driver limits; still 27 deviation identifiers). Revision 5 applied CR-1 (deviations D-X3–D-X5, D-H4 and D-H5, D-H3 extended, the serial-length wording) and CR-2 (D-A6, the orders list in D-A2); CR-4 (the status line) and CR-7 (D-J1) followed it. Revision 4 applied W0-D2-1 (TLS deviations D-T1–D-T9 and deviation identifiers; per-operation `CryptoLog` limit). Revision 2 followed Astra's Wave 0 review (REVIEWS.md W0-R1) and changed CCS and SNI, the DNS rules, the size table, the deviations, the HTTP dispositions and PEM. Revision 3 followed its re-review (W0-R2) and covers reserved names, the bootstrap pin, serial length, the request-target limit and challenge responses. This is the one profile that every phase-1 run uses: the
TLS, ACME, JOSE, PKI and HTTP choices, and the size limits. A change goes through
[CONVENTIONS.md, "Changing a frozen document"](CONVENTIONS.md#changing-a-frozen-document).

Phase 1 is a **test subset**. Nothing here claims general conformance to TLS 1.3, ACME, JOSE,
X.509 or HTTP/1.1. Every deliberate deviation from a MUST is listed in
[Deviations](#deviations-from-the-standards). Input outside the profile is refused explicitly.
It is never accepted in part, and there is never a fallback to a classical algorithm.

## Specifications pinned

| Specification | Revision | Used for |
|---|---|---|
| [RFC 9846](https://www.rfc-editor.org/rfc/rfc9846.html) | RFC (obsoletes RFC 8446) | **Normative** for TLS 1.3. Donors model RFC 8446. Each TLS twin keeps the delta in its `docs/SPEC-REVIEW.md` (see [below](#rfc-9846-against-rfc-8446)). |
| [draft-ietf-tls-mldsa-06](https://datatracker.ietf.org/doc/draft-ietf-tls-mldsa/06/) | -06, 11 Sep 2026, intended status Informational, in the RFC Editor queue | ML-DSA SignatureSchemes in TLS 1.3. The implementation is marked experimental until the draft is published. That is a statement about project maturity, not the document's category. |
| [IANA TLS parameters](https://www.iana.org/assignments/tls-parameters/) | page "Last Updated 2026-11-05", read 2026-12-20 | `0x0905` mldsa65, `0x0906` mldsa87 (Recommended N, draft-ietf-tls-mldsa); `0x11EC` X25519MLKEM768 (Recommended Y, RFC 10024) |
| [RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.html) | RFC | X25519MLKEM768: client share 1,216 B (ML-KEM-768 encapsulation key 1,184 ‖ X25519 32), server share 1,120 B (ciphertext 1,088 ‖ X25519 32), shared secret 64 B (ML-KEM ‖ X25519). ML-KEM comes first throughout. |
| [RFC 8555](https://www.rfc-editor.org/rfc/rfc8555.html) | RFC | ACME |
| [RFC 9964](https://www.rfc-editor.org/rfc/rfc9964.html) | RFC | ML-DSA in JOSE: `alg` `ML-DSA-65`, `kty` `AKP`, thumbprint members `alg`, `kty`, `pub` |
| [RFC 9881](https://www.rfc-editor.org/rfc/rfc9881.html) | RFC | ML-DSA in X.509: OIDs 2.16.840.1.101.3.4.3.18 / .19, parameters absent, raw key in the BIT STRING, empty context, no HashML-DSA. Appendix A's `SIZE (2602)` for ML-DSA-87 keys is a typo for §4's 2,592. |
| [RFC 5280](https://www.rfc-editor.org/rfc/rfc5280.html), [RFC 2986](https://www.rfc-editor.org/rfc/rfc2986.html), [RFC 9525](https://www.rfc-editor.org/rfc/rfc9525.html) | RFCs | Certificates, PKCS#10 and service identity |
| RFC 7515, 7638, 4648 §5, 8259, 7468 | RFCs | JWS, JWK thumbprints, base64url, JSON and PEM. RFC 8555 is read with its verified errata, including EID 5983 (no blank line between certificates in a PEM chain). RFC 9881 is read with EID 8699 (the ML-DSA-87 key size is 2,592). |
| RFC 9110, RFC 9112 | RFCs | HTTP semantics and HTTP/1.1 |
| RFC 5869, RFC 6066 §3, RFC 7301 | RFCs | HKDF, SNI and ALPN |
| FIPS 197, SP 800-38D, FIPS 180-4, FIPS 202, FIPS 203, FIPS 204 | as published | AES, GCM, SHA-2, SHA-3, ML-KEM, ML-DSA |

A lead who finds a later revision of a draft or registry records it in `REVIEWS.md` and does not
switch to it silently.

### RFC 9846 against RFC 8446

RFC 9846 §1.2 lists these changes. The phase-1 consequence of each is in the right-hand
column. Each TLS twin cites the RFC 9846 section that it follows.

| RFC 9846 change | Phase 1 |
|---|---|
| KeyShare values must not be reused between connections | Every connection draws fresh key-share entropy (I3 `ClientEntropy` and `ServerEntropy`, consumed once by move) |
| Key update before the usage limits is now a MUST, and the limits' scope is clarified | The sender refuses to seal record 2^24 under one key (below AES-GCM's 2^24.5) and closes the connection, since phase 1 has no KeyUpdate. The receiver enforces no limit (§5.5: SHOULD NOT). |
| The number of KeyUpdates is limited | Phase 1 sends none. Receiving one is a [deviation](#deviations-from-the-standards). |
| Clients must ignore NewSessionTicket if they do not support resumption | The client discards NewSessionTicket, within D-T8's handshake-body cap. The server never sends one. |
| close_notify is back at level warning; on user_canceled, close_notify must still be sent and user_canceled should be ignored | Both peers send `close_notify` (warning) before closing their write side (§6.1) |
| New `general_error` alert | May be sent for internal failures that no other alert names |
| Corrected length bounds (CertificateRequest, ClientHello, NewSessionTicket extensions) | The parsers follow RFC 9846's bounds |
| Generic wording for KEM-based key exchange | X25519MLKEM768 is a KEM group: the client sends an encapsulation key and the server a ciphertext |
| The transcript hash and future specifications; no RSA-PSS requirement; "master" renamed "main" | The labels keep the strings in RFC 9846 §7.1. RSA is absent. |

## TLS 1.3 (both handshakes, and every connection in a run)

| Parameter | Client sends / accepts | Server selects / accepts |
|---|---|---|
| Version | `supported_versions` = [0x0304]. `legacy_version` 0x0303. | Requires 0x0304 in `supported_versions` and answers with it |
| Cipher suite | `cipher_suites` = [0x1302] (TLS_AES_256_GCM_SHA384) | Requires 0x1302 |
| Group | `supported_groups` = [0x11EC], `key_share` = [one 1,216-byte X25519MLKEM768 share] | Requires a 0x11EC share of exactly 1,216 bytes and answers with a 1,120-byte share. There is no HelloRetryRequest. |
| CertificateVerify | `signature_algorithms` = [0x0905] | Signs with mldsa65 (0x0905). Requires 0x0905 in the client's list. |
| Certificate signatures | `signature_algorithms_cert` = [0x0906] | Requires 0x0906 in `signature_algorithms_cert`, or in `signature_algorithms` if the former is absent (RFC 9846 §4.3.3). OpenSSL 3.5.5 never sends `signature_algorithms_cert` (`ssl/statem/extensions.c`), so with OpenSSL as client the fallback applies. Its `signature_algorithms` then must contain both 0x0905 and 0x0906. |
| ML-DSA context | FIPS 204 `ctx` is empty (draft-ietf-tls-mldsa-06 §3.2). The TLS context string of RFC 9846 §4.5.2 (CertificateVerify) is inside the signed message. | Same |
| ALPN | `application_layer_protocol_negotiation` = ["http/1.1"]. The client requires the server to select it. | Requires "http/1.1" in the offer and selects it. Otherwise it sends `no_application_protocol`. |
| SNI | `server_name` = one `host_name`, the expected DNS name | Requires one `host_name` equal to its configured name after `dns_name_from_wire` (`cat.test` or `example.test`). An absent SNI gets `missing_extension`, and an unacceptable name gets `unrecognized_name`. The server sends an **empty `server_name` in EncryptedExtensions**, since SNI decides acceptance (RFC 6066 §3). |
| Session ID | `legacy_session_id` empty, and no middlebox-compatibility mode | Echoes the client's `legacy_session_id` (0 to 32 bytes). If it is non-empty, the server sends one dummy `change_cipher_spec` record immediately after ServerHello (RFC 9846 Appendix E.4). OpenSSL clients send a 32-byte id. |
| PSK, resumption, 0-RTT, tickets | No `pre_shared_key`, `psk_key_exchange_modes` or `early_data`. NewSessionTicket is discarded. | Refuses a `pre_shared_key` or `early_data` offer (`illegal_parameter`) after §9.2's structural and presence checks (D-T4, D-T5). Never sends NewSessionTicket. |
| Client authentication | None. ACME authenticates accounts by JWS, not by TLS. | Never sends CertificateRequest |
| Server certificate list | Exactly two entries: [leaf, issuing intermediate]. Empty `certificate_request_context`. No per-entry extensions. | Sends exactly [leaf, intermediate] and never the root |
| Trust anchor | One root certificate per run, supplied before the first connection | n/a |
| Path profile | I2 `validate_server` ([PKI](#pki-profile)) | n/a |
| ChangeCipherSpec | Drops **every** unprotected CCS record of value 0x01 received after the first ClientHello and before the peer's Finished (RFC 9846 §5). Any other CCS value, or a protected CCS, is `unexpected_message`. Our client sends none. | Same. It sends the dummy CCS only in the case above. |
| KeyUpdate | Not sent. Receiving one is `unexpected_message` ([deviation](#deviations-from-the-standards)). Because of this, the sender closes with `close_notify` while at least one seal remains under the current key. D1 allows exactly 2^24 seals, sequence numbers 0 to 2^24 − 1, and D2 reserves the last one for `close_notify`. | Same |
| Closure | Sends `close_notify` (warning) before closing its write side, except in D-T9's cases. Records whether the peer's `close_notify` arrived before EOF. | Same |

**Records** (RFC 9846 §5):

- **Senders.**
  - At most 2^24 records are sealed per key, sequence 0 to 2^24 − 1. The last is reserved for `close_notify`.
  - Plaintext fragments are at most 2^14 bytes.
  - Senders add no padding. Ciphertext is at most 2^14 + 1 + 16 bytes.
  - Protected records have outer type 23 and `legacy_record_version` 0x0303, and use the 5-byte header as AAD.
  - Handshake and alert records are never empty.
  - A handshake message never spans a key change.
- **Receivers.**
  - `TLSCiphertext.length` greater than 2^14 + 256 is `record_overflow`, checked before decryption.
  - Padding is stripped after authentication. An all-zero inner plaintext is `unexpected_message`.
  - An inner plaintext longer than 2^14 + 1 is `record_overflow`.
  - A record that fails AEAD opening is `bad_record_mac`, and the connection is closed.
  - Sequence numbers start at 0 for each key and never wrap.
- **Fragmentation.** It is required in both directions from the first run. Records may split handshake messages, and one record may hold several messages. The server's flight from EncryptedExtensions to Finished is about 17.9 KB, so it is always at least two records ([sizes](#worst-case-sizes)).

**Key schedule**: HKDF-SHA-384 as RFC 9846 §7.

- PSK is 48 zero bytes.
- The (EC)DHE input is the 64-byte hybrid secret.
- Traffic keys are 32 bytes and IVs are 12. The record nonce is the IV XOR the 64-bit sequence number, left-padded.
- Finished is HMAC-SHA-384 under `finished_key` = HKDF-Expand-Label(handshake traffic secret, "finished", "", 48). The server's covers the transcript through its CertificateVerify, and the client's covers it through the server Finished (RFC 9846 §4.5.3).

## ACME profile

**Server**: `https://cat.test:PORT`, where PORT is the run's ephemeral port. Every URL that the
server advertises is absolute and includes the port. A JWS `url` must equal that byte string
exactly.

| Resource | Method | Phase 1 |
|---|---|---|
| `/directory` | GET | `newNonce`, `newAccount`, `newOrder`. No `revokeCert` or `keyChange`, and no `meta`. |
| `/acme/new-nonce` | HEAD → 200, GET → 204 | Empty body, a fresh `Replay-Nonce`, `Cache-Control: no-store` |
| `/acme/new-account` | POST (JWS with `jwk`) | Creates an account, `201` with `Location` = account URL (= the `kid`). `onlyReturnExisting` and `contact` are unsupported (`malformed`). `termsOfServiceAgreed` is accepted and ignored. A known key gets `200` and the existing account. |
| `/acme/new-order` | POST (`kid`) | Exactly one identifier `{"type":"dns","value":NAME}`. `notBefore` and `notAfter` are refused (`malformed`). A new order every time: newOrder is **not idempotent** ([ACME.md](ACME.md#neworder-is-not-idempotent)). |
| `/acme/authz/{id}` | POST-as-GET | One authorization per order, with one `http-01` challenge |
| `/acme/chall/{id}` | POST, payload `{}` | Starts validation through the replaceable test validation policy. This is simulated, as in Pebble's always-valid mode, and establishes **no domain control**. |
| `/acme/order/{id}` | POST-as-GET | Order object |
| `/acme/order/{id}/finalize` | POST `{"csr": b64url(DER)}` | Completes within one dispatch: policy, reservation, signing and commit, then the reply ([ACME.md](ACME.md)) |
| `/acme/cert/{id}` | POST-as-GET | `application/pem-certificate-chain`: the leaf, then the intermediate. Never the root. |

- Every POST response, success or error, carries exactly one fresh `Replay-Nonce`. So does `badNonce`.
- POST bodies must be `Content-Type: application/jose+json`.
- Errors are `application/problem+json` with `urn:ietf:params:acme:error:*` types.
- POST-as-GET means a payload of exactly zero bytes. A challenge response is any JSON object, with its members ignored (RFC 8555 §7.5.1). Our client sends `{}`. The two are told apart by their payloads.
- **Reserved names.** `cat.test` is reserved for bootstrap (H12). newOrder for it gets `400 rejectedIdentifier`, and phase 1 issues ACME certificates only for `example.test`.
- **The bootstrap channel.** It carries the root **and the `cat.test` leaf**. The client pins every CA connection to that exact leaf.

**Challenge.**

- The challenge type is `http-01` with a 32-byte random token, base64url-encoded in 43 characters.
- The key authorization is `token "." b64url(SHA-256(thumbprint input))`.
- The test validation policy receives the expected key authorization and returns `valid` or `invalid`.
- Phase 1 ships `AlwaysValid` and `AlwaysInvalid`. Neither makes a network fetch.

## JOSE profile

- **Serialization.** Flattened JSON. Exactly the members `protected`, `payload` and `signature`: no `header`, no `signatures`, no unencoded or detached payload.
- **Protected header.** Exactly `alg`, `nonce`, `url` and one of `jwk` or `kid`. `alg` must be `"ML-DSA-65"`. Any other member, such as `b64` or `crit`, is `malformed`.
  - `jwk` only on newAccount, and `kid` everywhere else. A JWS with both, or neither, is `malformed`.
- **Account key.** An AKP public JWK has exactly `kty:"AKP"`, `alg:"ML-DSA-65"` and `pub` (1,952 bytes, 2,603 base64url characters). `priv` or any other member is refused.
- **Signing input.** The signing input is the original encoded `protected` ‖ `"."` ‖ the original encoded `payload`, as received. It is never re-serialized.
- **Signature.** ML-DSA-65 with an empty FIPS 204 context. It is 3,309 bytes (4,412 base64url characters).
- **base64url.** Unpadded and canonical. Non-zero trailing bits and any character outside the alphabet, whitespace included, are refused.
- **JSON** (RFC 8259 subset).
  - UTF-8 without a BOM. Objects, arrays, strings, `true`, `false` and `null`. No numbers in any phase-1 message.
  - Depth at most 4, at most 16 members per object, and strings at most 16,384 bytes after unescaping.
  - Duplicate member names are refused, compared after unescaping. Typed decoders refuse unknown members.
- **Thumbprint** (RFC 9964 §6, RFC 7638). SHA-256 over the UTF-8 of `{"alg":"ML-DSA-65","kty":"AKP","pub":"<b64url>"}`, with no whitespace.
- **Ownership.** JOSE verifies an envelope against an expected URL and a resolved key. Nonces and account lookup belong to the CAT application (I4 and [INTERFACES.md](INTERFACES.md#i4-acme-model)).

## PKI profile

**Algorithms and keys.**

| Role | Key | Signs | Held by |
|---|---|---|---|
| Root | ML-DSA-87 | its own certificate, the intermediate | CA process |
| Intermediate | ML-DSA-87 | the `cat.test` bootstrap leaf, every enrolled leaf | CA process |
| `cat.test` leaf | ML-DSA-65 | TLS CertificateVerify for the CA's HTTPS server | CA process |
| Account | ML-DSA-65 | JWS | enrollment client |
| `example.test` leaf | ML-DSA-65 | the CSR, and TLS CertificateVerify for the second server | enrollment process. It never reaches the CA. |

**Key handling.**

- Every private key is a 32-byte FIPS 204 seed ξ (the RFC 9964 §4 and RFC 9881 seed form). It is generated fresh from system entropy for each run and role, and used through `sign_from_seed`.
- No key serves two roles in C's lifetime. This is enforced in stages (INTERFACES.md H11): C's own three keys at bootstrap, account keys at newAccount, and CSR keys at CSR acceptance, each against every key known at that point. The client also checks that its CSR key is not its account key (RFC 8555 §11.1).
- Live signing is hedged: `rnd` is 32 fresh bytes. Deterministic signing (`rnd` = 0) is for fixtures and vectors only.

**AlgorithmIdentifier.** `SEQUENCE { OID id-ml-dsa-65 | id-ml-dsa-87 }` with parameters
absent, 13 bytes. The certificate's inner `signature` and outer `signatureAlgorithm` must be
byte-identical.

**Certificates** (all X.509 v3):

| Field | Root | Intermediate | Leaf |
|---|---|---|---|
| Issuer / subject | `CN=rattle-cat test root <run-id>` (self) | root's subject / `CN=rattle-cat test intermediate <run-id>` | intermediate's subject / **empty** |
| Serial | 1 in the root's serial domain | from the root's domain | from the intermediate's domain, shared by bootstrap and enrolled leaves |
| Validity (UTCTime; dates from 2050 are refused) | [t0 − 60 s, t0 + 24 h] | inside the root's | [now − 60 s, min(now + 24 h, intermediate notAfter)] |
| basicConstraints | critical, cA TRUE, pathLen 1 | critical, cA TRUE, pathLen 0 | critical, cA FALSE |
| keyUsage | critical, keyCertSign, cRLSign | critical, keyCertSign, cRLSign | critical, digitalSignature |
| extKeyUsage | absent | absent | serverAuth (not critical) |
| subjectAltName | absent | absent | **critical** (empty subject), the order's dNSNames exactly |
| SKI / AKI | SKI | SKI, AKI(keyid) | AKI(keyid) |

- `<run-id>` is 16 lower-case hex characters.
- Serial numbers come from a counter for each issuer, starting at 1, as a minimal positive DER INTEGER of at most 8 content octets, counting any leading `00` (128 is `02 02 00 80`; every value up to 2^63 − 1 fits in 8).
- The issuer refuses to allocate past 2^63 − 1. Serials are unique within one issuer lifetime. No cross-restart claim is made.
- Leaf extensions come **only** from the approved profile. Nothing in a CSR is copied except its public key and its requested names, and those only after they match the order.

**DNS names** (the `DnsName` type of [INTERFACES.md §0](INTERFACES.md#0-shared-types-rattle_http_shared)):

- **Issuance.** Order identifiers and CSR SANs must already be canonical: lower-case ASCII LDH.
- **Labels.** 1 to 63 octets each, at least two of them. No label begins or ends with `-`.
- **Refused outright.** Labels beginning with `xn--` (A-labels are refused in phase 1), a last label that is all digits (this excludes IP literals), and wildcards.
- **Total length.** At most 253 octets, with no trailing dot.
- **Identity comparison.** It is case-insensitive per RFC 9525 §6. A presented SAN or SNI is ASCII-lowercased (`dns_name_from_wire`) before an exact comparison. Signed bytes are never rewritten.
- **No CN fallback.**

**CSR** (`verify_csr`): any departure is `badCSR`.

- Version 0. An empty subject.
- SPKI is id-ml-dsa-65 with a 1,952-byte key.
- Exactly one attribute, `extensionRequest`, holding exactly one extension: `subjectAltName` with dNSName entries. The set must equal the order's identifiers, without duplicates.
- Requesting any other extension, including basicConstraints or keyUsage, is `badCSR`.
- `signatureAlgorithm` is id-ml-dsa-65. The signature is 3,309 bytes over the **original** DER of `CertificationRequestInfo`.
- Exact DER: every byte consumed, minimal lengths, no indefinite lengths.
- The CSR key must not equal any account key that the server knows, of any account, any issuer key, or the `cat.test` TLS key (RFC 8555 §11.1, H11).

**Path validation** (`validate_server`).

- **Chain shape.** The anchor is the run's root, as a subject Name and an ML-DSA-87 key. The chain is exactly [leaf, intermediate].
- **Issuer links.** The intermediate's issuer must be byte-equal to the anchor subject, and its signature must verify with the anchor key. The leaf's issuer must be byte-equal to the intermediate's subject, and its signature must verify with the intermediate key. Each signature is over the original TBS DER.
- **Validity.** Both validity windows must contain `now`, inclusive.
- **Algorithms and extensions.** Every algorithm identifier is as above. The CA bits are as in the table. The leaf's EKU must contain serverAuth. Any unknown critical extension is refused.
- **Identity.** The expected DnsName must be among the leaf's SAN dNSNames. There is no wildcard and no CN.
- **Result.** A `ValidatedPeer` (I2), never a Boolean.

**PEM** (RFC 7468 strict form; RFC 8555 §9.1 with erratum 5983):

- **Generated.** `-----BEGIN CERTIFICATE-----` LF, then base64 lines of 64 characters, with the last one 1 to 64 characters. Then `-----END CERTIFICATE-----` LF.
- **The chain.** The leaf, then the intermediate, adjacent, with no blank line and no other text.
- **Received by our client.** Exactly that form. CRLF and other RFC 7468 lax forms are refused, a declared deviation for parsing.
- **Fixtures.** They cover a full-width final line, CRLF (refused) and two adjacent messages.

## HTTP/1.1 profile

- **One request per connection, one outstanding request.** The server answers with `Connection: close` and closes after the response. The client sends `Connection: close`.
  - A run therefore makes many TLS connections. The phase-1 requirement is two independently authenticated **server identities**, with every connection under the TLS profile.
- **Requests.**
  - The method is GET, HEAD or POST. Any other valid token is `501`.
  - Origin-form target only. Raw path and query bytes are preserved.
  - Exactly one `Host`, equal to the configured authority, such as `cat.test:PORT`.
- **Framing.** Either no body or one decimal `Content-Length`. `Transfer-Encoding`, `Expect`, `Upgrade`, trailers and obs-fold are refused: invalid input is `400`, and valid HTTP outside the profile is `501`. They are told apart.
- **Responses.** A status line and fields, with `Content-Length` on every response that has a body.
  - HEAD responses and `204` have no body. A `204` has no `Content-Length`.
  - The client parses a response knowing its request's method (RFC 9112 §6.3).
- **Fields.** Repeated fields are kept in order. Connection-specific fields are kept apart from end-to-end ones.
- **EOF.** The response is complete when its `Content-Length` is satisfied. EOF earlier than that is `Truncated` and is never a completed message.
- **Dispositions.** Every one of these happens before any dispatch. E's twin fixes the order in which they are checked.
  - Repeated or comma-listed `Content-Length`, `Content-Length` with `Transfer-Encoding`, whitespace before a field colon, obs-fold, or an invalid field: `400`.
  - Request-target over 2,048 bytes: `414`. Head over the limit: `431`. Body over the limit: `413`.
  - A valid but unsupported method, `Transfer-Encoding`, `Expect` or `Upgrade`, or absolute-form: `501`.
  - The 400/501 split is exact except where D-H5 says otherwise. Neither status ever accepts or dispatches.
  - Every error response has `Connection: close` and a bounded fixed body.
- **Origin responses.**
  - Origins have a clock, so every response carries `Date` (RFC 9110 §6.6.1).
  - A `405` carries `Allow`.
  - HEAD responses may carry the GET representation's `Content-Length` and never a body.
  - 1xx and `204` never carry `Content-Length`. 304 is never sent.
- **The client.**
  - It refuses 1xx interim responses, a declared deviation.
  - It refuses a body-bearing response without `Content-Length`, never reading it as close-delimited.

## Size limits

Each limit applies to the current message. Bytes of a following message never count against
it. Every limit is tested on both sides of the boundary.

The table separates three things:

- the **limit**, the accepted-input maximum;
- the **generated maximum**, the largest our own encoders can produce under this profile, which owners derive from their frozen encoders and prove where stated;
- a **measured example**.

Exceeding a limit is always an explicit refusal with the stated disposition, never a
truncation.

| Item | Limit (accepted) | Generated maximum | Measured example | On exceeding | Owner |
|---|---|---|---|---|---|
| TLSPlaintext fragment | 2^14 = 16,384 B | 16,384 | — | `record_overflow` | D1 |
| TLSCiphertext received | 2^14 + 256 = 16,640 B | 16,401 | — | `record_overflow`, before decryption | D1 |
| Seals per traffic key | 2^24 (sequence 0 to 2^24 − 1) | < 100 per connection | — | `KeyLimit`, so close | D1, D2 |
| Handshake message body | 32,772 B (D-T8) | 16,398 (Certificate: 4 + 16,394) | 14,473 | `decode_error` / `record_overflow` | D2 |
| `certificate_list` | 32,768 B | 16,394 (2 × (3 + 8,192 + 2)) | 14,469 | `decode_error` | D2 |
| Handshake reassembly storage | 32,776 B (one message and its header) | — | — | `unexpected_message` | D2 |
| TLS pending output (per connection) | 49,920 B (3 full records) | — | — | the engine stops accepting `AppSend` | D2 |
| Certificate DER (each) | 8,192 B | ≤ 8,192, a proved `prepare_*` postcondition | 7,551 intermediate, 6,908 leaf | `IssueError` / `bad_certificate` | B |
| CSR DER | 8,192 B | 5,617 (253-octet name, critical SAN) | 5,358 | `badCSR` | B |
| JWS protected header (decoded) | 4,096 B (5,462 base64url characters) | ~2,800 (`jwk` form) | — | `malformed` | C |
| JWS payload (decoded) | 12,288 B (16,384 base64url characters, the JSON string limit) | ~7,500 (finalize, 5,617-byte CSR) | — | `malformed` | C |
| JWS signature | exactly 3,309 B (4,412 characters) | 3,309 | — | `malformed` | C |
| JWS flattened JSON | 32,768 B | ~26,600 at the decoded limits; ~14,800 for a real finalize | — | `413` | C, F |
| JSON | depth 4; 16 members per object; 16 items per array; 64 nodes in total; strings 16,384 B | — | — | `malformed` | C |
| HTTP request-target | 2,048 B | < 120 | — | `414` | E |
| HTTP request line / status line | 2,100 B (method, target, version) / 512 B | < 300 / < 48 (the 431's, CR-4) | — | `400` / client `Fail` | E |
| HTTP field line | 4,096 B | < 300 | — | `431` | E |
| HTTP field count | 32 | < 12 | — | `431` | E |
| HTTP head | 8,192 B | < 1,000 | — | `431` / client `Fail` | E |
| HTTP body (either direction) | 65,536 B | 32,768 (request); 22,298 (PEM chain) | — | `413` / client `Fail` | E, F |
| HTTP output queue (per connection) | 73,728 B | ~23,300 | — | refuse the response with `500` | E |
| HTTPS adapter (per connection; as built, CR-9) | network bytes held for TLS: 34,314 B (`NET_IN_MAX`: two whole records, 2 × (5 + 2^14 + 256) = 33,290, and 1,024 slack); application data admitted to the HTTP engine: 98,304 B (`ADMIT_MAX`: E's head 8,192 and body 65,536, one record 16,384 and 8,192 slack); E's output per `AppSend`: 16,384 B (`SEND_CHUNK`), into D2's 49,920-byte queue, whose largest `AppSend` on an empty queue is 49,808 B under its running, connected, protected-write and seal-budget premises; witness copies: the sent stream and the request copy at most 73,728 B each (E's `OUTPUT_MAX`), the admitted stream at most `ADMIT_MAX`. These bounds are proved (rattle-cat `app/https`). | — | — | the connection breaks (`AdmitFull` past `ADMIT_MAX`); TLS's reported consumption is applied only if it is at most what was presented | F |
| PEM chain received (client) | 22,528 B | 22,298 | — | `Fail` | F |
| URL (advertised or JWS `url`) | 256 B | < 100 | — | `malformed` | F |
| Replay-Nonce | exactly 22 base64url characters | 22 | — | `malformed` | F |
| Outstanding / recently-invalidated nonces | 1,024 / 4,096 | < 20 | — | oldest evicted | F |
| Accounts / orders / outstanding operations (per CA) | 64 / 256 / 16 | 1 / 1–2 / 1 | — | `500 serverInternal`, recorded | A, F |
| `CryptoLog` entries (per operation) | 256 (`LOG_LIMIT`) | < 200 | — | wrappers fail closed | F |
| Retained transitions and HTTP records (evidence) | 256 each | < 40 | — | the run fails (`aborted`) | F |
| Evidence file | 1 MiB | < 64 KiB | — | the run fails | F |

**F's drivers (CR-9; Tested only).** These are the drivers' own limits, in Rust-dialect code
without functional contracts.

- At most 16,384 bytes per socket read.
- One connection at a time per server, the rest held in the listen backlog.
- A 60 s timeout per connection, and a 300 s deadline for the origin-plus-health loop. A timeout
  closes the connection without `close_notify` (D-T9).
- At most 200 ACME client steps.
- One request per connection, with `Connection: close`.

### Worst-case sizes

The figures below come from the encodings, together with a chain that OpenSSL 3.5.5 generated
on 20 Dec 2026 under nice and taskset. That chain was a mixed ML-DSA-87/65 chain with this
profile's extensions, `CN=rattle-cat test intermediate` plus 16 hex characters, and SAN
`example.test`. It is a **conservative example, not the frozen profile**: OpenSSL used 20-octet
serials where the profile allows at most 8 octets, and SKIs follow OpenSSL's defaults.

| Object | Computed lower bound (key + signature + fixed DER) | Measured |
|---|---|---|
| ML-DSA-65 SPKI | 4 + 13 + (4 + 1 + 1,952) = 1,974 | — |
| ML-DSA-87 SPKI | 4 + 13 + (4 + 1 + 2,592) = 2,614 | — |
| ML-DSA-87 signature BIT STRING | 4 + 1 + 4,627 = 4,632 | — |
| Root certificate | > 7,259 | 7,543 |
| Intermediate certificate | > 7,259 | 7,551 |
| Leaf certificate (65 key, 87 signature) | > 6,619 | 6,908 |
| Leaf CSR (65 key, 65 signature) | > 5,301 | 5,358 |

- **Certificate message (measured).** The list is 14,469 bytes, the body 14,473 and the message
  with its header 14,477. Add CertificateVerify (3,317), EncryptedExtensions (about 25, with the
  empty SNI) and Finished (52), for a flight of **about 17,870 bytes**. That is more than one
  16,384-byte record, so fragmentation is mandatory.
- **Certificate message at the DER caps.** The list is 16,394 bytes and the message 16,402.
- **The other handshake messages.** ServerHello is about 1,210 bytes, with the 1,120-byte share
  and up to 32 bytes of session id. ClientHello is about 1,450 bytes from our client. OpenSSL's
  ClientHello is larger and under 4 KiB.
- **The JWS bodies.** A finalize body is about 14,800 bytes and a newAccount body about 8,300.
- **The PEM chain.** At the DER caps it is 2 × (10,924 + 171 + 54) = **22,298 bytes**.
- **Headroom.** Every limit is above its generated maximum. Headroom is deliberately small
  where the generated maximum is exactly derived: the DER caps, the JWS signature, the nonce
  and the PEM chain.

## Deviations from the standards

Each one is declared in the evidence's `run.profile.deviations` record and in the claims tables.

1. **TLS** (identifiers D-T1–D-T9, as recorded in the evidence; RFC 9846 sections).

   | ID | Deviation |
   |---|---|
   | D-T1 | No HelloRetryRequest, so no cookie support. The server refuses a ClientHello without an acceptable share (`handshake_failure`; an absent `key_share` is `missing_extension` under §9.2, which is not a deviation). The client refuses a first HelloRetryRequest outright (`unexpected_message`) without §4.2.4's processing. |
   | D-T2 | No KeyUpdate. Receiving one is `unexpected_message`, which also replaces §4.7.3's handling of an invalid `request_update`. |
   | D-T3 | One suite, one group and one scheme for each use, against §9.1's mandatory-to-implement list. |
   | D-T4 | An otherwise valid PSK offer is refused (`illegal_parameter`), against §4.3.11's SHOULD to perform a non-PSK handshake when possible. The refusal applies after §9.2's structural and presence checks. |
   | D-T5 | An otherwise valid `early_data` offer is refused (`illegal_parameter`), against §4.3.10's MUST to take one of its three behaviours. |
   | D-T6 | A ClientHello whose effective certificate-signature list lacks 0x0906 is refused (`handshake_failure`), against §4.5.1.2's SHOULD to send a fallback chain. |
   | D-T7 | No client authentication: a main-handshake CertificateRequest is refused (`unexpected_message`), against the required Certificate response (empty when no suitable certificate exists). |
   | D-T8 | The 32,772-byte handshake body cap can refuse an otherwise valid message; for NewSessionTicket it limits §4.7.1's mandatory silent discard. No tickets: the client discards NewSessionTicket, which §4.7.1 requires of a client without resumption support; the server never sends one. |
   | D-T9 | A fatal error found while earlier output is still outstanding (or after `close_notify` is queued, or when only the seal reserved for `close_notify` is left) closes the connection without an alert, also where RFC 9846 requires one (e.g. §4.7.2's `unexpected_message` for an unsolicited post-handshake CertificateRequest). **Unclean ends (CR-9, CR-10).** Separately from that fatal-alert case, a driver timeout (60 s per connection, or the origin-plus-health deadline) or a broken adapter (`Broken`) closes the socket with neither an alert nor our `close_notify`, against §6.1 ("Each party MUST send a close_notify alert before closing its write side of the connection, unless it has already sent some error alert"). **The injected loss is an orderly close (CR-10).** After A's commit, `ca` drops the finalize response (`response_delivery`): `close_without_response` never offers E's response to TLS, so no response bytes are written. The CA, the TLS server, then sends its own `close_notify` (`AppClose`). The client reads it without having received a response, ends the exchange and sends its own `close_notify`. So the connection closes in order, with the response missing. The evidence records the server's ending as `injected_loss` and the client's as `orderly`, with `close_notify` sent and received both true on each side. Every exchange other than the unclean ends must end with `close_notify`, and F's evidence distinguishes these ends. |

2. **ACME.**
   - **D-A1 Challenges.** The `http-01` challenge is **simulated**: no provisioning, and no validation by HTTP GET on port 80 (RFC 8555 §8.3). No domain control is established. The dispatcher computes the key authorization and passes it to the validation policy, which decides without it (`AlwaysValid`, `AlwaysInvalid`). At the final pins it was computed but not passed (final composition review, finding 15); F passes it in CR-9.
   - **D-A2 Missing POST-as-GET support.** The directory and newNonce do not accept POST-as-GET, against §6.3. They answer `405` with `Allow`. (The account `orders` list is implemented: DECISIONS.md 1, CR-2.)
   - **D-A3 Algorithms.** ES256 is not supported, against §6.2's mandatory-to-implement requirement.
   - **D-A4 Omitted operations.** No `revokeCert`, `keyChange`, `onlyReturnExisting`, `contact` or account deactivation.
   - **D-A5 Orders.** One identifier per order, and only already-canonical lower-case DNS identifiers. Unknown members of newOrder and finalize payloads are refused.
   - **D-A6 Lifetimes.** `valid` authorizations and `processing` or `valid` orders never expire within a run, although they advertise `expires` (RFC 8555 §7.1.6 lets a valid authorization expire). Their `expires` is informational.
3. **X.509.**
   - **D-X1 Name comparison.** Names are compared byte for byte, not under RFC 5280 §7.1's rules.
   - **D-X2 Path validation.** Only the exact two-certificate profile, with no revocation checking (a private, ephemeral PKI) and no extension outside the profile's exact sets.
   - **D-X3 Validity encoding.** Validity times only as UTCTime, from 1970-01-01 to 2049-12-31 (POSIX seconds). GeneralizedTime, which RFC 5280 §4.1.2.5 requires from 2050, and UTCTime years 1950–1969 are refused.
   - **D-X4 Subject attribute values.** CN values only as UTF8String of printable ASCII, at most 64 octets; RFC 5280's DirectoryString also allows PrintableString and other characters.
   - **D-X5 Extension encodings.** Key identifiers (SKI, AKI keyIdentifier) of exactly 20 octets, a basicConstraints pathLenConstraint below 128, and a keyUsage of one octet. Certificates that B or a conforming OpenSSL configuration generates are unaffected by D-X3–D-X5.
4. **HTTP.**
   - **D-H1 Request forms.** Origin-form only. Absolute-form, which RFC 9112 §3.2.2 requires servers to accept, gets `501`.
   - **D-H2 Framing.** No chunked coding (mandatory for HTTP/1.1 recipients) and no persistence, `Expect`, `Upgrade`, trailers or pipelining. One request per connection. A request carrying `Upgrade` gets `501`, where RFC 9110 §7.8 lets a server ignore the field (CR-9).
   - **D-H3 Client.** It refuses 1xx responses and close-delimited bodies, obs-fold in responses (RFC 9112 §5.2 asks a user agent to replace it with SP), and any status line other than `HTTP/1.1` (RFC 9112 §2.3 asks a recipient to process a higher 1.x minor version as 1.1).
   - **D-H4 Server strictness.** Empty lines before a request line are not skipped (RFC 9112 §2.2 SHOULD); any version other than `HTTP/1.1` gets `501` rather than §15.6.6's `505`, which is outside I3's status set. The request line is limited to 2,100 octets (`400` beyond), below RFC 9112 §3's RECOMMENDED support for request lines of at least 8,000 octets (CR-9; rattle-http1 `docs/SPEC-REVIEW.md`).
   - **D-H5 400 versus 501.** Exact for origin-form, asterisk-form (OPTIONS only), the Transfer-Encoding coding order (`chunked` last and once → `501`, else `400`) and the token lists. Coarser than RFC 3986/9110 for the inner grammar of absolute- and authority-form targets (some invalid ones get `501`, not `400`) and for parameterised transfer codings and expectations (`400`, not `501`). Nothing is accepted or dispatched either way.
5. **PEM (D-P1).** Our client accepts only the strict LF form above.
6. **JOSE (D-J1, CR-7).** Closed member sets: the flattened envelope exactly `protected`/`payload`/`signature`, the protected header exactly `alg`/`nonce`/`url` and one of `jwk`/`kid`, the AKP `jwk` exactly `kty`/`alg`/`pub`; any other member is refused (ACME.md rows 7–8), against RFC 7515 §4 and §7.2.1–7.2.2 and RFC 7517 §4, which require a recipient to ignore unrecognised members.

## Deferred to phase 2

- **Protocols:** HTTP/2 (HPACK, ALPN `h2`), HTTP/3, QUIC and QPACK, and the forwarding proxy.
- **CAT application:** the general HTTP layer algebra (nested routers, response hook stacks, regrouping).
- **TLS:** HRR, PSK, tickets, resumption, 0-RTT, KeyUpdate, mTLS, ECH, more suites and groups, pure ML-KEM groups, and composite-ML-DSA TLS (draft-ietf-tls-composite-mldsa-00, which has TBD code points).
- **PKI:** composite ML-DSA issuance (RFC 10073, `rattle-composite-mldsa`), general path building, alternate chains and broad extension support.
- **ACME:** revocation, key rollover, renewal and ARI, EAB, real DNS or HTTP validation, and ES256 compatibility runs. Compatibility testing stays separate from PQ-required runs.
- **Engineering:** performance work, constant-time claims and persistence across restarts.

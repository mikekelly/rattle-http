# Phase-1 profile

Frozen by Wave 0, 20 December 2026. This is the one profile that every phase-1 run uses: the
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
| [draft-ietf-tls-mldsa-06](https://datatracker.ietf.org/doc/draft-ietf-tls-mldsa/06/) | -06, 11 Sep 2026, in the RFC Editor queue | ML-DSA SignatureSchemes in TLS 1.3. Experimental until published. |
| [IANA TLS parameters](https://www.iana.org/assignments/tls-parameters/) | page "Last Updated 2026-11-05", read 2026-12-20 | `0x0905` mldsa65, `0x0906` mldsa87 (Recommended N, draft-ietf-tls-mldsa); `0x11EC` X25519MLKEM768 (Recommended Y, RFC 10024) |
| [RFC 10024](https://www.rfc-editor.org/rfc/rfc10024.html) | RFC | X25519MLKEM768: client share 1,216 B (ML-KEM-768 encapsulation key 1,184 ‖ X25519 32), server share 1,120 B (ciphertext 1,088 ‖ X25519 32), shared secret 64 B (ML-KEM ‖ X25519). ML-KEM comes first throughout. |
| [RFC 8555](https://www.rfc-editor.org/rfc/rfc8555.html) | RFC | ACME |
| [RFC 9964](https://www.rfc-editor.org/rfc/rfc9964.html) | RFC | ML-DSA in JOSE: `alg` `ML-DSA-65`, `kty` `AKP`, thumbprint members `alg`, `kty`, `pub` |
| [RFC 9881](https://www.rfc-editor.org/rfc/rfc9881.html) | RFC | ML-DSA in X.509: OIDs 2.16.840.1.101.3.4.3.18 / .19, parameters absent, raw key in the BIT STRING, empty context, no HashML-DSA. Appendix A's `SIZE (2602)` for ML-DSA-87 keys is a typo for §4's 2,592. |
| [RFC 5280](https://www.rfc-editor.org/rfc/rfc5280.html), [RFC 2986](https://www.rfc-editor.org/rfc/rfc2986.html), [RFC 9525](https://www.rfc-editor.org/rfc/rfc9525.html) | RFCs | Certificates, PKCS#10 and service identity |
| RFC 7515, 7638, 4648 §5, 8259, 7468 | RFCs | JWS, JWK thumbprints, base64url, JSON and PEM |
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
| KeyShare values must not be reused between connections | Every connection draws fresh key-share entropy (I3 `HandshakeEntropy`, consumed once) |
| Key update before the usage limits is now a MUST, and the limits' scope is clarified | The sender refuses to seal record 2^24 under one key (below AES-GCM's 2^24.5) and closes the connection, since phase 1 has no KeyUpdate. The receiver enforces no limit (§5.5: SHOULD NOT). |
| The number of KeyUpdates is limited | Phase 1 sends none. Receiving one is a [deviation](#deviations-from-the-standards). |
| Clients must ignore NewSessionTicket if they do not support resumption | The client discards NewSessionTicket. The server never sends one. |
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
| Certificate signatures | `signature_algorithms_cert` = [0x0906] | Requires 0x0906 in `signature_algorithms_cert`, or in `signature_algorithms` if the former is absent (RFC 9846 §4.3.3). With our client it is always present. |
| ML-DSA context | FIPS 204 `ctx` is empty (draft-ietf-tls-mldsa-06 §3.2). The TLS context string of RFC 9846 §4.5.3 is inside the signed message. | Same |
| ALPN | `application_layer_protocol_negotiation` = ["http/1.1"]. The client requires the server to select it. | Requires "http/1.1" in the offer and selects it. Otherwise it sends `no_application_protocol`. |
| SNI | `server_name` = one `host_name`, the expected DNS name | Requires one `host_name` equal to its configured name (`cat.test` or `example.test`). Otherwise it sends `unrecognized_name`. It sends no SNI acknowledgement. |
| Session ID | `legacy_session_id` empty, and no middlebox-compatibility mode | Echoes the client's `legacy_session_id` (0 to 32 bytes) |
| PSK, resumption, 0-RTT, tickets | No `pre_shared_key`, `psk_key_exchange_modes` or `early_data`. NewSessionTicket is discarded. | Refuses a `pre_shared_key` or `early_data` offer (`illegal_parameter`). Never sends NewSessionTicket. |
| Client authentication | None. ACME authenticates accounts by JWS, not by TLS. | Never sends CertificateRequest |
| Server certificate list | Exactly two entries: [leaf, issuing intermediate]. Empty `certificate_request_context`. No per-entry extensions. | Sends exactly [leaf, intermediate] and never the root |
| Trust anchor | One root certificate per run, supplied before the first connection | n/a |
| Path profile | I2 `validate_server` ([PKI](#pki-profile)) | n/a |
| ChangeCipherSpec | Drops one unprotected CCS record of value 0x01 received after its ClientHello and before the peer's Finished (RFC 9846 §5). Any other CCS is `unexpected_message`. | Same, after the first ClientHello. Neither peer sends CCS. |
| KeyUpdate | Not sent. Receiving one is `unexpected_message` ([deviation](#deviations-from-the-standards)). | Same |
| Closure | Sends `close_notify` (warning) before closing its write side. Records whether the peer's `close_notify` arrived before EOF. | Same |

**Records** (RFC 9846 §5):

- **Senders.**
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
- Finished is HMAC-SHA-384.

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
- POST-as-GET means a payload of exactly zero bytes. A challenge acknowledgement is exactly `{}`, and the two are told apart.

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
- All five public keys must be pairwise distinct. The run checks this at bootstrap, and I2 `verify_csr` enforces it for the CSR key.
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
- Serial numbers come from a counter for each issuer, starting at 1, as a minimal positive DER INTEGER of at most 9 octets.
- The issuer refuses to allocate past 2^63 − 1. Serials are unique within one issuer lifetime. No cross-restart claim is made.
- Leaf extensions come **only** from the approved profile. Nothing in a CSR is copied except its public key and its requested names, and those only after they match the order.

**DNS names** (the `DnsName` type of [INTERFACES.md §0](INTERFACES.md#0-shared-types-rattle_http_shared)):

- ASCII LDH only, already lower case.
- 1 to 63 octets per label and at least two labels. At most 253 octets in total, with no trailing dot.
- No wildcard, no IDN processing and no IP addresses.
- Comparison is byte equality. Upper-case input is refused, not folded. There is no CN fallback.

**CSR** (`verify_csr`): any departure is `badCSR`.

- Version 0. An empty subject.
- SPKI is id-ml-dsa-65 with a 1,952-byte key.
- Exactly one attribute, `extensionRequest`, holding exactly one extension: `subjectAltName` with dNSName entries. The set must equal the order's identifiers, without duplicates.
- Requesting any other extension, including basicConstraints or keyUsage, is `badCSR`.
- `signatureAlgorithm` is id-ml-dsa-65. The signature is 3,309 bytes over the **original** DER of `CertificationRequestInfo`.
- Exact DER: every byte consumed, minimal lengths, no indefinite lengths.
- The CSR key must not equal any account key that the server knows, of any account, or any issuer key (RFC 8555 §11.1).

**Path validation** (`validate_server`).

- **Chain shape.** The anchor is the run's root, as a subject Name and an ML-DSA-87 key. The chain is exactly [leaf, intermediate].
- **Issuer links.** The intermediate's issuer must be byte-equal to the anchor subject, and its signature must verify with the anchor key. The leaf's issuer must be byte-equal to the intermediate's subject, and its signature must verify with the intermediate key. Each signature is over the original TBS DER.
- **Validity.** Both validity windows must contain `now`, inclusive.
- **Algorithms and extensions.** Every algorithm identifier is as above. The CA bits are as in the table. The leaf's EKU must contain serverAuth. Any unknown critical extension is refused.
- **Identity.** The expected DnsName must be among the leaf's SAN dNSNames. There is no wildcard and no CN.
- **Result.** A `ValidatedPeer` (I2), never a Boolean.

**PEM** (RFC 7468 strict):

- `-----BEGIN CERTIFICATE-----`, then 64-character base64 lines (the last one shorter), then `-----END CERTIFICATE-----`.
- LF line endings, a final LF, and no other text.
- The chain is the leaf, then the intermediate.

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

## Size limits

Each limit applies to the current message. Bytes of a following message never count against
it. Every limit is tested on both sides of the boundary.

| Item | Limit | Worst case in phase 1 | Owner |
|---|---|---|---|
| TLSPlaintext fragment | 2^14 = 16,384 B | 16,384 | D1 |
| TLSCiphertext (received) | 2^14 + 256 = 16,640 B | ours: 16,401 | D1 |
| Records sealed per traffic key | < 2^24, then close | < 100 per connection | D1 |
| Handshake message body | 32,772 B (Certificate: 1 + 3 + 32,768) | 14,469 (Certificate) | D2 |
| `certificate_list` | 32,768 B | 14,469 | D2 |
| Certificate DER (each) | 8,192 B | 7,551 intermediate, 6,908 leaf, ~7,160 with a 253-octet name | B |
| CSR DER | 8,192 B | 5,358, ~5,600 with a 253-octet name | B |
| JWS protected header (decoded) | 4,096 B | ~2,800 (`jwk` form) | C |
| JWS payload (decoded) | 16,384 B | ~7,480 (finalize, worst-case CSR) | C |
| JWS signature | exactly 3,309 B decoded | 3,309 | C |
| JWS flattened JSON | 32,768 B | ~14,400 (finalize) | C |
| HTTP request line | 2,048 B | < 300 | E |
| HTTP field line | 4,096 B | < 300 | E |
| HTTP field count | 32 | < 10 | E |
| HTTP head (request or response) | 8,192 B | < 1,000 | E |
| HTTP body (request or response) | 65,536 B | ~22,300 (worst-case PEM chain) | E, F |
| HTTP output queue (per connection) | 73,728 B (head + body) | ~23,300 | E |
| URL (advertised or JWS `url`) | 256 B | < 100 | F |
| Replay-Nonce | exactly 22 base64url characters (16 random bytes) | 22 | F |
| Outstanding nonces | 1,024 (oldest evicted, then `badNonce`) | < 20 | F |
| Evidence file | 1 MiB | < 64 KiB | F |

### Worst-case sizes

These are computed from the encodings and measured on a mixed chain that OpenSSL 3.5.5
generated under exactly this profile (20 Dec 2026, under nice and taskset). The names were
`CN=rattle-cat test intermediate` plus 16 hex characters, the leaf held SAN `example.test`, and
every serial was a 20-octet positive INTEGER.

| Object | Computed lower bound (key + signature + fixed DER) | Measured |
|---|---|---|
| ML-DSA-65 SPKI | 4 + 13 + (4 + 1 + 1,952) = 1,974 | — |
| ML-DSA-87 SPKI | 4 + 13 + (4 + 1 + 2,592) = 2,614 | — |
| ML-DSA-87 signature BIT STRING | 4 + 1 + 4,627 = 4,632 | — |
| Root cert (87 key, 87 signature) | > 7,259 | 7,543 |
| Intermediate cert (87 key, 87 signature) | > 7,259 | 7,551 |
| Leaf cert (65 key, 87 signature) | > 6,619 | 6,908 |
| Leaf CSR (65 key, 65 signature) | > 5,301 | 5,358 |

- **Server Certificate message.** 4 + 1 + 3 + (3 + 6,908 + 2) + (3 + 7,551 + 2) = 14,477. Add CertificateVerify 4 + 2 + 2 + 3,309 = 3,317, EncryptedExtensions about 21 and Finished 4 + 48 = 52, for a flight of **about 17,867 bytes**. That is more than one 16,384-byte record, so fragmentation is mandatory.
- **ServerHello.** About 1,210 bytes, with the 1,120-byte share. **ClientHello**: about 1,450 bytes.
- **Finalize JWS.** CSR 5,600 → 7,467 base64url characters, payload JSON ~7,480 → 9,974 characters. The `kid` protected header is ~300 → 400 characters, and the signature is 4,412 characters. That gives a body of **about 14,800 bytes**.
- **newAccount JWS.** The protected header with `jwk` is ~2,800 → 3,734 characters, so the body is **about 8,300 bytes**.
- **PEM chain.** Two certificates of up to 8,192 DER bytes become at most 2 × (10,924 + 171 + 54) = **22,298 bytes**.

Each limit leaves at least a factor of two over the worst case, except the per-certificate DER
limit. That limit is 8% over a worst-case intermediate, and it is deliberately tight. A
generated certificate that would exceed a limit is an issuance error, never a truncation.

## Deviations from the standards

Each one is declared in the evidence's `profile` record and in the claims tables.

1. **TLS.**
   - No HelloRetryRequest. A ClientHello without an acceptable share fails with `handshake_failure` where RFC 9846 would send HRR.
   - No KeyUpdate. Receiving one is `unexpected_message`, against RFC 9846 §4.7.3.
   - Only one suite, one group and one scheme for each use, against the §9.1 mandatory-to-implement list.
2. **ACME.**
   - The directory and newNonce do not accept POST-as-GET, against RFC 8555 §6.3. They answer `405` with `Allow`.
   - ES256 is not supported, against §6.2's mandatory-to-implement requirement.
   - No `revokeCert`, `keyChange`, `onlyReturnExisting`, `contact` or account deactivation.
   - One identifier per order.
3. **X.509.** Names are compared byte for byte, not under RFC 5280 §7.1's comparison rules. Both sides are generated by the same profile.
4. **HTTP.** No persistence, chunking, `Expect`, trailers or pipelining. One request per connection.

## Deferred to phase 2

- **Protocols:** HTTP/2 (HPACK, ALPN `h2`), HTTP/3, QUIC and QPACK, and the forwarding proxy.
- **CAT application:** the general HTTP layer algebra (nested routers, response hook stacks, regrouping).
- **TLS:** HRR, PSK, tickets, resumption, 0-RTT, KeyUpdate, mTLS, ECH, more suites and groups, pure ML-KEM groups, and composite-ML-DSA TLS (draft-ietf-tls-composite-mldsa-00, which has TBD code points).
- **PKI:** composite ML-DSA issuance (RFC 10073, `rattle-composite-mldsa`), general path building, alternate chains and broad extension support.
- **ACME:** revocation, key rollover, renewal and ARI, EAB, real DNS or HTTP validation, and ES256 compatibility runs. Compatibility testing stays separate from PQ-required runs.
- **Engineering:** performance work, constant-time claims and persistence across restarts.

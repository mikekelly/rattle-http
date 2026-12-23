# HTTP/2 and HTTP/3 for Rattle CAT

**Phase 2 proposal, 23 December 2026.** Both protocols remain
[deferred](PROFILE.md#deferred-to-phase-2). The steps below describe future work.
The [interfaces](INTERFACES.md), proof claims and acceptance gates stay unchanged.

**Start with HTTP/2 over TLS for one fresh `GET /health`.** Leave issuance on
HTTP/1.1. This exercises the enrolled certificate and both HTTP roles without
changing CA state. In parallel, model HTTP/3 against a QUIC stream contract.
A working HTTP/3 connection needs a separate transport project.

## What carries over

At [the recorded revisions](STATUS.md#provider-proofs-on-23-december), TLS completion
is proved under step contracts. HTTP/1.1 exchange agreement assumes read and
write invariants, successful encodings and prefix delivery. Connecting those
histories to actual connections remains open. Reuse the proof method and PKI
checks. HTTP/2 can use the existing ordered TLS byte stream once ALPN selects
`h2`. Each new framing and transport needs its own agreement proof.

[CAT dispatch](https://github.com/mikekelly/rattle-cat/blob/99b114483035a9befa37219cd295e7624d93c6e8/app/dispatch/src/lib.rt#L38)
uses HTTP/1.1 types. Define a small application model for both directions first.
Preserve method, HTTPS authority including port, raw path and query, status,
ordered end-to-end fields and exact body bytes. Prove that each supported wire
exchange projects to that model. Keep the mandatory `Host` and
`Connection: close` rules in the HTTP/1.1 adapter.

For the new versions require the configured `:authority`, reject a conflicting
`host`, validate unique required pseudo-fields before ordinary fields, and
reject uppercase names and connection-specific fields. Check any declared
content length against the body where applicable. Keep the HEAD exception.
Bound compressed bytes, decoded fields and aggregate buffered bytes separately.
See [HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110.html#section-6),
[HTTP/2 §8](https://www.rfc-editor.org/rfc/rfc9113.html#section-8) and
[HTTP/3 §4](https://www.rfc-editor.org/rfc/rfc9114.html#section-4) with the
[correction to the path grammar](https://www.rfc-editor.org/errata/eid7014).

## HTTP/2 over TCP

1. **Prove one exchange in memory.** Write independent AnTT models for the
   [prefaces, SETTINGS and frames](https://www.rfc-editor.org/rfc/rfc9113.html#section-3.4).
   Start with stream 1, no push and static indices or unindexed literals in
   [HPACK](https://www.rfc-editor.org/rfc/rfc7541.html#section-6).
   Prove that every partition of a valid exchange yields one dispatch and
   one matching final 200 response with the exact health body. Wait for both
   END_STREAM and the complete HEADERS/CONTINUATION block. A premature EOF
   or reset cannot complete the message.
2. **Handle peer state.** Before interoperability, cover Huffman decoding,
   integer limits, indexing, eviction and table size changes. The
   [initial table limit](https://www.rfc-editor.org/rfc/rfc9113.html#section-6.5.2)
   is 4,096 bytes. Advertising zero still leaves in-flight blocks before the
   SETTINGS acknowledgment. Decode even discarded blocks to preserve
   [connection-wide state](https://www.rfc-editor.org/rfc/rfc9113.html#section-4.3).
   Distinguish stream errors from connection errors.
3. **Account for credit.** Charge DATA including padding to both windows.
   The [65,536-byte body limit](PROFILE.md#size-limits) exceeds each
   [default window](https://www.rfc-editor.org/rfc/rfc9113.html#section-6.9.2)
   by one byte. Grant credit as bounded storage permits, before waiting for
   completion. Prove the sender respects both windows. Exercise the last byte
   with each window exhausted independently.
4. **Bind the exchange to TLS.** The [acceptance matrix](https://github.com/mikekelly/rattle-tls/blob/0d2f9d09ba5c476b54324fcb0685ec69680bab20/tls/accept/src/lib.rt#L50)
   fixes `http/1.1`. Add a separate [`h2` profile](https://www.rfc-editor.org/rfc/rfc9113.html#section-3.2)
   across offer, selection, transcript, completion facts and adapter routing.
   Require the same connection's enrolled peer, negotiated protocol and ordered
   application bytes. Fail on mismatch. Keep the existing HTTP/1.1 health
   check in I3 intact.

## HTTP/3 over QUIC

1. **State the assumption.** Require authenticated [`h3` negotiation](https://www.rfc-editor.org/rfc/rfc9114.html#section-3.2),
   unique stream IDs, ordered bytes within each stream, arbitrary interleaving,
   flow credit, clean directional FIN, reset and connection close.
   [QUIC §§2–4](https://www.rfc-editor.org/rfc/rfc9000.html#section-2)
   supply the transport model. Prove the same health claim conditionally on
   client-initiated bidirectional stream 0. Require complete frames and clean end
   of input in each direction for its message.
2. **Bound compression and control.** Prove [frame lengths](https://www.rfc-editor.org/rfc/rfc9114.html#section-7.1)
   with QUIC variable-length integers. Use [QPACK](https://www.rfc-editor.org/rfc/rfc9204.html#section-4)
   with zero dynamic capacity and zero blocked streams. Share HPACK prefix
   integers and Huffman coding only. Allow [at least three unidirectional streams per peer](https://www.rfc-editor.org/rfc/rfc9114.html#section-6.2)
   even when QPACK streams go unused. Require one control stream per side
   starting with SETTINGS. Its closure fails the connection.
3. **Discharge the transport assumption separately.** QUIC over UDP carries
   [TLS 1.3](https://www.rfc-editor.org/rfc/rfc9846.html) handshake bytes in
   [CRYPTO frames](https://www.rfc-editor.org/rfc/rfc9001.html#section-4)
   and supplies packet and header protection itself. Account for transport
   parameters, key epochs, stream reassembly and [loss recovery and congestion control](https://www.rfc-editor.org/rfc/rfc9002.html).
   QUIC v1 [Initial packets](https://www.rfc-editor.org/rfc/rfc9001.html#section-5)
   need AES-128-GCM and HKDF-SHA-256 even with CAT's AES-256/SHA-384 suite.
   Budget for address validation. After 1,200 bytes received, a server can
   send [at most 3,600 bytes before validation](https://www.rfc-editor.org/rfc/rfc9000.html#section-8.1)
   absent more input. CAT's [measured certificate list](PROFILE.md#size-limits)
   alone is 14,469 bytes. Defer 0-RTT.

## Before moving ACME

Interleave two requests. Prove at most one dispatch and one final delivery per
(connection, stream), with no cross-stream body or response substitution.
Check server GOAWAY at the boundary. It rules out processing for request IDs
[`> last` in HTTP/2](https://www.rfc-editor.org/rfc/rfc9113.html#section-6.8)
and [`>= first rejected` in HTTP/3](https://www.rfc-editor.org/rfc/rfc9114.html#section-5.2).
An interrupted reply can follow a committed CA action. Serialize CA
transitions and compare all three [CAT scenarios](STATUS.md#latest-recorded-gate)
at equal application histories. Preserve [lost-reply rules](ACME.md). Stop on
lost newOrder. After a lost committed finalize, poll and retrieve identical DER
with unchanged issuance counters. Never repeat finalize to recover the reply.

Use [the programme's evidence categories](CONVENTIONS.md#claims-tables).
Check the proofs through linked Rattle drivers. Record independent peer tests,
socket observations and progress separately.

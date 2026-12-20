# Orchestrator decisions on Wave 0's open questions (20 Dec 2026)

Answers to the architect's list in the W0-3 report. Items marked "owner" await Mike; until he
answers, the default stated here applies.

1. **ACME subset.** Implement both: the account's `orders` URL (RFC 8555 §7.1.2 makes the field
   required; a list of this account's order URLs, ownership-checked) and authorization/challenge
   polling by POST-as-GET (part of the ordinary client flow). Neither is an omission.
2. **Mixed licences.** Approved, as in the published crypto repositories: original work under
   MIT; imported third-party files keep their own MIT/Apache-2.0 terms, recorded per file in
   MANIFEST.md and NOTICE, with Apache-2.0 §4 obligations met (licence copy, notices, change
   statements).
3. **Phase-1 deviations from standards MUSTs** (no HRR/cookie, no KeyUpdate, one
   suite/group/scheme; no ES256; no POST-as-GET on directory/newNonce; simulated http-01;
   origin-form only; no chunked; client refuses 1xx; strict PEM receipt). Accepted as the
   plan's declared *test subset* ("call the initial implementation a test subset … do not claim
   full ACME or TLS conformance"), provided each is listed in PROFILE.md's deviation registry and
   in every README's claims. **Confirmed by Mike, 20 Dec 2026:** accepted as the declared phase-1 test subset.
4. **Publishing** anything (including SHA-256 into rattle-sha2 `main`): owner. Stays local, on a
   branch/worktree.
5. **ratgnix / rattle-web:** unchanged — read for ideas only; no derived code in releasable trees.
6. **Pebble differential (Go 1.27):** owner. Default: do not install Go on the shared host;
   Pebble stays a source-level behavioural reference, and the differential gap is recorded as
   open in the evidence.
7. **Third heavy stream:** approved. B (PKI) starts building in Wave 1 on slice 24-31 (Astra:
   the first offline mixed chain is a critical checkpoint). Wave 1 = A/F (8-15), D (16-23),
   B (24-31); 0-7 stay free for CI. Max three heavy builds, four live output bases.
8. **Architect's choices** confirmed: a policy denial makes the order invalid permanently; the CA
   and the enrollment client are two separate proved processes, with the cross-process step a
   reviewed paper argument (named in THEOREM.md).

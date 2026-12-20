# Specification review

The twins in `rattle_http_shared/specs/`, read against their sources. Each row cites the
source text and the twin's definition.

## `specs/Dns.antt` against INTERFACES.md §0 (`specs.dns.Canonical`)

| §0 | Twin | Agrees |
|---|---|---|
| b is lower-case ASCII letters, digits, `-` and `.` | `labels` splits at `.` (46); each label's octets satisfy `is_ldh`: 97–122, 48–57 or 45. So every octet is one of these or `.` | yes |
| labels are 1 to 63 octets | `label_ok`: `leb 1 (length l) && leb (length l) 63` | yes |
| labels do not begin or end with `-` | `not (is_at l 0 45)`, `not (is_at l (length l - 1) 45)` (the index is only read when the length is at least 1) | yes |
| no label begins with `xn--` | `not (is_at l 0 120 && is_at l 1 110 && is_at l 2 45 && is_at l 3 45)` | yes |
| at least two labels | `leb 2 (length (labels b))` | yes |
| the last label is not all digits | `not (all is_digit (last_label (labels b)))`, the last label being non-empty by `label_ok` | yes |
| the total is at most 253 octets | `leb (length b) 253` | yes |
| no trailing dot | a trailing dot gives an empty last label, refused by length ≥ 1 | yes |
| no `*` | 42 is not `is_ldh` | yes |
| `dns_name_from_wire` lowers A–Z first (RFC 9525 §6) | `lower`: 65–90 ↦ +32, all else unchanged; `lowered` maps it | yes |

**Evidence.** 21 known answers proved by evaluation (`specs/Kats.antt`), both length boundaries
included; `tests/dns.py` compares the proved implementation with an independent Python reading of
§0 on 24 known and 2000 random names; plants d3t/d4t (the twin alone changed) are refused by the
known answers.

**Reviewers.** The author (F's implementer), 20 December 2026, at `406fc52`; and Astra's F-I1-GATE
conformance review of `edd4e79` (`/home/ubuntu/code/rattle/logs/astra-shared-review/verdict.md`,
§5: "Conforms exactly").

## `specs/Msg.antt` against INTERFACES.md I1's table

| I1 | Twin | Agrees |
|---|---|---|
| Jws: ASCII(protected) ‖ `.` ‖ ASCII(payload), as received (RFC 7515 §5.2) | `jws p q = p ++ (46 ∷ q)` | yes |
| CsrSelf: the original DER of CertificationRequestInfo | `csr_self cri = cri` | yes |
| CertIssue: the original DER of TBSCertificate | `tbs t = t` | yes |
| TlsServerCv: 0x20 × 64 ‖ "TLS 1.3, server CertificateVerify" ‖ 0x00 ‖ TH (RFC 9846 §4.5.2) | `tls_cv th = replicate 64 32 ++ (tls_cv_label ++ (0 ∷ th))`, the label's 33 octets written out | yes |

Known answers: a JWS concatenation, a CRI and a TBS prefix as given, the label's text, and the
whole 146-octet TlsServerCv input for TH = 0x30..0x5f (`specs/Kats.antt`). Reviewers as above
(Astra §3).

"""Genuine ML-DSA-65 verifications through the I1 demonstrator: published vectors, a real
sign-then-verify through the wrappers, and changed signatures.

    python3 -I tests/vectors.py [bazel-bin/cli/demo]

Each verification is `accept` in an operation of its own, so the driver also reports the log's
length after it: 1 when the call was made, and 0 when the key or signature has a length that
`Public65` or `Sig65` can't hold (answered `invalid` with no call).

The wrappers verify with an empty context (INTERFACES.md I1). So:
- a vector with an empty context is expected as published;
- a vector with a non-empty context is expected `invalid` through the wrapper, whatever its
  published result: FIPS 204 binds the context into M' (Algorithm 3), and a signature made for
  one context must not verify for another. For the published valid ones this checks that the
  wrapper passes an empty context and not the caller's bytes; they are counted apart.

Sources (testdata/SOURCES.md): Wycheproof's mldsa_65_verify_test.json; NIST ACVP's ML-DSA-65
pure sigVer group (tgId 3), and its two pure sigGen groups (tgIds 3 and 15, the signatures with
their public keys, from the internal projection), each as rattle-mldsa pins them.
"""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import driver  # noqa: E402
from driver import require  # noqa: E402


def wycheproof():
    """(pk, msg, sig, expected, context_was_empty, published_valid) for each test."""
    with open(driver.vector_file("wycheproof/mldsa_65_verify_test.json")) as f:
        data = json.load(f)
    cases = []
    for group in data["testGroups"]:
        pk = bytes.fromhex(group["publicKey"])
        for t in group["tests"]:
            ctx = bytes.fromhex(t.get("ctx", ""))
            published = t["result"] == "valid"
            require(t["result"] in ("valid", "invalid"), f"wycheproof {t['tcId']}: result {t['result']}")
            expected = published and not ctx
            cases.append((f"wycheproof {t['tcId']}", pk, bytes.fromhex(t["msg"]), bytes.fromhex(t["sig"]),
                          expected, not ctx, published))
    return cases


def acvp_sigver():
    with open(driver.vector_file("acvp/ML-DSA-sigVer-FIPS204-prompt.json")) as f:
        prompt = json.load(f)
    with open(driver.vector_file("acvp/ML-DSA-sigVer-FIPS204-expectedResults.json")) as f:
        results = json.load(f)
    passed = {(g["tgId"], t["tcId"]): t["testPassed"] for g in results["testGroups"] for t in g["tests"]}
    cases = []
    for group in prompt["testGroups"]:
        if (group["parameterSet"], group["signatureInterface"], group.get("preHash")) != ("ML-DSA-65", "external", "pure"):
            continue
        for t in group["tests"]:
            ctx = bytes.fromhex(t["context"])
            published = passed[(group["tgId"], t["tcId"])]
            cases.append((f"acvp sigVer {group['tgId']}/{t['tcId']}", bytes.fromhex(t["pk"]), bytes.fromhex(t["message"]),
                          bytes.fromhex(t["signature"]), published and not ctx, not ctx, published))
    return cases


def acvp_siggen():
    with open(driver.vector_file("acvp/ML-DSA-sigGen-FIPS204-internalProjection.json")) as f:
        data = json.load(f)
    cases = []
    for group in data["testGroups"]:
        if (group["parameterSet"], group["signatureInterface"], group.get("preHash")) != ("ML-DSA-65", "external", "pure"):
            continue
        for t in group["tests"]:
            ctx = bytes.fromhex(t["context"])
            cases.append((f"acvp sigGen {group['tgId']}/{t['tcId']}", bytes.fromhex(t["pk"]), bytes.fromhex(t["message"]),
                          bytes.fromhex(t["signature"]), not ctx, not ctx, True))
    return cases


def main():
    binary = sys.argv[1] if len(sys.argv) > 1 else driver.DEFAULT_BINARY
    cases = wycheproof() + acvp_sigver() + acvp_siggen()
    lines = [driver.verify(pk, msg, sig) for (_, pk, msg, sig, _, _, _) in cases]
    # A changed signature: every published valid signature with an empty context, with its
    # first byte changed.
    changed = [(name, pk, msg, bytes([sig[0] ^ 1]) + sig[1:]) for (name, pk, msg, sig, expected, _, _) in cases if expected]
    lines += [driver.verify(pk, msg, sig) for (_, pk, msg, sig) in changed]
    out = driver.answers(binary, lines)
    counts = {"valid": 0, "invalid": 0, "context-bound": 0, "changed": 0, "no-call": 0}
    # Mismatches per source, so that a run shows what each source observed: (expected valid
    # answered invalid, expected invalid answered valid, other).
    sources = {}
    def note(source, want, answer):
        tally = sources.setdefault(source, [0, 0, 0, 0])
        tally[0] += 1
        if answer == want:
            return
        if want.startswith("valid") and answer.startswith("invalid"):
            tally[1] += 1
        elif want.startswith("invalid") and answer.startswith("valid"):
            tally[2] += 1
        else:
            tally[3] += 1
    for (name, pk, msg, sig, expected, empty, published), answer in zip(cases, out):
        called = len(pk) == driver.PK and len(sig) == driver.SIG
        want = f"{'valid' if expected else 'invalid'} {1 if called else 0}"
        note(name.rsplit(" ", 1)[0] + (" accept" if expected else " reject"), want, answer)
        if not called:
            counts["no-call"] += 1
        elif published and not empty:
            counts["context-bound"] += 1
        counts["valid" if expected else "invalid"] += 1
    for (name, _, _, _), answer in zip(changed, out[len(cases):]):
        note(name.rsplit(" ", 1)[0] + " changed", "invalid 1", answer)
        counts["changed"] += 1
    bad = {k: v for k, v in sources.items() if v[1] or v[2] or v[3]}
    if bad:
        lines_out = [f"{k}: {v[0]} checks, {v[1]} valid answered invalid, {v[2]} invalid answered valid, {v[3]} other"
                     for k, v in sorted(bad.items())]
        raise SystemExit("FAIL: " + "; ".join(lines_out))
    require(counts["valid"] > 0 and counts["invalid"] > 0, "both outcomes must occur")

    # Sign then verify through the wrappers, in one operation: KeyGen, Sign, Verify (valid),
    # Verify of the signature with its first byte changed (invalid): four entries. Then the
    # signature verifies again in an operation of its own, and the fixture entropy is
    # reproducible.
    messages = [b"", b"cri", bytes(range(256)) * 3]
    names = [b"demo-1", b"demo-2", b""]
    requests = [driver.signverify(name, msg) for name in names for msg in messages]
    out = driver.answers(binary, requests + requests[:1])
    require(out[0] == out[-1], "FixtureEntropy with one name must give the same key and signature")
    rechecks = []
    keys = set()
    for request, answer in zip(requests, out):
        fields = answer.split(" ")
        require(len(fields) == 5, f"{request[:40]}: answered {answer[:80]!r}")
        pk, sig, ok, changed_ok, length = fields
        require((len(pk), len(sig)) == (2 * driver.PK, 2 * driver.SIG), f"{request[:40]}: lengths")
        require((ok, changed_ok, length) == ("valid", "invalid", "4"), f"{request[:40]}: answered {ok} {changed_ok} {length}")
        keys.add(pk)
        msg = bytes.fromhex(request.split(" ")[2]) if request.split(" ")[2] != "-" else b""
        rechecks.append(driver.verify(bytes.fromhex(pk), msg, bytes.fromhex(sig)))
        rechecks.append(driver.verify(bytes.fromhex(pk), msg + b"x", bytes.fromhex(sig)))
    require(len(keys) == len(names), "one key per fixture name")
    out = driver.answers(binary, rechecks)
    for i, answer in enumerate(out):
        want = "valid 1" if i % 2 == 0 else "invalid 1"
        require(answer == want, f"recheck {i}: answered {answer!r}, expected {want!r}")
    print(f"PASS: {len(cases)} vectors ({counts['valid']} valid, {counts['invalid']} invalid, of which "
          f"{counts['context-bound']} published-valid with a context and {counts['no-call']} of a length "
          f"the types refuse), {counts['changed']} changed signatures, {len(requests)} sign-then-verify, "
          f"{len(rechecks)} rechecks")


if __name__ == "__main__":
    main()

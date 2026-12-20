"""Every signing and verification wrapper, through the driver: for each of the four purposes
and five signing wrappers (CertIssue has two, root and intermediate), a signature
by its wrapper verifies, the same signature with its first byte changed does not, and a
signature for one purpose does not verify for another. Each call appends one entry.

    python3 -I tests/purposes.py [bazel-bin/cli/demo]
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import driver  # noqa: E402
from driver import require  # noqa: E402

# Jws, CsrSelf, TlsServerCv, CertIssue by the root and by the intermediate (each: valid, then
# changed), then the Jws signature as a CsrSelf one, the byte conversions (`same`) and the
# root's signature under its read-back key; four KeyGen, five Sign and twelve Verify entries.
EXPECTED = " ".join(["valid invalid"] * 5 + ["invalid", "same", "valid", "21"])


def main():
    binary = sys.argv[1] if len(sys.argv) > 1 else driver.DEFAULT_BINARY
    names = [b"purposes-1", b"purposes-2", b""]
    messages = [b"", b"m", bytes(range(256)) * 5]
    lines = [f"purposes {driver.field(n)} {driver.field(m)}" for n in names for m in messages]
    out = driver.answers(binary, lines)
    for line, answer in zip(lines, out):
        require(answer == EXPECTED, f"{line[:40]}: answered {answer!r}, expected {EXPECTED!r}")
    # Live entropy: two keys from getrandom differ, and each signs and verifies.
    out = driver.answers(binary, ["oskey 6f73", "oskey 6f73"])
    pks = [answer.split(" ")[0] for answer in out]
    for answer in out:
        require(answer.split(" ")[1:] == ["valid", "3"], f"oskey: answered {answer[-20:]!r}")
        require(len(answer.split(" ")[0]) == 2 * driver.PK, "oskey: a public key of 1952 bytes")
    require(pks[0] != pks[1], "two keys from OsEntropy are the same")
    print(f"PASS: {len(lines)} runs of all four purposes and five signing wrappers ({12 * len(lines)} verifications), 2 OsEntropy keys")


if __name__ == "__main__":
    main()

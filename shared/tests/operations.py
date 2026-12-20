"""Operations and their logs through the I1 demonstrator: each operation's log is its own,
keeps the id that the operation recorded, and gains exactly one entry per `accept`; a
reopened operation starts from a fresh, empty log with a new id; ids never repeat.

    python3 -I tests/operations.py [bazel-bin/cli/demo]

`operation PK CRI SIG1 SIG2` accepts SIG1 then SIG2 in one operation, then reopens it and
accepts SIG2 again, and answers `V1 V2 LENGTH ID RECORDED V3 LENGTH ID RECORDED`.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import driver  # noqa: E402
from driver import require  # noqa: E402


def main():
    binary = sys.argv[1] if len(sys.argv) > 1 else driver.DEFAULT_BINARY
    cri = b"operations"
    pk, good, ok, _, _ = driver.answers(binary, [driver.signverify(b"operations", cri)])[0].split(" ")
    require(ok == "valid", "the signature must verify")
    pk, good = bytes.fromhex(pk), bytes.fromhex(good)
    bad = bytes([good[0] ^ 1]) + good[1:]
    cases = [
        ((good, bad), ("valid", "invalid", "invalid")),
        ((bad, good), ("invalid", "valid", "valid")),
        ((good, good), ("valid", "valid", "valid")),
        ((bad, bad), ("invalid", "invalid", "invalid")),
    ] * 3
    lines = [f"operation {pk.hex()} {cri.hex()} {a.hex()} {b.hex()}" for (a, b), _ in cases]
    out = driver.answers(binary, lines)
    seen = []
    for ((_, _), want), answer in zip(cases, out):
        fields = answer.split(" ")
        require(len(fields) == 9, f"answered {answer!r}")
        v1, v2, len1, id1, rec1, v3, len2, id2, rec2 = fields
        require((v1, v2, v3) == want, f"answers {(v1, v2, v3)}, expected {want}")
        require((len1, len2) == ("2", "1"), f"log lengths {len1} and {len2}, expected 2 and 1")
        require(id1 == rec1 and id2 == rec2, f"a log's id differs from its operation's recorded id: {answer!r}")
        seen += [int(id1), int(id2)]
    require(seen == sorted(seen) and len(set(seen)) == len(seen), f"log ids repeat or go back: {seen}")
    print(f"PASS: {len(cases)} operations, {len(seen)} logs with distinct ids")


if __name__ == "__main__":
    main()

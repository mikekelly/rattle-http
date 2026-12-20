"""The driver's line protocol: malformed requests stop it with exit status 2 and are not
answered; empty lines are skipped; keys and signatures of other lengths are answered
`invalid 0` with no call.

    python3 -I tests/protocol.py [bazel-bin/cli/demo]
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import driver  # noqa: E402
from driver import require  # noqa: E402

MALFORMED = [
    "bogus",
    "verify",
    "verify 00 00",
    "verify 0 - -",
    "verify zz - -",
    "verify  - -",
    "repeat - - - x",
    "repeat - - - 100001",
    "repeat - - - 1234567",
    "repeat - - -",
    "signverify -",
    "fillsign - - -1",
    "VERIFY - - -",
    "operation - - - -",
    "operation " + "00" * 1952 + " - " + "00" * 3309 + " 00",
]


def main():
    binary = sys.argv[1] if len(sys.argv) > 1 else driver.DEFAULT_BINARY
    for line in MALFORMED:
        status, out = driver.run(binary, [line])
        require(status == 2 and out == [], f"{line!r}: status {status}, printed {out!r}")
    pk, sig = bytes(driver.PK), bytes(driver.SIG)
    checks = [
        (driver.verify(pk[:-1], b"m", sig), "invalid 0"),
        (driver.verify(pk + b"\0", b"m", sig), "invalid 0"),
        (driver.verify(pk, b"m", sig[:-1]), "invalid 0"),
        (driver.verify(b"", b"m", b""), "invalid 0"),
        (driver.verify(pk, b"m", sig), "invalid 1"),
        (driver.verify(pk, b"", sig).upper().replace("VERIFY", "verify"), "invalid 1"),
    ]
    status, out = driver.run(binary, [checks[0][0], "", checks[1][0]] + [c for c, _ in checks[2:]])
    require(status == 0, f"status {status}")
    require(len(out) == len(checks), "an empty line is skipped, with no answer")
    for (line, want), answer in zip(checks, out):
        require(answer == want, f"{line[:30]}: answered {answer!r}, expected {want!r}")
    # The process has one LogIds, which the driver took at its start.
    require(driver.answers(binary, ["takeids", "takeids"]) == ["none", "none"], "a second LogIds was taken")
    # A malformed line after good ones: the good ones are answered, then status 2.
    status, out = driver.run(binary, [checks[4][0], "bogus", checks[4][0]])
    require(status == 2 and out == ["invalid 1"], f"stop at a malformed line: {status} {out!r}")
    print(f"PASS: {len(MALFORMED)} malformed, {len(checks)} well-formed, 1 stop")


if __name__ == "__main__":
    main()

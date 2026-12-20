"""LOG_LIMIT through the I1 demonstrator: a log holds at most 256 entries; past that, verify
answers false and sign answers LogFull, and the log keeps its 256 entries.

    python3 -I tests/capacity.py [bazel-bin/cli/demo]

`repeat PK CRI SIG N` makes N calls of `accept` in one operation; `fillsign NAME CRI N` makes a
key (one KeyGen entry) and N calls of `sign_csr` in one operation. Each answers the count that
succeeded, the last outcome and the log's length.
"""

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import driver  # noqa: E402
from driver import require  # noqa: E402


def main():
    binary = sys.argv[1] if len(sys.argv) > 1 else driver.DEFAULT_BINARY
    # A genuine valid signature, from the driver's own sign-then-verify.
    cri = b"capacity"
    pk, sig, ok, _, _ = driver.answers(binary, [driver.signverify(b"capacity", cri)])[0].split(" ")
    require(ok == "valid", "the capacity signature must verify")
    pk, sig = bytes.fromhex(pk), bytes.fromhex(sig)
    bad = bytes([sig[0] ^ 1]) + sig[1:]
    checks = [
        (driver.repeat(pk, cri, sig, 0), "0 none 0"),
        (driver.repeat(pk, cri, sig, 1), "1 valid 1"),
        (driver.repeat(pk, cri, sig, 255), "255 valid 255"),
        (driver.repeat(pk, cri, sig, 256), "256 valid 256"),
        # The 257th verification answers false, and the log stays at 256.
        (driver.repeat(pk, cri, sig, 257), "256 invalid 256"),
        (driver.repeat(pk, cri, sig, 300), "256 invalid 256"),
        (driver.repeat(pk, cri, bad, 257), "0 invalid 256"),
        # A key takes one entry, so 255 signings fill the log; the next is LogFull.
        (driver.fillsign(b"capacity", cri, 0), "0 none 1"),
        (driver.fillsign(b"capacity", cri, 255), "255 signed 256"),
        (driver.fillsign(b"capacity", cri, 256), "255 log-full 256"),
        (driver.fillsign(b"capacity", cri, 300), "255 log-full 256"),
        # A fresh operation after a full one starts from an empty log.
        (driver.verify(pk, cri, sig), "valid 1"),
    ]
    out = driver.answers(binary, [line for line, _ in checks])
    for (line, want), answer in zip(checks, out):
        require(answer == want, f"{line.split(' ')[0]} … {line.split(' ')[-1]}: answered {answer!r}, expected {want!r}")
    print(f"PASS: {len(checks)} capacity checks")


if __name__ == "__main__":
    main()

"""DNS names through the driver, against an independent reading of INTERFACES.md §0: the
known answers that specs/Kats.antt also proves, and random names, compared with this file's
own `canonical`.

    python3 -I tests/dns.py [bazel-bin/cli/demo] [--rounds N] [--seed S]

`dns NAME` answers the name's bytes or `refused`, through `dns_name` and through
`dns_name_from_wire` (which lowers A-Z first).
"""

import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import driver  # noqa: E402
from driver import require  # noqa: E402

LDH = set(b"abcdefghijklmnopqrstuvwxyz0123456789-")


def canonical(b):
    """INTERFACES.md §0, read independently of specs/Dns.antt."""
    if len(b) > 253:
        return False
    labels = b.split(b".")
    if len(labels) < 2:
        return False
    for label in labels:
        if not 1 <= len(label) <= 63:
            return False
        if any(c not in LDH for c in label):
            return False
        if label.startswith(b"-") or label.endswith(b"-") or label.startswith(b"xn--"):
            return False
    return not labels[-1].isdigit()


def lowered(b):
    return bytes(c + 32 if 65 <= c <= 90 else c for c in b)


KNOWN = [
    (b"cat.test", True), (b"example.test", True), (b"Cat.test", False), (b"-cat.test", False),
    (b"cat-.test", False), (b"xn--cat.test", False), (b"test", False), (b"cat.123", False),
    (b"127.0.0.1", False), (b"cat..test", False), (b"", False), (b"cat.test.", False),
    (b"*.cat.test", False), (b"a" * 64 + b".test", False), (b"a" * 63 + b".test", True),
    (b".".join([b"a" * 63] * 3) + b"." + b"a" * 62, False),
    (b".".join([b"a" * 63] * 3) + b"." + b"a" * 61, True),
    (b"a-b.c-d", True), (b"1.test", True), (b"cat.t1", True), (b"_acme.test", False),
    (b"XN--cat.test", False), (b"cat.test\x00", False), (b"c\xe9.test", False),
]


def random_name(rng):
    alphabet = b"abcxyzn019-.*_AZ" if rng.random() < 0.5 else b"ab-.xn"
    shape = rng.random()
    if shape < 0.4:
        return bytes(rng.choice(alphabet) for _ in range(rng.randint(0, 12)))
    if shape < 0.8:
        labels = [bytes(rng.choice(b"abz09-") for _ in range(rng.randint(0, 6))) for _ in range(rng.randint(1, 4))]
        name = b".".join(labels)
        return name.upper() if rng.random() < 0.2 else name
    n = rng.choice([62, 63, 64, 252, 253, 254])
    return (b"a" * (n - 5) + b".test") if n > 64 else (b"a" * n + b".test")


def main():
    args = sys.argv[1:]
    rounds, seed = 2000, 1
    if "--rounds" in args:
        i = args.index("--rounds"); rounds = int(args[i + 1]); del args[i:i + 2]
    if "--seed" in args:
        i = args.index("--seed"); seed = int(args[i + 1]); del args[i:i + 2]
    binary = args[0] if args else driver.DEFAULT_BINARY
    for name, want in KNOWN:
        require(canonical(name) == want, f"this file's reading disagrees with the known answer for {name!r}")
    rng = random.Random(seed)
    names = [name for name, _ in KNOWN] + [random_name(rng) for _ in range(rounds)]
    out = driver.answers(binary, [f"dns {driver.field(n)}" for n in names])
    accepted = 0
    for name, answer in zip(names, out):
        direct = name.hex() if canonical(name) else "refused"
        wire = lowered(name).hex() if canonical(lowered(name)) else "refused"
        require(answer == f"{direct} {wire}", f"{name!r}: answered {answer!r}, expected {direct} {wire}")
        accepted += canonical(name)
    print(f"PASS: {len(names)} names ({len(KNOWN)} known answers, {rounds} random with seed {seed}; "
          f"{accepted} canonical)")


if __name__ == "__main__":
    main()

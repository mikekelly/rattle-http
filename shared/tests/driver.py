"""Runs the I1 demonstrator's driver, bazel-bin/cli/demo, and what the tests share."""

import hashlib
import os
import subprocess

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DEFAULT_BINARY = os.path.join(ROOT, "bazel-bin", "cli", "demo")
# The pinned rattle-mldsa's test vectors, read in place from Bazel's copy of the module at the
# commit that MODULE.bazel pins (testdata/SOURCES.md), and checked by SHA-256 before use.
VECTORS = os.path.join(ROOT, "bazel-shared", "external", "rattle_mldsa+", "testdata")
PINNED = {
    "acvp/ML-DSA-sigVer-FIPS204-prompt.json": "c079f98addbde09bb8a577fa37683fa592a32e82ea116f1de21c91eda8c8c9bb",
    "acvp/ML-DSA-sigVer-FIPS204-expectedResults.json": "09404115e6ae01df4d7da39d26923f5e7d0f4f4aa8337968e06151ec322e4013",
    "acvp/ML-DSA-sigGen-FIPS204-internalProjection.json": "ba88872cab864233a00a440bd8702fc6592ab28c46f556d608c82e36a6b0d3b6",
    "wycheproof/mldsa_65_verify_test.json": "1ca235f61928421a173a171780beb00264ae9155dc33c52a11e1766cc7979034",
}
PK, SIG = 1952, 3309


def vector_file(name):
    """The path of a pinned vector file, after checking its SHA-256."""
    path = os.path.join(VECTORS, name)
    with open(path, "rb") as f:
        digest = hashlib.sha256(f.read()).hexdigest()
    require(digest == PINNED[name], f"{name}: SHA-256 {digest}, not the pinned {PINNED[name]}")
    return path


def field(data):
    """Bytes as a protocol field: hex, or `-` for none."""
    return data.hex() if data else "-"


def run(binary, lines):
    """Sends the lines, and returns the exit status and the lines printed."""
    proc = subprocess.run([binary], input="".join(line + "\n" for line in lines),
                          capture_output=True, text=True)
    return proc.returncode, proc.stdout.splitlines()


def answers(binary, lines):
    """Answers to well-formed requests: one line each, and exit status 0."""
    status, out = run(binary, lines)
    require(status == 0, f"the driver exited with status {status} on well-formed input")
    require(len(out) == len(lines), f"{len(lines)} requests but {len(out)} answers")
    return out


def verify(pk, cri, sig):
    return f"verify {field(pk)} {field(cri)} {field(sig)}"


def repeat(pk, cri, sig, n):
    return f"repeat {field(pk)} {field(cri)} {field(sig)} {n}"


def signverify(name, cri):
    return f"signverify {field(name)} {field(cri)}"


def fillsign(name, cri, n):
    return f"fillsign {field(name)} {field(cri)} {n}"


def require(condition, message):
    """Stops the run unless `condition` holds: unlike `assert`, also under `python3 -O`."""
    if not condition:
        raise SystemExit(f"FAIL: {message}")

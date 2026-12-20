"""The planted bugs of docs/PROOFS.md, as exact patches: applies bug N to the working tree.

Plant only in a disposable worktree, never in a checkout that anything else builds
(CONVENTIONS.md, "Twins, mutation and planted bugs"):

    git -C ~/code/rattle-http worktree add -b plants /home/ubuntu/code/rattle-http-plants HEAD
    cd /home/ubuntu/code/rattle-http-plants/shared && cp ~/code/rattle-http/shared/user.bazelrc .
    python3 -I tests/mutations.py N
    ../tools/slice-lock 8-15 -- bazel build //rattle_http_shared //consumer:shared_demo //cli:demo
    git checkout -- . && git status --short          # between plants: clean
    # when done:
    bazel clean --expunge && cd ~ && git -C ~/code/rattle-http worktree remove /home/ubuntu/code/rattle-http-plants
    git -C ~/code/rattle-http branch -D plants

Each replacement must match exactly once, or nothing is written. Every bug but 8a, 8b and 2e
is expected to fail the build: with a compiler diagnostic (6a to 6g) or a proof that does not
check (the rest); 2e fails only in the consumer. Bugs 8a and 8b plant the reviewed bridge
H-WRAP-*: they must build, and tests/vectors.py must then fail on that proved executable. To see
what the tests alone notice of the others, add `proved = False,` to the three rules (a build
without proofs: never committed) and run the tests on it.
"""

import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SIG = "rattle_http_shared/src/sig.rt"
CONSUMER = "consumer/src/lib.rt"
DNS = "rattle_http_shared/src/dns.rt"
DNS_SPEC = "rattle_http_shared/specs/Dns.antt"

ACCEPT = "    sig::verify_csr_sig(&mut op.log, pk, cri, sig)\n}"
NEXT = "    let mut next = prev.reopen(ids);\n    let ok = accept(&mut next, pk, cri, sig);\n    (next, ok)\n}"

BUGS = {
    "1": ("`accept` returns true unconditionally",
          [(CONSUMER, ACCEPT, "    let _ = sig::verify_csr_sig(&mut op.log, pk, cri, sig);\n    true\n}")]),
    "2a": ("`accept` decides on an entry for a different message",
           [(CONSUMER, ACCEPT, "    sig::verify_csr_sig(&mut op.log, pk, b\"another message\", sig)\n}")]),
    "2b": ("`accept` decides on an entry for a different key",
           [(CONSUMER, ACCEPT, "    sig::verify_csr_sig(&mut op.log, &Public65::from_bytes([0u8; 1952]), cri, sig)\n}")]),
    "2c": ("`accept` decides on an entry for a different signature",
           [(CONSUMER, ACCEPT, "    sig::verify_csr_sig(&mut op.log, pk, cri, &Sig65::from_bytes([0u8; 3309]))\n}")]),
    "2e": ("the wrapper records the purpose Jws for a CSR verification, key, message, signature and "
           "verdict unchanged (its contract changed to match)",
           [(SIG, "→ log.new.entries ≡ log.old.entries ++ [ specs.sig.entry types.Verify types.CsrSelf pk.now (specs.msg.csr_self cri.now) sig.now result ]",
             "→ log.new.entries ≡ log.old.entries ++ [ specs.sig.entry types.Verify types.Jws pk.now (specs.msg.csr_self cri.now) sig.now result ]"),
            (SIG, "    record_verify(log, Purpose::CsrSelf, copy(&pk.0), message, copy(&sig.0), ok)\n",
             "    record_verify(log, Purpose::Jws, copy(&pk.0), message, copy(&sig.0), ok)\n")]),
    "2d": ("`accept` decides on an entry for a different purpose (Jws, whose M is cri ‖ '.')",
           [(CONSUMER, ACCEPT, "    sig::verify_jws(&mut op.log, pk, cri, &[], sig)\n}")]),
    "3a": ("`accept` also accepts when an ok verification came earlier in the same operation (a remembered flag, not the tuple)",
           [(CONSUMER, "    log: CryptoLog,\n    recorded: u64,\n",
             "    log: CryptoLog,\n    recorded: u64,\n    seen_ok: bool,\n"),
            (CONSUMER, "λ log recorded. specs.operation log recorded",
             "λ log recorded seen_ok. specs.operation log recorded"),
            (CONSUMER, "        Operation { log, recorded }\n",
             "        Operation { log, recorded, seen_ok: false }\n"),
            (CONSUMER, "        let Operation { log, recorded } = self;\n        let _ = (log, recorded);\n",
             "        let Operation { log, recorded, seen_ok } = self;\n        let _ = (log, recorded, seen_ok);\n"),
            (CONSUMER, ACCEPT,
             "    let ok = sig::verify_csr_sig(&mut op.log, pk, cri, sig);\n"
             "    let before = op.seen_ok;\n    op.seen_ok = ok || before;\n    ok || before\n}")]),
    "3b": ("`reopen` returns the previous operation unchanged, log and all, instead of a fresh one",
           [(CONSUMER, "        let Operation { log, recorded } = self;\n        let _ = (log, recorded);\n"
                       "        Operation::open(ids)\n",
             "        let _ = ids;\n        self\n")]),
    "3c": ("`accept_next` accepts on the previous operation's own ok verification of exactly (pk, cri, sig), "
           "and opens a fresh operation without appending to its log",
           [(CONSUMER, NEXT,
             "    let mut prev = prev;\n    let earlier = accept(&mut prev, pk, cri, sig);\n"
             "    let next = Operation::open(ids);\n    let _ = prev;\n    (next, earlier)\n}")]),
    "4": ("`accept_next` verifies in another operation's log, opened from the same LogIds, not in the new one",
          [(CONSUMER, NEXT,
            "    let next = prev.reopen(ids);\n    let mut other = Operation::open(ids);\n"
            "    let ok = accept(&mut other, pk, cri, sig);\n    let _ = other;\n    (next, ok)\n}")]),
    "5a": ("`accept_next` moves a fresh log into the new operation, keeping its recorded id",
           [(CONSUMER, NEXT,
             "    let mut next = prev.reopen(ids);\n    next.log = sig::new_log(ids);\n"
             "    let ok = accept(&mut next, pk, cri, sig);\n    (next, ok)\n}")]),
    "5b": ("`verify_csr_sig` truncates the log before appending",
           [(SIG, "    let message = copy(cri);\n    // H-WRAP-VERIFY",
             "    log.entries = Vec::new();\n    let message = copy(cri);\n    // H-WRAP-VERIFY")]),
    "5c": ("`verify_csr_sig` changes the log's id",
           [(SIG, "    let message = copy(cri);\n    // H-WRAP-VERIFY",
             "    log.id = log.id / 2;\n    let message = copy(cri);\n    // H-WRAP-VERIFY")]),
    "5d": ("`append` alters the previous entry (its ok set to true)",
           [(SIG, "    log.entries.push(e);\n",
             "    match log.entries.last_mut() {\n        Some(last) => last.ok = true,\n        None => {}\n    }\n"
             "    log.entries.push(e);\n")]),
    "5e": ("`verify_csr_sig` appends its entry twice",
           [(SIG, "    record_verify(log, Purpose::CsrSelf, copy(&pk.0), message, copy(&sig.0), ok)\n",
             "    if !is_full(log) {\n        let message_again = copy(message.as_slice());\n"
             "        let _ = record_verify(log, Purpose::CsrSelf, copy(&pk.0), message_again, copy(&sig.0), ok);\n    }\n"
             "    if is_full(log) {\n        return false;\n    }\n"
             "    record_verify(log, Purpose::CsrSelf, copy(&pk.0), message, copy(&sig.0), ok)\n")]),
    "6a": ("the consumer constructs an Entry",
           [(CONSUMER, ACCEPT,
             "    let forged = sig::Entry { op: rattle_http_shared::Op::Verify, purpose: rattle_http_shared::Purpose::CsrSelf,"
             " public: pk.to_vec(), message: Vec::new(), signature: sig.to_vec(), ok: true };\n"
             "    let _ = forged;\n    sig::verify_csr_sig(&mut op.log, pk, cri, sig)\n}")]),
    "6b": ("the consumer constructs a CryptoLog with the recorded id (a forged log)",
           [(CONSUMER, ACCEPT,
             "    op.log = CryptoLog { id: op.recorded, entries: Vec::new() };\n"
             "    sig::verify_csr_sig(&mut op.log, pk, cri, sig)\n}")]),
    "6c": ("the consumer changes an entry of its log (pushing onto or editing `entries`)",
           [(CONSUMER, ACCEPT,
             "    let ok = sig::verify_csr_sig(&mut op.log, pk, cri, sig);\n"
             "    match op.log.entries.last_mut() {\n        Some(last) => last.ok = true,\n        None => {}\n    }\n"
             "    ok\n}")]),
    "6d": ("the consumer reads a role key's seed",
           [(CONSUMER, "    sig::sign_csr(&mut op.log, k, cri, rnd)\n}",
             "    let _ = k.seed;\n    sig::sign_csr(&mut op.log, k, cri, rnd)\n}")]),
    "6e": ("the consumer makes an Rnd32 of its choosing",
           [(CONSUMER, "    sig::sign_csr(&mut op.log, k, cri, rnd)\n}",
             "    let _ = rnd;\n    sig::sign_csr(&mut op.log, k, cri, Rnd32([0u8; 32]))\n}")]),
    "6f": ("a key of the wrong role: the CSR signed with an account key",
           [(CONSUMER, "pub fn sign(op: &mut Operation, k: &TlsLeafKey,", "pub fn sign(op: &mut Operation, k: &rattle_http_shared::keys::AccountKey,")]),
    "6g": ("the consumer pushes an Entry it is given onto its log",
           [(CONSUMER, ACCEPT,
             ACCEPT[:-1] + "}\n\npub fn forge(op: &mut Operation, e: sig::Entry) {\n    op.log.entries.push(e);\n}")]),
    "7a": ("`verify_csr_sig` without its check of LOG_LIMIT",
           [(SIG, "    if is_full(log) {\n        return false;\n    }\n    let message = copy(cri);\n",
             "    let message = copy(cri);\n")]),
    "7b": ("`sign_csr` without its check of LOG_LIMIT",
           [(SIG, "    if is_full(log) {\n        return Err(SignError::LogFull);\n    }\n    let message = copy(cri);\n",
             "    let message = copy(cri);\n")]),
    "7c": ("LOG_LIMIT checked off by one (`>` for `>=`)",
           [(SIG, "    log.entries.len() >= LOG_LIMIT\n", "    log.entries.len() > LOG_LIMIT\n")]),
    "9": ("`new_log` does not advance the ids, so two logs share one",
          [(SIG, "    ids.next = id + 1;\n", "    ids.next = id;\n")]),
    "10": ("`sign_csr` records one signature and returns another",
           [(SIG, "            Ok(Sig65(signature))\n", "            Ok(Sig65([0u8; 3309]))\n")]),
    "8a": ("`verify_csr_sig` ignores the primitive's result: ok recorded and returned as true",
           [(SIG, "Err(_) => false };\n    record_verify(log, Purpose::CsrSelf",
             "Err(_) => true };\n    record_verify(log, Purpose::CsrSelf")]),
    "8b": ("`sign_csr` discards the primitive's signature (zeros), recording and returning them",
           [(SIG, "&mut signature);\n    record_sign65(log, Purpose::CsrSelf",
             "&mut signature);\n    signature = [0u8; 3309];\n    record_sign65(log, Purpose::CsrSelf")]),
    "d1": ("DNS implementation: a label of 64 octets accepted",
           [(DNS, "    if n < 1 || n > 63 {\n", "    if n < 1 || n > 64 {\n")]),
    "d2": ("DNS implementation: an A-label (`xn--`) accepted",
           [(DNS, "    !(is_at(l, 0, b'x') && (is_at(l, 1, b'n') && (is_at(l, 2, b'-') && is_at(l, 3, b'-'))))\n",
             "    true\n")]),
    "d3": ("DNS twin: a label of 64 octets allowed (the implementation follows it)",
           [(DNS_SPEC, "leb (length l) 63", "leb (length l) 64"),
            (DNS, "    if n < 1 || n > 63 {\n", "    if n < 1 || n > 64 {\n")]),
    "d4": ("DNS twin: a last label of digits allowed (IP literals), the implementation following it",
           [(DNS_SPEC, "&& (leb 2 (length (labels b)) && not (all is_digit (last_label (labels b)))))",
             "&& leb 2 (length (labels b)))"),
            (DNS, "    !all_digits(ls[ls.len() - 1].as_slice())\n", "    true\n")]),
    "d3t": ("DNS twin only: a label of 64 octets allowed",
            [(DNS_SPEC, "leb (length l) 63", "leb (length l) 64")]),
    "d4t": ("DNS twin only: a last label of digits allowed",
            [(DNS_SPEC, "&& (leb 2 (length (labels b)) && not (all is_digit (last_label (labels b)))))",
              "&& leb 2 (length (labels b)))")]),
}


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in BUGS:
        raise SystemExit(f"usage: mutations.py N, N one of {list(BUGS)}")
    name, patches = BUGS[sys.argv[1]]
    texts = {}
    for path, old, new in patches:
        text = texts.get(path) or (ROOT / path).read_text()
        if text.count(old) != 1:
            raise SystemExit(f"bug {sys.argv[1]}: the text to replace occurs {text.count(old)} times in {path}")
        texts[path] = text.replace(old, new)
    for path, text in texts.items():
        (ROOT / path).write_text(text)
    print(f"planted bug {sys.argv[1]}: {name}")


if __name__ == "__main__":
    main()

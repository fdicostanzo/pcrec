#!/usr/bin/env python3
"""scan_bare_exec.py - D45 execution census (the static check behind the
"every execution of a generated matcher or driver is bounded" claim).

A GENERATED binary is one compiled by a statement that goes through gen_cc,
or whose source is a pcrec output (-o X.c on a pcrec call) or a gen*.c file.
Any later line that runs such a binary at COMMAND POSITION (line start, or
after ; & | ! { ` ( $( or the keywords then do else if elif while until time
exec, with an optional `env [-opts]` / VAR=value prefix) is a bare execution:
a bounded one has a wrapper (gen_run, gen_run_cell, $TIMEOUT_BIN N, timeout,
watchdog) in front, so the binary is not at command position. A hang there
is an unbounded wait, not a verdict (D45). Every position named here is
plant-tested one by one (genboundfin, r176b GBC-1).

BLIND SPOTS (a floor, not a proof; GBC-2): a compile `-o` target that does
not start with `$` (e.g. out/bin) is never a tracked binary; a relative
`./t` run after a cd is not matched; variable indirection (b=$d/t; "$b"),
eval and xargs run a binary the text never names at command position;
*.py drivers and binaries built by make are out of scope; other wrappers
that do not bound (nice, command, sudo) are not treated as command position.

Usage: scan_bare_exec.py ROOT ALLOWLIST   (exit 1 on any hit, 2 on a bad row)
ALLOWLIST rows: <relpath>:<target> (or <relpath>:* for the file)<TAB><reason>; a row without a reason is an
error and the goal is an EMPTY allowlist. Heuristic scan (a floor, not a
proof); shell files under tests/ and scripts/, tests/bench excluded (its
timeouts are its measurement).
"""
import os
import re
import sys

root, allow_path = sys.argv[1], sys.argv[2]
allow = {}
if os.path.exists(allow_path):
    for ln in open(allow_path):
        ln = ln.rstrip("\n")
        if not ln or ln.startswith("#"):
            continue
        key, _, reason = ln.partition("\t")
        if not reason.strip():
            print("scan_bare_exec: allowlist row without a reason: " + key)
            sys.exit(2)
        allow[key] = reason

COMPILE = re.compile(r'(\bgcc\b|\bcc\b|\bclang\b|\$\{?CC\}?|\$\{?cc\}?|\bgen_cc\b)')
OUT = re.compile(r'(?:^|\s)-o\s+("[^"]+"|\'[^\']+\'|\S+)')
PCREC_CALL = re.compile(r'pcrec_run|\$\{?[A-Z0-9_]*(PCREC|REF)[A-Z0-9_]*\}?|build/pcrec\b')
# Command positions: line start, or after ; & | ! { ` ( $( or one of the
# keywords then do else if elif while until time exec; then an optional
# `env [-opts]` and VAR=value assignments (the env-prefix) before the word.
CMDPOS = (r'(?:^|[;&|!{`]|(?<![=+])\(|\$\(|'
          r'\b(?:then|do|else|if|elif|while|until|time|exec)\b)\s*'
          r'(?:env\s+(?:-\S+\s+)*)?(?:[A-Za-z_]\w*=[^\s(`]*\s+)*')
BRACE = re.compile(r'\$\{([A-Za-z_][A-Za-z_0-9]*)\}')


def norm(t):
    return BRACE.sub(r'$\1', t.strip().strip('"\''))


HEREDOC = re.compile(r"<<-?\s*(?:'([A-Za-z_0-9]+)'|\"([A-Za-z_0-9]+)\"|([A-Za-z_0-9]+))")


def logical_lines(path):
    """Logical lines (continuations joined), heredoc BODIES dropped: their
    text is data (C sources, plants), not shell commands."""
    out, buf, start, tag = [], "", 0, None
    for i, ln in enumerate(open(path, errors="replace"), 1):
        ln = ln.rstrip("\n")
        if tag is not None:
            if ln.strip() == tag:
                tag = None
            continue
        if not buf:
            start = i
        if ln.endswith("\\"):
            buf += ln[:-1] + " "
            continue
        full = buf + ln
        out.append((start, full))
        buf = ""
        m = HEREDOC.search(full)
        if m:
            tag = m.group(1) or m.group(2) or m.group(3)
    return out


def tail_re(t):
    """Regex for a command-position token naming binary T. A T with no path
    separator must match exactly; otherwise its LAST path component matches
    under any directory prefix (built to $d/t, run as $d/on/t or
    ${ARR[k]}/t), variables inside the component as wildcards."""
    if "/" not in t:
        return re.escape(t)
    comp = t.rsplit("/", 1)[1]
    if re.fullmatch(r'(\$\w+)+', comp):
        return re.escape(t)      # nothing literal to anchor a prefix match on
    return r'\$\S*/' + re.sub(r'\\\$\w+', r'\\S*', re.escape(comp))


def generated(s, pcrec_srcs, file_uses_pcrec=False):
    if re.search(r'cli/main\.c|REF_SRCS|LIB_SRCS|pcrec_lib_srcs|\$\{?ROOT_DIR\}?/src/', s):
        return False             # builds the compiler itself, not generated code
    if re.search(r'\bgen_cc\b', s):
        return True
    for m in re.finditer(r'(\S+\.[co])\b', s):
        src = norm(m.group(1))
        if src in pcrec_srcs or re.search(r'(^|/)gen[A-Za-z_0-9]*\.[co]$', src):
            return True
    # a driver built beside a pcrec artifact in a script that runs pcrec:
    # counted unless it links the PCRE2 library (the oracle side)
    return file_uses_pcrec and not re.search(r'PCRE2|pcre2', s)


hits = []
for base in ("tests", "scripts"):
    for dp, dn, fn in os.walk(os.path.join(root, base)):
        rd = os.path.relpath(dp, root).split(os.sep)
        if "worktrees" in rd or "bench" in rd:
            continue
        for f in fn:
            if not f.endswith(".sh"):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, root)
            lines = logical_lines(p)
            pcrec_srcs = set()
            for n, ln in lines:
                if PCREC_CALL.search(ln) and not ln.lstrip().startswith("#"):
                    for m in OUT.finditer(ln):
                        t = norm(m.group(1))
                        if t.endswith(".c"):
                            pcrec_srcs.add(t)
            uses = True  # every script: a compiled test binary is bounded unless allowlisted
            targets = set()
            for n, ln in lines:
                s = ln.strip()
                if s.startswith("#") or not COMPILE.search(s):
                    continue
                if not generated(s, pcrec_srcs, uses):
                    continue
                for m in OUT.finditer(s):
                    t = norm(m.group(1))
                    if t.startswith("$") and not t.endswith(".c"):
                        targets.add(t)
            for n, ln in lines:
                s = ln.strip()
                if s.startswith("#"):
                    continue
                sn = BRACE.sub(r'$\1', s).replace('"', '').replace("'", '')
                # a compile statement is not an execution; but `cc -o X ... && X`
                # runs X on the same logical line, so test each segment alone
                for seg in re.split(r'&&|\|\|(?!\|)|;', sn):
                    if COMPILE.search(seg) and OUT.search(seg):
                        continue
                    for t in sorted(targets):
                        if re.search(CMDPOS + tail_re(t) + r'(?=[\s;&|)<>]|$)', seg):
                            if rel + ":" + t not in allow and rel + ":*" not in allow:
                                hits.append("%s:%d: bare execution of %s: %s"
                                            % (rel, n, t, s[:100]))
                            break
for h in hits:
    print(h)
sys.exit(1 if hits else 0)

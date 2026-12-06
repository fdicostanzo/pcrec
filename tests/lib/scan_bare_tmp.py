#!/usr/bin/env python3
"""scan_bare_tmp.py - temp-root census (the static check behind "every test
script's scratch lands under the pcrec temp root, however it was started").

Under make, TMPDIR is forced to the temp root (scripts/tmpdir.sh); run
directly, a bare `mktemp` lands in /tmp, a small RAM tmpfs the project must not
use. A shell file is ROOTED when a non-comment line before the first
temp-creating site sources scripts/tmpdir.sh (`. .../tmpdir.sh` or `source`).
A SITE needs the file rooted unless it names its own root: `mktemp` at COMMAND
POSITION (line start, or after ; & | ! { ` ( $( or then do else if elif while
until time exec, optional VAR=value prefix) with no `-p`/`--tmpdir` and no
template that starts with a variable other than ${TMPDIR:-...} (that form's
fallback is the hole: /tmp or /var/tmp). Python: `tempfile.mkdtemp|mkstemp|
mktemp|TemporaryDirectory|NamedTemporaryFile|TemporaryFile|SpooledTemporaryFile(`
without `dir=` is a site; the file is ROOTED when it names PCREC_TMPDIR or
sets tempfile.tempdir. Every position named here is plant-tested by
tests/lib/run_gen_timeout_tests.sh section 8 (one by one).

BLIND SPOTS (a floor, not a proof): a mktemp reached through eval, xargs,
`bash -c` text assembled from variables, or a function name aliasing it; a
hard-coded `/tmp/...` path that is not a mktemp (surveyed separately by
`grep -rn '/tmp' tests scripts`); a rooting line that is itself conditional
(it counts); sourced library files (no `$0` of their own) are skipped when
listed in the allowlist with a reason.

Usage: scan_bare_tmp.py ROOT ALLOWLIST   (exit 1 on any hit, 2 on a bad row)
ALLOWLIST rows: <relpath><TAB><reason>; no reason = error; the goal is EMPTY.
Scans *.sh, *.py and *.test (shell self-tests) under tests/ and scripts/ (scripts/ files without an
extension are not scanned: they source tmpdir.sh by the scripts/ rule).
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
            print("scan_bare_tmp: allowlist row without a reason: " + key)
            sys.exit(2)
        allow[key] = reason

CMDPOS = (r'(?:^|[;&|!{`]|(?<![=+])\(|\$\(|'
          r'\b(?:then|do|else|if|elif|while|until|time|exec)\b)\s*'
          r'(?:env\s+(?:-\S+\s+)*)?(?:[A-Za-z_]\w*=[^\s(`]*\s+)*')
MKTEMP = re.compile(CMDPOS + r'mktemp\b([^;|&`)\n]*)')
ROOTING_SH = re.compile(r'(?:^|[;&|]\s*|\$\(\s*|\bthen\s+|\bdo\s+)(?:\.|source)\s+.*tmpdir\.sh')
PYSITE = re.compile(r'\btempfile\.(?:mkdtemp|mkstemp|mktemp|TemporaryDirectory|'
                    r'NamedTemporaryFile|TemporaryFile|SpooledTemporaryFile)\s*\(')


def code(line, py):
    s = line.strip()
    if s.startswith("#"):
        return ""
    m = re.search(r'\s#', line)
    if m and not re.search(r'["\']', line[m.end():]):
        line = line[:m.start()]
    return line


def sh_sites(text):
    """yield (lineno, col, text) for each command-position mktemp that needs the file rooted."""
    for no, line in enumerate(text.split("\n"), 1):
        c = code(line, False)
        for m in MKTEMP.finditer(c):
            args = m.group(1)
            if re.search(r'(?:^|\s)(?:-[a-zA-Z]*p\b|-p\s|--tmpdir)', args):
                continue
            words = [w for w in args.split() if not w.startswith("-")]
            tpl = words[0].strip('"\'') if words else ""
            if tpl.startswith("$") and not tpl.startswith("${TMPDIR:-") and \
               not tpl.startswith("$TMPDIR"):
                continue
            yield no, m.start(), m.group(0).strip()


def hits_sh(text):
    rooted_at = None
    for no, line in enumerate(text.split("\n"), 1):
        m = ROOTING_SH.search(code(line, False))
        if m:
            rooted_at = (no, m.start())
            break
    return [(no, s) for no, col, s in sh_sites(text)
            if rooted_at is None or (no, col) < rooted_at]


def hits_py(text):
    if re.search(r'PCREC_TMPDIR|tempfile\.tempdir\s*=', text):
        return []
    out = []
    for no, line in enumerate(text.split("\n"), 1):
        c = code(line, True)
        for m in PYSITE.finditer(c):
            rest = c[m.end():]
            if "dir=" not in rest and "dir =" not in rest:
                out.append((no, m.group(0)))
    return out


bad = 0
for top in ("tests", "scripts"):
    for dp, dn, fn in os.walk(os.path.join(root, top)):
        dn[:] = [d for d in dn if d not in ("worktrees", ".git", "build")]
        for f in sorted(fn):
            if not f.endswith((".sh", ".py", ".test")):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, root)
            try:
                text = open(p, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            hs = hits_py(text) if f.endswith(".py") else hits_sh(text)
            if hs and rel not in allow:
                bad += 1
                print("scan_bare_tmp: %s:%d: %s (no scripts/tmpdir.sh rooting before it)"
                      % (rel, hs[0][0], hs[0][1]))
sys.exit(1 if bad else 0)

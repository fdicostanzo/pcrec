#!/usr/bin/env python3
"""scan_bare_tmp.py - temp-root census (the static check behind "every test
script's scratch lands under the pcrec temp root, however it was started").

Under make, TMPDIR is forced to the temp root (scripts/tmpdir.sh); run
directly, a script that has not sourced it lands in /tmp, a small RAM tmpfs the
project must not use.

BARE (K287).  A `mktemp` with no template (or with `-t`) and no `-p DIR` /
`--tmpdir=DIR` is a hit even in a rooted file: the Mac's mktemp then ignores
TMPDIR and writes under /var/folders. `-u` (a name only) is not a hit. Spell it
`mktemp -d "$TMPDIR/tmp.XXXXXXXXXX"` (GNU's own default name). A RELATIVE literal
template with no `-p` is a hit too: it writes in the current directory.

C.  `tmpfile`, `tmpfile64`, `tmpnam`, `tmpnam_r` and `tempnam` calls in *.c / *.h
under tests/, memfn/, tools/, cli/, src/ and lib/ are hits (comments and string
literals aside): they write under /tmp whatever TMPDIR says. Use mkstemp under
$TMPDIR. The C pcrec emits is not scanned.

SHELL.  A file is ROOTED when a non-comment line before the first temp-creating
site sources scripts/tmpdir.sh (`. .../tmpdir.sh` or `source`, the file named
tmpdir.sh; after `;` `&` `|` `$(` `then` `do`). When the sourced path is the
`$(dirname "$0")/...` (or BASH_SOURCE) form it is RESOLVED against the file's
directory and a missing target is a hit (a wrong `../` depth roots nothing).
A SITE is `mktemp` at COMMAND POSITION (line start, or after ; & | ! { ` ( $( or
then do else if elif while until time exec, optional env / VAR=value prefix)
that names no root of its own. It names its own root by `-p DIR` /
`--tmpdir=DIR` (also in a flag cluster, `-dp DIR`) or by a template, when that
value is a variable (or command substitution) other than TMPDIR, or a literal
path outside /tmp. A value built from TMPDIR (`$TMPDIR`, `${TMPDIR:-...}`), a
`${VAR:-/tmp...}` form (nested defaults too, and any `${TMPDIR<op>...}`
expansion: `${TMPDIR%/}`, `${TMPDIR:=/tmp}`), a bare `--tmpdir` (which means
TMPDIR) or a path under /tmp is still a site: its fallback is the hole. An
attached `-pVALUE` is read like `-p VALUE`.

PYTHON.  A SITE is `tempfile.mkdtemp|mkstemp|mktemp|TemporaryDirectory|
NamedTemporaryFile|TemporaryFile|SpooledTemporaryFile(` (also through
`import tempfile as X`, and the bare names after `from tempfile import ...`)
without `dir=`, or with a `dir=` whose value mentions TMPDIR, None or
`gettempdir` (any spelling: `a or os.environ.get("TMPDIR")`, `get("TMPDIR", "/tmp")`,
`(None)`). The file is
ROOTED by a code line (not a comment) that imports tests/lib/pcrec_tmproot
(the one rooting helper: sets tempfile.tempdir AND os.environ["TMPDIR"]), sets
`tempfile.tempdir =`, or names PCREC_TMPDIR.

SCOPE.  Every file under tests/, scripts/, memfn/, tools/ and examples/ that
is *.sh, *.py, *.test, or has no extension and a sh/bash/dash/python shebang;
and, for the BARE rule only (make exports TMPDIR), every Makefile/*.mk in the
root and those directories and every .github/ *.yml. The census prints
"scanned N files, M sites, K C files" (M counts mktemp mentions, comments included; C files are counted apart
from N); no file scanned, a count under the optional floors
(argv 3, 4, and 5 for K) or an allowlist row whose file is gone or has no hit is an error.
Every position named above is plant-tested by
tests/lib/run_gen_timeout_tests.sh section 8 (one by one, and the whole
scanner was mutation-tested against the same plants at r178b; the harness is not in the tree).

BLIND SPOTS (a floor, not a proof; 0 instances in the tree today): a mktemp
reached through eval, xargs, `bash -c` text assembled from variables, a
function name or alias; a command prefix not listed above (`command`, `nice`,
`timeout`, `coproc`, a `case` arm pattern); a hard-coded `/tmp/...` path that
is not a mktemp (surveyed separately by `grep -rn '/tmp' tests scripts`);
python aliases other than `import tempfile as X` / `from tempfile import`
(`mk = tempfile.mkdtemp`, getattr); a rooting line that is conditional or in a
subshell/function (it counts); a rooting path built from variables (not
resolved, assumed fine); sourced library files (no `$0` of their own), which
the allowlist covers with a reason; a python `dir=NAME` is accepted whatever
NAME holds; a C temp call reached through a macro or a function pointer.

Usage: scan_bare_tmp.py ROOT ALLOWLIST [MIN_FILES [MIN_SITES [MIN_C_FILES]]]
Exit 1 on any hit, 2 on a bad allowlist row / stale row / empty or under-floor
census. ALLOWLIST rows: <relpath><TAB><reason>; no reason = error; the goal is
EMPTY.
"""
import os
import re
import sys

root, allow_path = sys.argv[1], sys.argv[2]
min_files = int(sys.argv[3]) if len(sys.argv) > 3 else 1
min_sites = int(sys.argv[4]) if len(sys.argv) > 4 else 0
min_c = int(sys.argv[5]) if len(sys.argv) > 5 else 0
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

CMDPOS = (r'(?:^|[;&|!{`]|(?<![=+$])\(|\$\(|'
          r'\b(?:then|do|else|if|elif|while|until|time|exec)\b)\s*'
          r'(?:env\s+(?:-\S+\s+)*)?(?:[A-Za-z_]\w*=[^\s(`]*\s+)*')
MKTEMP = re.compile(CMDPOS + r'mktemp\b([^;|&`)\n]*)')
ROOTING_SH = re.compile(r'(?:^\s*|[;&|]\s*|\$\(\s*|\bthen\s+|\bdo\s+)(?:\.|source)\s+(\S.*tmpdir\.sh)')
DIRNAME_REL = re.compile(r'^"?\$\(dirname\s+"?\$(?:0|\{BASH_SOURCE\[0\](?::-\$0)?\})"?\)((?:/[^"\s;]*)?/(?:keep_)?tmpdir\.sh)')
PYNAMES = r'(?:mkdtemp|mkstemp|mktemp|TemporaryDirectory|NamedTemporaryFile|TemporaryFile|SpooledTemporaryFile)'
PYROOT = re.compile(r'\bimport\s+pcrec_tmproot\b|^\s*from\s+pcrec_tmproot\b|tempfile\.tempdir\s*=|PCREC_TMPDIR')
DIRKW = re.compile(r'\bdir\s*=(?!=)')
BADDIRVAL = re.compile(r'TMPDIR|\bNone\b|gettempdir')
C_NOCODE = re.compile(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'', re.S)
C_TMPCALL = re.compile(r'\b(?:tmpfile(?:64)?|tmpnam(?:_r)?|tempnam)\s*\(')


def code(line):
    s = line.strip()
    if s.startswith("#"):
        return ""
    m = re.search(r'\s#', line)
    if m and not re.search(r'["\']', line[m.end():]):
        line = line[:m.start()]
    return line


def dir_value(rest):
    """The text of a `dir=` argument: from after the `=` to the comma / closing paren that ends it."""
    depth, out = 0, []
    for ch in rest:
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
            if depth < 0:
                break
        elif ch == "," and depth == 0:
            break
        out.append(ch)
    return "".join(out)


def tmp_value(v):
    """True when the root value v (a -p argument or a template) is built from TMPDIR or /tmp:
    `$TMPDIR`, any `${TMPDIR<op>...}` expansion, a `${VAR<op>DEFAULT}` whose DEFAULT is (recursively),
    or a literal path under /tmp."""
    v = v.strip('"\'')
    m = re.match(r'\$\{(\w+)', v)
    if m:
        if m.group(1) == "TMPDIR":
            return True
        d = re.match(r'\$\{\w+:?[-=+?](.*)', v)
        if not d:
            return False
        return tmp_value(d.group(1))    # only the default's start is read, so text after its closing brace is harmless
    if v.startswith("$"):
        return re.match(r'\$TMPDIR\b', v) is not None
    return v.startswith("/tmp")


def sh_sites(text):
    """yield (lineno, col, text, why) for each command-position mktemp that is wrong however the file is
    rooted (why = BARE_WHY / REL_WHY) or needs the file rooted (why = None)."""
    for no, line in enumerate(text.split("\n"), 1):
        c = code(line)
        for m in MKTEMP.finditer(c):
            words, skip = [], False
            for w in m.group(1).split():    # redirections are not operands
                if skip:
                    skip = False
                elif re.match(r'\d*[<>]', w):
                    skip = re.match(r'\d*[<>]+$', w) is not None
                else:
                    words.append(w)
            pval, own, i, plain, tflag, dry = None, False, 0, [], False, False
            while i < len(words):
                w = words[i]
                if w.startswith("--tmpdir="):
                    pval, own = w[len("--tmpdir="):], True
                elif w == "--tmpdir":
                    pval, own = "$TMPDIR", True    # bare --tmpdir means TMPDIR
                elif re.match(r'-[A-Za-z]*p.+$', w):    # attached value: -p"$r", -dp/var/tmp/x
                    pval, own = re.match(r'-[A-Za-z]*?p(.+)$', w).group(1), True
                elif re.match(r'-[A-Za-z]*p$', w) and i + 1 < len(words):
                    pval, own, i = words[i + 1], True, i + 1
                elif w == "--suffix":
                    i += 1      # its argument is not a template
                elif w.startswith("#"):
                    break       # a trailing comment code() kept (it holds a quote)
                elif not w.startswith("-"):
                    plain.append(w)
                if re.match(r'-[A-Za-oq-z]*t', w):
                    tflag = True
                if re.match(r'-[A-Za-oq-z]*u|--dry-run$', w):
                    dry = True
                i += 1
            if not own and not dry and (tflag or not plain):
                yield no, m.start(), m.group(0).strip(), BARE_WHY
                continue
            if not own and not dry and plain and not re.match(r'[$/]', plain[0].strip('"\'')):
                yield no, m.start(), m.group(0).strip(), REL_WHY
                continue
            if own and not tmp_value(pval):
                continue
            if own:
                yield no, m.start(), m.group(0).strip(), None
                continue
            tpl = plain[0].strip('"\'') if plain else ""
            if tpl.startswith("$") and not tmp_value(tpl):
                continue
            yield no, m.start(), m.group(0).strip(), None


BARE_WHY = "bare mktemp: a Mac ignores TMPDIR without a template"
REL_WHY = "relative mktemp template: it writes in the current directory"
ROOT_WHY = "no scripts/tmpdir.sh rooting before it"
C_WHY = "writes under /tmp whatever TMPDIR says: mkstemp under $TMPDIR"


def hits_sh(text, path):
    rooted_at, missing = None, None
    for no, line in enumerate(text.split("\n"), 1):
        c = code(line)
        m = ROOTING_SH.search(c)
        if m:
            rooted_at = (no, m.start())
            d = DIRNAME_REL.match(m.group(1))
            if d and not os.path.exists(os.path.normpath(os.path.join(os.path.dirname(path), "." + d.group(1)))):
                missing = (no, "sources a missing tmpdir.sh (" + m.group(1).strip() + ")")
            break
    out = [(no, s, why or ROOT_WHY) for no, col, s, why in sh_sites(text)
           if why or rooted_at is None or (no, col) < rooted_at]
    if missing and not out:
        out.append(missing + (ROOT_WHY,))
    return out


def hits_py(text):
    mods, names = {"tempfile"}, set()
    for line in text.split("\n"):
        c = code(line)
        for m in re.finditer(r'\bimport\s+tempfile\s+as\s+(\w+)', c):
            mods.add(m.group(1))
        m = re.match(r'\s*from\s+tempfile\s+import\s+(.*)', c)
        if m:
            names.update(re.findall(PYNAMES, m.group(1)))
    if any(PYROOT.search(code(ln)) for ln in text.split("\n")):
        return []
    alt = r'\b(?:' + "|".join(re.escape(x) for x in sorted(mods)) + r')\.' + PYNAMES + r'\s*\('
    if names:
        alt += r'|(?<![\w.])(?:' + "|".join(sorted(names)) + r')\s*\('
    site = re.compile(alt)
    out = []
    for no, line in enumerate(text.split("\n"), 1):
        c = code(line)
        for m in site.finditer(c):
            rest = c[m.end():]
            d = DIRKW.search(rest)
            if d and not BADDIRVAL.search(dir_value(rest[d.end():])):
                continue
            out.append((no, m.group(0), ROOT_WHY))
    return out


def hits_c(text):
    bare = C_NOCODE.sub(lambda m: " " + "\n" * m.group(0).count("\n"), text)
    return [(no, m.group(0), C_WHY) for no, line in enumerate(bare.split("\n"), 1)
            for m in C_TMPCALL.finditer(line)]


def kind_of(f, path):
    if f.endswith((".sh", ".test")):
        return "sh"
    if f.endswith(".py"):
        return "py"
    if "." in f:
        return None
    try:
        with open(path, "rb") as fh:
            first = fh.readline(200).decode("utf-8", "replace")
    except OSError:
        return None
    if not first.startswith("#!"):
        return None
    if re.search(r'\bpython', first):
        return "py"
    if re.search(r'\b(?:sh|bash|dash|zsh)\b', first):
        return "sh"
    return None


def candidates():
    """yield (path, kind) for every file in scope; kind "mk" = the BARE rule only."""
    for f in sorted(os.listdir(root)) if os.path.isdir(root) else []:
        if f == "Makefile" or f.endswith(".mk"):
            yield os.path.join(root, f), "mk"
    for top in ("tests", "scripts", "memfn", "tools", "examples", ".github", "cli", "src", "lib"):
        for dp, dn, fn in os.walk(os.path.join(root, top)):
            dn[:] = [d for d in dn if d not in ("worktrees", ".git", "build")]
            for f in sorted(fn):
                p = os.path.join(dp, f)
                if os.path.islink(p) or not os.path.isfile(p):
                    continue
                if f.endswith((".c", ".h")):
                    yield p, "c" if top not in ("scripts", "examples", ".github") else None
                elif top in ("cli", "src", "lib"):
                    continue
                elif top == ".github":
                    yield p, "mk" if f.endswith((".yml", ".yaml")) else None
                elif f == "Makefile" or f.endswith(".mk"):
                    yield p, "mk"
                else:
                    yield p, kind_of(f, p)


bad, nfiles, nsites, ncfiles, hit_rels = 0, 0, 0, 0, set()
for p, kind in candidates():
    if kind is None:
        continue
    rel = os.path.relpath(p, root)
    try:
        text = open(p, encoding="utf-8", errors="replace").read()
    except OSError:
        continue
    if kind == "c":
        ncfiles += 1
    else:
        nfiles += 1
        nsites += len(re.findall(r'\b' + PYNAMES + r'\s*\(', text)) if kind == "py" else len(re.findall(r'\bmktemp\b', text))
    if kind == "c":
        hs = hits_c(text)
    elif kind == "py":
        hs = hits_py(text)
    elif kind == "mk":
        hs = [(no, s, why) for no, _, s, why in sh_sites(text) if why]
    else:
        hs = hits_sh(text, p)
    if hs:
        hit_rels.add(rel)
    if hs and rel not in allow:
        bad += 1
        for h in (hs if os.environ.get("SCAN_ALL") else hs[:1]):
            print("scan_bare_tmp: %s:%d: %s (%s)" % ((rel,) + h))
stale = [k for k in allow if k not in hit_rels]
for k in stale:
    print("scan_bare_tmp: allowlist row has no hit (file gone or now clean): " + k)
if nfiles < max(min_files, 1) or nsites < min_sites or ncfiles < min_c:
    print("scan_bare_tmp: census too small: scanned %d files, %d sites, %d C files (floors %d, %d, %d)"
          % (nfiles, nsites, ncfiles, max(min_files, 1), min_sites, min_c))
    sys.exit(2)
if stale:
    sys.exit(2)
if not bad:
    print("scan_bare_tmp: scanned %d files, %d sites, %d C files" % (nfiles, nsites, ncfiles))
sys.exit(1 if bad else 0)

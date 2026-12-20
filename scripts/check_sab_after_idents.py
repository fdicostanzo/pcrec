#!/usr/bin/env python3
"""AFTER-text identifier lint (lane mechrot, class A of the 2026-12-09/10 mech-rot finds).

Why: scripts/m6read_check_sab_anchors.py proves a mech row's BEFORE text occurs in its
SAB_FILE, never that the PLANTED tree still builds. S222's AFTER called `dfa_needs_seed`
after u3s1 renamed it `pcrec_dfa_needs_seed`; BEFORE still matched, the anchor check stayed
green, and only a cloud mech run read ANOMALY (BUILD-FAILED).

THE RULE (stated so its blind spots can be read): for every row whose SAB_FILE (or
SAB_FILE2) is a C source/header (.c/.h), every identifier the row's AFTER adds that its
BEFORE lacks, in one of three positions, must occur in the code (comments and string
literals stripped) of some .c/.h under src/ lib/ cli/ memfn/src/ shared/:
  - a CALLEE         name(
  - a MACRO/ENUM     ALL_CAPS name of 4+ characters
  - a FIELD          after -> or after a `.` that follows an identifier, `]` or `)`
A site's names are also known if they occur in that site's OWN file (SAB_FILE / SAB_FILE2,
comments and strings stripped), since the plant edits that file and sees its names.
Exempt: a name the AFTER itself defines (a function definition `name(...) {`, a `#define`,
an enum/struct/typedef tag, or a declaration of a local `type name`), a C keyword, and a
short list of libc/builtin names (LIBC below).

BLIND SPOTS (deliberate; a compile of the AFTER is the only complete check, and runs in
the cloud/full mech sweep): (1) a RENAMED TYPE or a local VARIABLE (not a callee, macro
or field) is not read; (2) a name that still exists SOMEWHERE in the tree passes even if
it is not visible from the row's file (no include-graph walk); (3) a name that exists but
whose MEANING or ARITY moved passes (S1077's old plant: `PCREC_ENTRY_SEARCH` still
existed, but the entry row changed which function name the body took, so the plant
compiled to a duplicate definition -- this lint cannot see that class); (4) a plant
whose target is not .c/.h (a shell/python row) is not read.

Modes: (none) lint every row of tests/mech/sabotages. --row FILE lint one row file (the
way the old S222/S1077 texts are shown red). --selftest: synthetic rows, red and green.
Exit 0 green, 1 flagged, 2 cannot read."""
import importlib.util, os, re, sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SABDIR = os.path.join(HERE, "tests/mech/sabotages")
SRC_DIRS = ["src", "lib", "cli", "memfn/src", "shared"]

KEYWORDS = set("""auto break case char const continue default do double else enum extern float
for goto if inline int long register restrict return short signed sizeof static struct switch
typedef union unsigned void volatile while _Bool _Alignof _Alignas _Atomic _Generic _Noreturn
_Static_assert _Thread_local typeof __typeof__ asm __asm__ __attribute__ __extension__
defined NULL EOF true false bool""".split())
# libc / compiler builtins / intrinsics a plant may use without the tree naming them.
LIBC = set("""memcpy memmove memset memcmp memchr strlen strcmp strncmp strchr strstr strcpy strncpy
malloc calloc realloc free abort exit printf fprintf snprintf sprintf puts putchar fputs fputc
getenv assert abs labs llabs qsort bsearch isalpha isdigit isspace isalnum toupper tolower
fopen fclose fread fwrite fflush stderr stdout stdin
SIZE_MAX UINT8_MAX UINT16_MAX UINT32_MAX UINT64_MAX INT_MAX INT_MIN INT32_MAX INT64_MAX LONG_MAX
UINT_MAX ULONG_MAX CHAR_BIT NDEBUG EXIT_FAILURE EXIT_SUCCESS RAND_MAX
__builtin_expect __builtin_unreachable __builtin_ctz __builtin_clz __builtin_ctzll
__builtin_clzll __builtin_popcount __builtin_popcountll __builtin_memcpy __builtin_trap
__builtin_prefetch __builtin_constant_p""".split())

COMMENT_STR = re.compile(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\'', re.S)


def strip(text):
    """Comments and string/char literals replaced by a space (newlines kept)."""
    return COMMENT_STR.sub(lambda m: re.sub(r'[^\n]', ' ', m.group(0)) if m.group(0).startswith('/') else ' ', text)


def strip_row(text):
    """strip() for a ROW's text, which may start or end INSIDE a comment (the opener or
    closer is outside the anchor): after the ordinary strip, lines that begin with ` * `
    are comment continuation and are blanked too. Never used on tree files (`*p = 1;`)."""
    return re.sub(r'(?m)^[ \t]*\*(?!/)[^\n]*', ' ', strip(text))


CALLEE = re.compile(r'(?<![\w.>])([A-Za-z_]\w*)\s*\(')
CALLEE_ANY = re.compile(r'\b([A-Za-z_]\w*)\s*\(')
MACRO = re.compile(r'\b([A-Z][A-Z0-9_]{3,})\b')
FIELD = re.compile(r'(?:->|(?<=[\w\]\)])\.)\s*([A-Za-z_]\w*)')
IDENT = re.compile(r'[A-Za-z_]\w*')


def tree_idents(root):
    known = set()
    for d in SRC_DIRS:
        for dp, _dn, fns in os.walk(os.path.join(root, d)):
            for fn in fns:
                if fn.endswith((".c", ".h")):
                    try:
                        known.update(IDENT.findall(strip(open(os.path.join(dp, fn), errors="replace").read())))
                    except OSError:
                        pass
    return known


def self_defined(after):
    """Names the AFTER itself introduces."""
    d = set()
    d.update(re.findall(r'^\s*#\s*define\s+([A-Za-z_]\w*)', after, re.M))
    d.update(m for m in re.findall(r'\b([A-Za-z_]\w*)\s*\([^;{}]*\)\s*\{', after))
    d.update(re.findall(r'\b(?:struct|union|enum)\s+([A-Za-z_]\w*)', after))
    d.update(re.findall(r'\}\s*([A-Za-z_]\w*)\s*;', after))
    # enumerators and `type name` / `type *name` declarations (locals, fields, params)
    d.update(re.findall(r'\b(?:[A-Za-z_]\w*)\s+\**\s*([A-Za-z_]\w*)\s*(?:[=;,\[\)]|$)', after))
    return d


def new_names(before, after):
    b, a = strip_row(before), strip_row(after)
    bset = set(IDENT.findall(b))
    out = []
    own = self_defined(a)
    for rx, kind in ((CALLEE_ANY, "callee"), (MACRO, "macro"), (FIELD, "field")):
        for n in rx.findall(a):
            if n in bset or n in KEYWORDS or n in LIBC or n in own:
                continue
            out.append((n, kind))
    seen, uniq = set(), []
    for n, k in out:
        if n not in seen:
            seen.add(n)
            uniq.append((n, k))
    return uniq


def row_sites(path):
    """[(file, before, after)] for the row's site 1 and site 2, via the anchor tool's own reader."""
    spec = importlib.util.spec_from_file_location("sabanchors", os.path.join(HERE, "scripts/m6read_check_sab_anchors.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    why, p = mod.read_row(path)
    if why:
        return why, None
    # parts: FILE BEFORE COUNT FILE2 BEFORE2 COUNT2 AFTER AFTER2 SUITES
    sites = []
    if p[0].strip():
        sites.append((p[0].strip(), p[1], p[6]))
    if len(p) > 4 and p[3].strip():
        sites.append((p[3].strip(), p[4], p[7]))
    return None, sites


_FILE_CACHE = {}


def file_idents(root, f):
    """Identifiers of one site file (comments/strings stripped), read once per path."""
    full = os.path.join(root, f)
    if full not in _FILE_CACHE:
        try:
            _FILE_CACHE[full] = set(IDENT.findall(strip(open(full, errors="replace").read())))
        except OSError:
            _FILE_CACHE[full] = set()
    return _FILE_CACHE[full]


def lint_row(path, known, root=HERE):
    """list of (file, name, kind) flagged; or (None, why) when unreadable."""
    why, sites = row_sites(path)
    if why:
        return None, why
    flagged = []
    for f, before, after in sites:
        if not f.endswith((".c", ".h")):
            continue
        own_file = file_idents(root, f)
        for n, k in new_names(before, after):
            if n not in known and n not in own_file:
                flagged.append((f, n, k))
    return flagged, None


def selftest():
    known = {"y", "pcrec_dfa_needs_seed", "good_fn", "RX_GOOD", "field_a", "state"}
    cases = [
        ("renamed callee",        "x();",      "if (dfa_needs_seed(fd)) y();",   [("dfa_needs_seed", "callee")]),
        ("existing callee",       "x();",      "if (pcrec_dfa_needs_seed(fd)) y();", []),
        ("vanished macro",        "x;",        "x = RX_GONE_FLAG;",              [("RX_GONE_FLAG", "macro")]),
        ("vanished field",        "x;",        "x = p->gone_field;",             [("gone_field", "field")]),
        ("existing field",        "x;",        "x = p->field_a;",                []),
        ("callee only in before", "gone(1);",  "gone(2);",                       []),
        ("plant-defined helper",  "x;",        "static int helper(int a) { return a; }\nx = helper(1);", []),
        ("in comment/string",     "x;",        '/* gone_fn(1) */ puts("gone_fn(2)");', []),
        ("libc",                  "x;",        "memcpy(a, b, 1);",               []),
    ]
    bad = 0
    # per-site file text: a name only in the row's own file is known; absent from it, flagged
    site_text = "enum { K_RUN, K_STOP };"
    site_known = known | set(IDENT.findall(strip(site_text)))
    cases += [
        ("name only in own file",  "x;", "x = K_RUN;",  [], site_known),
        ("name absent from file",  "x;", "x = K_GONE;", [("K_GONE", "macro")], site_known),
    ]
    for case in cases:
        name, b, a, want = case[:4]
        kn = case[4] if len(case) > 4 else known
        got = [(n, k) for n, k in new_names(b, a) if n not in kn]
        ok = got == want
        print("selftest %-26s %s%s" % (name, "ok" if ok else "FAIL", "" if ok else "  got %r want %r" % (got, want)))
        bad += not ok
    print("after-ident selftest: %d cases, %d failed" % (len(cases), bad))
    return bad != 0


def main(argv):
    if argv[:1] == ["--selftest"]:
        return 1 if selftest() else 0
    root = HERE
    if argv[:1] == ["--root"] and len(argv) >= 2:
        root, argv = os.path.abspath(argv[1]), argv[2:]
    known = tree_idents(root)
    if len(known) < 1000:
        print("after-ident lint: CANNOT READ: only %d identifiers in the tree" % len(known))
        return 2
    if argv[:1] == ["--row"] and len(argv) == 2:
        rows = [argv[1]]
    elif not argv:
        rows = [os.path.join(root, "tests/mech/sabotages", f) for f in sorted(os.listdir(os.path.join(root, "tests/mech/sabotages"))) if f.endswith(".sh")]
    else:
        print("usage: check_sab_after_idents.py [--root DIR] [--selftest | --row FILE]")
        return 2
    bad, unread, nc = [], [], 0
    for r in rows:
        fl, why = lint_row(r, known, root)
        if fl is None:
            unread.append((os.path.basename(r), why))
            continue
        nc += 1
        bad += [(os.path.basename(r),) + t for t in fl]
    print("after-ident lint: %d rows read, %d tree identifiers" % (nc, len(known)))
    if unread:
        print("UNREADABLE ROWS: %d" % len(unread))
        for n, w in unread[:20]:
            print("  %s: %s" % (n, w))
    if bad:
        print("AFTER NAMES ABSENT FROM THE TREE: %d (the plant would not compile, or names something deleted)" % len(bad))
        for n, f, nm, k in bad:
            print("  %s: %s %s (in %s)" % (n, k, nm, f))
    return 1 if (bad or unread) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

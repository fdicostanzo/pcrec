#!/usr/bin/env python3
"""tests/core/alloc_calls_check.py -- analyze/ asks for memory in ONE place (K250).

  alloc_calls_check.py ROOT

libpcrec routes every failed allocation through its context; `pcrec-analyze`
links none of it, so its allocator is `xmalloc` and its siblings
(analyze/count.c), which end the run when one fails. A call that can allocate,
anywhere else in analyze/ or shared/, is one whose failure nobody asks about.
Each function of ALLOCATOR makes exactly one such call and passes it through
`checked`; no other place makes any. What this cannot see: that the run then
ends rightly; that is tests/findings/analyzer_alloc.py's, which makes the
calls fail. Exit 1 on any finding.
"""
import glob, os, re, sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # `-I` leaves it out
from file_calls_check import blank, functions

CALL = re.compile(r"(?<![\w.>])((?:__builtin_|__libc_|__)?"
                  r"(?:malloc|calloc|realloc|reallocarray|strdup|strndup|aligned_alloc|"
                  r"memalign|posix_memalign|valloc|pvalloc|mmap|mremap|brk|sbrk|"
                  r"asprintf|vasprintf|getline|getdelim|open_memstream|open_wmemstream|fmemopen|tmpfile|"
                  r"realpath|canonicalize_file_name|scandir|wcsdup))\b")
SCAN_M = re.compile(r"%(?:\d+\$)?\d*ml?[sScC\[]")   # a scanf conversion that allocates; read before blanking
ALLOCATOR = {("analyze/count.c", f) for f in ("xmalloc", "xcalloc", "xrealloc", "xstrdup")}
USE = re.compile(r"(?<![\w.>])(xmalloc|xcalloc|xrealloc|xstrdup)\s*\(")
DIRS = ("analyze", "shared")
MIN_USES = 30   # measured 36 (2026-12-24); far fewer means the scan is broken


def scan(name, text, allocator):
    """(findings, the allocator functions met, uses of the allocator) of one file."""
    bad, met, inside = [], set(), 0
    if SCAN_M.search(text):
        bad.append("%s: a `%%m` conversion allocates (K250)" % name)
    text = blank(text)
    for fn, at, body in functions(text):
        calls = CALL.findall(body)
        inside += len(calls)
        if (name, fn) in allocator:
            met.add((name, fn))
            if len(calls) != 1 or "checked(%s(" % calls[0] not in body:
                bad.append("%s:%d: %s is the allocator and must make one allocation, inside checked()"
                           % (name, at + 1, fn))
        elif calls:
            bad.append("%s:%d: %s calls %s: analyze/ allocates through xmalloc and its siblings (K250)"
                       % (name, at + 1, fn, ", ".join(calls)))
    outside = len(CALL.findall(text)) - inside
    if outside:
        bad.append("%s: %d allocation name(s) outside any function this scan reads" % (name, outside))
    return bad, met, sum(len(USE.findall(body)) for _, _, body in functions(text))


def self_test():
    ok = "void *xmalloc(int n)\n{\n    return checked(malloc(n));\n}\n"
    raw = "static int f(void)\n{\n    char *p = malloc(4);   /* malloc(1) */\n    return !p;\n}\n"
    one = {("a.c", "xmalloc")}
    return (scan("a.c", ok, one)[0] == [] and len(scan("a.c", ok, {})[0]) == 1
            and len(scan("a.c", raw, {})[0]) == 1
            and len(scan("a.c", ok.replace("checked(malloc(n))", "malloc(n)"), one)[0]) == 1
            and len(scan("a.c", "#define D(s) strdup(s)\n", {})[0]) == 1
            and len(scan("a.c", "static void *(*f)(size_t) = malloc;\n", {})[0]) == 1
            and all(len(scan("a.c", raw.replace("malloc(4)", c), {})[0]) == 1
                    for c in ("valloc(4)", "__builtin_malloc(4)", "__libc_malloc(4)", "memalign(8, 4)"))
            and len(scan("a.c", raw.replace("malloc(4)", 'sscanf(s, "%d %ms", &n, &q)'), {})[0]) == 1
            and scan("a.c", raw.replace("malloc(4)", 'fmt("%d %s%m")'), {})[0] == []
            and scan("a.c", "static int f(void)\n{\n    return !xmalloc(1);\n}\n", {})[2] == 1)


def main():
    root = sys.argv[1]
    if not self_test():
        print("FAIL: alloc_calls_check: the self-test's cases are not told apart")
        return 1
    bad, met, uses = [], set(), 0
    for d in DIRS:
        for path in sorted(glob.glob(os.path.join(root, d, "**", "*.[ch]"), recursive=True)):
            with open(path, encoding="utf-8") as f:
                b, m, u = scan(os.path.relpath(path, root), f.read(), ALLOCATOR)
            bad += b
            met |= m
            uses += u
    bad += ["%s: %s is named as the allocator and was not found" % k for k in sorted(ALLOCATOR - met)]
    if uses < MIN_USES:
        bad.append("only %d uses of the allocator found (floor %d): the scan is broken" % (uses, MIN_USES))
    for b in bad:
        print("FAIL: alloc_calls_check: " + b)
    if not bad:
        print("PASS: alloc_calls_check: %d allocations in analyze/ and shared/, all through the %d "
              "functions that check them (%d uses)" % (len(met), len(ALLOCATOR), uses))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""tests/core/file_calls_check.py -- a file call or a read that FAILED is never an answer about the file.

  file_calls_check.py ROOT

A stat that failed for want of memory (K226), or of a free descriptor, or of
permission (K234), read as "no such file" sends a search on
to another file of the same name, which is then compiled with exit 0 (review
r318 F3). So a call below that can fail is answered through `pcrec_ks_there`
(src/core/ksrc.h). A function asks at least once per file call it makes, or it
is in NEED_NOT with the reason. A function of file_call_fallbacks.tsv makes exactly
one, so that its exemption covers no second call, and is called from exactly the
places its row counts, so that no lookup borrows it (review r331 K4). What this cannot see: that the answer is then
used rightly; that is tests/core/alloc_check.c's and cli_alloc_check.py's, which
make the calls fail.

A READ that failed looks like the end of the file (K239), so a function that
reads asks `ferror` after its last read. That is a text rule: it does not see
whether the answer is used, is asked before the stream is closed, or is about
the same stream; tests/findings/run_analyzer_tests.py (K239) runs the
analyzer's reads that fail. analyze/ and shared/ are scanned too:
they link no pcrec_ks_there, and no file there stands in for another, so the
one place analyze/ opens a file is in NEED_NOT. Exit 1 on any finding.
"""
import glob, os, re, sys

CALL = re.compile(r"(?<![\w.>])(stat|lstat|fstat|fstatat|access|faccessat|open|openat|opendir|"
                  r"fdopendir|readdir|scandir|realpath|readlink|fopen|freopen|fdopen|statx|faccessat2|eaccess|"
                  r"euidaccess|canonicalize_file_name|readlinkat|glob|ftw|nftw|fts_open)\s*\(")
READ = re.compile(r"(?<![\w.>])(fread|fgetc|getc|getchar|fgets|gets|getline|getdelim|fscanf|scanf|getw|fgetwc|"
                  r"(?:fread|fgetc|getc|getchar|fgets)_unlocked|read|pread|readv|recv|mmap)\s*\(")
ASKS_READ = re.compile(r"(?<![\w.>])ferror\s*\(")
ASK = re.compile(r"\bpcrec_ks_there\s*\(")
SAYS = "its message is strerror's, which names the cause, and the run ends there"
NEED_NOT = {
    ("cli/main.c", "write_in_place"): SAYS,
    ("cli/main.c", "file_equals"): SAYS,
    ("cli/main.c", "write_file"): SAYS,
    ("cli/main.c", "read_whole_file"): SAYS,
    ("cli/main.c", "harness_measures_load"): "a test build's lever: refused, and no other file is tried",
    ("analyze/count.c", "read_whole_file"): "each caller says strerror's reason, and the run ends there",
}
DIRS = ("src", "cli", "analyze", "shared")
MIN_CALLS = 14   # measured 21 (2026-12-24); far fewer means the scan is broken
MIN_READS = 7    # measured 9 (2026-12-24)


def blank(text):
    """Comments and literals blanked, line breaks kept."""
    pat = r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])*\''
    return re.sub(pat, lambda m: re.sub(r"[^\n]", " ", m.group(0)), text, flags=re.S)


def functions(text):
    """(name, first line, body) of each function: a body is `{` to `}` in column 0."""
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        if lines[i].rstrip() == "{":
            j = i
            while j < len(lines) and lines[j].rstrip() != "}":
                j += 1
            k = i - 1
            while k > 0 and lines[k - 1].strip() and not re.search(r"[;}]\s*$", lines[k - 1]):
                k -= 1
            m = re.search(r"(\w+)\s*\(", " ".join(lines[k:i]))
            yield (m.group(1) if m else "?"), i, "\n".join(lines[i:j])
            i = j
        i += 1


def scan(name, text, need_not):
    """(findings, number of file calls, of reads, the NEED_NOT rows used) of one file."""
    text = blank(text)
    bad, used, inside, rinside = [], set(), 0, 0
    for fn, at, body in functions(text):
        n, asks = len(CALL.findall(body)), len(ASK.findall(body))
        inside += n
        reads = [m.end() for m in READ.finditer(body)]
        rinside += len(reads)
        if reads and not ASKS_READ.search(body, reads[-1]):
            bad.append("%s:%d: %s reads a file and does not ask ferror after its last read: a read that "
                       "failed is taken for the end of the file" % (name, at + 1, fn))
        if not n:
            continue
        if (name, fn) in need_not:
            used.add((name, fn))
        elif asks < n:
            bad.append("%s:%d: %s makes %d file call(s) and asks pcrec_ks_there %d time(s)"
                       % (name, at + 1, fn, n, asks))
    calls = len(CALL.findall(text))
    if calls != inside:
        bad.append("%s: %d file call(s) outside any function this scan reads" % (name, calls - inside))
    reads = len(READ.findall(text))
    if reads != rinside:
        bad.append("%s: %d read(s) outside any function this scan reads" % (name, reads - rinside))
    return bad, calls, reads, used


def self_test():
    asks = "static int f(void)\n{\n    return pcrec_ks_there(stat(p, &s) == 0);\n}\n"
    plain = "static int f(void)\n{\n    struct stat s;   /* stat(p) */\n    return stat(p, &s);\n}\n"
    loop = "static int r(FILE *f)\n{\n    while (getc(f) != EOF) n++;\n    return %s;\n}\n"
    return (scan("a.c", loop % "ferror(f)", {})[0] == [] and len(scan("a.c", loop % "n", {})[0]) == 1
            and len(scan("a.c", (loop % "n").replace("while", "if (ferror(f)) return 1; while"), {})[0]) == 1
            and len(scan("a.c", "#define X(f) getc(f)\n", {})[0]) == 1
            and scan("a.c", asks, {})[0] == [] and len(scan("a.c", plain, {})[0]) == 1
            and scan("a.c", plain, {("a.c", "f"): "r"})[0] == []
            and len(scan("a.c", "#define X(p) stat(p, 0)\n", {})[0]) == 1
            and calls_of(asks, "f") == 1 and calls_of(asks, "g") == 0 and calls_of(asks * 2, "f") == 2
            and callers_of(asks + "int g(void)\n{\n    return f() + x.f();  /* f() */\n}\n", "f") == 1)


def calls_of(text, fn):
    """The file calls made in the functions named `fn`."""
    return sum(len(CALL.findall(body)) for name, _, body in functions(blank(text)) if name == fn)


def callers_of(text, fn):
    """The places in function bodies that call `fn`."""
    call = re.compile(r"(?<![\w.>])%s\s*\(" % re.escape(fn))
    return sum(len(call.findall(body)) for _, _, body in functions(blank(text)))


def fallbacks(root):
    """The findings on tests/core/file_call_fallbacks.tsv."""
    bad = []
    with open(os.path.join(root, "tests/core/file_call_fallbacks.tsv"), encoding="utf-8") as f:
        rows = [r.rstrip("\n").split("\t") for r in f if r.strip() and r[0] != "#"]
    for name, fn, callers, _reason in rows:
        with open(os.path.join(root, name), encoding="utf-8") as f:
            text = f.read()
        n, c = calls_of(text, fn), callers_of(text, fn)
        if n != 1:
            bad.append("%s: %s is in file_call_fallbacks.tsv and makes %d file calls, not 1" % (name, fn, n))
        if str(c) != callers:
            bad.append("%s: %s is called from %d places and its row in file_call_fallbacks.tsv says %s: does the "
                       "new caller look a file up? then it may not use the fallback" % (name, fn, c, callers))
    return bad


def main():
    root = sys.argv[1]
    if not self_test():
        print("FAIL: file_calls_check: the self-test's cases are not told apart")
        return 1
    bad, calls, reads, used = [], 0, 0, set()
    for d in DIRS:
        for path in sorted(glob.glob(os.path.join(root, d, "**", "*.[ch]"), recursive=True)):
            with open(path, encoding="utf-8") as f:
                b, n, r, u = scan(os.path.relpath(path, root), f.read(), NEED_NOT)
            bad += b
            calls += n
            reads += r
            used |= u
    bad += ["%s: %s is in NEED_NOT and makes no file call" % k for k in NEED_NOT if k not in used]
    bad += fallbacks(root)
    if calls < MIN_CALLS:
        bad.append("only %d file calls found (floor %d): the scan is broken" % (calls, MIN_CALLS))
    if reads < MIN_READS:
        bad.append("only %d reads found (floor %d): the scan is broken" % (reads, MIN_READS))
    for b in bad:
        print("FAIL: file_calls_check: " + b)
    if not bad:
        print("PASS: file_calls_check: %d file calls, each asked through pcrec_ks_there but %d functions' "
              "with their reasons; %d reads, each function's failure asked for" % (calls, len(NEED_NOT), reads))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

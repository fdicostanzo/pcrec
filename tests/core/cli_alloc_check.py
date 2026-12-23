#!/usr/bin/env python3
"""tests/core/cli_alloc_check.py -- [K99] the COMMAND LINE's half of "a listing
out of memory is diagnosed".

  cli_alloc_check.py BIN WORKDIR

BIN is cli/main.c linked with the injected library and cli_alloc_shim.c. Each
allocation of each row's run is failed in turn. A trial must end with exit 1
and a message (exit 0 only with the whole text), never a signal, never a short
listing and never an empty quoted value. Each row
names a text that some trial must print, so it cannot pass without reaching
the path it is here for. Exit 1 on any failure.
"""
import os, subprocess, sys

NOMEM = "out of memory building this listing"
HIDDEN = "a value not shown: out of memory"
CALLOUTS = ('target t = one\ntarget u = two\n\npattern a(?C1)b(?C2)c\nname one\nfeatures all\n\n'
            'pattern x(?C3)y(?C4)z\nname two\nfeatures all\n')
FRAG = 'pattern a|b\nname f\nm "a" 0 1\n'
# where an arena of the command line's own has its failure said
CLASH = "out of memory comparing the input files' target prefixes"
SOURCE = "out of memory reading .rxt source file"
LIMIT = 4000   # no row's run allocates this often


def rows(work):
    def put(name, text):
        path = os.path.join(work, name)
        with open(path, "w") as f:
            f.write(text)
        return path
    calls = put("calls.rxt", CALLOUTS)
    bad_callout = put("callout.rxt", "pattern a\ncallout badvalue\n")
    bad_header = put("header.rxt", "code-header c badvalue\n\npattern a\n")
    out = os.path.join(work, "o.c")
    put("frag.rxt", FRAG)
    entry = put("entry.rxt", 'include "frag.rxt"\n\npattern z\nname z\n')
    clash = [put("t%d.rxt" % i, "target p = one\n\npattern a\nname one\n") for i in range(2)]
    # label, argv, the text some trial must print
    return [
        ("a library listing that is NULL", ["--list-limits"], NOMEM),
        ("the callout rows the command line collects",
         ["--features", "all", "--list-callouts", calls], NOMEM),
        ("--callout's echo", ["--callout", "bad value", "--pattern", "a", "-o", out], HIDDEN),
        ("--code-header's echo", ["--code-header", "bad value", "--pattern", "a", "-o", out], HIDDEN),
        ("a callout line's echo", ["--list-source", bad_callout], HIDDEN),
        ("a code-header line's echo", ["--list-source", bad_header], HIDDEN),
        ("--pattern-esc", ["--pattern-esc", "--pattern", '"a\\tb"', "--count-groups"],
         "--pattern-esc: out of memory"),
        ("--include-block", ["--include-block", os.path.join(work, "frag.rxt") + ":1",
                             "--count-groups", entry], SOURCE),
        ("a prefix clash", ["-o", work] + clash, CLASH),
        ("a template", ["--subst", "\\U$1\\E", "--features", "subst-extended", "-e", "utf8", "-o", "-"],
         "out of memory compiling this template"),
    ]


def run(binary, args, fail_at, work):
    """(returncode, stdout, stderr, the failed site or '')."""
    site = os.path.join(work, "site")
    with open(site, "w") as s:
        r = subprocess.run(["bash", "-c", 'exec 3>"$0"; exec "$@"', site, binary] + args,
                           env=dict(os.environ, PCREC_FAIL_AT=str(fail_at)),
                           capture_output=True, text=True, errors="replace", timeout=60)
    with open(site) as s:
        return r.returncode, r.stdout, r.stderr, s.read().strip()


def main():
    binary, work = sys.argv[1:3]
    failed = 0
    for label, args, must in rows(work):
        whole = run(binary, args, 0, work)
        bad, seen, n = [], 0, 0
        for n in range(1, LIMIT):
            rc, out, err, site = run(binary, args, n, work)
            if not site:
                break
            seen += must in err
            if rc < 0:
                bad.append("allocation %d (%s): killed by signal %d" % (n, site, -rc))
            elif rc == 0 and (out, err) != whole[1:3]:
                bad.append("allocation %d (%s): exit 0 with another text" % (n, site))
            elif rc > 1 or (rc == 1 and not err.strip()):
                bad.append("allocation %d (%s): exit %d, message %r" % (n, site, rc, err))
            elif "got ''" in err:
                bad.append("allocation %d (%s): an empty value is quoted: %r" % (n, site, err))
        if not seen:
            bad.append("no trial printed %r: the row no longer reaches its path" % must)
        for b in bad[:8]:
            print("FAIL: cli alloc: %s: %s" % (label, b))
        failed += bool(bad)
        if not bad:
            print("PASS: cli alloc: %s: %d allocations failed in turn, %d printed the expected "
                  "text" % (label, n - 1, seen))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

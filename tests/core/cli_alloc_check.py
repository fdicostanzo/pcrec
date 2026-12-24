#!/usr/bin/env python3
"""tests/core/cli_alloc_check.py -- [K99] the COMMAND LINE's half of "a listing
out of memory is diagnosed".

  cli_alloc_check.py BIN WORKDIR

BIN is cli/main.c linked with the injected library and cli_alloc_shim.c. Each
allocation of each row's run is failed in turn. A trial must end with exit 1
and a message that names memory (exit 0 only with the whole text), never a
signal, never a short listing and never an empty quoted value. Each row
names the texts that some trial must print, so it cannot pass without reaching
the paths it is here for. K234: each file call of each row is then failed in
turn with each error of FILE_ERRORS, which say nothing about whether the file is
there: exit 1 and a message that gives the error, or, for a call listed in
file_call_fallbacks.tsv, the whole answer. Exit 1 on any failure.
"""
import errno, os, subprocess, sys

FILE_ERRORS = (errno.EACCES, errno.ELOOP, errno.EIO, errno.EMFILE)

NOMEM = "out of memory building this listing"
HIDDEN = "a value not shown: out of memory"
CALLOUTS = ('target t = one\ntarget u = two\n\npattern a(?C1)b(?C2)c\nname one\nfeatures all\n\n'
            'pattern x(?C3)y(?C4)z\nname two\nfeatures all\n')
FRAG = 'pattern a|b\nname f\nm "a" 0 1\n'
# where an arena of the command line's own has its failure said
CLASH = "out of memory comparing the input files' target prefixes"
SOURCE = "out of memory reading .rxt source file"
KIT = "internal error: the memfn kit refused"   # the kit's own words for its failed allocation (K222)
LIMIT = 4000   # no row's run allocates this often


def names_memory(err, site):
    return ("out of memory" in err or "Cannot allocate memory" in err
            or ("window_ask.c" in site and KIT in err))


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
    put("deep.rxt", 'include "frag.rxt"\n\npattern b+\nname two\nm "b" 0 1\n')
    user = put("user.rxt", 'lib "deep.rxt"\n\ntarget t = one\n\npattern (?&two)x\nname one\nfeatures all\n')
    # its own lines and its fragment's resolve from the real path of the directory (`line_dir`, src/parse/rxt_source.c)
    far = put("far.rxt", 'lib "%sdeep.rxt"\n\ntarget t = one\n\npattern (?&two)x\nname one\nfeatures all\n' % ("./" * 140))
    outdir = os.path.join(work, "outdir")
    os.makedirs(outdir, exist_ok=True)
    pair = [put("u%d.rxt" % i, "target u%d = one\n\npattern a\nname one\n" % i) for i in range(2)]
    clash = [put("t%d.rxt" % i, "target p = one\n\npattern a\nname one\n") for i in range(2)]
    # label, argv, the file calls it makes (at least; 0: none), the texts some trial must print
    return [
        ("a library listing that is NULL", ["--list-limits"], 0, NOMEM),
        ("the callout rows the command line collects",
         ["--features", "all", "--list-callouts", calls], 4, NOMEM),
        ("--callout's echo", ["--callout", "bad value", "--pattern", "a", "-o", out], 0, HIDDEN),
        ("--code-header's echo", ["--code-header", "bad value", "--pattern", "a", "-o", out], 0, HIDDEN),
        ("a callout line's echo", ["--list-source", bad_callout], 2, HIDDEN),
        ("a code-header line's echo", ["--list-source", bad_header], 2, HIDDEN),
        ("--pattern-esc", ["--pattern-esc", "--pattern", '"a\\tb"', "--count-groups"], 0,
         "--pattern-esc: out of memory"),
        ("--include-block", ["--include-block", os.path.join(work, "frag.rxt") + ":1", "--count-groups", entry], 10,
         "entry.rxt:0: " + SOURCE, "frag.rxt:0: " + SOURCE, "--include-block: out of memory"),
        ("a library and its fragment", ["--features", "all", "--list-callouts", user], 15,
         "user.rxt:0: " + SOURCE, "deep.rxt:0: " + SOURCE, "frag.rxt:0: " + SOURCE),
        ("a library by a long spelling", ["--features", "all", "--list-callouts", far], 17,
         "far.rxt:0: " + SOURCE, "deep.rxt:0: " + SOURCE, "frag.rxt:0: " + SOURCE),
        ("two files into a directory", ["-o", outdir] + pair, 17,
         pair[0] + ": cannot be read: out of memory", outdir + ": cannot be read: out of memory"),
        ("a prefix clash", ["-o", work] + clash, 8, CLASH),
        ("a template", ["--subst", "\\U$1\\E", "--features", "subst-extended", "-e", "utf8", "-o", "-"], 0,
         "out of memory compiling this template"),
    ]


def run(binary, args, fail_at, work, err=0):
    """(returncode, stdout, stderr, the failed site or '')."""
    site = os.path.join(work, "site")
    with open(site, "w") as s:
        r = subprocess.run(["bash", "-c", 'exec 3>"$0"; exec "$@"', site, binary] + args,
                           env=dict(os.environ, PCREC_FAIL_AT=str(fail_at), PCREC_FAIL_ERRNO=str(err)),
                           capture_output=True, text=True, errors="replace", timeout=60)
    with open(site) as s:
        return r.returncode, r.stdout, r.stderr, s.read().strip()


def fallbacks():
    """{(file, function): 0} of file_call_fallbacks.tsv."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "file_call_fallbacks.tsv")) as f:
        return {tuple(r.split("\t")[:2]): 0 for r in f if r.strip() and r[0] != "#"}


def file_errors(binary, work):
    """(findings, trials, trials answered by a declared fallback) of the file calls failed by FILE_ERRORS."""
    bad, trials, met = [], 0, fallbacks()
    for label, args, files, *_ in rows(work):
        whole, n = run(binary, args, 0, work)[:3], 0
        for e in FILE_ERRORS:
            for n in range(1, LIMIT):
                rc, out, err, site = run(binary, args, n, work, e)
                if not site:
                    break
                trials += 1
                where, fn = site.split(" ")
                row = next((k for k in met if k[1] == fn and where.rsplit(":", 1)[0].endswith(k[0])), None)
                if row:
                    met[row] += 1
                    if (rc, out, err) != whole:
                        bad.append("%s: file call %d (%s) has a declared fallback and fails with %s: exit %d, "
                                   "message %r" % (label, n, site, errno.errorcode[e], rc, err))
                elif rc != 1 or os.strerror(e) not in err:
                    bad.append("%s: file call %d (%s) fails with %s: exit %d, message %r"
                               % (label, n, site, errno.errorcode[e], rc, err))
        if n - 1 < files or (n - 1 and not files):
            bad.append("%s: makes %d file calls, its row says %d" % (label, n - 1, files))
    bad += ["%s of %s is in file_call_fallbacks.tsv and no trial meets it" % k[::-1] for k in met if not met[k]]
    return bad, trials, sum(met.values())


def main():
    binary, work = sys.argv[1:3]
    bad, trials, fell = file_errors(binary, work)
    for b in bad[:8]:
        print("FAIL: cli files: " + b)
    if not bad:
        print("PASS: cli files: %d failed file calls, %d answered whole by a declared fallback, every other refused by "
              "name" % (trials, fell))
    failed = bool(bad)
    for label, args, _, *musts in rows(work):
        whole = run(binary, args, 0, work)
        bad, seen, n = [], dict.fromkeys(musts, 0), 0
        for n in range(1, LIMIT):
            rc, out, err, site = run(binary, args, n, work)
            if not site:
                break
            for m in musts:
                seen[m] += m in err
            if rc < 0:
                bad.append("allocation %d (%s): killed by signal %d" % (n, site, -rc))
            elif rc == 0 and (out, err) != whole[1:3]:
                bad.append("allocation %d (%s): exit 0 with another text" % (n, site))
            elif rc > 1 or (rc == 1 and not names_memory(err, site)):
                bad.append("allocation %d (%s): exit %d, message %r" % (n, site, rc, err))
            elif "got ''" in err:
                bad.append("allocation %d (%s): an empty value is quoted: %r" % (n, site, err))
        else:
            bad.append("the run still allocates at %d: raise LIMIT" % LIMIT)
        bad += ["no trial printed %r: the row no longer reaches its path" % m for m in musts if not seen[m]]
        for b in bad[:8]:
            print("FAIL: cli alloc: %s: %s" % (label, b))
        failed += bool(bad)
        if not bad:
            print("PASS: cli alloc: %s: %d allocations failed in turn, the expected texts "
                  "printed by %s" % (label, n - 1, " and ".join(str(seen[m]) for m in musts)))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

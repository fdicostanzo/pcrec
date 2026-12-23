#!/usr/bin/env python3
"""tests/compound/check_entry_answers.py -- [K184] an artifact emitted under
an entry request that keeps `next` static, or exports `next_n`, links and
answers libpcre2's global iteration.

  check_entry_answers.py DRIVE CELLS WORKDIR [--jobs J]

DRIVE is compound_drive.c built (its `entries` subcommand); CELLS is
tests/findall/cells.tsv, whose groups with no flags are the population (the
drive takes none). check_entries.py reads that these artifacts COMPILE with
exactly their closure; this one runs them, through entry_answers_drv.c, whose
expectation is libpcre2's (never pcrec's own search loop). PCRE2_CFLAGS and
PCRE2_LIBS come from tests/lib/resolve_pcre2.sh. Floors per request: groups,
cells compared, cells with two or more matches; ceiling: cells skipped (no
libpcre2 answer). Exit 1 on any failure.
"""
import os, re, shlex, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
CC = os.environ.get("CC", "gcc")
P2C = shlex.split(os.environ.get("PCRE2_CFLAGS", ""))
P2L = shlex.split(os.environ.get("PCRE2_LIBS", "-lpcre2-8"))
REQS = ("keep-next", "export-next_n", "keep-next_n")
# Per request. A run reads 77 groups, 1,170 answers, 782 with two or more
# matches and 44 skipped (2026-12-23); the floors leave a margin, not more.
FLOOR_GROUPS, FLOOR_OK, FLOOR_MULTI = 70, 1100, 700
CEIL_SKIP = 60
ESC = {"t": b"\t", "n": b"\n", "r": b"\r", "\\": b"\\"}


def unesc(s):
    """The .rxt subject escapes, to bytes (iter_drv.c's own vocabulary)."""
    def one(m):
        t = m.group(1)
        return (bytes([int(t[1:], 16)]) if len(t) == 3 else ESC[t]).decode("latin-1")
    return re.sub(r"\\(x[0-9a-fA-F]{2}|[tnr\\])", one, s).encode("latin-1")


def run_cell(d, pid, req, pat, enc, subjects):
    """One artifact: (failures, ok, skipped, ok with two or more matches)."""
    src = os.path.join(d, "%s.%s.c" % (pid, req))
    if not os.path.exists(src):
        return ["%s %r %s: no artifact: the request was refused" % (enc, pat, req)], 0, 0, 0
    exe = src[:-2] + ".run"
    drv = os.path.join(HERE, "entry_answers_drv.c")
    cmd = [CC, "-O1", "-std=gnu11", "-I", d] + P2C
    if req.startswith("keep-"):
        # the kept iterator goes by its twin's name where `next_n` or another
        # emitted entry calls it; the text says which
        name = "rx__next" if b"rx__next(rx_iter" in open(src, "rb").read() else "rx_next"
        cmd += ['-DARTIFACT="%s"' % src, "-DNEXT=" + name, drv]
        if req == "keep-next_n":
            cmd.append("-DKEPT_NEXT_N")
    else:
        cmd += ['-DHEADER="%s"' % (src[:-2] + ".h"), drv, src]
    r = subprocess.run(cmd + P2L + ["-o", exe], capture_output=True, text=True, timeout=120)
    if r.returncode:
        return ["%s %r %s: build failed: %s" % (enc, pat, req, r.stderr[:300])], 0, 0, 0
    r = subprocess.run([exe, pat.hex(), enc], input="".join(s.hex() + "\n" for s in subjects),
                       capture_output=True, text=True, timeout=60)
    out = r.stdout.splitlines()
    if r.returncode or len(out) != len(subjects):
        return ["%s %r %s: the driver exited %d with %d of %d answers: %s" % (
            enc, pat, req, r.returncode, len(out), len(subjects), r.stderr[:200])], 0, 0, 0
    bad = ["%s %r %s on %r: %s" % (enc, pat, req, s, ln)
           for s, ln in zip(subjects, out) if ln.startswith("DIFF")]
    counts = [int(ln.split("\t")[1]) for ln in out if ln.startswith("OK\t")]
    return bad, len(counts), out.count("SKIP"), sum(k >= 2 for k in counts)


def main():
    drive, cells, work = sys.argv[1:4]
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 4
    groups = {}
    for ln in open(cells, encoding="latin-1"):
        ln = ln.rstrip("\n")
        if ln and not ln.startswith("#"):
            enc, flags, pat, subj = ln.split("\t")
            if not flags:
                groups.setdefault((enc, pat.encode("latin-1")), []).append(unesc(subj))
    keys, fails, tally = list(groups), [], {r: [0, 0, 0, 0] for r in REQS}
    for enc in ("byte", "utf8"):
        d = os.path.join(work, enc)
        os.makedirs(d, exist_ok=True)
        r = subprocess.run([drive, "entries", d] + (["--enc", "utf8"] if enc == "utf8" else []),
                           input="".join("p%d\t%s\n" % (i, p.hex()) for i, (e, p) in
                                         enumerate(keys) if e == enc).encode(),
                           capture_output=True, timeout=900)
        if r.returncode:
            print("FAIL: compound_drive exited %d: %s" % (r.returncode, r.stderr[:300]))
            return 1
    todo = [(i, req) for i in range(len(keys)) for req in REQS]
    with ThreadPoolExecutor(jobs) as ex:
        for (i, req), (bad, ok, skip, multi) in zip(todo, ex.map(
                lambda t: run_cell(os.path.join(work, keys[t[0]][0]), "p%d" % t[0], t[1],
                                   keys[t[0]][1], keys[t[0]][0], groups[keys[t[0]]]), todo)):
            fails += bad
            t = tally[req]
            t[0] += ok > 0; t[1] += ok; t[2] += skip; t[3] += multi
    for f in fails[:40]:
        print("FAIL: entry answers: " + f)
    low = [r for r in REQS if tally[r][0] < FLOOR_GROUPS or tally[r][1] < FLOOR_OK
           or tally[r][3] < FLOOR_MULTI or tally[r][2] > CEIL_SKIP]
    for r in low:
        print("FAIL: entry answers: %s outside a bound (floors: %d groups, %d answers, %d "
              "with two or more matches; at most %d skipped)"
              % (r, FLOOR_GROUPS, FLOOR_OK, FLOOR_MULTI, CEIL_SKIP))
    print("%s: entry answers: %d failures; %s" % ("FAIL" if fails or low else "PASS", len(fails),
          "; ".join("%s groups=%d ok=%d skip=%d multi=%d" % ((r,) + tuple(tally[r])) for r in REQS)))
    return 1 if fails or low else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""spansdes evidence: TODAY's M2.1 stay-skip population over the .rxt corpus.

For every corpus pattern (the same population scripts/emit_sweep.py stream 1
reads: `--list-source` over tests/**/*.rxt, pattern/pattern-esc rows, escape
decoded by emit_sweep's own decoder, imported, not copied), compile it with
`-p rx --features all` at the default engine and read every emitted
`<p>_<machine>_stay<K>[256]` table. Per table: the machine, K, the stay count,
|EXIT| (= 256 - stay) and EXIT's shape, the facts the R-53/R-54 design's form
rows key on:
  one    |EXIT| == 1                 (memchr / one-byte SWAR)
  le3    2 <= |EXIT| <= 3            (memchr2/3 composite / SWAR-eq)
  sign   EXIT == [0x80, 0xff]        (sign-bit SWAR)
  range  EXIT one contiguous range   (other)
  other  none of the above
Read-only on the tree; writes only to the output path given.

Usage: python3 -I stay_census.py PCREC_BIN TREE OUT.tsv [JOBS]
"""
import concurrent.futures
import hashlib
import importlib.util
import os
import re
import shutil
import subprocess
import sys
import tempfile

TABLE = re.compile(rb"static const unsigned char rx_([a-z]+)_stay([0-9]+)\[256\] = \{([^}]*)\}")


def load_sweep(tree):
    spec = importlib.util.spec_from_file_location("emit_sweep", os.path.join(tree, "scripts/emit_sweep.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def shape(exitset):
    n = len(exitset)
    if n == 1:
        return "one"
    if 2 <= n <= 3:
        return "le3"
    if exitset == list(range(0x80, 0x100)):
        return "sign"
    if n and exitset == list(range(exitset[0], exitset[-1] + 1)):
        return "range"
    return "other"


def one(args):
    pcrec, f, kind, pat, tmp = args
    out = os.path.join(tmp, hashlib.sha256(pat).hexdigest()[:16] + ".c")
    try:
        r = subprocess.run([pcrec, "-p", "rx", "--features", "all", "-o", out, "--pattern", pat],
                           capture_output=True, timeout=60)
    except subprocess.TimeoutExpired:
        return [(f, pat, "TIMEOUT")]
    if r.returncode != 0 or not os.path.exists(out):
        return [(f, pat, "REFUSED")]
    with open(out, "rb") as h:
        c = h.read()
    os.unlink(out) if os.path.exists(out) else None
    rows = []
    for m in TABLE.finditer(c):
        vals = [int(x) for x in m.group(3).split(b",") if x.strip()]
        exitset = [b for b, v in enumerate(vals) if not v]
        rows.append((f, pat, m.group(1).decode(), int(m.group(2)), 256 - len(exitset), len(exitset), shape(exitset)))
    return rows or [(f, pat, "NONE")]


def main():
    pcrec, tree, outp = sys.argv[1], sys.argv[2], sys.argv[3]
    jobs = int(sys.argv[4]) if len(sys.argv) > 4 else 8
    sw = load_sweep(tree)
    pats = sw.enumerate_corpus(pcrec, tree, 60)
    seen, work = set(), []
    tmp = tempfile.mkdtemp(prefix="stay_census.")
    for f, kind, pat in pats:
        if pat in seen:
            continue
        seen.add(pat)
        work.append((pcrec, f, kind, pat, tmp))
    rows = []
    with concurrent.futures.ThreadPoolExecutor(jobs) as ex:
        for r in ex.map(one, work):
            rows.extend(r)
    shutil.rmtree(tmp)  # a refused compile may leave its partial output
    with open(outp, "w") as o:
        o.write("# file\tpattern_sha16\tmachine|status\tK\tstay\texit_n\texit_shape\n")
        for r in rows:
            sha = hashlib.sha256(r[1]).hexdigest()[:16]
            o.write("\t".join([r[0], sha] + [str(x) for x in r[2:]]) + "\n")
    print(f"stay_census: {len(work)} distinct patterns, {sum(1 for r in rows if len(r) == 7)} stay tables")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""edge_at_hit.py '"PATTERN"' OUT.c -- a SCRATCH form, not a build ([WORD-EDGE-AT-HIT], the owner's observation in D232):
the artifact of `(*UCP)` EDGE word EDGE with its two walks replaced by a loop over the found words, each tested by the
ONE character before it and the ONE after it, read with the tables the artifact already has (the walks' own two seeds).
islwalk.py price takes it as a compiler (env PCREC names the real one). Any other pattern exits 3."""
import json, os, re, subprocess, sys
pat = json.loads(sys.argv[1]).encode("latin1").decode("utf8")
m = re.fullmatch(r"\(\*UCP\)(?:\(\?m\))?(\\b|\\B|\(\?<!\\w\))?([^\W_]+)(\\b|\\B)?", pat)
if not m or not (m[1] or m[3]): sys.exit(3)
subprocess.run([os.environ["PCREC"], "-p", "rx", "--features", "all", "-e", "utf8", "-o", sys.argv[2], "--pattern", pat], check=True)
s = open(sys.argv[2], encoding="latin1").read()
i = s.index("    size_t handoff_position = ")
j = s.index("    if (capture_spans) { capture_spans[0][0] = (ptrdiff_t)start;")
old = s[i:j]
find = re.search(r"size_t handoff_position = (.*?);\n", old)
if not find: sys.exit(3)
fwd = re.search(r"    if \(pos > 0\) \{\n(.*?)\n    \}\n", old, re.S)[1]
rev = re.search(r"    if \(last < n\) \{\n(.*?)\n    \}\n", old, re.S)[1]
wd = lambda blk: re.search(r"st = (\w+\[\w+\[)b\]\]", blk)[1] + "97]]"
w = len(m[2].encode())
left = "" if not m[1] else """
        w = 0;
        if (pos > 0) {
%s
            w = st == %s;
        }
        if (%sw) continue;""" % (fwd, wd(fwd), "!" if m[1] == r"\B" else "")
right = "" if not m[3] else """
        w = 0;
        if (last < n) {
%s
            w = st == %s;
        }
        if (%sw) continue;""" % (rev, wd(rev), "!" if m[3] == r"\B" else "")
new = """    const size_t n = subject_length;
    size_t pos, last, l, start, from = search_from;
    unsigned cp = 0;
    unsigned char b;
    int st, w;
    for (;; from = pos + 1) {
        pos = %s;
        if (pos >= n) return 0;
        last = pos + %d;%s%s
        break;
    }
    start = pos;
""" % (find[1].replace("search_from", "from"), w, left, right)
open(sys.argv[2], "w", encoding="latin1").write(s[:i] + new + s[j:])

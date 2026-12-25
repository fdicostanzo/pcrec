#!/usr/bin/env python3
"""lane capdesign3 (r356 F2, F5): over the split artifacts of the resolved patterns, (1) the split's text of trial3.patch
against that of trial2.patch, `match_form` aside (equal: every measurement of capdesign2 still holds); (2) every #define
and every rx_info field that differs from today's; (3) the object size of patterns outside the census; (4) the unroll
factor and match-here's text where the size term acts.
  BASE= TRIAL= OLD=(trial2) OUT=dir [X="--tune=-2"] python3 stamps3.py classes.tsv.gz"""
import collections, csv, gzip, io, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
csv.field_size_limit(1 << 24)
O = os.environ["OUT"]
def comp(exe, enc, pat, f, mode, x=()):
    env = {k: v for k, v in os.environ.items() if k != "CAPMODE"}
    if mode: env["CAPMODE"] = mode
    q = subprocess.run(["timeout", "120", exe, "-p", "rx", "--features", "all", "-e", enc or "byte", *x, "-o", f + ".c", "--pattern", pat], env=env, capture_output=True)
    if q.returncode: return None
    return open(f + ".c", encoding="latin1").read() + open(f + ".h", encoding="latin1").read()
def st(s):
    d = dict(re.findall(r"^#define (RX_\w+) +(.*?)\s*$", s, re.M)); d.update(re.findall(r"^ +(\.[a-z_]+) = (.*),$", s, re.M)); return d
def here(s):
    f = [re.search(r"^static [^\n;]*\b%s\([^;{]*\)\n\{.*?^\}" % n, s, re.S | re.M) for n in ("rx_match_anchored", "rx_match_run", "rx_match_caps_run", "rx_report_captures", "rx_run_state_init")]
    return [m and m.group(0) for m in f]
def size(f):
    subprocess.run(["gcc", "-O2", "-w", "-c", f + ".c", "-o", f + ".o"], check=True)
    return sum(int(l.split()[1]) for l in subprocess.run(["size", "-A", f + ".o"], capture_output=True, text=True).stdout.split("\n") if l.startswith((".text", ".rodata", ".data")))
rows = list(csv.DictReader(io.StringIO(gzip.open(sys.argv[1], "rt").read()), delimiter="\t", quoting=csv.QUOTE_NONE))
rows = [r for r in rows if r["t_VM_PREFILTER"] == "hybrid"]
def one(ir):
    i, r = ir; p = r["pattern_esc"].encode("latin1").decode("unicode_escape").encode("latin1"); f = "%s/s%d" % (O, i % 7919)
    x = os.environ.get("X", "").split()
    return r, [comp(e, r["enc"], p, f + n, m, x) for e, n, m in ((os.environ["BASE"], "a", ""), (os.environ["TRIAL"], "b", "splitb"), (os.environ["OLD"], "c", "splitb"))]
c = collections.Counter(); mv = collections.Counter(); ex = {}; val = collections.defaultdict(collections.Counter)
with ThreadPoolExecutor(3) as pool:
    for r, (a, b, o) in pool.map(one, enumerate(rows)):
        if not (a and b and o): c["compile failed"] += 1; continue
        A, B = st(a), st(b)
        if B["RX_ENGINE"] != '"vm"': c["empty DFA artifact"] += 1; continue
        c["split" if "return rx_prefilter(subject, subject_length, search_from, capture_spans);" in b else "not split, equal to today" if re.sub(r"#include \"[^\n]*", "", a) == re.sub(r"#include \"[^\n]*", "", b) else "NOT SPLIT AND MOVED"] += 1
        n = lambda s: re.sub(r"\.match_form = [^\n]*|#include \"[^\n]*", "", s)
        c["text of the trial2 split" if n(b) == n(o) else "TEXT DIFFERS from the trial2 split"] += 1
        if n(b) != n(o): print("differs:", r["enc"], r["pattern_esc"], next((x for x in zip(n(o).split("\n"), n(b).split("\n")) if x[0] != x[1]), "length"))
        c["match-here text of today" if here(a) == here(b) else "MATCH-HERE DIFFERS"] += 1
        for k in set(A) | set(B):
            if A.get(k) != B.get(k): mv[k] += 1; ex.setdefault(k, (r["pattern_esc"][:40], A.get(k), B.get(k)))
        for k in ("RX_VM_RESEED", "RX_VM_PRUNE_CEILING", ".match_form", "RX_UNROLL_K_WHY"): val[k][A.get(k), B.get(k)] += 1
print(dict(c)); print("moves (count, name, first example: pattern, today, split)")
for k, v in mv.most_common(): print(" ", v, k, ex[k])
for k, v in val.items(): print(k, dict(v))
print("object bytes, today -> split")
for p in (r"(a[bc]{6})(?=(?:x|yz){1,40}q)", r"(foo)(?=.{0,10}bar)(?!.{0,10}baz)", r"([ab]*a[ab]{9})c", r"(\w)\b"):
    z = []
    for e, m in ((os.environ["BASE"], ""), (os.environ["TRIAL"], "splitb")): comp(e, "byte", p, O + "/z", m); z.append(size(O + "/z"))
    print(" ", p, *z, "x%.2f" % (z[1] / z[0]))
print("size term: pattern, today's K and reason, the split's, match-here text equal")
for p in (r"((?:(?:(?:a|b){41}){41}){41})x", r"(?:(?:(?:a|b){41}){41}){41}(x)", r"((?:(?:[a-z][0-9]|xy){1,60}q){1,60})z", r"((?:(?:(?:a[bc]|de|f){1,9}g){1,30}h){1,30})z", r"((?:(?:ab|c){3,50}d){2,50})e"):
    s = [comp(e, "byte", p, O + "/z", m, os.environ.get("X", "").split()) for e, m in ((os.environ["BASE"], ""), (os.environ["TRIAL"], "splitb"))]
    d = [st(x) if x else {} for x in s]; print(" ", p, *[(x.get("RX_UNROLL_K"), x.get("RX_UNROLL_K_WHY"), x.get("RX_VM_PREFILTER")) for x in d], "split" if s[1] and "return rx_prefilter(subject, subject_length, search_from, capture_spans);" in s[1] else "not split", all(s) and here(s[0]) == here(s[1]))

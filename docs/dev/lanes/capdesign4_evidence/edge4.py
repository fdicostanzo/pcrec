#!/usr/bin/env python3
"""lane capdesign4 (review r359 ASKERS-1): the EDGE from search to match-here, read from the emitted text.
For every split artifact: the functions reachable by calls from the search entries (search, search_in, next, next_n) must
hold none that takes an `rx_ctx *` (every match-here entry and body, public or static, and the VM program take one).
Prints one line per pattern: tag, enc, verdict, scan, tie, edge, stamps, hash of the text, pattern.
  TRIAL= MODES="today call inline reloc" [X="--tune=2"] J=1 python3 edge4.py pop.json OUTDIR > edge.tsv"""
import collections, hashlib, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
TRIAL, X = os.environ["TRIAL"], os.environ.get("X", "").split()
MODE = {"today": {}, "call": dict(CAPMODE="splitb"), "inline": dict(CAPMODE="splitb", TIE="inline"), "reloc": dict(CAPMODE="splitb", TIE="reloc")}
def args(enc, fl): return (["-i"] if "i" in fl else []) + (["--ucp"] if "u" in fl else []) + (["-e", "utf8"] if enc == "utf8" else [])
def emit(pat, enc, fl, mode, base, prefix="rx", extra=()):
    env = {k: v for k, v in os.environ.items() if k not in ("CAPMODE", "TIE", "FLIP", "FIX2")}; env.update(MODE[mode]); env.update(dict(extra))
    q = subprocess.run([TRIAL, "--features", "all", "-p", prefix] + X + args(enc, fl) + ["-o", base + ".c", "--pattern", pat.encode("latin1")], capture_output=True, env=env, timeout=120)
    if q.returncode: return None, q.stderr.decode("utf8", "replace").strip()
    return open(base + ".c", encoding="latin1").read(), open(base + ".h", encoding="latin1").read()
def funcs(c):
    c = re.sub(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\\n])*"|\'(?:\\.|[^\'\\\n])+\'', " ", c, flags=re.S)
    c = re.sub(r"__attribute__\s*\(\((?:[^()]|\([^()]*\))*\)\)", " ", c)
    out = {}
    for m in re.finditer(r"^(?!#)([A-Za-z_][^;{}=]*?)\b(\w+)\s*\(([^;{}]*)\)\s*\{", c, flags=re.M):
        d, i = 1, m.end()
        while d and i < len(c): d += (c[i] == "{") - (c[i] == "}"); i += 1
        out.setdefault(m[2], (m[3], c[m.end():i]))
    return out
def edges(c, p="rx"):
    f = funcs(c); todo = [r for r in (p + "_search", p + "_search_in", p + "_next", p + "_next_n") if r in f]; seen = {t: "" for t in todo}
    if p + "_search" not in f: return ["NO-ROOT"]
    while todo:
        a = todo.pop()
        for b in set(re.findall(r"\b(\w+)\s*\(", f[a][1])) & set(f):
            if b not in seen: seen[b] = a; todo.append(b)
    return sorted("%s->%s" % (seen[x], x) for x in seen if "rx_ctx" in f[x][0])
SPLIT = "return rx_prefilter(subject, subject_length, search_from, capture_spans);"
def one(j):
    i, (tag, enc, fl, pat), mode = j; b = "%s/%s_%d" % (sys.argv[2], mode, i)
    c, h = emit(pat, enc, fl, mode, b)
    esc = pat.encode("latin1").decode("latin1").encode("unicode_escape").decode()
    if c is None: return [str(i), mode, tag, enc, "refused", "-", "-", "-", "-", "-", h.replace("\n", " ")[:80] + " | " + esc]
    v = "split" if SPLIT in c else "dfa" if '#define RX_ENGINE "dfa"' in c + h else "vm"
    st = lambda k: (re.search(r'#define RX_%s "([^"]*)"' % k, c + h) or [0, "-"])[1]
    return [str(i), mode, tag, enc, v, st("DFA_SCAN"), "tie" if re.search(r"if \((revend_tie|!?\(?revend_dist & )", c) else "-", ",".join(edges(c)) or "-",
            st("END_WINDOW"), hashlib.sha256(re.sub(r"(today|call|inline|reloc)_\d+", "F", c + h).encode()).hexdigest()[:12], esc]
if __name__ == "__main__":
    P = json.load(open(sys.argv[1])); n = collections.Counter()
    with ThreadPoolExecutor(int(os.environ.get("J", "1"))) as p:
        for r in p.map(one, [(i, x, m) for i, x in enumerate(P) for m in os.environ.get("MODES", "today call inline reloc").split()]):
            print("\t".join(r)); n[r[1], r[2], r[4], r[6], "edge" if r[7] != "-" else "-"] += 1
    for k, v in sorted(n.items()): print(v, *k, file=sys.stderr)

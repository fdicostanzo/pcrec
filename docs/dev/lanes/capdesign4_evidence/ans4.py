#!/usr/bin/env python3
"""lane capdesign4: compile the split artifacts of an edge4.py table in one mode and run ans4.c over them, 40 patterns a binary.
  TRIAL= [X=] [IDS=file] [WORDS=1] [CC1=-O1] python3 ans4.py pop.json edge.tsv MODE WHICH OUTDIR
WHICH: all | edge (rows whose `call` text has the edge) | tie. Prints BAD, GIVEUP, NOMATCH lines, then TOTAL."""
import collections, json, os, re, subprocess, sys
import edge4 as G
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "../../../..")

def q(s): return '"' + "".join("\\%03o" % c for c in s) + '"'

def alpha(pat, u):
    a = []
    if re.search(r"\$|\\[nZzsR]|\n", pat): a.append(b"\n")
    if " " in pat or re.search(r"\\W|\\b|\\B|\\s", pat): a.append(b" ")
    t = pat.encode("latin1").decode("utf8", "replace") if u else pat
    t = re.sub(r"\\[pP]\{[^}]*\}|\(\?<?\w*>|\\x\{?[0-9a-fA-F]*\}?|\\[a-zA-Z]|\{[\d,]*\}|\(\?[a-z]*[:)]", "", t)
    for ch in t:
        if (ch.isalnum() or ch in '@"/,-' or ord(ch) > 127) and ch != "\ufffd": a.append(ch.encode("utf8" if u else "latin1"))
    if "\\d" in pat: a.append(b"1")
    a += [b"a", b"b", b"x"] + ([b"\xc3\xa9"] if u else [])
    return list(dict.fromkeys(a))[:6]

def words(pat, fl, u, nc):
    """WORDS=1: the alphabet is matching texts (capdesign_evidence/losses.py's), for patterns whose own letters matched nothing"""
    sys.path.insert(0, HERE + "/../capdesign_evidence"); os.environ.setdefault("BASE", G.TRIAL); os.environ.setdefault("SCR", "/nonexistent")
    import losses as L
    pb = pat.encode("latin1"); al, lg, fill = L.texts(L.oracle.Pcre2(pb, fl.replace("u", ""), u, nc - 1), pb, fl, u)
    w = [x for x in al if len(x) <= 18]
    return list(dict.fromkeys(w[:2] + w[len(w) // 2:len(w) // 2 + 1] + [w[0][:1] if not u and w else b"a", b"\n", b" "]))

TAB = """typedef struct { int id; const char *pat, *esc; size_t plen; unsigned opt; int utf, nc;
  int (*search)(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2]);
  int (*search_in)(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2], const void *);
  ptrdiff_t (*mcaps)(const rx_ctx *, ptrdiff_t (*)[2]); int (*next)(rx_iter *, ptrdiff_t (*)[2]); const char *const *al; } Row;
static const Row P[] = {
"""

def main(pop, tab, mode, which, out):
    P = json.load(open(pop)); R = [l.rstrip("\n").split("\t") for l in open(tab)]
    ids = [int(r[0]) for r in R if r[1] == ("call" if which == "edge" else mode) and r[4] == "split"
           and (which == "all" or r[7 if which == "edge" else 6] != "-")]
    if os.environ.get("IDS"): ids = [i for i in ids if i in set(map(int, open(os.environ["IDS"]).read().split()))]
    tot = collections.Counter()
    for b in range(0, len(ids), 40):
        d = "%s/%s_%s_%d" % (out, mode, which, b); os.makedirs(d, exist_ok=True); rows = []; inc = ""
        for i in ids[b:b + 40]:
            tag, enc, fl, pat = P[i]
            c, h = G.emit(pat, enc, fl, mode, "%s/p%d" % (d, i), "p%d" % i)
            if c is None: print("REFUSED", i, pat, h[:80]); tot["refused"] += 1; continue
            nc = int(re.search(r"#define P%d_NCAPS (\d+)" % i, h + c)[1]); u = enc == "utf8"; pb = pat.encode("latin1")
            opt = "|".join(["0"] + ["PCRE2_UTF"] * u + ["PCRE2_CASELESS"] * ("i" in fl) + ["PCRE2_UCP"] * ("u" in fl))
            inc += '#include "p%d.h"\nstatic const char *const a%d[] = {%s, 0};\n' % (i, i, ", ".join(q(x) for x in (words(pat, fl, u, nc) if os.environ.get("WORDS") else alpha(pat, u))))
            rows.append((i, "{%d,%s,%s,%d,%s,%d,%d,p%d_search,(int (*)(const unsigned char *, size_t, size_t, ptrdiff_t (*)[2], const void *))p%d_search_in,p%d_match_caps,p%d_next,a%d}" % (
                i, q(pb), q(pat.encode("unicode_escape")), len(pb), opt, u, nc, i, i, i, i, i)))
        with open(d + "/tab.h", "w") as f: f.write(inc + TAB + ",\n".join(r for _, r in rows) + "};\n")
        g = subprocess.run(["gcc", *os.environ.get("CC1", "-O1").split(), "-w", "-I", d, HERE + "/ans4.c"] + ["%s/p%d.c" % (d, i) for i, _ in rows]
                           + ["-lpcre2-8", "-o", d + "/x"], capture_output=True, text=True)
        if g.returncode: print("CC-FAIL", d, g.stderr[:600]); tot["cc-fail"] += 1; continue
        g = subprocess.run([ROOT + "/scripts/watchdog", "-s", "400", "-m", "2g", "-c", "390", "-S", "capdesign4", "--", d + "/x", "3"], capture_output=True)
        for l in g.stdout.decode("utf8", "replace").splitlines():
            if l.startswith("SUM"):
                for f in l.split("\t")[1:]: k, v = f.rsplit(" ", 1); tot[k] += int(v)
            else: print(l)
        if g.returncode: print("RC", g.returncode, d, g.stderr.decode()[-300:]); tot["run-fail"] += 1
        sys.stdout.flush()
    print("TOTAL", mode, which, " ".join("%s=%d" % kv for kv in tot.items()))

if __name__ == "__main__": main(*sys.argv[1:])

#!/usr/bin/env python3
"""Restart-scan blind test generator + runner (lane restartd27).

Oracle: python3 `re` (str, ASCII subjects).  Find-all follows match_api.md
section 3.1: resume at a non-empty match's end, off an empty match resume
at REPORTED START + 1, no empty-match retry.  `re.search(s, pos)` lets a
lookbehind see before pos (checked), so it models startpos exactly.

Usage:  sweep.py gen          write the .rxt corpus files next to this dir
        sweep.py run  MODE    MODE = default | deny : run corpus-pattern
                              exhaustive sweep (all subjects of an alphabet,
                              every start offset, find-all) against the build
"""
import re, subprocess, sys, os, itertools, tempfile, shutil

# Repo root of THIS checkout (tools/ -> d27_restart/ -> lookaround/ -> tests/ -> root).
# PCREC_BUILD_ROOT points the runs at another checkout's build/ (e.g. a scratch tree).
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
CELL = os.environ.get("PCREC_BUILD_ROOT", ROOT)
TMP = os.environ.get("PCREC_TMPDIR", "/var/tmp/pcrec-" + os.environ.get("USER", "x"))
SCR = os.path.join(TMP, "scratch", "restart_sweep")
# `gen` writes to RESTART_OUT (default: scratch), never over the committed corpus
OUT = os.environ.get("RESTART_OUT", os.path.join(SCR, "gen"))
BIN = {"default": [CELL + "/build/pcrec"],
       # the checker product is the default since U3 step 4; the second arm is
       # its public deny, the pre-flip program (review r232 F1; the lever arm
       # `product` retired at 4c)
       "deny": [CELL + "/build/pcrec", "-fno-long-lookaround-dfa"]}

# (group, pcrec text, python text or None (= same), alphabet, curated subjects)
def lb_alt(alts, neg=False):
    return None

P = []
def add(group, pc, py, alpha, subs):
    P.append((group, pc, py or pc, alpha, subs))

ABC = "abc"; ABS = "ab "
# ---- fixed-width lookbehinds at pattern start
add("lookbehind", r"(?<=a)b", None, ABC, ["aab", "bab"])
add("lookbehind", r"(?<!a)b", None, ABC, ["abb", "cab"])
add("lookbehind", r"(?<=ab)c", None, ABC, ["ababc", "aabcabc"])
add("lookbehind", r"(?<!ab)c", None, ABC, ["abcbcac", "ccc"])
add("lookbehind", r"(?<=aa)b", None, ABC, ["aaab", "abaab"])
add("lookbehind", r"(?<=abc)a", None, ABC, ["abcabcabca", "ababca"])
add("lookbehind", r"(?<!aa)a", None, ABC, ["aaaa", "baaa"])
add("lookbehind", r"(?<=[ab])c", None, ABC, ["ccbc", "cac"])
add("lookbehind", r"(?<![ab])c", None, ABC, ["abcbac", "abccc"])
add("lookbehind", r"(?<=^a)b", None, ABC, ["abab", "bab"])
add("lookbehind", r"(?<=\ba)b", None, ABS, ["a ab ab", "ab"])
add("lookbehind", r"(?<!\bb)a", None, ABS, ["b ba a", "bab"])
# ---- bounded-width alternatives (python: rewritten as a disjunction)
add("lookbehind", r"(?<=a|bc)c", r"(?:(?<=a)|(?<=bc))c", ABC, ["bcc", "acbcc"])
add("lookbehind", r"(?<!a|bc)c", r"(?<!a)(?<!bc)c", ABC, ["acbcc", "ccbc"])
add("lookbehind", r"(?<=ab|b)a", r"(?:(?<=ab)|(?<=b))a", ABC, ["aaba", "bbaa"])
add("lookbehind", r"(?<=a)b|(?<=b)c", r"(?:(?<=a)b|(?<=b)c)", ABC, ["abcb", "cbcab"])
add("lookbehind", r"(?:(?<=a)|(?<=c))b", None, ABC, ["abcb", "bbab"])
add("lookbehind", r"(?<=aa)b|(?<!a)c", r"(?:(?<=aa)b|(?<!a)c)", ABC, ["aabac", "acaab"])
# ---- lookbehind in the middle, after consumed text, after repeats
add("mid", r"a(?<=a)b", None, ABC, ["aab", "abab"])
add("mid", r"b(?<=ab)c", None, ABC, ["bcabc", "aabcbc"])
add("mid", r"b(?<!ab)c", None, ABC, ["abcbc", "bcab"])
add("mid", r"a+(?<=aa)b", None, ABC, ["abaab", "aab"])
add("mid", r"a+(?<!aa)b", None, ABC, ["aabab", "aaab"])
add("mid", r"a*(?<!b)c", None, ABC, ["abac", "bcac"])
add("mid", r"(?<=a)a*b", None, ABC, ["aaab", "baab"])
add("mid", r"(?<=b)a+(?<=ba)c", None, ABC, ["baac", "bac"])
add("mid", r"(?:ab)+(?<=bb)", None, ABC, ["ababb", "abab"])
add("mid", r"(?:ab)+(?<=ab)c", None, ABC, ["abababc", "ababac"])
add("mid", r"[ab]+(?<=ba)c", None, ABC, ["abbac", "aabc"])
add("mid", r"a{2}(?<=aa)b", None, ABC, ["aaab", "abaab"])
add("mid", r"(?<=a)(?<=ba)b", None, ABC, ["baab", "abab"])
add("mid", r"(?<=a)(?<!ba)b", None, ABC, ["baab", "aab"])
add("mid", r"b?(?<=ab)c", None, ABC, ["abc", "bcabc"])
# ---- lookaheads that fail just past a candidate
add("lookahead", r"a(?=b)", None, ABC, ["aab", "aaba"])
add("lookahead", r"a(?!b)", None, ABC, ["abaa", "aab"])
add("lookahead", r"(?=ab)a", None, ABC, ["aaab", "abab"])
add("lookahead", r"(?!ab)a", None, ABC, ["abaab", "aabb"])
add("lookahead", r"(?=aab)a", None, ABC, ["aaaab", "aabaab"])
add("lookahead", r"a+(?=b)", None, ABC, ["aaaca", "aacaab"])
add("lookahead", r"a+(?!a)", None, ABC, ["aaab", "aca"])
add("lookahead", r"(?:ab)+(?=c)", None, ABC, ["ababab", "ababc"])
add("lookahead", r"(?:ab)+(?!a)", None, ABC, ["ababa", "ababab"])
add("lookahead", r"(?=(?:ab)+c)a", None, ABC, ["abababac", "ababc"])
add("lookahead", r"a(?=.{0,3}c)", None, ABC, ["aaaaac", "abbbbc"])
add("lookahead", r"a(?=b*c)", None, ABC, ["abbac", "abbbb"])
add("lookahead", r"(?=a|b)(?=ab|bb)[ab]", None, ABC, ["aab", "cbb"])
add("lookahead", r"(?=ab|ac)a|b", None, ABC, ["aab", "acb"])
add("lookahead", r"(?=a)|b(?=c)", None, ABC, ["bbc", "cbc"])
# ---- lookbehind and lookahead together
add("combined", r"(?<=a)b(?=c)", None, ABC, ["abbc", "abcabc"])
add("combined", r"(?<!a)b(?!c)", None, ABC, ["abcbb", "cbbc"])
add("combined", r"(?<=a)a(?=b)", None, ABC, ["aaab", "baab"])
add("combined", r"(?<=aa)a(?=a)", None, ABC, ["aaaa", "aaab"])
add("combined", r"(?<=ab)(?=c)", None, ABC, ["ababc", "abcab"])
add("combined", r"(?<=a)(?=b)", None, ABC, ["aab", "abab"])
add("combined", r"(?<=ab)c(?=ab)", None, ABC, ["abcab", "ababcabcab"])
add("combined", r"(?=(?<=a)b)b", None, ABC, ["abbab", "bab"])
add("combined", r"(?<=(?=a)a)b", None, ABC, ["aab", "bab"])
add("combined", r"(?<!(?<!a)a)b", None, ABC, ["aab", "bab"])
# ---- empty matches and find-all advance
add("empty", r"(?<=a)", None, ABC, ["aab", "baa"])
add("empty", r"(?<=ab)|c", r"(?:(?<=ab)|c)", ABC, ["abc", "cabab"])
add("empty", r"(?<!a)", None, ABC, ["ab", "ba"])
add("empty", r"(?=a)", None, ABC, ["xax".replace("x", "c"), "aab"])
add("empty", r"(?<=a)(?=a)", None, ABC, ["aaa", "abaa"])
add("empty", r"a*?(?<=b)", None, ABC, ["aab", "bab"])
add("empty", r"(?<=a)b*", None, ABC, ["abb", "cab"])
add("empty", r"(?<![ab])", None, ABC, ["abc", "cab"])


def sweep_subjects(alpha, n=6):
    for L in range(n + 1):
        for t in itertools.product(alpha, repeat=L):
            yield "".join(t)

def py_findall(rx, s):
    out = []; pos = 0
    while pos <= len(s):
        m = rx.search(s, pos)
        if not m:
            break
        out.append((m.start(), m.end()))
        pos = m.end() if m.end() > m.start() else m.start() + 1
    return out

def esc(s):
    return s.replace("\\", "\\\\").replace('"', '\\"')

def feats(pc):
    return "lookaround,assertions" if "\\b" in pc else "lookaround"

def curated_block(pc, py, subs, longs=False, group=""):
    rx = re.compile(py)
    lines = ["pattern " + pc, "features " + feats(pc)]
    use = subs if group in ("lookbehind", "long") and not pc.startswith(("(?<!", "(?:(?<", "(?<=[", "(?<=^", "(?<=\\b", "(?<!\\b", "(?<=a|", "(?<=ab|", "(?<=aa)b|", "(?<=a)b|")) else subs[:1]
    for si, s in enumerate(use):
        fm = rx.search(s)
        offs = [0]
        if fm:
            offs.append(fm.start() if fm.start() > 0 else min(1, len(s)))
            if si == 0 and fm.start() > 0 and len(s) <= 40:
                offs.append(fm.start() + 1)
        else:
            offs.append(len(s))
        offs = sorted(set(o for o in offs if 0 <= o <= len(s)))
        for o in offs:
            m = rx.search(s, o)
            if m:
                lines.append('ms %d "%s" %d %d' % (o, esc(s), m.start(), m.end()))
            else:
                lines.append('ns %d "%s"' % (o, esc(s)))
        lines.append('mc "%s" %d' % (esc(s), len(py_findall(rx, s))))
    return lines

LONG = [
    ("long", r"(?<=aaa)b", None, ["a"*300 + "b", "a"*299 + "cb" + "a"*5 + "b"]),
    ("long", r"(?<=ab)c", None, ["ab"*200 + "c", "ab"*150 + "ac" + "ab"*50 + "c"]),
    ("long", r"(?<!ab)c", None, ["ab"*100 + "c"*3, "ab"*150 + "bc"]),
    ("long", r"a(?=b*c)", None, ["a"*200 + "b"*100 + "c", "a"*200 + "b"*100 + "a"*3 + "c"]),
    ("long", r"(?:ab)+(?=c)", None, ["ab"*200 + "ab" + "d" * 0 + "a" + "c"*0 + "b"*0, "ab"*150 + "c"]),
    ("long", r"(?<=abc)a", None, ["abc"*100 + "a", "abc"*100 + "ba" + "abc"*3 + "a"]),
    ("long", r"(?<=a)b|(?<=b)c", r"(?:(?<=a)b|(?<=b)c)", ["c"*100 + "ab" + "c"*100 + "bc", "a"*150 + "cb"]),
    ("long", r"(?=(?:ab)+c)a", None, ["ab"*200 + "ac" + "ab"*100 + "c"]),
    ("long", r"(?<!aa)a(?=a)", None, ["a"*5 + "b" + "a"*300, "b" + "a"*400]),
    ("long", r"a+(?<=aa)b", None, ["a"*250 + "c" + "a"*250 + "b"]),
]

def gen():
    os.makedirs(OUT, exist_ok=True)
    files = {}
    for g, pc, py, alpha, subs in P:
        files.setdefault(g, []).extend(curated_block(pc, py, subs, group=g) + [""])
    for g, pc, py, subs in LONG:
        files.setdefault("long", []).extend(curated_block(pc, py or pc, subs, group="long") + [""])
    total = 0
    for g, ls in files.items():
        hdr = ["# restartd27 corpus: %s. Oracle: python3 re (find-all per match_api 3.1)." % g,
               "# Generated by tools/sweep.py gen; every expectation computed by re.search(s, pos).",
               "# restart-scan blind tests, group %s" % g, ""]
        # `description` is a head field; head ends at first pattern.
        open(os.path.join(OUT, g + ".rxt"), "w").write("\n".join(hdr + ls) + "\n")
        n = sum(1 for l in ls if l.split(" ", 1)[0] in ("m", "n", "ms", "ns", "mc"))
        total += n
        print(g, n)
    print("TOTAL cases", total)

DRIVER = r'''
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "gen.c"
static int hv(int c){return c<='9'?c-'0':(c|32)-'a'+10;}
int main(void){
  char *line=NULL; size_t cap=0;
  while(getline(&line,&cap,stdin)>0){
    char k; long P; char hex[200000]; hex[0]=0;
    int nf=sscanf(line,"%c %ld %199999s",&k,&P,hex);
    size_t n=strlen(hex)/2; unsigned char *s=malloc(n+1);
    for(size_t i=0;i<n;i++) s[i]=hv(hex[2*i])*16+hv(hex[2*i+1]);
    ptrdiff_t c[RX_NCAPS][2];
    if(k=='S'){
      int rc=rx_search(s,n,P,c);
      if(rc==1) printf("m %td %td\n",c[0][0],c[0][1]);
      else if(rc==0) printf("n\n"); else printf("err %d\n",rc);
    } else {
      size_t pos=0; int cnt=0; int bad=0;
      while(pos<=n){
        int rc=rx_search(s,n,pos,c);
        if(rc!=1){ if(rc!=0) bad=rc; break; }
        cnt++;
        if(c[0][1]>c[0][0]) pos=rx_next_pos(s,n,c[0][1]-1); else pos=rx_next_pos(s,n,c[0][0]);
        if(pos<=(size_t)c[0][0] && c[0][1]==c[0][0]) {bad=-99;break;}
      }
      if(bad) printf("err %d\n",bad); else printf("c %d\n",cnt);
    }
    free(s);
  }
  return 0;
}
'''

def build(mode, pc, d, extra=()):
    cmd = BIN[mode] + ["--features", feats(pc), "-p", "rx", "-o", d + "/gen.c", "--pattern-esc", "--pattern", '"%s"' % esc(pc)] + list(extra)
    r = subprocess.run(["timeout", "60", "nice"] + cmd, capture_output=True, text=True)
    if r.returncode != 0:
        return "pcrec: " + r.stderr.strip()
    open(d + "/drv.c", "w").write(DRIVER)
    r = subprocess.run(["timeout", "120", "nice", "gcc", "-O1", "-w", "-I" + d, "-o", d + "/t", d + "/drv.c"], capture_output=True, text=True)
    if r.returncode != 0:
        return "gcc: " + r.stderr[:300]
    return None

def run(mode, extra=()):
    os.makedirs(SCR, exist_ok=True)
    fails = []; checks = 0; broken = 0
    for g, pc, py, alpha, subs in P + [(g, pc, py or pc, "abc", s) for g, pc, py, s in LONG]:
        d = tempfile.mkdtemp(dir=SCR)
        err = build(mode, pc, d, extra)
        if err:
            print("BUILDFAIL", pc, err[:200]); broken += 1; shutil.rmtree(d); continue
        rx = re.compile(py)
        if os.environ.get("RAND"):
            import random
            import hashlib; rnd = random.Random(int.from_bytes(hashlib.sha256(pc.encode()).digest()[:8], 'big'))
            subjects = []
            for _ in range(int(os.environ["RAND"])):
                L = rnd.choice([10, 30, 100, 300, 600])
                unit = "".join(rnd.choice(alpha) for _ in range(rnd.choice([1, 2, 3])))
                s = []
                while len("".join(s)) < L:
                    s.append(unit if rnd.random() < 0.8 else rnd.choice(alpha))
                subjects.append("".join(s)[:L])
        else:
            subjects = list(sweep_subjects(alpha, 6)) if g != "long" else subs
        q = []; exp = []
        for s in subjects:
            h = s.encode().hex()
            offs = range(len(s) + 1)
            if os.environ.get("RAND"):
                fm = rx.search(s)
                offs = sorted(set([0, len(s)] + [rnd.randrange(len(s) + 1) for _ in range(8)] +
                    ([max(0, fm.start() + d) for d in (-3, -2, -1, 0, 1)] if fm else [])))
                offs = [o for o in offs if o <= len(s)]
            for o in offs:
                q.append("S %d %s\n" % (o, h or "00"[:0] + ""))
                m = rx.search(s, o)
                if os.environ.get("CTRL"):   # control: oracle that forgets text before startpos
                    m = rx.search(s[o:])
                    if m:
                        class M: pass
                        mm = M(); mm.start = lambda m=m, o=o: m.start() + o; mm.end = lambda m=m, o=o: m.end() + o; m = mm
                exp.append(("m %d %d" % (m.start(), m.end())) if m else "n")
            q.append("C 0 %s\n" % h)
            exp.append("c %d" % len(py_findall(rx, s)))
        # empty subject: hex is empty -> sscanf fails to read it; handle by sentinel
        q = [l if len(l.split()) == 3 else l.rstrip("\n") + " \n" for l in q]
        # the driver reads hex via %s; an empty hex needs a placeholder -> skip empty subject
        keep = [(l, e) for l, e in zip(q, exp) if len(l.split()) == 3]
        r = subprocess.run(["timeout", "300", "nice", d + "/t"], input="".join(l for l, _ in keep), capture_output=True, text=True)
        outl = r.stdout.splitlines()
        if len(outl) != len(keep):
            print("DRIVERFAIL", pc, len(outl), len(keep), r.stderr[:100]); broken += 1; shutil.rmtree(d); continue
        bad = 0
        for (l, e), o in zip(keep, outl):
            checks += 1
            if o != e:
                bad += 1
                fails.append((pc, l.strip(), e, o))
        print("%-9s %-34s subjects=%d bad=%d" % (mode, pc, len(subjects), bad))
        shutil.rmtree(d)
    print("CHECKS", checks, "FAILS", len(fails))
    for pc, l, e, o in fails[:60]:
        k, p, h = l.split()
        print("FAIL", pc, k, p, bytes.fromhex(h).decode(), "expected", e, "got", o)
    if fails or broken or not checks:   # F3 (r219): red on any failure, build/driver break, or zero checks
        print("SWEEP RED: fails=%d broken=%d checks=%d" % (len(fails), broken, checks))
        sys.exit(1)

if __name__ == "__main__":
    if sys.argv[1] == "gen":
        gen()
    else:
        run(sys.argv[2], sys.argv[3:])  # exits nonzero on any failure

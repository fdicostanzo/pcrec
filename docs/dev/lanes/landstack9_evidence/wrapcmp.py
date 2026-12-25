#!/usr/bin/env python3
"""wrapcmp.py TREE PCREC_A PCREC_B [JOBS] [EVERY] -- exit code, stderr and C text of two compilers over compounds.
Few corpus patterns make a compound (review r343), so each distinct corpus pattern P of TREE is compiled as a branch of
one: `^#|(?:P)$`, and `(^#|(?:P)$)`, whose own group is at a fixed place and so stays on the DFA under --engine=dfa
since captures step 3 (a group in one arm only does not). Then the branch's own witnesses. `compound` counts the compiles whose C is stamped as one."""
import sys, subprocess, collections, concurrent.futures as cf
sys.dont_write_bytecode = True
tree, A, B = sys.argv[1:4]
jobs = int(sys.argv[4]) if len(sys.argv) > 4 else 2
every = int(sys.argv[5]) if len(sys.argv) > 5 else 1
sys.path.insert(0, tree + "/scripts")
import emit_sweep as E
pats = E.distinct_patterns(E.enumerate_corpus(B, tree, 60))[::every]
ARMS = {"nocap": ["--no-captures"], "nocap-u8-min": ["-e", "utf8", "--no-captures", "--tune=min-size"],
        "dfa": ["--engine=dfa"], "dfa-u8": ["-e", "utf8", "--engine=dfa"], "auto": []}
WIT = [rb"^#|(?!https?:)[\w:/.]{1,200}$", rb"^#|(?=\d{4})\w{1,60}\s{0,40}$", rb"^abc|(?=ab|cd)(?:a|b)*a(?:a|b){9}$",
       rb"^abc|(?=ab|cd)(?:a|b)*a(?:a|b){10}$", rb"^abc|(?:a|b)*a(?:a|b){10}$", rb"^#|a+(?=(?s).{4})$", rb"^abc|x+$",
       rb"^(a)bc|x+(y)$", rb"^(a)|(b)c$", rb"^(?<n>a)b|(c)(d)$", rb"^a(b)|(?!c)(d)$", rb"^(?:a(b)|c)|(d)$", rb"(^abc|x+$)", rb"(^abc|(x+)$)", rb"((^abc)|x+$)", rb"(^abc|x+)$"]
def run(b, args, p):
    try:
        r = subprocess.run([b, "-p", "rx", "--features", "all", *args, "-o", "-", "--pattern", p], capture_output=True, timeout=60)
    except subprocess.TimeoutExpired:
        return ("TIMEOUT", b"", b"")
    return (r.returncode, r.stderr.replace(b.encode(), b"pcrec"), r.stdout)
def one(k):
    arm, w, p = k
    q = p if w == "wit" else b"^#|(?:" + p + b")$"
    if w == "group": q = b"(" + q + b")"
    a, b = run(A, ARMS[arm], q), run(B, ARMS[arm], q)
    return arm, w, q, a == b, a, b
keys = [(a, "wit", p) for a in ARMS for p in WIT] + \
       [(a, w, p) for a in ARMS if a != "auto" for w in ("plain", "group") for p in pats]
n = collections.Counter(); bad = 0
with cf.ThreadPoolExecutor(jobs) as ex:
    for arm, w, q, same, a, b in ex.map(one, keys):
        n[arm, w, "rc%s" % a[0]] += 1
        n[arm, w, "compound"] += b'RX_COMPOUND "split"' in a[2]
        if not same:
            bad += 1; n[arm, w, "MOVED"] += 1
            if bad < 40: print("MOVED", arm, ascii(q)[:200], a[0], b[0], a[1][:200], b[1][:300], flush=True)
for k in sorted(n, key=str): print(*k, n[k])
print("compiles compared", len(keys), "moved", bad)

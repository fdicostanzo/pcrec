#!/usr/bin/env python3
"""lane capdesign3 (review r356 F1, F3): the trial of trial3.patch against main's own compiler, compile side only.
For every pattern: what compiles with BASE compiles with TRIAL (CAPMODE=splitb), and an artifact that is not split is
byte-equal to BASE's. Populations: the census (tests/**/*.rxt and the bench), the same patterns read as utf8, the
critic's patterns (r356 F1, F3, F5 and its flag list), and those under each compile option.
  BASE= TRIAL= TESTS= BENCH= OUT=dir J=3 [POP=critic] [X="--tune=2", census only] python3 same3.py > same3.tsv      (summary on stderr)"""
import collections, os, re, subprocess, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../capdesign_evidence"))
import recount as R
BASE, TRIAL = os.environ["BASE"], os.environ["TRIAL"]
CRIT = [("utf8", p) for p in (r"(\p{L}{4})x", r"(\p{L}{2})x", r"(\p{L})(\p{L})x", r"(\p{L}{3}\p{N}{3})", r"(\w{30})\p{L}{10}", r"(\w{2,8})@",
  r"(\p{Lu}\p{Ll}{2})", r"\p{L}{2}(\d)", r"^(\p{L}{3})$", r"(\p{L}{20})x", r"(\p{L}{8})x", r"(\p{L})(\p{N}{12})x", r"(\w)(?=.{0,20}é)", r"x(é+)y",
  r"x([é-ÿ]+)y", r"(?i)x(k)y", r"(*UCP)(\w)x", r"(\p{L}+)$", r"(\p{Xwd})", r"(\p{L}{40})x", r"(\p{L}{5}\d)\b")] + [("byte", p) for p in (
  r"x([a-z]{3})y", r"([ab]*a[ab]{9})c", r"([ab]*a[ab]{10})c", r"([ab]*a[ab]{11})c", r"([ab]*a[ab]{12})c", r"x([a-z]{200})y", r"([a-z]{400})y",
  r"(\w{1000})y", r"(\w{3000})", r"(a.{8}b)", r"(a.{10}b)", r"(a.{12}b)", r"(a)(?=.{0,200}b)", r"(a)(?=.{100}b)", r"(ab)(?!.{0,60}xy)",
  r"(a[bc]{6})(?=(?:x|yz){1,40}q)", r"(a)(?<=b.{0,30}a)", r"(a)(?<!q.{0,12}a)c", r"(foo)(?=.{0,20}bar)", r"(foo)(?=.{0,10}bar)(?!.{0,10}baz)",
  r"(?=.{0,8}\d)(?=.{0,8}[A-Z])([a-zA-Z\d]{8})", r"(a)(?=.*b)", r"foo(bar)", r"x([a-z]*)", r"^(\d+)$", r"(a)+b", r"(b|c)", r"((?<!a|bc)z)",
  r"((?:a(?*!q)|aq)(?:xy){0,4}q)", r'"([^"]*)"', r"(?:(a)b){3}", r"(?m)^(ab)c", r"(\w+)\b", r"(a+?)$", r"(?>a+)(b)", r"x([a-z]{2,5}?)y", r"(a*)",
  r"(?:(?:(?:(a|b){41}){41}){41})x", r"((?<=xa)b|(?<=b)[bc]){2}d")]
def flags():
    t = subprocess.run([TRIAL, "--list-axes"], capture_output=True, text=True).stdout + subprocess.run([TRIAL, "--help"], capture_output=True, text=True).stdout
    f = sorted(set(re.findall(r"(?<![\w-])(-f(?:no-)?[a-z][a-z0-9-]+)(?![=\w])", t)))
    return [[x] for x in f] + [["--tune=%d" % i] for i in (-2, -1, 1, 2)] + [["--size-cap=refuse"], ["--size-cap=degrade"], ["--no-captures"],
        ["--engine=vm"], ["--engine=dfa"], ["--trace"], ["--max-auto-dfa-elems=10"], ["--max-emit-bytes=20000"], ["--max-emit-bytes=60000"],
        ["--max-dfa-states-goto=4"], ["--max-nfa-states=8"], ["--max-nfa-states=40"], ["--unroll=1"], ["--unroll=16"], ["--backtrack-frames=1"]]
def run(exe, a, pat, f, mode):
    env = {k: v for k, v in os.environ.items() if k not in ("CAPMODE", "CAPTRACE")}
    if mode: env.update(CAPMODE=mode, CAPTRACE="1")
    q = subprocess.run(["timeout", "120", exe, "-p", "rx"] + a + ["-o", f + ".c", "--pattern", pat], capture_output=True, env=env)
    err = q.stderr.decode("utf8", "replace")
    if q.returncode: return q.returncode, "", err
    return 0, open(f + ".c", encoding="latin1").read() + open(f + ".h", encoding="latin1").read(), err
SPLIT = re.compile(r"return rx_prefilter\(subject, subject_length, search_from, capture_spans\);")
def one(j):
    pop, a, pat = j; f = "%s/%d" % (os.environ["OUT"], os.getpid())
    b, t = run(BASE, a, pat, f, ""), run(TRIAL, a, pat, f, "splitb")
    dec = "declined" if "split declined" in t[2] else "-"
    err = "".join(l for l in t[2].splitlines(1) if not l.startswith("split declined"))
    if b[0] or t[0]:
        v = "refused-both" if b[0] and t[0] and b[2] == err else "REFUSED-BOTH-OTHER-TEXT" if b[0] and t[0] else "NEWLY-REFUSED" if t[0] else "newly-compiles"
    elif SPLIT.search(t[1]): v = "split" if t[1] != b[1] else "SPLIT-BUT-SAME"
    elif t[1] == b[1]: v = "same" if b[2] == err else "SAME-OTHER-STDERR"
    elif '#define RX_ENGINE "dfa"' in t[1]: v = "empty-dfa" if "never" in t[1] or "empty" in t[1] else "DFA-MOVER"
    else: v = "MOVED-NOT-SPLIT"
    return pop, v, dec, " ".join(a), pat, (t[2] if v.isupper() or "-" in v and v[0].isupper() else "").replace("\n", " ").replace("\t", " ")[:200]
if __name__ == "__main__":
    P = {} if os.environ.get("POP") == "critic" else R.population(); J = []
    for (pat, fl, enc, bo), tag in P.items():
        x = ["--features", "all,bool-ops" if bo else "all"] + (["-i"] if "i" in fl else []) + (["--ucp"] if "u" in fl else []) + os.environ.get("X", "").split()
        J.append(("census" if tag[0] == "corpus" else "bench", x + (["-e", "utf8"] if enc in ("utf8", "utf-8") else []), pat))
        if enc not in ("utf8", "utf-8"): J.append(("as-utf8", x + ["-e", "utf8"], pat))
    for e, p in CRIT if not os.environ.get("X") else []:
        J.append(("critic", ["--features", "all", "-e", e], p.encode()))
        for f in flags(): J.append(("critic-options", ["--features", "all", "-e", e] + f, p.encode()))
    c = collections.Counter()
    with Pool(int(os.environ.get("J", "3"))) as pool:
        for r in pool.imap(one, J, chunksize=8):
            c[r[0], r[1], r[2]] += 1
            if r[1] not in ("same", "split", "refused-both") or r[2] != "-":
                print("\t".join([r[0], r[1], r[2], r[3], r[4].decode("latin1").encode("unicode_escape").decode(), r[5]]), flush=True)
    for k, v in sorted(c.items()): print(v, *k, sep="\t", file=sys.stderr)

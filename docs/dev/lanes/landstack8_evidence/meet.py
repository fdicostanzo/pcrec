"""meet.py TREE BINS AN OUT.json COUNT SEED [JOBS] -- patterns where PAIR and the needed-byte change both move the C.
BINS holds pcrec.B (neither), pcrec.P (PAIR), pcrec.L (needed byte), pcrec.M1 (both). AN holds u8flat.rxt.
Populations: the needed-byte lanes' own patterns, PAIR's movers and named patterns, and COUNT generated ones an arm:
landmark walks, character walks and lookarounds whose literals hold pairs (letters in both cases, two-way classes).
MEET = the merge's C is neither parent's. Env ARMS picks arms, TIMED=1 adds PAIR's timed searches. Also checked: M1 with PAIR's two switches denied is L's C."""
import sys, os, re, json, random, subprocess, collections, concurrent.futures as cf
sys.dont_write_bytecode = True
tree, bins, an, out, count, seed = sys.argv[1:7]; jobs = int(sys.argv[7]) if len(sys.argv) > 7 else 4
sys.path.insert(0, tree + "/scripts"); import emit_sweep as E
D = tree + "/docs/dev/lanes/"
ABI = re.compile(rb"\b(?:118|119|120|121)\b")
OFF = ("--memfn=no-pair-price,no-text-first",)
ARMS = {"utf8-weblog": ("-e", "utf8", "--analysis", "weblog"), "byte": ("-e", "byte"), "byte-weblog": ("-e", "byte", "--analysis", "weblog"), "utf8": ("-e", "utf8"),
        "utf8-flat": ("-e", "utf8", "-I", an, "--analysis", "u8flat"), "byte-vm": ("-e", "byte", "--engine=vm"),
        "utf8-flat-vm": ("-e", "utf8", "-I", an, "--analysis", "u8flat", "--engine=vm")}
def known():
    P = set()
    for f in ("needbyte_evidence/movers.tsv", "needbyte2_evidence/movers.tsv", "needbyte4_evidence/patterns.tsv"):
        for l in open(D + f):
            c = l.rstrip("\n").split("\t")
            if len(c) > 1 and c[1].startswith('"'): P.add(json.loads(c[1]).encode("latin1", "replace"))
    for l in open(D + "pairland_evidence/movers_counted.tsv"):
        c = l.split("\t")
        if not l.startswith("#"): P.add(c[2].encode().decode("unicode_escape").encode("latin1"))
    for p in (r"(ab|cd)e", r"a[\18]b", r"(?i)ab(?-i:c)", r"(?:x(?<=ax)|y)cd", r"(?<=[gG])[jkq]t", r"(?:(?<=q)|(?<=v))[QXZ]on[dD]"): P.add(p.encode())
    return P
def timed():   # PAIR's 660 timed searches, caseless words and phrases of eleven languages (their texts are not committed)
    sys.path.insert(0, D + "pairprice_evidence"); import pair_timing as T
    os.makedirs(an + "/../timed/files", exist_ok=True); return [p for _, p, _ in T.population(an + "/../timed")[0]]
R = random.Random(int(seed)); L = "etaoinshrdlucmwfgypbvkjxqz"; C = R.choice
def pos():
    k = R.random(); a, b = R.sample(L + "@;,:=/#-_0189", 2)
    if k < .45: return a
    if k < .7: return "[%s%s]" % tuple(R.sample(L + "0189", 2))
    if k < .9: return "(?i:%s)" % C(L)
    return "[%s]" % "".join(R.sample(L, 3))
def lit(n): return "".join(pos() for _ in range(n))
def lm():     # a landmark walk: a run of a class, a separator, more needed text
    r = C([r"[a-z]+", r"\w+", r"[0-9]+", r"[a-z]*", r"(?:ab|cd)+", r"[^@]+", r"[a-z0-9._-]+"]); s = C(["@", ";", "=", ":", "#", "[@#]", "[;:]", "(?i:q)", "z"])
    return C(["", "", r"\b", "(?<=x)", "(?i)"]) + r + s + C([lit(R.randint(1, 4)), r + lit(R.randint(1, 3)), lit(1) + "|" + r + s + lit(2)]) + C(["", "", r"\b", r[:-1] + "*;"])
def cw():     # a character walk: a Unicode word edge beside a word
    return "(*UCP)" + C(["", "", "(?i)"]) + C([r"\b", r"\b", r"\B", "(?<=x)", r"\b\w?", r"\b.{1,2}", r"\bx*"]) + lit(R.randint(2, 6)) + C([r"\b", r"\b", r"\w*\b", r"\b.", r"\b$", r"\d*\b"])
def lk():     # a lookbehind or window search
    return C(["(?<=%s)" % pos(), "(?:(?<=%s)|(?<=%s))" % (pos(), pos()), "(?<!%s)" % pos(), pos()]) + lit(R.randint(1, 4)) + C(["", "", r"\b", r"\w*;", r"[a-z]*,"])
pats = {}
for p in known(): pats[p] = "known"
while sum(v != "known" for v in pats.values()) < int(count):
    k, f = C((("landmark", lm), ("charwalk", cw), ("lookaround", lk))); pats.setdefault(f().encode(), k)
if os.environ.get("TIMED"):
    for p in timed(): pats.setdefault(p, "timed")
if os.environ.get("ARMS"): ARMS = {a: ARMS[a] for a in os.environ["ARMS"].split(",")}
def emit(b, p, x):
    ok, c, e = E.compile_stream_c(bins + "/pcrec." + b, p, 60, extra=x)
    return ABI.sub(b"A", c) if ok else None
STAMP = re.compile(rb'define RX_(DFA_SCAN|REQ_WHY|REQ_RUN|REQ_BYTE|REQ_HANDOFF|DFA_START|LOCATE\w*) (.*)')
def cell(k):
    a, p = k; c = {b: emit(b, p, ARMS[a]) for b in "BPL"}; c["M"] = emit("M1", p, ARMS[a]); off = emit("M1", p, ARMS[a] + OFF)
    r = {"refused": any(v is None for v in c.values()), "off": True, "how": ""}
    r["uneven"] = r["refused"] and any(v is not None for v in c.values())
    if r["refused"]: return k, r
    r["off"] = norm(off) == norm(c["L"])
    pair, need = c["L"] != c["M"], c["P"] != c["M"]
    r["how"] = "meet" if pair and need else "pair" if pair else "need" if need else "none"
    r["lone"] = (c["B"] != c["P"], c["B"] != c["L"])
    if r["how"] == "meet": r["stamps"] = {b: {m[0].decode(): m[1].decode("latin1") for m in STAMP.findall(c[b])} for b in "BPLM"}
    return k, r
def norm(c): return re.sub(rb'(?m)^.*(?:no-pair-price|MEMFN_OPTS|RX_MEMFN ).*$', b"", c or b"")
N = collections.Counter(); J = []
with cf.ThreadPoolExecutor(jobs) as ex:
    for (a, p), r in ex.map(cell, [(a, p) for a in ARMS for p in pats]):
        N[a, pats[p], "refused" if r["refused"] else r["how"]] += 1
        if r["uneven"]: N["UNEVEN REFUSAL"] += 1; print("uneven", a, p)
        if not r["off"]: N["OFF IS NOT L"] += 1; print("off", a, p) if N["OFF IS NOT L"] < 9 else 0
        if not r["refused"]:
            pr, nd = r["how"] in ("pair", "meet"), r["how"] in ("need", "meet")
            if (pr, nd) != r["lone"]: N["steps not independent"] += 1; J.append(dict(r, arm=a, pat=p.decode("latin1"), src=pats[p]))
            elif r["how"] == "meet": J.append(dict(r, arm=a, pat=p.decode("latin1"), src=pats[p]))
json.dump(J, open(out, "w"), indent=1)
for k in sorted(N, key=str): print(k, N[k])

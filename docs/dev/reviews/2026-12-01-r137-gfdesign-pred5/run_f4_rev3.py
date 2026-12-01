"""r136 copy (design_rev3) of r134 run_f4_rev2.py; r134 copy of r130 run_f4_rev1.py on design_rev2 + the WHOLE inside form (win_mis) and the anchored-entry post-filter (wap_mis). family 4 (untagged): the design's tentative accept + shadow rule (graph_form.md:183-190) as a thread simulation,
SEARCHED / WHOLE / FIND-ALL against python re, bounded capture-free lookaheads (row 3's admission)."""
import os, sys, re, random, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import design_rev3 as D
D.TENT = [0]; D.PLANT = ""
rng = random.Random(int(os.environ.get("SEED", "125")))
A = "abc"
def atom(d):
    r = rng.random()
    if d <= 0 or r < 0.35: return rng.choice(["a", "b", "c", "[ab]", "[bc]", "."])
    if r < 0.55: return "(?:%s|%s)" % (seq(d - 1, bounded=False), seq(d - 1, bounded=False))
    if r < 0.8:
        return "(?%s%s)" % (rng.choice("=!"), seq(d - 1, bounded=True))
    return "(?:%s)" % seq(d - 1, bounded=False)
def seq(d, bounded):
    out = []
    for _ in range(rng.randint(1, 3)):
        a = atom(d)
        if a.startswith("(?=") or a.startswith("(?!"):
            out.append(a); continue
        q = rng.random()
        if q < 0.15: a += "?"
        elif q < 0.22: a += "??"
        elif not bounded and q < 0.32: a += "*"
        elif not bounded and q < 0.4: a += "+"
        elif not bounded and q < 0.45: a += "*?"
        elif not bounded and q < 0.5: a += "+?"
        elif q < 0.56: a += "{1,2}"
        out.append(a)
    return "".join(out)
def groups(p):
    st, out, i = [], [], 0
    while i < len(p):
        c = p[i]
        if c == "\\": i += 2; continue
        if c == "[":
            i = p.index("]", i + 1) + 1; continue
        if c == "(": st.append(i)
        elif c == ")": out.append((st.pop(), i))
        i += 1
    return out
def nonnull_loops_ok(p):
    """row 3's admission (bounded lookahead bodies) and no loop whose body can match empty
    (PCRE's empty-iteration rule is out of this model's scope)"""
    for a, b in groups(p):
        body = p[a:b + 1]
        if body.startswith("(?=") or body.startswith("(?!"):
            inner = body[3:-1]
            if re.search(r"[*+]|\{\d*,\}", inner): return False
        if b + 1 < len(p) and p[b + 1] in "*+":
            if re.fullmatch(body, "") is not None: return False
            # a lookaround-only iteration can still be empty in the model: refuse nullable-by-construction
            if re.fullmatch(re.sub(r"\(\?[=!][^()]*\)", "", body), "") is not None: return False
    return True
def py_findall(rx, s):
    out, pos = [], 0
    while pos <= len(s):
        m = rx.search(s, pos)
        if not m: break
        out.append(m.span())
        pos = m.end() + (1 if m.end() == m.start() else 0)
    return out
def d_findall(M, s):
    out, pos = [], 0
    while pos <= len(s):
        m = D.run(M, s, False, pos)
        if not m: break
        out.append(m)
        pos = m[1] + (1 if m[1] == m[0] else 0)
    return out
fixed = ["a(?=bc)b?", "x(?!ab)..", "a+(?=a?b)", "a+?(?=a?b)", "(?:a(?=a?b))*", "a(?=b)|ab", "(?:a|ab)(?=c)", "a*?(?=b)", "(?=ab|a)a"]
pats = list(fixed)
while len(pats) < int(os.environ.get("NPAT", "400")):
    p = seq(3, bounded=False)
    if not nonnull_loops_ok(p): continue
    try: re.compile(p)
    except re.error: continue
    pats.append(p)
st = dict(pats=0, built=0, subj=0, s_mis=0, w_mis=0, win_mis=0, wap_mis=0, f_mis=0, minlen=None)
ex = []
for p in pats:
    st["pats"] += 1
    try: M = D.build(('rx', D.lit(p)))
    except Exception as e: continue
    st["built"] += 1
    rx = re.compile(p)
    subs = [""] + ["".join(t) for L in range(1, 5) for t in itertools.product(A + "x", repeat=L)] if p in fixed else \
           [""] + ["".join(rng.choice(A) for _ in range(rng.randint(1, 7))) for _ in range(60)]
    for s in subs:
        st["subj"] += 1; t0 = D.TENT[0]; bad = []
        m = rx.search(s); o = m.span() if m else None
        d = D.run(M, s, False)
        w1 = rx.fullmatch(s) is not None; w2 = D.wholerun(M, s); w3 = D.wholein(M, s); w4 = D.anchored_post(M, s)
        if w1 != w3: st["win_mis"] += 1; bad.append("WHOLE-inside re=%s design=%s" % (w1, w3))
        if w1 != w4: st["wap_mis"] += 1
        f1 = py_findall(rx, s); f2 = d_findall(M, s)

        if o != d: st["s_mis"] += 1; bad.append("SEARCHED re=%s design=%s" % (o, d))
        if w1 != w2: st["w_mis"] += 1; bad.append("WHOLE re=%s design=%s" % (w1, w2))
        if f1 != f2: st["f_mis"] += 1; bad.append("FIND-ALL re=%s design=%s" % (f1, f2))
        if D.TENT[0] > t0: st["tent_subj"] = st.get("tent_subj", 0) + 1
        if bad:
            st["minlen"] = len(s) if st["minlen"] is None else min(st["minlen"], len(s))
        if bad and len(ex) < 4: ex.append((p, s, bad))
print("PLANT=%s SUBSUME=%s RES_MODE=%s seed=%s: %s" % (D.PLANT, D.SUBSUME, D.RES_MODE, os.environ.get("SEED", "125"), st))
for e in ex: print("  MISMATCH", e)

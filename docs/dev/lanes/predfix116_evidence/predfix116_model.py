#!/usr/bin/env python3
"""predfix116_model.py: lane predfix116's evidence, the successor of predfold1132_model.py.

Review r116 of lane predfold1132's fold, its FIX-NOW set as the manager ruled it (record
docs/design/plan_row_bodies/COND-FAMILY.md, "### 2026-11-30 MANAGER — review r116 (predfold1132): the dispositions,
ruled; no owner words"). DESIGN evidence only: nothing here rules; no check under `make` reads it.

It LOADS predfold1132's model unchanged up to its checks (the line `# ==... the checks`; the older models load
through it), then:
  RESOLVE116    predfold1132's RESOLVE1132 with two changes, each one of the review's findings:
                (F-5) the unstated prefilter is removed: under an explicit `i` a text holds iff SOME RE-CASING of it
                is a member of the resolved result, the sentence alone (core/holes/resolve);
                (F-4) "regular" is "has an automaton" (the manager's reading): a side fails it where a backreference
                names a group that can match unboundedly many lengths (`([a-z]+)\\1`); a backreference to a bounded
                group (`([a-z])\\1`, a finite language) has one. The spelling test of predfold1132 is the control.
                X116 = [True] switches both on; False is predfold1132's engine as merged (the CONTROL).
The checks: RULE116, REGULAR116, OPEN116, NAMEGRID116, SWEEP116, ERRSWEEP116, SPELL116, QUOTES116, MARKS116,
TAGS116, SUCCESSOR116, PLANTS116.
The verdict is the last line, `predfix116_model: N checks, F failed`; it exits non-zero iff that line reports a
failure. PINNED COMMITS: this model reads git ONLY by commit id (START116, REC116).
`PREDFIX116_LIGHT=1` skips SUCCESSOR116; `PREDFIX116_SUCCDIR=DIR` an existing EMPTY scratch directory for the
successor outputs; `PREDFIX116_READDUMP=1` reads DIR instead of re-running; `PREDFIX116_WRITEDECL=F` writes the seen
reds as a declaration draft; `PREDFIX116_SABOTAGE=sN` plants one wrong rule, fact or text (PLANTS116); `=all` runs
each plant in its own LIGHT subprocess.
Run: `timeout 15000 python3 -I -B <this dir>/predfix116_model.py` from the worktree root.
"""
import builtins
import itertools
import os
import re
import subprocess
import sys

MY116 = os.path.abspath(__file__)
HERE116 = os.path.dirname(MY116)
LANES116 = os.path.normpath(os.path.join(HERE116, ".."))
P1132 = os.path.join(LANES116, "predfold1132_evidence", "predfold1132_model.py")
START116 = "232c65f01"                                       # this lane's starting commit (lane/predfix116), PINNED
REC116 = "232c65f01"                                         # the record's last entry applied (the r116 dispositions)
SAB116 = os.environ.get("PREDFIX116_SABOTAGE", "")
LIGHT116 = os.environ.get("PREDFIX116_LIGHT") == "1"
PREFIX116 = ("PREDFOLD1132_", "PREDFIX115_", "PREDFOLD1131_", "PREDFOLD1130_", "PREDFIX114_", "PREDFOLD1129_",
             "PREDFIX113_", "PREDFOLD1128_", "PREDFIX112_", "PREDFOLD1127_", "PREDFIX111_", "PREDFOLD1125_",
             "PREDFIX90_")
_src1132 = builtins.open(P1132, encoding="utf-8").read()
_a116 = _src1132.index("\n# ================================================================== the checks\n") + 1
_sav116 = {k: os.environ.pop(k) for k in list(os.environ) if k.startswith(PREFIX116)}
__file__ = P1132
exec(compile(_src1132[:_a116], P1132, "exec"), globals())    # noqa: S102  predfold1132's engines, unchanged
__file__ = MY116
os.environ.update(_sav116)
X116 = [True]


def s116(q):
    return SAB116 == q


# ================================================================== RESOLVE116
LOOK116 = re.compile(r"\(\?<?[=!]")
FLAGIN116 = re.compile(r"\(\?-?i")


def regular116(src):
    """a side has an automaton unless a backreference names a group that can match unboundedly many lengths."""
    if not BACKREF1132.search(src):                          # noqa: F821
        return True
    groups, stack = [], []
    for i, c in enumerate(src):
        if c == "\\":
            continue
        if c == "(" and (i == 0 or src[i - 1] != "\\"):
            stack.append(i)
        elif c == ")" and (i == 0 or src[i - 1] != "\\") and stack:
            a = stack.pop()
            if not src.startswith("(?", a) or src.startswith("(?P<", a) or src.startswith("(?<", a) and src[a + 3] not in "=!":
                groups.append((a, src[a:i + 1]))
    groups.sort()
    for m in re.finditer(r"\\([1-9])", src):
        k = int(m.group(1))
        if k <= len(groups) and re.search(r"[+*]|\{\d+,\}", groups[k - 1][1]):
            return False
    return True


def _regular_pat116(self):
    if not X116[0] or s116("s4"):
        return all(not BACKREF1132.search(s[1]) for s in self.sides)   # noqa: F821  predfold1132's spelling test
    return all(regular116(s[1]) for s in self.sides)


Pat1132.regular = _regular_pat116                           # noqa: F821
_INIT1132 = Place1132.__init__                               # noqa: F821


def _init116(self, *a, **kw):
    _INIT1132(self, *a, **kw)
    if getattr(self, "rx", 1) is None and self.widen:
        sides = self.pat.sides
        if not X116[0]:
            return                                           # the control keeps predfold1132's prefilter
        self.prefilter = []                                  # F-5: the sentence alone
        if s116("s2"):                                       # plant: the prefilter back, on a side with its own flag
            self.prefilter = [re.compile("(?i:%s)" % src) for pos, src, fi in sides if pos and FLAGIN116.search(src)]
        if s116("s3"):                                       # plant: the prefilter back, on a lookaround side
            self.prefilter = [re.compile("(?i:%s)" % src) for pos, src, fi in sides if pos and LOOK116.search(src)]


Place1132.__init__ = _init116                                # noqa: F821


def P116(prog_, binds=(), prog_i=False):
    """(Place, None) or (None, (kind, message)) under RESOLVE116."""
    try:
        return place1132(prog_, list(binds), prog_i, "result"), None   # noqa: F821
    except Resolve1132Error as e:                            # noqa: F821
        return None, e.args


def W116(P, t):
    return "HOLDS" if P.whole(t) else "FAILS"


def unit116(name, what):
    print("== %s: %s" % (name, what), flush=True)


RESULTS.clear()                                              # noqa: F821
DOCS116 = dict(NOWS)                                         # noqa: F821  the documents at the worktree
OLDDOCS116 = {f_: _git8("docs/design/predicates/" + f_, START116) for f_ in DOCF}   # noqa: F821
REC_T116 = _git8("docs/design/plan_row_bodies/COND-FAMILY.md", REC116)              # noqa: F821
EV_A = ("A", "/(?-i)ab/", False)
TW = ["twice(rx) := rx SEQ \",\" SEQ rx", "A := /(?<d>\\d)/"]

# ================================================================== RULE116
# every verdict and text typed from the RULED WORDS, the record, the review's verified runs (verify.md V1, V2, V4) or
# the manager's readings as the documents now print them; never from this engine.
RULE116 = [
    ("F-4 the new witness: a side with no automaton under `i`, line 4's compile error",
     "/(?i)${/([a-z]+)\\1/ & /[a-z]+/}/", [], False, "error", [], "not regular"),
    ("F-4 the old witness has an automaton (26 members), so under `i` it is legal (verify V4: 0 differ from "
     "`(?i:aa|..|zz)`)", "/(?i)${/([a-z])\\1/ & /[a-z]{2}/}/", [], False, "legal",
     [("aA", "HOLDS"), ("Zz", "HOLDS"), ("ab", "FAILS"), ("aaa", "FAILS")], ""),
    ("F-5 a side writing its own `(?-i)`, the sentence alone (verify V1): widened, the re-casings are members",
     "/(?i)${A & A}/", [EV_A], False, "legal", [("ab", "HOLDS"), ("aB", "HOLDS"), ("Ab", "HOLDS"), ("AB", "HOLDS"),
                                                  ("ac", "FAILS")], ""),
    ("F-5 a lookahead side, the sentence alone (verify V1: `xab` holds by the re-casings `xaB`, `xAb`, `xAB`)",
     "/(?i)${/x(?!ab)../ & /x.*/}/", [], False, "legal",
     [("xab", "HOLDS"), ("xAb", "HOLDS"), ("XAB", "HOLDS"), ("xcd", "HOLDS")], ""),
    ("F-1 regex text keeps PCRE's rule: `/(?i)${A}/` refuses `AB` (record 2026-11-19 \"one set, two spellings\")",
     "/(?i)${A}/", [EV_A], False, "legal", [("ab", "HOLDS"), ("AB", "FAILS"), ("aB", "FAILS")], ""),
    ("F-12 / F-18 (a) told: `(?i)` over an inserted `/x(?!ab)../` refuses `xab`", "/(?i)${/x(?!ab)../}/", [], False,
     "legal", [("xab", "FAILS"), ("xAb", "FAILS"), ("xcd", "HOLDS")], ""),
    ("F-2 / F-12 `any_case` over a positive lookahead: PCRE's caseless match holds on `ax` (verify V2)",
     "any_case(/(?=[a-z])[A-Z]x/)", [], False, "legal", [("ax", "HOLDS"), ("AX", "HOLDS")], ""),
    ("F-2 `any_case` over a negative lookahead: the body FAILS on `xAb` where \"up to letter case\" held (verify V2)",
     "any_case(/x(?!ab)../)", [], False, "legal", [("xAb", "FAILS"), ("xcd", "HOLDS")], ""),
    ("F-23 the manager's reading: C bound in a library that sets nothing (the line \"Bound in a library\")",
     "/id-${C}/", [("C", "/[a-z]+/ & /b.*/", False)], True, "legal", [("id-blah", "HOLDS"), ("id-BLAH", "FAILS")], ""),
    ("F-23 the other answer: C resolved in the program's environment (`@options(i)`)",
     "/id-${C}/", [("C", "/[a-z]+/ & /b.*/", True)], True, "legal", [("id-blah", "HOLDS"), ("id-BLAH", "HOLDS")], ""),
    ("F-6 (ii) the manager's reading: no flag, the non-regular `&` judged on the stretch",
     "/<${/([a-z]+)\\1/ & /[a-z]+/}>/", [], False, "legal", [("<abab>", "HOLDS"), ("<aba>", "FAILS"),
                                                             ("<aa>", "HOLDS")], ""),
    ("F-6 (i) an explicit `-i` over a result stays NOT RULED", "/(?-i)${/[a-z]x/ & /Ax/}/", [], False, "error", [],
     "not ruled"),
]
unit116("RULE116", "%d programs through RESOLVE116 (the prefilter removed, \"regular\" as an automaton), each verdict "
        "and text typed by hand from the ruled words, the record or the review's verified runs" % len(RULE116))
if s116("s1"):
    RULE116[2] = RULE116[2][:5] + ([("AB", "FAILS")],) + RULE116[2][6:]
rl_bad = []
for nm_, e_, b_, pi_, want, tx_, ph_ in RULE116:
    Pg, ea = P116(e_, b_, pi_)
    got = "legal" if Pg is not None else "error"
    err = "" if ea is None else "%s: %s" % ea
    bad = [(t_, w_) for t_, w_ in tx_ if Pg is not None and W116(Pg, t_) != w_]
    if got != want or bad or (ph_ and ph_ not in err):
        rl_bad.append((nm_[:70], want, got, bad, err[:120]))
    print("   %-6s %s  %s" % (got, e_, "; ".join("`%s` %s" % (t_, W116(Pg, t_)) for t_, _ in tx_) if Pg else err[:110]))
for x_ in rl_bad:
    print("   NOT AS TYPED %s: want %s, got %s %s %s" % x_)
check("RULE116", not rl_bad, "%d programs; not as typed: %s" % (len(RULE116), [x_[0] for x_ in rl_bad] or "none"))   # noqa: F821

# ================================================================== REGULAR116 (F-4, manager reading (1))
unit116("REGULAR116", "\"regular\" = has an automaton: the old witness `([a-z])\\1` is a FINITE language (26 members, "
        "all of length 2, over `[a-z]` to length 4) and its widened `&` with `[a-z]{2}` equals `(?i:aa|..|zz)` (the "
        "verifier's 0 of 156 texts of `abAB0` to length 3); the new witness `([a-z]+)\\1` has members at every even "
        "length (over `ab` to length 8, none odd): the copy language, not regular (hand-worked: the pumping argument "
        "on a^n b a^n b); the engine refuses the new and admits the old; the control (predfold1132's spelling test) "
        "refuses both")


def texts116(alpha, n):
    for k in range(n + 1):
        for t in itertools.product(alpha, repeat=k):
            yield "".join(t)


rg_bad = []
old_rx, new_rx = re.compile(r"([a-z])\1"), re.compile(r"([a-z]+)\1")
AZ = "abcdefghijklmnopqrstuvwxyz"
old_mem = [t_ for t_ in texts116(AZ, 4) if old_rx.fullmatch(t_)]
lens_old = sorted({len(t_) for t_ in old_mem})
print("   `([a-z])\\1` over `[a-z]` to length 4: %d members, lengths %s" % (len(old_mem), lens_old))
if len(old_mem) != 26 or lens_old != [2]:
    rg_bad.append(("old finite", len(old_mem), lens_old))
pool = list(texts116("abAB0", 3))
P_old, _ = P116("/(?i)${/([a-z])\\1/ & /[a-z]{2}/}/")
alt = re.compile("(?i:%s)" % "|".join(c + c for c in AZ))
diff = [t_ for t_ in pool if P_old is None or P_old.whole(t_) != bool(alt.fullmatch(t_))]
print("   widened `([a-z])\\1 & [a-z]{2}` against `(?i:aa|..|zz)` over %d texts of `abAB0` to length 3: %d differ" % (
    len(pool), len(diff)))
if len(pool) != 156 or diff:
    rg_bad.append(("old one pattern", len(pool), diff[:5]))
by_len = {}
for t_ in texts116("ab", 8):
    if new_rx.fullmatch(t_):
        by_len[len(t_)] = by_len.get(len(t_), 0) + 1
print("   `([a-z]+)\\1` over `ab` to length 8: members by length %s" % sorted(by_len.items()))
if sorted(by_len) != [2, 4, 6, 8] or [by_len[k] for k in (2, 4, 6, 8)] != [2, 4, 8, 16]:
    rg_bad.append(("new copy language", sorted(by_len.items())))
eng = []
for prog_ in ("/(?i)${/([a-z]+)\\1/ & /[a-z]+/}/", "/(?i)${/([a-z])\\1/ & /[a-z]{2}/}/"):
    X116[0] = True
    a_ = P116(prog_)[0] is not None
    X116[0] = False
    c_ = P116(prog_)[0] is not None
    X116[0] = True
    eng.append((prog_, "legal" if a_ else "refused", "legal" if c_ else "refused"))
    print("   %s: RESOLVE116 %s, the control %s" % eng[-1])
if [(x[1], x[2]) for x in eng] != [("refused", "refused"), ("legal", "refused")]:
    rg_bad.append(("engine", eng))
check("REGULAR116", not rg_bad, "old witness finite and formable, new witness unbounded; engine as the reading: %s" % (   # noqa: F821
    rg_bad or "all as stated"))

# ================================================================== OPEN116: every open cell this lane marks, its sentence and its runs
unit116("OPEN116", "each OPEN cell the review's dispositions mark: its slug written `OPEN (slug)` in the base piece "
        "(or the details entry for GRID-3 (d)), its slug on the details `slugs:` line, and every answer it prints "
        "re-run (RESOLVE116, python `re` for a reading no engine builds, or the in-force engine)")


def piece116(docs, tag):
    for f_ in DOCF:                                          # noqa: F821
        t = docs[f_]
        m = re.search(r"\n### [^\n]*\[%s\][^\n]*\n" % re.escape(tag), t)
        if m and not f_.endswith("_details.md"):
            end = t.find("\n### ", m.end())
            return t[m.start():end if end > 0 else len(t)]
        m = re.search(r"\n## %s — [^\n]*\n" % re.escape(tag), t)
        if m and f_.endswith("_details.md"):
            end = t.find("\n## ", m.end())
            return t[m.start():end if end > 0 else len(t)]
    return ""


def ws116(s):
    return re.sub(r"\s+", " ", s)


def det116(docs, tag):
    for f_ in ("core_details.md", "library_details.md", "parked_details.md"):
        m = re.search(r"\n## %s — [^\n]*\n" % re.escape(tag), docs[f_])
        if m:
            end = docs[f_].find("\n## ", m.end())
            return docs[f_][m.start():end if end > 0 else len(docs[f_])]
    return ""


def re_whole(rx, cond):
    return lambda t: (lambda m: bool(m) and cond(m))(re.fullmatch(rx, t))


def widened_members(t, rx):
    return [r_ for r_ in recasings1132(t) if re.fullmatch(rx, r_) and re.fullmatch(r".{3}", r_)]   # noqa: F821


wm = widened_members("aaa", r"(?P<c>a*)(?P<e>A*)")
wl = [(r_, "aaa"[slice(*re.fullmatch(r"(?P<c>a*)(?P<e>A*)", r_).span("c"))]) for r_ in wm]
if s116("s5"):
    wm = wm[:3]
OPEN_T = [   # (slug, tag where marked, phrase in that piece, [(what, typed answer, run)])
    ("flag-inside-and-side", "core/holes/resolve", "OPEN (flag-inside-and-side)",
     [("`/(?i)${A}/` on `AB`", "FAILS", lambda: W116(P116("/(?i)${A}/", [EV_A])[0], "AB")),
      ("`/(?i)${A & A}/` on `AB`, widened", "HOLDS", lambda: W116(P116("/(?i)${A & A}/", [EV_A])[0], "AB")),
      ("`/(?i)${A & A}/` on `aB`, widened", "HOLDS", lambda: W116(P116("/(?i)${A & A}/", [EV_A])[0], "aB")),
      ("`/(?i)${A & A}/` on `AB`, the side's flag winning (each side under `(?i:..)` first, the flag inside it "
       "scoped)", "FAILS", lambda: "HOLDS" if re.fullmatch(r"(?i:(?-i:ab))", "AB") else "FAILS")]),
    ("case-split-by-spelling", "core/holes/resolve", "OPEN (case-split-by-spelling)",
     [("`/(?i)${/x(?!ab)../}/` on `xab`", "FAILS", lambda: W116(P116("/(?i)${/x(?!ab)../}/")[0], "xab")),
      ("`/(?i)${/x(?!ab)../ & /x.*/}/` on `xab`", "HOLDS", lambda: W116(P116("/(?i)${/x(?!ab)../ & /x.*/}/")[0], "xab")),
      ("`any_case(/(?=[a-z])[A-Z]x/)` on `ax`", "HOLDS", lambda: W116(P116("any_case(/(?=[a-z])[A-Z]x/)")[0], "ax")),
      ("`any_case(/[a-z]x/ & /[A-Z]x/)` holds on any of 820 texts", "FAILS",
       lambda: "HOLDS" if any(P116("any_case(/[a-z]x/ & /[A-Z]x/)")[0].whole(t_) for t_ in texts116("aAbBxXzZ7", 3)) else "FAILS")]),
    ("bound-and-environment", "core/holes/resolve", "OPEN (bound-and-environment)",
     [("the reading, C in a library that sets nothing, on `id-BLAH`", "FAILS",
       lambda: W116(P116("/id-${C}/", [("C", "/[a-z]+/ & /b.*/", False)], True)[0], "id-BLAH")),
      ("C resolved in the program's environment, on `id-BLAH`", "HOLDS",
       lambda: W116(P116("/id-${C}/", [("C", "/[a-z]+/ & /b.*/", True)], True)[0], "id-BLAH"))]),
    ("no-flag-nonregular-and", "core/holes/resolve", "OPEN (no-flag-nonregular-and)",
     [("judged on the stretch, `<abab>`", "HOLDS", lambda: W116(P116("/<${/([a-z]+)\\1/ & /[a-z]+/}>/")[0], "<abab>")),
      ("judged on the stretch, `<aba>`", "FAILS", lambda: W116(P116("/<${/([a-z]+)\\1/ & /[a-z]+/}>/")[0], "<aba>")),
      ("under `(?i)` the same `&`, line 4's error", "refused",
       lambda: "refused" if P116("/(?i)${/([a-z]+)\\1/ & /[a-z]+/}/")[0] is None else "legal")]),
    ("widened-labels", "core/holes/resolve", "OPEN (widened-labels)",
     [("the members on `aaa`", "aaa aaA aAA AAA", lambda: " ".join(sorted(wm, key=lambda x: (x.count("A"), x)))),
      ("`(c: \"aa\")` holds under", "aaA", lambda: " ".join(r_ for r_, c_ in wl if c_ == "aa"))]),
    ("listed-place-own-name", "core/labels/rule/gates", "OPEN (listed-place-own-name)",
     [("a list no label: `rx.h` reads the place, `3xx`", "HOLDS",
       lambda: "HOLDS" if re_whole(r"(\d)xx", lambda m: int(m.group(1)) < 5)("3xx") else "FAILS"),
      ("a list no label, `7xx`", "FAILS",
       lambda: "HOLDS" if re_whole(r"(\d)xx", lambda m: int(m.group(1)) < 5)("7xx") else "FAILS"),
      ("the list written there: the in-force engine", "refused",
       lambda: "refused" if run11("N5(A)", ["A := /(?<h>\\d)/", "N5(rx) := /${[(=) = rx]}xx/ & (rx.h: <5)"])[0] is None else "legal")]),   # noqa: F821
    ("index-as-reference", "core/operators/bindings/reference-call", "OPEN (index-as-reference)",
     [("`n` that setting, `7,3`", "HOLDS", lambda: "HOLDS" if re_whole(r"(\d),(\d)", lambda m: int(m.group(2)) < 5)("7,3") else "FAILS"),
      ("`n` that setting, `3,7`", "FAILS", lambda: "HOLDS" if re_whole(r"(\d),(\d)", lambda m: int(m.group(2)) < 5)("3,7") else "FAILS"),
      ("`n` the label `A.d`, `3,7`", "HOLDS",
       lambda: "HOLDS" if re_whole(r"(\d),(\d)", lambda m: min(int(m.group(1)), int(m.group(2))) < 5)("3,7") else "FAILS"),
      ("a reference names a label: the in-force engine", "refused",
       lambda: "refused" if run11("twice(A) & anysmall(A.d[2])", TW + ["anysmall(=n) := some(@n, < 5)"])[0] is None else "legal")]),   # noqa: F821
    ("GRID-3 (d)", "core/operators/bindings/reference-call", "THE SENTENCE read literally gives the opposite",
     [("the derivation, `anyone(h)` on `12`", "HOLDS",
       lambda: (lambda P: W116(P, "12"))(run11("/(?<h>\\d)\\d/ & /\\d(?<h>\\d)/ & anyone(h)", ["anyone(=n) := some(@n, \"1\")"])[0])),   # noqa: F821
      ("on `21`", "HOLDS",
       lambda: (lambda P: W116(P, "21"))(run11("/(?<h>\\d)\\d/ & /\\d(?<h>\\d)/ & anyone(h)", ["anyone(=n) := some(@n, \"1\")"])[0])),   # noqa: F821
      ("on `33`", "FAILS",
       lambda: (lambda P: W116(P, "33"))(run11("/(?<h>\\d)\\d/ & /\\d(?<h>\\d)/ & anyone(h)", ["anyone(=n) := some(@n, \"1\")"])[0]))]),   # noqa: F821
]
op_bad = []
for slug, tag, phrase, rows in OPEN_T:
    pc = piece116(DOCS116, tag)
    dt = det116(DOCS116, tag)
    has = ws116(phrase) in ws116(pc)
    sl = slug.startswith("GRID") or re.search(r"(?m)^slugs: .*\b%s\b" % re.escape(slug), dt) is not None
    print("   %s [%s] phrase %s, slug %s" % (slug, tag, "found" if has else "MISSING", "listed" if sl else "MISSING"))
    if not has or not sl:
        op_bad.append((slug, "phrase" if not has else "slug"))
    for what, want, fn in rows:
        try:
            got = fn()
        except Exception as ex:                             # noqa: BLE001
            got = "CRASH %s" % ex
        print("      %-70s typed %-16s run %s" % (what[:70], want, got))
        if got != want:
            op_bad.append((slug, what[:50], want, got))
check("OPEN116", not op_bad, "%d open cells; not as printed: %s" % (len(OPEN_T), op_bad or "none"))   # noqa: F821

# ================================================================== NAMEGRID116
unit116("NAMEGRID116", "the name grid of the touched pieces: spelling x occurrences x read kind; each cell its deciding "
        "sentence READ from its piece and a run through the in-force engine (predfold1132's front end); an undecided "
        "cell printed with its slug, not skipped")
AH = "A := /(?<h>\\d)/"
ISO116 = "isodate := [year = /\\d{4}/] SEQ \"-\" SEQ [month = /\\d\\d/] SEQ \"-\" SEQ [day = /\\d\\d/]"
RS = "Rs(l=, v) := /${[l = [p = v]]}xx/"
WW = "W(l=, v) := /<${[l = v]}>/"
BP = "B(rx) := /${[p = rx]}xx/"
DX116 = "D(l=) := /(?<:${l}>\\d),(?<:${l}>\\d)/"
REV = "rev(p, q) := q SEQ \",\" SEQ p"
G116 = [   # (spelling, occurrences, read kind, program, binds, expected, deciding tag, its sentence, texts)
    ("A.d", "a body placing it twice", "plain", "twice(A) & (A.d: <5)", TW, "legal", "core/labels/paths/binding-prefix",
     "`pair(A)` and `twice(A)` place A twice", [("7,3", "HOLDS"), ("3,7", "FAILS")]),
    ("A.d", "a body placing it twice", "group", "twice(A) & some(@A.d, <5)", TW, "legal", "core/labels/paths/binding-prefix",
     "the group question sees both", [("3,7", "HOLDS"), ("7,7", "FAILS")]),
    ("A.d[1]", "a body placing it twice", "index", "twice(A) & (A.d[1]: <5)", TW, "legal",
     "core/labels/paths/binding-prefix", "a body's placements included", [("7,3", "FAILS"), ("3,7", "HOLDS")]),
    ("A.d", "a body reordering its arguments", "plain", "rev(A, A) & (A.d: <5)", ["A := /(?<d>\\d)/", REV], "legal",
     "core/labels/paths/binding-prefix", "the last setting is p's, the second digit", [("7,3", "HOLDS"), ("3,7", "FAILS")]),
    ("A.d[1]", "a body reordering its arguments", "index", "rev(A, A) & (A.d[1]: <5)", ["A := /(?<d>\\d)/", REV], "legal",
     "core/labels/paths/binding-prefix", "a body's placements included", [("7,3", "FAILS"), ("3,7", "HOLDS")]),
    ("x", "a symbol placed twice", "plain", "D(x=) & (x: <5)", [DX116], "legal", "core/labels/paths/binding-prefix",
     "A symbol a body places twice gives the caller's name two settings", [("7,3", "HOLDS"), ("3,7", "FAILS")]),
    ("x", "a symbol placed twice", "group", "D(x=) & some(@x, <5)", [DX116], "legal", "core/labels/paths/binding-prefix",
     "A symbol a body places twice gives the caller's name two settings", [("3,7", "HOLDS"), ("7,7", "FAILS")]),
    ("x.h", "a symbol above the body's gate", "plain", "Rs(x=, A) & (x.h: <5)", [AH, RS], "refused",
     "core/labels/rule/gates", "above a gate it names that upper label, so a read past the gate is an error", []),
    ("x.p.h", "a symbol above the body's gate", "plain", "Rs(x=, A) & (x.p.h: <5)", [AH, RS], "legal",
     "core/labels/rule/sent-over-body-label", "`x.p.h` names the gate", [("3xx", "HOLDS"), ("7xx", "FAILS")]),
    ("x.h", "a symbol beside the caller's label", "plain", "W(x=, [a = A]) & (x.h: <5)", [AH, WW], "legal",
     "core/labels/rule/gates", "beside any label the caller wrote", [("<3>", "HOLDS"), ("<7>", "FAILS")]),
    ("a.h", "the caller's label beside a symbol", "plain", "W(x=, [a = A]) & (a.h: <5)", [AH, WW], "legal",
     "core/labels/rule/gates", "the label it writes directly on it", [("<3>", "HOLDS"), ("<7>", "FAILS")]),
    ("B.p.h", "one level, a placed parameter", "plain", "B(A) & (B.p.h: <5)", [AH, BP], "legal",
     "core/labels/rule/gates", "inside a body the parameter's name", [("3xx", "HOLDS"), ("7xx", "FAILS")]),
    ("B.p.a.h", "the caller's label on the argument", "plain", "B([a = A]) & (B.p.a.h: <5)", [AH, BP], "refused",
     "core/labels/rule/gates", "Every such name opens its level and none is a step under another", []),
    ("a.h", "the caller's label on the argument", "plain", "B([a = A]) & (a.h: <5)", [AH, BP], "legal",
     "core/labels/rule/gates", "the label it writes directly on it", [("3xx", "HOLDS"), ("7xx", "FAILS")]),
    ("d.year", "a path as a reference", "reference", "[d = isodate] & small(d.year)", [ISO116, "small(=n) := (n: < 2100)"],
     "legal", "core/operators/bindings/reference-call", "A path is a reference.",
     [("1999-01-02", "HOLDS"), ("2200-01-02", "FAILS")]),
    ("d.yr", "a path that is an error as a read", "reference", "[d = isodate] & small(d.yr)",
     [ISO116, "small(=n) := (n: < 2100)"], "refused", "core/operators/bindings/reference-call",
     "A path that is an error as a read is the same error here.", []),
    ("n", "a reference passed on", "reference", "[d = digit] & fwd(d)", ["digit := /\\d/", "fwd(=n) := big(n)",
                                                                       "big(=n) := (n: > 1)"], "legal",
     "core/operators/bindings/reference-call", "A reference can be passed on.", [("3", "HOLDS"), ("1", "FAILS")]),
    ("x", "a symbol's caller name as a reference", "reference", "S(x=) & big(x)",
     ["S(a=) := [a = /\\d/] & (a: < 5)", "big(=n) := (n: > 1)"], "legal", "core/operators/bindings/reference-call",
     "A symbol's name is a label.", [("3", "HOLDS"), ("1", "FAILS"), ("7", "FAILS")]),
    ("a", "a symbol's body name, sent", "reference", "S(x=) & big(a)",
     ["S(a=) := [a = /\\d/] & (a: < 5)", "big(=n) := (n: > 1)"], "refused", "core/operators/bindings/reference-call",
     "`S(x=) & big(a)` is the same error", []),
    ("a", "a symbol's body name, declined", "reference", "S(_=) & big(a)",
     ["S(a=) := [a = /\\d/] & (a: < 5)", "big(=n) := (n: > 1)"], "refused", "core/operators/bindings/reference-call",
     "no caller label `a`", []),
    ("A.d", "a body placing it twice, as a reference", "reference", "twice(A) & anysmall(A.d)",
     TW + ["anysmall(=n) := some(@n, < 5)"], "legal", "core/operators/bindings/reference-call",
     "`@n` over `twice(A)`'s `A.d` reads both", [("3,7", "HOLDS"), ("7,7", "FAILS")]),
    ("rx.h", "a listed place, read by the parameter's name", "plain", "N5(A)",
     ["A := /(?<h>\\d)/", "N5(rx) := /${[(=) = rx]}xx/ & (rx.h: <5)"], "open listed-place-own-name",
     "core/labels/rule/gates", "OPEN (listed-place-own-name)", []),
    ("A.d[2]", "an index sent as a reference", "reference", "twice(A) & anysmall(A.d[2])",
     TW + ["anysmall(=n) := some(@n, < 5)"], "open index-as-reference", "core/operators/bindings/reference-call",
     "OPEN (index-as-reference)", []),
    ("h", "a name both sides of `&` set, as a reference", "reference", "/(?<h>\\d)\\d/ & /\\d(?<h>\\d)/ & anyone(h)",
     ["anyone(=n) := some(@n, \"1\")"], "open GRID-3 (d)", "core/operators/bindings/reference-call",
     "THE SENTENCE read literally gives the opposite", []),
]
if s116("s6"):
    G116[7] = G116[7][:5] + ("legal",) + G116[7][6:]
g_bad, g_und = [], []
for sp_, occ_, kind_, e_, b_, want, tag, sent, tx_ in G116:
    Pg, err = run11(e_, b_)                                  # noqa: F821
    got = "legal" if Pg is not None else ("CRASH" if (err or "").startswith("CRASH") else "refused")
    has = ws116(sent) in ws116(piece116(DOCS116, tag))
    if want.startswith("open "):
        g_und.append((sp_, occ_, want[5:]))
        print("   UNDECIDED `%s` %s (%s): %s [%s \"%s\"%s]; the in-force engine %s" % (
            sp_, occ_, kind_, want, tag, sent, "" if has else " MISSING", got))
        if not has:
            g_bad.append((sp_, occ_, "open cell not marked"))
        continue
    bad = [(t_, w_) for t_, w_ in tx_ if Pg is not None and W116(Pg, t_) != w_]
    print("   DECIDED `%s` %s (%s): %s%s [%s \"%s\"%s]" % (sp_, occ_, kind_, got, (" " + str(bad)) if bad else "", tag,
                                                          sent[:60], "" if has else " MISSING"))
    if got != want or bad or not has:
        g_bad.append((sp_, occ_, kind_, want, got, bad, has, (err or "")[:80]))
check("NAMEGRID116", not g_bad, "%d cells: decided %d, undecided %d (%s); disagreeing: %s" % (   # noqa: F821
    len(G116), len(G116) - len(g_und), len(g_und), [u[2] for u in g_und], g_bad or "none"))

# ================================================================== SWEEP116 + ERRSWEEP116
unit116("SWEEP116", "every printed three-mode line of the six documents now, judged by RESOLVE116 (or the in-force "
        "engine behind REF1132): a line kept verbatim from START116 keeps the verdict predfold1132's engine gave it "
        "there (the CONTROL, X116 off: the prefilter and the spelling test back; a ratchet, so the lines no evidence "
        "runs stay as their owners declared); a new or changed line gives its printed answers in every mode")
MOVES116 = {"/(?i)${/([a-z])\\1/ & /[a-z]{2}/}/"}          # F-4: the old witness, under the reading, has an automaton
OK3_116 = ("engine same", "RESOLVE same")
OKE_116 = ("engine refused", "RESOLVE refused (compile)", "RESOLVE refused (unruled)")


def rows116(docs, on):
    X116[0] = on
    try:
        return census1132(docs)[0]                           # noqa: F821
    finally:
        X116[0] = True


rows_old = rows116(OLDDOCS116, False)
rows_old_new = rows116(OLDDOCS116, True)
rows_now = rows116(DOCS116, True)
if s116("s7"):
    i_ = next(i for i, r in enumerate(rows_now) if r[4] == "rev(A, A) & (A.d: <5)")
    rows_now[i_] = rows_now[i_][:8] + (("engine MOVES", "planted"),)
K_OLD = {(r[2], r[4], OLDDOCS116[r[0]].split("\n")[r[1] - 1]): r for r in rows_old}
mv = sorted({ro[4] for ro, rn in zip(rows_old, rows_old_new) if ro[8] != rn[8]})
print("   START116 under RESOLVE116 against the control: moved %s (typed MOVES116 %s)" % (mv, sorted(MOVES116)))
sw_bad, sw_new, sw_kept, sw_n = [], [], 0, 0
es_bad, es_new, es_n = [], [], 0
for r in rows_now:
    f, ln, kind, field, pt, bs, cl, vo, vn = r
    old = K_OLD.get((kind, pt, DOCS116[f].split("\n")[ln - 1]))
    if kind == "three-mode":
        sw_n += 1
        if old is not None:
            sw_kept += 1
            if vn[0] != old[8][0]:
                sw_bad.append((f, ln, pt[:80], "KEPT LINE, VERDICT MOVED", "%s -> %s" % (old[8][0], vn[0])))
            continue
        sw_new.append((f, ln, pt[:90]))
        if vn[0] not in OK3_116:
            sw_bad.append((f, ln, pt[:80], vn[0], vn[1][:120]))
    else:
        es_n += 1
        if old is not None:
            if vn[0] != old[8][0]:
                es_bad.append((f, ln, pt[:80], "KEPT LINE, VERDICT MOVED", "%s -> %s" % (old[8][0], vn[0])))
            continue
        es_new.append((f, ln, pt[:80], vn[0]))
        if vn[0] not in OKE_116:
            es_bad.append((f, ln, pt[:80], vn[0], vn[1][:120]))
gone = sorted({r[4] for r in rows_old} - {r[4] for r in rows_now})
for x_ in sw_new:
    print("   NEW OR CHANGED %s:%d `%s`" % x_)
for x_ in sw_bad:
    print("   SWEEP BAD %s:%d `%s` %s %s" % x_)
print("   %d three-mode lines (%d kept verbatim, %d new or changed); gone from the documents: %s" % (
    sw_n, sw_kept, len(sw_new), gone))
check("SWEEP116", sw_n >= 550 and len(sw_new) >= 1 and not sw_bad and set(mv) == MOVES116 and set(gone) <= MOVES116,   # noqa: F821
      "%d three-mode lines, %d new or changed; bad %s; moved at START116 %s (typed %s); gone %s" % (
          sw_n, len(sw_new), sw_bad[:3] or "none", mv, sorted(MOVES116), gone))

unit116("ERRSWEEP116", "every printed compile-error line now: kept verbatim, the control's verdict at START116; new or "
        "changed, refused by the kind the rule names")
if s116("s8"):
    es_bad.append(("planted", 0, "planted", "engine LEGAL", ""))
for x_ in es_new:
    print("   NEW OR CHANGED ERROR LINE %s:%d `%s` %s" % x_)
for x_ in es_bad:
    print("   ERRSWEEP BAD %s:%d `%s` %s %s" % x_)
check("ERRSWEEP116", es_n >= 50 and len(es_new) >= 3 and not es_bad, "%d compile-error lines (%d new or changed); "   # noqa: F821
      "bad %s" % (es_n, len(es_new), es_bad[:3] or "none"))

# ================================================================== SPELL116
OLDSP116 = re.compile(r"an explicit `i` or `-i` in force at the hole it is inserted in|is inherited, replacing them|"
                      r"names a label the caller has set|for a symbol the name the caller sends|"
                      r"In a hole or an argument a complement is resolved|the symbol was declined, there is no name to "
                      r"send|\(\[a-z\]\)\\1/ & /\[a-z\]\{2\}|member of rx up to letter case|placed more than once in "
                      r"the caller's text|condition 1 is the one use|The same holds where an operation cannot yield|"
                      r"reads the setting written last before the read")
unit116("SPELL116", "every non-quote, non-history line (predfix115's reader, as predfold1132 uses it) carries none of "
        "the forms the review's fixes retire; the control: the same reader at START116 finds them")
SPD116 = dict(DOCS116)
if s116("s9"):
    SPD116["core.md"] = SPD116["core.md"] + "\n- planted: names a label the caller has set.\n"
_j116 = _src1132.index("def spell1132(docs, rx):")
exec(compile(_src1132[_j116:_src1132.index("\nSPD1132 = ", _j116)], P1132, "exec"), globals())   # noqa: S102  verbatim
OLDSP115 = None
sp_now, sp_old = spell1132(SPD116, OLDSP116), spell1132(OLDDOCS116, OLDSP116)   # noqa: F821
for x_ in sp_now:
    print("   RETIRED FORM %s:%d `%s`" % x_)
print("   control at START116: %d hits (%s)" % (len(sp_old), sorted(set(x_[2] for x_ in sp_old))))
check("SPELL116", not sp_now and len(sp_old) >= 8, "retired forms now %d; the control at START116 finds %d" % (   # noqa: F821
    len(sp_now), len(sp_old)))

# ================================================================== QUOTES116
unit116("QUOTES116", "every base line this lane added or changed (against START116): each double-quoted span of 12 "
        "characters or more (split at an elision `...`) a verbatim substring of the record at REC116 or of the "
        "documents at START116, whitespace normalised")
RECN116 = re.sub(r"\s+", " ", REC_T116)
OLDN116 = re.sub(r"\s+", " ", "\n".join(OLDDOCS116.values()))
qt_n, qt_bad, qt_l = 0, [], 0
for f_ in ("core.md", "library.md", "parked.md"):
    old_set = set(re.sub(r"\n  +", " ", OLDDOCS116[f_]).split("\n"))
    t_ = re.sub(r"\n  +", " ", DOCS116[f_])
    if s116("s10") and f_ == "core.md":
        t_ = t_.replace("so there is only one crossing, and it has a name on each side", "so there is one crossing, "
                        "and it has a name on each side", 1)
    for l_ in t_.split("\n"):
        if l_ in old_set:
            continue
        qt_l += 1
        for seg in l_.split('"')[1::2]:
            for sub in re.split(r" ?\.\.\. ?", seg):
                sub = re.sub(r"\s+", " ", sub).strip()
                if len(sub) < 12:
                    continue
                qt_n += 1
                if sub not in RECN116 and sub not in OLDN116:
                    qt_bad.append((f_, sub[:80]))
for x_ in qt_bad:
    print("   NOT IN THE RECORD %s: %s" % x_)
check("QUOTES116", qt_l >= 20 and qt_n >= 10 and not qt_bad, "%d changed base lines, %d quoted spans; not found: %s" % (   # noqa: F821
    qt_l, qt_n, qt_bad or "none"))

# ================================================================== MARKS116 (F-7, F-1)
unit116("MARKS116", "each F-7 / F-1 site carries its house mark `[REVERSED|WITHDRAWN|AMENDED|SETTLED <date> by <slug> "
        "(record \"<title>\")]` in its details entry, on the item named, the title an existing record heading; the "
        "control: none of them at START116")
MK = [   # (details tag, kind, slug, a distinctive part of the marked item)
    ("core/holes/flags/in-filter", "REVERSED", "resolve-then-insert", "\"flags-in-filter: both sides inherit.\""),
    ("core/holes/flags/in-filter", "REVERSED", "resolve-then-insert", "\"flags-in-filter: i cannot think of a different solution."),
    ("core/holes/flags/in-filter", "WITHDRAWN", "resolve-then-insert", "\"flags-warning: yes when it works."),
    ("core/holes/flags/in-filter", "AMENDED", "resolve-then-insert", "the sides inherit an explicit `i` only (the manager's reading (b))"),
    ("core/holes/flags/in-filter", "SETTLED", "resolve-then-insert", "resolve the expression on its own, then insert the result wrapped"),
    ("core/holes/flags/in-filter", "AMENDED", "resolve-then-insert", "neither side inherits (a filter operand judging its stretch"),
    ("core/diagnostics/warnings", "WITHDRAWN", "resolve-then-insert", "\"flags-warning: yes when it works."),
    ("core/labels/paths/binding-prefix", "REVERSED", "settings-counted-where-set", "(ANS-2d, the manager's) uses counted in the referencing"),
    ("core/labels/paths/warning-count", "SETTLED", "settings-counted-where-set", "which placements it counts NOT ruled"),
    ("core/labels/paths/warning-count", "SETTLED", "settings-counted-where-set", "part on the same count — UNTESTED"),
    ("core/operators/bindings/reference-call", "AMENDED", "reference-forms", "\"param-reference: yes all four.\""),
    ("core/operators/bindings/reference-call", "SETTLED", "reference-forms", "open cell (review r115 GRID-3 (a))"),
    ("core/operators/bindings/reference-call", "SETTLED", "reference-forms", "open cell (GRID-3 (b))"),
    ("core/operators/bindings/reference-call", "SETTLED", "reference-forms", "open cell (GRID-3 (c))"),
    ("core/holes/bare-condition/nested-scope", "AMENDED", "resolve-then-insert", "a used piece takes the flags at its hole"),
    ("lib/modifiers/any-case", "SETTLED", "resolve-then-insert", "\"primitive-transforms: I understand why any_case"),
]
TITLES116 = set(re.findall(r"(?m)^### (.*)$", REC_T116))
DM116 = dict(DOCS116)
if s116("s11"):
    DM116["core_details.md"] = DM116["core_details.md"].replace("[REVERSED 2026-11-28 by settings-counted-where-set", "[", 1)
mk_bad, mk_ctrl = [], 0
for tag, kind, slug, part in MK:
    ent = det116(DM116, tag)
    items = [l_ for l_ in ent.split("\n") if part in l_]
    ok_ = False
    for l_ in items:
        m = re.search(r"\[%s 20\d\d-\d\d-\d\d by %s \(record \"(.*?)\"\)(?::[^\]]*)?\]" % (kind, re.escape(slug)), l_)
        if m and any(m.group(1).startswith(t_) or t_.startswith(m.group(1)) for t_ in TITLES116 if slug in t_):
            ok_ = True
    if any(re.search(r"\[%s 20\d\d-\d\d-\d\d by %s" % (kind, re.escape(slug)), l_)
           for l_ in det116(OLDDOCS116, tag).split("\n") if part in l_):
        mk_ctrl += 1
    print("   %-44s %-9s %-26s %s" % (tag, kind, slug, "marked" if ok_ else "UNMARKED (%d items)" % len(items)))
    if not ok_:
        mk_bad.append((tag, kind, part[:40]))
check("MARKS116", not mk_bad and mk_ctrl == 0, "%d sites; unmarked %s; marked already at START116 %d" % (   # noqa: F821
    len(MK), mk_bad or "none", mk_ctrl))

# ================================================================== TAGS116
MGR116 = "2026-11-30 MANAGER — review r116 (predfold1132): the dispositions, ruled; no owner words"
unit116("TAGS116", "every piece in the `tags:` line of the record entry \"%s\" has a details entry citing it" % MGR116)
i_ = REC_T116.index("### " + MGR116)
tm = re.search(r"^tags: (.*)$", REC_T116[i_:].split("\n### ", 1)[0], re.M)
tg_bad, tgs = [], (tm.group(1).split() if tm else [])
DT116 = dict(DOCS116)
if s116("s12"):
    DT116["core_details.md"] = DT116["core_details.md"].replace(MGR116, "planted")
for tg in tgs:
    if MGR116 not in det116(DT116, tg):
        tg_bad.append(tg)
print("   tags: %s" % tgs)
check("TAGS116", len(tgs) >= 9 and not tg_bad, "%d tagged pieces; not citing the entry: %s" % (len(tgs), tg_bad or "none"))   # noqa: F821

# ================================================================== SUCCESSOR116
unit116("SUCCESSOR116", "every in-force model re-run: predfold1132 in full (its SUCCESSOR1132 re-runs predfix115 and "
        "the 27 before it); each red DECLARED in predfix116_succ_decl.tsv by predfix90's `red_key10` key under "
        "predfold1130's CANON1130 (both loaded through predfold1132, verbatim); a traceback never")
_i116 = _src1132.index("P90_1132 = os.path.join(")
exec(compile(_src1132[_i116:_src1132.index("DECLF1132 = os.path.join(")], P1132, "exec"), globals())   # noqa: S102
DECLF116 = os.path.join(HERE116, "predfix116_succ_decl.tsv")
SD116 = {}
if os.path.exists(DECLF116):
    for l_ in builtins.open(DECLF116, encoding="utf-8").read().split("\n"):
        if l_ and not l_.startswith("#"):
            m_, r_, cls_, why_, key_ = l_.split("\t", 4)
            SD116.setdefault(m_, {})[r_] = (cls_, key_, why_)
if s116("s13"):
    SD116.setdefault("predfold1132", {})["PLANTED"] = ("planted", "planted", "planted")
SCR116 = os.environ.get("PREDFIX116_SUCCDIR", "")
RD116 = os.environ.get("PREDFIX116_READDUMP") == "1"
sc_bad, sc_seen, sc_outs = [], [], {}
if not LIGHT116 or RD116:
    SUB116 = os.path.join(SCR116, "p1132")
    if not SCR116 or not os.path.isdir(SCR116):
        sc_bad.append(("PREDFIX116_SUCCDIR", SCR116, "NOT A DIRECTORY"))
    elif not RD116 and os.listdir(SCR116):
        sc_bad.append(("PREDFIX116_SUCCDIR", SCR116, "NOT EMPTY (a stale dump is read as a model)"))
    elif not RD116:
        os.mkdir(SUB116)
        env = {k: v for k, v in os.environ.items() if not k.startswith(PREFIX116 + ("PREDFIX116_",))}
        env["PREDFOLD1132_SUCCDIR"] = SUB116
        o_ = subprocess.run([sys.executable, "-I", "-B", P1132], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, env=env, timeout=14000).stdout
        builtins.open(os.path.join(SCR116, "predfold1132.out"), "w", encoding="utf-8").write(o_)
    if os.path.isdir(SCR116) and os.path.exists(os.path.join(SCR116, "predfold1132.out")):
        sc_outs["predfold1132"] = builtins.open(os.path.join(SCR116, "predfold1132.out"), encoding="utf-8").read()
    for mname, out in sorted(sc_outs.items()):
        lines_ = out.rstrip("\n").split("\n")
        last = lines_[-1]
        mm = re.match(r"%s_model: (\d+) checks, (\d+) failed(?: \(([^)]*)\))?$" % mname, last)
        reds = {}
        if mm and not any(x_.startswith("Traceback") for x_ in lines_):
            for r in [x_.strip() for x_ in (mm.group(3) or "").split(",") if x_.strip()]:
                fl_ = next((l_ for l_ in lines_ if l_.startswith("FAIL %s:" % r)), "")
                c_, k_ = red_key10(r, lines_, fl_)           # noqa: F821
                reds[r] = (c_, canon1130(k_))                # noqa: F821
        else:
            reds["TRACEBACK"] = ("TRACEBACK", last)
        decl = SD116.get(mname, {})
        print("   %-13s last line: %s" % (mname, last[:150]))
        for r, (cls_, key_) in sorted(reds.items()):
            sc_seen.append((mname, r, cls_, key_))
            d_ = decl.get(r)
            if cls_ == "TRACEBACK" or d_ is None or d_[1] != key_:
                sc_bad.append((mname, r, "UNDECLARED" if d_ is None else ("KEY CHANGED" if cls_ != "TRACEBACK" else cls_)))
        for r in sorted(set(decl) - set(reds)):
            sc_bad.append((mname, r, "DECLARED, NOW GREEN"))
    WD116 = os.environ.get("PREDFIX116_WRITEDECL", "")
    if WD116:
        with builtins.open(WD116, "w", encoding="utf-8") as fh:
            fh.write("# model\tred\tclass\twhy\tkey (red_key10 under CANON1130: the red's own FAIL line text, list "
                     "literals sorted)\n")
            for mname, r, cls_, key_ in sc_seen:
                fh.write("%s\t%s\t%s\t%s\t%s\n" % (mname, r, cls_, SD116.get(mname, {}).get(r, ("", "", "WHY?"))[2], key_))
    for x_ in sc_bad:
        print("   NOT AS DECLARED %s %s: %s" % x_)
    check("SUCCESSOR116", len(sc_outs) == 1 and not sc_bad, "%d model read (predfold1132, which reads the 28 before "   # noqa: F821
          "it), %d reds, each against its declared key (%d declared): %s" % (
              len(sc_outs), len(sc_seen), sum(len(v) for v in SD116.values()), sc_bad or "all as declared"))
else:
    print("   LIGHT: SUCCESSOR116 not run")

PLANTS116 = {"s1": "RULE116", "s2": "RULE116", "s3": "RULE116", "s4": "REGULAR116", "s5": "OPEN116",
             "s6": "NAMEGRID116", "s7": "SWEEP116", "s8": "ERRSWEEP116", "s9": "SPELL116", "s10": "QUOTES116",
             "s11": "MARKS116", "s12": "TAGS116", "s13": "SUCCESSOR116"}
if SAB116 == "all":
    caught = []
    for q_, tgt in sorted(PLANTS116.items(), key=lambda kv: int(kv[0][1:])):
        env = dict(os.environ, PREDFIX116_SABOTAGE=q_, PREDFIX116_LIGHT="1")
        if q_ == "s13":
            env["PREDFIX116_READDUMP"] = "1"
        o_ = subprocess.run([sys.executable, "-I", "-B", MY116], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, env=env, timeout=3000)
        fl = [l_ for l_ in o_.stdout.split("\n") if l_.startswith("FAIL ")]
        ok_ = o_.returncode != 0 and any(l_.startswith("FAIL %s:" % tgt) for l_ in fl) and "Traceback" not in o_.stdout
        caught.append((q_, tgt, ok_))
        print("   PLANT %s -> %s: %s; FAIL lines: %s" % (q_, tgt, "CAUGHT" if ok_ else "NOT CAUGHT", [l_[:90] for l_ in fl]))
    check("PLANTS116", all(c_[2] for c_ in caught), "%d plants, caught %d" % (len(caught), sum(c_[2] for c_ in caught)))   # noqa: F821

failed116 = [n_ for n_, ok_ in RESULTS if not ok_]           # noqa: F821
print("predfix116_model: %d checks, %d failed%s" % (len(RESULTS), len(failed116),   # noqa: F821
                                                   (" (%s)" % ", ".join(failed116)) if failed116 else ""))
sys.exit(1 if failed116 else 0)

"""rsgen.py -- the pattern population of the restart-theory bounded check (restart_theory.md section 5).

    python3 -I rsgen.py > pool.txt

G0  EVERY sequence of 1..3 items from ITEMS (the grammar: literals, a class, \\b/\\B, fixed-width (?<=..)/(?<!..) of
    width 1-2, (?=..), *, +, ?, a bounded repeat, alternation, a starred group), alphabet {a,b,c}.
G1  the restart-hazard family CTX L(?:S L)Q T (r199 soundB's `CTX L(?:S L)* T`, generalised): every CTX in CTXS,
    L in LS, S in SS, Q in QS, T in TS.
G2  the known defects' witnesses, shrunk to the alphabet (each named; restart_theory.md section 4).
G3  (rev 2, r202 RS-16) the W = 3 hazard family `CTX3 L(?:S L)* T` (the modes lens's `(?<!xyz)L(?:S L)*T` over the
    alphabet), so Theorem 4's move threshold is reproduced at W = 3 too, not by one hand-planted W = 2 row."""
import itertools

ITEMS = ["a", "b", "c", "[ab]", r"\b", r"\B", "(?<=a)", "(?<!a)", "(?<=ab)", "(?<!ab)", "(?<!bc)", "(?=a)",
         "a*", "b+", "c?", "(?:ab)*", "(?:ba)+", "(?:a|bc)", "a{2}", "(?:b|)"]
CTXS = ["", r"\b", r"\B"] + ["(?<=%s)" % x for x in "abc"] + ["(?<!%s)" % x for x in "abc"] + \
       ["(?<=%s%s)" % xy for xy in itertools.product("abc", repeat=2)] + \
       ["(?<!%s%s)" % xy for xy in itertools.product("abc", repeat=2)]
LS = ["a", "ab", "[ab]"]
SS = ["b", "c", "bc", ""]
QS = ["*", "+", "?"]
TS = ["", "a", "b", "c", r"\b", "(?=a)", "c*"]
G2 = [
    # K182 (r199 ANS-1): CTX L(?:S L)* T on a seeded machine, the unconditional no-move reseed
    r"\ba(?:ba)*c", r"(?<!b)a(?:ba)*c", r"(?<![ab])a(?:ca)*b", r"\bab(?:cab)*c",
    # u3fixd2 F-4: the move-only rule on a primed machine (window 2), short moves
    r"(?<!bc)a(?:bca)*b", r"(?<!bc)ab(?:bcab)*c", r"(?<!ab)c(?:abc)*b", r"(?<!cb)a(?:cba)*c",
    # r199 B-1 (K < 0, the empty match after the look-behind) and r201 B-7 (its view-loop twin)
    r"(?<=ab)(?<!cab)c*", r"(?<=bc)(?<!abc)(?:abc)?", r"(?<=ab)\b", r"(?<=abc)\b", r"(?<=ab)c*",
    # r201 B-8 (a moved landing written with no reseed on a primed machine)
    r"(?<=bc)a(?:bca)*b", r"(?<=ab)c(?:abc)*a",
    # r201 D-2 (3d-D: the entry's accept skipped; width-0 handoffs, accepting entry cells)
    r"(?<=ab)a*", r"(?<=ab)(?=c)", r"a{0,2}(?=bc)", r"(?<=ab)c?",
]


CTX3 = ["(?<!abc)", "(?<!bca)", "(?<!cab)", "(?<=abc)", "(?<=bca)", "(?<!aba)"]
LS3 = ["a", "ab"]
SS3 = ["b", "bc", "c"]
TS3 = ["", "b", "c"]


def main():
    seen = set(); out = []
    def add(p, fam):
        if p and p not in seen: seen.add(p); out.append((fam, p))
    for k in (1, 2, 3):
        for seq in itertools.product(ITEMS, repeat=k): add("".join(seq), "G0")
    for ctx, l, s, q, t in itertools.product(CTXS, LS, SS, QS, TS):
        add("%s%s(?:%s%s)%s%s" % (ctx, l, s, l, q, t), "G1")
    for p in G2: add(p, "G2")
    for ctx, l, s, tl in itertools.product(CTX3, LS3, SS3, TS3): add("%s%s(?:%s%s)*%s" % (ctx, l, s, l, tl), "G3")
    for fam, p in out: print("%s\t%s" % (fam, p))


if __name__ == "__main__":
    main()

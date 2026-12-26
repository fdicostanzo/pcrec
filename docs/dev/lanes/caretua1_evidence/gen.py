#!/usr/bin/env python3
"""gen.py OUT N SEED -- N distinct short patterns with start anchors wherever the scan forecast can meet one: in groups,
called groups (defined in place, in DEFINE, inside a lookaround or a `{0}` item, calling each other, recursive),
lookarounds (one character and longer), nullable repeats, multiline, beside \\K, atomic and possessive items, and `&`
programs. One hex pattern a line."""
import random, sys
out, n, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
R = random.Random(seed)
ANCH = ["^", "^", "\\A", "\\G", "(?m:^)", "(?m:^)", "(?:\\A|(?<=\\n))", "(?<=x)", "(?<![^x])", "(?:^|(?<=x))"]
ITEM = ["a", "b", "x", "[ab]", "a+", "b*", "\\s", "a?", "(?:ab)?", "[a-c]*", "(?=a)", "(?!b)", "(?<=a)", "(?<!b)", "\\b", "a{0,3}", "", "\\n", "\\B"]
LONG = ["(?<=ab)", "(?<!ab)", "(?<=x\\n)", "(?=ab)", "(?!ab)", "(?<=a[ab])"]
RARE = ["\\K", "(?>a|ab)", "(?!)", "[^\\s\\S]", "a++", "(?:%s){0}", "(?:%s)?", "(?:%s)*", "(?=%s)", "(?!%s)", "(?<=%s)", "(?:%s){1,2}"]
END = ["", "", "$", "\\z", "\\Z", "(?m:$)"]
QUANT = ["", "", "+", "?", "*", "{1,2}", "{0}", "{2}", "?+"]


class G:
    def __init__(self):
        self.ngroups, self.ncalls = 0, R.choice([0, 0, 1, 2, 3])

    def item(self, d):
        r = R.random()
        if r < 0.20: return R.choice(ANCH)
        if r < 0.27: return R.choice(LONG)
        if r < 0.36 and d:
            t = R.choice(RARE)
            return t % self.seq(d - 1) if "%s" in t else t
        if r < 0.50 and d: return "(?:" + self.alt(d - 1) + ")" + R.choice(QUANT)
        if r < 0.62 and d and self.ncalls: return self.group(d - 1) + R.choice(QUANT)
        if r < 0.74 and self.ncalls: return "\x01" + R.choice(["", "", "?", "+"])
        return R.choice(ITEM)

    def group(self, d):
        self.ngroups += 1
        t = R.choice(["(%s)", "(%s)", "(?(DEFINE)(%s))", "(?=(%s))", "(?!(%s)c)", "(?:(%s)){0}", "(?<=(%s))"])
        return t % self.alt(d)

    def seq(self, d): return "".join(self.item(d) for _ in range(R.randint(1, 3)))
    def alt(self, d): return "|".join(self.seq(d) for _ in range(R.choice([1, 1, 2, 2, 3])))

    def pattern(self):
        p = self.alt(2) + R.choice(END)
        if "\x01" in p and not self.ngroups: p = self.group(1) + "(?:" + p + ")"
        while "\x01" in p:
            k = R.randint(0, self.ngroups) if R.random() < 0.1 else R.randint(1, self.ngroups)
            p = p.replace("\x01", "(?%s)" % (k or "R"), 1)
        if R.random() < 0.06: p = "(?:" + p + ")" + R.choice(["&", "|b&"]) + self.seq(0)
        return p


seen = {}
while len(seen) < n:
    p = G().pattern()
    if len(p) <= 90: seen.setdefault(p, None)
with open(out, "w") as f:
    for p in seen: f.write(p.encode("latin1").hex() + "\n")

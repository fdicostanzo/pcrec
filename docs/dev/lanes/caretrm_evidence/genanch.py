#!/usr/bin/env python3
"""genanch.py OUT N SEED -- N distinct short patterns with start anchors in every position the split's admission can
meet: alone, in one branch, in every branch, after an item that may be empty, behind a call, beside a lookaround, mixed
`^`/`\\A`/`\\G`/`(?m:^)`, dead branches. One hex pattern a line, for bytecmp.py."""
import random, sys
out, n, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
R = random.Random(seed)
ANCH = ["^", "\\A", "\\G", "(?m:^)", "^", "\\G"]
ITEM = ["a", "b", "[ab]", "a+", "b*", "\\s+", "a?", "(?:ab)?", "[a-c]*", "(?=a)", "(?!b)", "(?<=a)", "(?<!b)", "\\b", "a{0,3}", "", "(?!)", "[^\\s\\S]", "\\B"]
END = ["", "$", "\\z", "\\Z", "$", "(?m:$)", ""]


def branch(d):
    s = "".join(R.choice(ITEM) for _ in range(R.randint(0, 2)))
    if R.random() < 0.6:
        a = R.choice(ANCH)
        s = a + s if R.random() < 0.6 else s + a + R.choice(ITEM)
    if d and R.random() < 0.3:
        s += "(?:" + "|".join(branch(d - 1) for _ in range(R.randint(1, 3))) + ")" + R.choice(["", "+", "?", "{1,2}"])
    return s + R.choice(END)


def pattern():
    p = "|".join(branch(1) for _ in range(R.randint(1, 3)))
    r = R.random()
    if r < 0.08: return "(?(DEFINE)(%s))(?:%s|(?1)%s)" % (branch(0), branch(0), R.choice(ITEM))
    if r < 0.16: return "(?(DEFINE)(%s))(?1)%s" % (branch(0), R.choice(ITEM) + R.choice(END))
    return p


seen = {}
while len(seen) < n: seen.setdefault(pattern(), None)
with open(out, "w") as f:
    for p in seen: f.write(p.encode("latin1").hex() + "\n")

#!/usr/bin/env python3
"""gen.py OUT N SEED -- N distinct short patterns the one-pass `^` search takes: every one is an alternation or a repeat in which a
start anchor sits on some way through and not on all. The anchor may stand in a capture, a called group, a lookaround, an atomic or
possessive item, a conditional, a nullable repeat; beside `\\G`, `\\K`, (?m), word boundaries and end marks. One hex pattern a line."""
import random, sys
out, n, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); R = random.Random(seed); c = R.choice
A = ["^", "^", "^", "\\A", "(?m:^)", "(^)", "(?=^)", "(?<=^)", "(?:^|\\b)", "(?<![^,])", "(?!(?<=.))", "\\b^", "^\\b", "(?:\\n^)?"]
S = [",", "x", " ", "\\s", "\\W", "[,;]", "ab", "b+", "\\n", "(?m:^)", "(?<=,)", "(?<=ab)", "\\b", "(?<!a)", "(,)", "\\B"]
B = ["a", "b", "c", "[ab]", "[^,]", "\\w", ".", "\\d", "ab", "ba", "foo", "(a)", "(b|c)", "(?i:k)", "\\xe9"]
Q = ["", "", "", "+", "*", "?", "*?", "+?", "{2}", "{1,3}", "?+", "*+", "{0,2}"]
E = ["", "", "", "$", "\\z", "\\Z", "(?m:$)", "(?:$|,)", "\\b", "(?=,|$)", "(?!b)", "(?:$|(?=a))"]
body = lambda k=3: "".join(c(B) + c(Q) for _ in range(R.randint(1, k)))
head = lambda: "|".join(R.sample([c(A), c(S)] + ([c(S)] if R.random() < .3 else []), 2))


def pattern():
    h = head(); r = R.random()
    if r < .30: p = "(?:%s)%s" % (h, body())
    elif r < .40: p = "(%s)%s" % (h, body())
    elif r < .48: p = "%s%s|%s" % (c(A), body(2), body(2))
    elif r < .54: p = "%s|%s%s" % (body(2), c(A), body(2))
    elif r < .60: p = "(?:%s|%s)%s%s" % (c(B), c(A), c(["+", "*", "{1,2}", "?", "*+", "++"]), body(2))
    elif r < .66: p = "(?(DEFINE)(%s))%s(?1)%s" % (h, c(["", "a?", "b*"]), body(2))
    elif r < .70: p = "(?>%s)%s" % (h, body())
    elif r < .74: p = "(%s)?(?(1)%s|%s)" % (c(A), body(1), body(1))
    elif r < .78: p = "(?:%s)%s\\K%s" % (h, body(1), body(1))
    elif r < .82: p = "(?:%s|\\G)%s" % (c(A), body())
    elif r < .86: p = "%s(?:%s)%s" % (body(1), h, body(1))
    elif r < .90: p = "(?:%s)?%s" % (c(A) + body(1), body(2))
    elif r < .94: p = "(?=(?:%s)%s)%s" % (h, body(1), body(2))
    elif r < .97: p = "(?:%s)(?:%s)%s" % (h, head(), body(2))
    else: p = "(?:%s)(%s)\\%d" % (h, body(1), 1)
    p += c(E)
    return ("(?m)" if R.random() < .07 else "") + ("(?s)" if R.random() < .05 else "") + p


seen = {}
while len(seen) < n:
    p = pattern()
    if len(p) <= 90: seen.setdefault(p, None)
with open(out, "w") as f:
    for p in seen: f.write(p.replace("\\xe9", "\\x{e9}").encode("latin1").hex() + "\n")

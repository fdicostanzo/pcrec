"""gen.py N SEED -- own generator: sorted unique patterns with a start-ish anchor in every position. No corpus read."""
import random, sys
N, SEED = int(sys.argv[1]), int(sys.argv[2]); r = random.Random(SEED)
X = ["^", "\\A", "\\G", "(?m:^)", "(?<![\\s\\S])", "(?<=\\n)"]; W = [6, 3, 2, 3, 2, 2]
B = ["a", "b", "ab", "[ab]", "[a-c]+", "\\d", "\\w+", "x*", "a?", "\\s", "[^a]", "(?i:Ab)", "b{1,3}", ".", "c+?", "\\W", "[^\\n]*", "(?:ab|c)", "a{2}", "foo"]
E = ["", "", "", "$", "\\z", "\\b", "\\B", "(?m:$)", "\\Z"]
b = lambda: "".join(r.choice(B) for _ in range(r.choice([0, 1, 1, 1, 2, 2, 3])))
b1 = lambda: b() or r.choice(B)
x = lambda: r.choices(X, W)[0]
P = [
 lambda: "(?:%s|%s)%s%s" % (x(), b1(), b1(), r.choice(E)), lambda: "(?:%s|%s)%s%s" % (b1(), x(), b1(), r.choice(E)),
 lambda: "%s%s|%s%s" % (x(), b1(), b1(), r.choice(E)), lambda: "%s|%s%s%s" % (b1(), x(), b1(), r.choice(E)),
 lambda: "(?:%s)?%s%s" % (x(), b1(), r.choice(E)), lambda: "(?:%s%s)?%s%s" % (x(), b1(), b1(), r.choice(E)),
 lambda: "(?:%s%s)%s%s" % (x(), b1(), r.choice(["{0,2}", "{1,3}", "*", "+", "{2}", "{0}", "??"]), b1()),
 lambda: "(?:%s|%s)%s%s" % (x(), b1(), r.choice(["{0,2}", "{1,3}", "*", "+", "{2}"]), b1()),
 lambda: "(?>%s|%s)%s" % (x(), b1(), b1()), lambda: "(?>%s%s|%s)%s" % (x(), b1(), b1(), b()),
 lambda: "(%s|%s)(%s)%s" % (x(), b1(), b1(), r.choice(E)), lambda: "(%s%s)|(%s)%s" % (x(), b1(), b1(), r.choice(E)),
 lambda: "(?=%s|%s)%s" % (x(), b1(), b1()), lambda: "(?!%s)%s%s" % (x(), b1(), r.choice(E)), lambda: "(?<=%s|%s)%s" % (x(), r.choice("abc"), b1()),
 lambda: "(?<!%s%s)%s" % (x(), r.choice("abc"), b1()), lambda: "(?:%s|\\b)%s%s" % (x(), b1(), r.choice(E)), lambda: "(?:\\b%s|%s)%s" % (x(), b1(), b1()),
 lambda: "%s%s%s" % (b1(), x(), b()), lambda: "%s%s|%s$" % (b1(), x(), b()), lambda: "%s%s%s%s" % (x(), x(), b1(), r.choice(E)),
 lambda: "%s(?:%s|%s)%s" % (r.choice(["a*", "\\n?", "[ab]*", "\\s*"]), x(), b1(), b()), lambda: "(?i)(?:%s|%s)%s%s" % (x(), b1(), b1(), r.choice(E)),
 lambda: "(?:%s|%s|%s)%s" % (x(), x(), b1(), b1()), lambda: "(?:%s|(?<=[%s]))%s%s" % (x(), r.choice(["ab", "\\d,", "\\n "]), b1(), r.choice(E)),
 lambda: "%s%s%s|%s%s" % (x(), b1(), r.choice(E), x(), b1()), lambda: "(?:(?:%s|%s)%s)+" % (x(), b1(), b1()),
 lambda: "(?:%s|a)[ab]{%d}%s" % (x(), r.choice([5, 9, 13]), b1()), lambda: "%s[ab]{%d}a[ab]*c|%s" % (x(), r.choice([8, 11, 13]), b1()),
 lambda: "(?:%s|b)[a-c]+\\d" % x(), lambda: "%s\\s+|\\s+$" % x(), lambda: "(?:(?<=\\n)|%s)%s" % (x(), b1()),
]
s = set()
i = 0
while len(s) < N: s.add(P[i % len(P)]()); i += 1
print("\n".join(sorted(s)))

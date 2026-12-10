#!/usr/bin/env python3
"""lbstudy counterexample hunt: random shapes generated INSIDE each class's stated
condition, each checked by check.run against libpcre2.  usage: hunt.py CLASS N SEED MAXLEN"""
import random, sys
sys.path.insert(0, "/var/tmp/pcrec-pcrec/scratch/lbstudy")
import check

ALPHA = "abcx"


def cls(allowed, r):
    allowed = sorted(allowed)
    k = r.randint(1, len(allowed))
    s = r.sample(allowed, k)
    if len(s) == 1:
        return s[0]
    return "[" + "".join(sorted(s)) + "]"


def word(r, allowed=ALPHA, n=(1, 3)):
    out = []
    for _ in range(r.randint(*n)):
        c = cls(allowed, r)
        if r.random() < 0.25:
            c += "{%d}" % r.randint(2, 3)
        out.append(c)
    return "".join(out)


def anyassert(r):
    w = word(r)
    return r.choice(["(?<=%s)", "(?<!%s)", "(?=%s)", "(?!%s)"]) % w if r.random() < 0.85 else r.choice(["\\b", "\\B", "^"])


def nullable(r, allowed=ALPHA):
    X = cls(allowed, r)
    Y = cls(allowed, r)
    forms = ["%s*" % X, "%s*?" % X, "(?:%s|%s%s)*" % (X, Y, X), "(?:%s%s?)*" % (X, Y), "%s?" % X,
             "(?:%s\\b)*" % X, "(?:(?<=%s)%s)*" % (Y, X), "(?:%s(?=%s))*" % (X, Y), "(?:%s|%s+)*?" % (X, Y), ""]
    return r.choice(forms)


def consuming(r, allowed=ALPHA):
    X = cls(allowed, r)
    Y = cls(allowed, r)
    forms = ["%s+" % X, "%s*%s" % (X, Y), "%s{1,3}" % X, "(?:%s%s)+" % (X, Y), "%s+?%s" % (X, Y), "%s(?=%s)" % (X, Y),
             "%s+(?<=%s)" % (X, word(r)), nullable(r, allowed)]
    return r.choice(forms)


def gen_fa(r):
    alts = []
    for _ in range(r.choice([1, 1, 2])):
        Z = "".join(anyassert(r) for _ in range(r.randint(1, 2)))
        alts.append(Z + nullable(r))
    return ("|".join(alts), "FA", [])


def gen_stop(r):
    X = r.sample(ALPHA, r.choice([1, 1, 2]))
    A = [c for c in ALPHA if c not in X]
    pre = word(r, ALPHA, (0, 2)) if r.random() < 0.5 else ""
    T = word(r, A, (0, 3)) if r.random() < 0.8 else ""
    # T's byte width: count classes with their {n}
    import re
    width = 0
    for m in re.finditer(r"(\[[^\]]*\]|[a-z])(\{(\d)\})?", T):
        width += int(m.group(3)) if m.group(3) else 1
    xs = X[0] if len(X) == 1 else "[" + "".join(sorted(X)) + "]"
    Z = anyassert(r) if r.random() < 0.3 else ""
    body = consuming(r, A)
    if r.random() < 0.3:
        body += r.choice(["(?<=%s)" % word(r), "(?=%s)" % word(r), "(?<!%s)" % word(r)])
    pat = Z + "(?<=%s%s%s)" % (pre, xs, T) + body
    return (pat, "STOP", ["".join(X), str(width)])


def gen_enddrop(r):
    import re
    A = r.choice([consuming(r), nullable(r), word(r) + consuming(r), consuming(r) + consuming(r)])
    L = r.choice(["(?<=%s)", "(?<!%s)"]) % word(r)
    T = word(r, ALPHA, (0, 2)) if r.random() < 0.7 else ""
    T = re.sub(r"\{\d\}", "", T)
    return (A + L + T, "ENDDROP", [A + T])


def gen_leftset(r):
    A = cls(ALPHA, r) + r.choice(["*", "+", "{2,}", "*?"])
    L = r.choice(["(?<=%s)", "(?<!%s)"]) % word(r)
    B = r.choice([consuming(r), nullable(r), consuming(r) + consuming(r)])
    return (A + L + B, "ENDDROP", [A + B])


GEN = {"LEFTSET": gen_leftset, "FA": gen_fa, "STOP": gen_stop, "ENDDROP": gen_enddrop}


def main():
    c, n, seed, maxlen = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    r = random.Random(seed)
    tot = bad = 0
    for i in range(n):
        pat, strat, args = GEN[c](r)
        flags = "i" if r.random() < 0.15 and c != "STOP" else "-"
        try:
            cells, matched, wrong, first = check.run("h%d" % i, pat, flags, ALPHA, strat, args, maxlen)
        except (ValueError, RuntimeError) as e:
            print("SKIP\t%s\t%s" % (pat, e), flush=True)
            continue
        tot += 1
        bad += wrong > 0
        print("\t".join([c, pat, flags, " ".join(args), str(cells), str(matched), str(wrong), repr(first) if first else "-"]), flush=True)
    print("TOTAL\t%s\tshapes=%d\twith_wrong=%d" % (c, tot, bad), flush=True)


if __name__ == "__main__":
    main()

"""lane capdesign3: fixcap_design.md section 6's rule on made-up results (r356's rule.py, with the two rows its ruling added:
a floor above 3 % decides nothing; a pattern above 1.2 in the run and in its re-run goes to the owner).
Model: per pattern SPLIT/TWIN = truth x noise, TWIN2/TWIN1 = noise; sd = the noise of one pattern's ratio. 300 windows a line.
  python3 -I rule3.py"""
import math, random
gm = lambda x: math.exp(sum(map(math.log, x)) / len(x))
def floor(null, rnd, B=2000):
    d = sorted(abs(gm([rnd.choice(null) for _ in null]) - 1) for _ in range(B)); return max(.01, d[int(.95 * B)])
def window(rnd, truth, sd, bad=None):
    null = [math.exp(rnd.gauss(0, sd)) for _ in truth]; x = [t * math.exp(rnd.gauss(0, sd)) for t in truth]
    if bad == "null": null[0] *= 1.5
    if bad == "split": x[0] *= 1.5
    f = floor(null, rnd)
    return gm(x), f, f > .03 or not gm([a * 1.06 for a in null]) > 1 + f or gm(null) > 1 + f, x
def rep(name, truth, sd, bad=None, N=300):
    rnd = random.Random(5); v = dict(undecided=0, slower=0, owner=0, ok=0); fs = []
    for _ in range(N):
        m, f, c0, x = window(rnd, truth, sd, bad); fs.append(f); m2, f2, c2, x2 = window(rnd, truth, sd)
        if c0: m, f, c0, x = window(rnd, truth, sd)          # row 0: re-run once
        k = "owner" if any(a > 1.2 and b > 1.2 for a, b in zip(x, x2)) else "undecided" if c0 else "slower" if m > 1 + f and m2 > 1 + f2 else "ok"
        v[k] += 1
    print("%-34s sd %.3f median floor %.3f | " % (name, sd, sorted(fs)[N // 2]) + "  ".join("%s %d %%" % (k, round(100 * n / N)) for k, n in v.items()))
for sd in (.005, .02, .04, .06):
    rep("all equal", [1] * 12, sd); rep("class 3 % slower", [1.03] * 12, sd); rep("class 5 % slower", [1.05] * 12, sd)
    rep("a bad launch in TWIN2", [1] * 12, sd, "null"); rep("a bad launch in SPLIT", [1] * 12, sd, "split")
    rep("one pattern x3, 11 at 0.79", [3] + [.79] * 11, sd); rep("two patterns x3, 10 at 0.79", [3] * 2 + [.79] * 10, sd)

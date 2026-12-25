"""place.py [A B D] -- rival cause 1, LAYOUT. The same assembly with rx__search moved: 12 placements an arm.
  k0..k56 : rx__search at 64-byte boundary + k bytes, its inner .p2align removed (the whole function shifts rigidly)
  f0..f48 : the compiler's own inner alignment kept, the function at 64 + 0/16/32/48.  The orig build is the control."""
import os, re, statistics, subprocess, sys
import common as c, ctr
def build(x, k, rigid):
    d = os.path.dirname(x); o = c.S + "place/" + os.path.basename(d) + "_%s%d" % ("k" if rigid else "f", k); os.makedirs(o, exist_ok=True)
    if os.path.exists(o + "/x"): return o + "/x"
    s = subprocess.run(["gcc", "-O2", "-w", "-S", "-I" + d, d + "/m.c", "-o", "-"], capture_output=True, text=True, check=True).stdout
    i = s.index("\nrx__search:\n"); j = s.index(".size\trx__search", i); h = s.rindex(".p2align", 0, i); h2 = s.index("\n", h)
    body = s[i:j]
    if rigid: body = re.sub(r"(?m)^\t\.p2align.*\n", "", body)
    s = s[:h] + ".p2align 6\n\t.skip %d,0x90" % k + re.sub(r"(?m)^\t\.p2align.*\n", "", s[h2:i]) + body + s[j:]
    open(o + "/m.s", "w").write(s); subprocess.run(["gcc", o + "/m.s", "-o", o + "/x"], check=True); return o + "/x"
def main():
    for t in sys.argv[1:] or ["A", "B", "D"]:
        cl, f = c.cell(*getattr(c, t)); a, b = cl[3]; cy = [[], []]; out = []
        for rigid, ks in ((1, range(0, 64, 8)), (0, range(0, 64, 16))):
            for k in ks:
                xa, xb = build(a, k, rigid), build(b, k, rigid); R = ctr.read([xa, xb, xa, a, b], f, 9)
                r = R[1]["cycles:u"] / R[0]["cycles:u"]; nul = R[2]["cycles:u"] / R[0]["cycles:u"]
                out.append((r, nul)); cy[0].append(R[0]["cycles:u"]); cy[1].append(R[1]["cycles:u"])
                print("%s %s%-3d before %8.0f after %8.0f ratio %.3f null %.3f | misses %6.0f %6.0f | orig ratio %.3f" % (t, "k" if rigid else "f", k, R[0]["cycles:u"], R[1]["cycles:u"], r, nul, R[0]["branch-misses:u"], R[1]["branch-misses:u"], R[4]["cycles:u"] / R[3]["cycles:u"]), flush=True)
        q = [r for r, _ in out]; med = [statistics.median(v) for v in cy]
        print("%s SUMMARY placements %d ratio min %.3f median %.3f max %.3f | before min/med/max %.0f %.0f %.0f | after %.0f %.0f %.0f | worst null %.3f" % (t, len(q), min(q), statistics.median(q), max(q), min(cy[0]), med[0], max(cy[0]), min(cy[1]), med[1], max(cy[1]), max((n for _, n in out), key=lambda n: abs(n - 1))), flush=True)
main()

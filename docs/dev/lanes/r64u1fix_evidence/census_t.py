import sys, os, re
sys.argv_save = list(sys.argv)
W, T = sys.argv[1], sys.argv[2]
sys.path.insert(0, os.path.join(W, "tests/memfn")); sys.path.insert(0, os.path.join(W, "scripts"))
import simd_guarded_check as g
def run(label):
    bad = []
    ids = []
    rows = g.formlv_rows(os.path.join(T, "src/formlevels.def"), bad.append, ids)
    w = g.formlv_walkers(os.path.join(T, "src"), ids)
    red = [i for i, f in w.items() if len(f) != 1]
    print("%-34s rows=%d ids=%d bad=%d unwalked/multi=%s" % (label, len(rows), len(ids), len(bad), red))
def sub(rel, a, b):
    p = os.path.join(T, "src", rel); s = open(p).read(); assert a in s, a; open(p, "w").write(s.replace(a, b, 1))
run("clean")
sub("vany.c", "{ FLV_VANY_W16, FLV_VANY_W32 }", "{ FLV_VANY_W16 }"); run("vany_rows drops W32")
sub("vany.c", "{ FLV_VANY_W16 }", "{ FLV_VANY_W16, FLV_VANY_W32, FLV_V_W32 }"); run("vany_rows adds V_W32")
sub("vany.c", "FLV_VANY_W32, FLV_V_W32 }", "FLV_VANY_W32 }"); run("restored")
d = open(os.path.join(T, "src/formlevels.def")).read()
i = d.index("MF_FORMLV(VANY_W32"); j = d.index("\n\n", i)
row = d[i:j]
open(os.path.join(T, "src/formlevels.def"), "w").write(d + "\n " + row.replace("VANY_W32", "VANY_W64").replace('"vany-w32"', '"vany-w64"') + "\n")
run("indented invented row")

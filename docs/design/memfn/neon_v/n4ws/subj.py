import sys
W, out = sys.argv[1], sys.argv[2]
sys.path.insert(0, W + "/memfn/tests/span_forms"); sys.argv = ["cards"]
import cards as C
for pat in ("c6_hex32", "c6_dig32"):
    for reg in C.regimes_of("C6", pat, C.REGIMES):
        if reg in C.APPROX: continue
        open("%s/%s.%s.bin" % (out, pat, reg), "wb").write(C.subject(pat, reg, 1 << 20, 0))
        print(pat, reg)

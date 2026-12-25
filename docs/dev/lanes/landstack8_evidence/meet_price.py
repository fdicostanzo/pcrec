"""meet_price.py TREE BINS AN MEET.json FILES OUT.tsv [MAX] -- instructions of a find-all where PAIR and the needed-byte change
meet (meet.py's list): the four compilers over the needed-byte lanes' text shapes (1 KiB and 64 KiB) and FILES' real texts,
cut at 256 KiB. Matches (count and a hash of the spans) must be equal in all four, and to libpcre2's on the 1 KiB texts.
Prints how the merge M stands to B (neither), P (PAIR alone) and L (the needed byte alone)."""
import sys, os, json, re, subprocess, tempfile, math, random, ctypes as C, collections, concurrent.futures as cf
sys.dont_write_bytecode = True
tree, bins, an, meet, files, out = sys.argv[1:7]; cap = int(sys.argv[7]) if len(sys.argv) > 7 else 200
D = tree + "/docs/dev/lanes/"; sys.path.insert(0, D + "needbyte4_evidence")
import islwalk as I
P = I.P; A = {"utf8-weblog": ["-e", "utf8", "--analysis", "weblog"], "byte": ["-e", "byte"], "byte-weblog": ["-e", "byte", "--analysis", "weblog"], "utf8-flat": ["-e", "utf8", "-I", an, "--analysis", "u8flat"]}
drv = open(D + "needbyte2_evidence/price2.c").read().replace("while (rx_next(&it, c) > 0) k++;", "h = 0; while (rx_next(&it, c) > 0) { k++; h = h * 31 + (unsigned long)c[0][0] * 7 + (unsigned long)c[0][1]; }").replace("long k = 0;", "long k = 0; unsigned long h = 0;").replace('"%ld %zu %lld\\n", k, n, v', '"%ld:%lu %zu %lld\\n", k, h, n, v')
work = tempfile.mkdtemp(prefix="mp.", dir=os.path.dirname(out)); open(work + "/drv.c", "w").write(drv)
REAL = {}
for f in sorted(os.listdir(files)):
    if f in ("english", "csource", "json", "keyvalue", "apache", "randprint") or f.startswith("lang-"): REAL[f] = open(files + "/" + f, "rb").read()[:1 << 18]
def oracle(p, u8, t):
    c = P.comp(p, u8); k = h = at = 0; L = P.L8; prev = -1
    if not c: return None
    v = L.pcre2_get_ovector_pointer_8(c[1]); opt = 0
    while at <= len(t):
        rc = L.pcre2_match_8(c[0], t, C.c_size_t(len(t)), C.c_size_t(at), C.c_uint32(opt), c[1], None)
        if rc <= 0:
            if rc != -1: return None
            if not opt: break
            at += 1; opt = 0
            while u8 and at < len(t) and t[at] & 0xC0 == 0x80: at += 1
            continue
        s, e = v[0], v[1]; k += 1; h = (h * 31 + s * 7 + e) & (1 << 64) - 1; at = e
        opt = 0x00000008 | 0x80000000 if s == e else 0     # NOTEMPTY_ATSTART, ANCHORED after an empty match
    return "%d:%d" % (k, h)
def scanned(st):
    m = re.match(r'"([^@/]*)@(\d+)(?:/(\w+))?', st.get("REQ_RUN", "")); q = re.findall(r"\[.*?\]|..", m[1]) if m else []
    if not m: return set()
    x, i = q[int(m[2])], int(m[2])
    if x[0] != "[":
        b, care = int(x, 16), int(m[3][2 * i:2 * i + 2], 16) if m[3] else 255
        return {b, b | (255 ^ care)}
    o = []
    for t in re.findall(r"..(?:-..)?", x[1:-1]): o += [int(t[:2], 16), int(t[-2:], 16)]
    return set(o)
rows = [r for r in json.load(open(meet)) if r.get("stamps") and r["arm"] in A]
random.Random(5).shuffle(rows); rows = rows[:cap]
def one(ix):
    i, r = ix; p = r["pat"].encode("latin1"); u8 = r["arm"].startswith("utf8"); d = "%s/%d" % (work, i); os.mkdir(d); res = {}
    st = r["stamps"]["L"]; st = {k: v.strip().strip('"') for k, v in st.items()}
    T = {}
    for n in (1024, 65536):
        if "landmark" in st.get("DFA_SCAN", ""):
            src = subprocess.run([bins + "/pcrec.L", "-p", "rx", "--features", "all", *A[r["arm"]], "-o", "-", "--pattern", p], capture_output=True).stdout.decode("latin1")
            m = re.search(r"memchr\(subject \+ landmark_position, (\d+)", src); lm = int(m[1]) if m else 64
            by = re.search(r"define RX_REQ_BYTE \"(\d+)\"", src); need = [int(by[1])] if by and int(by[1]) != lm else [int(r["stamps"]["M"]["REQ_BYTE"].strip('" '))] if "REQ_BYTE" in r["stamps"]["M"] else []
            for k, t in P.texts(lm, need, P.unit(p, u8, random.Random(i))).items():
                if k[1] == n: T[k] = t
        else:
            for k, t in I.price_texts(p, st.get("REQ_RUN", "none"), st.get("REQ_BYTE", "-"), n).items(): T[k, n] = t
            for b in {q for x in "LM" for q in scanned(r["stamps"][x])}:     # one byte repeated: every byte either merge parent's or the merge's test looks for
                T["repeat-%02x" % b if b < 128 else "repeat-e9", n] = bytes([b]) * n if b < 128 else "\u00e9".encode() * (n // 2)
    for k, t in REAL.items():
        if u8 or not k.startswith("lang-"): T["real " + k, len(t)] = t
    fs = []
    for t in T.values(): fs.append("%s/t%d" % (d, len(fs))); open(fs[-1], "wb").write(t)
    for b, e in (("B", "B"), ("P", "P"), ("L", "L"), ("M", "M1")):
        x = d + "/" + b; os.mkdir(x)
        subprocess.run([bins + "/pcrec." + e, "-p", "rx", "--features", "all", *A[r["arm"]], "-o", x + "/rx.c", "--pattern", p], check=True, capture_output=True)
        subprocess.run(["gcc", "-O2", "-w", "-I" + x, work + "/drv.c", x + "/rx.c", "-o", x + "/x"], check=True)
        res[b] = [l.split() for l in subprocess.run([x + "/x"] + fs, capture_output=True, text=True).stdout.splitlines()]
    R = []
    for j, (k, t) in enumerate(T.items()):
        ans = {res[b][j][0] for b in res}; want = oracle(p, u8, t) if len(t) <= 1024 else None
        R.append((r["arm"], r["pat"], k[0], len(t), *[int(res[b][j][2]) for b in "BPLM"], len(ans) == 1, None if want is None else want in ans))
    return R
with cf.ThreadPoolExecutor(int(os.environ.get("PROCS", 2))) as ex: R = [c for x in ex.map(one, enumerate(rows)) for c in x]
with open(out, "w") as f:
    f.write("# arm\tpattern\ttext\tbytes\tB\tP\tL\tM\tanswers equal\tequal to libpcre2\n")
    for r in R: f.write("\t".join([r[0], ascii(r[1]), *map(str, r[2:])]) + "\n")
print("%d patterns, %d cells; answers differ in %d; libpcre2 asked %d, differs %d" % (len(rows), len(R), sum(not r[8] for r in R), sum(r[9] is not None for r in R), sum(r[9] is False for r in R)))
g = lambda v: math.exp(sum(map(math.log, v)) / len(v))
for sel, nm in ((lambda r: r[2].startswith("real"), "real texts"), (lambda r: not r[2].startswith("real"), "made texts")):
    X = [r for r in R if sel(r)]
    if not X: continue
    for b, i in (("B", 4), ("P", 5), ("L", 6)):
        v = sorted((r[7] / max(r[i], 1), r) for r in X); q = [x[0] for x in v]
        print("%s: M over %s: mean x%.3f, best x%.3f, median x%.3f, worst x%.3f; over x1.05 %d, under x0.95 %d of %d" % (nm, b, g(q), q[0], q[len(q) // 2], q[-1], sum(x > 1.05 for x in q), sum(x < .95 for x in q), len(q)))
        for x, r in v[::-1][:3]: print("      x%.2f %s %r %s %d: %s" % (x, r[0], r[1], r[2], r[3], r[4:8]))
    v = sorted((r[7] / max(r[5], r[6]), r) for r in X); print("%s: M over the DEARER parent: worst x%.3f, over x1.05 %d of %d" % (nm, v[-1][0], sum(x[0] > 1.05 for x in v), len(v)), v[-1][1][:8])
W = collections.defaultdict(lambda: [0, 0])     # a pattern's worst text, over B: L's and the merge's
for r in R:
    k = r[0], r[1]; W[k][0] = max(W[k][0], r[6] / r[4]); W[k][1] = max(W[k][1], r[7] / r[4])
print("each pattern's worst text over B: L alone max x%.2f mean x%.2f; the merge max x%.2f mean x%.2f; the merge's worst above L's by 5 %%: %d of %d" % (max(w[0] for w in W.values()), g([w[0] for w in W.values()]), max(w[1] for w in W.values()), g([w[1] for w in W.values()]), sum(w[1] > 1.05 * w[0] for w in W.values()), len(W)))
for k, w in sorted(W.items(), key=lambda x: -x[1][1] / x[1][0])[:5]: print("      ", k, "L x%.2f merge x%.2f" % tuple(w))

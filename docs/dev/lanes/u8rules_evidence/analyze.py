#!/usr/bin/env python3
"""u8rules analysis of sweep.jsonl (arms in sweep.py ARMS). Single route (default = the U3 product route).
Comparisons (target vs reference): every arm vs base; every arm vs T1 at the same share;
G12P vs G12 at the same share (= what P alone causes); plus K189 witnesses.
A mover = emitted C differs in a choice-bearing stamp or memchr literal byte (own = outside rx_mf*, kit = rx_mf*).
PATNA = the pattern has non-ASCII evidence P can read (a raw byte >= 0x80 or \\x{>=80}).
usage: analyze.py SWEEP.jsonl [--list TARGET REF N]"""
import sys, json, collections, re
rows = [json.loads(l) for l in open(sys.argv[1])]
KINDS = [("req_byte", ["REQ_BYTE"]), ("req_run", ["REQ_RUN", "REQ_WHY"]),
         ("prefilter_kind", ["REQ_HANDOFF", "DFA_PREFILTER", "VM_PREFILTER", "VM_START_SCAN", "DFA_PREFILTER_OFFSETS"]),
         ("engine", ["ENGINE"]), ("kit_forms", ["MEMFN_FORMS"])]
CHOICE = {"req_byte", "req_run", "prefilter_kind", "scan_byte(own)", "kit_byte", "kit_forms"}
def hexcp(p):
    return any(int(m.group(1), 16) >= 0x80 for m in re.finditer(r'\\x\{([0-9a-fA-F]+)\}', p))
def patna(p): return any(ord(c) >= 0x80 for c in p) or hexcp(p)
def num(x):
    m = re.fullmatch(r'"?(\d+)"?', x); return int(m.group(1)) if m else None
def kinds(b, t):
    if b is None or t is None: return set(), False
    sb, mb, hb = b; st, mt, ht = t
    ks = set(); lead = False
    for k, fs in KINDS:
        for f in fs:
            if sb[f] != st[f]:
                ks.add(k)
    if mb[0] != mt[0]: ks.add("scan_byte(own)")
    if mb[1] != mt[1]: ks.add("kit_byte")
    return ks, lead
arms = list(rows[0]["sig"].keys())
rs = [r for r in rows if r["sig"]["base"] is not None]
print("compiles ok:", len(rs), "of", len(rows), "; with non-ASCII pattern evidence (PATNA):", sum(patna(r["pat"]) for r in rs))
def stat(t, ref):
    c = collections.Counter(); n = nk = nn = 0; bp = collections.Counter()
    for r in rs:
        ks, _ = kinds(r["sig"][ref], r["sig"][t]); ks &= CHOICE
        if ks:
            n += 1; bp[r["pop"]] += 1; nn += patna(r["pat"]); nk += bool(ks & {"kit_byte", "kit_forms"})
            for k in ks: c[k] += 1
    return n, nk, nn, c, bp
pairs = [(t, "base") for t in arms if t != "base"]
pairs += [(t, "T1_" + t.split("_")[1]) for t in arms if t.startswith("G12")]
pairs += [("G12P_" + s, "G12_" + s) for s in ("2", "10", "30")]
pairs += [("T1P_10", "T1_10")]
if "--list" not in sys.argv:
    print("%-8s vs %-7s %7s %6s %9s %5s  kinds | pops" % ("target", "ref", "movers", "kit", "PATNA", "%"))
    for t, ref in pairs:
        n, nk, nn, c, bp = stat(t, ref)
        print("%-8s vs %-7s %7d %6d %9d %5.1f  %s | %s" % (t, ref, n, nk, nn, 100.0 * n / len(rs), dict(c), dict(bp)))
    print("\nK189-style witnesses are read directly by k189.sh (not in the sweep rows).")
else:
    i = sys.argv.index("--list"); t, ref, n = sys.argv[i+1], sys.argv[i+2], int(sys.argv[i+3])
    seen = set(); k = 0
    for r in rs:
        ks, _ = kinds(r["sig"][ref], r["sig"][t]); ks &= CHOICE
        if not ks: continue
        b, x = r["sig"][ref], r["sig"][t]
        d = ["%s %s->%s" % (f, b[0][f], x[0][f]) for _, fs in KINDS for f in fs if b[0][f] != x[0][f]]
        if b[1][0] != x[1][0]: d.append("own-memchr %s->%s" % (",".join(b[1][0]) or "-", ",".join(x[1][0]) or "-"))
        if b[1][1] != x[1][1]: d.append("kit-memchr %s->%s" % (",".join(b[1][1]) or "-", ",".join(x[1][1]) or "-"))
        key = (tuple(sorted(ks)), r["pat"][:8])
        if key in seen: continue
        seen.add(key); k += 1
        print("%-40s %s f=%s %s | %s" % (repr(r["pat"])[:40], r["pop"], r["feat"] or "-", ",".join(sorted(ks)), "; ".join(d)))
        if k >= n: break

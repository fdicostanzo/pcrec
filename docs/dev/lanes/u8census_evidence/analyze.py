#!/usr/bin/env python3
"""u8census analysis of sweep.jsonl: movers per table / route / choice kind.
Two comparisons: vs BASE (today: no utf8 rate) and vs T0 (the shipped byte prior
alone, no non-ASCII mass) -- the second isolates what the UTF-8 lead-byte mass
adds beyond merely serving a rate. LEAD = a changed scan/req byte literal where the
old or new value is >= 0x80 (a UTF-8 lead/continuation byte).
usage: analyze.py SWEEP.jsonl [--list TABLE ROUTE N [REF]]"""
import sys, json, collections, re
rows = [json.loads(l) for l in open(sys.argv[1])]
KINDS = [("req_byte", ["REQ_BYTE"]), ("req_run", ["REQ_RUN", "REQ_WHY"]),
         ("prefilter_kind", ["REQ_HANDOFF", "DFA_PREFILTER", "VM_PREFILTER", "VM_START_SCAN", "DFA_PREFILTER_OFFSETS"]),
         ("engine", ["ENGINE"]), ("kit_forms", ["MEMFN_FORMS"])]
CHOICE = {"req_byte", "req_run", "prefilter_kind", "scan_byte(own memchr)", "kit_byte(rx_mf memchr)", "kit_forms"}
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
                if f in ("REQ_BYTE",) and any((num(v) or 0) >= 128 for v in (sb[f], st[f])): lead = True
    if mb[0] != mt[0]:
        ks.add("scan_byte(own memchr)")
        if any(int(v) >= 128 for v in set(mb[0]) ^ set(mt[0])): lead = True
    if mb[1] != mt[1]:
        ks.add("kit_byte(rx_mf memchr)")
        if any(int(v) >= 128 for v in set(mb[1]) ^ set(mt[1])): lead = True
    if hb != ht and not ks: ks.add("other_text_only")
    return ks, lead
def mv(r, ref, t):
    ks, lead = kinds(r["sig"][ref], r["sig"][t]); return ks, lead
for route in (() if "--list" in sys.argv else ("default", "product")):
    rs = [r for r in rows if r["route"] == route and r["sig"]["base"] is not None]
    consulted = [r for r in rs if r["sig"]["base"][0]["FINDINGS"] != ""]
    print("== route %s: %d utf8 compiles ok; rate consulted (byte-rate=none stamp): %d" % (route, len(rs), len(consulted)))
    for ref, tabs in (("base", ("T0", "T1", "T2", "T3")), ("T0", ("T1", "T2", "T3"))):
        for t in tabs:
            c = collections.Counter(); n = nl = 0; bp = collections.Counter(); nk = 0
            for r in rs:
                ks, lead = mv(r, ref, t)
                if ks & CHOICE:
                    n += 1; bp[r["pop"]] += 1
                    for k in ks & CHOICE: c[k] += 1
                    nl += lead
                    nk += bool(ks & {"kit_byte(rx_mf memchr)", "kit_forms"})
            print("  %s vs %s: choice-movers=%d (%.1f%% of compiles) lead-byte-involved=%d kit-side=%d  kinds=%s  pops=%s" % (
                t, ref, n, 100.0 * n / len(rs), nl, nk, dict(c), dict(bp)))
if "--list" in sys.argv:
    i = sys.argv.index("--list"); t, route, n = sys.argv[i+1], sys.argv[i+2], int(sys.argv[i+3])
    ref = sys.argv[i+4] if len(sys.argv) > i+4 else "base"
    seen = set(); k = 0
    for r in rows:
        if r["route"] != route or r["sig"]["base"] is None or r["sig"][t] is None: continue
        ks, lead = mv(r, ref, t); ks &= CHOICE
        if not ks: continue
        b, x = r["sig"][ref], r["sig"][t]
        d = ["%s %s->%s" % (f, b[0][f], x[0][f]) for _, fs in KINDS for f in fs if b[0][f] != x[0][f]]
        if b[1][0] != x[1][0]: d.append("own-memchr %s->%s" % (",".join(b[1][0]) or "-", ",".join(x[1][0]) or "-"))
        if b[1][1] != x[1][1]: d.append("kit-memchr %s->%s" % (",".join(b[1][1]) or "-", ",".join(x[1][1]) or "-"))
        key = (tuple(sorted(ks)), lead, r["pat"][:8])
        if key in seen: continue
        seen.add(key); k += 1
        print("%-40s %s f=%s%s %s | %s" % (repr(r["pat"])[:40], r["pop"], r["feat"] or "-", " LEAD" if lead else "", ",".join(sorted(ks)), "; ".join(d)))
        if k >= n: break

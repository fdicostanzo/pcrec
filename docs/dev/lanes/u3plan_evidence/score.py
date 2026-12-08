#!/usr/bin/env python3
"""u3rev9: score every size-policy option on ONE population with BOTH ratios.

Reads rev9_<base>.tsv (D/L/N arms, widths, trace) and cells_<base>.tsv (L's
table cells, bytes breakdown), both committed beside this script. For each
option, on the measure it actually uses, at the site it is read:
  shipped bytes/instructions per pattern (ADMIT -> L's; DECLINE -> today's D
  bytes, and the compile pays what the option spends before it declines),
  then the population's ratios lever-vs-default (bytes, instructions).
Every option includes the r190 F5 invariant: a product attempt that ends in ANY
overflow exit (states cap, N1, K7, emit cap) declines to today's artifact, so
L's own overflow-ladder artifacts never ship (their cost is L's spend + D).
Usage: score.py rev9.tsv cells.tsv  (prints the tables the design cites)."""
import csv, math, sys

R = {r["tag"]: r for r in csv.DictReader(open(sys.argv[1]), delimiter="\t")}
C = {r["tag"]: r for r in csv.DictReader(open(sys.argv[2]), delimiter="\t")}
STATE_CAP = 32000


def num(x, d=0):
    try: return int(x)
    except Exception: return d


rows = []
for t, r in R.items():
    c = C.get(t, {})
    w = num(r["maxw"], 10 ** 9) if r["maxw"] != "inf" else 10 ** 9
    rows.append(dict(tag=t, src=r["src"], minw=num(r["minw"], -1), maxw=w, LB=num(r["LB"], -1),
                     Db=num(r["D_bytes"]), Di=num(r["D_ins"]), De=r["D_eng"],
                     Lb=num(r["L_bytes"]), Li=num(r["L_ins"]), Le=r["L_eng"], Ls=r["L_sel"],
                     Ni=num(r["N_ins"]), Ne=r["N_eng"], Ns=r["N_sel"],
                     charge=num(r["L_charge_sum"]), states=num(r["L_max_interned"]),
                     cmax=num(c.get("cells_all_max")), csum=num(c.get("cells_all_sum")),
                     pat=r["pattern"]))

# L "overflowed": the product attempt ended in an overflow exit (F5): today's lever
# ships the ladder's artifact; under the invariant it ships today's (D) bytes.
for x in rows:
    x["Lover"] = x["Ls"] not in ("selected",) and x["Le"] == "vm"
    x["Ldfa_retry"] = x["Ls"] == "size-cap-retry" and x["Le"] == "dfa"
    # N (the 1M product column of N1) fired: its attempt ended over budget; on an
    # overflow row it fires only if it stops EARLIER than L's own exit (cheaper)
    x["Nfire"] = x["Ns"] != "selected" and x["Ne"] == "vm" and (not x["Lover"] or x["Ni"] < x["Li"] * 0.95)


def opt_none(x):        # the flip with no policy, no F5 routing: what --harness=product ships today
    return ("admit", x["Lb"], x["Li"])


def overflow(x):        # r190 F5's invariant: every overflow exit declines to today's artifact
    if x["Lover"]:
        return ("decline-overflow", x["Db"], x["Li"] + x["Di"])
    return None


def p1(x):              # width at applies: max body width (characters) <= 32
    return ("decline", x["Db"], x["Di"]) if x["maxw"] > 32 else None


CELLS_BUDGET = 8192


def lb(x):              # lower bound before any build: min width + 1 cells > the cells budget
    # (rev9.py's LB column is the max over bodies; the design's sum over live
    # occurrences equals it on every row here except the r161 reps, whose sums
    # stay <= 39; the state cap 32,000 is above the budget, so it is subsumed)
    return ("decline", x["Db"], x["Di"]) if x["LB"] > CELLS_BUDGET else None


def bytes_row(x, cap=250000):   # its own selection limit, post-emit, before the warning
    if x["Le"] == "dfa" and x["Lb"] > cap:
        return ("decline", x["Db"], x["Li"] + x["Di"])
    return None


def work_col(x):        # N1's row, product column 1M elements, at the charge (simulated by N)
    if x["Nfire"]:
        return ("decline", x["Db"], x["Ni"])
    return None


def cells_col(x, cap=CELLS_BUDGET):
    """a running budget in TABLE CELLS (states x byte classes, the unit
    PCREC_MAX_TABLE_ENTRIES counts), a product column read at intern. Scored
    POST HOC on the EMITTED tables (cells_<base>.tsv: every *_next_state and
    prime_*_next table, i.e. minimized machines); the at-intern counter also
    sees the construction-local checkers and pre-minimization states, so its
    decline set is a SUPERSET of this one (owed: step 3's build measures it).
    Its cost is not simulable without a build: scored as L + D (an UPPER
    bound; the true spend stops at the crossing)."""
    if x["csum"] > cap:
        return ("decline~", x["Db"], x["Li"] + x["Di"])
    return None


def chain(*fs):
    def g(x):
        for f in fs:
            v = f(x)
            if v: return v
        return ("admit", x["Lb"], x["Li"])
    return g


def ratio(x, rb=2.0, ri=2.0, floor=64000):   # relative form: both arms built for every compile
    if x["Le"] == "dfa" and x["Lb"] > floor and (x["Lb"] / max(1, x["Db"]) > rb or x["Li"] / max(1, x["Di"]) > ri):
        return ("decline", x["Db"], x["Li"] + x["Di"])
    return ("admit", x["Lb"], x["Li"] + x["Di"])


def ratio_stage(x):
    v = ratio(x)
    return v if v[0] == "decline" else ("admit", x["Lb"], x["Li"] + x["Di"])


# Stage order = pipeline order: at applies (no build) -> at the charge/intern
# (running) -> any overflow exit (F5) -> post-emit bytes.
OPTS = [
    ("none (today's lever)", opt_none),
    ("P1 width<=32 @applies", chain(p1, overflow)),
    ("LB alone @applies", chain(lb, overflow)),
    ("P2 bytes-row 250k", chain(overflow, bytes_row)),
    ("P3 work 1M + bytes", chain(work_col, overflow, bytes_row)),
    ("LB + P3", chain(lb, work_col, overflow, bytes_row)),
    ("P4 cells 8192", chain(cells_col, overflow)),
    ("LB + P4 cells (rec.)", chain(lb, cells_col, overflow)),
    ("P5 ratio x2/x2 floor 64k", chain(overflow, ratio_stage)),
]


def q(v, p):
    v = sorted(v); return v[min(len(v) - 1, int(p * (len(v) - 1) + 0.5))]


def score(name, f, pop):
    dec = []; br = []; ir = []; tot_d = 0; tot_o = 0; lost = []
    for x in pop:
        k, b, i = f(x)
        br.append(b / x["Db"]); ir.append(i / x["Di"]); tot_d += x["Di"]; tot_o += i
        if k.startswith("decline"):
            dec.append(x)
            if x["Lb"] <= x["Db"] * 1.0 and x["Li"] <= x["Di"] * 1.0 and not x["Lover"]:
                lost.append(x["tag"])
    return dict(name=name, n=len(pop), dec=len(dec), dectags=[d["tag"] for d in dec],
                bmed=q(br, .5), bp99=q(br, .99), bmax=max(br), imed=q(ir, .5), ip99=q(ir, .99), imax=max(ir),
                tot=tot_o / tot_d, lost=lost,
                bmaxtag=pop[br.index(max(br))]["tag"], imaxtag=pop[ir.index(max(ir))]["tag"])


def show(title, pop):
    print("\n## %s (n=%d)" % (title, len(pop)))
    print("| option | declines | bytes x med / p99 / max | instr x med / p99 / max | total instr x | admission losses |")
    print("|---|---|---|---|---|---|")
    for name, f in OPTS:
        s = score(name, f, pop)
        print("| %s | %d | %.2f / %.2f / %.2f (%s) | %.2f / %.2f / %.2f (%s) | %.3f | %d %s |" % (
            name, s["dec"], s["bmed"], s["bp99"], s["bmax"], s["bmaxtag"], s["imed"], s["ip99"], s["imax"],
            s["imaxtag"], s["tot"], len(s["lost"]), ",".join(s["lost"][:6])))


movers = [x for x in rows if x["src"] != "witness"]
wit = [x for x in rows if x["src"] == "witness"]
show("movers (520 vm->dfa + 2 artifact movers)", movers)
show("witnesses", wit)
show("ONE population (movers + witnesses)", rows)

print("\n## per-witness verdicts (A=admit, D=decline, O=overflow-decline)")
hdr = ["tag", "minw", "maxw", "LB", "D bytes", "L bytes", "x bytes", "x instr", "N x instr", "charge", "states", "cells max"]
print("| " + " | ".join(hdr + [n.split(" ")[0] + (" " + n.split(" ")[1] if n.startswith("LB +") else "") for n, _ in OPTS[1:]]) + " |")
print("|" + "---|" * (len(hdr) + len(OPTS) - 1))
for x in wit + [m for m in movers if m["Lover"] or m["Lb"] > 250000 or m["maxw"] > 32]:
    v = []
    for n, f in OPTS[1:]:
        k = f(x)[0]; v.append("O" if k == "decline-overflow" else ("D" if k.startswith("decline") else "A"))
    print("| " + " | ".join(map(str, [x["tag"], x["minw"], "inf" if x["maxw"] >= 10 ** 9 else x["maxw"], x["LB"], x["Db"], x["Lb"],
                                       "%.2f" % (x["Lb"] / x["Db"]), "%.2f" % (x["Li"] / x["Di"]), "%.2f" % (x["Ni"] / x["Di"]),
                                       x["charge"], x["states"], x["cmax"]] + v)) + " |")


def spear(a, b):
    def rk(v):
        o = sorted(range(len(v)), key=lambda i: v[i]); r = [0] * len(v); i = 0
        while i < len(o):
            j = i
            while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
            for k in range(i, j + 1): r[o[k]] = (i + j) / 2
            i = j + 1
        return r
    ra, rb = rk(a), rk(b); n = len(a); ma = sum(ra) / n; mb = sum(rb) / n
    c = sum((p - ma) * (q - mb) for p, q in zip(ra, rb))
    return c / math.sqrt(sum((p - ma) ** 2 for p in ra) * sum((q - mb) ** 2 for q in rb))


ok = [x for x in rows if not x["Lover"] and x["Le"] == "dfa"]
print("\n## predictors over the admitted-by-today's-lever DFA rows (n=%d), Spearman" % len(ok))
br = [x["Lb"] / x["Db"] for x in ok]; ir = [x["Li"] / x["Di"] for x in ok]
for k in ("charge", "states", "cmax", "csum", "maxw", "minw"):
    v = [x[k] for x in ok]
    print("- %s: bytes ratio %.2f, instr ratio %.2f" % (k, spear(v, br), spear(v, ir)))

print("\n## lower bound check: LB <= observed max interned states on every row that built (n, violations)")
viol = [x["tag"] for x in rows if x["states"] and x["LB"] > x["states"]]
print("- rows with a trace: %d; LB > observed: %d %s" % (len([x for x in rows if x['states']]), len(viol), viol[:10]))
print("- LB declines (LB > %d cells): %s" % (CELLS_BUDGET, [x["tag"] for x in rows if x["LB"] > CELLS_BUDGET]))

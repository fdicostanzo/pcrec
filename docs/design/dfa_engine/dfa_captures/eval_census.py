#!/usr/bin/env python3
"""[ENG-TDFA] lane tdfaeval: structural census of the shared-sentinel tagged finish.
COUNTS only, nothing timed, no subject run. Input: pcensus.py's TSV (docs/design/dfa_engine/dfa_captures/census.py population, run in parallel) (captures-only rows).
Instrument: the capspike construction (studies/dfacap_spike/tdfa.py), the ANCHORED
finish machine (stage-1 shape), copy-free realized (Realized: fixed classes need no
register, ops are sets r = pos - k / start + k).

Per row:
  cls        Q5 class: allfixed (every group a pattern-level constant of the span, no finish
             machine), zeroreg (no register write, offsets read off the final state),
             ops (register writes), plus out/over/notcf.
  mealy      live states of the tagged anchored machine; ustates the untagged one
  moore      states after moving each transition's op set onto a target copy (Q2)
  tagst      Moore states carrying a non-empty op set (the would-be top-range members)
  optr       op-bearing transitions (Mealy)
  cyc        op-bearing transitions inside a strongly connected component (per-iteration writes)
  cyc_kind   Q4: for each per-iteration op: self-uniform (self-loop, every looping class
             carries the same ops), self-partial (self-loop, only some looping classes write),
             multi (a cycle through 2+ states)
  tagloop    Moore tag states lying on a cycle of the Moore machine (special path per iteration)
  scan_s/scan_r  states scan-shaped (scanedge.c precondition (1), self-loop form) in the Moore
             machine: strict (dead counts as a door) / span-known (dead ignored: inside a known
             match span no byte leads to dead)
  scan_u_s/scan_u_r  same over the untagged anchored machine
  headtag    Moore states that are BOTH scan-shaped (span-known) and tag states (Q3)
"""
import csv, os, signal, sys
from multiprocessing import Pool
sys.path.insert(0, os.environ["SPIKE_DIR"])
import tdfa

MAXST = int(os.environ.get("MAXST", "6000"))
ROWSECS = int(os.environ.get("ROWSECS", "120"))


def dec(s):
    return s.encode("latin-1").decode("unicode_escape").encode("latin-1")


class RowTimeout(Exception): pass
def _alarm(s, f): raise RowTimeout()


# copied verbatim from lane tdfadesign's tag_census.py (branch lane/tdfadesign, uncommitted refinement read
# 2026-12-12): one function per tag valid at every accept of the anchored finish machine, never UNSET
def machine_fixed_groups(A, R, ncap):
    """per group: True iff each of its two tags has ONE function, s + k or e - k, valid at EVERY accept
    (unconditional and at EOF) of the anchored finish machine, and is never UNSET there. A tag's candidate
    functions at one accept are those of its value class: ('p', k) when offp is fixed, ('s', k) when offs is."""
    offp, offs = A.fixed_tables
    TOP = "TOP"
    fn = {}
    def note(t, cands):
        fn[t] = cands if t not in fn else fn[t] & cands
    def cands_of(sid, c):
        out = set()
        if offp.get((sid, c), TOP) != TOP: out.add(("p", offp[(sid, c)]))
        if offs.get((sid, c), TOP) != TOP: out.add(("s", offs[(sid, c)]))
        return frozenset(out)
    for sid, st in enumerate(A.states):
        keys, vecs = st[0]
        for ti, key in enumerate(keys):
            if key == ("M", None):
                for t, c in zip(A.livetags(key), vecs[ti]):
                    note(t, frozenset() if c == "U" else cands_of(sid, c))
        vals = A.eof(sid) if keys else None
        if vals:
            regmap = st[1]; inv = {r: c for c, r in enumerate(regmap)}
            for t, v in vals.items():
                if v == "U": note(t, frozenset())
                elif v == "P": note(t, frozenset([("p", 0)]))
                else:
                    c = inv.get(v[1]); note(t, cands_of(sid, c) if c is not None else frozenset())
    return [bool(fn.get(2 * g)) and bool(fn.get(2 * g + 1)) for g in range(1, ncap + 1)]



def live(dfa, s):
    return bool(dfa.states[s][0][0])


def scc_of(nodes, adj):
    sys.setrecursionlimit(100000)
    idx, low, on, st, comp, n = {}, {}, set(), [], {}, [0]
    def sc(v):
        idx[v] = low[v] = n[0]; n[0] += 1; st.append(v); on.add(v)
        for w in adj.get(v, ()):
            if w not in idx: sc(w); low[v] = min(low[v], low[w])
            elif w in on: low[v] = min(low[v], idx[w])
        if low[v] == idx[v]:
            while True:
                w = st.pop(); on.discard(w); comp[w] = v
                if w == v: break
    for v in nodes:
        if v not in idx: sc(v)
    return comp


def moore(dfa, R):
    """Moore form: node (d, ops) where ops = the op tuple on the transition that entered d."""
    ncls = len(dfa.classes)
    init = (dfa.init, tuple(R.init_ops))
    nodes = {init}
    tr = {}
    todo = [init]
    while todo:
        x = todo.pop()
        s = x[0]
        for c in range(ncls):
            d, _ = dfa.step(s, c)
            if not live(dfa, d):
                tr[(x, c)] = None
                continue
            y = (d, tuple(R.ops[(s, c)]))
            tr[(x, c)] = y
            if y not in nodes:
                nodes.add(y); todo.append(y)
    return nodes, tr


def scan_shaped_selfloop(nodes, tr, ncls, x, relaxed):
    """precondition (1) in its unbounded (self-loop) form: the loop classes C go to x itself,
    every other class goes to ONE exit (dead counted as a door unless relaxed)."""
    C = [c for c in range(ncls) if tr[(x, c)] == x]
    if not C:
        return False
    outs = {tr[(x, c)] for c in range(ncls) if tr[(x, c)] != x}
    if relaxed:
        outs.discard(None)
    return len(outs) <= 1 and (len(outs) == 1 or relaxed)


def one(r):
    signal.signal(signal.SIGALRM, _alarm)
    pat = dec(r["pattern_esc"]); fl = r["flags"]; utf8 = r["enc"] in ("utf8", "utf-8") or "u" in fl
    o = dict(cls="", why="", mealy="", ustates="", moore="", tagst="", optr="", cyc="", cyc_self_uniform="",
             cyc_self_partial="", cyc_multi="", tagloop="", scan_s="", scan_r="", scan_u_s="", scan_u_r="",
             headtag="", rregs="", ncap=r["ncaps"], pattern_esc=r["pattern_esc"])
    signal.alarm(ROWSECS)
    try:
        ast, ncap = tdfa.parse(pat, fl, utf8)
        anfa = tdfa.TNFA(ast, ncap, anchored=True)
        if len(anfa.n) > 20000:
            raise tdfa.Unsupported("NFA over 20000 nodes")
        try:
            A = tdfa.TDFA(anfa, max_states=MAXST)
            U = tdfa.TDFA(anfa, tagged=False, max_states=MAXST)
        except tdfa.TooBig:
            o.update(cls="over"); return o
        o["mealy"] = A.stats()["states"]; o["ustates"] = U.stats()["states"]
        try:
            R = tdfa.Realized(A)
        except tdfa.NotCopyFree:
            o.update(cls="notcf"); return o
        mf = machine_fixed_groups(A, R, ncap)
        nops = sum(1 for v in R.ops.values() if v) + (1 if R.init_ops else 0)
        o["rregs"] = R.nregs
        o["cls"] = "allfixed" if all(mf) else ("zeroreg" if R.nregs == 0 else "ops")
        o["optr"] = sum(1 for (s, c), v in R.ops.items() if v and live(A, A.step(s, c)[0]))
        # Q4: per-iteration ops on the Mealy machine
        lv = [s for s in range(len(A.states)) if live(A, s)]
        adj = {}
        for (s, c), (d, _) in A.trans.items():
            if live(A, s) and live(A, d): adj.setdefault(s, set()).add(d)
        comp = scc_of(lv, adj)
        ncls = len(A.classes)
        su = sp = mu = 0
        for (s, c), (d, _) in A.trans.items():
            ops = R.ops.get((s, c))
            if not ops or not live(A, d) or comp.get(s) != comp.get(d):
                continue
            if s == d:
                loopc = [k for k in range(ncls) if A.step(s, k)[0] == s]
                if all(R.ops[(s, k)] == ops for k in loopc): su += 1
                else: sp += 1
            else:
                mu += 1
        o.update(cyc=su + sp + mu, cyc_self_uniform=su, cyc_self_partial=sp, cyc_multi=mu)
        # Q2/Q3: Moore form
        nodes, tr = moore(A, R)
        o["moore"] = len(nodes)
        tags = {x for x in nodes if x[1]}
        o["tagst"] = len(tags)
        madj = {}
        for (x, c), y in tr.items():
            if y is not None: madj.setdefault(x, set()).add(y)
        mcomp = scc_of(list(nodes), madj)
        cyc_nodes = set()
        for x in nodes:
            for y in madj.get(x, ()):
                if mcomp[x] == mcomp[y]: cyc_nodes.add(x); cyc_nodes.add(y)
        o["tagloop"] = len(tags & cyc_nodes)
        ss = {x for x in nodes if scan_shaped_selfloop(nodes, tr, ncls, x, False)}
        sr = {x for x in nodes if scan_shaped_selfloop(nodes, tr, ncls, x, True)}
        o["scan_s"] = len(ss); o["scan_r"] = len(sr); o["headtag"] = len(sr & tags)
        # untagged anchored machine
        un = [s for s in range(len(U.states)) if live(U, s)]
        utr = {}
        for s in un:
            for c in range(len(U.classes)):
                d, _ = U.step(s, c)
                utr[(s, c)] = d if live(U, d) else None
        o["scan_u_s"] = sum(1 for s in un if scan_shaped_selfloop(un, utr, len(U.classes), s, False))
        o["scan_u_r"] = sum(1 for s in un if scan_shaped_selfloop(un, utr, len(U.classes), s, True))
    except tdfa.Unsupported as e:
        o.update(cls="out", why=str(e))
    except RowTimeout:
        o.update(cls="timeout")
    except RecursionError:
        o.update(cls="out", why="recursion")
    finally:
        signal.alarm(0)
    return o


COLS = ("cls why ncap mealy ustates moore tagst optr rregs cyc cyc_self_uniform cyc_self_partial cyc_multi "
        "tagloop scan_s scan_r scan_u_s scan_u_r headtag pattern_esc").split()

if __name__ == "__main__":
    rows = [r for r in csv.DictReader(open(sys.argv[1]), delimiter="\t")
            if r["engine"] == "vm" and r["why"].startswith("capture group") and r["engine_nc"] == "dfa"]
    print("\t".join(COLS))
    with Pool(int(os.environ.get("J", "12"))) as p:
        for o in p.imap(one, rows, chunksize=1):
            print("\t".join(str(o[c]) for c in COLS)); sys.stdout.flush()

#!/usr/bin/env python3
"""witness model, critic round r121 (lens witness).  Runs predicate programs under
 (a) predgraph1's pgraph.resolve (imported, evaluate-where-written, apply_flag at the place), and
 (b) the NOTE's rule (NOTE:204 R2 + NOTE:212 R-1 paragraph), implemented from the TEXT.

READINGS of (b), written down BEFORE running:
 B1 "every edge keeps its case mark to lowering": literals parse to edges with own/file/open marks
    (pgraph's parser, imported); nothing is folded at resolve time except by an explicit place.
 B2 "`&` is deferred": resolve builds a DeferAnd node (operands kept as trees); it is evaluated
    (pgraph.make_and, the one product) only at LOWERING, after every place has walked.
 B3 "a place's explicit i makes every open edge own and folded": the place-walk sets ci and mark own
    on open/file spelled edges (pgraph.apply_flag on the LEAF only; the walk itself is mine).
    -i at a place (hole-flags REC:7809, both directions): same walk, ci False.
 B4 "the place-walk does not descend into an evaluated-where-written operator; it records a case
    closure over it, applied to that subtree's evaluated automaton".
    Variants (the text is silent):
    WALK   = 'descend' (B4 absent: R-1 alone, the note's own counter-reading) | 'closure' (B4).
    CLOS   = what the closure does to the evaluated automaton's edges:
             'open'  : widens only non-own edges (the mark the product gave the result edge),
             'all'   : a true case closure of the language: every edge, own included.
    MINUS  = what a recorded -i does at lowering:
             'narrow': non-own (or all, under CLOS=all) edges narrowed to the left side's spelling,
             'noop'  : a closure exists only for i; -i over an evaluated operator does nothing.
    LOOK   = does a regex-text lookaround count as an evaluated-where-written operator?
             'walk'  : no, it is syntax; the walk descends into its body (the ruling's "where placed"),
             'opset' : yes; the closure applies to the lookaround's evaluated SET (allowed continuations):
                       for a negative lookaround under i: allowed iff SOME re-casing of the continuation
                       avoids the body, i.e. the body shrinks to its per-edge INTERIOR (chars whose whole
                       case class is in the edge); exact for the single-path bodies used here.
             ('opbody', the closure applied to the body's automaton, equals 'walk' under CLOS=open and
              is folded into the CLOS=all runs via the body walk; not run separately.)
 Nested places: the inner place's record is applied first (nearer explicit setting wins: edges it
 makes own are skipped by the outer, under CLOS=open).
"""
import itertools
import os
import re as pyre
import sys

EV = "/var/tmp/pcrec-pcrec/scratch/crit-gfarch-pred/R/tree/docs/dev/lanes/predgraph1_evidence"
sys.path.insert(0, EV)
import pgraph as P  # noqa: E402

Ch, Seq, Alt, Rep, Grp, Asrt, Look, Bref, Hole, Auto, Box = (P.Ch, P.Seq, P.Alt, P.Rep, P.Grp, P.Asrt, P.Look,
                                                            P.Bref, P.Hole, P.Auto, P.Box)
FormError, CompVal = P.FormError, P.CompVal


class DeferAnd:
    def __init__(self, a, b):
        self.a, self.b, self.clos = a, b, []


class LookB(Look):
    def __init__(self, x, ahead, neg, world=None, clos=None):
        super().__init__(x, ahead, neg, world)
        self.clos = list(clos or [])


def cp(r):
    if isinstance(r, DeferAnd):
        d = DeferAnd(cp(r.a), cp(r.b))
        d.clos = list(r.clos)
        return d
    if isinstance(r, CompVal): return CompVal(cp(r.r))
    if isinstance(r, tuple):  # a label test
        return r
    if isinstance(r, Ch): return r.copy()
    if isinstance(r, (Seq, Alt)): return type(r)([cp(x) for x in r.xs])
    if isinstance(r, Rep): return Rep(cp(r.x), r.lo, r.hi, r.greedy)
    if isinstance(r, Grp): return Grp(cp(r.x), r.num, r.name, r.gid)
    if isinstance(r, Look): return LookB(cp(r.x), r.ahead, r.neg, r.world, getattr(r, "clos", []))
    if isinstance(r, (Asrt, Bref, Auto, Box)): return P.rcopy(r)
    raise TypeError(r)


V = {"WALK": "closure", "CLOS": "open", "MINUS": "narrow", "LOOK": "walk"}


def place(r, f):
    """B3/B4: the place-walk."""
    if isinstance(r, (Ch, Bref)):
        P.apply_flag(r, f)
    elif isinstance(r, (Seq, Alt)):
        for x in r.xs: place(x, f)
    elif isinstance(r, (Rep, Grp)):
        place(r.x, f)
    elif isinstance(r, Look):
        if V["LOOK"] == "opset":
            r.clos.append(f)
        else:
            place(r.x, f)
    elif isinstance(r, Auto):
        P.apply_flag(r, f)
    elif isinstance(r, DeferAnd):
        if V["WALK"] == "descend":
            place(r.a, f)
            if isinstance(r.b, CompVal): place(r.b.r, f)
            elif not isinstance(r.b, tuple): place(r.b, f)
        else:
            r.clos.append(f)
    elif isinstance(r, Asrt):
        pass
    else:
        raise TypeError(r)


def resolve_region_b(r):
    if isinstance(r, Hole):
        v = resolve_b(r.e)
        if isinstance(v, CompVal):
            raise FormError("lone-complement", "a complement cannot be placed")
        if isinstance(v, tuple):
            raise FormError("label-test", "a test cannot be placed")
        v = cp(v)
        if r.place is not None:
            place(v, r.place)
        return v
    if isinstance(r, (Seq, Alt)): return type(r)([resolve_region_b(x) for x in r.xs])
    if isinstance(r, Rep): return Rep(resolve_region_b(r.x), r.lo, r.hi, r.greedy)
    if isinstance(r, Grp): return Grp(resolve_region_b(r.x), r.num, r.name, r.gid)
    if isinstance(r, Look): return LookB(resolve_region_b(r.x), r.ahead, r.neg, r.world)
    return r


def resolve_b(e):
    env = P.CUR_ENV[0]
    k = e.k
    if k == "lit":
        text, fl, f = e.a
        return resolve_region_b(P.parse_literal(text, fl, f, env))
    if k == "resolved":
        return e.a[0]
    if k == "name":
        name = e.a[0]
        if name not in env.cache:
            f, text = env.names[name]
            env.cache[name] = resolve_b(P.parse_expr(text, f, env)) if isinstance(text, str) else resolve_b(text)
        return env.cache[name]
    if k == "comp":
        return CompVal(resolve_b(e.a[0]))
    if k == "call":
        name, arg = e.a
        param, body = env.macros[name]
        argv = resolve_b(arg)
        lib = P.File("<macro %s>" % name)
        sub = P.Env.__new__(P.Env); sub.__dict__.update(env.__dict__)
        sub.names = dict(env.names); sub.names[param] = (lib, P.E("resolved", argv)); sub.cache = dict(env.cache)
        sub.cache.pop(param, None)
        P.CUR_ENV[0] = sub
        try:
            return resolve_b(P.parse_expr(body, lib, sub))
        finally:
            P.CUR_ENV[0] = env
    if k == "and":
        a, b = resolve_b(e.a[0]), resolve_b(e.a[1])
        if isinstance(a, CompVal) and not isinstance(b, CompVal):
            a, b = b, a
        return DeferAnd(a, b)
    if k == "str":
        return P.resolve(e)
    raise FormError("expr-b", k)


def interior(r):
    """per-edge interior: the chars whose whole case class lies in the edge."""
    if isinstance(r, Ch):
        S = r.eff()
        keep = frozenset(c for c in S if P.fold({c}) <= S)
        return Ch(keep, False, False, "own")
    if isinstance(r, (Seq, Alt)): return type(r)([interior(x) for x in r.xs])
    if isinstance(r, (Rep, Grp)):
        x = cp(r); x.x = interior(r.x); return x
    raise FormError("opset", "interior of %s not modelled" % type(r).__name__)


def close_auto(res, f):
    if V["CLOS"] == "open" or isinstance(res, Box):
        if not f and V["MINUS"] == "noop":
            return
        P.apply_flag(res, f)
        return
    if not f and V["MINUS"] == "noop":
        return
    for edges in res.nfa.E:
        for e in edges:
            if e[0] == "c":
                ch = e[1]
                ch.base = P.fold(ch.base) if f else (ch.base & ch.narrow)
                ch.mk = "own"
    res.nfa.recache()


def lower(r):
    if isinstance(r, DeferAnd):
        a = lower(r.a)
        b = CompVal(lower(r.b.r)) if isinstance(r.b, CompVal) else (r.b if isinstance(r.b, tuple) else lower(r.b))
        res = P.make_and(a, b)
        for f in r.clos:
            close_auto(res, f)
        return res
    if isinstance(r, (Seq, Alt)): return type(r)([lower(x) for x in r.xs])
    if isinstance(r, Rep): return Rep(lower(r.x), r.lo, r.hi, r.greedy)
    if isinstance(r, Grp): return Grp(lower(r.x), r.num, r.name, r.gid)
    if isinstance(r, Look):
        body = lower(r.x)
        for f in getattr(r, "clos", []):
            if r.neg and f:
                body = interior(body)
            else:
                place(body, f)
        return Look(body, r.ahead, r.neg, r.world)
    return r


class ProgB:
    def __init__(self, env, text, f):
        P.CUR_ENV[0] = env
        reg = resolve_b(P.parse_expr(text, f, env))
        if isinstance(reg, CompVal): raise FormError("lone-complement", "")
        self.nfa = P.compile_region(lower(reg))


def build(rule, text, files, binds):
    env, f = P.make_env(files, binds)
    try:
        return (P.Program(env, text, f) if rule == "a" else ProgB(env, text, f)).nfa
    except FormError as ex:
        return "error:" + ex.kind


def answers(nfa, whole_subj, srch_subj):
    if isinstance(nfa, str):
        return {"ERR": nfa}
    out = {}
    for s in whole_subj:
        out[("W", s)] = P.m_whole(nfa, s)
    for s in srch_subj:
        m = P.m_search(nfa, s)
        out[("S", s)] = None if m is None else (m[0], m[1])
        out[("F", s)] = tuple(P.m_findall(nfa, s))
    return out

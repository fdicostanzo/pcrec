#!/usr/bin/env python3
"""lbstudy shape classifier (COUNTS ONLY on any mined corpus): parse a pattern with
Python's own regex parser (re._parser; PCRE-only syntax -> 'unparsed') and classify each
lookbehind and the pattern as a whole by the study's strategy classes.

Per pattern, the class (first match wins):
  no-lb         no lookbehind at all
  FA            every top alternative = zero-width items, then a remainder with min width 0
                and no assertion anywhere in it (conservative)
  STOP          one top alternative; it opens with a positive fixed-width lookbehind (after
                zero-width items only) holding a position whose byte set is disjoint from the
                lookbehind's later bytes and every byte the remainder consumes
  ENDDROP       every lookbehind sits at top level, followed only by fixed-width items
  SPLIT         every lookbehind sits at top level behind a fixed-width prefix (start-pinned)
  FLOAT         anything else (a lookbehind inside a quantifier/group, or behind and ahead of
                variable-width parts)
Also per pattern: primed (some lookbehind can reach before the match start), maxlbw.
usage: classify.py < patterns   (one per line)  -> TSV: class primed maxlbw nlb pattern
       classify.py --counts < patterns           -> counts only
"""
import sys, re
try:
    import re._parser as sp
    import re._constants as C
except ImportError:
    import sre_parse as sp
    import sre_constants as C

ALL = frozenset(range(256))
W = frozenset(b"abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_")
D = frozenset(b"0123456789")
S = frozenset(b" \t\n\r\f\v")
CAT = {C.CATEGORY_DIGIT: D, C.CATEGORY_NOT_DIGIT: ALL - D, C.CATEGORY_WORD: W, C.CATEGORY_NOT_WORD: ALL - W,
       C.CATEGORY_SPACE: S, C.CATEGORY_NOT_SPACE: ALL - S}
ZW = (C.AT, C.ASSERT, C.ASSERT_NOT)


def fold(bs, ic):
    if not ic:
        return bs
    out = set(bs)
    for b in bs:
        ch = chr(b)
        if ch.isalpha() and b < 128:
            out.add(ord(ch.swapcase()))
    return frozenset(out)


def setof(op, av, ic):
    """byte set of one single-character item, or None"""
    if op == C.LITERAL:
        return fold(frozenset([av]) if av < 256 else frozenset(chr(av).encode()), ic)
    if op == C.NOT_LITERAL:
        return ALL - fold(frozenset([av]) if av < 256 else frozenset(), ic)
    if op == C.ANY:
        return ALL
    if op == C.IN:
        acc = set()
        neg = False
        for o, a in av:
            if o == C.NEGATE:
                neg = True
            elif o == C.LITERAL:
                acc |= (set([a]) if a < 256 else set(chr(a).encode()))
            elif o == C.RANGE:
                acc |= set(x for x in range(a[0], min(a[1], 255) + 1))
                if a[1] > 255:
                    acc |= set(range(0x80, 0x100))
            elif o == C.CATEGORY:
                acc |= CAT.get(a, ALL)
            else:
                acc |= ALL
        acc = fold(frozenset(acc), ic)
        return ALL - acc if neg else acc
    return None


def consumed(seq, ic):
    """every byte a subpattern can consume (lookarounds excluded)"""
    out = set()
    for op, av in seq:
        s = setof(op, av, ic)
        if s is not None:
            out |= s
        elif op in (C.MAX_REPEAT, C.MIN_REPEAT, C.POSSESSIVE_REPEAT):
            out |= consumed(av[2], ic)
        elif op == C.SUBPATTERN:
            out |= consumed(av[-1], ic)
        elif op == C.ATOMIC_GROUP:
            out |= consumed(av, ic)
        elif op == C.BRANCH:
            for b in av[1]:
                out |= consumed(b, ic)
        elif op in ZW:
            pass
        else:
            out |= ALL
    return out


def has_assert(seq):
    for op, av in seq:
        if op in ZW:
            return True
        if op in (C.MAX_REPEAT, C.MIN_REPEAT, C.POSSESSIVE_REPEAT):
            if has_assert(av[2]):
                return True
        elif op == C.SUBPATTERN:
            if has_assert(av[-1]):
                return True
        elif op == C.ATOMIC_GROUP:
            if has_assert(av):
                return True
        elif op == C.BRANCH:
            if any(has_assert(b) for b in av[1]):
                return True
        elif op in (C.GROUPREF, C.GROUPREF_EXISTS):
            return True
    return False


def lbs(seq, depth, out):
    """collect (depth, node) for every lookbehind"""
    for op, av in seq:
        if op in (C.ASSERT, C.ASSERT_NOT):
            if av[0] == -1:
                out.append((depth, op, av[1]))
            lbs(av[1], depth + 1, out)
        elif op in (C.MAX_REPEAT, C.MIN_REPEAT, C.POSSESSIVE_REPEAT):
            lbs(av[2], depth + 1, out)
        elif op == C.SUBPATTERN:
            lbs(av[-1], depth + 1, out)
        elif op == C.ATOMIC_GROUP:
            lbs(av, depth + 1, out)
        elif op == C.BRANCH:
            for b in av[1]:
                lbs(b, depth + 1, out)
    return out


def width(seq):
    try:
        return sp.SubPattern(seq.state, list(seq)).getwidth() if hasattr(seq, "state") else seq.getwidth()
    except Exception:
        return (0, 1 << 30)


def sub(parent, items):
    s = sp.SubPattern(parent.state, list(items))
    return s


def top_alts(p):
    if len(p) == 1 and p[0][0] == C.BRANCH:
        return [sub(p, b) for b in p[0][1][1]]
    return [p]


def lb_byte_positions(body, ic):
    """list of byte sets per position of a fixed-width lookbehind body made of single-char
    items (with fixed counts); None if not of that form or a branch"""
    out = []
    for op, av in body:
        s = setof(op, av, ic)
        if s is not None:
            out.append(s)
        elif op == C.MAX_REPEAT and av[0] == av[1] and len(av[2]) == 1 and setof(*av[2][0], ic) is not None:
            out.extend([setof(*av[2][0], ic)] * av[0])
        else:
            return None
    return out


def classify(pat):
    flags = 0
    try:
        p = sp.parse(pat, flags)
    except Exception:
        return ("unparsed", "-", 0, 0)
    ic = bool(p.state.flags & re.IGNORECASE)
    L = lbs(p, 0, [])
    if not L:
        return ("no-lb", "-", 0, 0)
    alts = top_alts(p)
    maxw = 0
    primed = False
    allfa = True
    all_end = True
    all_start = True
    stop = False
    for a in alts:
        items = list(a)
        # FA: leading zero-width items, then an assertion-free remainder of min width 0
        k = 0
        while k < len(items) and items[k][0] in ZW:
            k += 1
        rem = sub(a, items[k:])
        if not (rem.getwidth()[0] == 0 and not has_assert(rem)):
            allfa = False
        # per top-level lookbehind: start-pinned / end-pinned
        nested_lb = len(lbs(a, 0, [])) != sum(1 for op, av in items if op in (C.ASSERT, C.ASSERT_NOT) and av[0] == -1)
        if nested_lb:
            all_end = all_start = False
        for i, (op, av) in enumerate(items):
            if op in (C.ASSERT, C.ASSERT_NOT) and av[0] == -1:
                bw = av[1].getwidth()
                maxw = max(maxw, bw[1])
                pre = sub(a, items[:i]).getwidth()
                post = sub(a, items[i + 1:]).getwidth()
                if bw[1] > pre[0]:
                    primed = True
                if pre[0] != pre[1]:
                    all_start = False
                if post[0] != post[1]:
                    all_end = False
        if nested_lb:
            for d, op, body in lbs(a, 0, []):
                bw = body.getwidth()
                maxw = max(maxw, bw[1])
                primed = True  # conservative: a nested lookbehind may reach before the start
    if len(alts) == 1:
        items = list(alts[0])
        k = 0
        while k < len(items) and items[k][0] in ZW and not (items[k][0] == C.ASSERT and items[k][1][0] == -1):
            k += 1
        if k < len(items) and items[k][0] == C.ASSERT and items[k][1][0] == -1:
            pos = lb_byte_positions(items[k][1][1], ic)
            if pos:
                body_bytes = consumed(sub(alts[0], items[k + 1:]), ic)
                later = set()
                for j in range(len(pos) - 1, -1, -1):
                    if not (pos[j] & body_bytes) and not (pos[j] & later):
                        stop = True
                        break
                    later |= pos[j]
    if allfa:
        c = "FA"
    elif stop:
        c = "STOP"
    elif all_end:
        c = "ENDDROP"
    elif all_start:
        c = "SPLIT"
    else:
        c = "FLOAT"
    return (c, "primed" if primed else "inside", maxw, len(L))


def main():
    counts = "--counts" in sys.argv
    from collections import Counter
    cnt = Counter()
    wb = Counter()
    for line in sys.stdin:
        pat = line.rstrip("\n")
        if not pat:
            continue
        c, pr, mw, n = classify(pat)
        cnt[(c, pr)] += 1
        if c not in ("no-lb", "unparsed"):
            wb[("w<=8" if mw <= 8 else "w9-32" if mw <= 32 else "w>32", c)] += 1
        if not counts:
            print("\t".join([c, pr, str(mw), str(n), pat]))
    if counts:
        for k, v in sorted(cnt.items()):
            print("%s\t%s\t%d" % (k[0], k[1], v))
        for k, v in sorted(wb.items()):
            print("width\t%s\t%s\t%d" % (k[0], k[1], v))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""lbstudy strategy checker: each candidate start strategy, modelled from its stated
fact, against libpcre2's (start, end) on every subject over a small alphabet, every
start position.  The forward end E is taken from libpcre2 (the forward scan's job,
unchanged by any start strategy); the strategy must reproduce libpcre2's START.

usage: check.py SHAPES.tsv [MAXLEN]  -> one line per shape: name strategy cells matched wrong first-wrong
SHAPES.tsv columns: name, pattern, flags(i,u or -), alphabet (python escape string), strategy, args
strategies:
  FA                first accept: s = min end over matches starting >= from
  STOP X d          s = (last i < E with subj[i] in X) + d + 1      (X: python escape string)
  ENDDROP PNOL      s = min q >= from with a match of PNOL occupying exactly [q, E)
  SPLIT LB M        s = min q >= from with LB (an assertion) true at q and M occupying exactly [q, E)
"""
import itertools, sys, codecs
sys.path.insert(0, "/var/tmp/pcrec-pcrec/scratch/lbstudy")
import p2

ANCH = 0x80000000  # PCRE2_ANCHORED


def unesc(s):
    return codecs.decode(s, "unicode_escape").encode("latin-1") if s else b""


class Exact:
    """does some match of PAT occupy exactly [q, p) (anchored at q, ending at p)?"""
    def __init__(self, pat, opts, utf):
        self.pat, self.opts, self.utf = pat, opts, utf
        self.cache = {}

    def at(self, subj, q, p):
        if self.utf:
            # truncation: valid only for patterns without lookahead/$/\b (checked by caller)
            c = self.cache.get(-1)
            if c is None:
                c = self.cache[-1] = p2.P2("(?:%s)\\z" % self.pat, self.opts)
            rc = p2._L.pcre2_match_8(c.code, subj, p, q, ANCH, c.md, None)
            return rc >= 0
        c = self.cache.get(p)
        if c is None:
            c = self.cache[p] = p2.P2("(?:%s)(?<=\\A(?s:.){%d})" % (self.pat, p), self.opts)
        rc = p2._L.pcre2_match_8(c.code, subj, len(subj), q, ANCH, c.md, None)
        if rc < -1:
            raise RuntimeError(rc)
        return rc >= 0


def subjects(alpha, maxlen, utf):
    units = alpha
    for L in range(0, maxlen + 1):
        for t in itertools.product(units, repeat=L):
            s = b"".join(t)
            if utf:
                try:
                    s.decode("utf-8")
                except UnicodeDecodeError:
                    continue
            yield s


def run(name, pat, flags, alpha, strat, args, maxlen, extra_subj=()):
    opts = (p2.CASELESS if "i" in flags else 0) | (p2.UTF if "u" in flags else 0)
    utf = "u" in flags
    P = p2.P2(pat, opts)
    units = [bytes([c]) for c in unesc(alpha)] if not utf else [u.encode() for u in alpha]
    if strat == "FA":
        ex = Exact(pat, opts, utf)
    elif strat == "STOP":
        X = set(unesc(args[0]))
        d = int(args[1])
    elif strat == "ENDDROP":
        ex = Exact(args[0], opts, utf)
    elif strat == "LIT":
        LIT = eval(args[0])
    elif strat == "SPLIT":
        LB = p2.P2(args[0], opts)
        ex = Exact(args[1], opts, utf)
    cells = matched = wrong = 0
    first = None
    subs = itertools.chain(subjects(units, maxlen, utf), [eval(x) for x in extra_subj])
    for s in subs:
        starts = range(len(s) + 1) if len(s) <= 20 else sorted(set(range(0, len(s) + 1, 3)) | set(range(len(s) - 3, len(s) + 1)))
        if utf:
            starts = [i for i in starts if i == len(s) or (s[i] & 0xC0) != 0x80]
        for f in starts:
            cells += 1
            m = P.match(s, f)
            if m is None:
                continue
            matched += 1
            S, E = m
            if strat == "FA":
                got = None
                for p in range(f, len(s) + 1):
                    if utf and p < len(s) and (s[p] & 0xC0) == 0x80:
                        continue
                    if any(ex.at(s, q, p) for q in range(f, p + 1) if not utf or q == len(s) or (s[q] & 0xC0) != 0x80):
                        got = p
                        break
            elif strat == "LIT":
                got = next((p for p in range(f, len(s) + 1) if p >= len(LIT) and s[p - len(LIT):p] == LIT), None)
            elif strat == "STOP":
                idx = [i for i in range(E) if s[i] in X]
                got = idx[-1] + d + 1 if idx else None
            elif strat in ("ENDDROP", "SPLIT"):
                got = None
                for q in range(f, E + 1):
                    if utf and q < len(s) and (s[q] & 0xC0) == 0x80:
                        continue
                    if strat == "SPLIT":
                        rc = p2._L.pcre2_match_8(LB.code, s, len(s), q, ANCH, LB.md, None)
                        if rc < 0:
                            continue
                    if ex.at(s, q, E):
                        got = q
                        break
            if got != S:
                wrong += 1
                if first is None:
                    first = (s, f, (S, E), got)
    return cells, matched, wrong, first


def main():
    maxlen = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    for line in open(sys.argv[1]):
        line = line.rstrip("\n")
        if not line or line.startswith("#"):
            continue
        parts = line.split("\t")
        name, pat, flags, alpha, strat = parts[:5]
        args = parts[5:]
        extra = []
        if "|EXTRA|" in line:
            idx = parts.index("|EXTRA|")
            args, extra = parts[5:idx], parts[idx + 1:]
        ml = maxlen
        c, m, w, fst = run(name, pat, flags, alpha, strat, args, ml, extra)
        print("\t".join([name, pat, flags, strat + (" " + " ".join(args) if args else ""), str(c), str(m), str(w), repr(fst) if fst else "-"]), flush=True)


if __name__ == "__main__":
    main()

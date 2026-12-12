#!/usr/bin/env python3
"""[ENG-TDFA] lane tdfaeval: PROTOTYPE of the evaluated stage-1 pipeline (study code, scratch only).

Pipeline: LOCATE gives the match span (S, E) -- today's shipped DFA forward+reverse search,
whose contract is PCRE2's group-0 span; the prototype takes that span from libpcre2 itself.
FINISH: the ANCHORED tagged machine, entered at S with the entry context of byte S-1, run in
MOORE form (each op set moved onto a target-state copy), with the tag states renumbered into a
TOP range so the loop's only per-byte test is `id >= FLOOR` (dead lives above the range); the
rare path applies the state's ops. Variant W ("write once"): a tag state on a SELF-LOOP does
not re-apply its ops per iteration; they are applied once, when the loop is left or the finish
stops, at the last entry position (ops are r = pos - k / start + k). The finish consumes bytes
S..E-1, then the one byte at E when E < n (a pending one-byte assertion resolves there), or EOF.

Reports per case: subjects, mismatches vs libpcre2 for the Moore/top-range finish (plain, W),
special-path entries per matched byte (a STRUCTURAL count, not a timing).

Usage: python3 proto.py cases [maxlen]     (the spike's 70 named cases)
       python3 proto.py rows ROWS.tsv     (pattern_esc column; exhaustive class-rep subjects)
"""
import itertools, os, signal, sys
sys.path.insert(0, os.environ["SPIKE_DIR"])
import tdfa
import oracle


class CTDFA(tdfa.TDFA):
    """the anchored TDFA entered with the PREVIOUS byte's signature (None = subject start)."""
    def __init__(self, nfa, sig, tagged=True, max_states=6000):
        self.nfa = nfa; self.tagged = tagged
        self.classes, self.cmap = tdfa.byte_classes(nfa)
        self.states = []; self.index = {}; self.trans = {}; self.feeds = {}; self.eofs = {}
        self.max_states = max_states; self.nregs = 0
        seeds = [("node", nfa.start, {t: "U" for t in range(nfa.ntags)}, frozenset(), None)]
        res = tdfa.closure(nfa, seeds, sig, None)
        self.init, self.init_ops = self.intern(res, [])
        self.build()


class Finish:
    """one entry context's finish machine in Moore form with a top-range tag floor."""
    def __init__(self, nfa, sig):
        A = CTDFA(nfa, sig)
        R = tdfa.Realized(A)
        self.A, self.R = A, R
        ncls = len(A.classes)
        live = lambda s: bool(A.states[s][0][0])
        init = (A.init, tuple(R.init_ops))
        nodes, todo, tr = [init], [init], {}
        seen = {init}
        while todo:
            x = todo.pop()
            for c in range(ncls):
                d, _ = A.step(x[0], c)
                if not live(d):
                    tr[(x, c)] = None; continue
                y = (d, tuple(R.ops[(x[0], c)]))
                tr[(x, c)] = y
                if y not in seen:
                    seen.add(y); nodes.append(y); todo.append(y)
        # renumber: plain states low, tag states in the top range, dead above (= len)
        plain = [x for x in nodes if not x[1]]
        tags = [x for x in nodes if x[1]]
        self.order = plain + tags
        self.id = {x: i for i, x in enumerate(self.order)}
        self.FLOOR = len(plain)
        self.DEAD = len(self.order)
        self.tab = {}
        for (x, c), y in tr.items():
            self.tab[(self.id[x], c)] = self.DEAD if y is None else self.id[y]
        self.selfloop = {i for i in range(self.FLOOR, self.DEAD)
                         if any(self.tab[(i, c)] == i for c in range(ncls))}
        self.init = self.id[init]

    def run(self, subj, S, E, write_once):
        sab = os.environ.get("PROTO_SAB", "")
        A, R = self.A, self.R
        regs = [-1] * max(R.nregs, 1)
        special = 0
        pending = None   # (node id, pos) whose ops are deferred (variant W)

        def apply(i, pos):
            if sab == "noop": return
            if sab == "late": pos += 1
            for r, base, k in self.order[i][1]:
                regs[r] = pos - k if base == "pos" else S + k

        def flush():
            nonlocal pending
            if pending is not None:
                apply(*pending); pending = None

        def out(sid, ti, pos):
            (keys, vecs), _ = A.states[sid]
            tags = {}
            for t, c in zip(A.livetags(keys[ti]), vecs[ti]):
                if c == "U":
                    tags[t] = -1; continue
                k = R.kind[(sid, c)]
                tags[t] = pos - k[1] if k[0] == "p" else S + k[1] if k[0] == "s" else regs[k[1]]
            return tdfa.result_from_tags(A.nfa, tags)

        def best_at(i, pos):
            sid = self.order[i][0]
            keys = A.states[sid][0][0]
            if keys and keys[-1] == ("M", None):
                flush()
                return out(sid, len(keys) - 1, pos)
            return None

        x = self.init
        if x >= self.FLOOR:
            apply(x, S)
        best = best_at(x, S)
        n = len(subj)
        last = min(E + 1, n)   # consume S..E-1 and the byte at E when E < n
        for p in range(S, last):
            nx = self.tab[(x, A.cmap[subj[p]])]
            if nx >= self.FLOOR:            # THE ONE TEST: dead or tag state
                if nx == self.DEAD:
                    flush()
                    return best, special
                special += 1
                if write_once and nx == x and x in self.selfloop:
                    pending = (x, p + 1)    # re-entry of a self-looping tag state: defer
                else:
                    flush()
                    if write_once and nx in self.selfloop:
                        pending = (nx, p + 1)
                    else:
                        apply(nx, p + 1)
            elif pending is not None:
                flush()
            x = nx
            b = best_at(x, p + 1)
            if b is not None:
                best = b
        flush()
        if last == n:   # EOF resolution, read through the realized kinds (as Realized.run)
            sid = self.order[x][0]
            vals = A.eof(sid)
            if vals is not None:
                regmap = A.states[sid][1]
                inv = {r: c for c, r in enumerate(regmap)}
                tags = {}
                for t, v in vals.items():
                    if v == "U": tags[t] = -1
                    elif v == "P": tags[t] = n
                    else:
                        k = R.kind[(sid, inv[v[1]])]
                        tags[t] = n - k[1] if k[0] == "p" else S + k[1] if k[0] == "s" else regs[k[1]]
                best = tdfa.result_from_tags(A.nfa, tags)
        return best, special


class Pipeline:
    def __init__(self, pat, flags, utf8):
        ast, ncap = tdfa.parse(pat, flags, utf8)
        self.nfa = tdfa.TNFA(ast, ncap, anchored=True)
        self.ncap = ncap
        self.fin = {}
        self.ref = oracle.Pcre2(pat, flags, utf8, ncap)

    def finish(self, sig):
        if sig not in self.fin:
            self.fin[sig] = Finish(self.nfa, sig)
        return self.fin[sig]

    def check(self, subj):
        want = self.ref.search(subj)
        if want is None or (isinstance(want, tuple) and want[0] == "ERR"):
            return want, None, None, 0, 0
        S, E = want[0]
        sig = tdfa.sigof(self.nfa, subj[S - 1] if S > 0 else None)
        try:
            f = self.finish(sig)
        except tdfa.NotCopyFree:
            return None, None, None, 0, 0
        g0, sp0 = f.run(subj, S, E, False)
        g1, sp1 = f.run(subj, S, E, True)
        return want, g0, g1, sp0, sp1


def alphabet_of(pat):
    al = sorted(set(chr(c) for c in pat if chr(c).isalnum()))
    return "".join(al) + "x"


def subjects(alpha, maxlen):
    for n in range(maxlen + 1):
        for t in itertools.product(alpha, repeat=n):
            yield "".join(t).encode() if isinstance(alpha, str) else bytes(t)


def run_one(name, pat, flags, subs, utf8=False):
    P = Pipeline(pat, flags, utf8)
    try:
        P.finish(None)
    except tdfa.NotCopyFree:
        print("%-22s %-28s NOT-COPY-FREE (outside the realized instrument)" % (name, pat.decode("latin-1")))
        return 0, 0
    nm = bad0 = bad1 = sp = spw = mbytes = 0
    ex = []
    for s in subs:
        want, g0, g1, a, b = P.check(s)
        if want is None or g0 is None and g1 is None and not isinstance(want, list):
            continue
        nm += 1
        mbytes += want[0][1] - want[0][0] + 1
        sp += a; spw += b
        if g0 != want:
            bad0 += 1
            if len(ex) < 3: ex.append(("moore", s, want, g0))
        if g1 != want:
            bad1 += 1
            if len(ex) < 3: ex.append(("writeonce", s, want, g1))
    f = P.finish(None)
    print("%-22s %-28s matched=%d mism_moore=%d mism_W=%d special/byte=%.3f W:%.3f tagstates=%d floor=%d selflooptags=%d"
          % (name, pat.decode("latin-1"), nm, bad0, bad1, sp / max(mbytes, 1), spw / max(mbytes, 1),
             f.DEAD - f.FLOOR, f.FLOOR, len(f.selfloop)))
    for e in ex:
        print("    %s %r pcre2=%s got=%s" % e)
    sys.stdout.flush()
    return bad0, bad1


def _al(a, b):
    raise TimeoutError()


def main():
    signal.signal(signal.SIGALRM, _al)
    mode = sys.argv[1]
    tb0 = tb1 = n = 0
    if mode == "cases":
        sys.path.insert(0, os.environ["SPIKE_DIR"])
        import cases
        maxlen = int(sys.argv[2]) if len(sys.argv) > 2 else 6
        for name, pat, flags, alpha in cases.CASES:
            alpha = alpha or alphabet_of(pat)
            b0, b1 = run_one(name, pat, flags, list(subjects(alpha, maxlen)))
            n += 1; tb0 += b0 > 0; tb1 += b1 > 0
    else:
        import csv
        sys.path.insert(0, os.environ["SPIKE_DIR"])
        import population as POP
        for r in csv.DictReader(open(sys.argv[2]), delimiter="\t"):
            pat = r["pattern_esc"].encode("latin-1").decode("unicode_escape").encode("latin-1")
            fl = r.get("flags", ""); utf8 = False
            try:
                signal.alarm(int(os.environ.get("ROWSECS", "300")))
                P0 = tdfa.TDFA(tdfa.TNFA(*tdfa.parse(pat, fl, utf8), anchored=True), tagged=False)
                subs, L = POP.exhaustive(POP.reps(P0, utf8))
                b0, b1 = run_one(r.get("name") or "row", pat, fl, subs)
                n += 1; tb0 += b0 > 0; tb1 += b1 > 0
            except Exception as e:
                print("%-22s %-28s SKIP %s" % ("row", pat.decode("latin-1"), type(e).__name__))
            finally:
                signal.alarm(0)
    print("# patterns %d  with mismatches: moore %d  write-once %d" % (n, tb0, tb1))


if __name__ == "__main__":
    main()

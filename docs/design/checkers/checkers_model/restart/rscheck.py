"""rscheck.py -- the bounded check of the restart theorem (lane rstheory, 2026-12-09; restart_theory.md section 5).

    RSBIN=<dir with pcrec, pcrec-harness, rsoracle> RSWORK=<scratch dir> python3 -I rscheck.py N PATTERN...

For each PATTERN and each of two builds (`dflt`: build/pcrec, the shipped seeded/constant machines; `lever`:
pcrec-harness --harness=product, the primed product), the forward machine is READ FROM THE EMITTED TABLES of pcrec's
own build (byte classes, transitions, the accept tables the loop reads, the seed column or the priming table and
start-index column, s0's cell), compiled `--engine=dfa -fno-scan-edge -fno-rev-end -fno-landmark-walk` so the table is
the machine at the fact's stage (no chain interiors deleted) and the forward scan is the one modelled. Every subject
over {a,b,c} of length 0..N, every search start f, is scanned plainly by the model; the model's END must equal
libpcre2 10.46's (rsoracle) on every (subject, f) or the artifact is EXCLUDED as a model gap (the faithfulness gate).

Then EVERY restart the rows can perform is applied, one per scan, at every block point q (state s0, nothing
recorded), to every landing L the row guarantees allow (theory D6/D7): G-landings L in [q, t(q)] (t(q) the first
TRUE match start >= q), of which CT-landings are L in [q, c(q)] (c(q) the first position whose word begins a match in
SOME past), plus L = "none" (the row's NOMATCH) where no true start is left; at the ENTRY (q = f, nothing scanned). Per
restart the written state (FRESH = the search initializer at L; STALE = s0 kept, the bare assignment) and the
observation of the accept at L (the loop's natural order; REPLAY of the top statement; WRONG = the end-of-subject
table re-read on a by-class loop, r201 B-7; SKIP at the entry, r201 D-2) are crossed. Each instance gets:
  actual   -- the model's end after the restart == the plain end (== libpcre2's);
  theorem  -- the theorem's prediction from ORACLE quantities only (section 2: FRESH: U[q] end, L-independent;
              STALE: the empty-past search of s[L:]; the observation lemma), which must equal `actual`;
  admit    -- the compile-time predicate (section 3) computed from the machine's tables plus the run-time move
              distance and the landing class; admit and not actual must be 0.
Composed runs (a row firing at EVERY block point, gated or not) are checked against libpcre2 too.
Prints one JSON line per (pattern, build).

REVISION 2 (r202): the loop FORM is classified by STATEMENT ORDER (RS-7: `accept-first` = scalar-plain, the accept probe
before the NEXT block; `block-first` = scalar-viewed; `by-class`), never by a token; a folded end table (a constant
`rx_forward_accepts` body, no `rx_forward_is_accepting[]`) is evaluated, not gapped (RS-8); every record carries a
MACHINE hash (tables, init cells, W, loop form) so the summary counts distinct machines beside artifacts (RS-10);
the PARKED skip (memchr / byte-class families: the state kept, every skipped byte self-loops at s0) is applied as its
own restart kind `park` (RS-1); ONE `admits()` serves the per-restart verdict and the composed gate (RS-12); the
composed table has a `ct0` row, the pre-K182 rule (FRESH on a no-move landing too), so it can exhibit K182 (RS-12).
Controls (RS-12): RSPLANT=<plant> plants a wrong machine fact after reading the tables (the faithfulness gate must
reject it); RSGATE=off (plants only) skips the gate so the oracle-only THEOREM verdict must disagree with the planted
machine's actual outcome (a THEOREM that shares the model's source would not)."""
import json, os, re, subprocess, sys
from collections import deque, Counter

BIN = os.environ["RSBIN"]; WORK = os.environ["RSWORK"]
ALPHA = "abc"
FLAGS = ["--features", "all", "--engine=dfa", "-fno-scan-edge", "-fno-rev-end", "-fno-landmark-walk"]
BUILDS = {"dflt": [os.path.join(BIN, "pcrec"), "-p", "rx"] + FLAGS,
          "lever": [os.path.join(BIN, "pcrec-harness"), "-p", "rx", "--harness=product"] + FLAGS}


def subjects(N):
    out = [""]; cur = [""]
    for _ in range(N):
        cur = [s + c for s in cur for c in ALPHA]; out += cur
    return out


def oracle(pat, subs, pastw):
    p = subprocess.run([os.path.join(BIN, "rsoracle"), pat, ALPHA, str(pastw)], input="\n".join(subs) + "\n",
                       capture_output=True, text=True, timeout=600)
    if p.returncode != 0: return None
    res = {}
    for s, line in zip(subs, p.stdout.splitlines()):
        u, a, c = line.split("\t")
        U = [None if x == "-" else tuple(int(y) for y in x.split(",")) for x in u.split()[1:]]
        res[s] = (U, a.split()[1] if len(a.split()) > 1 else "", c.split()[1] if len(c.split()) > 1 else "")
    return res


class Gap(Exception): pass


class Machine:
    """The forward machine as the emitted tables state it."""
    def __init__(self, t):
        self.t = t
        i0 = t.find("rx_forward_state forward_state = ")
        if i0 < 0: raise Gap("no forward scan")
        i1 = t.find("if (last_accept_position == (size_t)-1)", i0)
        loop = t[i0:i1]
        self.loop = loop
        for bad, why in (("accept_cell", "accept value kind (D164)"), ("forward_view_state", "view-state variable"),
                         ("forward_dist", "value kind"), ("goto ", "edge/goto form")):
            if bad in loop: raise Gap(why)
        self.fcls = self.arr("rx_forward_byte_class"); self.nxt = self.arr("rx_forward_next_state")
        self.acc = self.arr("rx_forward_is_accepting"); self.accc = self.arr("rx_forward_is_accepting_by_class")
        self.step_e = self.body("rx_forward_step"); self.dead_e = self.body("rx_forward_is_dead")
        self.acc_e = self.body("rx_forward_accepts"); self.accc_e = self.body("rx_forward_accepts_class")
        # rev 2 (RS-8): an end table FOLDED into the accessor's body (no array; the body reads no `accepting`) is read
        # from the body itself, as the step is; only a missing table the body DOES read is a gap
        self.folded = self.acc is None and self.acc_e is not None and "accepting" not in self.acc_e
        if self.fcls is None or self.nxt is None or (self.acc is None and not self.folded):
            raise Gap("tables unread")
        self.byclass = "rx_forward_is_accepting_by_class" in loop
        # rev 2 (RS-7): the loop form by STATEMENT ORDER: where the NEXT block (pf_open's guard) stands relative to the
        # loop's first accept probe.  No block: the probe's place relative to the step decides nothing, so the form is
        # taken from axis E's reading: a scalar loop whose FIRST statement is the probe is accept-first.
        body0 = loop[loop.find("for (;;) {"):]
        ib = body0.find("if (forward_state == ")
        ia = min([i for i in (body0.find("rx_forward_accepts("), body0.find("rx_forward_accepts_class(")) if i >= 0],
                 default=-1)
        if self.byclass: self.form = "by-class"
        elif ib >= 0 and (ia < 0 or ib < ia): self.form = "block-first"
        else: self.form = "accept-first"
        self.blockfirst = self.form != "accept-first"
        self.hasblock = ib >= 0
        self.NF = max(self.fcls) + 1
        m = re.match(r"rx_forward_state forward_state = (?:\w+ \? .*? : )?(\d+);", loop)
        if not m: raise Gap("init unread: " + loop[:120])
        self.s0 = int(m.group(1))
        self.pseed = self.arr("rx_forward_primed_seed_state"); self.seed = self.arr("rx_forward_seed_state")
        if self.pseed is not None:
            self.kind = "primed"
            m = re.search(r"forward_prime_position = \w+ > (\d+) \?", t); self.W = int(m.group(1))
            self.pcls = self.arr("rx_prime_fwd_class"); self.pnext = self.arr("rx_prime_fwd_next")
            self.NP = max(self.pcls) + 1
            m = re.search(r"rx_forward_primed_seed_state\[forward_prime_row \* (\d+) \+", t); self.PS = int(m.group(1))
        elif self.seed is not None:
            self.kind = "seeded"; self.W = 1
        else:
            self.kind = "constant"; self.W = 0
        self.DEAD = None
        for v in set(self.nxt):
            if self.dead(v): self.DEAD = v
        # compiled closures
        self._step = eval("lambda s, cl: " + self.step_e, {"transitions": self.nxt})
        self._acc = eval("lambda s: " + self.acc_e, {"accepting": self.acc})
        # the MACHINE identity (RS-10): what the theory reads, not the artifact's text
        import hashlib
        self.mhash = hashlib.sha1(repr((self.fcls, self.nxt, self.acc, self.accc, self.acc_e, self.accc_e, self.step_e,
                                        self.s0, self.kind, self.W, self.seed, self.pseed,
                                        getattr(self, "pcls", None), getattr(self, "pnext", None),
                                        self.form)).encode()).hexdigest()[:16]
        self._accc = eval("lambda s, cl: " + self.accc_e, {"accepting": self.accc}) if self.accc_e and self.accc else None

    def arr(self, name):
        m = re.search(r"static const (?:unsigned )?(?:char|short|int) %s\[(\d+)\] = \{(.*?)\};" % name, self.t, re.S)
        return None if not m else [int(x) for x in re.findall(r"-?\d+", m.group(2))]

    def body(self, fn):
        m = re.search(r"%s\([^)]*\)\s*\{\s*(?:\(void\)\s*\w+;\s*)*return (.*?);\s*\}" % fn, self.t, re.S)
        return None if not m else m.group(1)

    def dead(self, s): return eval(self.dead_e, {"s": s})
    def step(self, s, b): return self._step(s, self.fcls[b])
    def stepc(self, s, c): return self._step(s, c)
    def is_dead(self, s): return s == self.DEAD
    def acc_end(self, s): return (not self.is_dead(s)) and bool(self._acc(s))
    def acc_at(self, s, subj, p):
        """the accept the LOOP reads at p"""
        if self.is_dead(s): return False
        if p >= len(subj) or not self.byclass: return bool(self._acc(s))
        return bool(self._accc(s, self.fcls[ord(subj[p])]))
    def accepts_any(self, s):
        """s accepts in some view the loop can read: the end table, or (by-class loops) any class's entry"""
        if self.is_dead(s): return False
        return bool(self._acc(s)) or (self.byclass and any(self._accc(s, c) for c in range(self.NF)))

    def acc_cls(self, s, c):
        if self.is_dead(s): return False
        return bool(self._accc(s, c)) if self.byclass else bool(self._acc(s))

    def fresh(self, subj, L):
        if L == 0: return self.s0
        if self.kind == "constant": return self.s0
        c = self.fcls[ord(subj[L - 1])]
        if self.kind == "seeded": return self.seed[c]
        r = 0
        for p in range(max(0, L - self.W), L): r = self.pnext[r * self.NP + self.pcls[ord(subj[p])]]
        return self.pseed[r * self.PS + c]

    # ---- compile-time predicates (section 3) ----
    def configs(self):
        """reachable (state, ctx) configurations with NOTHING RECORDED before the position, from every entry the
        search can take (an over-approximation of the past, as fresh_fact.py's).  ctx: None = position 0;
        seeded: last class; primed: (row, last class)."""
        reps = {}
        for b in range(256):
            key = (self.fcls[b], self.pcls[b] if self.kind == "primed" else 0)
            reps.setdefault(key, b)
        self.reps = list(reps.values())
        starts = [(self.s0, None)]
        if self.kind == "seeded":
            for b in range(256): starts.append((self.seed[self.fcls[b]], self.fcls[b]))
        elif self.kind == "primed":
            rows = {0}; dq = deque([0])
            while dq:
                r = dq.popleft()
                for pc in range(self.NP):
                    r2 = self.pnext[r * self.NP + pc]
                    if r2 not in rows: rows.add(r2); dq.append(r2)
            for r0 in rows:
                for b in range(256):
                    r = self.pnext[r0 * self.NP + self.pcls[b]]
                    starts.append((self.pseed[r * self.PS + self.fcls[b]], (r, self.fcls[b])))
        elif self.kind == "constant":
            pass
        seen = set(); dq = deque()
        for c in starts:
            if not self.is_dead(c[0]) and c not in seen: seen.add(c); dq.append(c)
        while dq:
            s, ctx = dq.popleft()
            for b in self.reps:
                if self.acc_cls(s, self.fcls[b]): continue          # an accept recorded here: no block after it
                s2 = self.step(s, b)
                if self.is_dead(s2): continue
                if self.kind == "seeded": c2 = self.fcls[b]
                elif self.kind == "primed":
                    r = 0 if ctx is None else ctx[0]
                    c2 = (self.pnext[r * self.NP + self.pcls[b]], self.fcls[b])
                else: c2 = None
                cfg = (s2, c2)
                if cfg not in seen: seen.add(cfg); dq.append(cfg)
        return seen

    def cell(self, ctx):
        if ctx is None or self.kind == "constant": return self.s0
        if self.kind == "seeded": return self.seed[ctx]
        return self.pseed[ctx[0] * self.PS + ctx[1]]

    def predicates(self):
        cfgs = self.configs()
        s0cfg = [ctx for (s, ctx) in cfgs if s == self.s0]
        cells = set(self.cell(ctx) for ctx in s0cfg)
        # s0-fresh (the designed fact, restricted to nothing-recorded configurations)
        s0fresh = all(self.cell(ctx) == self.s0 for ctx in s0cfg)
        # EN: from every s0 configuration, the empty-past run (s0) and the true fresh run end the leftmost-first
        # match at the same place, over every continuation (product walk, theory D9)
        en = True
        allstates = set()
        for b0 in cells:
            if b0 == self.s0: continue
            seen = set(); dq = deque([(self.s0, b0, True)])
            seen.add((self.s0, b0, True))
            while dq and en:
                a, b, eq = dq.popleft()
                ae, be = self.acc_end(a), self.acc_end(b)
                eq_end = True if (ae and be) else (False if (ae or be) else eq)
                if not eq_end: en = False; break
                for c in range(self.NF):
                    al, be_ = self.acc_cls(a, c), self.acc_cls(b, c)
                    eq2 = True if (al and be_) else (False if (al or be_) else eq)
                    a2 = a if self.is_dead(a) else self.stepc(a, c)
                    b2 = b if self.is_dead(b) else self.stepc(b, c)
                    if self.is_dead(a2) and self.is_dead(b2):
                        if not eq2: en = False; break
                        continue
                    k = (a2, b2, eq2)
                    if k not in seen: seen.add(k); dq.append(k)
        # cells the reseed can write (every start-index cell / seed cell) and their accept bits
        if self.kind == "seeded": wcells = set(self.seed)
        elif self.kind == "primed": wcells = set(self.pseed)
        else: wcells = {self.s0}
        wcells.discard(self.DEAD)
        obsfree = not any(self._acc(x) for x in wcells) if not self.blockfirst else True
        endfree = not any(self._acc(x) for x in wcells)
        # the PARKED premise (RS-1; the emitter's: cand_from_escapes takes the bytes on which s0 does NOT stay, and
        # the skip is emitted only under !start_acc): s0 records no accept in any class view (a skipped position is
        # < n, so a class view on by-class loops, the one table on scalar ones); an UNBOUNDED miss (NOMATCH) needs
        # s0 to record none at the end of the subject as well (the `-bounded` forms clamp to n - 1 instead)
        park = not (any(self.acc_cls(self.s0, c) for c in range(self.NF)))
        park_end = park and not self.acc_end(self.s0)
        return dict(s0fresh=s0fresh, en=en, obsfree=obsfree, endfree=endfree, park=park, park_end=park_end,
                    ncfg=len(cfgs), ns0cfg=len(s0cfg))

    def park_landing(self, subj, q, bounded):
        """the parked skip's landing from a block point q: the first position whose byte LEAVES s0 (a candidate);
        bounded: none before n - 1 clamps to n - 1 (no move if q >= n - 1); unbounded: none before n is NOMATCH."""
        n = len(subj)
        lim = n - 1 if bounded else n
        for p in range(q, max(q, lim)):
            if self.step(self.s0, ord(subj[p])) != self.s0: return p
        if bounded: return max(q, n - 1) if n else q
        return None

    # ---- the scan ----
    def run(self, subj, Y, p, obs=True):
        n = len(subj); last = None
        if not obs:
            if p >= n or self.is_dead(Y): return None
            Y = self.step(Y, ord(subj[p])); p += 1
            if self.is_dead(Y): return None
        while True:
            if self.acc_at(Y, subj, p): last = p
            if p >= n: break
            Y = self.step(Y, ord(subj[p])); p += 1
            if self.is_dead(Y): break
        return last

    def traj(self, subj, f):
        """plain scan from f: states X[p], the block points (state s0, nothing recorded at block time)"""
        n = len(subj); Y = self.fresh(subj, f); p = f; X = {}; blocks = []; rec = False; last = None
        while True:
            X[p] = Y
            a = self.acc_at(Y, subj, p)
            # block time: the accept-first form checks the accept first; block-first and by-class run the block first
            # (rev 2, RS-7: by statement order)
            if Y == self.s0 and not rec and (self.blockfirst or not a): blocks.append(p)
            if a: rec = True; last = p
            if p >= n: break
            Y = self.step(Y, ord(subj[p])); p += 1
            if self.is_dead(Y): break
        return X, blocks, last


def end_of(m): return None if m is None else m[1]


# ---- controls (RS-12): planted wrong machine facts, applied AFTER the tables are read ----
def plant(M, name):
    """P3 (r202 check lens): a wrong s0 (the state s0 steps to on its first live class that leaves it).  Returns
    False if the plant cannot be applied to this machine (s0 leaves on no class)."""
    if name == "P3":
        for c in range(M.NF):
            s2 = M.stepc(M.s0, c)
            if not M.is_dead(s2) and s2 != M.s0: M.s0 = s2; return True
        return False
    raise ValueError("unknown plant " + name)


def admits(M, P, kind, q, L, om, dom):
    """ADMIT (restart_theory.md section 3.3, rev 2), the ONE copy (RS-12): the per-restart verdict and the composed
    gate both call it.  kind: fresh | stale | park | park-none | none (a NOMATCH landing) | entry; om: the observation
    (read | unread | extra-end-read | obs | skipacc); dom: the landing class has Dom (ct/d)."""
    if kind == "park":                                   # WALK by self-loop at s0 (row `parked`, Lemma D (e))
        adm = P["park"]
    elif kind == "park-none":                            # an unbounded parked miss: also no end-view accept at s0
        adm = P["park_end"]
    elif kind == "none":
        adm = P["en"] or dom
    elif kind == "stale":
        adm = M.kind == "constant"
    elif kind == "entry":
        return om == "obs" or not any(M.accepts_any(x) for x in ([M.s0] + (M.seed or []) + (M.pseed or [])) if x != M.DEAD)
    elif L == q:                                         # a no-move FRESH write
        adm = P["en"] or M.kind == "constant"
    else:
        adm = P["en"] or (dom and L - q >= M.W)
    if om == "unread" and not P["obsfree"]: adm = False
    if om == "extra-end-read" and not P["endfree"]: adm = False
    return adm


def check(pat, build, N, subs, orc_cache):
    out = dict(pattern=pat, build=build)
    art = os.path.join(WORK, "a_%d_%s.c" % (os.getpid(), build))
    try:
        p = subprocess.run(BUILDS[build] + ["-o", art, "--pattern", pat], capture_output=True, text=True, timeout=120)
    except subprocess.TimeoutExpired:
        out["status"] = "compile-timeout"; return out
    if p.returncode != 0:
        out["status"] = "no-dfa"; out["why"] = (p.stderr.strip().splitlines() or [""])[-1][:160]; return out
    t = open(art).read(); os.unlink(art)
    for h in (art[:-2] + ".h",):
        if os.path.exists(h): os.unlink(h)
    m = re.search(r'#define RX_ENGINE "(\w+)"', t)
    if not m or m.group(1) != "dfa": out["status"] = "no-dfa"; out["why"] = "engine " + (m.group(1) if m else "?"); return out
    try:
        M = Machine(t)
    except Gap as g:
        out["status"] = "no-scan" if str(g) == "no forward scan" else "gap"; out["why"] = str(g); return out
    pl = os.environ.get("RSPLANT")
    if pl:
        if not plant(M, pl): out["status"] = "plant-inapplicable"; return out
        out["plant"] = pl
    gate = os.environ.get("RSGATE", "on") != "off"
    if not gate and not pl: raise SystemExit("RSGATE=off is a plant control only")
    out.update(kind=M.kind, W=M.W, byclass=M.byclass, form=M.form, hasblock=M.hasblock, folded=M.folded, mhash=M.mhash,
               prefilter=(re.search(r'#define RX_DFA_PREFILTER "([^"]*)"', t) or [0, "?"])[1],
               start=(re.search(r'#define RX_DFA_START "([^"]*)"', t) or [0, "?"])[1],
               handoff=(re.search(r'#define RX_REQ_HANDOFF "([^"]*)"', t) or [0, "?"])[1])
    pastw = max(M.W, 1) + 1
    key = (pat, pastw)
    if key not in orc_cache: orc_cache[key] = oracle(pat, subs, pastw)
    O = orc_cache[key]
    if O is None: out["status"] = "oracle-err"; return out
    # the faithfulness gate
    bad = 0; badex = None
    for s in subs:
        U = O[s][0]
        for f in range(len(s) + 1):
            _, _, last = M.traj(s, f)
            if last != end_of(U[f]):
                bad += 1
                if badex is None: badex = (s, f, last, U[f])
    out["gate_bad"] = bad
    if bad and gate:
        out["status"] = "gap"; out["why"] = "model end != libpcre2 on %d (subject, from); e.g. %r" % (bad, badex); return out
    P = M.predicates(); out["pred"] = P
    eps = {s: end_of(O[s][0][0]) for s in subs}
    O_sub = lambda s, p: O[s[p:]][1]           # the empty-past search of a word v: its match starts
    cnt = Counter(); wit = {}
    def tally(k, ex):
        cnt[k] += 1
        if k not in wit: wit[k] = ex
    composed = Counter()
    # the observations each loop form allows at a landing (RS-7: by statement order)
    if M.form == "by-class": obsmodes = ("read", "extra-end-read")
    elif M.form == "block-first": obsmodes = ("read",)
    else: obsmodes = ("unread", "read")
    for s in subs:
        n = len(s); U, A, C = O[s]
        for f in range(n + 1):
            X, blocks, eplain = M.traj(s, f)
            # ---- in-scan restarts ----
            for q in blocks:
                tq = next((p for p in range(q, n + 1) if A[p] == "1"), None)
                cq = next((p for p in range(q, n + 1) if C[p] == "1"), None)
                Ae = O_sub(s, q)                                # the EMPTY-PAST world at q: its match starts
                eq_ = next((p for p in range(q, n + 1) if Ae[p - q] == "1"), None)
                dq = min([x for x in (tq, eq_) if x is not None], default=None)
                Lmax = n if tq is None else tq
                lands = list(range(q, Lmax + 1)) + ([None] if tq is None else [])
                for L in lands:
                    inside = lambda bound: bound is None or (L is not None and L <= bound)
                    lc = "ct" if inside(cq) else ("d" if inside(dq) else "g")
                    dom = lc != "g"                             # the row dominates every empty-past start (D7)
                    if L is None:
                        act = eplain is None
                        th = end_of(U[q]) == eplain            # Lemma G with L past every true start
                        record(tally, "none", lc, act, th, admits(M, P, "none", q, L, "read", dom), (s, f, q, L))
                        continue
                    for R in ("fresh", "stale"):
                        if L == q and R == "stale": continue  # the kept state: the plain scan itself
                        Y = M.fresh(s, L) if R == "fresh" else M.s0
                        for om in obsmodes:
                            obs = om != "unread"
                            e = M.run(s, Y, L, obs)
                            if om == "extra-end-read" and e is None and L < n and M.acc_end(Y): e = L
                            act = e == eplain
                            # THEOREM (oracle quantities only)
                            if R == "fresh": eo = end_of(U[q])
                            else: eo = None if eps[s[L:]] is None else L + eps[s[L:]]
                            if not obs and eo == L: eo = None                       # O1: an unread accept at L
                            if om == "extra-end-read" and eo is None and L < n and M.acc_end(Y): eo = L   # O2
                            th = eo == eplain
                            tag = "%s-%s-%s" % (R, "nomove" if L == q else "move", om)
                            record(tally, tag, lc, act, th, admits(M, P, R, q, L, om, dom), (s, f, q, L))
                # ---- the PARKED skip (RS-1): state kept (s0), landing = the first byte that leaves s0 ----
                for bounded in (True, False):
                    L = M.park_landing(s, q, bounded)
                    if L is None:                                # an unbounded miss: NOMATCH
                        act = eplain is None
                        # THEOREM: s0 kept to n reads the empty-past world of the rest (Lemma S0): q + e_eps(s[q:])
                        eo = None if eps[s[q:]] is None else q + eps[s[q:]]
                        # predicted sound iff that outcome is none (Lemma P: it IS e(f))
                        record(tally, "park-none", "p", act, eo is None,
                               admits(M, P, "park-none", q, L, "read", True), (s, f, q, L))
                        continue
                    if L == q: continue                          # no move: KEEP, the plain scan itself
                    for om in obsmodes:
                        if om == "extra-end-read": continue      # a parked row writes and reads nothing extra
                        obs = om != "unread"
                        e = M.run(s, M.s0, L, obs)
                        act = e == eplain
                        eo = None if eps[s[L:]] is None else L + eps[s[L:]]   # Lemma S0 at L (STALE's formula)
                        if not obs and eo == L: eo = None
                        th = eo == eplain
                        record(tally, "park-%s-%s" % ("bounded" if bounded else "unbounded", om), "p", act, th,
                               admits(M, P, "park", q, L, om, True), (s, f, q, L))
            # ---- the entry (nothing scanned): q = f, any G-landing L > f ----
            tq = next((p for p in range(f, n + 1) if A[p] == "1"), None)
            Lmax = n if tq is None else tq
            for L in range(f + 1, Lmax + 1):
                Y = M.fresh(s, L)
                for om in ("obs", "skipacc"):
                    e = M.run(s, Y, L, om == "obs")
                    act = e == eplain
                    eo = end_of(U[f])
                    th = (eo == eplain) and not (om == "skipacc" and eo == L)
                    record(tally, "entry-" + om, "g", act, th, admits(M, P, "entry", f, L, om, False), (s, f, f, L))
            # ---- composed rows: fire at EVERY block point ----
            for rowname in ("ct", "ct0", "d", "g"):
                for gated in (False, True):
                    e = composed_run(M, s, f, A, C, rowname, gated, P, O_sub)
                    composed[(rowname, gated, e == end_of(U[f]))] += 1
    out["status"] = "ok"
    out["counts"] = {"|".join(k): v for k, v in cnt.items()}
    out["wit"] = {"|".join(k): v for k, v in wit.items()}
    out["composed"] = {"%s|%s|%s" % k: v for k, v in composed.items()}
    return out


def record(tally, tag, lc, act, th, adm, ex):
    tally((tag, lc, "thm-ok" if th == act else "THM-MISS", ("admit" if adm else "reject") + "-" + ("sound" if act else "UNSOUND")), ex)


def composed_run(M, s, f, A, C, row, gated, P, O_sub):
    """a row firing at every block point: `ct` lands on c(q) (the ideal candidate test), `d` on Dom's bound, `g` on
    t(q) (only D6); K182's landing rule (no move: keep; move: FRESH), except `ct0`, the PRE-K182 rule (FRESH on a
    no-move landing too, so the table can exhibit K182); the accept at the landing observed.  gated: only where
    admits() (the one copy) admits, else the plain step."""
    n = len(s); Y = M.fresh(s, f); p = f; last = None
    while True:
        a = M.acc_at(Y, s, p)
        if Y == M.s0 and last is None and (M.blockfirst or not a):
            if row == "d":
                Ae = O_sub(s, p); L = next((x for x in range(p, n + 1) if A[x] == "1" or Ae[x - p] == "1"), None)
            else:
                src = A if row == "g" else C
                L = next((x for x in range(p, n + 1) if src[x] == "1"), None)
            write = L is not None and (L != p or row == "ct0")
            if L is None: kind = "none"
            elif write: kind = "fresh"
            else: kind = None                            # KEEP: nothing to gate
            ok = (not gated) or kind is None or admits(M, P, kind, p, L, "read", row != "g")
            if ok:
                if L is None: return None
                if write:
                    p = L; Y = M.fresh(s, L); a = M.acc_at(Y, s, p)
        if a: last = p
        if p >= n: break
        Y = M.step(Y, ord(s[p])); p += 1
        if M.is_dead(Y): break
    return last


def main():
    N = int(sys.argv[1]); subs = subjects(N); cache = {}
    for pat in sys.argv[2:]:
        for b in ("dflt", "lever"):
            try:
                r = check(pat, b, N, subs, cache)
            except Exception as ex:  # a crash is a finding, reported, never swallowed silently
                r = dict(pattern=pat, build=b, status="crash", why=repr(ex)[:300])
            print(json.dumps(r), flush=True)


if __name__ == "__main__":
    main()

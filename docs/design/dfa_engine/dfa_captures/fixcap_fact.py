#!/usr/bin/env python3
"""[ENG-TDFA] lane fixcap: a MODEL of the per-group fixed-offset fact (fixcap_design.md section 2), run over
the captures-only population, and its ORACLE check against libpcre2. Study code, never product: the product
fact is a C walk over pcrec's own tree (build unit 1); this model reads the capspike parser's AST
(studies/dfacap_spike/tdfa.py, read-only) after width-neutral text normalisations, and a hand table for the
rows that parser cannot read (fixcap_hand.tsv). Nothing timed.

THE FACT, per group g (fixcap_design.md section 2.1):
  dead      every occurrence of g sits under a zero-count repeat (D75's elision, the same walk's zero member)
  fixed     g has exactly ONE live occurrence; every node between the root and that occurrence is a
            concatenation, a group, or a repeat with lo >= 1 (so g is SET on every accepting path; a repeat's
            last iteration is the one that sets it); and each endpoint is at a fixed byte offset from the match
            start S (every path from the root to it consumes the same bytes) or from the match end E (every
            path from it to the end does)
  variable  anything else, with the FIRST reason met: unset-path (an alternation or an optional repeat between
            root and g), lookaround (g inside an assertion), repeated (g occurs more than once), width
            (an endpoint is neither S- nor E-fixed)
A pattern is ADMITTED iff every group is dead or fixed.

Byte widths: a class is width 1 in the byte encoding; in utf8 a class is fixed only when every member has the
same UTF-8 length, and a caseless class holding k/K/s/S is variable in utf8 (PCRE2's caseless match of k
admits U+212A, of s U+017F: 3 and 2 bytes).

Usage:
  fixcap_fact.py census CENSUS.tsv [HAND.tsv]   -> per-row TSV on stdout, summary on stderr (the captures-only
                                                   rows; FIXCAP_SELECT=capvm: every row the VM takes for a capture;
                                                   FIXCAP_SELECT=any: every row, for fixcap_pred.py's population)
  fixcap_fact.py residual FACT.tsv [EVAL.tsv|-] [LABEL] -> R3-R5 layer table over the walked rows
  fixcap_fact.py summary FACT.tsv [EVAL.tsv]    -> counts, and the cross-tab against eval_census_out.tsv
  fixcap_fact.py oracle FACT.tsv [HAND.tsv]     -> libpcre2 check of every admitted row (mismatches must be 0)
  PROTO_SAB=shift fixcap_fact.py oracle ...      -> control: every derived start shifted by one (must go red)
"""
import csv, itertools, os, random, re, sys
sys.path.insert(0, os.environ["SPIKE_DIR"])
import tdfa

csv.field_size_limit(1 << 24)
FOLDWIDE = {ord("k"), ord("K"), ord("s"), ord("S")}


def dec(s):
    return s.encode("latin-1").decode("unicode_escape").encode("latin-1")


# ---- width-neutral text normalisations (the fact reads widths and structure only; the oracle reads the
# original pattern). Each one preserves group numbering and every byte width.
NORMS = [
    (re.compile(rb"(?<!\\)([*+?}])\+"), rb"\1"),           # possessive -> greedy: same widths, same groups
    (re.compile(rb"\(\?>"), rb"(?:"),                        # atomic -> plain group: same widths
    (re.compile(rb"\\G"), rb""),                             # \G: zero width
]


def normalise(pat):
    for rx, rep in NORMS:
        pat = rx.sub(rep, pat)
    return pat


class MParser(tdfa.Parser):
    """the spike parser with multiline anchors read as zero-width (widths only), and a lookaround of any body
    read as a zero-width ('look', body) node whose groups the fact marks `lookaround`."""
    def group(self):
        p, i = self.p, self.i
        for op in (b"(?=", b"(?!", b"(?<=", b"(?<!"):
            if p.startswith(op, i):
                save = dict(self.f)
                self.i = i + len(op)
                body = self.alt()
                if self.peek() != 0x29:
                    raise tdfa.Unsupported("missing )")
                self.i += 1
                self.f = save
                return ("look", body)
        return super().group()

    def atom(self):
        c = self.p[self.i]
        if c in (0x5e, 0x24) and self.f["m"]:
            self.i += 1
            return ("bos",) if c == 0x5e else ("eosnl",)
        return super().atom()


def parse(pat, fl, utf8):
    pr = MParser(normalise(pat), fl, utf8)
    try:
        ast = pr.parse()
    except (ValueError, IndexError) as e:
        raise tdfa.Unsupported("spike parser: %s" % e)
    return pr.resolve(ast), pr.ncap


ZW = ("bos", "eos", "eosnl", "wb", "nwb", "la", "lb", "empty", "look")


def width(a, utf8, caseless_utf):
    """fixed byte width of node a, or None."""
    k = a[0]
    if k == "set":
        if utf8 and caseless_utf and (a[1] & FOLDWIDE):
            return None
        return 1
    if k in ZW:
        return 0
    if k == "cat":
        t = 0
        for x in a[1]:
            w = width(x, utf8, caseless_utf)
            if w is None:
                return None
            t += w
        return t
    if k == "alt":
        ws = {width(x, utf8, caseless_utf) for x in a[1]}
        return ws.pop() if len(ws) == 1 else None
    if k == "cap":
        return width(a[2], utf8, caseless_utf)
    if k == "rep":
        if a[3] == 0:
            return 0
        w = width(a[1], utf8, caseless_utf)
        if w == 0:
            return 0
        if w is None or a[3] is None or a[2] != a[3]:
            return None
        return w * a[2]
    raise ValueError("node %r" % (k,))


def group_facts(ast, ncap, utf8, caseless_utf):
    """per group 1..ncap: ('dead',) | ('fixed', (base, k), (base, k)) | ('variable', reason)."""
    occ = {}    # g -> list of (live, must, reason, pre, post, w)
    W = lambda x: width(x, utf8, caseless_utf)

    def walk(a, pre, post, live, must, why):
        k = a[0]
        if k == "cap":
            w = W(a[2])
            occ.setdefault(a[1], []).append((live, must, why, pre, post, w))
            walk(a[2], pre, post, live, must, why)
        elif k == "cat":
            ws = [W(x) for x in a[1]]
            for i, x in enumerate(a[1]):
                p = pre
                for w in ws[:i]:
                    p = None if (p is None or w is None) else p + w
                q = post
                for w in ws[i + 1:]:
                    q = None if (q is None or w is None) else q + w
                walk(x, p, q, live, must, why)
        elif k == "alt":
            for x in a[1]:
                walk(x, pre, post, live, False, why or "unset-path")
        elif k == "rep":
            lo, hi, w = a[2], a[3], W(a[1])
            if hi == 0:
                walk(a[1], None, None, False, False, why)
                return
            # the last iteration: starts after (count - 1) copies, ends where the repeat ends
            if w == 0:
                p = pre
            elif w is not None and hi is not None and lo == hi:
                p = None if pre is None else pre + (lo - 1) * w
            else:
                p = None
            m = must and lo >= 1
            walk(a[1], p, post, live, m, why if m else (why or "unset-path"))
        elif k == "look":
            walk(a[1], None, None, live, False, why or "lookaround")
        # other leaves carry no group

    walk(ast, 0, 0, True, True, None)
    out = []
    for g in range(1, ncap + 1):
        lv = [o for o in occ.get(g, []) if o[0]]
        if not lv:
            out.append(("dead",)); continue
        if len(lv) > 1:
            out.append(("variable", "repeated")); continue
        live, must, why, pre, post, w = lv[0]
        if not must:
            out.append(("variable", why or "unset-path")); continue
        st = ("S", pre) if pre is not None else (("E", post + w) if (post is not None and w is not None) else None)
        en = (("S", pre + w) if (pre is not None and w is not None) else None) or (("E", post) if post is not None else None)
        if st is None or en is None:
            out.append(("variable", "width")); continue
        out.append(("fixed", st, en))
    return out


def maxwidth(a, utf8):
    """greatest byte width of node a, or None when unbounded."""
    k = a[0]
    if k == "set":
        return 4 if utf8 else 1
    if k in ZW:
        return 0
    if k == "cat":
        t = 0
        for x in a[1]:
            w = maxwidth(x, utf8)
            if w is None:
                return None
            t += w
        return t
    if k == "alt":
        ws = [maxwidth(x, utf8) for x in a[1]]
        return None if None in ws else max(ws)
    if k == "cap":
        return maxwidth(a[2], utf8)
    if k == "rep":
        if a[3] == 0:
            return 0
        w = maxwidth(a[1], utf8)
        if w == 0:
            return 0
        if w is None or a[3] is None:
            return None
        return w * a[3]
    raise ValueError(k)


def anchors(ast, ncap, utf8, caseless_utf):
    """R2's general shape, counted (not designed): every group boundary as a list of (anchor, k) options, where an
    anchor is S, E, or a CUT (a position the match crosses at no fixed offset from S or E: the end of a
    variable-width node, the start of one, or a repeat's last-iteration start). Per group: (must, reason,
    start_options, end_options, body_width). Groups never set (`dead`) are omitted."""
    W = lambda x: width(x, utf8, caseless_utf)
    occ = {}
    ids = itertools.count()

    def walk(a, L, R, must, why):
        k = a[0]
        if k == "cap":
            occ.setdefault(a[1], []).append((must, why, L, R, W(a[2])))
            walk(a[2], L, R, must, why)
        elif k == "cat":
            n = len(a[1]); ls = [None] * n; rs = [None] * n
            cur = L
            for i, x in enumerate(a[1]):
                ls[i] = cur; w = W(x)
                cur = (cur[0], cur[1] + w) if w is not None else ("c%de" % next(ids), 0)
            cur = R
            for i in range(n - 1, -1, -1):
                x = a[1][i]; rs[i] = cur; w = W(x)
                cur = (cur[0], cur[1] + w) if w is not None else ("c%ds" % next(ids), 0)
            for i, x in enumerate(a[1]):
                walk(x, ls[i], rs[i], must, why)
        elif k == "alt":
            for x in a[1]:
                walk(x, L, R, False, why or "unset-path")
        elif k == "rep":
            lo, hi, w = a[2], a[3], W(a[1])
            if hi == 0:
                return
            if w == 0:
                li = L
            elif w is not None and hi is not None and lo == hi:
                li = (L[0], L[1] + (lo - 1) * w)
            else:
                li = ("c%dl" % next(ids), 0)
            m = must and lo >= 1
            walk(a[1], li, R, m, why if m else (why or "unset-path"))
        elif k == "look":
            walk(a[1], ("c%dk" % next(ids), 0), ("c%dk" % next(ids), 0), False, why or "lookaround")

    walk(ast, ("S", 0), ("E", 0), True, None)
    out = {}
    for g in range(1, ncap + 1):
        o = occ.get(g, [])
        if not o:
            continue
        if len(o) > 1:
            out[g] = (False, "repeated", [], [], None); continue
        must, why, L, R, w = o[0]
        st = [L] + ([(R[0], R[1] + w)] if w is not None else [])
        en = [R] + ([(L[0], L[1] + w)] if w is not None else [])
        out[g] = (must, why if not must else None, st, en, w)
    return out


BREF = re.compile(rb"\\(?:[1-9]|g\{?-?\d|k[<{']|g[<{'])|\(\?P=")


def residual(path, evalpath, label):
    """R3/R4/R5: the layer-by-layer residual over the walked rows of a fact TSV (census mode's output)."""
    rows = [r for r in csv.DictReader(open(path), delimiter="\t", quoting=csv.QUOTE_NONE) if r["how"] == "walk"]
    ev = {r["pattern_esc"]: r["cls"] for r in csv.DictReader(open(evalpath), delimiter="\t", quoting=csv.QUOTE_NONE)} if evalpath else None
    for subset, pick in (("walked rows", lambda r: True),
                         ("walked rows inside tdfaeval's 739 measured", lambda r: ev is not None and
                          ev.get(r["pattern_esc"]) in ("allfixed", "zeroreg", "ops"))):
        if subset.endswith("measured") and ev is None:
            continue
        rs = [r for r in rows if pick(r)]
        P = {"l1": 0, "mixed": 0, "none": 0}
        G = {"l1": 0, "mixed_res": 0, "mixed_unres": 0, "none_unres": 0}
        l3_res = l3_unres_g = l3_unres_p = cuts_needed = lit_rel = 0
        why3 = {}
        win = {"fixed": 0, "bounded": 0, "unbounded": 0}
        bref_g = 0
        for r in rs:
            pat = dec(r["pattern_esc"]); fl = r["flags"]; utf8 = r["enc"] in ("utf8", "utf-8") or "u" in fl
            ast, n = parse(pat, fl, utf8)
            A = anchors(ast, n, utf8, "i" in fl)
            se = lambda opts: any(c in ("S", "E") for c, _ in opts)
            unres = [g for g, (m, why, st, en, w) in A.items() if not (m and se(st) and se(en))]
            if not unres:
                P["l1"] += 1; G["l1"] += len(A); continue
            resn = len(A) - len(unres)
            if resn:
                P["mixed"] += 1; G["mixed_res"] += resn; G["mixed_unres"] += len(unres)
            else:
                P["none"] += 1; G["none_unres"] += len(unres)
            if BREF.search(pat):
                bref_g += len(unres)
            # layer 3: a must-set, single-occurrence group whose every boundary has SOME anchor is resolvable once
            # its cuts are tracked; count the cuts a greedy cover needs (an ESTIMATE of tracked positions)
            need = []
            still = 0
            for g in unres:
                m, why, st, en, w = A[g]
                if not m:
                    still += 1; why3[why] = why3.get(why, 0) + 1; continue
                l3_res += 1
                for opts in (st, en):
                    if not se(opts):
                        need.append({c for c, _ in opts})
                        if any(c not in ("S", "E") and k > 0 for c, k in opts[:1]):
                            lit_rel += 1
            if still:
                l3_unres_p += 1; l3_unres_g += still
            chosen = set()
            for s in sorted(need, key=len):
                if not (s & chosen):
                    chosen.add(sorted(s)[0])
            cuts_needed += len(chosen)
            # R4 window class (ESTIMATE): the width class of the top-level items covering every unresolved group
            items = ast[1] if ast[0] == "cat" else [ast]
            def has(x, gs):
                if x[0] == "cap":
                    return x[1] in gs or has(x[2], gs)
                if x[0] in ("cat", "alt"):
                    return any(has(y, gs) for y in x[1])
                if x[0] in ("rep", "look"):
                    return has(x[1], gs)
                return False
            idx = [i for i, x in enumerate(items) if has(x, set(unres))]
            span = ("cat", items[idx[0]:idx[-1] + 1]) if idx else ("empty",)
            mw = maxwidth(span, utf8); fw = W_ = width(span, utf8, "i" in fl)
            win["fixed" if fw is not None else ("bounded" if mw is not None else "unbounded")] += 1
        print("== %s: %s, rows %d" % (label, subset, len(rs)))
        print("  layer 1 (every group fixed from S or E; stage 1's DFA route): patterns %d, groups %d  [exact]" %
              (P["l1"], G["l1"]))
        print("  layer 2 (some groups fixed from S or E): mixed patterns %d (resolved groups %d, unresolved %d); "
              "patterns with no group resolved %d (groups %d)  [exact]" %
              (P["mixed"], G["mixed_res"], G["mixed_unres"], P["none"], G["none_unres"]))
        print("  layer 3 (plus cut / group-boundary anchors, counted only): of %d unresolved groups, %d become "
              "anchor-resolvable; %d groups in %d patterns still need a finish (%s)  [exact under this model]" %
              (G["mixed_unres"] + G["none_unres"], l3_res, l3_unres_g, l3_unres_p,
               ", ".join("%s %d" % kv for kv in sorted(why3.items()))))
        print("  layer 3 tracked positions a finish would carry for the anchor-resolvable boundaries: %d  "
              "[ESTIMATE: greedy cover of cuts]; boundaries fixed relative to fixed text after a cut (k > 0): %d" %
              (cuts_needed, lit_rel))
        print("  R4 window class of patterns with unresolved groups (top-level items covering them): %s  [ESTIMATE]" %
              ", ".join("%s %d" % kv for kv in win.items()))
        print("  R5 unresolved groups in patterns that carry a backreference spelling (grep): %d" % bref_g)


def render(f):
    if f[0] == "fixed":
        e = lambda t: "%s%s%d" % (t[0], "+" if t[0] == "S" else "-", t[1])
        return "%s..%s" % (e(f[1]), e(f[2]))
    return f[0] if f[0] == "dead" else "var:" + f[1]


def parse_render(s):
    out = []
    for x in s.split(","):
        if x == "dead":
            out.append(("dead",))
        elif x.startswith("var:"):
            out.append(("variable", x[4:]))
        else:
            a, b = x.split("..")
            t = lambda y: (y[0], int(y[2:]))
            out.append(("fixed", t(a), t(b)))
    return out


def load_hand(path):
    h = {}
    if path and os.path.exists(path):
        for r in csv.DictReader((l for l in open(path) if not l.startswith("#")), delimiter="\t", quoting=csv.QUOTE_NONE):
            h[r["pattern_esc"]] = r
    return h


def census(path, handpath):
    rows = [r for r in csv.DictReader(open(path), delimiter="\t", quoting=csv.QUOTE_NONE)
            if r.get("engine") == "vm" and r.get("why", "").startswith("capture group")
            and (r.get("engine_nc") == "dfa" or os.environ.get("FIXCAP_SELECT") == "capvm")
            or os.environ.get("FIXCAP_SELECT") == "any"]
    hand = load_hand(handpath)
    cols = "verdict reason groups how origin enc flags ncaps pattern_esc".split()
    print("\t".join(cols))
    from collections import Counter
    cnt = Counter()
    for r in rows:
        pat = dec(r["pattern_esc"]); fl = r["flags"]; utf8 = r["enc"] in ("utf8", "utf-8") or "u" in fl
        ncap = int(r["ncaps"]) - 1
        try:
            ast, n = parse(pat, fl, utf8)
            if n != ncap:
                raise tdfa.Unsupported("group count %d != %d" % (n, ncap))
            fs = group_facts(ast, ncap, utf8, "i" in fl)
            how = "walk"
        except (tdfa.Unsupported, RecursionError) as e:
            h = hand.get(r["pattern_esc"])
            if h is None:
                o = dict(verdict="unread", reason=str(e), groups="", how="-", origin=r["src"], enc=r["enc"], flags=fl,
                         ncaps=r["ncaps"], pattern_esc=r["pattern_esc"])
                cnt[("unread", "")] += 1
                print("\t".join(o[c] for c in cols)); continue
            fs = parse_render(h["groups"]); how = "hand"
        adm = all(f[0] in ("dead", "fixed") for f in fs)
        reason = "" if adm else next(f[1] for f in fs if f[0] == "variable")
        v = "admit" if adm else "decline"
        cnt[(v, reason)] += 1; cnt[("how", how)] += 1
        o = dict(verdict=v, reason=reason, groups=",".join(render(f) for f in fs), how=how, origin=r["src"], enc=r["enc"],
                 flags=fl, ncaps=r["ncaps"], pattern_esc=r["pattern_esc"])
        print("\t".join(o[c] for c in cols))
    print("rows %d" % len(rows), file=sys.stderr)
    for k, v in sorted(cnt.items()):
        print("  %-8s %-14s %d" % (k[0], k[1], v), file=sys.stderr)


# ---- oracle -------------------------------------------------------------------------------------------
sys.path.insert(0, os.path.join(os.environ["SPIKE_DIR"]))
import oracle  # noqa: E402  (libpcre2 via the repo's ctypes binding)

MB = ["é", "中", "\U00010000", "K", "ſ"]


def sample(a, rnd, depth=0):
    """a random string the node can match (bytes); assertions produce nothing."""
    k = a[0]
    if k == "set":
        s = sorted(a[1]) or [0x61]
        return bytes([rnd.choice(s)])
    if k in ZW:
        return b""
    if k == "cat":
        return b"".join(sample(x, rnd, depth) for x in a[1])
    if k == "alt":
        return sample(rnd.choice(a[1]), rnd, depth)
    if k == "cap":
        return sample(a[2], rnd, depth)
    if k == "rep":
        lo, hi = a[2], a[3]
        top = lo + 3 if hi is None else min(hi, lo + 3)
        n = rnd.randint(lo, max(lo, top)) if depth < 6 else lo
        return b"".join(sample(a[1], rnd, depth + 1) for _ in range(n))
    return b""


def subjects(pat, fl, utf8, rnd):
    try:
        ast, _ = parse(pat, fl, utf8)
    except Exception:
        ast = None
    alpha = sorted(set(pat) | {0x0a, 0x20, 0x30, 0x41, 0x61, 0x62, 0x5f, 0x2d})
    if utf8:
        alpha = [bytes([c]) for c in alpha if c < 0x80] + [m.encode() for m in MB]
    else:
        alpha = [bytes([c]) for c in alpha] + [b"\xe9", b"\xff"]
    out = set()
    for n in range(0, 4):
        for t in itertools.product(alpha[:12], repeat=n):
            out.add(b"".join(t))
            if len(out) > 1500:
                break
    for _ in range(600):
        out.add(b"".join(rnd.choice(alpha) for _ in range(rnd.randint(0, 14))))
    if ast is not None:
        for _ in range(600):
            m = sample(ast, rnd)
            if utf8:
                try:
                    m.decode()
                except UnicodeDecodeError:
                    continue
            ctx = lambda: b"".join(rnd.choice(alpha) for _ in range(rnd.randint(0, 3)))
            out.add(m); out.add(ctx() + m + ctx())
    if utf8:
        out = {s for s in out if _valid(s)}
    return sorted(out)


def _valid(s):
    try:
        s.decode("utf-8"); return True
    except UnicodeDecodeError:
        return False


def derive(f, S, E):
    if f[0] == "dead":
        return None
    v = lambda t: S + t[1] if t[0] == "S" else E - t[1]
    sh = 1 if os.environ.get("PROTO_SAB") == "shift" else 0
    return (v(f[1]) + sh, v(f[2]))


def oracle_check(path, handpath=None):
    rows = [r for r in csv.DictReader(open(path), delimiter="\t", quoting=csv.QUOTE_NONE) if r["verdict"] == "admit"]
    hand = load_hand(handpath)
    rnd = random.Random(12)
    tot_pat = tot_sub = tot_match = bad_pat = bad = 0
    nomatch = []
    for r in rows:
        pat = dec(r["pattern_esc"]); fl = r["flags"]; utf8 = r["enc"] in ("utf8", "utf-8") or "u" in fl
        ncap = int(r["ncaps"]) - 1
        fs = parse_render(r["groups"])
        try:
            P = oracle.Pcre2(pat, fl, utf8, ncap)
        except Exception as e:
            print("PCRE2-REFUSED\t%s\t%s" % (r["pattern_esc"], e)); continue
        tot_pat += 1; nb = 0; pm = 0
        wit = [bytes.fromhex(x) for x in hand.get(r["pattern_esc"], {}).get("witness_hex", "").split("|") if x]
        for s in wit + subjects(pat, fl, utf8, rnd):
            tot_sub += 1
            pos = 0
            for _ in range(4):           # the first few successive matches (find-all from each end)
                if pos > len(s):
                    break
                try:
                    m = P.rx.search(s, pos)
                except Exception:
                    break
                if m is None:
                    break
                span, groups = m
                g = list(groups) + [None] * (ncap - len(groups))
                S, E = span
                tot_match += 1; pm += 1
                for i, f in enumerate(fs):
                    want = g[i]
                    want = None if (want is None or want[0] < 0) else tuple(want)
                    if derive(f, S, E) != want:
                        nb += 1
                        if nb <= 2:
                            print("MISMATCH\t%s\tsubj=%r\tspan=%r\tg%d got %r want %r" %
                                  (r["pattern_esc"], s, span, i + 1, derive(f, S, E), want))
                        break
                pos = E if E > S else E + 1
        if nb:
            bad_pat += 1; bad += nb
        if not pm:
            nomatch.append(r["pattern_esc"])
    print("oracle: libpcre2 %s; admitted patterns %d checked %d, subjects %d, matches %d, mismatching matches %d "
          "on %d patterns; patterns with no match on any subject (unwitnessed) %d" %
          (oracle.pcre2_version(), len(rows), tot_pat, tot_sub, tot_match, bad, bad_pat, len(nomatch)))
    for p in nomatch:
        print("NOMATCH\t%s" % p)


def summary(path, evalpath):
    """counts by verdict/reason/source/encoding, and the cross-tab against tdfaeval's machine-level class."""
    from collections import Counter
    rows = list(csv.DictReader(open(path), delimiter="\t", quoting=csv.QUOTE_NONE))
    ev = {r["pattern_esc"]: r["cls"] for r in csv.DictReader(open(evalpath), delimiter="\t", quoting=csv.QUOTE_NONE)} if evalpath else {}
    print("captures-only rows %d" % len(rows))
    for name, key in (("verdict/reason", lambda r: (r["verdict"], r["reason"])),
                      ("verdict/how (walk = the model over the spike AST; hand = fixcap_hand.tsv)", lambda r: (r["verdict"], r["how"])),
                      ("verdict/origin", lambda r: (r["verdict"], "bench" if r["origin"].startswith("bench") else r["origin"])),
                      ("verdict/encoding", lambda r: (r["verdict"], r["enc"] or "byte"))):
        print("# " + name)
        for k, v in sorted(Counter(key(r) for r in rows).items()):
            print("  %-8s %-14s %d" % (k[0], k[1], v))
    part = sum(1 for r in rows if r["verdict"] == "decline" and ("S+" in r["groups"] or "E-" in r["groups"]))
    print("# declined rows with at least one fixed group (the VM consumer's captures-only reach): %d" % part)
    if ev:
        print("# cross-tab against tdfaeval's eval_census_out.tsv cls (machine-level reading)")
        for k, v in sorted(Counter((r["verdict"], ev.get(r["pattern_esc"], "absent")) for r in rows).items()):
            print("  %-8s %-10s %d" % (k[0], k[1], v))


if __name__ == "__main__":
    if sys.argv[1] == "residual":
        residual(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 and sys.argv[3] != "-" else None,
                 sys.argv[4] if len(sys.argv) > 4 else "population")
    elif sys.argv[1] == "summary":
        summary(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    elif sys.argv[1] == "census":
        census(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    elif sys.argv[1] == "oracle":
        oracle_check(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)

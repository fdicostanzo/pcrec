#!/usr/bin/env python3
"""gen_g2n.py -- G2-N's seeded pattern/subject generator and oracles.

Written by a D27-blinded author from docs/design/memfn/neon_v_d27_extract.md
and the caller spec (cli.md, match_api.md, tuning.md, limits.md) alone.

    python3 -I gen_g2n.py --seed S --patterns N --out DIR
    python3 -I gen_g2n.py --seed S --first I --count K --out DIR

Writes, per pattern id PID (5 digits):
    DIR/PID/pat.txt     line 1 the pattern (ASCII regex text), line 2 the
                        pcrec flags (window width), line 3 the family,
                        line 4 "scalar" or "noscalar"
    DIR/PID/cases.txt   one subject per line: "S idx startpos hex" (the
                        driver reads this; hex "-" = the empty subject)
    DIR/PID/expect.txt  per subject the python `re` answer:
                        "E idx s0=<answer> sp=<answer> all=<answer>"
    DIR/PID/scalar.txt  same shape from the plain scalar byte loop, for
                        every pattern that is a fixed sequence of byte
                        sets (no alternation, no variable repeat)
and DIR/manifest.txt (one PID per line, sorted).

Answer format: "-" for no match, else the capture pairs "a,b" joined by
":" (unset group "-1,-1"); find-all: "<count>" then each match's pairs
after "/". Every answer is a deterministic function of (seed, N).

The re/scalar cross-check is done HERE: a pattern whose two oracles
disagree on any subject stops the generator (exit 3) -- an oracle bug is
never a pass.
"""
import argparse
import os
import random
import re
import sys

# ---------------------------------------------------------------------------
# Byte sets.  Every set is an explicit frozenset of byte values, defined by
# this file; the regex text is rendered FROM the set (or, for the named
# classes, the set is this file's reading of PCRE2/python byte semantics:
# \w=[A-Za-z0-9_], \d=[0-9], \s=[\t\n\v\f\r ], .=all but \n).
ALL = frozenset(range(256))
W_SET = frozenset(b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_")
D_SET = frozenset(b"0123456789")
S_SET = frozenset(b"\t\n\x0b\x0c\r ")
DOT_SET = ALL - {0x0A}


def render_class(st, negate_ok=True, rng=None):
    """Render a byte set as a regex atom matching exactly that set."""
    st = frozenset(st)
    if len(st) == 0:
        raise ValueError("empty set")
    comp = ALL - st
    use_neg = negate_ok and len(comp) > 0 and len(comp) < len(st) and \
        (rng is None or rng.random() < 0.8)
    body_set = comp if use_neg else st
    if len(st) == 1 and not use_neg:
        return esc_byte(next(iter(st)))
    ranges = []
    for b in sorted(body_set):
        if ranges and ranges[-1][1] == b - 1:
            ranges[-1][1] = b
        else:
            ranges.append([b, b])
    parts = []
    for a, b in ranges:
        if a == b:
            parts.append(r"\x%02x" % a)
        elif b == a + 1:
            parts.append(r"\x%02x\x%02x" % (a, b))
        else:
            parts.append(r"\x%02x-\x%02x" % (a, b))
    return "[" + ("^" if use_neg else "") + "".join(parts) + "]"


def esc_byte(b):
    c = chr(b)
    if c.isalnum() and b < 128:
        return c
    return r"\x%02x" % b


def rand_set(rng):
    """A byte set from a palette aimed at 'a stretch of one byte set'."""
    k = rng.randrange(14)
    if k == 0:
        return ("hex", frozenset(b"0123456789abcdef"), r"[0-9a-f]")
    if k == 1:
        return ("lower", frozenset(range(0x61, 0x7B)), r"[a-z]")
    if k == 2:
        return ("w", W_SET, r"\w")
    if k == 3:
        return ("d", D_SET, r"\d")
    if k == 4:
        return ("dot", DOT_SET, r".")
    if k == 5:
        return ("s", S_SET, r"\s")
    if k == 6:  # negated single byte
        b = rng.choice([0x0A, 0x2C, 0x22, 0x00, 0xFF, 0x78, 0x80])
        st = ALL - {b}
        return ("neg1", st, r"[^\x%02x]" % b)
    if k == 7:  # one contiguous range, anywhere incl. high bytes
        a = rng.randrange(256)
        w = rng.choice([1, 2, 3, 4, 8, 16, 26, 64, 100, 200])
        b = min(255, a + w - 1)
        st = frozenset(range(a, b + 1))
        return ("range", st, render_class(st, rng=rng))
    if k == 8:  # scattered random bytes
        n = rng.choice([2, 3, 4, 5, 7, 10, 17, 33, 60, 128, 200, 250])
        st = frozenset(rng.sample(range(256), n))
        return ("scatter", st, render_class(st, rng=rng))
    if k == 9:  # two bytes one bit apart (a caseless-letter shape)
        b = rng.randrange(256)
        bit = 1 << rng.randrange(8)
        st = frozenset({b, b ^ bit})
        return ("pair1bit", st, render_class(st, rng=rng))
    if k == 10:  # two bytes several bits apart
        a = rng.randrange(256)
        b = a ^ rng.choice([0x03, 0x11, 0x81, 0xFF, 0x5A])
        st = frozenset({a, b})
        return ("pair", st, render_class(st, rng=rng))
    if k == 11:  # three bytes
        st = frozenset(rng.sample(range(256), 3))
        return ("three", st, render_class(st, rng=rng))
    if k == 12:  # union of letters and digits and punctuation
        st = frozenset(b"0123456789") | frozenset(b"ABCDEF") | frozenset(b"-_.")
        return ("mix", st, render_class(st, rng=rng))
    # big complement sets with NUL and high bytes
    excl = set(rng.sample(range(256), rng.choice([1, 2, 5, 20])))
    st = ALL - excl
    return ("bigneg", st, render_class(st, rng=rng))


# ---------------------------------------------------------------------------
# Pattern structure: a list of elements.  ("lit", bytes) ; ("cls", set, text, k)
# ; ("alt", [seq, seq, ...]) where every seq is a list of lit/cls elements ;
# ("var", set, text, lo, hi)  hi None = unbounded.
def seq_text(seq):
    out = []
    for e in seq:
        if e[0] == "lit":
            out.append("".join(esc_byte(b) for b in e[1]))
        elif e[0] == "cls":
            _, st, txt, k = e
            out.append(txt if k == 1 else "%s{%d}" % (txt, k))
        elif e[0] == "var":
            _, st, txt, lo, hi = e
            if hi is None:
                out.append("%s{%d,}" % (txt, lo))
            else:
                out.append("%s{%d,%d}" % (txt, lo, hi))
        elif e[0] == "alt":
            out.append("(?:" + "|".join(seq_text(s) for s in e[1]) + ")")
        elif e[0] == "grp":
            out.append("(" + seq_text(e[1]) + ")")
    return "".join(out)


def positions(seq):
    """The per-position byte sets of a FIXED sequence (lit/cls/grp only), or
    None when the sequence is not a fixed list of sets."""
    pos = []
    for e in seq:
        if e[0] == "lit":
            pos.extend(frozenset({b}) for b in e[1])
        elif e[0] == "cls":
            pos.extend([e[1]] * e[3])
        elif e[0] == "grp":
            p = positions(e[1])
            if p is None:
                return None
            pos.extend(p)
        else:
            return None
    return pos


def sample_match(seq, rng):
    out = bytearray()
    for e in seq:
        if e[0] == "lit":
            out += e[1]
        elif e[0] == "cls":
            lst = sorted(e[1])
            for _ in range(e[3]):
                out.append(rng.choice(lst))
        elif e[0] == "var":
            lst = sorted(e[1])
            hi = e[4] if e[4] is not None else e[3] + 40
            for _ in range(rng.randint(e[3], hi)):
                out.append(rng.choice(lst))
        elif e[0] == "alt":
            out += sample_match(rng.choice(e[1]), rng)
        elif e[0] == "grp":
            out += sample_match(e[1], rng)
    return bytes(out)


def min_width(seq):
    w = 0
    for e in seq:
        if e[0] == "lit":
            w += len(e[1])
        elif e[0] == "cls":
            w += e[3]
        elif e[0] == "var":
            w += e[3]
        elif e[0] == "alt":
            w += min(min_width(s) for s in e[1])
        elif e[0] == "grp":
            w += min_width(e[1])
    return w


def rand_lit(rng, lo=1, hi=3, alphabet=b"xyzQ@#=:;<>~"):
    n = rng.randint(lo, hi)
    return bytes(rng.choice(alphabet) for _ in range(n))


def stretch_len(rng):
    """Run lengths: dense near the 16-byte step and its multiples, plus
    short, odd and long ones."""
    r = rng.random()
    if r < 0.45:
        return rng.choice([14, 15, 16, 17, 18, 20, 23, 24, 25, 31, 32, 33])
    if r < 0.7:
        return rng.randint(1, 40)
    if r < 0.9:
        return rng.choice([40, 47, 48, 49, 63, 64, 65, 80, 96, 127, 128, 129])
    return rng.choice([200, 255, 256, 257, 500, 999, 1000, 1001, 1500])


def make_pattern(rng):
    """Returns (family, seq, flags)."""
    fam = rng.choices(
        ["run", "lit-run", "run-lit", "lit-run-lit", "two-runs", "three-runs",
         "alt-fixed", "grp-run", "var-run", "caseless"],
        weights=[34, 8, 8, 8, 12, 6, 8, 6, 6, 4])[0]
    _, st, txt = rand_set(rng)

    def cls(k=None):
        _, s2, t2 = rand_set(rng)
        return ("cls", s2, t2, k if k is not None else stretch_len(rng))

    if fam == "run":
        seq = [("cls", st, txt, stretch_len(rng))]
    elif fam == "lit-run":
        seq = [("lit", rand_lit(rng)), ("cls", st, txt, stretch_len(rng))]
    elif fam == "run-lit":
        seq = [("cls", st, txt, stretch_len(rng)), ("lit", rand_lit(rng))]
    elif fam == "lit-run-lit":
        seq = [("lit", rand_lit(rng)), ("cls", st, txt, stretch_len(rng)),
               ("lit", rand_lit(rng))]
    elif fam == "two-runs":
        seq = [("cls", st, txt, stretch_len(rng)), cls()]
    elif fam == "three-runs":
        seq = [cls(rng.randint(1, 20)), ("cls", st, txt, stretch_len(rng)),
               cls(rng.randint(1, 20))]
    elif fam == "alt-fixed":
        k = stretch_len(rng)
        same = rng.random() < 0.7
        seqs = [[("cls", st, txt, k)]]
        for _ in range(rng.randint(1, 2)):
            seqs.append([cls(k if same else rng.randint(1, k + 5))])
        seq = [("alt", seqs)]
        if rng.random() < 0.5:
            seq = [("lit", rand_lit(rng, 1, 2))] + seq
    elif fam == "grp-run":
        seq = [("grp", [("cls", st, txt, stretch_len(rng))])]
        if rng.random() < 0.5:
            seq = [("lit", rand_lit(rng, 1, 2))] + seq + [("grp", [cls(rng.randint(1, 4))])]
    elif fam == "var-run":
        lo = stretch_len(rng)
        hi = rng.choice([None, lo, lo + rng.randint(1, 20)])
        seq = [("var", st, txt, lo, hi)]
        if rng.random() < 0.5:
            seq = [("lit", rand_lit(rng, 1, 2))] + seq
    else:  # caseless: a letter set, (?i) in the pattern text
        letters = rng.choice([b"abcdef", b"abcdefghijklmnopqrstuvwxyz", b"qwerty", b"xyz"])
        st0 = frozenset(letters)
        txt0 = "[" + letters.decode() + "]"
        stf = st0 | frozenset(bytes(letters).upper())
        seq = [("cls", stf, txt0, stretch_len(rng))]
        if rng.random() < 0.5:
            seq = [("lit", rand_lit(rng, 1, 2, b"@#=:;<>~"))] + seq
        fam = "caseless"

    text = seq_text(seq)
    if fam == "caseless":
        text = "(?i)" + text
    w = min_width(seq)
    flags = []
    r = rng.random()
    if r < 0.25:
        pass  # default width
    elif r < 0.35:
        flags.append("--window-search-width=%d" % max(1, w - 1))
    elif r < 0.60:
        flags.append("--window-search-width=%d" % min(4095, max(1, w)))
    elif r < 0.95:
        flags.append("--window-search-width=%d" % min(4095, w + rng.randint(1, 200)))
    else:
        flags.append("--window-search-width=4095")
    return fam, seq, text, flags


# ---------------------------------------------------------------------------
# Subjects.
def outside(st, rng, avoid_nl=False):
    comp = sorted(ALL - st)
    if not comp:
        return None
    return rng.choice(comp)


def bg_byte(pos, rng):
    """A background byte that cannot be position 0 of a match, else any."""
    b = outside(pos[0], rng) if pos else None
    if b is None:
        b = rng.randrange(256)
    return b


def make_subjects(seq, rng, budget):
    w = min_width(seq)
    pos = positions(seq)
    first = pos[0] if pos else None
    lengths = {0, 1, 2, 3, 7, 8, 15, 16, 17, 31, 32, 33, 47, 48, 49, 63, 64, 65,
               95, 96, 97, 127, 128, 129, 255, 256, 257}
    for d in (-1, 0, 1, 15, 16, 17, 31, 32, 33):
        if w + d >= 0:
            lengths.add(w + d)
    lengths.add(2 * w)
    lengths.add(2 * w + 1)
    lengths.add(3 * w + 5)
    for _ in range(6):
        lengths.add(rng.randint(0, 400))
    if rng.random() < 0.3:
        lengths.add(rng.randint(1000, 3000))
    lengths = sorted(l for l in lengths if l <= 4200)

    subs = []

    def bg(L):
        if first is not None:
            return bytes(bg_byte(pos, rng) for _ in range(L))
        return bytes(rng.randrange(256) for _ in range(L))

    def dense(L):
        out = bytearray()
        while len(out) < L:
            m = sample_match(seq, rng)
            out += m if m else bytes([rng.randrange(256)])
        return bytes(out[:L])

    for L in lengths:
        subs.append(dense(L))                                  # dense hits
        subs.append(bytes(rng.randrange(256) for _ in range(L)))  # random
        subs.append(bg(L))                                     # empty of starts
        # one planted match at a random offset
        m = sample_match(seq, rng)
        if len(m) <= L:
            o = rng.randint(0, L - len(m))
            b = bytearray(bg(L))
            b[o:o + len(m)] = m
            subs.append(bytes(b))
        # sparse: two or three planted matches
        if L >= 3 * max(1, w):
            b = bytearray(bg(L))
            for _ in range(rng.randint(2, 3)):
                m = sample_match(seq, rng)
                if len(m) <= L:
                    o = rng.randint(0, L - len(m))
                    b[o:o + len(m)] = m
            subs.append(bytes(b))

    # match at EVERY offset of one sweep length, and a near miss at every
    # in-window position, where the pattern is a fixed list of sets.  The
    # sweeps are kept whole up to half the budget; the rest is sampled.
    rest = subs
    subs = []
    sweepL = w + rng.choice([17, 33, 40, 48])
    m = sample_match(seq, rng)
    if len(m) <= sweepL:
        for o in range(0, sweepL - len(m) + 1):
            b = bytearray(bg(sweepL))
            b[o:o + len(m)] = m
            subs.append(bytes(b))
    if pos is not None and w > 0:
        m = sample_match(seq, rng)
        for j in range(len(m)):
            nb = outside(pos[j], rng)
            if nb is None:
                continue
            mm = bytearray(m)
            mm[j] = nb
            pad = rng.randint(0, 20)
            subs.append(bg(pad) + bytes(mm) + bg(rng.randint(0, 20)))
            subs.append(bytes(mm))     # near miss flush against both ends

    half = budget // 2
    if len(subs) > half:
        keep = sorted(rng.sample(range(len(subs)), half))
        subs = [subs[i] for i in keep]
    room = budget - len(subs)
    if len(rest) > room:
        keep = sorted(rng.sample(range(len(rest)), room))
        rest = [rest[i] for i in keep]
    return rest + subs


# ---------------------------------------------------------------------------
# Oracles.
def fmt_m(m, ng):
    if m is None:
        return "-"
    return ":".join("%d,%d" % m.span(g) for g in range(ng + 1))


def re_answers(rx, s, sp):
    ng = rx.groups
    a0 = fmt_m(rx.search(s), ng)
    asp = fmt_m(rx.search(s, sp), ng) if sp <= len(s) else "-"
    ms = list(rx.finditer(s))
    aall = "%d" % len(ms) + "".join("/" + fmt_m(m, ng) for m in ms)
    return a0, asp, aall


def scalar_answers(pos, ngroups_spans, s, sp):
    """The plain scalar byte loop: leftmost start i >= from with every
    s[i+j] in pos[j]; find-all restarts at the match end (fixed width > 0).
    Group spans are derived from the fixed offsets of each group."""
    n, w = len(s), len(pos)

    def at(i):
        for j in range(w):
            if s[i + j] not in pos[j]:
                return False
        return True

    def find(frm):
        i = frm
        while i + w <= n:
            if at(i):
                return i
            i += 1
        return None

    def fmt(i):
        if i is None:
            return "-"
        pairs = ["%d,%d" % (i, i + w)]
        for (a, b) in ngroups_spans:
            pairs.append("%d,%d" % (i + a, i + b))
        return ":".join(pairs)

    a0 = fmt(find(0))
    asp = fmt(find(sp)) if sp <= n else "-"
    allm = []
    p = 0
    while True:
        i = find(p)
        if i is None:
            break
        allm.append(fmt(i))
        p = i + w
    return a0, asp, "%d" % len(allm) + "".join("/" + x for x in allm)


def group_offsets(seq):
    """Relative (start,end) of each capture group in a fixed seq, or None."""
    out = []
    off = 0
    for e in seq:
        if e[0] == "grp":
            p = positions(e[1])
            if p is None:
                return None
            out.append((off, off + len(p)))
            off += len(p)
        else:
            p = positions([e])
            if p is None:
                return None
            off += len(p)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--patterns", type=int, default=None,
                    help="generate patterns 0..N-1 and a manifest")
    ap.add_argument("--first", type=int, default=0,
                    help="with --count: generate patterns FIRST..FIRST+COUNT-1 only")
    ap.add_argument("--count", type=int, default=None)
    ap.add_argument("--subjects", type=int, default=240,
                    help="subjects per pattern (a sample when more are made)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    manifest = []
    if a.count is not None:
        rng_ids = range(a.first, a.first + a.count)
    elif a.patterns is not None:
        rng_ids = range(a.patterns)
    else:
        ap.error("--patterns or --count is required")
    for i in rng_ids:
        rng = random.Random("g2n:%d:%d" % (a.seed, i))
        fam, seq, text, flags = make_pattern(rng)
        flags_re = re.IGNORECASE if text.startswith("(?i)") else 0
        rx = re.compile(text.encode("ascii"), flags_re)
        pos = positions(seq)
        gofs = group_offsets(seq) if pos is not None else None
        scalar_ok = pos is not None and gofs is not None and len(pos) > 0 \
            and len(gofs) == rx.groups
        subs = make_subjects(seq, rng, a.subjects)
        pid = "%05d" % i
        d = os.path.join(a.out, pid)
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "pat.txt"), "w") as f:
            f.write(text + "\n" + " ".join(flags) + "\n" + fam + "\n" +
                    ("scalar" if scalar_ok else "noscalar") + "\n")
        cf = open(os.path.join(d, "cases.txt"), "w")
        ef = open(os.path.join(d, "expect.txt"), "w")
        sf = open(os.path.join(d, "scalar.txt"), "w") if scalar_ok else None
        for k, s in enumerate(subs):
            sp = rng.randint(0, len(s) + 1) if len(s) else rng.randint(0, 1)
            cf.write("S %d %d %s\n" % (k, sp, s.hex() if s else "-"))
            ra = re_answers(rx, s, sp)
            ef.write("E %d s0=%s sp=%s all=%s\n" % (k, *ra))
            if sf:
                sa = scalar_answers(pos, gofs, s, sp)
                sf.write("E %d s0=%s sp=%s all=%s\n" % (k, *sa))
                if sa != ra:
                    sys.stderr.write("gen_g2n: ORACLE DISAGREEMENT pid=%s pattern=%r "
                                     "subject=%s re=%r scalar=%r\n"
                                     % (pid, text, s.hex(), ra, sa))
                    sys.exit(3)
        cf.close()
        ef.close()
        if sf:
            sf.close()
        manifest.append(pid)
    if a.count is not None:
        return
    with open(os.path.join(a.out, "manifest.txt"), "w") as f:
        f.write("\n".join(manifest) + "\n")


if __name__ == "__main__":
    main()

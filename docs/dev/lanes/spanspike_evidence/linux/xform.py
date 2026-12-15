#!/usr/bin/env python3
"""spanspike: rewrite the FORWARD skip/stay sites of one pcrec-emitted C file into one arm.

usage: xform.py ARM IN.c OUT.c [--report]

Sites recognised (forward only; reverse stay loops are left as emitted):
  F1 find loop   `while (CUR[ + 1] < END && !TAB[subject[CUR]]) CUR++;`  (start scans: C1/C2)
  F2 stay loop   `while ((CUR < END) && (TAB[subject[CUR]])) {` CUR++; `}`  (M2.1 DFA self-loop skip)
  F3 span loop   `while ((CUR + 1 <= LIM) && ((BMP[(subject[CUR + 0]) >> 3] >> ...) & 1)) {` CUR += 1; `}`  (VM class run)
  F4 label state a hybrid-prefilter label state whose own targets row stays on >= 2 classes and whose
                 pre-step code is empty, an unconditional accept, or the `$` end check with '\\n' not in STAY.
                 Today it has NO skip; the arms insert one.
Every site becomes `CUR = ss_K(subject, CUR, E);`: ss_K returns the first q in [CUR, E) with subject[q]
not in STAY (or E). ARM picks ss_K's body:
  T   the emitted file untouched (today)          Tt  the table form through ss_K (census base)
  Tb  the same byte-table loop through ss_K, timed (separates a bitmap->byte-table form change from a skip)
  D   the skip removed (F1/F2 deleted; F3/F4 as T: they have no skip to deny)
  N   negative-class compare: != chain when |EXIT| <= 4, else one range compare when STAY or EXIT is one
      byte range, else the table (marked partial)
  M   memchr of EXIT, |EXIT| = 1; |EXIT| 2-3: chunked bounded composition of memchr (CH bytes per chunk)
  W   8-byte SWAR: haszero per exit byte (|EXIT| <= 3) or the sign bit (EXIT = [0x80,0xff]); else WT
  WT  8-way unrolled table test, one branch per 8 bytes
  WM  SWAR over the first 64 bytes, then memchr (|EXIT| <= 3); else as W
  RK  step K bytes with the table, then the best skip (M, else W, else WT)   e.g. R8, R16, R32
With SS_CENSUS defined, ss_K records (result - CUR) per call (the run or gap length).
"""
import re, sys

H8 = "0x8080808080808080ULL"
L8 = "0x0101010101010101ULL"
CH = 256


def parse_tables(src):
    tabs = {}
    for m in re.finditer(r"static const unsigned char (\w+)\[(256|32)\] = \{([^}]*)\};", src):
        vals = [int(v, 0) for v in re.findall(r"0x[0-9a-fA-F]+|\d+", m.group(3))]
        name, n = m.group(1), int(m.group(2))
        if n == 32:
            tabs.setdefault(name, []).append(("bmp", [(vals[b >> 3] >> (b & 7)) & 1 for b in range(256)]))
        else:
            tabs.setdefault(name, []).append(("tab", vals))
    return tabs


def table_at(src, tabs, name, pos):
    """the 256 membership of the LAST definition of NAME before pos (function-local statics repeat)."""
    best = None
    for m in re.finditer(r"static const unsigned char %s\[(256|32)\] = \{([^}]*)\};" % re.escape(name), src):
        if m.start() > pos:
            break
        vals = [int(v, 0) for v in re.findall(r"0x[0-9a-fA-F]+|\d+", m.group(2))]
        if m.group(1) == "32":
            best = [(vals[b >> 3] >> (b & 7)) & 1 for b in range(256)]
        else:
            best = vals
    if best is None:
        raise SystemExit("xform: no table %s before offset %d" % (name, pos))
    return best


def ranges(members):
    out, b = [], 0
    while b < 256:
        if members[b]:
            a = b
            while b < 256 and members[b]:
                b += 1
            out.append((a, b - 1))
        else:
            b += 1
    return out


def body(arm, k, stay):
    exit_ = [b for b in range(256) if not stay[b]]
    sr, er = ranges(stay), ranges([1 - x for x in stay])
    tab = "static const unsigned char st[256] = {%s};" % ",".join(str(x) for x in stay)
    form = arm
    L = []
    def table_loop():
        L.append("while (p < e && st[s[p]]) p++;")
    def memchr_form():
        if len(exit_) == 1:
            L.append("{ const unsigned char *q = memchr(s + p, %d, e - p); return q ? (size_t)(q - s) : e; }" % exit_[0])
        else:
            L.append("while (p < e) { size_t lim = e - p > %d ? %d : e - p; const unsigned char *b = 0, *q;" % (CH, CH))
            for c in exit_:
                L.append("  if ((q = memchr(s + p, %d, lim))) { lim = (size_t)(q - (s + p)); b = q; }" % c)
            L.append("  if (b) return (size_t)(b - s); p += lim; }")
            L.append("return e;")
    def swar_ok():
        return len(exit_) <= 3 or er == [(0x80, 0xff)]
    def swar_form():
        L.append("while (p + 8 <= e) { uint64_t x, m; memcpy(&x, s + p, 8);")
        if er == [(0x80, 0xff)] and len(exit_) > 3:
            L.append("  m = x & %s;" % H8)
        else:
            terms = []
            for c in exit_:
                terms.append("(((x ^ (%s * %d)) - %s) & ~(x ^ (%s * %d)) & %s)" % (L8, c, L8, L8, c, H8))
            L.append("  m = " + " | ".join(terms) + ";")
        L.append("  if (m) return p + (size_t)(__builtin_ctzll(m) >> 3); p += 8; }")
        table_loop()
    def wt_form():
        L.append("while (p + 8 <= e && (st[s[p]] & st[s[p+1]] & st[s[p+2]] & st[s[p+3]] & st[s[p+4]] & st[s[p+5]] & st[s[p+6]] & st[s[p+7]])) p += 8;")
        table_loop()
    if arm in ("Tt", "Tb", "D", "T"):
        table_loop(); form = "table"
    elif arm == "N":
        if len(exit_) <= 4:
            L.append("while (p < e && " + " && ".join("s[p] != %d" % c for c in exit_) + ") p++;")
            form = "neq%d" % len(exit_)
        elif len(sr) == 1:
            a, b = sr[0]
            L.append("while (p < e && (unsigned)(s[p] - %d) <= %du) p++;" % (a, b - a)); form = "stay-range"
        elif len(er) == 1:
            a, b = er[0]
            L.append("while (p < e && (unsigned)(s[p] - %d) > %du) p++;" % (a, b - a)); form = "exit-range"
        else:
            table_loop(); form = "table(N n/a)"
    elif arm == "M":
        if len(exit_) <= 3:
            memchr_form(); form = "memchr%d" % len(exit_)
        else:
            table_loop(); form = "table(M n/a)"
    elif arm == "W":
        if swar_ok():
            swar_form(); form = "swar-sign" if len(exit_) > 3 else "swar-eq%d" % len(exit_)
        else:
            wt_form(); form = "wt(W n/a)"
    elif arm == "WT":
        wt_form(); form = "wt"
    elif arm == "WM":
        # the crossover's composite: SWAR over the first 64 bytes (short runs, no per-run mispredict on
        # non-periodic text), then memchr for the rest of a long run; = W where memchr does not apply
        if len(exit_) <= 3:
            L.append("{ size_t lim = e - p > 64 ? p + 64 : e; while (p + 8 <= lim) { uint64_t x, m; memcpy(&x, s + p, 8);")
            terms = ["(((x ^ (%s * %d)) - %s) & ~(x ^ (%s * %d)) & %s)" % (L8, c, L8, L8, c, H8) for c in exit_]
            L.append("  m = " + " | ".join(terms) + ";")
            L.append("  if (m) return p + (size_t)(__builtin_ctzll(m) >> 3); p += 8; } }")
            memchr_form(); form = "swar64+memchr%d" % len(exit_)
        elif swar_ok():
            swar_form(); form = "swar-sign"
        else:
            wt_form(); form = "wt(WM n/a)"
    elif re.fullmatch(r"R\d+", arm):
        K = int(arm[1:])
        L.append("{ size_t lim = e - p > %d ? p + %d : e; while (p < lim && st[s[p]]) p++; if (p < lim || p == e) goto done; }" % (K, K))
        if len(exit_) <= 3:
            memchr_form(); form = "step%d+memchr%d" % (K, len(exit_))
        elif swar_ok():
            swar_form(); form = "step%d+swar" % K
        else:
            wt_form(); form = "step%d+wt" % K
    else:
        raise SystemExit("xform: unknown arm " + arm)
    fn = ["static inline __attribute__((always_inline)) size_t ss_%d(const unsigned char *s, size_t p0, size_t e)" % k,
          "{", "    " + tab, "    size_t p = p0; (void)st;",
          "    if (p >= e) { SS_REC(%d, p0, p0); return p0; }" % k]
    # every return goes through the census hook
    inner = []
    for line in L:
        line = re.sub(r"return ([^;]+);", r"{ size_t r_ = (\1); SS_REC(%d, p0, r_); return r_; }" % k, line)
        inner.append("    " + line)
    fn += inner
    fn += ["    goto done;", "done:", "    SS_REC(%d, p0, p); return p;" % k, "}"]
    return "\n".join(fn), form, len(exit_)


PRELUDE = r"""
/* ---- spanspike arm prelude (xform.py) ---- */
#include <stdint.h>
#include <string.h>
#ifdef SS_CENSUS
void ss_census_rec(int site, size_t len);
#define SS_REC(k, a, b) ss_census_rec((k), (size_t)(b) - (size_t)(a))
#else
#define SS_REC(k, a, b) ((void)0)
#endif
"""

RE_F1 = re.compile(r"^(?P<ind>[ \t]*)while \((?P<cur>\w+)(?P<p1> \+ 1)? < (?P<end>\w+) && !(?P<tab>\w+)\[subject\[(?P=cur)\]\]\) (?P=cur)\+\+;$", re.M)
RE_F2 = re.compile(r"^(?P<ind>[ \t]*)while \(\((?P<cur>\w+) < (?P<end>\w+)\) && \((?P<tab>rx_forward_stay\d+|rx_anchored_stay\d+)\[subject\[(?P=cur)\]\]\)\) \{\n[ \t]*(?P=cur)\+\+;\n[ \t]*\}$", re.M)
RE_F3 = re.compile(r"^(?P<ind>[ \t]*)while \(\((?P<cur>\w+) \+ 1 <= (?P<end>\w+)\) && \(\((?P<tab>\w+)\[\(subject\[(?P=cur) \+ 0\]\) >> 3\] >> \(\(subject\[(?P=cur) \+ 0\]\) & 7\)\) & 1\)\) \{\n[ \t]*(?P=cur) \+= 1;\n[ \t]*\}$", re.M)
RE_LBL = re.compile(r"^(?P<ind>[ \t]*)rx_s(?P<n>\d+): __attribute__\(\(unused\)\);\n(?P<pre>(?:(?![ \t]*rx_s\d+:).*\n)*?)(?P<step>[ \t]*goto \*rx_targets_(?P=n)\[rx_byte_class\[subject\[scan_position\+\+\]\]\];)$", re.M)
END_CHECK = "if (scan_position == subject_length || (scan_position + 1 == subject_length && subject[scan_position] == '\\n')) {"


def transform(arm, src):
    sites, out, fns, k = [], src, [], 0
    edits = []  # (start, end, replacement)
    for kind, rx in (("F1", RE_F1), ("F2", RE_F2), ("F3", RE_F3)):
        for m in rx.finditer(src):
            if kind == "F1":
                mem = table_at(src, None, m.group("tab"), m.start())
                stay = [1 - x for x in mem]
                e = "(%s > 0 ? %s - 1 : 0)" % (m.group("end"), m.group("end")) if m.group("p1") else m.group("end")
            else:
                stay = table_at(src, None, m.group("tab"), m.start())
                e = m.group("end")
            k += 1
            fn, form, nexit = body(arm, k, stay)
            fns.append(fn)
            sites.append((k, kind, m.group("tab"), form, nexit, src[:m.start()].count("\n") + 1))
            if arm == "T":
                continue
            if arm == "D" and kind in ("F1", "F2"):
                rep = m.group("ind") + "/* spanspike D: skip removed */;"
            elif arm == "D":
                continue
            else:
                rep = "%s%s = ss_%d(subject, %s, %s);" % (m.group("ind"), m.group("cur"), k, m.group("cur"), e)
            edits.append((m.start(), m.end(), rep))
    # F4: hybrid label states
    pf = src.find("static int rx_prefilter(")
    if pf >= 0:
        pf_end = src.find("\n}\n", pf)
        bc = table_at(src, None, "rx_byte_class", src.find("rx_byte_class[256]", pf))
        for m in RE_LBL.finditer(src, pf, pf_end):
            n = m.group("n")
            t = re.search(r"rx_targets_%s\[\d+\] = \{([^}]*)\};" % n, src[pf:pf_end])
            if not t:
                continue
            tg = [x.strip() for x in t.group(1).split(",")]
            selfcls = [i for i, x in enumerate(tg) if x == "&&rx_s%s" % n]
            if len(selfcls) < 2:
                continue
            stay = [1 if bc[b] in selfcls else 0 for b in range(256)]
            pre = m.group("pre").strip()
            ok = (pre == "" or pre == "last_accept_position = scan_position;" or
                  (pre.startswith(END_CHECK) and not stay[10]))
            if not ok:
                sites.append((0, "F4-declined", "rx_s" + n, "pre-step code not admitted", 0, 0))
                continue
            k += 1
            fn, form, nexit = body(arm, k, stay)
            fns.append(fn)
            sites.append((k, "F4", "rx_s" + n, form, nexit, src[:m.start()].count("\n") + 1))
            if arm in ("T", "D"):
                continue
            ins_at = m.start("pre")
            edits.append((ins_at, ins_at, "%s        scan_position = ss_%d(subject, scan_position, subject_length);\n" % (m.group("ind"), k)))
    for a, b, rep in sorted(edits, reverse=True):
        out = out[:a] + rep + out[b:]
    if arm != "T":
        # the prelude and the site functions go after the artifact's own #include of its header
        hdr = re.search(r'^#include "[^"]+\.h"\n', out, re.M)
        at = hdr.end() if hdr else 0
        out = out[:at] + PRELUDE + "\n".join(fns) + "\n/* ---- end spanspike prelude ---- */\n" + out[at:]
    return out, sites


def main():
    a = sys.argv[1:]
    if len(a) < 3:
        raise SystemExit(__doc__)
    arm, inp, outp = a[0], a[1], a[2]
    src = open(inp).read()
    out, sites = transform(arm, src)
    open(outp, "w").write(out)
    if "--report" in a:
        for s in sites:
            print("site\t%d\t%s\t%s\t%s\t|EXIT|=%d\tline %d" % s)


if __name__ == "__main__":
    main()

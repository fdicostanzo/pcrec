#!/usr/bin/env python3
"""[ENG-TDFA] lane fixcap, ruling R6/R7: the PREDICATE-SHAPED evaluation population, reported SEPARATELY from the
captures-only corpus population (never pooled). Study code; reads its sources, edits nothing.

Sources (read-only):
  JSONL  docs/dev/lanes/predfind1_evidence/lockstep.py: the E-JSONL rows as regex (`row(k, V)`, k = 1..8; rows 7-8
         were added by that lane). A row is a whole line, so each is anchored `^...$`. The rows carry NO capture
         group: THIS LANE ADDED one field capture per row, around the row's value V (`"svc"...:...("(?:auth|billing)")`).
         Families: J1 one row; J1C the same row with the optional whitespace removed (compact JSON, added by
         this lane, to show the key-literal anchor); JA the k-fold conjunction as stacked lookaheads (`^(?=row1$)...(?=row_{k-1}$)row_k$`)
         with the field captured in the consuming row only; JB the same with every row's field captured (groups
         inside lookaheads).
  BLOW   docs/dev/pred/graph_form_findings.md section 6.2 (predblow1 `growth.out` CAPTURES rows):
         `(a|b)*(a)(a|b){n}`, `(a{0,n})(a{0,n})`, `((\\w+)\\s){n}`.
  F2/F4  docs/dev/pred/graph_form_findings.md section 6.2 / docs/dev/lanes/predgraph2_report.md: F2
         `/[ab]*/ & /([ab]*)(a[ab]*){k}/` (tags on the right), F4 `/([ab]*)(a[ab]*){k}/ & /[ab]*b/` (tags on the
         left), each `&` spelled with a lookahead (`(?=(?:B)\\z)`, the findings' own one-line PCRE spelling).

Usage:
  fixcap_pred.py rows                 -> census-format TSV of the population (engine columns empty)
  fixcap_pred.py cells PCREC ROWS.tsv -> R7: pcrec's own untagged artifact per row (engine, classes, states, cells)
  fixcap_pred.py states ROWS.tsv      -> R7: the capspike's UNMINIMIZED unanchored untagged DFA (an upper bound on a
                                         minimal machine), states and states x byte classes, per spike-readable row
"""
import csv, os, signal, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

ws = r'[ \t]*'
s = r'"(?:[^"\\\n]|\\.)*"'
num = r'-?\d+(?:\.\d+)?'
lit = r'(?:true|false|null)'
val = f'(?:{s}|{num}|{lit})'
MA = f'{ws}{s}{ws}:{ws}{val}{ws}'
TS = r'"2024-0[1-3]-(?:0[1-9]|[12]\d|3[01])"'
MSG = r'"(?:[^"\\\n]|\\.)*timeout(?:[^"\\\n]|\\.)*"'
JROWS = [('ts', TS), ('level', r'"error"'), ('msg', MSG), ('host', r'"web\d"'), ('code', r'5\d\d'), ('user', s),
         ('svc', r'"(?:auth|billing)"'), ('lat', r'[1-9]\d{2,}')]


def row(k, V, cap, w=ws):
    V = "(%s)" % V if cap else V
    ma = f'{w}{s}{w}:{w}{val}{w}'
    return r'\{' + f'(?:{ma},)*{w}"{k}"{w}:{w}{V}{w}(?:,{ma})*' + r'\}'


def population():
    out = []
    for i, (k, V) in enumerate(JROWS):
        out.append(("J1", "row%d-%s" % (i + 1, k), "^" + row(k, V, True) + "$"))
    for i, (k, V) in enumerate(JROWS):
        out.append(("J1C", "row%d-%s" % (i + 1, k), "^" + row(k, V, True, "") + "$"))
    for n in range(2, 9):
        la = "".join("(?=%s$)" % row(k, V, False) for k, V in JROWS[:n - 1])
        out.append(("JA", "k%d" % n, "^" + la + row(*JROWS[n - 1], True) + "$"))
        la = "".join("(?=%s$)" % row(k, V, True) for k, V in JROWS[:n - 1])
        out.append(("JB", "k%d" % n, "^" + la + row(*JROWS[n - 1], True) + "$"))
    for n in (1, 2, 4, 8):
        out.append(("BLOW", "nth-from-end-n%d" % n, "(a|b)*(a)(a|b){%d}" % n))
        out.append(("BLOW", "two-windows-n%d" % n, "(a{0,%d})(a{0,%d})" % (n, n)))
        out.append(("BLOW", "words-n%d" % n, r"((\w+)\s){%d}" % n))
    for k in range(1, 6):
        out.append(("F2", "k%d" % k, r"^(?=(?:([ab]*)(a[ab]*){%d})\z)[ab]*\z" % k))
        out.append(("F4", "k%d" % k, r"^(?=[ab]*b\z)([ab]*)(a[ab]*){%d}\z" % k))
    return out


def rows():
    cols = "src name enc flags ncaps engine why prefilter engine_nc why_nc textscan pattern_esc".split()
    print("\t".join(cols))
    sys.path.insert(0, os.environ["SPIKE_DIR"])
    import fixcap_fact as F
    for fam, name, p in population():
        try:
            _, n = F.parse(p.encode(), "", False)
        except Exception:
            n = p.count("(") - p.count("(?")
        esc = p.encode("latin-1").decode("latin-1").encode("unicode_escape").decode()
        d = dict(src="pred:" + fam, name=name, enc="", flags="", ncaps=str(n + 1), engine="", why="", prefilter="",
                 engine_nc="", why_nc="", textscan="", pattern_esc=esc)
        print("\t".join(d[c] for c in cols))


class T(Exception):
    pass


def _alarm(s, f):
    raise T()


def states(path):
    sys.path.insert(0, os.environ["SPIKE_DIR"])
    import tdfa
    import fixcap_fact as F
    signal.signal(signal.SIGALRM, _alarm)
    print("src\tname\tstates\tclasses\tcells\tnote")
    for r in csv.DictReader(open(path), delimiter="\t", quoting=csv.QUOTE_NONE):
        pat = F.dec(r["pattern_esc"])
        signal.alarm(int(os.environ.get("ROWSECS", "120")))
        try:
            ast, n = tdfa.parse(pat, "", False)
            U = tdfa.TDFA(tdfa.TNFA(ast, n, anchored=False), tagged=False,
                          max_states=int(os.environ.get("MAXST", "70000")))
            st = U.stats()["states"]; c = len(U.classes)
            print("%s\t%s\t%d\t%d\t%d\t" % (r["src"], r["name"], st, c, st * c))
        except tdfa.TooBig:
            print("%s\t%s\t\t\t\tover the spike's ceiling" % (r["src"], r["name"]))
        except tdfa.Unsupported as e:
            print("%s\t%s\t\t\t\tspike cannot read: %s" % (r["src"], r["name"], e))
        except T:
            print("%s\t%s\t\t\t\ttimeout" % (r["src"], r["name"]))
        finally:
            signal.alarm(0)
        sys.stdout.flush()


def cells(pc, path):
    """R7: pcrec's own `--no-captures --features all` artifact per row: engine, why, table form, and per machine the
    byte classes, states and next-state cells (premultiplied tables); goto-form rows report their state labels."""
    import re, subprocess
    print("src\tname\tengine\twhy\tform\tmachine\tclasses\tstates\tcells")
    for r in csv.DictReader(open(path), delimiter="\t", quoting=csv.QUOTE_NONE):
        p = r["pattern_esc"].encode().decode("unicode_escape")
        x = subprocess.run([pc, "-p", "rx", "-o", "-", "--no-captures", "--features", "all", "--pattern", p],
                           capture_output=True, text=True, timeout=600)
        o = x.stdout
        g = lambda k: (re.search(r'#define %s "([^"]*)"' % k, o) or [None, "-"])[1]
        base = [r["src"], r["name"], g("RX_ENGINE") if x.returncode == 0 else "ERR", g("RX_ENGINE_WHY"), g("RX_DFA_TABLE")]
        n = 0
        for m in re.finditer(r'static const unsigned char rx_(\w+)_byte_class\[256\] = \{([^}]*)\}', o):
            name = m.group(1); ncls = max(int(v) for v in re.findall(r'\d+', m.group(2))) + 1
            t = re.search(r'rx_%s_next_state\[(\d+)\]' % name, o)
            if t:
                c = int(t.group(1)); n += 1
                print("\t".join(base + [name, str(ncls), str(c // ncls), str(c)]))
        if not n:
            lab = len(set(re.findall(r'\brx_(\w*?)s(\d+):', o)))
            print("\t".join(base + ["goto-labels", "", str(lab), ""]))
        sys.stdout.flush()


if __name__ == "__main__":
    {"rows": lambda: rows(), "states": lambda: states(sys.argv[2]),
     "cells": lambda: cells(sys.argv[2], sys.argv[3])}[sys.argv[1]]()

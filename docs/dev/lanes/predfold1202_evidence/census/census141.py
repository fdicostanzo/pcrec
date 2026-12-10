#!/usr/bin/env python3
"""census141.py -- lane predfix141 (review r141 C25): the old-spelling census, its OLD rows DERIVED from the ruling
entries' as-put text. Each row is (entry title prefix, OLD literal, mode, NEW): the OLD literal must stand in that
entry's text inside backticks (the derivation control: a row the entry does not carry fails), and is searched in the
inline code spans of the base files and building_blocks.md (mode `sub`: anywhere in a span; `span`: the whole span;
no row is skipped). An occurrence on a line quoting his words (a span after an odd number of `"` on a line that
quotes him) is exempt; every other occurrence must be CLASSED in census141_reasons.tsv (file, OLD, a substring of the
line, reason), else it is UNEXPLAINED. A reasons row that matches nothing is STALE. Run from the worktree root:
python3 -I -B <this>; last line `census141: ...`; exit 1 iff an entry lacks its literal, or anything is UNEXPLAINED
or STALE. CENSUS141_PLANT=row drops the first reasons row (the plant)."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
REC = 'docs/design/plan_row_bodies/COND-FAMILY.md'
FILES = ['docs/design/predicates/core.md', 'docs/design/predicates/library.md', 'docs/design/predicates/parked.md',
         'docs/dev/pred/building_blocks.md']
ROWS = [
 ('2026-12-01 OWNER RULING — one-equals', '(=) := pcrec', 'sub', '{*} := pcrec'),
 ('2026-12-01 OWNER RULING — one-equals', '[(=year) = isodate]', 'sub', '[{year} = isodate]'),
 ('2026-12-01 OWNER RULING — one-equals', 'A(l=)', 'sub', 'A(->l)'),
 ('2026-12-01 OWNER RULING — one-equals', 'A(_=)', 'sub', 'A(->_)'),
 ('2026-12-01 OWNER RULING — one-equals', 'R(=date)', 'sub', 'R(<-date)'),
 ('2026-12-01 OWNER RULING — one-equals', 'B(=(=year))', 'sub', 'B(<-date)'),
 ('2026-12-01 OWNER RULING — one-equals', '=(y1 = year)', 'sub', 'two references'),
 ('2026-12-01 OWNER RULING — one-equals', '(l = left, =right) := X', 'sub', '{l := left, right} := X'),
 ('2026-12-01 OWNER RULING — one-labelled-alternation', '[A, B]', 'sub', '{A, B}'),
 ('2026-12-01 OWNER RULING — one-labelled-alternation', '[a, b, c]', 'sub', '{a, b, c}'),
 ('2026-12-01 OWNER RULING — one-labelled-alternation', 'B([x = A])', 'sub', 'B(x = A)'),
 ('2026-12-01 OWNER RULING — number-or-text-literal', '==', 'sub', '(dropped)'),
 ('2026-12-01 OWNER RULING — number-or-text-literal', 'between', 'sub', 'range'),
 ('2026-12-01 OWNER RULING — number-or-text-literal', 'a..b', 'sub', 'range(a, b)'),
 ('2026-12-01 OWNER RULING — dotdot-is-sequence', 'SEQ', 'sub', '...'),
 ('2026-12-01 OWNER RULING — one-strictness-control', 'options.strict', 'sub', 'warn.error(sel)'),
 ('2026-12-01 OWNER RULING — one-strictness-control', '@options(-s)', 'sub', 'options.off("dot-all")'),
 ('2026-12-01 OWNER RULING — words-and-strings', '@options("i")', 'sub', 'options.on("case-insensitive")'),
 ('2026-12-01 OWNER RULING — options take ANY pattern', '@warn.off(/.../)', 'sub', 'warn.off(/…/)'),
 ('2026-12-01 OWNER RULING — options take ANY pattern', '@export', 'sub', 'export(…)'),
 ('2026-12-01 OWNER RULING — index-by-kind', 'h[2]', 'span', '@h[2]'),
 ('2026-12-01 OWNER RULING — index-by-kind', '(h[2]: "5")', 'sub', '(@h[2]: "5")'),
 ('2026-12-01 OWNER RULING — dollar-in-pattern', 'pattern($x)', 'sub', 'pattern(x)'),
 ('2026-12-01 OWNER RULING — counting-family-home', 'occurs', 'sub', 'exactly / at_least / at_most / !some'),
 ('2026-12-01 OWNER RULING — counting-family-home', '(*) := pcrec', 'sub', '{*} := pcrec'),
 ('2026-12-01 OWNER RULING — zero-width-family-spelling', 'peek', 'sub', '^A'),
 ('2026-12-01 OWNER RULING — plus-quantifier-or-addition', '${$y + 1}', 'sub', '${math.add($y, 1)}'),
 ('2026-12-01 OWNER RULING — plus-quantifier-or-addition', '\\d + 1', 'sub', 'math.add(/\\d/, 1)'),
 ('2026-12-01 OWNER RULING — numeral-as-label', '(1: S)', 'sub', '($1: S)'),
 ('2026-12-01 OWNER RULING — numeral-as-label', '(1: <5)', 'sub', '($1: <5)'),
 ('2026-12-01 OWNER RULING — naming-pass', 'strlen', 'sub', 'length_of'),
 ('2026-12-01 OWNER RULING — naming-pass', 'prefix_in', 'sub', 'left'),
 ('2026-12-01 OWNER RULING — naming-pass', 'sorted', 'sub', 'sort'),
]
def entries():
    t = open(REC, encoding='utf-8').read(); out = {}
    for b in re.split(r'\n(?=### )', t):
        if b.startswith('### '): out[b.split('\n', 1)[0][4:]] = b
    return out
def his_quote(line, pre):
    return bool(re.search(r'\bhis\b|His words|his words|verbatim', line, re.I)) and pre.count('"') % 2 == 1
def main():
    E = entries(); bad = []
    for title, old, mode, new in ROWS:
        ts = [k for k in E if k.startswith(title)]
        if len(ts) != 1: bad.append('row %r: entry %r found %d times' % (old, title, len(ts))); continue
        if old not in re.findall(r'`([^`\n]+)`', E[ts[0]]) and ('`' + old) not in E[ts[0]] and old not in ' '.join(re.findall(r'`([^`\n]+)`', E[ts[0]])):
            bad.append('row %r: not in the entry %r as put (derivation control)' % (old, title))
    reasons = [l.rstrip('\n').split('\t') for l in open(os.path.join(HERE, 'census141_reasons.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')]
    if os.environ.get('CENSUS141_PLANT') == 'row': reasons = reasons[1:]
    used = set(); unexplained = []; counts = {}
    for f in FILES:
        L = open(f, encoding='utf-8').read().split('\n'); fence = False
        for i, l in enumerate(L):
            if l.startswith('```') or l.startswith('~~~'): fence = not fence; continue
            if fence: continue
            for m in re.finditer(r'`([^`]+)`', l):
                s = m.group(1)
                for title, old, mode, new in ROWS:
                    hit = (s == old) if mode == 'span' else (old in s)
                    if not hit: continue
                    if his_quote(l, l[:m.start()]): counts[(old, 'QUOTE')] = counts.get((old, 'QUOTE'), 0) + 1; continue
                    rs = [k for k, r in enumerate(reasons) if r[0] == os.path.basename(f) and r[1] == old and r[2] in l]
                    if rs: used.update(rs); counts[(old, 'CLASSED')] = counts.get((old, 'CLASSED'), 0) + 1
                    else: unexplained.append('%s:%d `%s` (row %r)' % (os.path.basename(f), i + 1, s[:70], old))
    stale = [r[:3] for k, r in enumerate(reasons) if k not in used]
    for x in bad: print('   BAD ROW   ' + x)
    for x in unexplained: print('   UNEXPLAINED ' + x)
    for x in stale: print('   STALE reason ' + str(x))
    tally = {}
    for (o, k), n in counts.items(): tally[k] = tally.get(k, 0) + n
    print('census141: %d rows from %d entries; occurrences %s; unexplained %d; stale %d; bad rows %d' % (
        len(ROWS), len({r[0] for r in ROWS}), tally, len(unexplained), len(stale), len(bad)))
    return 1 if (bad or unexplained or stale) else 0
if __name__ == '__main__':
    sys.exit(main())

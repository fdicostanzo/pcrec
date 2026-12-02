#!/usr/bin/env python3
"""predfold1202g: the details-file edits of the fold (citations, readings, history, formerly lines), applied ONCE to
the tree after respell.py and the hand edits of the base files. Idempotent guard: refuses to run twice.

Usage (from the worktree root): python3 -I -B <this> --apply
"""
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DP = 'docs/design/predicates/'
CUT = 'b077f6219'
T1 = '2026-12-02 MANAGER — `A :: B` of 2026-11-17 was not atomic: my equation corrected (his question)'
T2 = '2026-12-02 OWNER RULING — pcrec-first-level: adopt (a short first level; `sys` and families one level down)'
T3 = '2026-12-02 MANAGER — predfold1202f merged; a told statement of mine WITHDRAWN (`::` does change WHOLE answers)'
LANE = 'lane predfold1202g'
EV = 'docs/dev/lanes/predfold1202g_evidence/predfold1202g_model.py'
FIELDS = ('slugs:', 'rulings:', 'rejected:', 'readings:', 'evidence:', 'history:')
FILES = {}


def load(n):
    if n not in FILES:
        FILES[n] = open(DP + n + '.md', encoding='utf-8').read().split('\n')
    return FILES[n]


def span(n, tag):
    L = load(n)
    s = [i for i, l in enumerate(L) if l.startswith('## %s — ' % tag)]
    assert len(s) == 1, (n, tag)
    e = next((j for j in range(s[0] + 1, len(L)) if L[j].startswith('## ')), len(L))
    return s[0], e


def add(n, tag, field, text):
    """append `text` (one line) at the end of the field's block in the entry."""
    L = load(n)
    s, e = span(n, tag)
    f = next(i for i in range(s, e) if L[i].startswith(field + ':'))
    nxt = next((i for i in range(f + 1, e) if L[i].startswith(FIELDS)), e)
    k = nxt
    while k - 1 > f and not L[k - 1].strip():
        k -= 1
    if field == 'evidence' and L[f].strip() == 'evidence:' and k == f + 1:
        L[f] = 'evidence: ' + text
        return
    L.insert(k, text)


def head(n, tag, text):
    L = load(n)
    s, _ = span(n, tag)
    L.insert(s + 1, text)


def slug(n, tag, word):
    L = load(n)
    s, e = span(n, tag)
    f = next(i for i in range(s, e) if L[i].startswith('slugs:'))
    L[f] = (L[f].rstrip() + ' ' + word) if L[f].strip() != 'slugs:' else 'slugs: ' + word


def modules_at(rev):
    t = subprocess.run(['git', 'show', '%s:%slibrary.md' % (rev, DP)], capture_output=True, text=True, check=True).stdout if rev else open(DP + 'library.md', encoding='utf-8').read()
    out, tag = {}, None
    for l in t.split('\n'):
        m = re.match(r'^### (.*?)   \[(lib/[a-z/\-]+)\]', l)
        if m:
            tag = m.group(2)
        if l.startswith('module:') and tag:
            out[tag] = l.split(':', 1)[1].strip()
    return out


def main():
    if '--apply' not in sys.argv:
        print(__doc__); return 2
    if any(T2 in l for l in load('library_details')):
        if any('(%s; record "%s")' % (LANE, T2) in l for l in load('library_details')):
            print('already applied'); return 1
    rows = {l.split('\t')[0]: l.rstrip('\n').split('\t')[1:] for l in open(os.path.join(HERE, 'modules.tsv'), encoding='utf-8') if l.strip() and not l.startswith('#')}
    old, new = modules_at(CUT), modules_at(None)
    # ---- E2 pcrec-first-level: rulings at its seven tags
    asked = ('on the criterion and table as asked: "first level = what ordinary conditions and patterns use in many programs"; '
             'the table (FIRST LEVEL, `rx`/`math`/`assert` as today, `sys` = `import`, `export`, `options`, `warn`, `eval`, the '
             'families `date`, `json`, `file`, `text`), one level of families, never deeper, a family only with several members, '
             '`{*} := pcrec.sys` gives the control names bare; `export` under `sys` (the manager\'s lean, taken)')
    item = '- 2026-12-02 "pcrec-first-level: adopt" (record: "%s"); %s' % (T2, asked)
    for n, tag in (('core_details', 'core/modules/default-set'), ('core_details', 'core/modules/default-set/members'),
                   ('library_details', 'lib/builtin/eval'), ('library_details', 'lib/builtin/import'),
                   ('library_details', 'lib/builtin/export'), ('library_details', 'lib/builtin/options'),
                   ('library_details', 'lib/builtin/warn')):
        add(n, tag, 'rulings', item)
    slug('core_details', 'core/modules/default-set', 'pcrec-first-level')
    # ---- E1 the A :: B correction, at its two tags
    e1 = ('- 2026-12-02 (class: MANAGER, his question) "for your "history A :: B" did you mean we were discussing it as atomic?" '
          '(record: "%s"); answered no: the line "`A :: B` as described is `(?>A)B`" was the manager\'s equation, not his words, '
          'CORRECTED: `::` is never to be read as atomic (core/patterns/no-go-back); cited, no meaning moved' % T1)
    add('parked_details', 'parked/ideas/atomic', 'rulings', e1)
    add('core_details', 'core/patterns/atomic', 'rulings', e1)
    # ---- E3 the WHOLE withdrawal, at its two tags
    e3 = ('- 2026-12-02 (class: MANAGER, no owner words) (record: "%s"); the told line "WHOLE never changes: with one stretch '
          'there\'s no later start to resume at" is WITHDRAWN; `(*SKIP)` also forbids going back INTO the left part\'s choices, '
          'his 2026-11-17 "don\'t go back into A", as well as resuming after it; the ruled meaning stands' % T3)
    add('core_details', 'core/patterns/no-go-back', 'rulings', e3)
    add('core_details', 'core/patterns/sequence', 'rulings', e3)
    # ---- readings
    reads = [
        ('core_details', 'core/modules/default-set', "- the names the table did not place, by the criterion, at the first level: `enumerate`, `each`, `each_group`, `where`, `where_group`, `list_of`, `left_of`, `limited`, `param`, `everything` (his spelling `pcrec.everything`); the convention piece lib/convention/argument-labels as `pcrec`; `luhn` in `text`, the other planned names in `date`; the families' membership as asked, unadjusted (the manager's reading, the record: \"Family names and membership are the manager's to adjust at the fold\") — UNTESTED (no matching involved; the module lines checked against docs/dev/lanes/predfold1202g_evidence/modules.tsv by %s MODULE1202G)." % EV),
        ('core_details', 'core/modules/default-set', "- R1 the respell moves no answer — SUPPORTED (%s R1_1202G: every answer line now is its cut line with the moved names respelled, but the two new no-go-back lines)." % EV),
        ('core_details', 'core/modules/default-set', "- R2 no name clash between the first level and the families (two names one spelling) under `{*} := pcrec` — SUPPORTED (%s R2_1202G: the bare names under the line, the first level and the eight sub-namespace names, are distinct; no family member shares a spelling with a first-level name or another family's member). Beside it, not a clash of the table: printed programs bind `date :=` and a parameter `text`, user names that now hide a family under the line by the shadow rule (core/operators/bindings) — the manager's reading, UNTESTED (no matching involved)." % EV),
        ('core_details', 'core/modules/default-set', "- R3 `{*} := pcrec.sys` brings exactly the five control names bare — SUPPORTED (%s R3_1202G: the library pieces whose module is `pcrec.sys` name exactly `import`, `export`, `options`, `warn`, `eval`)." % EV),
        ('core_details', 'core/modules/default-set/members', "- a name one level down written bare (`options.on(…)` under `{*} := pcrec` only) is the undeclared-name compile error, its suggestion naming `sys.options.on` (the manager's reading) — UNTESTED (no matching involved)."),
        ('library_details', 'lib/builtin/eval', "- review r149 EVAL-1 (ii), the switch's home: `sys.options`, a restriction switch beside `vm` in lib/builtin/options/restrictions (settled by pcrec-first-level, the record: \"eval's switch lives with `sys.options`\") — SETTLED, stated in the piece and the restrictions piece."),
        ('library_details', 'lib/builtin/eval', "- review r149 EVAL-1 (iv), the switch's scope: a restriction's (the whole program, the file's last statement decides, a library file's own \"on\" lifts nothing), not a program option's (from the statement on) (the manager's reading, as for `vm`) — UNTESTED (no matching involved)."),
        ('library_details', 'lib/builtin/options/names', "- `everything` a first-level name, `everything` under `{*} := pcrec` (the manager's reading by the criterion; his spelling `pcrec.everything`, \"use where wanted\") — UNTESTED (no matching involved)."),
    ]
    for n, tag, t in reads:
        add(n, tag, 'readings', t)
    add('core_details', 'core/modules/default-set', 'evidence', '%s MODULE1202G, R1_1202G, R2_1202G, R3_1202G; respell.py, respell.out (the scripted respell) and census.out beside it' % EV)
    add('core_details', 'core/patterns/no-go-back', 'evidence', '%s NOGOBACK1202G (the two lines "Into A\'s choices" re-run through libpcre2, the program compared)' % EV)
    # ---- history, core
    hist = [
        ('core_details', 'core/modules/default-set', '- 2026-12-02 (%s; record "%s"): status date 2026-12-01 to 2026-12-02; the statement and body rewritten for the short first level: his criterion quoted, the table as asked, `{*} := pcrec.sys`, the placements the manager\'s reading; the bullets "`math`, `assert` and `json` live there the same way … So does `eval` (`pcrec.eval`, …)" and "that `pcrec` holds every provided name: the manager\'s reading" replaced by the table (before: every provided name bare under `{*} := pcrec`).' % (LANE, T2)),
        ('core_details', 'core/modules/default-set/members', '- 2026-12-02 (%s; record "%s"): status date to 2026-12-02; the statement says the first level and the sub-namespace names are bare under the line (before: "nothing is bare except `pcrec` itself" alone); a bullet on a moved name written bare (the manager\'s reading).' % (LANE, T2)),
        ('core_details', 'core/operators/statements', '- 2026-12-02 (%s; record "%s"): the bullet on where provided names live names the first level and `sys`/the families (before: "the rx parts as `pcrec.rx`, … `pcrec.eval` likewise, settled by the manager; every other provided name, the manager\'s reading (b)" and "gives all the standard bindings bare"); its printed effects respelled by respell.py.' % (LANE, T2)),
        ('core_details', 'core/patterns/no-go-back', '- 2026-12-02 (%s; record "%s"): the WHOLE bullet now says `::` forbids going back INTO A\'s choices as well as resuming after it (before: "where a path before the point would have let the rest match"); the two lines "Into A\'s choices" added, the entry\'s witness on `abc` run through libpcre2. The record\'s no-go-back and sequence-mark entries name the tags they had when written; this piece is newer, and both are cited here (rulings above), the record unedited.' % (LANE, T3)),
        ('core_details', 'core/patterns/sequence', '- 2026-12-02 (%s; record "%s"): citation only, no meaning moved here (the WHOLE consequence is stated at core/patterns/no-go-back).' % (LANE, T3)),
        ('core_details', 'core/patterns/atomic', '- 2026-12-02 (%s; record "%s"): citation only; no line equates `::` with atomic (checked, %s ATOMIC1202G).' % (LANE, T1, EV)),
        ('parked_details', 'parked/ideas/atomic', '- 2026-12-02 (%s; record "%s"): citation only; the `(?>A)B` line keeps its correction mark (%s ATOMIC1202G).' % (LANE, T1, EV)),
        ('library_details', 'lib/builtin/eval', '- 2026-12-02 (%s; record "%s"): the heading and statement respelled `sys.eval`, `sys.options.on("eval")`; bullets on its home (`sys`, out of the first level), the switch\'s home (`sys.options`, a restriction) and scope (a restriction\'s) added, settling review r149 EVAL-1 (ii), (iv) (before: "The name comes with `{*} := pcrec`").' % (LANE, T2)),
        ('library_details', 'lib/builtin/options/restrictions', '- 2026-12-02 (%s; record "%s"): the readings bullet names the `eval` switch as a restriction with the same scope (review r149 EVAL-1 (ii)).' % (LANE, T2)),
        ('library_details', 'lib/builtin/options/names', '- 2026-12-02 (%s; record "%s"): `everything` placed at the first level (the manager\'s reading).' % (LANE, T2)),
        ('library_details', 'lib/builtin/export', '- 2026-12-02 (%s; record "%s"): the statement spelled under `{*} := pcrec`, `sys.export(sel)`, `sys.export(everything)` (before: `pcrec.export(sel)`, `pcrec.export(pcrec.everything)`; the respelled `pcrec.sys.` form was over the 200-character cap).' % (LANE, T2)),
        ('library_details', 'lib/planned/standard', '- 2026-12-02 (%s; record "%s"): a bullet on the homes (`date`, `luhn` in `text`); the quoted draft uses kept as found (respell.py KEEP).' % (LANE, T2)),
    ]
    for n, tag, t in hist:
        add(n, tag, 'history', t)
    # ---- library: module lines, formerly lines, history per entry
    MOVED = {'lib/builtin/import': ['?.import'], 'lib/builtin/export': ['pcrec.export'], 'lib/builtin/eval': ['pcrec.eval'],
             'lib/builtin/warn': ['?.warn'], 'lib/builtin/options': ['?.options'], 'lib/modifiers/padded': ['?.padded'],
             'lib/modifiers/padded-to': ['?.padded_to'], 'lib/modifiers/quoted': ['?.quoted'],
             'lib/modifiers/month-numbered': ['?.month_numbered'], 'lib/strings/upper-start': ['?.upper_start'],
             'lib/records/records': ['?.records'], 'lib/records/file-text': ['?.file_text'],
             'lib/records/file-literals': ['?.file_literals'],
             'lib/planned/standard': ['?.days', '?.weekday_of', '?.days_in', '?.luhn']}
    for tag, (mod, src) in rows.items():
        o = old[tag]
        assert new[tag] == mod, (tag, new[tag], mod)
        for f in MOVED.get(tag, []):
            why = 'pcrec-first-level: `%s`' % mod.split('.', 1)[1] if '.' in mod else 'pcrec-first-level'
            if f == 'pcrec.eval':
                why += '; written `module: pcrec.eval` then, the name `eval` a member of `pcrec`'
            head('library_details', tag, 'formerly: %s (2026-12-02, %s)' % (f, why))
        if o != mod:
            how = 'the table as asked' if src.startswith('TABLE') else "the manager's reading by the criterion"
            add('library_details', tag, 'history', '- 2026-12-02 (%s; record "%s"): `module: %s` became `module: %s` (%s: %s).' % (LANE, T2, o, mod, how, src.split(':', 1)[1].strip() if ':' in src else 'the table'))
        if src.startswith('READING'):
            add('library_details', tag, 'readings', "- `module: %s` (the manager's reading by the criterion: %s) — UNTESTED (no matching involved)." % (mod, src.split(':', 1)[1].strip()))
    for n, L in FILES.items():
        open(DP + n + '.md', 'w', encoding='utf-8').write('\n'.join(L))
    print('applied: %s' % ', '.join('%s %d lines' % (n, len(L)) for n, L in FILES.items()))
    return 0


if __name__ == '__main__':
    sys.exit(main())

#!/usr/bin/env python3
"""details_fold.py -- lane predfold1202h: the details-file edits matching fold.py, run ONCE after it.

Each in-range record entry is cited in the rulings field of every tag its `tags:` line names; his words are taken
from the record text itself (between 'His words, verbatim: "' and '" Class:'), line ends joined with one blank.
Run from the worktree root: python3 -I -B <this file>.
"""
import os, re
ROOT = os.getcwd()
DP = os.path.join(ROOT, 'docs/design/predicates')
D = {n: open(os.path.join(DP, n + '_details.md'), encoding='utf-8').read() for n in ('core', 'library', 'parked')}
REC = open(os.path.join(ROOT, 'docs/design/plan_row_bodies/COND-FAMILY.md'), encoding='utf-8').read()
EV = 'docs/dev/lanes/predfold1202h_evidence/predfold1202h_model.py'

def title(prefix):
    t = [h for h in re.findall(r'^### (.*)$', REC, re.M) if h.startswith(prefix)]
    assert len(t) == 1, (prefix, t); return t[0]
def words(t):
    i = REC.index('### ' + t); j = REC.find('\n### ', i + 1); b = REC[i:j]
    k = b.index('His words, verbatim: "') + len('His words, verbatim: "'); e = re.compile(r'"\.?\s+Class:').search(b, k).start()
    return b[k:e].replace('\n', ' ')
TS = title('2026-12-02 OWNER RULING — rx-skip-scope')
TB = title('2026-12-02 OWNER RULING — bare-label-pattern')
TC = title('2026-12-02 OWNER RULING — bare-label-clash')
TM = title('2026-12-02 MANAGER — "bare labels are effectively subroutine calls"')
TR = title("2026-12-02 OWNER RULING — a label's own name inside its definition is recursive")
TN = title('2026-12-02 OWNER RULING — namespace-construction')
FILE = {'core': 'core', 'lib': 'library', 'parked': 'parked'}

def seg(n, tag):
    m = re.search(r'^## ' + re.escape(tag) + ' — ', D[n], re.M); assert m, tag
    e = D[n].find('\n## ', m.end()); return m.start(), (e if e > 0 else len(D[n]))
def put(n, tag, field_before, text):
    """insert text (lines) just before the first of the fields in field_before inside the entry"""
    s, e = seg(n, tag); body = D[n][s:e]
    ks = [body.find('\n' + f + ':') for f in field_before]; ks = [k for k in ks if k > 0]; assert ks, (tag, field_before)
    k = min(ks); body = body[:k] + '\n' + text.rstrip('\n') + body[k:]
    D[n] = D[n][:s] + body + D[n][e:]
def ruling(tag, text): put(FILE[tag.split('/')[0]], tag, ('rejected', 'readings', 'evidence', 'history'), text)
def reading(tag, text): put(FILE[tag.split('/')[0]], tag, ('evidence', 'history'), text)
def history(tag, text):
    n = FILE[tag.split('/')[0]]; s, e = seg(n, tag); body = D[n][s:e].rstrip('\n')
    D[n] = D[n][:s] + body + '\n' + text.rstrip('\n') + '\n' + ('\n' if e < len(D[n]) else '') + D[n][e:].lstrip('\n')
def evidence(tag, text):
    n = FILE[tag.split('/')[0]]; s, e = seg(n, tag); body = D[n][s:e]
    if '\nevidence:' in body: put(n, tag, ('history',), text)
    else: put(n, tag, ('history',), 'evidence: ' + text)
def slug(tag, s):
    n = FILE[tag.split('/')[0]]; a, e = seg(n, tag); body = D[n][a:e]
    m = re.search(r'^slugs:(.*)$', body, re.M); assert m, tag
    new = 'slugs:' + (m.group(1).rstrip() + ' ' if m.group(1).strip() else ' ') + s
    D[n] = D[n][:a] + body[:m.start()] + new + body[m.end():] + D[n][e:]

H = '- 2026-12-02 (lane predfold1202h; record "%s"): '
WS, WB, WC, WR, WN = words(TS), words(TB), words(TC), words(TR), words(TN)

# ---- rx-skip-scope (tags: core/patterns/no-go-back core/patterns/literals core/diagnostics/warnings) ----
RS = '- 2026-12-02 "%s" (record: "%s"); as asked: (a), PCRE\'s inside the literal, confined at its edge, with a warning when the literal is placed inside a larger program, worded "the skip in this literal stops at its edge"; his question, whether `::` "is not backed by pattern but is something new?", answered by the manager there: `::` is still PCRE\'s `(*SKIP)`, confined means each operand behaves as a PCRE subroutine call' % (WS, TS)
for tag in ('core/patterns/no-go-back', 'core/patterns/literals', 'core/diagnostics/warnings'):
    ruling(tag, RS)
slug('core/patterns/no-go-back', 'rx-skip-scope')
history('core/patterns/no-go-back', H % TS + 'the rx-text bullet until then: "A bare `(*SKIP)` in rx text is admitted with the same meaning (core/patterns/literals), acting within its literal: inside it PCRE\'s own, the literal\'s whole pattern its scope, its own `|` not confining it; the literal, an operand, confines it at its edge (the manager\'s reading; rx-skip-scope open). So `/"[^"]*"(*SKIP)(*FAIL)|\\w+/` alone, FIND-ALL `say "hello world" now` [`say`@0, `now`@18]; `/"[^"]*"(*SKIP)(?!)|\\w+/ | "x"` finds every word." Now ruled; the example moved to core/patterns/literals as the lines "Rx text" (the entry\'s three-row table).')
reading('core/patterns/no-go-back', '- the rx-text reading above (PCRE\'s own inside the literal, confined at its edge) — RULED 2026-12-02 (rx-skip-scope (a)); the three-row table re-run (%s RXSKIP1202H).' % EV)
evidence('core/patterns/no-go-back', '%s RXSKIP1202H (the lines "Rx text", libpcre2, both option sets)' % EV)
history('core/patterns/literals', H % TS + 'the `(*SKIP)` sentence gains the ruled scope and the warning; the lines "Rx text, the literal alone" and "Rx text, an operand" (with the unconfined control) print the record\'s three-row table, the fail spelled `(?!)` (the record ran `(*FAIL)`; a larger program refuses that verb by the strict subset, and the record\'s "(c)\'s narrower `(*FAIL)` note stays as the documents have it"; `(?!)` and `(*FAIL)` give the same answers, re-run).')
reading('core/patterns/literals', '- `(*FAIL)` and `(?!)` answer alike in the three rows (this lane\'s check, both run) — SUPPORTED (%s RXSKIP1202H).' % EV)
evidence('core/patterns/literals', '%s RXSKIP1202H' % EV)
history('core/diagnostics/warnings', H % TS + 'the row `pcrec.skip.literal` (a placeholder name, the manager\'s call at build) with his asked wording "the skip in this literal stops at its edge".')
evidence('core/diagnostics/warnings', '%s RXSKIP1202H (the row present)' % EV)

# ---- bare-label-pattern (tags: lib/builtin/pattern core/values/reads core/labels/backreferences core/modules/default-set) ----
RB = '- 2026-12-02 "%s" (record: "%s"); read by the manager as ADOPT: a bare label in pattern position is `pattern(label)`, the same-text case `$x` (core/values/reads, ruled 2026-11-23): `[x = /\\d+/] .. "," .. x` vs `.. $x`' % (WB, TB)
RC = '- 2026-12-02 "%s" (record: "%s"); as asked: a bare name that is both a label of the definition and a binding in scope is a compile error naming `pattern(x)` or a rename; his observation answered in the next entry' % (WC, TC)
RM = '- 2026-12-02 (class: MANAGER, no owner words) (record: "%s"); the manager\'s readings, not rulings: (1) a group referring outside itself stays the "not self-contained" error (stated); (3) the placed copy sets no labels, as PCRE (folded as a reading); (2) recursion a compile error for now: SUPERSEDED the same day by the own-name ruling, not folded' % TM
RR = '- 2026-12-02 "%s" (record: "%s"); RULED (he says so): inside `[x = …x…]` the inner bare `x` is x itself, recursively, under construction, the diagnostic "recursion: under construction" and never "illegal"; the clash rule unchanged' % (WR, TR)
for tag, items in (('lib/builtin/pattern', (RB, RC, RM, RR)), ('core/values/reads', (RB,)), ('core/labels/backreferences', (RB,)),
                   ('core/modules/default-set', (RB, RC)), ('core/diagnostics/errors', (RC, RR)), ('core/labels/flow', (RR,)),
                   ('core/patterns/no-go-back', (RM,))):
    for it in items: ruling(tag, it)
slug('lib/builtin/pattern', 'bare-label-pattern bare-label-clash')
history('lib/builtin/pattern', H % TB + 'the statement until then: "`pattern(x)` is the static pattern of the group the label x names, inserted where it is used; it reads no match, so it is a compile-time value." Now it says a bare label in pattern position means it; the bullets bare-label-pattern, bare-label-clash (record "%s"), the subroutine-call reading (record "%s"), own-name recursion under construction (record "%s"); the lines "A bare label", "The same text", "Labels inside a placed copy", "Own name, the meaning to come".' % (TC, TM, TR))
reading('lib/builtin/pattern', '- a bare label is `(?&x)` in effect, and the placed copy sets no labels, as PCRE discards a call\'s captures (the manager\'s reading (3), record "%s") — SUPPORTED as run: libpcre2 `(?<x>(?<d>\\d)+),(?&x)` WHOLE `12,345` rc 3, d = `2` (the group\'s, not the call\'s `5`), both option sets (%s CAPCOPY1202H).' % (TM, EV))
reading('lib/builtin/pattern', '- the manager\'s reading (1), a group that refers outside itself is the error "not self-contained" for `pattern(x)` — STATED already (the flags bullet; checked present, %s READINGS1202H).' % EV)
reading('lib/builtin/pattern', '- the manager\'s reading (2), `pattern(x)` inside x\'s own group a compile error for now — NOT FOLDED: replaced the same day by the own-name ruling (record "%s").' % TR)
evidence('lib/builtin/pattern', '%s BARE1202H (python3 -I re, the lines "A bare label", "The same text"), CAPCOPY1202H, REC1202H (libpcre2, "Own name, the meaning to come"), NAMEGRID1202H' % EV)
history('core/values/reads', H % TB + 'a bullet: in pattern position `$x` is the text, a bare label its pattern (lib/builtin/pattern).')
history('core/labels/backreferences', H % TB + 'a bullet: outside rx text the same text is `$x`, a bare label its pattern.')
history('core/modules/default-set', H % TC + 'the shadow bullet gains the clash compile error for a bare name in pattern position that is also a label of the definition.')
history('core/diagnostics/errors', H % TC + 'the `pattern($x)` row gains the clash error; the UNDER CONSTRUCTION bullet names own-name recursion (record "%s").' % TR)
history('core/labels/flow', H % TR + 'a bullet: a label\'s own name inside its definition is recursive, under construction (lib/builtin/pattern).')
for tag, what in (('core/operators/statements', 'the name-resolution bullet: in pattern position a bare label with no binding of its name is `pattern(x)`, with one the compile error'),
                  ('core/spellings/syntax-summary', 'exception 2: a label of the definition with no binding of its name, in pattern position, is `pattern(x)` (before: "a BINDING elsewhere" without the exception, which made such a name a free name)'),
                  ('core/conditions/form', 'the bare-name bullet: in pattern position a bare label is its pattern'),
                  ('core/labels/paths/label-reference', 'a bullet: such a bare name in pattern position places the label\'s pattern')):
    history(tag, H % TB + what + ' (ruled bare-label-pattern, lib/builtin/pattern).')
reading('core/spellings/syntax-summary', '- the bare-name cells (label only, binding only, both, own name) x (pattern position, left of `:`, the value side), each with its deciding sentence; three cells undecided (label only and own name on the value side, own name left of `:`) — printed by %s NAMEGRID1202H, listed as owner questions in docs/dev/lanes/predfold1202h_report.md.' % EV)

# ---- namespace-construction (tags: lib/builtin/export lib/builtin/import core/modules/map) ----
RN = '- 2026-12-02 "%s" (record: "%s"); the lean as asked: (a) now, a file per namespace imported and re-exported (the record\'s spelling, `rx := sys.import(…); sys.export(…)`), an exported binding whose value is a module staying a module, read through by paths (`lib.rx.digit`); (b) the inline namespace literal and (c) export into a namespace parked (parked/ideas/namespace-in-file), his "probably (b) later" a LEAN' % (WN, TN)
for tag in ('lib/builtin/export', 'lib/builtin/import', 'core/modules/map'):
    ruling(tag, RN)
slug('lib/builtin/export', 'namespace-construction')
reading('lib/builtin/export', '- an exported binding whose value is a module stays a module, paths read through it (the manager\'s reading, record "%s") — RULED (namespace-construction (a)); no match answer moves (checked: %s NAMESPACE1202H).' % (TN, EV))
for tag in ('lib/builtin/export', 'lib/builtin/import', 'core/modules/map'):
    history(tag, H % TN + 'the ruled mechanism stated (a sub-namespace is a file re-exported; a module member stays a module, read through by paths).')
    evidence(tag, '%s NAMESPACE1202H' % EV)

# the new parked piece, after parked/ideas/skip-over (the last entry)
s, e = seg('parked', 'parked/ideas/skip-over')
assert e == len(D['parked']), 'skip-over is not the last entry'
D['parked'] = D['parked'].rstrip('\n') + '\n\n' + '\n'.join([
    '## parked/ideas/namespace-in-file — A sub-namespace written in one file',
    'slugs: -',
    'rulings:',
    RN,
    'rejected:',
    'readings:',
    '- (b) an inline namespace literal (`rx := { digit := /\\d/; repeat(x, min) := … }`; `{}` a third role, `_` privacy and sibling rules inside) and (c) export into a namespace (`sys.export("digit", into := "rx")`), the record\'s options as asked — PARKED with the trigger "the first library that wants a sub-namespace in one file" (the manager\'s lean, taken); (b) his favourite when it fires, a LEAN.',
    'evidence: %s NAMESPACE1202H (the piece, its trigger and source present)' % EV,
    'history:',
    H % TN + 'a new parked piece, the options (b) and (c) of namespace-construction.',
]) + '\n'

# ---- review r150 RULING-9 (a DOC nit) ----
history('core/conditions/form/optional-general', '- 2026-12-02 (lane predfold1202h; review docs/dev/reviews/2026-12-02-r150-predfold1202f.md RULING-9, DOC): "the label\'s domain" at first use in domain-context\'s sentence, since "domain" also names the number domain (before: "Ruled (domain-context): a match with any surrounding text, …").')

for n, t in D.items():
    open(os.path.join(DP, n + '_details.md'), 'w', encoding='utf-8').write(t)
print('details_fold.py: details edits applied')

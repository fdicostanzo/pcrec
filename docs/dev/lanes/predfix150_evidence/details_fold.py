#!/usr/bin/env python3
r"""details_fold.py -- lane predfix150's DETAILS-file edits (review r150 dispositions; the record range "2026-12-02
OWNER DISCUSSION — `::` after an alternation ..." through "2026-12-02 MANAGER — review r150 ...", pinned at that END
entry), run once after fold.py. Each edit asserts its anchor; a second run refuses (the first marker exists).
Run from the worktree root: python3 -I -B <this file>
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..'))
DP = os.path.join(ROOT, 'docs', 'design', 'predicates')
D = '2026-12-02'
REV = 'docs/dev/reviews/2026-12-02-r150-predfold1202f.md'
EV = 'docs/dev/lanes/predfix150_evidence/predfix150_model.py'
TD = "2026-12-02 OWNER DISCUSSION — `::` after an alternation: order longest first, or sort by length"
TO = "2026-12-02 OWNER OBSERVATION — a pattern seen as an array is its top-level alternatives; my `{}` remark corrected"
TM = "2026-12-02 MANAGER — review r150 (predfold1202e + predfold1202f): dispositions ruled; point-scope and colon-lexing to ask"
TS = "2026-12-02 OWNER RULING — sequence-mark: `..` the sequence, `::` no-go-back, no spacing rule"
WD = '"/a|ab/ :: "c" could be handled by ordering longest first in the literal or sort_length(/a|ab/) :: "c""'
WO = '"/a|ab/ ahh but this is an array of a and ab in the sense that if you\'re interfacing a pattern as an array it will look like one via its top level alterations"'
HIST = '- %s (lane predfix150, review %s; the predicate manager\'s dispositions, record "%s"): ' % (D, REV, TM)
FIELDS = ('slugs', 'rulings', 'rejected', 'readings', 'evidence', 'history')

def span(t, tag):
    m = re.search(r'^## ' + re.escape(tag) + ' — ', t, re.M); assert m, tag
    e = t.find('\n## ', m.end()); e = len(t) if e < 0 else e + 1
    return m.start(), e
def add(t, tag, field, line):
    a, b = span(t, tag); seg = t[a:b]
    k = re.search(r'^%s:' % field, seg, re.M); assert k, (tag, field)
    if field == 'history':
        body = seg.rstrip('\n'); tail = seg[len(body):]
        seg = body + '\n' + line + tail
    else:
        nxt = [m.start() for m in re.finditer(r'^(%s):' % '|'.join(FIELDS), seg, re.M) if m.start() > k.start()]
        at = nxt[0] if nxt else len(seg)
        seg = seg[:at] + line + '\n' + seg[at:]
    return t[:a] + seg + t[b:]
def rep(t, old, new, tag=None):
    if tag:
        a, b = span(t, tag); seg = t[a:b]; assert seg.count(old) == 1, (tag, old[:60]); return t[:a] + seg.replace(old, new) + t[b:]
    assert t.count(old) == 1, old[:60]; return t.replace(old, new)

def core(t):
    assert '(lane predfix150' not in t, 'already folded'
    # RULING-1: the superseded ellipsis-sequence in three rulings fields
    old = '- 2026-12-01 "ellipsis-sequence: let\'s do it."'
    new = '- [REVERSED 2026-12-02 by sequence-mark (record "%s"): `..` is the sequence, `...` the compile error] 2026-12-01 "ellipsis-sequence: let\'s do it."' % TS
    for tag in ('core/patterns/sequence', 'core/operators/precedence', 'core/spellings/syntax-summary'):
        t = rep(t, old, new, tag)
        t = add(t, tag, 'history', HIST + 'the ellipsis-sequence rulings item marked REVERSED by sequence-mark (RULING-1); no meaning moved.')
    # the slug sequence-mark listed at syntax-summary too (shared)
    t = rep(t, 'slugs: statement-end ellipsis-sequence program-comments\n', 'slugs: statement-end ellipsis-sequence program-comments sequence-mark\n', 'core/spellings/syntax-summary')
    t = rep(t, 'shared: when-peek other-holes', 'shared: sequence-mark when-peek other-holes')
    t = add(t, 'core/spellings/syntax-summary', 'history', HIST + 'the slugs line lists sequence-mark (shared with core/patterns/sequence, RULING-1); the Patterns bullet marks "`...` a compile error" a reading (RULING-2): until then "`..` the sequence (`...` a compile error; no spacing rule)".')
    # RULING-4: literals' strict-subset reading
    t = rep(t, '- the strict subset inside a larger program (`\\K`, `(*ACCEPT)`, `\\G`, verbs, callouts refused)',
            '- [SUPERSEDED IN PART 2026-12-02 by no-go-back: a bare `(*SKIP)` is admitted, core/patterns/no-go-back; the other verbs stay refused] the strict subset inside a larger program (`\\K`, `(*ACCEPT)`, `\\G`, verbs, callouts refused)', 'core/patterns/literals')
    t = add(t, 'core/patterns/literals', 'history', HIST + 'the strict-subset reading marked SUPERSEDED IN PART by no-go-back (RULING-4); the base text already admitted `(*SKIP)`.')
    # RULING-2 sites
    t = add(t, 'core/patterns/atomic', 'history', HIST + 'bullet 3\'s "a longer colon run, reserved" marked the manager\'s reading (RULING-2; his words keep only the room for "something stronger").')
    t = add(t, 'core/diagnostics/errors', 'history', HIST + 'row 1: "three or more dots" and "three or more colons" marked readings (RULING-2); the `A?::B` lexing added as a reading, colon-lexing open (RULING-3, GENFORM-8); until then the row ended "three or more dots, `...` (it names `..`); three or more colons (reserved for a stronger verb)".')
    t = add(t, 'core/spellings/placeholders', 'history', HIST + 'the SEQUENCE row\'s "`...` a compile error" and the ATOMIC row\'s colon-run reservation marked readings (RULING-2).')
    # precedence: RULING-3 + GENFORM-8, the r150 entry cited
    t = add(t, 'core/operators/precedence', 'rulings', '- %s (class: MANAGER, no owner words) (record: "%s"); here: the `?::` lexing stated as a reading, colon-lexing (`x?::y`, the doubled-colon slip `month::"12"` inside a condition, whether `::` may begin an operand) to ASK' % (D, TM))
    t = add(t, 'core/operators/precedence', 'readings', '- `A?::B` reads `A`, `?:`, `:`, `B` under the longest-first token rule, a compile error naming the parenthesised spelling `(A?) :: B`; `+?::`, `??::`, `*?::` lex as intended (review r150 RULING-3, GENFORM-8; the manager\'s reading, colon-lexing OPEN) — SUPPORTED as consistent with the stated token rule (%s LEX150: a longest-first tokenizer over the stated tokens).' % EV)
    t = add(t, 'core/operators/precedence', 'evidence', '%s LEX150' % EV)
    t = add(t, 'core/operators/precedence', 'history', HIST + 'the tokens bullet, until then verbatim: "Tokens are read longest first, no spacing rule: `..`, `::`, `?:` are one token each; three or more dots or colons are a compile error (core/patterns/sequence, core/patterns/no-go-back; the manager\'s reading)." Now shortened to keep the piece at 40 lines, with `A?::B` (RULING-3, GENFORM-8).')
    # no-go-back
    ngb = 'core/patterns/no-go-back'
    t = add(t, ngb, 'rulings', '- %s (class: DISCUSSION) %s (record: "%s"); nothing ruled (`sort_length` a placeholder, lib/structural/sort); the manager\'s run there: longest first is not always enough, `::` belongs after a part complete on its own; cited, no meaning moved' % (D, WD, TD))
    t = add(t, ngb, 'rulings', '- %s (class: MANAGER, no owner words) (record: "%s"); here: what the point cuts (the attempt, later alternatives and later `&` operands included) as marked readings, its placements OPEN (point-scope to ASK), the three PCRE-answer lines' % (D, TM))
    t = add(t, ngb, 'readings', '- the point cuts every choice made earlier in this attempt, alternatives of an enclosing `|` not yet tried included (review r150 EXAMPLES-1, GENFORM-1; the manager\'s reading) — SUPPORTED as run (%s NOGOBACK150: "A later alternative", `a(*SKIP)c|ab`, through libpcre2, its control with `..`).' % EV)
    t = add(t, ngb, 'readings', '- it cuts on ANY rejection that backtracks across it, a later `&` operand or condition included, so `A :: B & C` (`(A :: B) & C`) is cut by C (review r150 EXAMPLES-2, GENFORM-3; the manager\'s reading) — SUPPORTED as run (%s AND150: core/filters/and\'s two lines, `&` emulated by a callout judging the right operand whole on the stretch, core/model/match).' % EV)
    t = add(t, ngb, 'readings', '- a point inside `^A`/`!^A`, `atomic(…)`, a loop, a binding or argument spliced into a body: OPEN (point-scope asked; review r150 RULING-6, GENFORM-2, -4, -5); the lines "In a loop", "Two points", "Inside atomic" are PCRE\'s answers — SUPPORTED as PCRE\'s answers (%s NOGOBACK150); the scope UNTESTED. The critics\' runs beside it (the review file): `x(?!(?:a|ab)(*SKIP)c)` holds on `xabc` (a negative lookahead made true), `(?:x(?=(?:a|ab)(*SKIP)c)|.)` reports `b`@2, `contains(X)` spliced loses `acab`, a PCRE subroutine call confines the point.' % EV)
    t = rep(t, '- the point does not push a program onto the VM, the search restarts at it (the manager\'s, from the record\'s 2026-11-13 callout/verb entry) — UNTESTED (no automaton build here; the WHOLE witness shows it cuts paths by their order, as an atomic group does).',
            '- the point does not push a program onto the VM, the search restarts at it (the manager\'s, from the record\'s 2026-11-13 callout/verb entry) — UNTESTED (no automaton build here; the WHOLE witness shows it cuts paths by their order, as an atomic group does; the base bullet says both halves since review r150 RULING-7).', ngb)
    t = add(t, ngb, 'evidence', '%s NOGOBACK150 (the nine printed lines re-run through libpcre2, each program compared with the program run, the parenthetical controls included)' % EV)
    t = add(t, ngb, 'history', HIST + 'the statement until then: "`A :: B` is `A .. B` with PCRE\'s `(*SKIP)` at the point: once A has matched up to it, if B rejects, nothing before the point is retried; a search resumes after it." Now any rejection across the point, no earlier choice of the attempt (a reading; EXAMPLES-1, GENFORM-1, EXAMPLES-2, GENFORM-3). Added: the bullet "What it cuts", the OPEN bullet (RULING-6, GENFORM-2/4/5), the VM bullet\'s second half (RULING-7), the lines "A later alternative", "In a loop", "Two points", "Inside atomic"; the line "Without it" printed `..` where it printed `&` (EXAMPLES-3; the answers equal both ways, re-run).')
    # core/filters/and
    t = add(t, 'core/filters/and', 'rulings', '- %s (class: MANAGER, no owner words) (record: "%s"); here: the symmetry sentence qualified (WHOLE, or no point in the left operand) and the `&` pair printed' % (D, TM))
    t = add(t, 'core/filters/and', 'readings', '- `&` is symmetric for whether a program holds only in WHOLE or without a point `::` in the left operand: a rejection by Q crosses P\'s point (review r150 EXAMPLES-2, GENFORM-3; the manager\'s reading) — SUPPORTED as run (%s AND150: the lines "A point in the left operand" and "The operands swapped", `&` emulated by a callout judging the right operand whole on the stretch, libpcre2).' % EV)
    t = add(t, 'core/filters/and', 'evidence', '%s AND150' % EV)
    t = add(t, 'core/filters/and', 'history', HIST + 'the symmetry bullet until then: "`&` is symmetric for whether a program holds and left to right for what is reported: ..."; now qualified "(in WHOLE, or without a point `::` in the left operand ...)"; the two lines added (EXAMPLES-2, GENFORM-3).')
    # optional-general: GENFORM-6, GENFORM-7
    og = 'core/conditions/form/optional-general'
    t = add(t, og, 'readings', '- the domain pattern keeps the pattern\'s own control (the point `::`, atomic, possessive), only its conditions removed (review r150 GENFORM-6; the manager\'s reading) — SUPPORTED as run (%s DOMAIN150: every path, every start, subjects to length 5 over `1qxa`: with the point the domain of h is empty, with `..` it is `q`; the line "A point in the domain pattern" re-run through libpcre2). Atomic already behaves so (`(?>1|1(?<h>1))?x`, domain empty).' % EV)
    t = add(t, og, 'readings', '- "in some match" is over PATHS (core/model/match): a label set only on a later path counts (review r150 GENFORM-7; the manager\'s reading, the ruled sentence kept) — SUPPORTED as run (%s DOMAIN150: `/(?:1|(?<h>1))?x/` reports h unset on `1x`, yet a path sets h = `1`).' % EV)
    t = add(t, og, 'history', HIST + 'the DOMAIN PATTERN bullet gains "The pattern\'s own control stays ...: only its conditions are removed" (GENFORM-6) and the absent-domain bullet "a match is a path" (GENFORM-7, DOC); the line "A point in the domain pattern" added. Both told with point-scope.')
    # default-set: predfold1202g's note
    t = add(t, 'core/modules/default-set', 'readings', '- a program\'s own binding or parameter named like a name `{*} := pcrec` brings (`date :=`, a parameter `text`) hides it by the shadow rule, legal and not the two-spreads error; `pcrec.label.hidden` only where a label is hidden (the manager\'s reading, from lane predfold1202g\'s report R2 note; no program renamed) — SUPPORTED as consistent (%s SHADOW150: every printed program binding a family name, or a head taking such a parameter, uses no member of that family through the name).' % EV)
    t = add(t, 'core/modules/default-set', 'history', HIST + 'the bullet "A program\'s own binding or parameter named like a name the line brings ... hides it" added (brief predfix150 item 4).')
    # map/access: the OBSERVATION
    t = add(t, 'core/modules/map/access', 'rulings', '- %s (class: OBSERVATION) %s (record: "%s"); decided by index-by-kind (on a pattern `[k]` selects among its alternatives); it corrects the manager\'s remark that sort is written over `{/a/, /ab/}`; cited, no meaning moved here (the readings: lib/structural/sort)' % (D, WO, TO))
    t = add(t, 'core/modules/map/access', 'history', '- %s (lane predfix150; record "%s"): citation only, no meaning moved.' % (D, TO))
    return t

def lib(t):
    s = 'lib/structural/sort'
    t = add(t, s, 'rulings', '- %s (class: DISCUSSION) %s (record: "%s"); nothing ruled: `sort_length` a placeholder for his earlier "terser sort function" (`sort` with `by := "length"`, `order := "desc"`); cited, no meaning moved' % (D, WD, TD))
    t = add(t, s, 'rulings', '- %s (class: OBSERVATION) %s (record: "%s"); decided by index-by-kind; the manager\'s remark corrected: a pattern where an array is expected is the array of its top-level alternatives, so the spelling sorts `/a|ab/` itself (`by := "length"`, `order := "desc"`), then `:: "c"`' % (D, WO, TO))
    t = add(t, s, 'readings', '- only the TOP level counts: `/a|ab/` is an array of two, `/(?:a|ab)/` and `/x(?:a|ab)/` arrays of one (the manager\'s reading, the OBSERVATION entry) — SUPPORTED as run (%s SORT150: a top-level splitter over rx text, the parts\' alternation answers as the whole through libpcre2).' % EV)
    t = add(t, s, 'readings', '- reordering rx-text alternatives that hold numbered groups renumbers them, so a sort over rx text reads its labels by name only (the manager\'s reading, the OBSERVATION entry) — SUPPORTED as run (%s SORT150: `(a)x|(b)y` reordered to `(b)y|(a)x`, group 1 on `by` moves from unset to `b`; the named form keeps its names).' % EV)
    t = add(t, s, 'evidence', '%s SORT150' % EV) if re.search(r'^evidence:', t[slice(*span(t, s))], re.M) else t
    t = add(t, s, 'history', '- %s (lane predfix150; records "%s" and "%s"): the bullet "A pattern given where an array is expected is the array of its TOP-LEVEL alternatives ..." added, the two readings marked and run.' % (D, TD, TO))
    t = add(t, 'lib/builtin/enumerate', 'history', HIST + 'three array displays wrote `..` as an elision, now the sequence operator: `…` per the elision convention (EXAMPLES-4).')
    return t

def parked(t):
    a = 'parked/ideas/atomic'
    t = add(t, a, 'readings', '- the cut-scope ladder (possessive and atomic < `(*THEN)` < `(*PRUNE)` < `(*SKIP)`/`::` < `(*COMMIT)`) is PCRE2\'s documented order of the verbs (review r150 GENFORM-9) — UNTESTED (a table, no run); in Raku `:`/`::`/`:::` are the atom, alternation and rule cuts, his remembered `::` the THEN rung — SUSPECTED (from knowledge, not run).')
    t = add(t, a, 'history', HIST + 'status date 2026-11-19 to 2026-12-02; "Atomic stays here as it was" became "Atomic itself is in the language; the other verbs stay here" (RULING-5, `(*THEN)` named), the colon run marked the manager\'s reading (RULING-2); the cut-scope ladder table with its trigger and the Raku difference (GENFORM-9, PLAN).')
    new = ('\n## parked/ideas/skip-fail — "Y except inside X": the skip-fail idiom as a library name\n'
           'slugs: none\nrulings:\nrejected:\nreadings:\n'
           '- `X :: !^"" | Y` is PCRE\'s skip-fail idiom `X(*SKIP)(*FAIL)|Y` and needs nothing new (review r150 GENFORM-1\'s unlock) — SUPPORTED as run (%s SKIPFAIL150: `/"[^"]*"/ :: !^"" | /\\w+/`, as `"[^"]*"(*SKIP)(?!)|\\w+`, FIND-ALL `"ab" cd "e" f` [`cd`@5, `f`@12]: words outside quotes, through libpcre2).\n'
           'evidence: %s SKIPFAIL150\n'
           'history:\n'
           '%snew parked piece from EXAMPLES-1 + GENFORM-1, disposed "PLAN the skip-fail idiom (\\"Y except inside X\\") as a parked library candidate with its trigger"; trigger as proposed (a program asking for "not inside quotes/comments").\n') % (EV, EV, HIST)
    assert '## parked/ideas/skip-fail' not in t
    t = t.rstrip('\n') + '\n' + new
    return t

def main():
    for f, fn in (('core_details.md', core), ('library_details.md', lib), ('parked_details.md', parked)):
        p = os.path.join(DP, f); t = open(p, encoding='utf-8').read()
        open(p, 'w', encoding='utf-8').write(fn(t)); print('details_fold.py: %s done' % f)
if __name__ == '__main__': main()

#!/usr/bin/env python3
r"""fold4.py -- lane predfix150's edits for R-3 (colon-lexing RULED, all three rules) and the citation of the
manager's entry "point-scope applied to `|`" (R-2's content), base and details, run once after fold3.py.
Run from the worktree root: python3 -I -B <this file>
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from details_fold import DP, D, EV, add, rep  # noqa: E402
TC = "2026-12-02 OWNER RULING — colon-lexing: agree with the three rules"
TA = "2026-12-02 MANAGER — point-scope applied to `|`: a point is confined to its alternative (reading, told)"
WC = '"colon-lexing: agree with three rules."'
HC = '- %s (lane predfix150, R-3 of its rulings file; record "%s"): ' % (D, TC)
HA = '- %s (lane predfix150, R-3 of its rulings file; record "%s"): ' % (D, TA)
def once(t, a, b):
    assert t.count(a) == 1, a[:70]; return t.replace(a, b)

def base(t):
    assert 'nothing before the point' not in t, 'already folded'
    t = once(t, "  compile error; `A?::B` is `A`, `?:`, `:`, `B`, an error naming `(A?) :: B` (readings; colon-lexing open).",
                "  compile error (readings); a `?` before `::` is `?` then `::`, `x?::y` (ruled, colon-lexing).")
    t = once(t, "; `A?::B`, read `?:` then `:` (it names `(A?) :: B`; a reading, colon-lexing open)",
                "; a `::` beginning an operand, \"nothing before the point\" (ruled, colon-lexing)")
    t = once(t, "  date's `month` part alone (the run in the details entry); to adjust later if it proves problematic (his words).\n",
                "  date's `month` part alone (the run in the details entry); to adjust later if it proves problematic (his words).\n"
                "  Beside it the extra colon (`(date.month::\"12\")` for `(date.month: \"12\")`): no rule but the can-never-match\n"
                "  warning where decidable (ruled, colon-lexing).\n")
    t = once(t, "- A bare `(*SKIP)` in rx text is admitted with the same meaning (core/patterns/literals), acting within its literal\n"
                "  (a reading); `(*COMMIT)`,\n  `(*PRUNE)` and the rest stay parked (parked/ideas/atomic).\n",
                "- A bare `(*SKIP)` in rx text is admitted with the same meaning (core/patterns/literals), acting within its literal\n"
                "  (a reading); `(*COMMIT)`, `(*PRUNE)` and the rest stay parked (parked/ideas/atomic).\n"
                "- Ruled (colon-lexing): `x?::y` is `x?` then the point; a `::` beginning an operand is a compile error, \"nothing\n"
                "  before the point\" (core/diagnostics/errors).\n")
    t = once(t, "- Entering an alternation resets the labels inside it (core/labels/one-rule).\n",
                "- Entering an alternation resets the labels inside it (core/labels/one-rule).\n"
                "- A point `::` inside an alternative acts only within it: when it fires that alternative fails at this start and\n"
                "  the next is tried, no skip (the manager's reading of point-scope, core/patterns/no-go-back).\n")
    return t

def det(t):
    assert TC not in t, 'already folded'
    p, n, e, s, a = 'core/operators/precedence', 'core/patterns/no-go-back', 'core/diagnostics/errors', 'core/patterns/sequence', 'core/patterns/alternation'
    for tag, here in ((p, 'rule (1): a `?` before `::` lexes as the quantifier then the point (a one-character look-ahead in the longest-first lexer; no legal program loses, nothing outside rx text begins with a single colon)'),
                      (n, 'rules (1) and (3): `x?::y` is `x?` then the point; a `::` beginning an operand is a compile error'),
                      (e, 'rule (3): a `::` beginning an operand is a compile error, "nothing before the point"'),
                      (s, 'rule (2), stated here beside the dropped dot: the extra-colon slip gets no rule beyond the can-never-match warning')):
        t = add(t, tag, 'rulings', '- %s %s (record: "%s"); here: %s.' % (D, WC, TC, here))
    t = add(t, p, 'rejected', '- `A?::B` read `A`, `?:`, `:`, `B` under plain longest-first, a compile error naming `(A?) :: B` (review r150 RULING-3, GENFORM-8; this lane\'s first reading) — by owner ruling — colon-lexing: `?` before `::` is `?` then `::`.')
    t = add(t, p, 'readings', '- the ruled look-ahead: `x?::y` lexes `x`, `?`, `::`, `y`; `x?:y` (no second colon) still lexes `?:`; `+?::`, `??::`, `*?::` lex the lazy quantifier then `::` — SUPPORTED as consistent (%s LEX150).' % EV)
    for tag in (p, n, e, s):
        t = add(t, tag, 'history', HC + 'the ruling folded.' + (' The tokens bullet until then: "compile error; `A?::B` is `A`, `?:`, `:`, `B`, an error naming `(A?) :: B` (readings; colon-lexing open)."' if tag == p else
                                                         ' The errors row\'s clause until then: "`A?::B`, read `?:` then `:` (it names `(A?) :: B`; a reading, colon-lexing open)".' if tag == e else ''))
    for tag in (n, a):
        t = add(t, tag, 'rulings', '- %s (class: MANAGER, no owner words) (record: "%s"); here: a point inside an alternative is confined to it, `A :: B | C` is `(A :: B) | C`; the skip-fail idiom not expressible (parked/ideas/skip-fail).' % (D, TA))
    t = add(t, a, 'readings', '- a point inside an alternative acts only within it (the manager\'s reading of point-scope) — SUPPORTED as run (%s NOGOBACK150, the line "A later alternative" in core/patterns/no-go-back).' % EV)
    t = add(t, a, 'history', HA + 'one bullet: a point inside an alternative is confined.')
    return t

for nm, f in (('core', base), ('core_details', det)):
    pth = os.path.join(DP, nm + '.md'); t = open(pth, encoding='utf-8').read(); open(pth, 'w', encoding='utf-8').write(f(t))
print('fold4: done')

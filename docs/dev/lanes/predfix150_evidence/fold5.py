#!/usr/bin/env python3
r"""fold5.py -- lane predfix150's edits for R-4: how point-scope (confined) applies to a `(*SKIP)` written inside rx
text, stated as a marked manager's reading with its runs (libpcre2), the open question slugged rx-skip-scope.
Run once after fold4.py, from the worktree root: python3 -I -B <this file>
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from details_fold import DP, D, EV, add  # noqa: E402
H = '- %s (lane predfix150, R-4 of its rulings file; the manager\'s request, no record entry): ' % D
def once(t, a, b):
    assert t.count(a) == 1, a[:70]; return t.replace(a, b)
OLD_B = ("- A bare `(*SKIP)` in rx text is admitted with the same meaning (core/patterns/literals), acting within its literal\n"
         "  (a reading); `(*COMMIT)`, `(*PRUNE)` and the rest stay parked (parked/ideas/atomic).\n")
NEW_B = ("- A bare `(*SKIP)` in rx text is admitted with the same meaning (core/patterns/literals), acting within its literal:\n"
         "  inside it PCRE's own, the literal's whole pattern its scope, its own `|` not confining it; the literal, an operand,\n"
         "  confines it at its edge (the manager's reading; rx-skip-scope open). So `/\"[^\"]*\"(*SKIP)(*FAIL)|\\w+/` alone,\n"
         "  FIND-ALL `say \"hello world\" now` [`say`@0, `now`@18]; `/\"[^\"]*\"(*SKIP)(?!)|\\w+/ | \"x\"` finds every word.\n"
         "  `(*COMMIT)`, `(*PRUNE)` and the rest stay parked (parked/ideas/atomic).\n")
def base(t):
    return once(t, OLD_B, NEW_B)
def parked(t):
    return once(t, "finds the words outside quotes, the point\n  acting within its literal, on the literal's own alternatives (the run: the details entry).",
                   "finds the words outside quotes, the point\n  acting within its literal, on the literal's own alternatives (the run: the details entry), the literal the whole\n  program: as an operand it is confined at its edge (core/patterns/no-go-back; rx-skip-scope open).")
def det(t):
    n = 'core/patterns/no-go-back'
    t = add(t, n, 'readings', '- a bare `(*SKIP)` in rx text keeps PCRE\'s own scope inside its literal (the literal\'s whole pattern; the literal\'s own `|` does not confine it) and is confined at the literal\'s edge when the literal is an operand (the manager\'s reading asked by R-4; the record states only "the same meaning" and the point-scope rule; rx-skip-scope OPEN) — SUPPORTED as run (%s RXSKIP150, libpcre2 under no-auto-possess/no-start-optimize and default options, equal): `/"[^"]*"(*SKIP)(*FAIL)|\\w+/` FIND-ALL `say "hello world" now` [`say`@0, `now`@18]; the literal as a `|` operand (`/"[^"]*"(*SKIP)(?!)|\\w+/ | "x"`, a subroutine call) [`say`@0, `hello`@5, `world`@11, `now`@18]; "the same meaning" read with the `|` reading inside rx text (the literal\'s first alternative a subroutine) also [`say`@0, `hello`@5, `world`@11, `now`@18], PCRE\'s idiom broken; spliced globally [`say`@0, `now`@18].' % EV)
    t = add(t, n, 'history', H + 'the rx-text bullet until then: "A bare `(*SKIP)` in rx text is admitted with the same meaning (core/patterns/literals), acting within its literal (a reading); `(*COMMIT)`, `(*PRUNE)` and the rest stay parked (parked/ideas/atomic)."')
    return t
def pdet(t):
    s = 'parked/ideas/skip-fail'
    t = add(t, s, 'history', H + 'the bullet states the literal is the whole program; as an operand it is confined at its edge (rx-skip-scope open).')
    return t
for nm, f in (('core', base), ('parked', parked), ('core_details', det), ('parked_details', pdet)):
    pth = os.path.join(DP, nm + '.md'); t = open(pth, encoding='utf-8').read(); open(pth, 'w', encoding='utf-8').write(f(t))
print('fold5: done')

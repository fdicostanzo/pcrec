#!/usr/bin/env python3
r"""details_fold2.py -- lane predfix150's DETAILS edits for R-1 (point-scope RULED: confined), run once after
fold2.py: the ruling cited at all six tags of its record entry, slug point-scope on core/patterns/no-go-back, the
attempt-wide/global readings that details_fold.py added moved to `rejected:` (by owner ruling), the confined readings
added. Run from the worktree root: python3 -I -B <this file>
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from details_fold import DP, D, REV, EV, TM, span, add, rep  # noqa: E402
TP = "2026-12-02 OWNER RULING — point-scope: confined (a `::` acts only within the operand it is written in)"
WP = '"Point scope: confined How would it be affected: (A :: B) & C"'
HP = '- %s (lane predfix150, R-1 of its rulings file; record "%s"): ' % (D, TP)
def ruling(t, tag, here):
    return add(t, tag, 'rulings', '- %s %s (record: "%s"); %s' % (D, WP, TP, here))
def drop(t, tag, prefix):
    a, b = span(t, tag); seg = t[a:b]
    ls = seg.split('\n'); k = [i for i, l in enumerate(ls) if l.startswith(prefix)]
    assert len(k) == 1, (tag, prefix[:50]); del ls[k[0]]
    return t[:a] + '\n'.join(ls) + t[b:]

def core(t):
    assert TP not in t, 'already folded'
    n = 'core/patterns/no-go-back'
    t = rep(t, 'slugs: no-go-back\n', 'slugs: no-go-back point-scope\n', n)
    t = ruling(t, n, 'asked as point-scope (review r150 RULING-6, GENFORM-2, -4, -5), answered confined as asked: a point acts only within the operand it is written in; the `(A :: B) & C` question answered by the manager (the point confined to the left operand), at core/filters/and')
    t = rep(t, 'its placements OPEN (point-scope to ASK), the three PCRE-answer lines',
            'its placements OPEN (point-scope to ASK), the three PCRE-answer lines; superseded the same day by point-scope (confined), below', n)
    t = drop(t, n, '- the point cuts every choice made earlier in this attempt')
    t = drop(t, n, '- it cuts on ANY rejection that backtracks across it')
    t = drop(t, n, '- a point inside `^A`/`!^A`, `atomic(…)`')
    t = add(t, n, 'rejected', '- the point cuts every choice made earlier in the ATTEMPT, an enclosing `|`\'s later alternatives included (review r150 EXAMPLES-1, GENFORM-1; folded by this lane from the dispositions, then withdrawn) — by owner ruling — point-scope (confined; the `|` operand by the manager\'s reading): spliced globally `"a" :: "c" | "ab"` WHOLE `ab` FAILS / SEARCHED `xab` FAILS / FIND-ALL `ab ac` [`ac`@3] (libpcre2, `a(*SKIP)c|ab`), printed in the line "A later alternative" as the rejected form.')
    t = add(t, n, 'rejected', '- a rejection by a later `&` operand crossing the point and skipping the search (review r150 EXAMPLES-2, GENFORM-3) — by owner ruling — point-scope: the point is confined to the left operand, so C\'s rejection fails that start with no skip (the record\'s run; core/filters/and\'s table, its global row).')
    t = add(t, n, 'rejected', '- GLOBAL placements, a point acting on the enclosing attempt from inside a lookaround, `atomic(…)`, a loop pass, a binding or an argument (review r150 GENFORM-2, -4, -5; the lines this lane printed first as "PCRE\'s answer; scope open") — by owner ruling — point-scope (confined). Their global answers, libpcre2: "In a loop" `(?:\\w(*SKIP))+x` FIND-ALL `aax bx` [] (confined [`aax`@0, `bx`@4], as without the point); "Inside atomic" `(?>\\w\\w(*SKIP))c` SEARCHED `abbc` `bbc`@1 (a completed atomic part, the same confined); `x(?!(?:a|ab)(*SKIP)c)` SEARCHED `xabc` `x`@0; `(?:x(?=(?:a|ab)(*SKIP)c)|.)` `b`@2 (confined `x`@0); `p | /abc/` WHOLE `abc` FAILS (confined HOLDS).')
    t = add(t, n, 'readings', '- point-scope (confined) is emulated as a PCRE subroutine call: the operand is a `(?(DEFINE)(?<p>…))` group used as `(?&p)`, where PCRE confines a `(*SKIP)` that fires: the call fails at this start, no skip (the record\'s method, scratch andpoint_run.py) — SUPPORTED as run (%s NOGOBACK150: "A binding", "A later alternative"; the global splice printed beside each).' % EV)
    t = add(t, n, 'readings', '- an operand of `|` confines a point like an operand of `&` (the lane\'s reading of R-1, by `&`\'s answer and the array lift; asked of the manager) — SUPPORTED as run of the reading (%s NOGOBACK150, the line "A later alternative"); consequence: the skip-fail idiom is not spelled `X :: !^"" | Y` (parked/ideas/skip-fail).' % EV)
    t = add(t, n, 'readings', '- two points written in one sequence: the later point passed decides where the search resumes (review r150 GENFORM-5) — SUPPORTED as run (%s NOGOBACK150, the line "Two points": `\\w(*SKIP)\\w(*SKIP)c` and its first-point control).' % EV)
    t = add(t, n, 'readings', '- a bare `(*SKIP)` in rx text acts within its literal (the lane\'s reading of R-1: a literal is an operand) — UNTESTED beyond one literal at the top (%s SKIPFAIL150).' % EV)
    t = add(t, n, 'history', HP + 'the statement until then (this lane\'s first fold): "`A :: B` is `A .. B` with PCRE\'s `(*SKIP)` at the point: a rejection that backtracks across it retries no earlier choice of the attempt (a reading); a search resumes after it." Now "acting only within the operand it is written in". The bullets "What it cuts" (attempt-wide) and "OPEN (point-scope, asked)" replaced by the ruled bullet; the lines "In a loop" and "Inside atomic" removed (global answers, now `rejected:`); "A later alternative" re-answered confined; "Two points" kept (one sequence, unchanged); "A binding" added (the record\'s `p | /abc/`). Every printed `::` line re-run under no-auto-possess and default options: equal (NOGOBACK150).')
    a = 'core/filters/and'
    t = ruling(t, a, 'his question "(A :: B) & C" answered by the manager: the point confined to the left operand, a rejection by C fails that start, no skip; the symmetry sentence needs no qualification')
    t = drop(t, a, '- `&` is symmetric for whether a program holds only in WHOLE')
    t = add(t, a, 'rejected', '- the symmetry sentence qualified "in WHOLE, or without a point `::` in the left operand" (review r150 EXAMPLES-2, GENFORM-3; folded by this lane from the dispositions, then withdrawn) — by owner ruling — point-scope (confined): with the point confined to its operand the symmetry holds (the record entry\'s run; the table\'s global row is the rejected splice).')
    t = add(t, a, 'readings', '- a point inside an operand is confined to it, so `&` stays symmetric for whether a program holds (the manager\'s reading in the point-scope entry) — SUPPORTED as run (%s AND150: the table, `&` emulated by a callout judging the right operand whole on the stretch, the left operand a subroutine call; compile options no-auto-possess and no-start-optimize: under default options the callout emulation itself reads `c?` as possessive and the no-point row gives SEARCHED `abbc` FAILS, an artefact of the emulation, not an answer).' % EV)
    t = add(t, a, 'history', HP + 'this lane\'s first-fold qualification of the symmetry sentence withdrawn (now `rejected:`); a bullet states the confined point; the two lines "A point in the left operand" / "The operands swapped" replaced by the `(A :: B) & C` table (four rows: confined, swapped, no point, global splice).')
    for tag, here, rd in (
        ('core/operators/bindings', 'a point in a binding\'s body or an argument acts only within it', '- a point in a binding\'s body acts only within the body wherever the name is used — SUPPORTED as run (%s NOGOBACK150, the line "A binding" at core/patterns/no-go-back).' % EV),
        ('core/holes/pattern', 'a hole confines the points of its value', '- a hole\'s value with a point is matched as a called subroutine, not as `(?:X)` (the manager\'s reading of the group form under point-scope) — UNTESTED as a hole (the binding form run: %s NOGOBACK150 "A binding").' % EV),
        ('core/patterns/lookaround', 'a point inside a lookaround acts only within it', '- a point inside a lookaround cuts the lookaround\'s own choices, never the outer search\'s; a negative lookahead tries every inner path its points leave (the manager\'s reading) — SUPPORTED as run (%s LOOK150: the line "A point inside", and `"x" .. !^(/a|ab/ :: "c")` SEARCHED `xabc` `x`@0, the point cutting `ab` inside, as globally).' % EV),
        ('core/patterns/atomic', 'a point inside `atomic(…)` acts only within it', '- a point inside `atomic(…)` that fires fails the atomic part, the alternatives outside it still tried — SUPPORTED as run (%s LOOK150: the line "A point inside"; globally the sibling `"a"` is killed).' % EV)):
        t = ruling(t, tag, here + ' (core/patterns/no-go-back)')
        t = add(t, tag, 'readings', rd)
        t = add(t, tag, 'history', HP + 'the ruling cited; one bullet (or clause) stating the confined point' + ('; the line "A point inside" added.' if tag in ('core/patterns/lookaround', 'core/patterns/atomic') else '.'))
    return t

def parked(t):
    s = 'parked/ideas/skip-fail'
    t = drop(t, s, '- `X :: !^"" | Y` is PCRE\'s skip-fail idiom')
    t = add(t, s, 'readings', '- inside one rx literal the idiom works today, `/"[^"]*"(*SKIP)(?!)|\\w+/` FIND-ALL `"ab" cd "e" f` [`cd`@5, `f`@12]; the language spelling `X :: !^"" | Y` (here `/"[^"]*"/ :: !^"" | /\\w+/`) under point-scope, the point confined to its `|` operand, finds [`ab`@1, `cd`@5, `e`@9, `f`@12], so it is NOT the idiom (the lane\'s reading of the `|` operand) — SUPPORTED as run (%s SKIPFAIL150, libpcre2; the confined form a subroutine call).' % EV)
    t = add(t, s, 'history', HP + 'the statement until then: "A library name for "Y except inside X", PCRE\'s skip-fail idiom `X(*SKIP)(*FAIL)|Y`, written today as `X :: !^"" | Y`."; under point-scope that spelling confines the point, so the piece now says the idiom is written only inside one rx literal.')
    return t

def main():
    for f, fn in (('core_details.md', core), ('parked_details.md', parked)):
        p = os.path.join(DP, f); t = open(p, encoding='utf-8').read()
        open(p, 'w', encoding='utf-8').write(fn(t)); print('details_fold2.py: %s done' % f)
if __name__ == '__main__': main()

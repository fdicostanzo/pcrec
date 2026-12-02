#!/usr/bin/env python3
r"""fold6.py -- lane predfix150's edits for R-5: the new parked piece parked/ideas/skip-over (the owner's discussion of
the skip-fail idiom and his "Log idea."), its details entry with the discussion's FIND-ALL runs, the skip-fail piece
pointed at it, both record entries cited at their tags. Run once after fold5.py, from the worktree root.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from details_fold import DP, D, EV, add  # noqa: E402
TS = '2026-12-02 OWNER DISCUSSION — the skip-fail idiom: "what we\'re missing is the (*fail)"'
TL = '2026-12-02 OWNER — "Log idea." (skip_over parked)'
WS = '"From your example, it seems like what we\'re missing is the (*fail)"'
WL = '"Log idea."'
H = '- %s (lane predfix150, R-5 of its rulings file; records "%s" and "%s"): ' % (D, TS, TL)
def once(t, a, b):
    assert t.count(a) == 1, a[:70]; return t.replace(a, b)
PIECE = '''### "Skip over X": a search-level rule, never start a match inside X   [parked/ideas/skip-over]   parked 2026-12-02
A search-level rule beside the search modes: wherever X matches, step over it; never start a match inside X (`skip_over(X, Y)` a placeholder).
Trigger: the first program that must find something except inside strings, comments or tags.
Source: the owner's discussion of the skip-fail idiom and his "Log idea." (the details entry).
see: parked/ideas/skip-fail core/patterns/no-go-back core/model/modes
- It needs no unconfined point: the search, not a pattern, steps over X, so the reach a confined `::` lacks
  (parked/ideas/skip-fail) is the search's own (an idea, not asked).
- The fail is already in the language: `!^""` is PCRE's `(?!)`, its `(*FAIL)`; with either, PCRE's idiom with a
  global point finds [`say`@0, `now`@18] in `say "hello world" now`, a confined point every word: the reach
  differs, not the fail (the runs: the details entry).
- Its shape (a search mode, a function or a filter), its name and its module are open.
modes: n/a (parked: not in the language)

'''
def parked(t):
    assert '[parked/ideas/skip-over]' not in t, 'already folded'
    i = t.index('### "Y except inside X": the skip-fail idiom'); ks = [x for x in (t.find('\n### ', i + 1), t.find('\n## ', i + 1)) if x > 0]
    j = min(ks) + 1 if ks else len(t)
    seg = t[i:j]
    if not ks: seg = seg.rstrip('\n') + '\n\n'
    seg = once(seg, 'see: core/patterns/no-go-back core/patterns/lookaround/ahead', 'see: core/patterns/no-go-back core/patterns/lookaround/ahead parked/ideas/skip-over')
    seg = once(seg, 'modes: n/a (parked: not in the language)', '- The reach could come from the search instead of a verb: parked/ideas/skip-over.\nmodes: n/a (parked: not in the language)')
    out = t[:i] + seg + PIECE + t[j:]
    return out.rstrip('\n') + '\n' if not ks else out
DET = '''## parked/ideas/skip-over — "Skip over X": a search-level rule, never start a match inside X
slugs: none
rulings:
- %(D)s %(WS)s (record: "%(TS)s"); here: the manager's proposed reframing, a search-level rule (an IDEA, not asked).
- %(D)s %(WL)s (record: "%(TL)s"); here: parked, with the trigger above.
rejected:
readings:
- the discussion's runs (libpcre2 via ctypes, no-auto-possess + no-start-optimize; re-run by this lane under both option sets, equal), FIND-ALL `say "hello world" now`: with a global point, `/"[^"]*"(*SKIP)(*FAIL)|\\w+/` and `/"[^"]*"(*SKIP)(?!)|\\w+/` both [`say`@0, `now`@18]; confined (a called subroutine), both [`say`@0, `hello`@5, `world`@11, `now`@18]: the fail present, the reach different — SUPPORTED as run (%(EV)s SKIPOVER150).
evidence: %(EV)s SKIPOVER150
history:
%(H)sthe piece added.

''' 
def pdet(t):
    i = t.index('## parked/ideas/skip-fail — '); j = t.find('\n## ', i + 1); j = j + 1 if j > 0 else len(t)
    new = DET % dict(D=D, WS=WS, WL=WL, TS=TS, TL=TL, EV=EV, H=H)
    if j == len(t): t = t.rstrip('\n') + '\n\n' + new.rstrip('\n') + '\n'
    else: t = t[:j] + new + t[j:]
    t = add(t, 'parked/ideas/atomic', 'rulings', '- %s %s (record: "%s"); here: the fail is in the language, the reach differs; the search-level reframing parked as parked/ideas/skip-over.' % (D, WS, TS))
    t = add(t, 'parked/ideas/atomic', 'rulings', '- %s %s (record: "%s"); here: the reframing parked as parked/ideas/skip-over, not a verb on this ladder.' % (D, WL, TL))
    t = add(t, 'parked/ideas/skip-fail', 'history', H + 'a bullet points at parked/ideas/skip-over; see: gains it.')
    return t
def cdet(t):
    return add(t, 'core/patterns/no-go-back', 'rulings', '- %s %s (record: "%s"); here: the fail is in the language (`!^""`, PCRE\'s `(?!)`); a confined point lacks the reach, a search-level rule parked (parked/ideas/skip-over).' % (D, WS, TS))
for nm, f in (('parked', parked), ('parked_details', pdet), ('core_details', cdet)):
    pth = os.path.join(DP, nm + '.md'); t = f(open(pth, encoding='utf-8').read())  # computed BEFORE the file is opened for writing
    open(pth, 'w', encoding='utf-8').write(t)
print('fold6: done')

# tests/lookaround/d27_restart/reach_r219.gen.py -- tests/lib/p2gen.py SPEC for reach_r219.rxt.
# Regenerate: python3 tests/lib/p2gen.py tests/lookaround/d27_restart/reach_r219.gen.py \
#                 > tests/lookaround/d27_restart/reach_r219.rxt
HEAD = '''# tests/lookaround/d27_restart/reach_r219.rxt -- REACH supplement to the D27 restart corpus.
# Derived from review r219's REACH findings (docs/dev/reviews/2026-12-11-r219-rd27code.md):
# code-aware, NOT part of the D27 blind corpus (the six sibling files stay as the blind
# author wrote them). Every expectation is libpcre2 10.46's (tests/lib/p2gen.py) and, where
# python re can express the pattern, python re's (checked at authoring, 0 disagreements).
# Groups: (1) cases that reach the primed NEXT handoff reseed 3d-B admitted, incl. the K=-1
# pattern; (2) negative-lookbehind cases a stale-s0 landing (reseed skipped, empty past)
# answers WRONG; (3) start-offset cases a past-forgetting matcher answers WRONG.
# Not coverable here (r219): the K=-2 site (?<=ab)(?=c) and primed run-pinned reach on no
# subject over {a,b,c} to length 7, so they get no case; the plan row names the trigger.
'''
F = 'lookaround'
BLOCKS = [
 # (1) reach: primed NEXT handoff reseed
 dict(c='reach: handoff reseed, alternation lookbehind.', p='(?<=a|bc)c', f=F, s=['cac'], mg=['cac'], po=1),
 dict(c='reach: K=-1, the one reachable negative-K primed reseed.', p='(?<=b)a+(?<=ba)c', f=F, s=['baabac'], mg=['baabac']),
 dict(c='reach: K=1.', p='b?(?<=ab)c', f=F, s=['cabc'], mg=['cabc']),
 dict(c='reach: lookahead after the lookbehind.', p='(?<=ab)c(?=ab)', f=F, s=['cabcab'], mg=['cabcab']),
 # (2) stale-s0 sensitive: no match is right; an empty-past landing finds one
 dict(c='stale-s0: landing at 5 sees "ab" before it; empty past would match.', p='(?<!ab)c', f=F, s=['abcabc'], mg=['abcabc']),
 dict(c='stale-s0: alternation negative lookbehind.', p='(?<!a|bc)c', f=F, s=['acac'], mg=['acac'], po=1),
 dict(c='stale-s0: consumed b before a negative lookbehind.', p='b(?<!ab)c', f=F, s=['abcabc'], mg=['abcabc']),
 # (3) start-offset: the past before the start decides
 dict(c='past: negative class.', p='(?<![ab])c', f=F, s=[(1, 'ac')]),
 dict(c='past: negative word boundary.', p='(?<!\\bb)a', f='lookaround,assertions', s=[(1, 'ba')]),
 dict(c='past: negative.', p='(?<!a)b', f=F, s=[(1, 'ab')]),
 dict(c='past: negative with a lookahead.', p='(?<!a)b(?!c)', f=F, s=[(1, 'ab')]),
 dict(c='past: negative, two bytes.', p='(?<!ab)c', f=F, s=[(2, 'abc')]),
 dict(c='past: two lookbehinds.', p='(?<=a)(?<=ba)b', f=F, s=[(2, 'bab')]),
 dict(c='past: lookbehind then lookahead.', p='(?<=a)b(?=c)', f=F, s=[(1, 'abc')]),
 dict(c='past: repeat then lookbehind.', p='(?<=b)a+(?<=ba)c', f=F, s=[(1, 'bac')]),
 dict(c='past: class repeat then lookbehind.', p='[ab]+(?<=ba)c', f=F, s=[(1, 'bac')]),
 dict(c='past: star then negative lookbehind.', p='a*(?<!b)c', f=F, s=[(1, 'bc')]),
 dict(c='past: plus then negative lookbehind.', p='a+(?<!aa)b', f=F, s=[(1, 'aab')]),
 dict(c='past: consumed b then negative lookbehind.', p='b(?<!ab)c', f=F, s=[(1, 'abc')]),
 dict(c='past: nested negative lookbehind.', p='(?<!(?<!a)a)b', f=F, s=[(1, 'ab')]),
]

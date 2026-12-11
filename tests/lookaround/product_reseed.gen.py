HEAD='''# tests/lookaround/product_reseed.rxt -- [CHECKERS] U3 step 3d-B THE PRIMED
# RESEED (docs/design/checkers/checkers.md, step 3d, unit 3d-B; lane u3bb): the
# witnesses of a restart on a PRIMED machine whose RESEED decline admits it
# (fact `s0-fresh` holds), each a product whose NEXT row re-seeds through the
# start-index column at a MOVED landing:
#   `state = landing ? <m>_primed_seed_state[<p>_prime_fwd(subject, n,
#   landing) * ncls + cls[subject[landing - 1]]] : s0;`
# then, on a `scalar-plain` loop where a reseeded cell can accept, the loop's
# own top accept statement replayed at the landing (ADMIT's `accept read`).
# run_product_emit.sh compiles every block under `--harness=product
# --engine=dfa` and requires that reseed text in each artifact (REACH).
# Each block names the plant it kills (tests/mech/sabotages):
#   S4483 (S-NEW-6)   the primed reseed writes the ONE-BYTE seed instead;
#   S4484 (S-NEW-11)  the replayed top accept dropped (plain-order loop);
#   S4485 (S-NEW-11b) the replay emitted on every form, reading the plain
#                     table (a by-class loop's end-of-subject bit);
#   S4486 (S-NEW-13)  `pf_emit_ofs_land` keeps the one-byte predicate (no
#                     reseed at a run-pinned landing: `pinned-reach`, the
#                     constructed witnesses `(?<=xy)x(?!ab)ac` and its
#                     bounded twin, primed, `s0-fresh` HOLDS);
#   S4487 (S-NEW-12) and S4488 (C-B2): `(?<!cc)c{8}d`, a column cell that
#                     would head a BOUNDED scan chain (review r208 CONTRACT-2:
#                     precondition (8) binds bounded heads only).
# The last four blocks are K186's fact-FAILS cousins (review r208 ANSWERS-2):
# primed, `s0-fresh` FAILS, a pinned run at offset 0. Before the K186 fix the
# lever REFUSED them (an internal error: the window reply set RE-SEED and no
# row could re-seed); now they must compile, decline the reseed (NEXT
# `memchr[-bounded]`, run_product_emit.sh's DECLINED list: no reseed text) and
# answer libpcre2's.
#
# Run two ways: by test-corpus like every file here (a default compile, the
# VM answers), and by run_product_emit.sh under the levers.
#
# EVERY EXPECTATION WAS PRODUCED BY libpcre2 10.46 (tests/lib/p2gen.py over
# p2probe).
'''
F='lookaround'
BLOCKS=[
 dict(c="S-NEW-6 (`handoff`, K 0, primed one-atom): a moved landing's state is the\ncolumn's cell for the window `item `, never `s1u` (one byte of context).",
      p='(?<!item )done', f=F, s=['item done x item done', 'x item done done', 'done', 'xdone item done'], mg=['done item done done']),
 dict(c="F-3's control (`handoff`, K -4, fact HOLDS): a restart inside the loop's\nreach keeps the in-flight match (`s0-fresh`).",
      p='(?<=YZQW)(?:bYZQW)*[^b]', f=F, s=['YZQWbYZQWx', '?YZQWbYZQWx', 'aYZQWbYZQWbYZQWbx', 'YZQWb'], mg=['YZQWxYZQWbYZQWy']),
 dict(c="S-NEW-11 (`handoff`, K -3, scalar-plain): the landing's reseeded cell\nACCEPTS (`y*` is empty), read only by the replayed top accept.",
      p='(?<=abc)(?<!xabc)y*', f=F, s=['xabccabc', 'xabccabcyy', 'abc', 'xabcxabc', 'cabcyabcyy']),
 dict(c="S-NEW-11b (`handoff`, K -3, by-class): the landing's accept is read after\nthe block, by class; the plain table's bit there is the END bit.",
      p='(?<=abc)\\b', f=F+',assertions', s=['abcbabca', 'abc', 'xabc!', 'abcabc', 'abc abc abc']),
 dict(c="`handoff`, K 0, by-class: fact HOLDS (r201's HAT_RESEED witness, moved).",
      p='(?<=ab)c\\b', f=F+',assertions', s=['acabc', 'abcc abc', 'abcab'], mg=['abc abc']),
 dict(c="S-NEW-13 (`run-pinned`, constructed for `pinned-reach`): the moved\ncandidate landing re-seeds through the column (`(?<=xy)` read there).",
      p='(?<=xy)x(?!ab)ac', f=F, s=['xyxac', 'zxacxyxac', 'xyxabxyxac', 'xac'], mg=['xyxacxyxac']),
 dict(c="S-NEW-13's bounded twin (`run-pinned-bounded`, K 0): its candidate\nlandings and the fall-back.",
      p='(?<=xy)x(?!ab)a[bc]', f=F, s=['xyxac', 'zxacxyxab', 'xaxyxab', 'xyxa'], mg=['xyxabxyxac']),
 dict(c="`run-pinned` (constructed): a longer run behind a two-byte lookbehind.",
      p='(?<=xy)xy/users\\d+', f=F+',classes', s=['xyxy/users12', 'axy/users1xyxy/users9', 'xy/users1'], mg=['xyxy/users1xyxy/users2']),
 dict(c="S-NEW-12 / C-B2 (`handoff`, K 0, a BOUNDED scan chain, review r208\nCONTRACT-2): the column cell for the window `cc` would head the `c{8}`\nchain; precondition (8) trims it (the edge starts one link later).",
      p='(?<!cc)c{8}d', f=F, s=['ccccccccd', 'xccccccccd', 'cccccccccd', 'ccccccccccd', 'cccccccxccccccccd'], mg=['ccccccccdxccccccccd']),
 dict(c="K186 cousin (fact FAILS, `memchr`): must compile; the restart declines.",
      p='(?<!xc)xac(?:xcxac)*w', f=F, s=['xacw', 'xcxacw', 'xacxcxacw', 'zxacxcxacw', 'xcxacxcxacxw'], mg=['xacwxacxcxacw']),
 dict(c="K186 cousin (fact FAILS, `memchr`, a lookahead in the run).",
      p='(?<!xb)x(?!ab)ac(?:xbx(?!ab)ac)*w', f=F, s=['xacw', 'xbxacw', 'xacxbxacw', 'xabxacxbxacw'], mg=['xacwxacxbxacw']),
 dict(c="K186 cousin (fact FAILS, `memchr`, a three-byte lookbehind).",
      p='(?<!xbc)xac(?:xbcxac)*d', f=F, s=['xacd', 'xbcxacd', 'xacxbcxacd', 'zxbcxacxbcxacd'], mg=['xacdxacxbcxacd']),
 dict(c="K186 cousin (fact FAILS, `memchr-bounded`).",
      p='(?<!xc)x(?!ab)a[bc](?:xcx(?!ab)a[bc])*w', f=F, s=['xacw', 'xcxacw', 'xacxcxacw', 'zxacxcxacw', 'xabw'], mg=['xacwxacxcxacw']),
]

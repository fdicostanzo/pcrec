# identity

## Findings

IDENTITY-1 CONFIRMED (doc; the claim is false, the behaviour is by design). docs/dev/known_issues.md K198 "GIVES UP EARLIER: only a pattern whose third and later sweeps read over 1,000,000 branches".
 The late reads are added to the SAME counter as adjacency tests and comparisons (altnf.c `anf_tick`, `r->work`), over all rounds and nested lists of one call, so the trigger is the SUM.
 Witness: identity2/mix_2800_40.pat, 18,730 bytes (2,800 random 3-8 letter words + a 40-rectangle cascade), `GV=1 identity2/onep identity2/mix_2800_40.pat` (dual owner, utf8):
 BASE finishes at 952,262 units and leaves 2,405 branches; SUBJECT stops at 1,005,966 and leaves 2,622. With the late reads counted apart and unlimited (identity2/v/late.c) the whole merge needs 438,984 late reads beside 952,262 other units, and ends in BASE's tree: under half of the 1,000,000 reads the entry names.
 With 20 rectangles (mix_2800_20.pat) the work is 803,582 plus 205,744 late reads: over the limit, stopped at 1,004,786, same trees. So about 20 rectangles beside an ordinary mixed-width list cost 200,000 units; the entry's only built example needs 1,416.
 Both compilers refuse mix_2800_40 later on emitted size (973,607 / 937,103 bytes), so no compile outcome moved here.
 Effort: small. General form: a limit's text must say what shares the counter. Fix: "a pattern whose adjacency work plus the branches its third and later sweeps read passes 1,000,000"; add this witness beside 1,416. Alternative (if the claim is wanted as written): a counter of its own for late reads.

IDENTITY-2 CONFIRMED (maintenance / size, nit): two copies in altnf.c have no effect, and one is described as load-bearing.
 `was` (anf_merge_list) and `anf_own` (called in anf_merge_pass; AnfSeq comment "never written once published; a fold copies first"). Compaction writes br[out] only at out <= i, after br[i] is read; and every element array has one reader of the positions a fold can write (P reads br[i].el[0..k) and S reads from len-s on, both outside the window handed down).
 Variant identity2/v/lean.c (both removed, 11 lines fewer): 0 mismatches over 7,804 patterns of my generator (shapes 0-5, 7), and the same output hash on a 1,000-rectangle cascade. Memory gain small (stair 600: 216 -> 214 MB).
 Removing only the copy (v/noown) is also invisible, so no test can guard it. Fix: remove `was`; for `anf_own` either remove it and state the disjoint-window fact, or keep it and say it is defensive.

IDENTITY-3 CONFIRMED by reading (doc, nit): altnf.c `anf_spent` header "From then on no rule changes anything" is not true. A run already found when the bound passes inside anf_prefix / anf_suffix is still factored (no test between the j loop and the rewrite). Sound; BASE did the same. Fix: "no new fold or run starts". The comparison is also spelled twice (`anf_tick`, `anf_spent`): let anf_tick return !anf_spent(r).

IDENTITY-4 CONFIRMED by reading (doc, nit): the COST paragraph's NOT CHARGED list omits what a late sweep reads outside a pass: the loop over every width 1..maxw and the re-compaction of each width's list, a one-branch width included (anf_merge). So a late sweep costs O(longest branch) uncharged. Small in practice: SUBJECT on a 10 / 500 / 1,400-rectangle cascade beside one 300,000-letter branch takes 881 / 1,530 / 2,796 M instructions (identity2/z_*.pat, --engine=vm, utf8, one run each); BASE's 10-rectangle run hit the 120 s limit.
 The same paragraph has one line far over the file's width ("those two sweeps; ... or passes on row 2 without a").

IDENTITY-5 CONFIRMED (doc, nit): docs/design/alt_normal_form.md §3.3 (r7 SIM-3, lines 440-444) still defines the WORK BOUND as "adjacency calls plus interval comparisons per alternation"; limits.def now adds late-sweep reads. One clause, same change.
 docs/spec: NO hunk needed. tuning.md 2.6 says only that the work is bounded by PCREC_MAX_ALTNF_WORK and the rest stays as written; that is still true.

## PROBED-AND-HELD

- READ side by side, no difference found by reading: windows vs `was` (br[] is overwritten only at out<=i, after its last read), `anf_own` before each fold write, front-open vs kept `A_CAT` (old flatten opens the front only), EMPTY rests/heads, node identity for n==1, bucket chain order, `other` cache (a fold of width v always asks for v's counts first), immediate vs end-of-pass `ph[p]` refresh (the key excludes p). Runs below.

- Own dual (identity2/dual2.c: also digests the input and BASE's trees before and after SUBJECT runs, so a write to a published node shows; compares structure, class `branches`, node identity against the input, and both stamp counts). 0 mismatches, 0 mutations, in every run below.
- (Each shape also had one 300-pattern run per encoding tried, 0 mismatches, not added to the counts below.)
- Shapes R/dual/fuzz.c cannot reach (at most 12 top branches of at most 6 items, small alphabet, no deny flag): own generator identity2/gen.c, one pattern in six with the merge denied, one in six with factoring denied, byte and utf8:
  - 0 dense narrow words: 8,000 patterns, up to 319 branches; 1,861 reached a charged third sweep.
  - 1 shared heads and tails with kept `(?:..)` A_CAT elements at front, middle and back: 8,000 patterns, 44,555 owner calls.
  - 2 branches of up to 1,389 elements with cuts: 1,211 patterns. 3 staircases 70-159 deep, past the split bound 64, both directions: 1,800 patterns, 318 elements.
  - 4 rectangle cascades with interleaved words: 8,000 patterns, 6,583 with charged sweeps. 5 many widths, EMPTY and one-branch widths: 8,000 patterns, 179 branches. 7 nested groups: 8,000 patterns, 33,712 owner calls.
  - 6 wide-class lists, utf8: 6,000 patterns through altcls, plus 40 full compiles (3,782 owner calls, the lowering's merge-only calls included).
  - Highest work in these runs 1,000,001; one call passed the limit and still agreed. Lists above 319 branches: only the 12 word+cascade files (2,800-3,280 branches), where every difference was at the limit.
- Not covered: shape 3 at 4,000 patterns timed out at 100 s (replaced by the 900 x 2 above); no generated lookbehind BODY is rewritten, since altcls does not enter lookarounds (A_LOOK is a leaf; read), `(?<=a|bc)` occurred only as a branch item.
- The generator can see faults (200 patterns per shape, mismatches): front not opened 270, width threshold 3 for 2: 352, hash sum not updated 166, prefix counts never refreshed 7. The speed-only plants S4793, S4813-S4817 give 0, as they should.
- Corpus, altcls only, both encodings: 6,264 patterns, 12,528 cells, 11,630 reached, 2,780 calls, 616 rewritten, 0 mismatches, 0 third sweeps. That agrees with K198 for the corpus; pcrec-bench not run.
- Figures re-run: cascade 1,415 is inside (999,698 units), 1,416 gives up (1,000,102), as K198 says. stair 600: 216 MB, refused by the node limit, as K197 says. BASE's figures and the 153 s / 16 s witness not re-run.
- Style: no dead parameter found; anf_merge is one screen; naming fine.

## End

CRITIC COMPLETE

# Lane neonvd3 report: NEON V design note rev 2.1 (review r212 applied)

## Summary

`docs/design/memfn/neon_v.md` is now rev 2.1 on lane/neonvd3. It answers review r212
(`docs/dev/reviews/2026-12-10-r212-memfn-neonvd2.md`) by id. A new "§R2.1" block at the top maps every id to its
section, and each change is also made in place, marked `[r212 <id>]`. Counts: 46 consolidated findings (50 ids
including the aliases N0E-6 = P1-3, N0E-7 = P1-1, N2-7 = N34-7, N2-2 = P1-7) plus C-3. All are answered as ruled.
Nothing is argued instead of applied. The eight RULING decisions (N1-2, N1-3, N34-1, N34-2, N34-3, N0E-1, P1, Q-7)
are applied exactly. Every changed measurement or check rule was drilled before it went into the note. The drill
scripts and their outputs are committed in `docs/design/memfn/neon_v/`. window_split.md §9 now reads "vform calls
it". It also carries two small §9 text fixes r212 asked for (N1-5: W14's first sentence marked as superseded;
N1-10: Goal 2's count includes N1's window_span.c comment edit). Design only: nothing under memfn/src, src, cli,
lib or tests was edited.

What the rev 2.1 rules say:
- The N0 arm64 rules are in §8.4, rules 1-7. They cover: the no-needs compiler control; admission's floor cell;
  "no level: SKIPPED, counted"; needs-suffice at the floor plus each enabled need; a cell that renders every G2
  generator's marked text; per-family floors; and stamp uniqueness. With them, N0's Mac gate is reachable at N0.
- N0's FIRST commit is a single diff primitive that works on both boxes (N0E-6).
- The c6n clauses are in §6.3: TRIGGER as max(V-N/H64, V-N/V-body); RE-TIME extended to real-site cells above
  TRIGGER; FIRES, fail-closed; POPULATION; NARROW-OR-BLOCK, first match; and ACCEPTANCE, which requires a
  real-site WIN.
- The V level table gains a deny column, which is the deny's read site (N2-6).
- ARV-11 serves V only. vany's served-ness is its own `vany_levels` (N1-2).
- Each level's row spells every op in full, and G-4 (b) is widened. It reads 10 at the base, so it can fail
  (N1-3).
- The §7 spec hunks are listed sentence by sentence (N2-2/P1-7, N34-9 iff).
- P1's request text is in §3.8, and its check half moves to N2.

## Premise

- `git -C worktrees/neonvd3 rev-parse HEAD` = `1d059ce10eb4df4e5d32c7a276c9e62ab51eefa8` (the brief's 1d059ce10):
  HOLDS.
- The r212 review has a RULING section (`## RULING (kit manager, 2026-12-10)`): HOLDS.
- neon_v.md's header said rev 2 ("STATUS: PROPOSED, rev 2 (lane neonvd2 ..."): HOLDS.
- Cites to the kit code are fe541e182's. The review says that code did not move during the round. This branch's
  memfn/src is what the drills read, through cards.py.
- D204 add. 1 and D147 add. 8.1 are NOT in this branch's `docs/dev/decisions.md`: `grep -n "D204"` shows only the
  D204 heading, and there is no "8.1". I took both from the rulings file (R-1, R-2), as the note states in §R2.1.

## By-id answers

Every id is answered as ruled. The full map is the note's §R2.1. The decisions, each with where it lives:
- N1-2: §4.3 "Scope, ruled". ARV-11 serves the V form only. vany's and vrun's `ops_of` and `mfind_simd` stay
  where they are. §4.7 adds `vany_levels`, vany's own declared form fact. window_split.md §9 is corrected.
- N1-3: §4.3 "The op list, ruled". Three groups: the two-form vocabulary (type, set1, load, and, or, cmpeq,
  movemask); x86's width-dependent ops; NEON's own ops. Every op is a whole-spelling cell, with no fragment
  composition. G-4 (b) is widened, and its grep reads 10 at the base.
- N34-1, N34-2, N34-3: §6.3's clause list. Each is drilled (§13 item 10).
- N0E-1: §8.4 rules 1-3. Drilled with gcc-16 (§13 item 11). N0's Mac gate is reachable at N0, so it stays with
  N0 and does not move to N2.
- P1: §3.8 "The request, as main lands it" gives the comment text and the gate. The check half moves to N2 (§2,
  §8.4, §11).
- Q-7: §12, answered (R-2). G-3, §6.5 and the timing row are updated, and the "owed under NO" branch is dropped.

Choices this lane had to make inside a ruling (applied, not argued):
1. N1-3. The ruling says "each level's row spells EVERY op it uses" and also "the op list is the note's own
   two-form rule". I read these together this way: the two-form rule names the shared vocabulary, which includes
   cmpeq and movemask, and every other op the writers use is also a cell. That includes NEON's tbl ops, which have
   one width only. As a result window_vform.c spells no intrinsic at all, and G-4 (b) can test exactly that. The
   other reading would leave NEON's single-width ops as literals in `vs_tbl_b`. The kit manager may prefer that,
   and it would be a one-line change in §4.3 and G-4 (b).
2. N34-3. "NARROW if the narrowed row re-measures 0 LOSS at the scan site, else BLOCK" is applied with one added
   condition: a narrowing must leave at least one real site served. Without it, a LOSS at all three real sites
   (all at k 31) would be "confined to one k" and would narrow the level away rather than block it. Drill G''
   covers this case and reads BLOCK.
3. N0E-3. The fix is not a level -> generator table. The needs-suffice cell renders EVERY G2 generator's text
   (vrun/mfind's and V's) using their own markers, and compiles whatever the kit rendered for each level. No
   table says which form serves which level (§4.8 is still unbuilt), and a level that no generator renders a
   helper for is still a MISMATCH.
4. N34-1 / N34-5. A trigger re-time that is NOT-RUN or NOISE counts as FIRES (fail closed, like C6's standing
   LOSS). An unread real-site cell blocks ACCEPTANCE.

## Drills

All commands were run on the Mac. Outputs are committed in `docs/design/memfn/neon_v/`.

- `python3 -I -B docs/design/memfn/neon_v/c6n_drill.py $W` (rc 0; output `neon_v/c6n_drill_run.txt`). It imports
  C6's own `c6_arm`/`c6_pass`/`c6_cell`/`c6_decide`/`c6_owes` from cards.py (rule sha 9a2875a6bf089837). Last line:
  `c6n_drill: 19 drills, 0 failed; drill B after the arms: NOT ACCEPTED: trigger FIRES at 8 real-site cell(s); no real-site WIN (4 WIN(s), all synthetic); drill G: NARROWED -> ACCEPTED (8 real-site WIN)`
  - N34-1, RE-TIME on a 1.06 real-site TIE FIRES: `ok    N34-1 c6n RE-TIME on the same cell: OWES` and
    `ok    N34-1 the 1.06 TIE, re-time reproduces 1.06: FIRES`. For comparison, C6's own rule:
    `N34-1 C6's own RE-TIME on a 1.06 real-site cell (reading TIE): NO RE-TIME`.
  - N34-2, drill B (1.06 at every real site) does NOT accept:
    `ok    drill B under N34-2, after arm 1 (window sites untouched): NOT ACCEPTED: trigger FIRES at 8 real-site cell(s); no real-site WIN (4 WIN(s), all synthetic)`.
    C6's own verdict on the same record is `NO LOSS` (W/T/L 4/28/0).
  - N34-3, drill G (1.17 at the scan site) takes the first match:
    `ok    drill G N34-3 first match, no re-measure yet: NARROW (role scan; re-measure owed)`, then
    `ok    drill G N34-3 first match, narrowed row re-measured: NARROWED -> ACCEPTED (8 real-site WIN)`. G' and G''
    read BLOCK.
  - Also drilled: N34-6 drill H `FIRES at 12`; N34-5 a NOISE real-site cell is `not fired` and blocks acceptance.
    Drill A (the design's own prediction, using the n34 lens's assumed 0.95 at the window sites) reads NOT
    ACCEPTED both before and after arm 1. That result is the reason for the new Q-9.
  - The first run read 18 of 19. G'' (a LOSS in both roles) came out as "NARROW (k 31)". That exposed the
    narrowing gap described under choice 2 above. I fixed the rule, not the expectation.
- `TMPDIR=$S/tmp bash docs/design/memfn/neon_v/n0_drill.sh $S/n0` (gcc-16 16.2.0, rc 0; output
  `neon_v/n0_drill_run.txt`). Last line:
  `n0_drill: 7 drills, 0 failed; the needs-'' plant reads: RED (inlining failed in call to 'always_inline' 'vminvq_u8')`.
  The N0E-2 plant (empty needs on the arm64 row) goes RED:
  `ok    (3) PLANT needs '' on the arm64 row: -march=armv8-a+nosimd: RED  [want: RED]`. Rev 2's rule under the same
  plant stays GREEN, i.e. it is blind: `(3) rev 2's rule under the same plant: -march=armv8-a alone (blind): GREEN`.
  The no-needs compiler control `-march=armv8-a+nosimd+simd` vs `-march=armv8-a` reads EQUAL. With empty features
  it reads MISMATCH (2 macros).
- Other checks run on this branch: `bash tests/plan_lint/run_plan_lint.sh` passed (checks failed: 0);
  `bash scripts/check_claudemd_size.sh --all` reported 440 files within limits.
  `bash tests/spec_history/run_spec_history.sh` reads rc 1 with ONE failure, which predates this lane:
  `FAIL: [cites] registry: line-number citation(s) ... docs/dev/reviews/2026-12-10-r212-memfn-neonvd2.md:127`. That
  is a line cite in the r212 review file (base commit 1d059ce10). I did not edit it because it is the review's
  text. The fix is for main: rewrite that line cite of registry.md there as `registry.md §6¶8a`.

## Open questions

- Q-9 (new, kit manager): under the ruled ACCEPTANCE, NEON V needs a real-site whole-search WIN of more than 15 %.
  The only whole-search numbers we have are from the scan site, and they are TIEs or losses. Window-site
  whole-search has never been measured. My recommendation is to build nothing for this: the C6-N run answers it,
  and NOT ACCEPTED is an honest outcome. §12 states it so that nobody reads a NO-LOSS run as acceptance.
- The two N1-3 readings (choice 1 above): the kit manager should confirm whether NEON's single-width tbl ops are
  cells, as written, or literals in `vs_tbl_b`.
- Q-1 to Q-5 are unchanged. Q-2 now names N0's stamp rule.
- For main: the pre-existing spec-history red in the r212 review file (Drills above), and §14 F-7 (P1-6's
  compound-part `<string.h>` case, latent).

## STATE AT HANDOFF

STATE: done.
OWED: none

Branch lane/neonvd3 holds: 7b387af20 (the drills and their outputs); 1876ea743 (neon_v.md rev 2.1,
window_split.md §9, the two CLAUDE.md files); and the final commit, which adds this report and the last note
touch-ups. The rulings file `docs/dev/lanes/neonvd3_rulings.md` was re-read before each commit and before this
report. The last entry applied is R-2 (Q-7 answered, D147 add. 8.1), and R-1 (D204 add. 1) is applied too (§4.2,
§4.3, §4.6). No box lock was taken, because no run took more than about 2 min: the two drills
take seconds. Next step: the LIGHT re-check on N0, N4 and §8.4.

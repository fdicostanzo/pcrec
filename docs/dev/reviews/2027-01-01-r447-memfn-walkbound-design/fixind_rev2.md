# r447 re-check (fix-induced lens): walk_bound.md REV 2 @ 2a9f6a388

- Subject: `git -C worktrees/r69d rev-parse HEAD` = 2a9f6a388 (matches, no drift). Rev 1 f1de0fd1f. Build tree c51bc6c0a
  (= origin/main). Rulings: `docs/dev/lanes/r69d_rulings.md` R-1, R-2 at 2a9f6a388.
- **I ran no pcrec.** The main tree checkout is at feb75f7a4, not c51bc6c0a (it is an ANCESTOR of c51bc6c0a, a stale local
  main), so by the brief I ran nothing from it. I ran the committed `r69d2_evidence/stoppath.py` with gcc-16 16.2 -O2 -S on the
  lane's emitted texts in `$PCREC_TMPDIR/scratch/r69d2/ev/{mend,r67}` (uncommitted inputs, made by r447's uncommitted proto
  binaries), plus two plants of my own and three read-only analysis scripts (`tools/`, all output under this dir).
- Denylist respected. No tests/codegen scripts run, no make, no PCRE2 source.

## (a) R-2 items 1-8: does rev 2 do what the ruling says?

| item | verdict | note |
|---|---|---|
| 1 bit test leaves | DONE, one gap | wl_bits, `walk-loop-bits`, draw A, S5994/S5998, the literal's clause are gone; floor 26 -> 27 (registry.md §6¶8b at c51bc6c0a reads 26: checked); ideas.md entry has the trigger word for word; F8/F14/F15b/F16/Q2/Q5 each answered in a line or two. GAP: four more bit-test readers on R-67's branch are not on the deletion list (FI-7). |
| 2 bound at every site | DONE | one form (§2.1, §2.2, §6.1 comment); false sentence corrected; w = d > 0 apart (§2.2, §7 D8). Counts recounted (PROBED). |
| 3 census | PARTLY | counts on the stop path, per function, with copies; w = d = 0 control; S6075 run. But the S6075 "red" holds by construction, the control rests on a gcc layout choice, the pairing can read a merged copy as kept, and UNREAD hides MERGED (FI-1 to FI-4). |
| 4 listing not gate | DONE | §4.4 "no red condition", D6 "printed". |
| 5 rule verbatim + diffs | DONE, small gaps | Appendix A is byte-identical to r67time_rule.md (sha matches). The answer-fail clause is kept. The D-list misses a few edits (FI-14), and D6 conflicts with §4.3/Q6 (FI-4). |
| 6 one draw | DONE, two defects | Inputs written; but the `r447` list's ref is wrong (FI-5), and the D8 classes cannot be read from fresh69.tsv's columns (FI-6). |
| 7 kit_compiler_block | DONE in shape, gaps in proof/check | own commit, 684x3 + 606x2 = 3,264 emits, control, emit_sweep; READERS clause. Gaps: (d)'s PFWALK witness cannot be added as written (FI-8); counts per row, not per form, with fixed expectations (FI-9); no target axis, and the PLACE CLAUSE wording conflicts (FI-10); arm contract (FI-11). F27 (2): plan row [PROTECTED-FORMS] filed, trigger "the THIRD protected loop" as ruled. |
| 8 abi | DONE | §5.3: an event, number at landing, the reversal of R-67's "abi: none" named. |

## (b) What the fixes ADD, traced at c51bc6c0a / R-67's 40810e1a3 / 09465a29e

### Emission order on the file-scope (DEFINE) sink `kit_compiler_block` writes to
Per window-search site (R-67 `wf_find_define`, window_find.c:545-567 at 40810e1a3; rev 2 §2.3 keeps it):
1. `run_cmp_prepare` word loads (if runs); 2. `srch->define` (B-walk-table's stop table; none at a WL site, B-walk only);
3. `fnslot->define`: the walk macro `_WV`; 4. `loopslot->define` = `wf_loop_define`: `#define _WT(S, N, C) ...\n`, then ONE
`kit_compiler_block` (`#if`, `#define _WL(S, N, C, F) <gcc>`, `#else`, `#define _WL(...) <else>`, `#endif`);
5. `strm->define` (none at the plain resume the row requires); 6. `wf_span_define` per stored stretch.
Per landmark-walk site (pffind.c:353-364 at c51bc6c0a): `pf_walk_define` -> one `kit_compiler_block` (PFWALK), only at
`pf_walk_state == 0`. Sites are defined in pcrec's `mf_define` call order; `kit_pc_close` (compose.c:1351) follows each define
and prints nothing. The USE sink (`_WL(...)`, `_PFWALK(...)`) is written after all defines.
Readers vs. deciders: the gcc arm reads WT (printed at 4, before the block) and its own inline STOP/LIM/BOUND; the `#else` arm
reads WV (3) and WT (4); every mend decision (LIM's `d > 0`, BOUND from `wf_bound`, START, STOP) is taken from the plan inside
`wf_loop_define` before its first print, and both arms are finished strings before the block starts (R-67's one `kit_out`).
PFWALK's state is read by the same function at define and at use. **No decision is read before it is written (PFX-1 HELD)**,
with one caveat about the new API's failure path (FI-11). WT may expand text defined at 6, after it; legal (macros expand
at the use, which follows every define), and it is R-67's order, not R-69's.

## Findings

**FI-1 CONFIRMED — the census's "red on S6075" cannot fail, and its positive control rests on a compiler choice, not a text
fact.** (R-2 item 3.) (i) In `stoppath.py` `one()`, a text with no bound gets `cut=t`: SUBJ and CUT are the SAME text, so every
pair has equal `sb` and every read row is MERGED by construction. It shows the reader pairs loops in S6075's listings (80 of
82), not that it can see a fold. Rev 2 §4.3 says this itself ("CUT = SUBJ"), then counts it as R-2's red. (ii) The w = d = 0
control: rev 2 says their bound is implied, so gcc merges it. My plant 2 (`plant2/`, `tools/mkplant2.py`) writes that SAME
relation (LIM `S + N`, bound `c < n`) at the 76 w > d, d = 0 rows. It reads **KEPT 74, UNREAD 2, MERGED 0** (gcc-16 -O2; c0003
`_rx__search` keeps `cmp x2, x1; bcs L16` on the stop path, because gcc carries C in a register of its own). My plant 1
(`plant/`: the window LIM put back WITH the test kept, so the test is provably redundant) reads **KEPT 80, UNREAD 2** of 82. So
whether gcc "merges" depends on the code around the bound, not on the bound's text. On gcc 15.2 x86 the control may read any
count, 0 included, with a correct counter (a false red), and its floor of "> 0" has no basis. The counter itself reads
truthfully here: c0004's KEPT, a w = d = 0 row, is real (`cmp x1, x5; bls L6` in SUBJ's stop path only). **PROPOSED FIX-NOW:**
a planted-known control that does not depend on the compiler, at the LISTING level: SUBJ's `.s` with the bound's compare and
branch deleted at one marked copy must read MERGED, and CUT's `.s` with one inserted must read KEPT, per arch. Call the S6075 run
what it is, a reach count (rows read, UNREAD). Keep the w = d = 0 MERGED count as a reported figure, not a red condition.

**FI-2 SUSPECTED (the path exists on 42 rows; not triggered today) — the per-function rule can read a merged copy as KEPT.**
§4.3: "paired in listing order ... F keeps it iff at least copies(F) pairs do." The reader takes WT's own byte tests for byte
loops with the WL signature. On 42 of the 80 KEPT w > d rows at -O2 (43 at -O3) some function has MORE signature pairs than
marked copies: 2 to 32 (c80456 `[A-Z]{32}`: `_rx__search` 32 pairs, 1 copy, 1 kept). If gcc merged the bound in the real copy
while a WT pseudo-loop's `sb` rose by layout, the function would still read KEPT (stopbound.py's confound again, in a smaller
form). I re-read every row pairing the MARKED loop by its index (`tools/dup4.py`): 0 verdicts differ from the design's rule on
365 rows at -O2 and at -O3, so there is no false verdict now. **PROPOSED FIX-NOW (rule text + port):** pair the marked loop(s) by
their index among the signature's loops, and list the other pairs.

**FI-3 CONFIRMED — UNREAD overrides MERGED.** In `stoppath.py`, `verdict = 'UNREAD'` is unconditional, and MERGED is set only
from KEPT. So a row with one merged copy and one unread copy reads UNREAD. §4.3's row rule states no precedence. On today's
outputs this happens on 2 rows at -O2 (n0557, n0559) and 9 at -O3, all w = d = 0. At w > d it would move a red into Q6's
"main decides" bin. **PROPOSED FIX-NOW:** MERGED dominates (any merged copy makes the row MERGED), stated in §4.3 and in the port.

**FI-4 CONFIRMED — Q6 is answered nowhere, and it re-opens what D6 withdrew.** R-0..R-2 carry no Q6, and a grep of the
rulings, requests and responses finds none. D6 withdraws "the run does not start until main rules", but §4.3 ("main decides
whether an UNREAD w > d row blocks the run") and §10 put a pre-run ruling back for UNREAD. The rule, which wins over the design
("this page wins"), has no UNREAD clause. It also does not say whether a MERGED (red) row stops the run or is only "a finding to
main before the run". The size of the gap: at -O3, one of the verdict's two levels, 20 of 82 w > d rows (24 %) are UNREAD on
the Mac. **PROPOSED FIX-NOW (before the census runs; it does not block the list lane):** main answers Q6, and the answer goes
into the rule as part of D6 (what red and UNREAD each do to the run).

**FI-5 CONFIRMED — the draw's `r447` exclusion list names a ref that does not hold it.** §3.2 reads "every string of the r447
review file and its critic texts at `REFS['main']`". At c51bc6c0a the file does not exist: it is filed on lane/memfn-r64
(c03b369ac). Unless r64 lands first, the list is empty, and fresh3's check (`bad += ... (not pats)`) stops the draw. That failure
is loud, not silent. **PROPOSED FIX-NOW (one line):** `REFS` gains `r447='c03b369ac'`, or the list reads the review at the ref
that holds it.

**FI-6 CONFIRMED — D8/D11's report-apart classes cannot come "from fresh69.tsv's columns and the stop set".** fresh3's
`main_list` writes `id src cmps pattern_esc args stratum bucket share`: no d, no w, no stop set. §3.2 allows no new column. So
verdict69.py would have to build artifacts to class its rows. **PROPOSED FIX-NOW (doc):** one more written hunk in §3.2, with
fresh69.tsv gaining `d`, `w` and the former-bit flag (read at draw time from main's walk and bound, as `classify` already reads
the walk). Or D11 says the reader emits N's text, compile only, before reading any time.

**FI-7 CONFIRMED — §3.1's deletion list misses four bit-test readers on R-67's branch (09465a29e; grep `wl_bits|bit test|
mask shift|bit-test`, 11 files, 4 unlisted):** `tests/memfn/timing/r67_census.py` plant **p94** (a bit-test mask plant; with no
mask it reads "rows 0 caught 0" and fails nothing, a plant that stopped reaching its site, [MECH-REACH]; §4.2 re-runs this script
as a leg); `tests/axes/memfn_arm.py:293` (witness `(?:[.!?])` "(the bit test)"); `tests/memfn/run_simd_floor.sh:57` ("band and
bit-test clauses"). Also the check literal's clause, which is listed. `walkloop_mixed.rxt`'s header is already right.
**PROPOSED FIX-NOW:** delete p94 with the bit test, re-word the two comments, and add all four to §3.1.

**FI-8 CONFIRMED (code) — the PFWALK witness that §4.1 adds to clause (d) cannot go in as written.** R-67's `check_sizes`
hard-codes `--memfn=no-walk-loop`, and `arms_of` matches `_WL\(` only. A PFWALK witness added to `WITNESSES` would read "no WL
block" and go red for the wrong reason, or compare against a deny that leaves PFWALK in place. **PROPOSED FIX-NOW (doc):** a
witness carries its form, with deny `--memfn=no-walk-rotated` and macro `_PFWALK\(` for PFWALK, and (d)'s control is run per
form.

**FI-9 SUSPECTED — §4.1's identity counts are per ROW, with fixed expectations.** (i) "leg 2 default 365" is the count on R-67's
old base (the proto, a8c7020f0). The re-based tip on main may legitimately class rows differently, which would be a false FAIL.
(ii) "forced 0 / denied 0" and the control's "684 + 365" assume that no row holds both forms. One pattern is in both
populations (`[a-z]*\b[0-9]`: u2time c0069/c80468, both WL rows; R-72's Mde2391af5e/M2ca27b4c10, utf8 icase). The flags
differ, so the rows are probably disjoint, but that is unproven. Both risks fail loudly, never as a false pass. **PROPOSED DOC:**
count blocks per macro name (WL, PFWALK) at BASE, and require NEW to equal BASE per arm, with a floor. No constants.

**FI-10 SUSPECTED — the proof has no target or level axis, and §2.3 conflicts with §4.1 on the PLACE CLAUSE.** Both legs run at
the default target with `-p rx`. PFWALK's row is `[FLD_target] = MF_ANY` (it is written at every target). The vector-level WL
pair is a `#undef`/`#define` of the `#else` arm alone. §2.3 says it "goes through `kit_compiler_block`'s `#else` arm text", but
§4.1's API writes whole blocks only ("later callers or a second condition argument"). As written, either a second writer of
`#define NAME(PARAMS) ` appears, or the API is not the one specified. **PROPOSED DOC:** say how the PLACE CLAUSE calls the one
writer (for example, condition NULL writes one arm), and add one top-vector-level leg over the 606 to the proof.

**FI-11 SUSPECTED — the new API's failure path.** `kit_arm_fn` returns `int`, and `kit_compiler_block` prints `#if ...\n#define
NAME(PARAMS) ` before it calls the arm. `kit_out` writes straight to pcrec's sink, so a failing arm leaves half a block. Today
both forms avoid this: WL builds `g` and `o` in `kb` before one `kit_out`, and PFWALK cannot fail. **PROPOSED DOC:** state the
contract: arms print finished text and cannot fail, or the writer builds both arms into `kb` before it prints (decision before
print).

**FI-12 SUSPECTED — §4.3 names no population.** The prototype ran the 606. D6 implies the rule's rows, the draw. **DOC:** name it
(the draw, plus the 606 as the reach control).

**FI-13 NOTED — §6.6 edits R-72's text:** tuning §2.66¶2's sentence and pffind.c's note. `test-spec-history` (which went red on
a §2.66 paragraph at R-72's merge, 6f175cb92) reads it, and §5.2 does not name it. **DOC.**

**FI-14 NOTED — small text gaps.** §6.2 says "exactly two spans" and then lists a third change (the clause deleted). The rule's
"190 patterns" and quota table get no D-item for a short stratum (D4 names the count only). The carried "Main ruled
(2026-12-30 ...)" now reads as if main ruled it for R-69. **DOC.**

**FI-15 NOTED — pffind.c's riding rows.** S68, S617, S1082, S6033, S6073 and S6074 all anchor in pffind.c, which the
`kit_compiler_block` commit edits. None anchors on a line the design names as changing, but §6.4 re-checks only R-67's rows.
**DOC:** re-grep their anchors (1 of 1) and REACH at that commit.

**FI-16 NOTED — build step (1) fails a check that step (2) fixes.** At the re-based tip, R-67's compiler_agnostic_check (c)
SITES does not list pffind.c's `#define PF_WALK_ROT_IF` (R-72's site), so mfclass is red there until the `kit_compiler_block`
commit. This does not matter if only the merge is gated, and BASE still builds. NOTED.

## PROBED-AND-HELD
- **Appendix A is verbatim:** `diff` against `docs/dev/lanes/r67time_rule.md` at c51bc6c0a is empty, 85 lines, sha256
  f6b062c1...31ab on both (rev 2's figure). The kept clauses are present (7 of 7 quoted). D1-D11 cover every R-67-specific
  sentence except FI-14's three.
- **D7's stretches fit their sources:** texts3 reads at 0 / 0 / 0 / 1,600,000 with N 262,144. The next stretch (262,144;
  1,862,144) fits in log 1,000,000, UnicodeData 2,175,362, prose 5.42 M and src/gen 2.51 M at dec1063a3.
- **F1 recount** from the committed `wdcensus_mend.txt`: 365 WL rows = w = d = 0 280 + w = d > 0 3 (c0084, n0535 d = w = 2;
  n0553 d = w = 1) + w > d 82 (76 at d = 0, 6 at d > 0); 241 with no WL; 0 rows with two WL sites. The former bit-test class is
  91 = 43 (3 compares) + 48 (4), matching §3.1 and ideas.md.
- **The census table is reproduced:** all 4 runs x 3 classes, recounted from the committed outputs. **I RE-RAN the prototype**
  (`stoppath.py`, gcc-16 16.2 -O2) on mend and on S6075's texts: output byte-identical to the committed
  `stoppath_{mend,s6075}_O2.txt` (365 rows each; -O3 not re-run). Its inputs (the emitted texts) are NOT committed: they come
  from r447's uncommitted proto binaries.
- **F20 arithmetic and coverage:** 684 x 3 + 606 x 2 = 3,264 pairs. On main, forced PFWALK writes no `#if` and denied writes the
  plain line (pffind.c:310-316, 353-364), so the per-arm expectations are right for disjoint rows. R-72's pop has set/enc/icase
  columns (445 byte, 239 utf8). Within one target and prefix the proof is sufficient for the two forms' texts. Outside them, see
  FI-9 and FI-10.
- **The only compiler tests in kit text at c51bc6c0a** are pffind.c `PF_WALK_ROT_IF` and targets.c `MF_NEEDS`
  (`#if defined(__clang__)`). R-67 adds `gnuc_if[]`. §4.1's "the only compiler test ... but MF_NEEDS" holds after the commit.
- **S5990 re-anchored:** run_landmark_walk.sh holds the literal `IFL='#if defined(__GNUC__) && !defined(__clang__)'` (line 252)
  and a `-D__clang__` leg, so the PFWALK side of the flipped condition is detected there.
- **S6075's d > 0 REACH witness** `[a-z][QXZ][a-z][a-z]` is d = 1, w = 3 on the prototype (r447 checks `wit.tsv` W3).
- **Plan row [PROTECTED-FORMS]:** the fields (filed/status/trigger/refs) and the trigger are as ruled. ideas.md's figures match
  R-2's (0.870 / 0.915; 43 / 48). I did not run `make test-plan-lint`: make is not allowed here.
- **Emission order / PFX-1:** no decision is read before it is printed (above).

## Counts
16 findings: CONFIRMED 8 (FI-1, 3, 4, 5, 6, 7, 8, and FI-2's population), SUSPECTED 5 (FI-2's false KEPT, FI-9, FI-10, FI-11,
FI-12), NOTED 4 (FI-13 to FI-16). Proposed: FIX-NOW 8 (FI-1 to FI-8), DOC 6 (FI-9 to FI-14, with FI-15), NOTED 1 (FI-16).
Blockers before the census or build: FI-1, FI-2, FI-3 and FI-4 (the census's rule, its control and Q6), and FI-6 and FI-5 (the
list lane's draw and reader). None is at answer level.
Probes: 2 plants x 76/82 rows (gcc-16 -O2), 2 prototype re-runs x 365 rows, pairing re-read on 365 rows x 2 levels.

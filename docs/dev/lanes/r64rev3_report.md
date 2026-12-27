# r64rev3 report: walk_vector.md rev 3, answering review r395

Lane r64rev3 (opus), 2026-12-27, branch `lane/r64rev3`, cut from the kit branch `lane/memfn-r64` @ 0137a36a1. This lane is design only: nothing under `src/`, `cli/`, `lib/` or `memfn/src/` was edited. Deliverable: `docs/design/memfn/walk_vector.md` rev 3. Evidence: `docs/dev/lanes/r64rev3_evidence/`. Premise test: the review file's last commit names r395, and the subject's header said rev 2 at the start.

## Summary

Rev 3 answers every r395 finding that falls on the subject, folds in main's five r395 answers (the lane's ruling R1) and main's `vector-loop-r62-inside` answer, and marks what is main's by slug.

**R2, the blocker, is resolved as ONE table with a noted deviation.** The (form, level) relation is one table, `memfn/src/formlevels.def`. It is compiled into `levels.c` and holds every member's rows, with a member x column table and a NULL rule ("not read", never "any"). vrun, mfind and the walk form are walked by `kit_walk`. V and vany keep their own walkers over their rows of that table, and only their DATA moves. That is a noted deviation with PROPOSED register row (4) and triggers (V's next level row or x86 deny; vany's routing). The table could be filled from today's code in every cell (§3.2 H2), so the stop rule did not fire.

**Other design changes:**
- The wrapper is a FUNCTION SLOT over the chosen search row (R5 (a), the kit's R0). Its deny is the slot's `opt`, the plan holds both rows, and E-find's other search steps join by a `fn` column (R11).
- There is one level-block writer and one token writer for FUNC, V, vany and WV (R6), and the fit test is generalised at U3.
- V's block writers are split into a membership writer and a reduction, and WV takes V's `bb` lookup for the q16 bit (R8, so R9's s8 reinterpret is moot).
- A range enumerator is extracted from `kit_set_test` (R10).
- `rungs`: w32 names w16, giving one w32 text and a four-value `MEMFN_FORMS` set (R4).
- The entry line's two clauses are each planted (R1, new row S5668).

**New evidence (`r64rev3_evidence/`):**
- `wv_cand.sh` (gcc-16 -O2, arm64): §3.4.4's q16 body with the `bb` lookup in candidate terms gives 0 of 8,378,880 cells wrong in each of three guard layouts. Every plant fails: S5668 SIGBUS everywhere; S5650 wrong answers with no fault under the after-guard, SIGBUS under the before-guard (confirming R17); S5654 1,992,498, S5655 2,087,045 and S5659 2,048,825 wrong.
- `g2_gen_render.sh` (R3's check): two parent renders differ in 0 of 96 files. On the Mac it renders vany's 40/40, vrun's 281/281 and mfind's 145/145 w32/w16 helpers and V's w32 and q16 stamps.

**What stopped part of the prototype work: `scripts/borrowtree` refuses on this Mac.** The message is `refused, nothing done: /var/tmp/pcrec-claude: Not a directory (a link, or not there)`; `/var/tmp` is a symlink to `/private/var/tmp`. With the resolved path it says "neither /var/tmp/pcrec-claude nor a test root under its scratch/". BOILERPLATE says to report this and not route around it. So two prototypes are committed as patches but were NOT built:
- R6's shared writers (`r6_shared_writers.patch`). Rev 3 makes U1 take them under the kit's R0 rule: they land only if U1's render diff and identity sweep show 0 bytes, else per form with row 44's half.
- The render diff's reach plant (`r3_reach_plant.patch`). U1 runs it once.

Next review: r396 (main's, sized to the text fixes).

## Disposition by finding

- **R1** (entry line, two clauses): FIXED. §4.3 names both clauses and their populations, and §6 adds S5668 (layout U, reach floor on d > 0 and lo in (n - d, n], witness `([a-z]{2})[0-9]` at search_from = n). Prototype in §4.3: SIGBUS in all three layouts, 681,600 reach cells.
- **R2** (no table, owner or walker): FIXED. §3.2 H2 has the ONE table `formlevels.def` (owner `levels.c`), the member x column table with the NULL rule, `kit_walk` as the one walk, and the deviation for V's and vany's walkers (register row (4), §3.7; slug `vector-loop-v-vany-walkers`, §10). §4.8's fact columns are taken (npos, the mfind mask facts), and every kernel column is named with its unit (H1's table).
- **R3** (no check reaches vany's or mfind's text): FIXED. §6 and §9.1 add the render diff (`g2_gen_render.sh`) at x86-64-v3, x86-64 and generic, name `run_g2_simd.py` and `run_g2_mfind.py`, and build the offset column in U3 with its client (H1).
- **R4** (ladder undetermined): FIXED. §4.2 gives the rungs per row, the artifact and token per target, the four-value set and ONE w32 text, with no 16-lane tail. w16 renders at x86-64-v3 as a rung, so no pins cell is needed, and "(cloud)" is dropped from the memfn_arm rows (§6).
- **R5** (wrapper as a competing first-match row): FIXED by (a). §3.2 H3 and §3.4.3 make it a function slot over the chosen search row: deny as the slot's `opt`, plan fields `wf_plan.fn`/`wf_fx.fn`, no `path` segment, the `define` column R-62's "if absent", and the new `fn` column last (S2982).
- **R6** (fourth function writer): FIXED with a condition. §3.2 H6 has `kit_level_block` and `kit_note_form` for FUNC, V and vany in U1 under the 0-byte rule (patch committed, not built: borrowtree refused), and the fit test at U3. Row 44 is re-disposed (§3.7).
- **R7** (C9 -O0 red on amd64): FIXED. §6 generalises LEVEL_INSN through the rows' `insn` classes (U3 adds the classes to kit.h), §9.3 lists `simd_floor_check.py`, and §6 adds S5669 (`always_inline` dropped).
- **R8** (second membership writer): FIXED. §3.2 H5 splits V's block writers into membership and reduction in U1, and WV takes V's `bb` lookup for the q16 bit (`wv_cand.out`: 0 of 8,378,880).
- **R9** (`vreinterpretq_s8_u8` missing): DOC, moot by R8. §4.2 drops the shift and its cell, states gcc-16's rc with and without, and notes the existing `_mm_movemask_epi8`/`_mm256_movemask_epi8`.
- **R10** (`kit_set_test` returns no ranges): FIXED. §3.2 H5 extracts `kit_set_ranges` in U1 (XS split, 0 bytes), read by WV-w16, its covers() and R-62's sum. Row 56 is re-disposed as fired (§3.7).
- **R11** (other E-find steps uncounted): FIXED. §3.7 row 61 counts B-memchr, B-pair and B-hors with triggers, and the slot's `fn` column is how each joins (§3.2 H3, §8).
- **R12** (register): FIXED. §3.7 adds rows 19, 38, 46 and 51, re-disposes 44 and 56, counts 61, gives PROPOSED (1) and (2) triggers and adds (4). §8's SKIP trigger names its measurement (an `MFROUTED` census by DELEG id). H1's cites are corrected (vany.c:33-35, :41, :50-56), and the `define` column is R-62's.
- **R13** (U2 kit files; `ef_walk` floor goes red): FIXED. §9.2 has a Files line, and §6 re-aims `ef_walk` to count `__body`'s `while (` in `ft`, floor `walk:103` kept.
- **R14** (two D80 sentences false at U2): FIXED, text half. §9.2 and §9.4 amend `span-vector`'s "build before" sentences in registry.md §6¶8a and tuning.md §2.43¶3d and the options.def comment, and add the cap-edge sentence and the ¶8a lead.
- **R15** (wrong pin tool): FIXED. §9.4 names the length-pin owners (`run_size_term.sh`, `run_cli_tests.sh`'s `--warn-emit-bytes`, K264's figures), with `regen_pins.py` for population pins only, and §3.5 adds the length-decision sentence.
- **R16** (halving, objdump object): FIXED. §7.1 judges the whole NEW list at U2 (no arms) and objdumps the TIMED programs' objects. §7.2 keeps the halving, where arms exist.
- **R17** (S5650's guard page): FIXED. §6 sets S5650's net to layout L plus the PLAN check with poison, a reach floor at N - q = VW - 1 and q = F, and a per-call time bound or the suite timeout for the hang. The prototype confirms it (§4.3).
- **R18** (S5667 delivery-only): FIXED. §6 runs arm (3) at make tier (`wrap_shape_check.py` under `make test-memfn-simdfloor`), and the row is live wherever B-walk-table is a chosen row.
- **R19** (S5660 fixture has no seam): FIXED. §6's S5660 row gives `wf_ren_check_rows(rows, n, frows, fn)`, the fixture `memfn/tests/ren_check_fixture.c`, the runner `run_ren_check.sh` under `make test-memfn-g2`, and a floor of 3. The row is R-62's, since the slot needs no predicated row.
- **R20** (net legs, reach floors, q16 suite, "exactly one", 6 instructions): FIXED. §6 corrects S5658's leg (C18 (c) plus simd_guarded PLAIN), adds reach floors for S5654, S5655, S5659 and S5666, names suite `g2win` under SAB_FAMILY=arm64 with its Mac base green first, and says "at most one". §4.4 says 6 instructions.
- **R21** (abi grep 12, not 11): FIXED. §9.4 says 12 lines (re-run at 0137a36a1: 12) and marks the history-comment readers.
- **R22** (U1 readers by role, sabotage anchors): FIXED. §9.1 lists G2-pres, `simd_guarded_check.py` (re-aimed at `formlevels.def`), the stale-sentence sites, memfn.h's contract (does not move), the cards, `targets_check.c`, and S4506, S3525, S4501, S4503, S815, S816, S819 (S2996 at U3). The (x86-64-v3, width 4095) cell is in the render diff's V witnesses (`r3_render_reach.txt`: `span-vector@w32`).
- **R23** (no record of the abi ruling): DOC half FIXED. §10 cites main's message verbatim, the kit's `ack: vector-loop-wrapper-abi answered by main` line in responses.md, and main's 2026-12-27 requests.md (r395 items). §5 names D207's scaffolding test as met. The requests.md record and row 61's gate column are main's (main reports both done: ruling R1 item 1).
- **R24** (critic before timing): main's, `vector-loop-critic-before-timing`, ANSWERED (code critic first). Folded into §7, §9.2 and §9.3.
- **R25** (wrapper vs R-62 order): main's, `vector-loop-r62-order`, ANSWERED (R-62 first if yes, else the wrapper first; landing may not overlap). §3.4.5 and §9 keep only those two branches.
- **R26** (D147 add. 8.2 taken; add. 8's second exit): FIXED. §10 `vector-loop-mac-verdict` asks for the next free add. 8 sub-item and restores "or an aarch64 Linux box exists". §7.1 and §7.2 say the Mac's clang cells are REPORTED, never blocking (8.2's split).
- **R27** (verdict on one box): FIXED. §7.2 makes U3's rule a keep/delete rule for CANDIDATE rows, with acceptance by a later pcrec-bench request on every box (Zen 4 and ubuntubudu for x86, the Mac for q16), and §7.2 and §9.4 carry tuning.md's CANDIDATE sentence.
- **R28** (marks): FIXED. §7 and G2/G3 read short calls as absolute deltas, the null voids a run over 5 % and never loosens a mark, every slower cell is listed to main for the owner, and the marks decide only LAND or HOLD.
- **R29** (selector wording): FIXED. §3.4.4 cites D155 add. 1 Q-R9-10: no SIMD-only line enters a function that does work.
- **R30** (2-3 compare movers): text half FIXED. §3.5 and §7.1 report bands 2 and 3 as their own group, [WALK-APART]'s population. The plan row is main's, `walk-apart-closure`, ANSWERED (re-scoped; closes on the wrapper's numbers).
- **R31** ([KIT-DENY-CLASS] trigger; mechanism caller line): FIXED. §3.4.3 and §4.6 record the trigger as fired at U2 and U3, considered, not bundled, with all four rows caller-facing, and rewrite the caller lines as behaviour.
- **R32** (quote slips): FIXED on the subject. "Only patterns whose machine code moves need timing" is attributed to main 19:22, the hand test's box is unnamed, the K262 sentence is quoted verbatim in §10, and the 52 points to the kit's correction in responses.md. Plan row [WALK-VECTOR] is main's (main reports it updated: ruling R1 item 5).

## U1 relation table

The ONE table is `memfn/src/formlevels.def`, compiled into `memfn/src/levels.c` as `mf_formlv[]`, with an `FLV_*` enum generated from it. Rows are of type `mf_formdecl`, widened. Its full member x column table is walk_vector.md §3.2 H2. In short:

| member | rows | opt (deny) | over | rungs | contract | walker |
|---|---|---|---|---|---|---|
| vrun | w16, w32 | `vrun-w16`, `vrun-w32` | `fn-pair` | w32 -> `vrun-w16` | `vrun_*_ct` | `kit_walk` (fn_table PREFIX) |
| mfind | w16, w32 | `mfind-*` (no options.def row, as today) | `fn-mfind` | w32 -> `mfind-w16` | `mfind_*_ct` | `kit_walk` (fn_table PREFIX) |
| vany | w16, w32 | NULL | NULL | NULL (renders every admitted row) | NULL | its own (deviation) |
| V | w32, q16 | NULL, `span-vector-q16` | NULL | NULL | NULL | its own `vs_level_of` (deviation) |
| WV (U3) | w16, w32, q16 | `walk-vector-*` | `B-walk`, `B-walk-table` | w32 -> `walk-vector-w16` | SIMD row of vrun's shape | `kit_walk` (`wv_table`) |

The NULL rule: a NULL pointer, or 0 in a count column, means the walker asks no such question of the row. Facts taken from neon_v.md §4.8: `npos` (vrun) and the mask columns (mtype, ctz, ones, lane shift: mfind, vany and WV). `vrun_levels` and `vany_levels` are deleted, since the rows are the served set.

## Main's answers folded

- `vector-loop-wrapper-abi` (no step): §5 and §10, citing main's message, the kit's responses.md ack and main's 2026-12-27 requests.md item 1.
- `vector-loop-r62-inside` (carry-over where the machine code is equal; otherwise re-timed by R-62's marks for its worst cells before the second landing): §3.4.5 branch 1, §7.1's census line, §9.2 branch 1 and §10.
- `vector-loop-critic-before-timing` (critic first): §7's order line, §9.2 and §9.3 (U3.4 critic, then U3.5 rule and timing).
- `vector-loop-r62-order` (R-62 first if yes, else the wrapper first; building may overlap, landing may not): the header, §3.4.5 and §9's order line; the "R-62 after the wrapper" branch is dropped.
- `walk-apart-closure` ([WALK-APART] re-scoped): §3.5, §3.7's roadmap and §7.1 (bands 2 and 3 reported as their own group).
- The plan row [WALK-VECTOR] is updated by main and is not this lane's.

## Charter vs committed

| charter item | committed |
|---|---|
| Rev 3 answering every FIX-NOW/DOC item on the subject (R1-R22, R26-R29, R31, R32's subject slips) | yes, one line each above |
| FIX-NOW text halves of R14 and R30 | yes (§9.2/§9.4; §3.5/§7.1) |
| DOC half of R23: cite the record, name D207's scaffolding test met | yes (§10, §5) |
| FOR MAIN items stated with slugs, not decided | yes; all five were answered by main during the lane (ruling R1) and are recorded as ANSWERED, as R1 asks |
| R2's member x column table, ONE table/owner/walk or the noted deviation | yes: ONE table and owner, `kit_walk` for three members, the deviation for two, with register row (4) |
| R3's parent-against-U1 byte diff at three targets | yes as a script and its control (0 of 96 files) with reach; its own reach plant committed, NOT run (borrowtree refused) |
| R4's rungs, per-target artifact and token, value set, ONE w32 text | yes (§4.2) |
| Fold `vector-loop-r62-inside` into §9 and §10 | yes |
| Header rev 3 with changelog; "today" numbers with commands | yes |
| Prototypes: R1's plant row, R9's gcc-16 body, R6's shared writer | R1: run (`wv_cand`). R9: moot by R8, and the `bb` body builds with gcc-16 (`wv_cand`). R6: patch committed, NOT built (borrowtree refused on this Mac) |
| No edit to src/, cli/, lib/, memfn/src | none made |
| Report line in docs/dev/lanes/CLAUDE.md | added; also the history index line, and `docs/design/memfn/CLAUDE.md`'s status (rev 3) |

## STATE AT HANDOFF

STATE: delivered. Rulings applied: R0 and R1 (`r64rev3_rulings.md`, last entry R1, re-read before each commit and before this report). Tip: see the handback message (`git -C worktrees/r64rev3 log -1`). Owed runs: none from the brief. Owed to U1's build, as stated in the design: R6's 0-byte check (`r6_shared_writers.patch` through §9.1's render diff and the identity sweep), and the render diff's reach plant (`r3_reach_plant.patch`), both blocked here by borrowtree's refusal on this Mac (`/var/tmp` is a link). Main should know that borrowtree cannot run on the Mac as configured. Not done: no subagents were used; no make test (a design lane).

OWED: none (the brief's owed list is empty; the two U1-build items above are stated in the design as U1's, not runs this lane owes).

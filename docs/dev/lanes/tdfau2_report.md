# tdfau2 report: [ENG-TDFA] stage 1 unit U2 (RF-3, one DFA success writer)

Branch lane/tdfau2 from main 9f7a82230 (carries U1 7f3f7f591 and the U3 lookaround default flip). Build go: owner 2026-12-12, "fixcap3: go" (U1-U3). Byte-identical refactor; no abi event (D207), no flag bit, no K number, no spec hunk (nothing a caller observes moves).

PREMISE TEST (at 9f7a82230, `grep -n` in src/gen): the design's count holds. Four success writers, all calling the one fill `emit_dead_group_fill` (src/gen/emit_dfa.c:1919): `emit_search_success` (:1946, 10 callers), `emit_island_retry` (:16264), `pcrec_emit_dfa_retry` (:16778), `emit_attempt` (:17453); the two other fill sites the design names: `emit_anchored_match_caps_def`'s ungated inline loop (src/gen/emit_comb.c:520, loop :540-546) and `emit_match_caps_def`'s copy of all NCAPS pairs from `_search` (emit_comb.c:452; inherits the writer, no change, as fixcap_design.md 4.2 site 14 says). The tdfa_arch.md RF-3 line cites (:1946-1952, :16261-16266, :16776-16780, :17450-17458) are within 3 lines of today's.

## Writer

`pcrec_emit_dfa_success(Ctx *, StrBuf *, const PcrecSuccess *)` (src/gen/emit_dfa.c, declared in src/core/internal.h beside `pcrec_emit_dfa_anchored_match`). `PcrecSuccess` carries exactly the ways the six sites' bytes differed, as arguments:

- `spans`: the array's name (NAMING): `capture_spans` or `capture_spans_out`.
- `guard` (GUARD and LINE SHAPE together; in every site the line shape follows from the guard): `PCREC_SUCC_GUARD_EACH` (one-line `if (A) { A[0][0] = ..; A[0][1] = ..; }`, the fill under its own `if (A)`), `PCREC_SUCC_GUARD_FILL` (two unguarded group-0 lines, guarded fill: the retry writers), `PCREC_SUCC_GUARD_BLOCK` (one `if (A) {` block around the two lines and an unguarded fill: the anchored `_match_caps`).
- `fill` (the FILL GATE): `PCREC_SUCC_FILL_SEARCH` (today's gate, `cand_finish_of != CAND_ROUTE_VM && ncaps > 1`, r228 S1) or `PCREC_SUCC_FILL_ALWAYS` (the anchored loop, ungated, emitted at NCAPS 1 too).
- `start`, `end`: group 0's expressions (`(ptrdiff_t)%s` each; the anchored `ctx->pos + rx_len` reproduces its old `(ptrdiff_t)ctx->pos + rx_len` byte for byte).
- `ret`: the return expression (`1`, `(ptrdiff_t)(last - search_from)`, `(ptrdiff_t)(last_accept_position - search_from)`, `rx_len`), NULL = none.
- `ind`: the site's indent.

The fill stays the function `emit_dead_group_fill` (now `(cx, c, const PcrecSuccess *s, ind)`), the writer's private part: it reads the gate, the guard (an `if (A)` line and four extra columns, or neither) and the name. Its comment block is unchanged text. Group 0's two-line shape is `emit_group0_lines`. `emit_search_success` stays the search sites' spelling (signature unchanged, so its 10 call sites and the rows quoting them do not move): it is the writer at EACH/SEARCH/`1`.

## Callers

- `emit_search_success`: EACH, SEARCH gate, `return 1` (its 10 call sites unchanged).
- `emit_attempt`: now calls `emit_search_success(cx, c, "start", "last_accept_position", "            ")` inside its `if (__builtin_expect(...)) {` block; its hand-written guarded line was that exact text (the arch note's "third byte shape" is the search shape at a deeper indent inside a block the caller keeps).
- `emit_island_retry`, `pcrec_emit_dfa_retry`: FILL guard, SEARCH gate, the length return.
- `emit_anchored_match_caps_def` (emit_comb.c): BLOCK guard, ALWAYS gate, `capture_spans_out`, `return rx_len`; its private loop and its `upper` parameter are deleted (the writer derives the prefix through `pcrec_gen_names`, byte-identical by the sweep).
- `emit_match_caps_def` (FILTER form): unchanged; it copies `_search`'s pairs.

Deleted: the hand spellings of the success write in the three non-search writers and emit_comb.c's private fill loop (the arch note's "Deletes" line). DFA sites writing group 0 by hand after the unit: 0 (grep `[0][0] = (ptrdiff_t)` over src/gen: in emit_dfa.c/emit_comb.c only the writer's two format strings; the other hits are the VM's own writers in emit_vm.c and vm_stmt.c, outside RF-3's site map).

## Row 19 walkers

Both emit_dfa.c walkers moved onto `PCREC_FIRST_ROW` (src/core/internal.h, register row 19's primitive):

- `dfa_select` (the six-list selection walk) is deleted; `DFA_SELECT(T, list, sel, flags)` is now `PCREC_FIRST_ROW` over the typed list with the test `!pcrec_flags_has(flags, row->c.deny) && row->c.applies(sel)` (every object struct's first member is `DfaCand c`). Answer identity: the first-row walker takes the last row without testing it, where `dfa_select` tested it and returned NULL past the end; all five walked lists (`dfa_reprs`, `dfa_views`, `dfa_seeds`, `dfa_accs`, `dfa_edges`) end in a deny-0 `cand_always` row (checked at this tree), so the answer is the same row and the unreachable NULL is gone.
- `pcrec_revend_form`: one `PCREC_FIRST_ROW(revend_forms, r, ...)` line; the last row `overflow` is deny 0 / `rf_always`, so the old unreachable `return RF_OVERFLOW` is the walker's fallback.

architecture.md register row 19 updated (both walkers done, lane tdfau2). Row 46 (its event is "the next new declared table") does not fire: `PcrecSuccess` is a per-call argument record, not a first-match table.

## Identity

GATE MET: 0 movers. `scripts/emit_sweep.py --ref 9f7a82230 --bin <worktree>/build/pcrec` (the build of the code tip, walkers and writer both), log $PCREC_TMPDIR/scratch/tdfau2/sweep_default.log: self-check passed; real run every stream `movers=0 asymmetric=0` (argv population 8,088: c-default, c-vm, emit-ir, composition 488 files / 39 producing, dumps 7, facts, emit-ir-auto x4, stderr), `emit_sweep: DONE rc=0`. The every-arm run (`--arms start`, which carries `-fcomments` ([SWEEPARM]) at byte and utf8, `-e utf8`, `-i`, `-fmemfn-simd`, the start-family deny arms, the memfn arms and the null arm): 0 movers, 0 asymmetric in all 96 cells (log sweep_arms.log, table sw2/arms.tsv); its rc=1 is four pre-existing floor cells equal on both sides (Checks run).

## Anchors re-pinned

`python3 scripts/m6read_check_sab_anchors.py` named three stale anchors (S190, S510, S788); S439's BEFORE still resolved but its AFTER called the old fill signature (would not compile). All four re-anchored in this commit; each planted tree syntax-checked with `gcc -fsyntax-only -Wall -Wextra -Werror` (all ten binding rows: compiles):

- S788: the writer's EACH arm's fill call omitted (BEFORE = the one-line write's last argument line + `emit_dead_group_fill(cx, c, s, ind);`). It now drops the fill from the attempt loop as well as the search sites (one shape); DESC updated.
- S510: BEFORE is the fill's `"%s%s    %s[rx_g][0] = PCREC_UNSET;\n"` line; REACH_POP (`^static void emit_dead_group_fill\(`) still counts 1.
- S439: the at-entry plant calls the new fill signature with the search shape (EACH/SEARCH).
- S190: SAB_FILE moves to src/gen/emit_dfa.c; the plant bounds the fill loop at 1 on the UNGUARDED (BLOCK, anchored `_match_caps`) branch only, so the search fill keeps its bound, as when the loop was emit_comb.c's own; a header paragraph says so.
- S3031, S1135, S1144, S221, S235, S82: anchors unmoved (S3031's BEFORE is a prefix of the shortened `puts`; the others sit on call sites or in `emit_attempt` lines this unit did not touch).

No new sabotage row (S4538-S4545 unused). The writer's one parameter no existing row covers is the FILL GATE; I planted it (search shape taken as ALWAYS, scratch tree $PCREC_TMPDIR/scratch/tdfau2/p4538) and it is NOT DETECTABLE by any run today: it moves 5 lines into every DFA artifact and every VM hybrid's internal prefilter (`abc`, `(a)b|c`, `(((a)))` all move), but no answer moves: at NCAPS 1 the loop does nothing at run time and on a hybrid the VM writes every pair after the prefilter. Measured: `run_nomatch_caps.sh` 7/0 green on the planted build, `run_codegen_tests.sh` 360 pass and 1 fail that is the scratch tree's missing `pcrec-harness` binary, not a detection. A row would read MISSED; the gate's only detector today is byte identity (this sweep; the identity gate's (B) pin, which the mech matrix SKIPs for want of `.git`). It becomes behavioural at U4, when the fill reads the per-group table (4.3): U4's rows (5)-(7) are the place. Same for the BLOCK guard's NULL arm: no test in the tree calls `_match_caps` with a NULL caps array (grep of tests/: the one `_match_caps(.., NULL)`-shaped call is `rx_match_caps_in(&c, b, NULL)`, a NULL frames descriptor), so the anchored guard taken as FILL (a NULL dereference) is unwitnessed. Named for the manager; no row built (D77).

## Checks run

- `make -j16` clean (no warnings); `make strict`: "whole tree compiles clean with -Werror -Wshadow; the kit's target table check passes".
- emit_sweep default run: 0 movers, rc=0 (Identity).
- emit_sweep `--arms start --no-self-check`: 0 movers, 0 asymmetric over all 96 arm cells (46 arms x c-default/c-vm over 6,227 distinct patterns, both sides; per-arm table sw2/arms.tsv, log sweep_arms.log; the arms run repeats the default streams, also 0 movers). Its rc=1 is FOUR DIFFER/STAMP FLOOR cells that read BELOW their pins on BOTH sides equally, i.e. already at main 9f7a82230, not moved by this unit: `-fno-hyb-reseed` c-default byte 357 < 403 and utf8 355 < 420, `--memfn=no-fd-pres-g1` c-default byte 859 < 944 and utf8 762 < 873. A finding for the manager (stale DIFFER_PINS in scripts/emit_sweep.py at main; likely the U3 lookaround default flip moving patterns off the routes those arms reach); not re-pinned here, the pins are not this unit's.
- `python3 scripts/m6read_check_sab_anchors.py`: "all anchors resolve" after the re-anchors (1,717 rows).
- The ten binding plants applied to scratch copies and compiled: 10/10 apply once and compile.
- The gate plant: `run_nomatch_caps.sh` 7 pass / 0 fail (not detected, above).
- The ten binding rows' DETECTED/REACHED verdicts: in the cloud (Cloud runs); local mech is not run (S221 alone is ~85 min; the bench timing window opens 20:00).

## Cloud runs

Dispatched as my last act from the worktree at the report commit (the lane tip; code identical to b56646b84):

- `scripts/cloudrun --owner tdfau2 --kind test --name tdfau2-u2`: branch `cloud/tdfau2/test/tdfau2-u2` (make test, sharded).
- `scripts/cloudrun --owner tdfau2 --kind mechrows --rows S788,S439,S510,S3031,S1135,S1144,S221,S190,S235,S82 --name tdfau2-u2`: branch `cloud/tdfau2/mechrows/tdfau2-u2.rows.S788_S439_S510_S3031_S1135_S1144_S221_S190_S235_S82`; each row must read DETECTED and REACHED.

The `git ls-remote origin 'refs/heads/cloud/tdfau2/*'` lines are in the handback message. The identity sweep was local (both runs finished before the window), so no `recidentity` kind was used: that kind is the recursion identity gate, not the corpus byte sweep.

## Owed runs

None on the box queue (OWED: none). The two cloud runs above are dispatched as my last act; their verdicts reach the manager as CLOUD-DONE.

## STATE AT HANDOFF

STATE: done (validation owed in the cloud).
OWED: none (box queue); cloud runs in their own section. Last ruling applied: none (tdfau2_rulings.md empty at every checkpoint). Tip: lane/tdfau2 (this report's commit; code at b56646b84, WIP ef09b25bb before it). The code critic round is the manager's.

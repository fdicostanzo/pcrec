# Critic injector, round oom2 (r318)

## Findings

INJECTOR-1 CONFIRMED, answer (wrong diagnostic), effort small, blast: one command-line path. cli/main.c:2976-2980.
  `--include-block` reads a failed `strndup` or `realpath` as "is not a file ... include lines reach", with exit 1. This is the class the change repairs (spec 8.1: "reported as out of memory, never as absent"), still in the SUBJECT.
  Repro: cli_inj --include-block FRAG:1 --count-groups ENTRY, allocations 23 (main.c:2976) and 24 (main.c:2977). Observed: "--include-block: ./frag.rxt is not a file ./entry.rxt's include lines reach". Expected: out of memory. BASE has the same defect (allocations 16, 17).
  Two of the 29 trials of cli_alloc_check.py's own new "--include-block" row do this and the row prints PASS: see INJECTOR-3.

INJECTOR-2 CONFIRMED, maintenance (a sabotage row that cannot go red), effort small, blast: S5219 and every W10 `pcrec_compile` row. tests/core/alloc_check.c w10_start (`code = strcmp(t, want) ? 2 : 1`) and w10_sweep (`code == 1` counts as `whole`, never wrong).
  S5219 plants "the unroll ladder drops the factor when the analysis file could not be read". Planted exactly (variant v4), `alloccheck --w5-only` gives rc 0, 34 PASS, 0 FAIL. Its named witness, "an analysis file in the unroll ladder", prints PASS with 260 of 1,633 trials "answered whole" (0 unplanted). The compile swallows the failure and ships; the text is the same for this pattern, so W10 accepts it.
  --w5-only runs W5 and W10 only (W10 with a mode more than the default run). The default run adds W1-W4, W6, W7 and W9, none of which reads an analysis file, so I expect UNDETECTED in the resource suite; the cloud verdict for S5219 should be read against this.
  The same tolerance hides two sibling defects (see INJECTOR-4). W1-W6 already treat success as a failure (K60, K228).
  Fix: in W10 make code 1 a failure. No unplanted row has one: "0 answered whole" on all 30 rows, so it costs nothing today.

INJECTOR-3 CONFIRMED, maintenance, effort small, blast: all 10 command-line rows. tests/core/cli_alloc_check.py main().
  A trial passes with exit 1 and ANY non-empty message; only one trial per row has to print the expected text. So a misreport passes (INJECTOR-1 is a live one).
  Fix: require "out of memory" or "Cannot allocate memory" in stderr on every exit-1 trial. I listed every trial of the 10 rows: only INJECTOR-1's two would turn red.
  Also: no mech suite runs this script (no file under tests/mech names it; `resource` runs alloc_check.c alone; only `make alloc`/`test-alloc` runs it), so the command line's two new landings (clash_body, esc_body) have no sabotage row and cannot have one until an arm exists. S5115/S5139/S5140 cover the clash's answer, not its failure.
  Also: a row that reaches LIMIT (4,000) ends the loop without a FAIL. The largest row today is 155.

INJECTOR-4 CONFIRMED, maintenance, effort small to medium. Per-reader defects that alloccheck --w5-only does NOT detect (0 FAIL, 34 PASS; planted together in variant v3, and all but the two arena.c ones also in v1; clicheck on v3 also all PASS):
  a. src/parse/rxt_find.c, pcrec_find_resolve: `if (nomem) pcrec_ctx_nomem(cx)` dropped for `analysis_source`. With a row added for analysis_source + the ladder pattern, 255 of 1,563 trials swallow the failure and return success (unplanted: 0). No shipped row has that combination, and W10 would accept it if one had.
  b. src/core/measures.c: `meas_nomem` not handed on (both KsAlloc sites). With a row added for a set file + the ladder pattern, 5 of 1,117 trials swallow it (unplanted: 0).
  c. src/core/ksrc.c, pcrec_ks_derived_section: the errno read after fopen. The failed read goes on as "no derived section" and the entry answers whole (10 trials over 4 rows, 0 unplanted).
  d. the three reads after ferror (src/core/ksrc.c, src/core/ks_measures.c, src/parse/rxt_source.c slurp_lines): no row reaches them. The injector does not fail fread or getc.
  e. src/parse/rxt_source.c closure_walk: `if (nomem) pcrec_arena_nomem` dropped. The text becomes "'lib ...' does not parse: out of memory reading ...", which holds the words the check looks for.
  f. src/parse/rxt_source.c `lib_nomem`: no path calls it (the `lib` kind matches by stat and has no derived sections), so it is dead today.
  g. src/core/arena.c pcrec_scope_arena: `c->land = a->land`. No row allocates from a scope's child arena under a landing.
  h. src/core/arena.c pcrec_arena_run: the `pcrec_scope_unwind_to` on the failure path. I saw no caller that shows it: the scopes go with the arena.
  With code 1 a failure (INJECTOR-2) c turns red, and a and b do once the two ladder rows are added.

INJECTOR-5 CONFIRMED by reading, maintenance, low, effort one line. tests/core/alloc_check.c w10_start: the K222 allowance (code 8) keys on the failed site alone, so ANY message passes there; W1-W6 (child_attempt) also require "internal error: the memfn kit refused". Use the same test.

INJECTOR-6 CONFIRMED, maintenance, low. S5213 goes red only through K222. W6-only driver on the plant: 896 of 1,226 trials succeed; unplanted, exactly 896 trials are the kit's window ask. When the kit answers out of memory, S5213 loses its witness. Note it on K222.

INJECTOR-7 CONFIRMED, doc, low. S5218 is detected, but not for the reason its header gives ("the reach graph names other files"). The red is "'include "f.rxt"' could not be resolved: Cannot allocate memory" (code 7, in "a file operand's build" and "pcrec_rxt_reach_fragments"). In nine other rows trials with the plant were "answered whole", because the fixture's paths resolve to themselves. A fixture reached through a symlinked directory would show the stated defect.

INJECTOR-8 speed, low. Run time and cores.
  Default run at PROCS=1 (the kit's setting): 303 s; --w5-only: 171 s; the command-line check: 0.6 s, serial. `make test` runs the driver twice: test-resource (default) and test-alloc (--both). The pool is capped at 8 (this box has 16); I did not time it at 8.
  15,640 of the 23,124 W10 trials of --w5-only fail inside the kit's window ask and prove only K222; striding them would shorten the sweep.
  A child that hangs after a failed allocation is waited for without a limit (w10_end, trial_end: plain read/waitpid), and run_resource_tests.sh and run_alloc_tests.sh call the driver without a timeout. SUSPECTED: an endless loop would show as a stuck section, not a FAIL. A child that dies is reported (signal or anomaly).

## PROBED-AND-HELD

- Unplanted: alloccheck --w5-only 34 PASS, the default run 44 PASS, clicheck 10 PASS; 0 FAIL.
- Planted and DETECTED (variant v2, told apart by site): errno read after fopen in ks_measures.c; the same in slurp_lines; `kid` not freed when `realloc` fails in closure_walk; the parsed file freed after the hand-on in find_bundle (a leak). S5218 (v5) and S5213 (v6, W6 alone) also turn red.
- Every caller of pcrec_arena_run is reached by a row: 9 in the library by W10, the clash and --pattern-esc by the command-line check.
- Allocating calls: a grep of src, cli and shared found no use of malloc/calloc/realloc/free as a function value, and no getline, asprintf, open_memstream, fdopen, scandir or getcwd. Not failed by the injector: fread/getc/fgets, stat/lstat, readdir, and qsort's own buffer.
- Blocks: realpath and strndup answers are tracked and their frees counted, so none is allocated one way and freed another in the driver's books. The command-line shim counts neither blocks nor files.
- "Leaves nothing behind" and "the next call answers the same" ARE checked for lib/pcrec.h's three allocating functions, in every W10 trial that passes; the other two allocate nothing. W5's own trials check neither, but W10 has a pcrec_emit_facts row.
- `out` after a failed pcrec_compile (added check, 3 rows, 4,915 trials): c_src and h_src never set.
- Sabotage texts: the 8 altered rows' and 10 new rows' SAB_BEFORE each occur exactly once in the SUBJECT. By reading, the altered rows still plant the class they name. I did not run S255, S1381, S3603, S3654, S4570, S5115, S5139, S5140, S5211, S5212, S5214-S5217 or S5220; the cloud run has them.
- Listing audits, read-only in the SUBJECT: scratch_builder_check PASS, check_sab_reach_arms green, check_matrix_arm_bounds 0 unbounded, check_sab_after_idents printed no complaint; tests/core/CLAUDE.md lists the files. m6read_check_sab_anchors is red in this tree, which has no .git: K225, not this change.
- Kit note for the coordinator: `variant` of src/core/arena.c fails to compile because -I src/core makes <limits.h> resolve to src/core/limits.h; I defined UINT_MAX in my copy.

## End

CRITIC COMPLETE

# fixu1 report: [ENG-TDFA] stage 1 unit U1 (RF-2 + K188)

Branch lane/fixu1 from main c8ddd7fdf. Premise held: `build/pcrec --emit-ir --pattern abc` printed the "permanently UNSET" sentence before the change; the design's section 9 U1 row reads "U1 = RF-2 (+ K188)".

## What changed

- `EngineFit.caps_verdict` (src/core/internal.h, values CAPV_NONE / CAPV_DEAD / CAPV_LIVE): the `captures` row's ONE recorded verdict, written once by `pcrec_select_engine` beside the row's own mask via `caps_verdict_of` (src/opt/select_engine.c). NONE = no capture slots (no groups, or `--no-captures`), DEAD = slots, none ever set (the DFA reports them), LIVE = the row excludes the DFA.
- Readers, found by grep (`want_caps`, `ncap > 0`, `permanently UNSET`, `fit.chosen != ENGM_VM` in src/opt and src/core): three, and the verdict replaces all three liveness-blind spellings: the `--engine=dfa` override's captures branch (select_engine.c, `!node_why && caps_verdict == CAPV_LIVE`, the `!node_why` precedence kept), `island_refuse`'s captures text (same test, passed as a parameter), and the `--emit-ir` refusal (src/core/compile.c, reads `cx.job->fit.caps_verdict`). Sibling sites: 3 spellings of the question before, 1 recorded answer after. No other reader found; the design's site 27 list (`pf->dfa`, `pf->ncaps`, emit_iter.c, compound.c) read engine identity or `pcrec_dfa_ncaps`, not the verdict, and are untouched (U4's).
- K188 fixed: the `--emit-ir` refusal now names one of three causes read off the verdict: matches nothing (unchanged), every slot dead (the old sentence, now only when DEAD), or "it promises no capture slots and nothing in it needs the VM" (NONE, e.g. `abc`). The third explanation of design 4.7 (slots derived from the match span) needs the fact, U2/U3's, and is not built. K188 closed in docs/dev/known_issues.md naming lane/fixu1.
- Spec hunk (D80), docs/spec/cli.md: 1.13 paragraph 1 (the override refuses only for a settable group; one recorded verdict decides; another reason is named) and 2.10 paragraph 1 (the `--emit-ir` refusal names the recorded cause).
- Rows: tests/core/run_core_tests.sh "RF-2": `abc` and `(a){0}b` and a never-matching pattern under `--emit-ir` each name their real cause; a live group keeps the `--no-captures` advice; a dead group beside a node exclusion gets the node's text. All 5 PASS; the file reads 0 failures.
- No touched WHY text, no abi, no flag bit, no sabotage row added.

## Byte identity

By construction nothing emitted reads `caps_verdict` (an `EngineFit` field no emitter reads; grep of src/gen: 0 readers) and no emitting branch changed: the two edited conditions sit only on refusal arms (`pcrec_ctx_fail`). PROOF IS OWED: `scripts/emit_sweep.py --ref c8ddd7fdf` (queued, below). Expected movers: stream 7 (emit-ir-auto) and stream 8 (stderr) rows whose text is the K188 `--emit-ir` refusal for a no-capture DFA pattern; every stream 1-6 artifact (`-fcomments` is in the sweep's argv streams) must read 0 movers. Anything else is a STOP. `make strict` is clean at the tip.

## Refusal text

Moved: only `--emit-ir`'s refusal for a DFA-routed pattern with NO capture slots (was the dead-slot sentence, is "promises no capture slots and nothing in it needs the VM"). `--emit-ir` for dead slots and for never-matches keep their text.
The liveness divergence of RF-2 (dead captures plus a non-node DFA exclusion getting the `--no-captures` advice) is moved in code, but NO CLI witness is reachable: I probed (a) `--engine=dfa` with a dead group plus a DFA state overflow (final text "pattern too complex", from the driver, before selection), (b) the same under a Unicode `\b` island with `(a){0}` (same), (c) the `product` lever with a lookbehind/lookahead over the budget and dead groups at four shapes (a node row fires every time, so the node's text wins in old and new code alike), (d) `\p{L}`-class lookbehinds (same). So the PLAN item's witness (a population "no probe found", r226) stays EMPTY BY POPULATION, as r226 predicted; the rows above pin both sides of it (live group: advice; dead group beside a node: node text). Flagging this for the manager: if a witness is wanted anyway it needs a unit-level harness on `pcrec_select_engine`, which I did not build (D77).
`REFUSAL_PATTERN` (tests/axes/run_axes.sh) re-read: the `--engine=dfa` entry's "requires captures (on by default)" stays reachable (live groups); the new `--emit-ir` text appears in no axes run; unchanged. Other pins of the moved text by grep (`permanently UNSET`, `requires captures`, `needs the character-stepped`): none read the `--emit-ir` refusal; S3035/S174 name the texts in their own plants, not the `--emit-ir` one.

## Checks run

- `make -j4` clean; `make strict`: "whole tree compiles clean with -Werror -Wshadow".
- Before/after probes at this tree: `--emit-ir --pattern abc` old "every capture slot it promises is permanently UNSET", new "promises no capture slots and nothing in it needs the VM"; `(a){0}b` unchanged; `--engine=dfa (a)b` unchanged advice.
- tests/core/run_core_tests.sh: 0 failures, the 5 RF-2 rows PASS.
- `python3 scripts/m6read_check_sab_anchors.py`: all runner plants apply (no anchor stale).
- S3035, S40, S174: OWED (box held by another make test; queued, below).

## Owed runs

- 100-main-fixu1-sweep: `python3 scripts/emit_sweep.py --ref c8ddd7fdf` in worktrees/fixu1; verdict by `scripts/verdict`; 0 movers in streams 1-6; stream 7/8 movers only the K188 `--emit-ir` text.
- 100-main-fixu1-mech: `run_sabotage_matrix.sh S3035 S40 S174` (all must be detected).
- 100-main-fixu1-test: `make test` on the tip.
All three: `boxqueue: not-before 2026-12-13T08:30`, queued from scratch job files under $PCREC_TMPDIR/scratch/fixu1/. The make test may need re-pins if the gate list reads the moved sentence; none found by grep.

## STATE AT HANDOFF

Last ruling applied: the rulings file fixu1_rulings.md is empty (no R-n). Tip: lane/fixu1 (WIP commit c698ebbbb plus the report commit). Owed keys: 100-main-fixu1-test, 100-main-fixu1-sweep, 100-main-fixu1-mech. Nothing else pending; U2/U3 not started (not this lane's).

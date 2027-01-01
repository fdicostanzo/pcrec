# IDENT

## Findings

### IDENT-1 — leg 3 reaches no one-arm call; the NULL `gnu_arm` branch landed with no identity or reach evidence, and the leg-3 floor cannot fail on it (CONFIRMED; doc/maintenance; effort S; blast: unit A's record + §4.1)
- §4.1 says leg 3 is "the PLACE CLAUSE's one-arm calls" with a floor on "leg 3 WL". But at unit A no caller passes `gnu_arm` NULL. `grep kit_compiler_block` at cfb49dfdf finds two calls, pffind.c:365 and window_find.c:753, and both are non-NULL. The place clause is unit B's (§2.3, §12 unit B; its first NULL call is window_find.c:760 at the subject). So at A, leg 3 runs the same two-arm branch as leg 2, just at `-fmemfn-simd=x86-64-v3`.
- Repro (my re-run, below): `counts leg 3 ... BASE {'block_WL': 365, 'onearm_WL': 0} NEW {... 'onearm_WL': 0}`. The script's floor sums `block_WL+onearm_WL` (cblock_identity.py, the `fl` dict), so the floor holds on 365 blocks with one-arm at 0. No population could make the one-arm part fail.
- So the branch `kit_out(o, "#define %s(%s) %s", ...)` (kit_kb.c, the `else` of kit_compiler_block) has no evidence in its own commit. It moved no byte at A only because nothing called it. Its first caller is covered only by unit B's evidence (simd_floor_check.py's WL pair witness, WL_ELSE_LINE, and placesweep.py). No answer risk.
- Fix: in cblock_identity.txt, say that at A leg 3 reaches the two-arm branch only and that one-arm is 0 by construction. Report `onearm_WL` as its own floor, required above 0 at any re-run at or after unit B. Point at B's evidence for the NULL branch. §4.1's leg-3 sentence cannot hold at the §12 order (A before B); say so there.

### IDENT-2 — the committed PROOF record is not the script's verbatim output; "NO normalisation" is not literal; the control's red is over-determined and its real discriminator is not gated (CONFIRMED; doc/maintenance; effort S; blast: cblock_identity.{py,txt})
- The script is unchanged from 2cc6fe91e (the pre-amend commit, which differs from cfb49dfdf only in cblock_identity.txt and cblock_reach.log) through the subject. On every run it prints `control-shape: ...` between `cond-rows` and `COMPLETE`. My re-run prints `control-shape: the differing pairs are NOT the cond-rows (differ-only 0, cond-only 1414)`. The committed `## PROOF` section does not have that line, so the record was trimmed by hand, or came from another version of the script.
- The docstring and §4.1 say "NO normalisation", but `emit()` does `p.stderr.replace(d.encode(), b'DIR')`. This rewrite is needed (the two sides write to .../b and .../n) and it is harmless: rx.c and rx.h are compared raw. The claim should still name it.
- CONTROL: the plant breaks the BLOCK regex. So the control run exits red through `counts-equal N` even if the byte compare were removed (for example, comparing rc only). The exit code therefore does not show that the compare discriminates. Only the printed `control-shape: ... ARE exactly` line shows it. The record does show `ARE exactly` (differ 1414 = 684 PFWALK + 365 WL + 365 WL at v3 = cond-rows), so the claim holds as recorded, but only by reading. Fix: make the control mode gate `dset == condset`, or add a control planted outside the counted text (for example, one byte in an arm body).

### IDENT-3 — stale spec pointer from B0's tuning.md resolution: memfn_arm.py still cites tuning.md §2.66 for walk-loop (CONFIRMED; doc; effort XS; blast 1 site by grep)
- B0's resolution of docs/spec/tuning.md dropped R-67's §2.66, because main's R-72 section (the landmark walk, `no-walk-rotated`) already holds that number. Unit B re-added the section as §2.67. registry.md's walk-loop row now says §2.67, but tests/axes/memfn_arm.py:297 (subject) still says `tuning.md §2.66` for walk-loop, which is the landmark walk's section. A grep of tests/ memfn/ scripts/ docs/spec/ src/ for `2.66` near walk-loop text finds only this site.

## PROBED-AND-HELD

- PROOF RE-RUN (b0 = BASE, unitA = NEW, J 6; 7,740 compiles, the one allowed run): `cblock: COMPLETE pairs 3870 equal 3870 differ 0 counts-equal Y floors-held Y`. Every count equals the committed record: 684 PFWALK, 365 WL, 365 WL at v3, cond-rows 1414. Log: IDENT/proof/run.log.
- Each leg's code path at A:
  - Leg 1 default: pf_walk_state == 0, then pf_walk_define, which builds both arms through kb_sink, then kit_compiler_block with gnu_arm non-NULL. 684 blocks.
  - Leg 1 forced/denied: pf_walk_state != 0, so no block, and pf_walk_loop writes straight to the body sink (count 0, as expected).
  - Leg 2 default: wf_loop_define, then kit_compiler_block non-NULL. 365 blocks. `--memfn=no-walk-loop` gives none.
  - Leg 3: see IDENT-1.
  - The floors for legs 1 and 2 can fail: they are population counts, not constants.
- Population is the design's: 684 x 3 + 606 x 2 + 606 = 3,870. R-72's set/icase/enc columns are all read, and fill/words/also are not flags. u2time_pop's args take only {-, `-e utf8`, `--no-captures`} and split correctly. x86-64-v3 is the top x86 level of targets.def and one of simdfloor's WL-pair levels.
- `-o DIR/rx.c` writes rx.h as well (checked: 2 compiles), so the .h compare is real. Both sides use the same basename `rx`, so the `#include "rx.h"` line is equal.
- Unit A's C diff, by reading:
  - kb_vput (va_copy twice in place of va_start twice) gives the same semantics. It runs under every kb_printf of every compile, and emit_sweep (9,749 argv, 22 streams) found 0 movers.
  - kb_sink is used only by pf_walk_define. pf_walk_loop uses only kit_out (vprintf).
  - The newline moved into the arms gives the same bytes: g + "\n" and o's "; } \n" in place of the old format's "\n"; PFWALK arms already ended in "\n".
  - The new OOM kit_fail paths cannot run under pcrec: pcrec_arena_alloc never returns NULL (it longjmps, src/core/arena.c).
  - kit_compiler_block's -1 cannot run either: pf_walk_define calls kit_sink_ok first, and wf_loop_define has already called kit_out on the same sink.
  - The WL block was one kit_out before as well, so a large arm is no newly exposed case.
- FI-15 riding rows: my grep at cfb49dfdf for pffind.c/kit_kb.c gives the same 12 rows the record names. Anchors resolve 1 of 1 (m6read, in the record). REACH: 10 reached and 2 no-probe. The no-probe rows are S1082 and S68, which declare no SAB_REACH; their anchors are not in A's changed lines. This is reported in cblock_identity.txt. The run was at 2cc6fe91e, whose only difference from cfb49dfdf is two evidence files (git diff --stat). S6073 and S6074 share the pf_walk_loop `__builtin_expect` anchor, which still applies with `o` now a kb sink.
- B0 conflict resolutions (kit/b0, 17 files), each checked against O/R67/MAIN/AUTO/B0:
  - window_find.c, window.h, window_text.c: unions; main's U3 WVF and level contracts kept, R-67's WT/WL/P/L and wf_loop_ct added.
  - options.def: main's walk-vector caller line and level rows keep their order, and walk-loop is appended after them. The walk-vector line is R-67's (main had not changed it: O == MAIN).
  - simd_floor_check callers_of: R-67's transitive macro reach contains main's one-level U3 reach.
  - emit_sweep, memfn_arm, decider_census .py/.tsv, timing/CLAUDE.md: unions.
  - Pin arithmetic carried correctly. HITS 84 + 2 = 86, MEMBER 89 + 2 = 91. rxtsource: CENSUS 410/9743/137887 + 2/6/71, RUNSH 384/9736/137868 + 2/6/71, C3_PASS 48965 + 40, C3_SKIP 88829 + 31, PCRE2ONLY 44333 + 31, VERIFIABLE 53680 + 40; each delta is R-67's own from the common base.
  - tuning.md/registry.md: R-67's spec text was deferred to unit B as §12 says. The one leftover is IDENT-3.
  - wrap_shape_check: the known two-flag defect, fixed in unit B by memfn_one on both sides of compile_pair (the only two compile_stream_c calls in the file).
- DEFECT CLASS sweep (the later `--memfn=` wins). Confirmed on unitA's binary (3 compiles): `--memfn=no-walk-loop --memfn=no-walk-rotated` on `\d{8}` gives the same bytes as `--memfn=no-walk-rotated` alone (WL still emitted), while the joined word list denies WL.
  - Every argv builder the branch touches or adds appends ONE fixed `--memfn=` to a row's flags: r67_census.py:294; u2p_census.py:177,180,187; objcheck69.py:92; cblock_identity.py (legs 1-2); vecans/run.sh:33; walkloop_raise_check.py:80; compiler_agnostic_check.py WITNESSES; movers_vs_fefe435e8.py:20. memfn_arm cells carry their own one spelling.
  - None of these loses a word today, because no population they read has a `--memfn=` in its flags: u2time_pop args are {-, `-e utf8`, `--no-captures`}, R-72's pop has no args column, and vecans/simdfloor witnesses carry `--no-captures`/`--features all`.
  - The risk is latent: memfn_one exists only in wrap_shape_check. If a `--memfn=` word ever reaches an args column, it would drop silently at every site listed here. The one general place to merge words would be u2time_lib.compile_c / emit_sweep.opt_argv.
  - Other later-wins options: `--features` (compile_stream_c puts features_of first, and a witness `--features all` later wins, a superset, so nothing is lost). No other option appears twice.
- Budget: 7,740 (proof) + 5 other compiles; 0 C builds.

## End

CRITIC COMPLETE

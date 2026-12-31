# r442 equiv

## Findings

### EQ-1 CONFIRMED, compile cost, very low: a program with an `&` walks `span_refusals[]` twice, once on BASE
Subject src/opt/select_engine.c `fin_and_conflict` (row `and-refused`, FE_BOTH) is asked for match-here and again for the search; BASE called `span_refuse` once. A pattern that passes walks its tree through every `says` a second time in each attempt. `perf stat -e instructions:u`, default build, BASE then SUBJECT:
- `(?:w0x|..|w799x)&.*x`: 205.8 M, 207.8 M (+0.9%); 200 words +0.5%; 1600 words +1.1% (383.4 M, 387.5 M)
- `(a0)..(a199)&.*x*`: 295.0 M, 295.4 M; `a.*&.*b`: 29.776 M, 29.779 M
Growth over those sizes is about linear. Same text. BASE: no. Effort small if wanted (the answer cannot differ between the two asks). No action needed for G1.

No finding on engine, text, stamp, message, offset or exit status.

## PROBED-AND-HELD

By reading:
- Full move against rows `addition`, `group-step`: same conditions. `pattern_declines[]` adds the island and limit tests, which imply `hosts` lacks the VM or the DFA, so BASE refused there too. `why_pos` is 0 wherever the DFA finishes match-here, as BASE's.
- `split_open` plus the driver's test against row `split`: same conjuncts. `fit.prefilter` has two writers (selection, the settle), so it cannot change between selection and the driver's block; `pflw` is non-NULL wherever `prefilter` is true.
- NEVER-MATCH against `empty`: `vm-asked` stands above it; a DFA fit has no prefilter, so the fact is asked where BASE asked it.
- `mask == 0`: the only analyses that exclude the VM are `span` and `island`, and rows 1 and 2 refuse those conflicts first. `by[]` NULL (a failure inside selection) strikes nothing.
- `fit.search` and `Ctx.product.dfa` of a split are now written in selection, not in the driver's block. In between run possessify, revdet, postresolve, the encoding lowering and the E2 seal: none reads either. The one reader is a trace-build assertion (compile.c:4312), which did not fire.
- A refusal in that stretch would now be a struck split and one more attempt. The only user refusal I found there is the deferred lookbehind's; in 8 patterns built for it no split stood (search = `vm`) and attempts were 1 and 1. I found no input that reaches it.
- Strikes: one run-local variable in the same place as `split_denied`, reset with each run, not saved by the late ladder on either side.

By running (0 differences in each):
- Trace builds with the `finisher` records removed: exit code, C, stdout and the whole of stderr, so every `fallback` record with its retry state. 400 random patterns over 17 arms; 180 `&` compiles with `--engine=vm` and `--emit-ir`.
- LOW LIMITS AND TRACE TOGETHER (built by me from copies of both trees, equiv/src_base, equiv/src_subj; the coordinator's sweeps do not have this): 800 random patterns (2 seeds), 26 chosen patterns x 13 arms, 4 one-pass patterns x 7 arms, 240 `&` compiles. `decline-split` fired 268 times in the first two sets, and `decline-product`, `sel1-collapse`, `sel1-drop`, `drop-*`, `prefilter-collapse`, `size-term-trial` and `unroll-rescue` all fired.
- `pcrec-harness`: 30 patterns x 10 lever settings, 300 pairs, 5 of them with a FIRSTRUN line.
- `--emit-facts` (byte, utf8), `--emit-ir`, `--count-groups`: 7 patterns, 28 pairs.
- Compile cost without an `&` (300 fixed groups, 120 moving groups, 40 moving groups with `--engine=dfa`, a UCP boundary, `(a)b`): within 0.02%.

Not covered: `.rxt` sources with definitions and C callers of the library were not run by me. The random patterns are mine and small (depth 4). My own drivers ran about 4,700 compiles outside the kit's counter, so I went past the 4,000 cap.

## End
CRITIC COMPLETE

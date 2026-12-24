# oom2 report — K226 and K228: out of memory never ends the caller's process and never reads as an answer

## Summary
Both are closed. An arena that belongs to no compile now has a landing, so a failed allocation on it is its owner's
refusal; a compound part that breaks refuses the whole compile. No emitted byte moves. One public behaviour changes:
a compile whose part runs out of memory (or meets an internal error) returns -1 where it returned the plain artifact.

## What was built

**The landing (K226).** `pcrec_arena_run(a, body, ud)` in src/core/arena.c. Its owner runs its allocations in it and
turns false into its own message. A caller that holds something the arena does not own frees it on false and passes the
failure on with `pcrec_arena_nomem`. `abort()` stays for an arena with neither a compile nor a landing, which is a
defect of ours: the check fails such an allocation before any is made to fail.

Two `setjmp` homes, not one (ruling R-1.4): the compile's frame (src/core/frame.c) marks and restores a `Ctx`'s
registries, and an arena no compile owns has none of them. What they share, the arena's unwind, is one function.

| what allocated outside a landing | now |
|---|---|
| `.rxt` parse, its fragments, the resolver, the reach graph (src/parse/rxt_source.c) | landed; the parse tells its caller `*nomem` |
| `pcrec_subst_compile`, `pcrec_emit_subst` | one arena, one landing |
| four findings listings, the measurement listing (src/dump/) | landed; one helper frees and words it |
| the command line's `--pattern-esc`, prefix clash, `--include-block` | landed; `--include-block` no longer copies the path |

**Found in the same class and fixed (no numbers taken).**
- A parsed source was stranded when the copy out of it ran out of memory: `analysis_source` and an `-I` file (src/parse/rxt_find.c).
- An analysis file whose read ran out of memory inside an unroll-ladder trial was read as "this factor does not fit".
- `opendir`, `fopen` and `realpath` out of memory were read as "no such file" or "unresolved".
- A trust-graph search that ran out of memory was read as "unpinned".
- The `.rxt` reader held a FILE open across an allocation.

**The part (K228).** `PcrecBroke`, written where `compile_driver` fails for a reason that is not the pattern's, read by
`walk_part`. What each refusal says (ruling R-1.2):

| refusal site in `compile_driver` | says |
|---|---|
| option, dial, layout, width and raise-only checks; "invalid arguments" | pattern |
| no Job (its `calloc` failed) | memory |
| the recovery point, label nomem (`pcrec_ctx_nomem`) | memory |
| the recovery point, label internal | internal |
| the recovery point, labels size and overflow, and every other refusal (a parse error, a state, node, byte or budget limit) | pattern |
| the attempts ran out | internal |

The labels are flags the failing site sets, except `internal`: `pcrec_ctx_fail` sets it when the site's own message
opens with "internal error" (`fail_is_internal`, older than this lane). A grep of the 373 such messages finds none that
reports a limit crossed.

facts.c's force loop is left as it is, with the reason beside it. K222 stays open; its entry says what is left of it.

**The check.** tests/core/alloc_check.c: W6 needs no exception any more (0 of 1,226 absorbed, 1,139 before). Every
trial also requires no block and no file left, and that the same call made again answers as it always did. W10 fails each
allocation alone, with every later one, and each arena allocation under a landing in its own right; it reads
lib/pcrec.h and fails on a function no row drives. `strndup`, `realpath`, `fopen` and `opendir` are failed too. Trials
run in parallel (`PROCS`, at most 8). The command line's check has four more rows and admits no signal.

`qsort` is not failed: glibc sorts another way when its buffer fails, and every comparator in src/ is a total order.

## Checks run
Exit code 0 from a direct run: make, strict, test-core, test-alloc, test-compound, test-cli, test-registry,
test-doc-lint, test-spec-history, test-cloud-population, test-resource, test-findings, test-code, test-subst, test-codegen, test-knowledge, test-rxtsource (one SKIP line, its pcrec-bench path).
test-codegen was red once, on S5220's plant naming a function the tree does not have; fixed, and green after it.
Not run: `make test` as a whole.

- **No byte moves** (R-1.6). `scripts/emit_sweep.py`, the base binary (470873235) against this tree, 8,315 patterns and
  499 composition files (40 of them produce output), under byte and under utf8: 0 movers in every stream (C text on both
  engines, IR, facts, stderr, dumps). 128 template, listing and `.rxt` command lines outside its streams: 0 differ. Both
  ran before two later edits: a comment in facts.c (sweep), and the template compile's arena moved back into its
  function (the sweep has no template stream; the 128 command lines ran after it).
- **Parts** (R-1.1). A scratch build that prints every part's outcome, 8,315 patterns, byte and utf8: 598 parts
  compiled, 110 refused for the pattern, 0 broken.
- **Cost** (`perf stat -e instructions:u`, base to now): seven everyday inputs, -0.036% to -0.001%; the one that parses a
  source file, -0.003%.
- **ASan**: alloc_check.c with the injected library, both built with `-fsanitize=address`: 34 and 44 checks, 0 failed.
- **Sabotage.** S5211, S5212, S5213 DETECTED by the `resource` arm, run here from a commit. The local run was ended by a
  SIGTERM from outside at 15:49 during S5214 and was not started again. NOT RUN here: S5214 to S5220, and the
  re-anchored S255, S1381, S3603, S3654, S4570, S5115, S5139, S5140. All 2,133 rows' anchors resolve.

## STATE AT HANDOFF
Branch lane/oom2, cut from lane/landstack6 470873235; nothing is uncommitted. K226 and K228 are closed in this tree's
known_issues.md.

Owed: the sabotage verdicts named above, from the cloud `mechrows` run; the cloud `test`, `asan` and `recidentity`
verdicts. None was waited for.

For the reader who merges: `PcrecEmitIn` gains a field, `KsAlloc` a third one, and both parse entries a last argument,
so a branch that adds a caller of any of them needs the same edit.

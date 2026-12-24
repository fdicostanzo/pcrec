# Critic landing, round oom2 (r318)

## Findings

### LANDING-1 CONFIRMED: `--include-block` still answers "is not a file ... reach" when it ran out of memory
Severity: answer (wrong diagnostic, exit 1). Effort: small, one site. Blast radius: CLI only. BASE has the same defect (its N=34, 35).
cli/main.c:2976-2982: `char *frag = strndup(...)`, `char *real = frag ? realpath(frag, NULL) : NULL;`, then `if (!f)` prints "is not a file %s's include lines reach". Neither a NULL `strndup` nor `errno == ENOMEM` from `realpath` is read. This function was edited by the subject, and it is the one `realpath` left in src/ and cli/ outside `rxt_realpath`.
It breaks match_api.md 8.1 ("A file or directory that cannot be read for want of memory is reported as out of memory, never as absent") and src/core/NOTES.md ("a libc call that allocates (`realpath`, `opendir`, `fopen`) has its `errno` read").
Repro (fixtures in landing/fx): `kit.sh sweep subject asan -- --include-block landing/fx/sub/f1b.rxt:3 --count-groups landing/fx/entry.rxt`
 observed: N=47 (cli/main.c:2976) "pcrec: --include-block: .../sub/f1b.rxt:3 is not a file ..." and N=48 (cli/main.c:2977) the same with the path. Expected: an out-of-memory message.
Why the tree's check passes: tests/core/cli_alloc_check.py row "--include-block" asks only for exit 1 and a message, and that SOME trial prints the out-of-memory text; it never refuses a trial that names an absent file.
Fix: read errno there (or resolve through the source's arena with the reader's helper), and make that row refuse the text "is not a file".

### LANDING-2 doc, CONFIRMED by reading: four comments still state the old rule
Severity: doc. Effort: trivial. Not run; text against text.
- src/parse/subst_template.c:53-54 "allocation failure is the arena's own abort (an `Arena` with no `.cx`)": now it goes to `subst_body`'s landing (src/core/compile.c:553).
- src/core/internal.h:10888 "a detached `Arena` still aborts": contradicts internal.h:494-496 of the same file.
- docs/dev/guide/coding.md:222 (2.5) calls rxt_source.c's bare-`Arena` pair "the counterexample that aborts instead (L8-F4)": contradicts 1.1 as the subject rewrote it.
- src/core/arena.c, `pcrec_arena_free`'s comment "resets it to empty but for `cx` and `child`": `land` is kept too. True today only because no arena is freed inside its own run.

### LANDING-3 SUSPECTED, latent (no reachable path found): a refusal through the compile that leaves a `pcrec_arena_run` body does not restore `a->land`
Severity: maintenance (use of a dead frame if it is ever reached). Effort: small. BASE: not applicable (new mechanism).
src/core/arena.c:142-144 sets and restores `a->land` only on the body's return or its own landing. `pcrec_ctx_fail` and a heap `StrBuf` with `.cx` (src/core/sb.c, `pcrec_sb_nomem`) jump to the compile's frame instead. `pcrec_frame_land` (src/core/frame.c:305) then runs `unwind_rows[]`, which has no row for the landing, so `cx->arena.land` would point into a dead stack frame, and what the body's caller holds (`owned`, src/parse/rxt_find.c) would leak.
Not reachable today: only `pcrec_find_resolve` runs a body over a compile's arena, I read every call under `chain_body` and none uses `cx` or a `.cx` buffer, and an arrival at the attempt's FAIL frame drops the whole Ctx (memset per attempt). It needs a body that can refuse through `cx`, under a frame that RESUMES (DECLINE, or facts.c's per-ask frame).
The rule is only a sentence today (internal.h: "`body` does not leave by any other jump"); nothing checks it. What would confirm it: a second compile-arena body under a resuming frame.

### General form and unlocks
`pcrec_arena_run` is the right form for an arena no compile owns: there is no Ctx, so no registries to mark, and the one thing shared with the recovery frame (the scope unwind) is one function both call. It is a second mechanism only where it runs over a COMPILE's arena: `pcrec_find_resolve` and, under it, `find_bundle`. There it is used as a "finally" for one foreign object, a parsed `RxtSource`.
More general form for those two: make the parsed source an ENTRY of the arena's registry (a kind row whose release is `pcrec_rxt_source_free`), opened in a scope around the copy. The catch, free and rethrow at both sites then go, the compile's frame releases it like any other scope entry, and LANDING-3 has no subject left. `closure_walk`'s `kid` (free, then nomem, on a failed `realloc`) and `FindList.src` could use the same row.
TRIGGER: the next foreign object held across a compile-arena allocation, or the first body over a compile arena that can call `pcrec_ctx_fail`. Until then two sites do not pay for a new kind (arena.c calls a new row "a design change, reviewed"). If the run is kept over compile arenas instead, the cheap guard is an unwind row in frame.c that marks and restores `cx->arena.land`.

## PROBED-AND-HELD
Method: besides the kit's builds I made an asan build whose arena block minimum is 16 bytes instead of 64 KiB (landing/arena16.c), so nearly every arena allocation is its own failing site. "All refused" = exit 1 with a message, no signal, no ASan or leak report, no exit 0 with other text.
- Bodies listed by grep, 13: parse_body, frag_body, resolve_body, reach_body (rxt_source.c); link_body, chain_body (rxt_find.c); the three listing bodies through find_list_run (findings_dump.c); meas_list_body; subst_body; clash_body, esc_body (cli/main.c). By reading, each allocates only on its own arena, or on another arena inside that arena's own run; no body allocates on an outer arena, so no jump skips a live inner landing. `closure_walk` moved `path_dir` from the kid's arena to the root's, which is what makes this true for libs.
- Landing inside a landing on the SAME arena (link_body in chain_body or in a listing): `land.outer` is restored before the rethrow; exercised below.
- 1.4: nothing in `pcrec_arena_run` is written after its setjmp; callers' state is behind `ud`, read after a normal return.
- `pcrec_scope_arena` copies the landing at creation. Its callers (altnf.c, mod_uprops.c, clskit.c) are none of them under `pcrec_find_resolve`, the one run over a compile's arena, so the copy is NULL there (by grep and reading).
- realpath holds: `pcrec_arena_hold` is never called with a scope open on the same arena (reach_search closes its scope before returning).
- 16-byte-block asan sweeps, all refused: --list-callouts with libs, pins, nested and symlinked fragments 1739 of 1739 allocations; --include-block 267 of 267 (but for LANDING-1's two texts); --list-analysis NAME with two -I directories and an include 918 of 918; its --view=canonical 308 (stride 3); --list-analysis FILE 384 (stride 2); --list-measurements=SET from -I 372 (stride 3); --analysis with -I and --measures FILE, compile 1500 (first 1500 only); --subst 20 of 20; three input files with a prefix clash 442 of 442. The trials whose first line is the "defines no analysis" note were re-read by LAST line: every one ends in an out-of-memory message.
- Shipped block size, asan: --list-callouts 200 of 200; --list-source 13 (stride 3); the analysis and measurement listings 76; two files 88 of 88.
- Also 16-byte blocks, all refused: --pattern-esc 21 of 21; --list-analyses 754 of 754; --list-measurements 2 of 2.
- pcrec_compile with `analysis_source` + -I + include, three compiles in one process (landing/drv.c, 16-byte blocks): 1300 failures, each refused, and the two later compiles return the same text. With `^\w+|\w+$` (compound) stride 97: the 66 failures in the first two compiles each refused with the other compiles right. 33 SIGNAL 6 lines at N>=6403 are my driver's own abort when its third, reference compile is the failed one; not a finding.
- BASE on the same --include-block command: 7 aborts and 15 exit 0 of 37; SUBJECT: 0 and 0 of 50.
- The tree's check reaches a landing's release: with `find_bundle` freeing the parse only after the rethrow (variant landing/vS), `alloccheck --w5-only` goes red (36 FAIL lines, W10 pcrec_find_list_file and list_view), because it fails arena allocations directly and not only block mallocs.

## End
CRITIC COMPLETE

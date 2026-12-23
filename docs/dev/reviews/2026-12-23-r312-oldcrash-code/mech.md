# mech findings

## Findings

### MECH-1 CONFIRMED (doc/contract; size effect 91 bytes; effort S) `--emit-ir` and the ordinary `-o FILE.c` compile disagree at the size cap
- where: src/core/compile.c:4682 (`pcrec_emit_ir` sets `defo.header_name = NULL`) against the caps measure, which adds the paired header's bytes (compile.c, `if (defo.header_name && cx.job->hsb.len)`); docs/spec/ir_listing.md 1¶3 "lists exactly the patterns whose compile, with the same options, ships a VM artifact"; cli.md 2.10¶1 "the same compile".
- input: `[ab]*a[ab]{13}(?:cde|efg|ghi|ijk|klm|xyz|uvw)`, `--max-emit-bytes=N`.
- commands: `pcrec -p rx -o t.c --max-emit-bytes=1566509 --pattern P`; the same with `-o -`; `pcrec --emit-ir --max-emit-bytes=1566509 --pattern P`.
- observed at N=1566509 .. 1566599: `-o t.c` ships RX_ENGINE "vm" ("dfa over the emitted-size cap: 1566600 bytes"), `-o -` ships "dfa", `--emit-ir` exits 1 "this pattern compiles to the DFA engine". Expected by 1¶3: a listing. The window is the header split's 91 net bytes.
- older than this change; the change made the sentence a promise. Fix: keep a header name in `pcrec_emit_ir` (the header text is thrown away with `out`), or state in 1¶3 that the listing is of the `-o -` compile. The first makes the promise true for the default output form only, so the sentence needs the output form named either way.

### MECH-2 CONFIRMED (doc, contract false; effort S) match_api.md 8.1¶1 still promises the abort K99 removed
- docs/spec/match_api.md section 8.1 paragraph 1: "The one `abort()` left in the library is on the syntax-dump path's detached string buffers, which run outside a compile and have no `pcrec_error` to report through." After this change that is the one place that does NOT abort: a failed detached buffer is refused (`StrBuf.oom`), and the abort left is the detached Arena (K226), which this sentence does not name and which `pcrec_compile` itself reaches through `analysis_dirs`. The change edited cli.md and ir_listing.md only.
- expected: the sentence restated with the detached Arena (K226) as the remaining hole. (limits.md 3.4a¶2 already says `pcrec_limits_tsv` returns NULL on allocation failure; only 8.1¶1 is false.)

### MECH-3 CONFIRMED (answer: a wrong diagnostic under OOM; effort S) the echo sites read a detached buffer without its `oom`
- four sites, one shape (`StrBuf b = { 0 }; pcrec_sb_ctext(&b, ...); ... b.p ? b.p : ""`): src/parse/rxt_source.c:3558 (code-header), :4029 (callout); cli/main.c:1324 (`--callout`), :1359 (`--code-header`).
- command: mech/inj2 (the injected library, `pcrec_rxt_source_parse_buf` on `pattern a\ncallout badvalue\n`, third allocation failed, sb.c:74).
- observed: "'callout' wants a callout number 0-255 and its attributes ... (got '')"; expected the value, or an out-of-memory message. The same at :3558. The two cli sites are the same text by reading.
- general form: rxt_source.c's two build in `src->arena` (`pcrec_sb_scratch(&src->arena)`, as `lib_searched` now does; that arena is detached, so it moves them to K226's fix); the CLI's two test `b.oom`. A checker row over "a `StrBuf x = { 0 }` whose `.p` is read with no `oom`, take or carry in the function" would hold the whole class.

### MECH-4 CONFIRMED (pre-existing; maintenance: a wrong contract sentence, same paragraph as MECH-2; effort S for the sentence, M for the code) a failed allocation inside a compound part ships the plain artifact as a success
- input: `^\w+|\w+$`, default options, `--features all`; mech/inj3 against tree/subject/build-alloc/libpcrec.a, every allocation failed once.
- observed: 1107 of 1195 single failures return 0 with a DIFFERENT artifact (`RX_COMPOUND "none"`, 27,233 bytes, where the unfailed compile ships `"split"`, 36,980 bytes); 88 are diagnosed. Answers are not affected, only the form chosen.
- expected by match_api.md 8.1¶1: "A compile under memory pressure never returns success with a degraded artifact". tests/core/alloc_check.c W6 pins the absorption as by design (compound.c "Nothing here refuses the compile"), so spec and code disagree.
- where: src/core/compound.c:202 (`w->rc[i] = part_compile(...)`): the part's `failed_nomem` does not travel, so A1b/A4 read "out of memory" as "this part does not compile". This is the shape `PCREC_BUILT_NOMEM` has just fixed for the `built` column (a probe's OOM read as an answer about the row).
- not caused by this change. Either carry the part's nomem to the outer compile (the rule K60 and this change both apply) or except compound parts in 8.1¶1.

### MECH-5 CONFIRMED (answer: an empty diagnostic; effort S) one findings listing was left without `parse_answer`
- src/dump/findings_dump.c:440 (`pcrec_find_list_file`): `if (!(src = pcrec_rxt_source_parse(path, err))) return NULL;`. `link_source` (:166, :177) got `parse_answer`; this third call did not.
- command: mech/inj, row "find file" (a valid one-pattern `.rxt`, allocation 1 failed, rxt_source.c:2934). Observed: NULL with `err.msg` empty. Expected: `PCREC_LISTING_NOMEM`, as its siblings. The CLI hides it (cli/main.c tests `lerr.msg[0]` and prints the listing text).
- K227 is the root; the finding is that its text ("the findings listings were given a message for it") is not true of this one, and that W10 has no row for `pcrec_find_list_file`. K227's own fix (the parse entry fills `err`) closes it and deletes `parse_answer`.

### MECH-6 CONFIRMED by reading and probe (doc nit; effort S) the `never` refusal row names a cause the route did not have
- src/core/compile.c `ir_refusals[]`: `irr_never` asks the fact, not whether the never-match flip chose the engine. The comment above it says "the CAUSE is read off what the compiler recorded, never assumed"; cli.md 2.10¶1 says "naming the cause the compiler recorded for that route".
- input: `--emit-ir --pattern 'a\b\Bb'`, the same with `--engine=dfa`, and `(a){0}b\b\Bc`. Observed: "compiles to the DFA engine because it matches nothing". Selection had already chosen the DFA (captures verdict NONE, NONE, DEAD); a matching pattern of the same shape is a DFA too. The statement "it matches nothing" is true, the "because" is not. On `(a)\b\Bb`, `(?>a)\b\Bb` and `a\Kb\b\Bc` (a live group or a VM-only node, moved by the flip) it is right.
- fix: take the row only where the flip ran (the selection's `fit.engines` lacks the DFA). Same order and texts as before this change.

### MECH-7 CONFIRMED (doc; live comment; effort S) src/parse/enabled.c:266-270 still gives "a failed realloc has no error channel and would `abort()` the CALLER" as the reason a bounded buffer is used instead of a `StrBuf`
- a detached `StrBuf` no longer aborts; the bounded buffer now needs its other reason (no owner to test the take) or none.

## PROBED-AND-HELD

- sb.c read whole: grow/putc/puts/vprintf/take/take_err/free/adopt/splice honour `oom`; adopt carries src failure and clears dst's.

- (a) census by grep of `StrBuf` definitions in src/ and cli/: 43 detached buffers (dump 29, parse 7, gen 4, cli 3; Job's and the scratch builders excluded). 39 end in a take, a splice, a carry or an `oom` test before any read of their text; 4 do not (MECH-3). No loop, no NULL or stale read found: `pcrec_sb_row`/`_join` skip a NULL cell, `len` never passes a failed buffer's text, a rewind (`splice_mark`, vm_stmt.c, emit_vm.c) is only on attached or scratch buffers, `pcrec_sb_adopt` clears `dst->oom` and then carries, and `pcrec_sb_render_prefix`/`adopt` have only compile-attached callers. After `sb_simd_fail` returns, open/close/splice run on a retained text with `simd_at <= len`.
- (a) injection beyond W10 (single failures, each forked; facts 2107, callouts 1080, emit_ir 65, explain on 4 more queries 21, find file 7): no signal but the arena's abort (K226), no short text. `--emit-facts` has 4 trials that differ by one `decline:force-failed` row, which facts_listing.md 5¶1 promises.
- (b) 63 requests beyond the two new rows (every public entry exported or kept beside a kept or exported search, alone, and all iterator pairs) on 14 patterns (DFA, VM, split shape, never, callout, variable, UCP, look, `\K`), byte and utf8, plus header-less, `-futf-check` and comments-off arms: no bracket failure. The only refusals are the two stated ones (closure without search; info/main kept). 338 artifacts through `gcc -Wall -Wextra`: only unused-function on entries the request itself keeps.
- (b) other scaffold/SIMD opens in src/ after a part-line: none reached; a mid-line open is an internal error in every compile, and none fired.
- (c) K180: 56 (flags, pattern) pairs (5 of them refused as bad options or syntax on both sides) compared `RX_ENGINE` with `--emit-ir`: forced engines, `--no-captures`, never-matching, island (with and without `--no-captures`), size-cap and state-cap declines, `--size-cap=refuse`, callouts, compound, `&`: all agree but MECH-1. The refusal's internal error was not reached; a live verdict on a DFA artifact needs the never flip, which the row above answers. A compound does not open a second mismatch: a compound holds the whole pattern as its F part, and on the 7 sampled it was 8.9 to 12.7 KB larger than the plain text, so the cap drops it first. `--emit-ir` with a file operand is refused.
- general form: K99 is the tree's general mechanism (one sticky flag at the three append primitives, one carry). Siblings still outside it: the detached Arena (K226), a part's nomem (MECH-4), the parse entry (MECH-5, K227). One rule covers them: "out of memory is never read as an answer about the pattern, row or file". What it unlocks: with K226 fixed, W10 loses its `arena` exemption column and one check can drive every library entry; trigger: K226's design.
- general form: K184's `SCAF` column makes the bracket the declarer's, the shape `ENTRY_DECL`'s twin arm already had. A second scaffold entry needs only the column; trigger: the next entry whose declaration is scaffold.

- cap: about 340 gcc runs and about 200 CLI runs; the in-process driver runs (entry requests, injection trials) are thousands of library compiles beyond the brief's 400, one process at a time.

## End
CRITIC COMPLETE

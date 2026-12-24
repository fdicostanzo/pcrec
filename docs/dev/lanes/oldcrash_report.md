# oldcrash report — K99, K184, K180

## Summary
Three old compiler bugs fixed, class level (D203); entries updated in docs/dev/known_issues.md. No artifact byte moves
(0 of 37,932 pairs), so no abi event.

- K99: a listing that runs out of memory returns NULL with a diagnostic; it aborted the caller's process.
- K184: a request that keeps `next`, or exports `next_n`, compiles, links and answers libpcre2; it was an internal error.
- K180: `--emit-ir` lists exactly when the compile ships a VM; a DFA declined for its size was refused as "the DFA engine".

Two new bugs found and NOT fixed (no numbers taken): see "New bugs".

## What was built

### K99
- Class: an allocation failure with no channel ends the caller's process. House rule: src/core/NOTES.md (K7, a library
  never aborts). Siblings: 42 lines declaring a detached `StrBuf` at c2da7b47c (src/dump 29, src/parse 8,
  src/gen/emit_subst.c 2, cli/main.c 3).
- Mechanism: the memfn kit's own `oom` precedent. `StrBuf.oom` is sticky: the failed buffer's `cap` goes to 0, so the hot
  path gains no test; later appends write nothing; `pcrec_sb_take` returns NULL. `pcrec_sb_carry_oom` moves a failure
  from a part to the text built from it. Attached buffers are unchanged.
- Public entries hit: `pcrec_limits_tsv` (its header already promised NULL) and `pcrec_cpu_targets_tsv` (it says so now).
- Found by the sweep and fixed: `--list-syntax`/`--list-families` printed `defect`/`unbuilt` for a row whose built-status
  probe ran out of memory (254 trials returned a wrong listing as whole); `--list-analyses` dropped columns (6 trials);
  two analysis listings returned NULL with an empty message.

Every caller of `pcrec_sb_take` / `pcrec_sb_take_err` (ruling R-1), and what NULL does there:

| caller | NULL now |
|---|---|
| src/core/compile.c, 3 (`out_c`, `out_h`, `out_ir`) | cannot happen: attached buffers, diagnosed by longjmp |
| src/core/sb.c `pcrec_sb_take_err` | fills `err`, returns NULL |
| limits_dump, cpu_targets_dump (public) | returned to the caller; the CLI prints "out of memory building this listing", exit 1 |
| axes_dump, schema_dump, syntax_dump ×4 (tsv, definitions, verbs, families), findings_dump `list_names`, rxt_source `pcrec_rxt_source_tsv` | returned; the CLI's one printer `cli_print_listing` diagnoses it, exit 1 |
| syntax_dump probe/explain, findings_dump ×3, measures_dump ×2, facts_dump, callouts_dump | `err` filled; the CLI prints `err.msg`, exit 1 |
| emit_subst.c `support_unit` | NULL; `pcrec_emit_support` returns it (CLI diagnoses), `emit_subst_info` marks the subst refused |
| emit_subst.c `out->c_src`, `out->h_src` | `pcrec_emit_subst` returns false, the output freed; `pcrec_subst_compile` refuses with a message |
| rxt_source.c `lib_chain_text` | no longer a caller: an arena scratch builder (R-1 (a)); it would have run `strlen(NULL)` |
| axes_dump ×5, syntax_dump ×2 inner buffers | no longer callers: read in place, failure carried |

tests/registry/registry_check.c calls `pcrec_syntax_tsv` without a NULL check; a test, left alone.

### K184
- Class: an emitter that opens its own bracket, called after text is already on the line. House rule: the bracket
  discipline of src/core/sb.c. Siblings: 1 emitter, 2 callers, both fixed at the one macro.
- `ENTRY_DECL` opens the bracket before the storage word; `pcrec_emit_next_decl` opens none.
- DEVIATION: the second request row is `{exported NEXT_N, kept SEARCH}`, not the entry's `{NEXT_N, 0}`. Without `search`
  in the closure, the wrapped DFA and VM shapes are refused by entries.c's `ENTRY_MATCHER_MASK` guard, on purpose: the
  search entry's emitter is the only writer of `<p>__find`. I tried widening the mask: 211 of 1,300 sampled utf8 cells
  failed to build. `abc` itself does compile under `{NEXT_N, 0}`.
- Twin question: `next_n` stays untwinned. No entry calls it, so a kept one is static under its own name.

### K180
- Class: a fixed reason on a branch whose population grew. House rule: a refusal names what the compiler recorded (K188).
  Siblings: 1 site. K188 had already replaced the fixed string.
- What was left: the refusal ran before emission, and the size decline (K177) acts after it. It now runs on the attempt
  that ships (`ir_refuse`, a first-match table). A captures verdict no DFA can have is an internal error.
- A refused `--emit-ir` now pays for a whole DFA emission.
- `RX_ENGINE_WHY` values, one witness each (rows in tests/core/run_core_tests.sh): `capture group`, a construct's name
  (`(?>...)`, possessive quantifier, `\K`, `(?R)`, `(?C1)`, `${name}`), `--engine=vm`, `dfa overflowed` (states, NFA
  states), `dfa over the emitted-size cap`, `lookaround DFA`. A DFA artifact states no reason. Families met in the corpus
  with no row of their own: the lookarounds, `(?N)`, `(?&name)`, `(?*a)`, `(?<*a)`, `>N context atoms`.
- docs/spec/cli.md §2.10¶1 and ir_listing.md [1¶3] state the rule.

### Sabotage rows
S5156 (detached buffer aborts), S5157 (a part's failure dropped), S5158 (probe out of memory read as an answer), S5159
(bracket mid-line), S5160 (refusal before the decline). S256 re-anchored: it now plants the attached half only.
S5161-S5165 unused.

### New bugs
1. A detached `Arena` (`cx` NULL) still aborts on allocation failure. Class: K99's, one allocator over. REACHABLE FROM THE
   PUBLIC API: `pcrec_compile` with `analysis` naming a file in `analysis_dirs` aborts in 1 of 2,768 failed allocations
   (`RxtSource.arena`). Also 11 of W10's 729 trials, in 5 listings. Sites: 9 (findings_dump 4, measures_dump,
   `pcrec_subst_compile`, `pcrec_emit_subst`, rxt_source's `src->arena`, cli/main.c's `esc`). An arena cannot fail sticky
   (its callers use the pointer at once), so it needs a longjmp channel: a design choice, not made here. W10 accepts an
   abort only at core/arena.c in marked rows, and prints the count.
2. The same `pcrec_compile` call returns -1 with an EMPTY message when `parse_src`'s own `calloc` fails
   (src/parse/rxt_source.c, 1 of 2,768 trials). The listings diagnose it in findings_dump.c; the compile path does not.

## Checks run
Each new check was run against the c2da7b47c sources.

| check | c2da7b47c | this branch |
|---|---|---|
| alloc_check W5, trials after the loop | 13 of 14 aborted | 14 of 14 diagnosed |
| alloc_check W10, 19 listings, 729 trials | every listing red | 718 diagnosed, 11 detached-arena aborts (noted) |
| check_entry_answers.py | 154 of 154 artifacts refused | 77 groups, 1,170 answers per request, 0 differences (44 skipped) |
| K180 rows | the size-decline row red, only it | 15 green |

Identity against the c2da7b47c binary, every distinct corpus pattern (6,322), C text + exit code + stderr: 0 moved in
each of byte/utf8 x auto/vm/dfa.

`--emit-ir` against the real compile, same 6,322 patterns under byte and utf8: 0 engine disagreements. 22 patterns with
embedded code are listed though their compile is refused without `--allow-code`; that is the documented describe grant.

At b3f234402, each `make` exit code read directly, all 0: strict, test-core, test-alloc, test-registry, test-cli,
test-compound, test-codegen, test-cpset-structure, test-rxtsource, test-doc-lint, test-spec-history,
test-cloud-population. One skip: test-rxtsource's W1.3 dogfood arm, which wants a pcrec-bench path from
another box. scripts/m6read_check_sab_anchors.py 0 stale; check_sab_reach_arms.py green.

tests/resource/run_resource_tests.sh (not on the brief's list) went RED on this change and was fixed: its census pins the
files holding raw `malloc` calls, and callouts_dump.c's one call is gone. Now 140 pass, 0 fail.

| sabotage | suite | result |
|---|---|---|
| S5156, S5157, S5158, S256 | resource | DETECTED, 1 fail each (the injector's verdict) |
| S5159 | compound | DETECTED, 166 fail |
| S5160 | core | DETECTED, 1 fail (the size-decline row) |

Not run: `make test`; the CLI's own NULL path (`cli_print_listing(NULL)`), which no test can force, as the injector
builds the library only.

Slips, all undone or harmless: I edited src/parse/rxt_source.c before asking, reverted it, and re-applied only the hunk
R-1 allows; one build log went to /var/tmp/pcrec-pcrec/oldcrash_build.log, outside my scratch directory.

## STATE AT HANDOFF
- OWED: none
- Rulings folded: R-1 (a) (main, 2026-12-23), the hunk applied and the caller table above.
- Two decisions for main: the detached-`Arena` channel, and the empty message in rxt_source.c (New bugs 1 and 2).
- Cloud runs dispatched on this commit as `oldcrash`: test, recidentity, and mechrows for the six rows above. Verdicts
  go to main; none is known here.

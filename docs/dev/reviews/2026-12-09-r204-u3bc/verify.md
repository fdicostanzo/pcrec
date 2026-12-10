# r204 u3bc verify (coordinator, INLINE: every CONFIRMED item was a quote claim or a one-call repro; calls recorded)

## CHECK-1 HOLDS
`kit/emit.sh subject|plant:S183 .coord/v/s183{s,p} 'a(?1)?(b)' --engine=vm` (Pattern header checked, abi 115); `diff`: the plant LOSES `if (!buffers) return rx__match(ctx);` and `if (!buffers) return rx__match_caps(ctx, capture_spans_out);`; `rx__search`'s NULL line stays. Row header line 52-53: "The plant stays `<prefix>_search_in`-only: the NULL-descriptor line is dropped where the entry is the search and kept for the match pair." Inverted.

## CHECK-2 HOLDS (by quote)
card_plt_self.sh `cell()`: `return "build-failed", [], b""`; `main()`: `if offenders or ok_cells < floor: fails += 1`, `floor = max(1, len(cases) // 2)`; build-failed cells tallied, never named, never failing. WITNESSES all run `PCREC` (default arm). Critic's wrapper run (check/card_breakvm.txt) PASS with build-failed=36 not re-run (the quote settles it).

## CHECK-3 HOLDS
`kit/emit.sh subject .coord/v/c3 '(a)|b*' --engine=vm` (one of run_residual_twins.sh's own cases); respelled line 420 `rx__match_caps(` -> `rx_match_caps(`; `gcc -O2 -fPIC -std=gnu11 -c`: unplanted `t rx__match_caps` count 0, PLT32 0; planted twin count 0, `R_X86_64_PLT32 rx_match_caps` 1 -> `misses()` (pairs a global with a SURVIVING local twin) reads nothing. S1304: `run_residual_twins.sh` in plants/S1304/tree (TMPDIR set): "8 passed, 1 failed", the one FAIL is `[twins-plant] the plant site (a call of rx__valid_upto) is absent: the control measures nothing` (the self-control, not the reading). Pre-existing for S1304; the subject's new comment claims the reading covers the matcher twins.

## CHECK-4 HOLDS, OUT OF SCOPE
S4443/S4444 SAB_BEFORE identical, SAB_AFTER differ in the comment only. Already found and ruled in r200 (k182fix review, its CHECK-4 + GENERAL-3, "S4443 and S4444 are one plant"): not this subject's.

## CHECK-5 = LANDING-1 HOLDS
`bash tests/ci/cloud_mech_check.sh tests/ci/cloud_mech_shards.tsv` in the subject tree: `DROPPED (in no shard): S4453`, rc=1; same in trees/merged (main's table).

## CHECK-6 PARTLY
Re-ran check/tn/t.py (base vs subject `abc`): clean pair TWIN (correct); forwarder `return rx__match_caps(ctx, 0);` -> normalized equal (HIDDEN: HOLDS); body `-1`->`-2` mover (control). Plant B as stated (drop `static\n` above the definition only) normalizes equal, but it does NOT export the twin: the earlier `static int rx__search(...);` prototype keeps internal linkage (C11 6.2.2p4/5). Dropping BOTH statics (.coord/v/t6.py) -> normalized NOT equal (a mover). So the "exported twin" half is REFUTED; the forwarder-arguments half holds.

## CHECK-7 HOLDS (by quote)
run_codegen_tests.sh ~3150: positive grep re-aimed to `rx__search`; negative grep still `return rx_search_in\(subject, ..., NULL\);`. The forward rungs now spell the reversed direction `rx__search_in(` (critic's `a(?C14)b`, `a${v}b` quotes; consistent with the subject's `fwd_own` hunk).

## CONTRACT-1 HOLDS
`build/pcrec -p x` and `-p x_` on `abc`, one TU including both .c files, `gcc -std=gnu11 -c`: SUBJECT `redefinition of 'x__search'`, `'x__match'`, `'x__match_caps'`, `'x__next'`, `'x__next_pos'`, `'x__valid_upto'`; BASE `x__next_pos`, `x__valid_upto` only (pre-existing F-1 class, widened 2 -> 6 names). Spec hunk (match_api.md §1, ~line 139-142) adds "and `<prefix>__<name>` the internal body an entry's exported symbol may forward to" as a reason the `__` refusal covers; the design's SPEC bullet says "NO new contract sentence".

## EMITTED-1 HOLDS
`kit/plt.sh subject .coord/v/e1 'abc' --emit-main`: edges `<main>: -> rx_search`. src/gen/entries.c:390-393 exempts `main` in a comment; the design (rev 12.2 3d-C) names no exemption; the card never passes `--emit-main`.

## EMITTED-2 HOLDS (pre-existing)
Critic's driver copy (emitted/drv/cd.{base,subject}, extra reqs) on the first pattern of pats.hex: BOTH trees `k-next`, `x-nextn`, `x-nextn-knext` refused `internal error: SIMD bracket: a scaffold bracket opened mid-line`. Loud refusal (no miscompile); entry requests are driver-tier only (no CLI/pcrec_options carrier). emit_iter.c:437 defines `_next_n` with literal `"%ssize_t %s_next_n("` (quote) while ENTRY_TWINNABLE_MASK includes NEXT_N (= STRUCTURE-4).

## STRUCTURE-1 HOLDS (by quote): decl_name (emit_dfa.c ~586), info_entry_ref EXPORTED arm, emit_forwarder head `"%s %s_%s(%s)"`, pcrec_emit_next_decl's `else printf("%s_%s")`; `twin` flag set true for STATIC regardless of the rule.
## STRUCTURE-2 HOLDS (by quote): `(void)fn;` emit_compound.c:133, `(void)matchfn;` emit_dfa.c:16292; emit_search_head ignores `fn` for SEARCH.
## STRUCTURE-3 HOLDS (by quote), latent: entries.c:345 entry_enc[] list membership => twinned; enc.c:220-229 `enc_is_twinned` (`t->inline_def || !(mask & t->id)` skip) decides the emitted twin; enc.c never calls the accessor (only pcrec_enc_twin_mark). Agree today (no failure observed in any critic's builds).
## STRUCTURE-4 HOLDS (by quote): see EMITTED-2; entries.c rows 297-298 are FROM next_n only; no row targets NEXT_N.
## LANDING-2 HOLDS (by quote): card_plt_self.sh has no static arm or instruction record (read in full). Critic's counter table (instructions:u, 36 runs) is the only record.
## LANDING-3 HOLDS (by reading): merge-tree conflict in run_recursion_identity.sh FILEPIN (main e948c3bb1 vs subject 8045606e2, neither contains the other's src).

VERIFY COMPLETE

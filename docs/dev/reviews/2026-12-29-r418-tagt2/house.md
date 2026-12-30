# HOUSE: findings, round tagt2 (r418)

Read: tag_design.md (whole), D247, the r416 carry list, F6 of r412, the src/ and spec diffs, emit_finish.c, the test and re-pin diffs, jobs/sweep.log, clean.txt, plants.txt. Paths below are in R/subject.

## Findings

### HOUSE-1 pattern_language.md says --engine=dfa reports moving groups "in every other pattern"
CONFIRMED. docs/spec/pattern_language.md 7.13¶3a: a tracked group beside `&` "is refused (¶4), also under `--engine=dfa`, which reports such groups in every other pattern (match_api.md §5¶3a)".
Observed: `emit subject ... --engine=dfa` refuses `(a)\1|(b)|c`, `\G(a)|(a)`, `(?:(a+)(?=bc)|(a+))` and `((a)|ab){0,4000}c`. cli.md 1.13¶1a, in the same change, lists exceptions.
Fix, one line: "which reports such groups in other patterns, with the exceptions of cli.md §1.13¶1a".
severity: doc; effort: minutes; blast radius: one contract sentence.

### HOUSE-2 limits.md gives a reason for the finish's state growth that the design says is false
CONFIRMED by the two texts. docs/spec/limits.md 3.3.3¶2b: "Its number of states can grow faster than the search's, since two places in a match that differ only in where a group began are two states."
tag_design.md section 1: "What a state's identity gains: nothing ... What was saved on the way differs, but that is data, held in registers"; section 2: "Raw states equal those without groups on all 28 and on 354 of 354 study patterns, by construction. After merging they do not: marks keep states apart."
The true reason: the minimizer cannot merge two states whose steps record positions differently.
severity: doc; effort: minutes; blast radius: one spec paragraph.

### HOUSE-3 pcrec_span_refuse's header comment is orphaned
CONFIRMED. src/core/internal.h, about lines 7932-7940: the new comment and declaration of `pcrec_refuse_groups` were inserted between "Refuses an `&` program with `msg` and `more` ..." and `pcrec_span_refuse`. That comment now sits over another comment, and `pcrec_span_refuse` has none.
Fix: move the new comment and declaration below `pcrec_span_refuse`'s declaration.
severity: maintenance; effort: minutes; blast radius: none.

### HOUSE-4 emit_span_match_def is a second copy of emit_match_def
CONFIRMED. src/gen/emit_comb.c: the new `emit_span_match_def` repeats `emit_match_def`'s body (the `found < 0` return, the start test, the length). Two things differ: the callee (`<p>__span` against `_search`) and the array size (`[1][2]` against `[<P>_NCAPS][2]`). The design's T2 row says "`emit_match_def` asks for group 0 alone". The copy drops the K28 comment that explains `{{0}}`, and a change to the match-here contract now has one more site.
General form: `emit_match_def` takes the callee and the size from `cx->job->finish`.
severity: maintenance; effort: small; blast radius: comment bytes of moving artifacts only.

### HOUSE-5 sibling: a third byte-set test writer, with a rule of its own that belongs in the class kit
CONFIRMED (shape); cost of leaving it is maintenance only.
`emit_finish.c` `intervals`/`choose`/`test_of` do what `emit_dfa.c` `scan_choice`/`scan_test` and the VM's class read already do: byte set -> PcrecCpRange list -> `pcrec_clskit_select` -> inline, kit or table text. Two things are new and live only here: (a) don't-care bytes (`yes`/`no`) widen the intervals; (b) "if the set needs a kit or table but its complement is a compare, write `!(rest)`".
General form: one clskit entry, "the test text for `yes` against `no`" (name, site, calls in; text and file-scope definition out). Unlocks (b) and (a) for scan edges and VM classes; trigger: the next emitter that needs a byte test, or a measured edge whose complement is one range. Not a fix-now.
The walk itself: emit_finish.c is the first "machine with step lists written as code, a label a state". Nothing more general is wanted until a second user (a finish reading past E for [CHECKERS] U6, or labels).
severity: design; effort: medium; blast radius: clskit callers.

### HOUSE-6 the design text is only partly brought to "as built"
CONFIRMED by reading; the design diff is 7 lines.
- Section 1, "The emitted finish", still says "called from every success site". Section 9 [T2] says the opposite ("Not through every success site"). Section 1 is not marked.
- STATUS line: "T1 BUILT" only; T2 not said.
- Sections 1 and 3 ("T2 re-counts the 28 in that form") and section 2 ("T2 records gcc's cost of its largest admitted finishes (F18)"): no number and no pointer in the design. The lane's evidence file names (instr28.txt, own_cost.txt) suggest the counts exist; I did not read them.
severity: doc; effort: small; blast radius: design only.

### HOUSE-7 the forced VM is asked about `named` patterns only, not "every captures-only pattern"
CONFIRMED for the standing suite. Design section 7, T2 gate: "`--engine=dfa` over every captures-only pattern against libpcre2 and the forced VM" (r416 F18 moved "the forced VM as second witness" to T2). tests/captures/moving_check.py `one()`: `if v and not (a.vm or pop == 'named'): return`, so the VM is asked only for `named`, where libpcre2 gives up, or under `--vm`. No caller passes `--vm` (run_finish.sh, FULL=1 included, the Makefile, the matrix). finish_clean.log, `anchored`: "the forced VM asked for 0, for 0 alone".
SUSPECTED that no one-off `--vm` run exists either (the report is denied to me); confirm from it.
Fix: FULL=1 passes `--vm`, or the design row says "named only".
severity: maintenance; effort: minutes; blast radius: tests.

### HOUSE-8 match_api.md's "search-filter" row says `_match` runs `<prefix>_search`
CONFIRMED. docs/spec/match_api.md, RX_DFA_MATCH value set: "`search-filter` | the entry runs `<prefix>_search` and rejects a match not starting at `ctx->pos`". On a moving artifact it runs `<p>__span`, which looks for no group (§5¶3a says `_match` makes no walk), so a reader could expect the groups' cost in `_match`. The design's spec list also names "the cost of a missing match-here": no new hunk; §3.2¶6 already states that cost in general, so only this wording is off.
severity: doc; effort: minutes; blast radius: one table row.

## PROBED-AND-HELD
- Design section 5 reader table: full move (--engine=dfa only, no `&`, not character-stepped), sr_captures, island_refuse, the --engine=dfa refusal, ir_refusals, gf_fixed, PcrecSuccess subject/length: all built. A grep of every `CAPV_`/`caps_verdict` comparison in src/ found no reader that misses MOVING (select_engine.c:1721 is FIXED-only: T3's).
- T2 row: the verdict, the finish as code, the register source (`moved[]`), search, match-here, retry, compound retry, and the spec list (cli 1.13 and 2.10, tuning 2.63, pattern_language 7.13 and 4.5, limits, lib/pcrec.h RX_NCAPS, match_api give-up text) are present.
- r416 carry: plants `before` (S5904) and `loopend` (S5905) built; the two orderings dropped and said in section 9; declined patterns' default groups built (`declined` population); F10/F11 are before T3.
- D247: --engine=dfa only. BASE against SUBJECT without the flag: movers=0, asymmetric=0 in every stream (jobs/sweep.log, 9549 rows). No existing artifact moves, so no abi bump is due (D94, D207).
- Re-pins: src/srccli/genenc +1 (emit_finish.c); corpus +1 file, +21 blocks (moving.rxt), lines and C3 +725 alike; d3 +19 compiles, census +1, records +3 (said in the row); axes --engine=dfa floor 12370 -> 8640, half the new 17288, since fewer patterns are refused; 3 give-up allowances, each with a reason; startset +14, 0 gone. No coverage seen given up: the six fixed_cases.tsv `refused` rows became `moving` rows and two new refusals were added; core K180 keeps the old check with `\G`.
- All 17 rows S5904..S5920 are in the cloud shard table; src/gen, src/opt and tests/captures CLAUDE.md are updated.
- 20 patterns through `emit subject --engine=dfa`: each refusal is true of its pattern; a search over a limit gets the ceiling's message (1.13¶1b), a finish over a limit gets 1.13¶1a's.
- r412 F6: `\w+&~(a+)b` and `(a)|b&c` with `--features bool-ops,all` are refused identically on base and subject, with and without the flag (8 compiles each pattern pair).
- No stale "no artifact holds one" text left in src/, lib/, docs/spec or tests/captures.
- About 45 pcrec compiles, no gcc run, no subject strings (answers are another lens's); longest subject: none.

## Not reached
- Lane evidence and report (denied bodies): the gcc and pcrec cost numbers and the F14 copy counts are unchecked.
- Plant results after S5911 and the bodies of S5904..S5920 (checks lens).
- For checks, one line: the `moving` mech arm scores on `checks failed:` (moving_check.py only); a red of moving.rxt inside run_finish.sh sets rc and a FAIL line but not that count.

## End
CRITIC COMPLETE

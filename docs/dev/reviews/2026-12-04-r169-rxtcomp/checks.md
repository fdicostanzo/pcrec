# r169 rxtcomp: checks lens findings

## Findings

### CHECKS-1 (CONFIRMED, doc, effort XS, blast: one comment + K175 text) the "call-bearing routes the VM, A1 declines" rationale is wrong for the cases it names
src/core/compile.c ~3431 (the [K175] comment) and the K175 FIXED paragraph say a composer-bound tree "is call-bearing,
which routes the VM and which A1 declines". Repro (SUBJECT build/pcrec-harness, --features all):
`.rxt`: `pattern (?<d>ab)` `name d` / `pattern ^(?&d)|c$` `name t` -> RX_COMPOUND "none" but RX_ENGINE "dfa"
(same for `^\g<d>|c$`, `^(?&d)?|c$`, `^(?&d){0}ab|c$`; the `--pattern` form `(?(DEFINE)(?<d>ab))^(?&d)|c$` gives the
same none/dfa). So the engine is NOT the VM; what declines is some other conjunct (A2 kept_never/DEFINE, or A1's
route/BOUND reads), not shown by the CLI (the verdict is a unit-test hook, emit_in->comp_verdict). Behaviour is right
(entry-point-invariant, matches --pattern in 4/4 shapes), only the stated reason is unverified/wrong; spec
match_api.md 3.7 para 4 states the safe form ("call-bearing ... ships the plain artifact") and is fine. Fix: reword the
comment to "the rows' own conjuncts decline it (observed: engine dfa, compound none)", or name the conjunct after
reading comp_verdict. Section (6)'s d.rxt control checks only the stamp "none", so it would also pass if a future row
admitted for a different reason than the claim; that is acceptable (it pins the observable).

### CHECKS-2 (SUSPECTED, design/maintenance, effort S, blast: tests only) no standing entry-point differential; K172 and K175 are the same CLASS
Class: a compile decision keyed on which ENTRY the caller used (K172: harness levers, K175: defs/compose). The corpus
runner compiles via --pattern (tests/harness/run.sh block_pattern_source) so the whole .rxt target path has no byte
compare except section (6)'s two patterns, held equal on features all/byte/default engine/no flags/one target. My
sweep (10 patterns x 13 option sets, plus directives, -o -, -o DIR, two targets, --allow-code=c, code-header,
harness levers) found NO third member: the only other reads of defs/compose/emit_in that are not option plumbing are
rxt_find.c:305 (analysis chain also reads the FILE's own analysis rows: a file-declared option, same as --analysis,
not a pattern decision), mod_code.c:284 (code reach, code only), mod_backrefs.c:773 (defer only for file names).
General form + unlock: one corpus-wide "same pattern, --pattern vs one-target .rxt, same normalised bytes" differential
(normaliser: .name, header basename). Trigger per D77: a THIRD member of the class; until then section (6) is the
priced answer. Not a defect in the change.

### CHECKS-3 (CONFIRMED, nit, effort XS) section (6)'s comment block has a dangling sentence and the byte cmp skips the header
tests/compound/run_shell_checks.sh (6) header: "...while a file whose / definitions the pattern never names does not
decline." is split across a wrapped comment line (reads as a fragment). k175row compares only x.c; x.h was identical in
my probe (diff empty) so nothing is lost today, but a header-only entry-point difference would go unseen.

## PROBED-AND-HELD

- Witness (6) on SUBJECT: 5/5 PASS (33 checks passed overall). On PLANT S3984: 4 FAIL (both k175rows, the lever row,
  the u.rxt unused-definition row), 1 PASS (d.rxt: "none" either way, correct, it is a control of the intended
  difference and cannot go red on this plant). Each failing row fails for its stated reason (stamp text printed).
- Control rows: the `split` control (--pattern stamps split) guards "measures a compound at all"; norm cmp only
  rewrites `.name`, adequate (a/x.c vs b/x.c differ only on line 491 `.name`); x.h identical.
- Other old shapes (by reasoning, a compile gate cannot be hand-planted in an emitted .c): gate on `defs` only or on
  `compose` only = identical to the old gate for every .rxt (both always non-NULL via pcrec_compile_defs), caught by
  the k175rows; gate on "file declares any definition" (defs->n>0, i.e. defer_file_refs) passes the two no-definition
  k175rows but is caught by u.rxt (unused definition must split); gate on emit_in non-NULL: caught by the lever row
  (emit_in is set by harness) and probed with --allow-code=c / code-header (emit_in set, still split).
- S3984 SAB_REACH_POP `^k175row '` min 2: counts exactly the two call lines (the definition line is `k175row() {`,
  not matched); SAB_BEFORE occurs once in compile.c; suite `compound` runs run_shell_checks.sh (run_compound_unit.sh:79).
- S693 re-aim: SAB_BEFORE 113 = emit_dfa.c:55 current value, AFTER 112 = main's number at the base; detector is
  run_codegen_tests.sh [DD-14.FB] ABI_EXPECT=113 (rx_info.abi VM and DFA), unchanged.
- Entry-point sweep: 130 SUBJECT comparisons (10 patterns x 13 option sets: none, -i, -e utf8, --ucp, --engine=vm,
  --engine=dfa, --no-captures, --tune=speed/min-size, --step-budget, -e utf8 -i, --harness=no-compound,
  --fno-step-budget) --pattern vs one-target .rxt: 130 same (stamps and normalised bytes; 23 splitting, rest none or
  both refused identically); directives flags i / encoding utf8 / engine vm / budget steps / features all vs the CLI
  flag: same; +11 patterns with an UNUSED definition in the file (probe_d.sh): same; --allow-code=c, code-header,
  harness levers: same; -o - and -o DIR with two targets (called-definition target none, other split); BASE showed the
  expected STAMP-DIFF. Pattern lengths 5 to 34 chars (min `é|^ü$`, max
  `(?(DEFINE)(?<d>ab))^(?&d){0}ab|c$`). About 330 compiles of the 600 budget.
- Not probed: tune/measures config-row directives (need a `config` block), --emit-ir/--emit-facts (query surfaces,
  --pattern only; ir_out stays COMP_OFF by design).

## End

CRITIC COMPLETE

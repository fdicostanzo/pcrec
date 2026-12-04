# r169b closure check: lane/rxtcomp2 (80216055a) vs lane/rxtcomp
Built review tree (worktrees/crit-rxtcomp2) and the parent (git archive in scratch/par), niced.

## Q1 F1 same choice, one path, named decline: CLOSED (one residual note)
- Inline `^(?&d)|c$(?(DEFINE)(?<d>ab))` --pattern: RX_COMPOUND split. .rxt (d=ab from a sibling `pattern ab / name d` block): split. Matcher text identical to inline modulo name/pattern comment/group-name table.
- One path: compound.c walk_part passes `w->cx->defs, w->cx->compose` (the parent's own record, no copy) into part_compile -> pcrec_compile_driver. Plants S3987 (copy) and S3985/S3986 (NULL defs/composer) target exactly that.
- Extra shapes, all inline=split, .rxt=split (probe.sh, s1-s6): define used in both halves `^(?&d)|(?&d)c$`; define referring to a define `(?&e)y`; `^\s+(?&d)|\s+$`; `^foo(?&d)|bar(?&d)$` with d=a(?:b|c); `^(?&d)+|c$`. No --pattern vs .rxt divergence.
- Failed part compile named: tests' walk-hook driver (built by hand): plain=admit, defs=admit, fail=A1b (composer refuses on a part compile -> verdict A1b, not A2). 
- Residual (not a fault of this lane): include. `include "frag.rxt"` supplying the `d` block does NOT make `(?&d)` resolvable (error "(?&d) refers to a capture group named 'd'"), identically on parent and rxtcomp2, so there is no include shape to diverge. Also I could not provoke a part-compile refusal from the CLI, so "readable in the stamp/WHY" is verified only at the walk-hook (verdict string) level, not as CLI stamp text.

## Q2 answers: CLOSED
s1-s6 compiled via .rxt with --emit-main, split (default) vs `--harness=no-compound` (stamp forced-off confirmed), 364-707 subjects each (all strings over the pattern's alphabet to length 5, plus extras), compared against libpcre2 (docs/design/eng_brep_measurements/probes/pcre2_ctypes.py): 0 mismatches for either build, all six shapes.

## Q3 --pattern bytes vs lane/rxtcomp: CLOSED
20 patterns (compound, defines, lookbehind, backref, atomic, classes), --features all, identical output name in separate dirs: x.c and x.h byte-identical for all 20 (0 diffs).

## Q4 text sites and F2: CLOSED
Sites (compound.md B.4 A1b row, abi_changelog 112->113 entry, known_issues K175 FIXED text, match_api 3.7 p4, compile.c comment) all state the true mechanism (part compiles take the parent's defs+composer; refused part = A1b); consistent with code (a1b_q_compiles = walk_part(Q)==0 || rep.decline; F's refusal stays A4). The known_issues text honestly corrects the first fix's reason. F2: tests/codegen/run_codegen_tests.sh abi narrative now contains "112->113: [K175] ...". Spec p4 no longer claims call-bearing declines.

## Q5 witnesses and plants can go red: CLOSED
Clean tree: run_shell_checks.sh section (6) all PASS, 0 failed. Scratch copy with S3985's edit applied by hand (defs -> NULL in walk_part's call), rebuilt: "FAIL: (6) K175 the .rxt target calling its definition stamps 'none' where the inline spelling stamps split", checks failed: 1. Control rows still pass. S3988's counterpart (walk-hook fail -> A1b) is in run_compound_unit.sh, verified green on the clean build; I did not apply S3988 (it lives outside section (6)).
Note: plants S3985-S3987 are detected by section (6)'s defined-target pair and the walk-hook rows; S3988 only by the walk-hook row.

## New findings: none.

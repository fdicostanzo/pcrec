# rxtcomp2 report: K175 finished per review r169 F1/F2/F4 (parts compile with the parent's definitions)

Last ruling applied: none (rxtcomp2_rulings.md empty at every checkpoint). Owner principle, K175, 2026-12-04: "why would the source of the pattern affect the choices used to build it? Everything else being the same, I'd expect the compound breakdown, if any, to be based on the pattern itself, not where it was written."

## Premise test
TRUE on the branch before the fix (build of lane/rxtcomp2 at its start): a one-target `.rxt` with `pattern ab / name d` and `pattern ^(?&d)|c$ / name t`, `build/pcrec-harness --features all`, stamped `RX_COMPOUND "none"`; `build/pcrec -p rx --features all --pattern '^(?&d)|c$(?(DEFINE)(?<d>ab))'` stamped `"split"`. After the fix both stamp `split`.

## F1
Mechanism (true one, review r169 F1): `walk_part` handed `part_compile` only the target's bare text and the options; `part_compile` called `pcrec_compile_driver(..., NULL, NULL, ...)` (src/core/compound.c), so each part re-parsed `^(?&d)|c$` with no definition set, failed ("refers to a capture group named 'd'"), and the row declined silently (it read as A2).

Fix, ONE path: `part_compile` takes the parent's `defs` and `compose` and forwards them; `walk_part` passes `w->cx->defs` and `w->cx->compose`, the same two pointers the parent compiled with (not a list, not a copy). `pcrec_compile_part` (the library entry) passes NULL, NULL as before. No public API moves, no `--pattern` byte moves (defs and compose are NULL there).

A part compile that fails is never silent: a new `CC_PRE` conjunct `A1b` ("Q's part compile was not refused outside the derivation", `split_conj[]`, src/core/compound.c) names it. The derivation's own decline (`rep.decline`, `(?m)^a|b$`) also refuses the compile and stays A2's, so the recorded decline population does not move (declines.tsv unchanged: A1=37 A2=2 A5=40 admit=44 refused=3, 0 failures). The verdict is the walk's `comp_verdict` (the unit drive's WHY); the `RX_COMPOUND` stamp's closed value set is untouched. F's refusal stays A4's.

Witnesses:
- tests/compound/run_shell_checks.sh section (6): the defined-target pair (`.rxt` `define d = ab` vs the inline DEFINE spelling, both must stamp split; the old branch said none) and the unused-definition control; 5 rows green in the test-compound run.
- tests/compound/compound_drive.c `walk-hook` + tests/compound/run_compound_unit.sh: a stand-in composer and a sentinel definition set, three rows: `plain` admit (control), `defs` admit (a part compile sees the parent's sentinel record, pointer identity), `fail` A1b (a part compile that refuses is named, and the part reached the parent's composer at all).
- Plants (applied by hand, rebuilt, reverted; the matrix rows are OWED in rxtcomp2-mech): S3985 (part gets NULL defs) -> `defs` row A1b and d.rxt stamp none: red; S3986 (part gets NULL composer) -> `fail` row admit and d.rxt none: red; S3987 (part gets a COPY of the definition set) -> `defs` row A1b: red (green on the shell rows by design, only the identity row sees it); S3988 (A1b always holds) -> `fail` row A2: red. S3984 (old gate) as before. REACH_POP lines in each plant. S3989 not used.

Answers: every newly splitting target equals the unsplit one. 7 `.rxt` targets with definitions (calls in both arms, a call under `+`, a nested definition calling another definition, `\A`/`\z` floors, `(?i)`), each compiled with the default build (`split`) and with `--harness=no-compound` (the plain artifact), 30 subjects each, `--emit-main`: 210 answers, 0 differences (matches seen on non-vacuous subjects). The unsplit artifact is what the repo's G2/G4 differential holds to libpcre2 (test-compound's B4 G2+G4 and G1 sections passed against libpcre2 10.46 in the same run). `(?:^(?&d)|c$)x*` stays none by A1 (not pin-only), as inline.

Text at the five false-mechanism sites, now stating the true one: src/core/compile.c (the walk comment), docs/spec/match_api.md §3.7¶4 sentence 3 (now: a target calling a definition decides as the inline DEFINE spelling does, each part compiling under the target's definition set; a refused part declines at A1b), docs/dev/history/abi_changelog.md 113 entry, docs/dev/known_issues.md K175 FIXED paragraph (with the r169 correction), tests/compound/run_shell_checks.sh section (6) header (rewrapped, F4). Also docs/design/compound.md §B.1's conjunct sentence (A1b) and tests/compound/CLAUDE.md.

## F2 and docs
F2: tests/codegen/run_codegen_tests.sh's abi transition narrative (the message ending at 111->112) now ends with "112->113: [K175] ...". F4: the (6) header rewrapped with F1's text; x.h noted as identical in every probe (header-only gap NOTED, no change). F3 NOTED (trigger: a third member of the class or this fix's follow-on sweep). abi stays 113 (not yet landed). abi reader grep re-run: `PCREC_ARTIFACT_ABI` 113 (src/gen/emit_dfa.c), `ABI_EXPECT=113`, match_api.md's abi sites, S693 (113 before, 112 after), no stale current-tense 112.

## Gates
- make strict: clean (`strict: whole tree compiles clean with -Werror -Wshadow`).
- make test-compound: PASS (B4 declines 12 controls / 114 candidates, 0 failures; walk-hook 3 rows; section (6) 5 rows; shell rows; G2+G4, G1 against libpcre2 10.46).
- `python3 scripts/m6read_check_sab_anchors.py`: all runner plants apply (81 plants, 89 edits).
- --pattern bytes vs the abi-113 baseline build (`scratch/rxtcomp/base113`): 114 patterns of split_cases.tsv, 0 movers. The full --pattern identity is the sweep's argv streams (OWED).
- .rxt movers: only targets whose pattern the compound rows admit and that call a definition (newly split); no other population moves in the sample above. The sweep's `composition` stream lists them (OWED).
- test-rxtsource, test-registry, test-codegen: see STATE AT HANDOFF for the local result; the queued make test repeats them.

## STATE AT HANDOFF
Branch lane/rxtcomp2, committed. Last ruling applied: none. Owed queue keys (all queued behind k172fix2's jobs; dry-run and add clean): `260-rxtcomp2-test` (make test via perfrun), `260-rxtcomp2-mech` (S3984 S3985 S3986 S3987 S3988 S3974 S3975 S3976 S3797 S3798 S71 S693; S3989 not used), `260-rxtcomp2-sweep` (--ref-bin `/var/tmp/pcrec-pcrec/scratch/rxtcomp/base113/build/pcrec`, the abi-113 baseline without the K175 hunk, so the abi digit is not a mover; movers declared: `.rxt` composition artifacts of targets that call a definition, plus the first lane's compound `.rxt` movers; argv streams 0; do not remove the base113 scratch tree before it ends). A fresh agent reads the three verdicts; if test-codegen, registry or rxtsource moves a pinned `.rxt` compound stamp, re-pin it as a K175 consequence. Local section results (rxtsource, registry, codegen): see the addendum below.

## Addendum: local sections
rxtsource, registry and codegen were started locally at PROCS=4 (logs: /var/tmp/pcrec-pcrec/scratch/rxtcomp2/t-rxtsource.log, t-registry.log, t-codegen.log; completion lines in /var/tmp/pcrec-pcrec/scratch/rxtcomp2/t-all.log, one `test-X rc=N` per section). Not complete when this report was written; the queued 260-rxtcomp2-test repeats them and is the verdict.

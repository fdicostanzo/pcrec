# r169 rxtcomp process log (coordinator)
- freeze 2026-12-04 14:51: SUBJECT b657865e5 (lane/rxtcomp), BASE f825e8e58 (lane/k172fix2), main 28f0736c8 (decisions/plan freeze).
- FREEZE NOTE: ruling rxt-compound-same has no record beyond the K175 header on the branch; COMMON quotes the launcher's verbatim owner text.
- builds: subject/base/plant S3984 each <1 min at -j2 niced, rc 0. Kit smoke: subject split / base none / plant none, answers equal + oracle equal.
- setup observation: tests/harness/run.sh compiles corpus blocks via --pattern, so the .rxt TARGET path (pcrec_compile_defs) has almost no corpus answer coverage.
- 14:55 launched correct (opus) + checks (sonnet), unnamed, parallel. checks ended ~14:59 (261 s, ~330 compiles), correct ~15:03 (508 s, ~730 compiles). Both final replies undeliverable (expected); both files complete, lanecheck .done present for both.
- No brief confusions observed; no blinding leaks noticed. Both lenses found the same root (false rationale) from two sides: checks by the engine stamp, correct by reading part_compile and constructing the inline-DEFINE split. Overlap 1 of 5 findings; acceptable (the root is the change's central claim).
- Verification inline (one-call repros): CORRECT-1 repro re-run (none/dfa vs split; --pattern bare text rc 1); answers of the inline split == libpcre2 on 6 subjects; CORRECT-2 grep count 0; part_compile site quoted.
- Draft at ~15:08.

## Process observations
- The run kit's ENGINE stamp column paid off: checks refuted "routes the VM" in one call.
- Setup surfaced that tests/harness/run.sh never reaches pcrec_compile_defs for ordinary blocks; COMMON said so, which steered correct to build its own answer pool instead of trusting corpus green.

## Proposed changes
- Lens table, "general form (bug fix)" row: add "for a fix that deletes a gate, name the conjunct now doing the gate's job by file:line and probe that it fires for that reason" (r169 F1: a 5-site false rationale, found twice).

## Framework notes
- A light 2-critic round with a prebuilt 4-script kit completed in ~13 min wall from launch to draft; the coordinator's setup (~4 min of builds) dominated nothing. Fits small bug-fix subjects well.

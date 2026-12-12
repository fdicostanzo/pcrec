# mech1211tri — triage of the red mech kind, cloud full suite on main 8ebbb8813

Run 48879391263 (branch cloud/main/mech/suite-8ebbb88), conclusion failure. Red shards: 2/90 and 81/90 only
(the `gather` job is red as a consequence). Three red rows in total.

| row | shard | cloud reading | class | fix | re-run verdict |
|---|---|---|---|---|---|
| S219-pinned-seed-conjunct-dropped | 2 | NOW DETECTED vs expected UNDETECTED | test-row drift (expectation) | flipped to DETECTED, new measured figure | local: DETECTED, reach:ok(1/1), searchpinned:0fail/17pass, corpus:4fail/120420pass |
| S4030-prime-never-applies | 2 | ANOMALY, plant does not compile (`rx_forward_primed_seed_state` undeclared) | test-row drift (plant covers one of two readers) | second plant site added | local and cloud: DETECTED, prodemit:71fail/18pass, 0 anomalies |
| S3061-run-floor-wraps-unclamped | 81 | ANOMALY, no count scraped from g2pres | NOT fixed: see below | none | reproduced in the cloud and locally |

## S219

The four corpus failures are all in tests/lookaround/d27_restart/empty.rxt (lines 22, 23, 55, 56): `(?<!a)` and
`(?<![ab])` at startpos 1 answer `match 1 2` / `match 1 3` where the oracle has `match 2 2` / `match 3 3`, and
`count 3` where it has 2. That corpus (restartland) landed after the 2026-09-03 UNDETECTED measurement, so the row's
"no witness exists" premise no longer holds. The expectation is flipped and the row header says why (the old
derivation text is kept). A first version of the DOC_FIGURE contained backticks inside the double-quoted string;
bash ran them as command substitution and the cloud re-run of the row failed (`!a: No such file`). Fixed in a second
commit; sourcing the file now yields `SAB_EXPECT=DETECTED`. The cloud re-run of S219 with the fixed file is OWED
(see below).

## S4030

Cause: U3 3d-B's `seed_cell_at` (src/gen/emit_dfa.c, the forward restart reseed) tests
`pcrec_dfa_seed_rows(f->d) > 1` itself rather than the selected row, so with `seed_primed_applies` planted false it
still named the table `seed_table_primed` no longer emitted. Fix: SAB_FILE2/BEFORE2/AFTER2 plants that reader too.
Class note for the owner: the two readers of one fact (the row's applies-predicate and `seed_cell_at`'s own test) can
disagree in a product build too; today they agree, so this is not a defect, but it is the shape the house rule on
one mechanism per fact warns about. Not changed here (src is out of scope for this lane).

## S3061 (unresolved, STOP-class for the owner of memfn/tests)

The g2pres arm prints no `checks passed:` line, so the matrix scrapes no count and reports ANOMALY. In the cloud the
row ended after about 100 s (shard 81 and the re-run alike) and left no g2pres.log in the artifact. Locally (boxlock,
KEEP=1) the same arm runs far longer: the default-lever recording driver (`<tgt>.0.rec`, the `--records` run in
memfn/tests/run_g2_pres.sh, which has a hard 600 s `$TIMEOUT_BIN`) spins at 99.9 percent CPU until the 600 s cap on
the x86-64-v3, x86-64 and generic passes; the run-tie-left passes (`.1`) finish. Its output is cut at the 32 KiB
stdio buffer, so no cells line prints and every pass FAILs "the recording driver printed no cells line". Passes times
600 s exceed the matrix's 3600 s arm wall (MECH_ARM_WALL), so the arm is killed before the runner's own summary.
measured_mech.tsv records this row at 79 s, so the stall is new. The plant (`lo - N` unclamped, wrapped to about 2^64)
is the cause of the spin; I did not find which recorder loop consumes the wrapped floor, and a gdb attach was refused
(ptrace scope). Why the cloud ends at about 100 s while the box spins is also unexplained.

Classification: not a cloud-environment gap (the box reproduces the missing count), and not shown to be a product
defect (it needs the plant). Most likely drift between the kit's recent landings (U2/U3 kit_pos.c, kit_pick.c,
winfix) and this plant: the default-lever recorder now iterates from a wrapped floor instead of failing W-K1b's answer
as the 2026-11-11 hand measurement did (`run_g2_pres.sh --plant S3061`, whose own pass form is still the instrument
named in the row). I made no edit. Suggested fixes, for whoever owns memfn/tests: (a) bound the recorder's wall or
cell count under a plant, or have the matrix arm use the runner's `--plant S3061` pass form, so the row terminates in
minutes; (b) then re-measure and set SAB_DOC_FIGURE.

## Validation

- `make -s test-plan-lint`: PASS (checks passed 2, failed 0).
- `make strict`: see the handback message (run at the end; this branch changes only tests/mech/sabotages files).
- Cloud rows re-run: run 48912609228 (S219, S3061, S4030): S4030 DETECTED; S3061 ANOMALY as above; S219 red only
  because of the backtick bug, fixed afterwards. OWED: one more `scripts/cloudrun --owner mech1211tri --kind mechrows
  --rows S219,S4030` on the final commit.
- No DELIVER block existed for this lane, so `scripts/lanecheck` was not run.
- Scratch trees under the temp root (pcrec-mech-sabotage.4mdFAL and the earlier gZIsEm, already removed) are cleaned
  once the local S3061 arm exits at its 3600 s cap.

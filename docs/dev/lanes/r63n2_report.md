# r63n2 report: K229 / R-63, the n2sample census red

Lane r63n2 (sonnet), branch lane/r63n2 cut from lane/memfn-r63 at 56149479f.
STOPPED AT STEP (3) by the brief's own rule: the repair is in `memfn/src/`
(no build go). The exact repair is committed as a diff, validated on a
scratch copy: `docs/dev/lanes/r63n2_evidence/k229_repair.diff`.

## Reproduction

Premise holds. Mac, tip 56149479f, `CC=gcc-16 JOBS=8 bash tests/memfn/run_n2_sample.sh`
(about 90 s, build included; it takes the scratch `N2_LOCK`, not the Mac suite lock):

    == N2 DONE rc=5 would_decline=132 noend=0 floors=NOT-APPLIED,reason_stale=0,reach_dropped=0,ask_mismatch=0 ==

Report section 2 (the census's own table), 132 = 44 per arm x 3 arms:

| table | declined row | chosen | failing fields | count |
|---|---|---|---|---|
| wfE | E-func | E-stmt | form:R2:STMT, handoff:R2:ASSIGN | 60 |
| wfA | A-parked | A-mass | entry:R2:NOENTRY | 57 |
| wfA | A-parked | A-floor / A-model | entry:R2:RESEED | 6 + 6 |
| wfE | E-func | E-stmt | form, handoff, wfloor:R2:W_EXPR | 3 |

Bisect (git archive of a merge on this branch's first-parent line, same script, rc and count):

- `a623ced02` (R-28, 2026-10-22): `PASS ... rc 0 (would_decline 0)`.
- `c4164f15b` (R-29, D172 S2, the window family, next merge): `census rc 5`.

So the red dates from the window family's arrival (the tables `wfA`, `wfE`),
NOT from 813f43ec8 (K229's date; that merge only carried the first sighting).
Corroboration: lane keepbyte3 (docs/dev/lanes/keepbyte3_report.md line 65) saw
"would decline 24 on a10e87d3b ... all in the word tables wfE and wfA" on a
3-pattern smoke and shrugged it off as pre-existing; the FULL census has therefore
been red the same way (N2-FLOOR-DRIFT's full-census run read only its floors).

## Ruling proposed

PROPOSED for the kit manager (the kit manager rules; this lane does not).

**The ROWS are wrong; the census is right.** Proposed ruling text:

> K229: the window family's rows E-func, E-stmt (Table E) and A-parked,
> A-model, A-mass (Table A) are asked at sites their own contracts decline,
> because their predicates (`holds`) do not state the facts their contracts key
> (form/handoff/wfloor; entry). That is N2's defect class (a row whose
> predicate holds wider than its contract: M7's `inplace_applies`, and n2fix's
> "P0's predicate looser than its contract", journal.md line 2389). The census
> counts it correctly. Repair: each such predicate states its contract's key.
> The family's tables are not exempt from N2's zero rule; none was ruled so.

Evidence, with commands:

1. The census rule is the kit's own definition, not a census quirk.
   `memfn/docs/trace_format.md` (lines 81-91): `would_decline=1` iff "the gate
   MOVED the selection, i.e. the first row whose predicate held was declined".
   `docs/design/memfn/row_contracts.md` line 160: N2 "must show ZERO would-decline
   verdicts on pcrec sites; each one found is fixed in `uses`/`serves`".
   `memfn/src/compose.c` lines 63-70, 95-100: the gate reads the contract BEFORE the
   predicate; a trace build asks the predicate anyway so the record says whether
   the gate moved the selection. The legacy arms comply (their `applies` carries
   the form: `ofsskip_applies`, contracts at `ofsskip.c:1089-1091`).
2. The two rows' predicates do not read the contract's key.
   `grep -n "e_legacy_holds" memfn/src/window_frame.c`: lines 95-96 give
   BOTH E-func and E-stmt the one predicate `e_legacy_holds`, which never reads
   `form`/`handoff`; `ct_e_func` keys FUNC/RETURN/W_SUBJECT, `ct_e_stmt` keys
   STMT/ASSIGN|ON_MISS (lines 80-81). So at every STMT site E-func is asked, holds,
   and the gate moves it to E-stmt (60 + 3 cells).
   `memfn/src/window_stop.c`: `a_parked_holds` (line 40) reads only k0's
   verify-YES core fact; `ct_a_parked` keys `entry` PARKED (line 201), and
   `entry` is a host-STATED fact (`mf_entry`, memfn.h:666; classed by `cl_entry`,
   gate.c:580). `a_model_holds` / `a_mass_holds` have the same gap (RESEED / NONE).
3. Nothing ruled these declines acceptable: `grep -n "wfE\|wfA" memfn/docs/journal.md
   memfn/docs/responses.md` with "decline|census|N2" returns nothing; the only
   mention is keepbyte3's "not caused by KEEP".
4. The repair moves no walk result: the gate already declined each of these rows,
   so predicate-false lands on the same next row (the sample's chosen rows are
   unchanged, section 2 above); see Validation for what was run.
5. Control against the K35 trap (a check sharing a source with what it checks):
   the repair states the contract's key from the SITE (`s->form`, `s->handoff`,
   `s->wfloor`, `alts[ai].entry`), not by calling `gate_check`. A predicate that
   asked the gate would make the census vacuous for these tables.

Class: predicate narrower-than-contract mismatch in a first-match kit table.
Sibling count (D203): tables walked by `kit_walk`:
`grep -c "kit_table .* = {" memfn/src/*.c` lists the tables; the window family
has five (wfA 5 rows, wfM 3, wfE 4, wfS, plus `fd` rows). The sample reaches
wfA and wfE only. wfM (`m_one_holds`, `m_margin_holds`, `m_parked_holds`: `na == 2`
against contract alts MANY) and wfS were NOT exercised by the sample's 12
patterns; only the full census (a slot run, N2-FLOOR-DRIFT's due run) can say.
Honest reading: 5 rows are named defective by evidence; the other window rows are
unmeasured, not clean.

## Repair

NOT APPLIED (memfn/src/ needs the build go). The diff, validated on a scratch copy
of this tip, is `docs/dev/lanes/r63n2_evidence/k229_repair.diff` (2 files, +37/-3):

- `window_frame.c`: `e_func_holds` (form FUNC, handoff RETURN, wfloor not EXPR,
  then `e_legacy_holds`) and `e_stmt_holds` (form STMT, handoff ASSIGN|ON_MISS, then
  `e_legacy_holds`) replace the shared predicate in `wf_erows[]`. An unstated
  `wfloor` is admitted: no row uses it, so the gate never declines it.
- `window_stop.c`: `entry_is()` and its use in `a_parked_holds` (PARKED),
  `a_model_holds` (RESEED), `a_mass_holds` (NONE). The floor and empty rows key
  nothing and are unchanged.

Scratch result with the diff applied: sample `rc 0, would_decline 0, noend 0`
(`== N2 DONE rc=0 ...`, "PASS: N2 sample"). Intermediate step worth knowing:
with only E-func/E-stmt/A-parked fixed the count fell 132 to 6 and the census then
named A-mass (entry:R2:RESEED), which the A-parked decline had been masking; so the
three-row Table A fix is one change, not two.

Abi/spec: none expected (no emitted byte moves: the gate declined the same rows
before); the kit's own gates (G2 quick, rows, identity) are the proof, see below.

## Standing home

The class: scripts that are matrix arms ONLY. Method (the counts are reproducible):

    grep -oE '\$tree/(tests|memfn|scripts|docs)[A-Za-z0-9_./-]+\.(sh|py)' tests/mech/run_sabotage_matrix.sh | sort -u   # 126 scripts
    # those absent from Makefile/.github/cloud_kinds.tsv: 11; of these, 10 are called by a
    # parent that IS standing (run_g2.sh, run_g2_pres.sh, run_registry_tests.sh, run_ucp_tests.sh,
    # emit_sweep.py, ...; checked by `git grep -l <basename>` outside tests/mech)

Result: **1 of 126**, `tests/memfn/run_n2_sample.sh` (S668 and S689 are its only
rows). Near-misses checked and not in the class: `memfn/tests/run_g2_gate.sh` (the
`gate` family runs inside `run_g2.sh --quick`, floor `gate:260`, so it is standing).

Cheapest home, PROPOSED (outside tests/memfn/: main's files, not edited here):
a `make test-memfn-n2sample` section.

    test-memfn-n2sample: all
    	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-n2sample.ran"; fi
    	CC="$(CC)" bash tests/memfn/run_n2_sample.sh

plus the name in `TEST_SECTIONS` and in the shard list (`tests/ci/cloud_test_shards.tsv`,
`tests/ci/measured_test.tsv` rows). Runtime about 90 s on the Mac at JOBS=8 (almost all
the -DMF_TRACE build; a `TRACEBIN` reuse of an existing traced build would cut it).
Rejected: folding it into `test-memfn-rows` (8 s measured shard, `measured_test.tsv`
line 57): a 10x weight change in a measured shard. `tests/ci/cloud_population.sh`
must be re-run with the shard row.

Main's text for K229 once this lands: "FIXED: the window family's rows state the
facts their contracts key (the predicates were wider); the sample census reads rc 0;
`test-memfn-n2sample` runs it in `make test`. Class count: 1 arm-only script."

## Validation

- Reproduction run: above (rc 5, 132).
- Scratch copy with the diff: `run_n2_sample.sh` rc 0, would_decline 0.
- `make test-memfn-g2` (G2 quick) on the scratch copy with the diff: result recorded
  under STATE AT HANDOFF.
- `make CC=gcc-16` built the scratch tree twice without warning-stop (the sample's
  MF_TRACE build and the G2 prerequisite build); `make strict` not run (the diff is
  not on the branch).
- S668 and S689 DETECTED: NOT RUN. The matrix measures committed HEAD and the repair is
  not committed to the branch (no build go); on this tip they read ANOMALY, the K229
  state. They are the first thing to run after the go:
  `PCREC_BOXLOCK=0 bash tests/mech/run_sabotage_matrix.sh S668` and `... S689`.
- `cloud_population.sh`: not run (no row or arm changed).

## Cloud runs

None started. DONE WHEN (R-63) is `scripts/cloudrun --kind mechrows --rows S668,S689`
green on the branch, and it cannot be green before the repair is on the branch (the
sample is red there by construction), so a run now would only prove K229. After the go
and the repair commit, from the worktree:

    scripts/cloudrun --owner kit --kind mechrows --rows S668,S689

and prove the ref with `git ls-remote origin 'refs/heads/cloud/kit/*'`.

## STATE AT HANDOFF

- Branch lane/r63n2; commits: this report + `docs/dev/lanes/r63n2_evidence/`.
- Rulings file last entry applied: none (the file was empty at launch and at handoff).
- Needs from the kit manager: the ruling in "Ruling proposed" (rows vs census), the
  build go for the 2-file diff, then: apply the diff, `make CC=gcc-16`,
  `make CC=gcc-16 strict`, the sample (rc 0), S668 and S689 solo, the cloud run, and
  main's Makefile/shard edit for the standing home.
- Scratch (temp root, not committed): /var/tmp/pcrec-claude/scratch/r63n2/{proto,proto_orig,bis.*,*.log}.
- G2 quick on the scratch copy WITH the diff was still running at handoff (log /var/tmp/pcrec-claude/scratch/r63n2/g2.log, ends with an `rc=` line; run dir /var/tmp/pcrec-claude/g2.scG4pN). Its verdict is NOT in this report; the manager runs `make test-memfn-g2` on the branch after applying the diff anyway.
- OWED: none from this lane (every owed item above is the manager's or follows a go).

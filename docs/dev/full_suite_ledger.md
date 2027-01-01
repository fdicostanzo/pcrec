# Full-suite ledger (D177)

The record behind D177's schedule: what has landed since the last green full suite, and every full-suite
run with its retained verdict. The full suite runs in the CLOUD, `scripts/cloudrun --suite`, plus alloc and lint on the box
(docs/summary/testing.md); no box window is asked for. The fallback on the box is `scripts/battery.sh` (stages test, strict, axes, san,
alloc, lint, mech, recidentity), queued by `scripts/fullsuite_job.sh`. The manager adds a line here at each
landing and checks D177's triggers; a run's summary line (`LOGDIR/summary.txt`) is copied into "Runs" by
the manager (the job never commits). When a run reads green, the counters below reset: move the listed
landings under "Covered by run <date> <sha>" in the Runs section's notes and start the list afresh.

Line format: `date commit class — why`. Class: `major` (new capability, abi event, refactor of a shared
mechanism, new engine path), `minor` (a fix, a re-pin, a code or check change that is not major), `none`
(no change under src/ cli/ lib/ memfn/src/ tests/ scripts/ Makefile or data stores: docs, design notes,
studies; listed, not counted).

## Since the last green full suite

Baseline: run 2026-11-20 d68a1294c / 47ba76682, the CLOUD full suite (suite-d68a129 + re-runs; every cloud kind green after one infrastructure re-run and two intended re-pins) plus the local alloc + lint stages green on f8789cd2e (L1 landed; only test baselines and records between). It covers the [COVER-CAP] and lookaround L1 landings. Previous baseline: run 2026-11-16 e43603862.

**major: 3, minor: 6** (2026-12-14: u3land merge of the lookaround default flip MAJOR; 2026-12-12: kit NEON V N3+N4 PR #5 53dd22467 minor (no abi step; pcrec C byte-identical, 96 compiles; mech runner family gate + G2-N wiring + 29 population pins); kit NEON V N0-N2 08e8d2b4d MAJOR (abi 116; the full suite run on 8ebbb8813 predates it: mech S3061 still the kit's); 2026-12-11: P1 88125ae57 minor, arfresh dfb419666 minor, scan-restart D27 corpus + runner (restartd27) minor, 3d-B 7c46e2e10 minor, K185 a2b7160e1 minor, kit window split 35e9ff4c0 MAJOR = D177 row 3 FIRES, a full suite is owed; reset 2026-12-10 at the e9f41bd50 baseline: RUN line of that date; landings since are test-infrastructure and docs only (qkeyfix, s3909tri, mechrot, unreachtri, restart theory rev 2, checkers.md 12.4): class none). Class is set by the manager at each landing. Landings after the reset were recorded as loose `Landing 2026-11-16 ...` lines at the end of the Runs section (the ledger's practice since 2026-11-05); the lines below are the 2026-11-16 additions that count them, by pointer (the loose lines stay where they are).

Trigger state (D177), recounted 2026-11-16: row 1 (tonight, 2026-10-23) discharged long ago; row 2 (a major version shift) not applicable until one is named; row 3 (a major refactor lands) un-fired, none since the baseline; row 4 (2-3 majors since the last green run) un-fired, 0 majors; row 5 (4-6 minors since the last green run) un-fired, 1 minor. No full suite is due.

### major

- 2026-11-19 d68a1294c major — lookaround unit L1 ([REQ-LOOKAROUND]): census, remodels RM-1/RM-6/remodel 3 (refactors of shared fact-walk mechanisms: D177 row 3 FIRES), the feature, the run_pin sub-stretch rule, the C4 data-scope rule; branch gates green (identity, mech, axes, make test); full cloud suite dispatched on d68a1294c
- 2026-11-20 1c26d77ea major — lookaround L3 remodels ([REQ-LOOKAROUND]): five byte-identical refactors of shared fact/move mechanisms (RM-2, RM-3, RM-5, RM-4, rn_cmp) + review r63 fix: D177 row 3 FIRES; identity per commit, mechA rows, trace and make test GREEN locally; no cloud suite yet (it can ride the L3 feature landing).
- 2026-11-20 adea38104 minor — merge lane/k146land 06f394fcf (K146 compile-stack fix: PCREC_OWN_FRAME on the vm_emit_node/vm_cost recursive arms, DEPTH_FAMILIES lookrep+altrep; a bug fix, zero emitted-byte movers; K147 filed, S101 anchor, perfrun cap 3600, re-pins); lane gates: make test GREEN (job 202-main-k146land-test2, wall 2677 s), strict and pins GREEN; landing lane k146merge
- 2026-11-20 0016d430f minor — merge lane/k147tri 01620e456 (K147 + K149 compile-stack fix: possessify FIRST fold on an arena explicit stack + own frames; review r64 fixes, K152 filed, arm-B depth-bound cell + S3440; cloud triage; a bug fix, zero emitted-byte movers); cloud make test GREEN (run 44851932923); landing lane k147land
- 2026-12-14 0ee804f35 major — merge lane/u3fdp into lane/u3land: [CHECKERS] U3 step 4, the lookaround checker-product DEFAULT FLIP (lane/u3flip + u3ctxtri, u3reachtri, u3s0a, u3cmp, u3fix r232 fixes + K190 FIXED, u3d27, u3bisect, u3red re-pins, u3k191 DD12a prior_runpos admission, u3fdp fd-pres-g1 floor re-pin); abi stays 116 (F15 a); review r232 READY WITH LISTED FIXES; make test GREEN on lane/u3k191, mech binding rows GREEN. D177 trigger: default move -> full suite (cloud --suite on the merge).

### minor

- 2026-12-11 restartd27 minor — merge restartd27: the scan-restart D27 test corpus and runner (tests/lookaround/d27_restart, 332 cases, reach floor 15) plus re-pins; test-only, no src/ change, no emitted byte, no abi event

- 2026-12-11 7c46e2e10 minor — merge lane/u3bb: [CHECKERS] U3 step 3d-B (lever-gated restart machinery, r208 fixes, S4002 re-anchored, S4254 deleted); default output byte-identical, not a flip or abi event, so minor not major (D177 row 3 not fired); gates green: reach, sweep, B-8 timing, make test (after S4002 fix), codegen 22/22, mech, lookdiff.

- 2026-11-16 ce6bfe8d5 minor — lane/memfn-d3wire, the kit's R-44 D3 floor gate (tests only; no emitted byte, no abi event); full line: the loose `Landing 2026-11-16 ce6bfe8d5` line at the end of the Runs section. Not an ancestor of e43603862, so it stays counted.

### none (not counted)

- 2026-11-16 f6274c11b none — lane/memfn-scanrow, the kit's timing-harness scan-row fix (docs/harness; not an ancestor of e43603862); full line: the loose `Landing 2026-11-16 f6274c11b` line at the end of the Runs section
- 2026-11-16 591ed0f5a none — lane/r45chk, lane/revjc, lane/jcfix/jcfold2 (read-only reports, critic review r26, joint_condition design; docs only; not an ancestor of e43603862); full line: the loose `Landing 2026-11-16 591ed0f5a` line at the end of the Runs section
- 2026-11-16 02bbd527f none — land1116 (ledger lines, report, index line for the three landings above; docs only)


- 2026-11-19 77edff7ae major — [COVER-CAP] stage 2 + the kit's span forms (abi 109) + span-head relabel + size-cliff spec sentence (merge of lane/covtri1119); covered by the cloud suite below

## Runs

One line per full run, copied from the job's `summary.txt`: date, commit, verdict per stage, log path,
duration. Retained logs live under `build/full_suite/<date>_<sha>/` (gitignored, kept on this box).

| date | commit | test | strict | axes | san | alloc | lint | mech | recidentity | log | duration |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-10-24 | 5596c3207 | green | green | RED (rc=2) | green | green | green | RED (rc=2) | RED (rc=2, known [RECID-A]) | build/full_suite/20261023_5596c3207/ | 36877 s |
| 2026-10-27 | 7d3be7ec7 | green | green | green | RED (rc=2) | green | green | green | RED (rc=2, known [RECID-A]) | build/full_suite/20261027_7d3be7ec7/ | 40149 s |
| 2026-11-04 | 4bd002e20 | green | green | RED (rc=2) | RED (rc=2) | green | green | RED (rc=2) | RED (rc=2) | build/full_suite/20261103_4bd002e20/ | 44409 s |
| 2026-11-05 | daf6f002b | green | green | green | green | green | green | green | green | build/full_suite/20261104_daf6f002b/ | 44139 s |
| 2026-11-08 | a0a829246 | green | green | green | green | green | green | RED (rc=2) | green | build/full_suite/20261108_a0a829246/ | 45761 s |
| 2026-11-16 | e43603862 | green (cloud) | per CI (see below) | green (cloud) | ubsan green, asan green (cloud) | green (local, db7aab3de) | green (local, db7aab3de) | green (cloud, 90/90 shards) | green (cloud) | cloud runs suite-e436038: test 43901153190, axes 43901245088, ubsan 43901330292, asan 43901415085, mech 43901505325, recidentity 43901596882; alloc+lint build/alloclint/20261116_db7aab3de | cloud, sharded |

RED run (2026-11-08 a0a829246): counters do not reset. mech = 3 UNEXPECTED rows of 1167 (S50, S806, S-U10; 0 anomalies; undetected/unreached otherwise identical to daf6f002b), all stale witnesses moved by the [ALT-NF] folds and variable lookbehind, no src gap and no miscompile. FIXED by lane/mechtri (merge 25d80f2c0; its build/test/3-row mech 460-462 GREEN, 3 DETECTED). Every other stage green, including recidentity. Next: a mech-only re-run on main (the san-only re-run precedent), counters reset if green.

RED run: counters do not reset. Fixes: lane fsfix (axes allowance keys, mech row re-aims). Triage and dispositions: `full_suite_runs/20261023_5596c3207/`.

RED run: counters do not reset. san = one LSan leak from [INLINE-C] 1b `--callout` (cli_parse realloc never freed), FIXED by lane/sanred (merged after the run; san-only re-run 610-main-sanrerun). recidentity = only the known (A), counts identical to 7234c2e86 (167/381/167/111); bref-rename bucket 328 (was 366, census 411). mech green: unexpected 0, anomalies 31 = plants that do not compile (14 -Werror, 11 stale, 6 designed compile catches) -> [MECH-NOCOMPILE]. Triage: docs/dev/lanes/suitetri_report.md, sanred_report.md.
san re-run on main 3e550f92d (after lane/sanred), job 610-main-sanrerun: GREEN, run_san_group 41/41, wall 3441 s. The run's only stage-level red besides the known [RECID-A] is cleared.

RED: 2026-10-30 cb32eda28 test=RED(rc=2) strict=green axes=RED(rc=2) san=RED(rc=2) alloc=green lint=green mech=RED(rc=2) recidentity=RED(rc=2) log=build/full_suite/20261030_cb32eda28 duration=42819s
| 2026-10-30 | cb32eda28 | RED (rc=2) | green | RED (rc=2) | RED (rc=2) | green | green | RED (rc=2) | RED (rc=2, known [RECID-A]) | build/full_suite/20261030_cb32eda28/ | 42794 s |

RED run: counters do not reset. test = (1) test-memfn-guarded simd-form floor 5<6 (stale: ic3 stage 3 shifted the sample) and (2) test-code refusal tail cut by the public 256-byte pcrec_error.msg under the long run-tree path; axes = 11 sr_depth GIVEUP1 keys moved +8 lines by trailgc's comment (give-ups 66 -> 74 explained: reqvm1's handoff_vm.rxt 20-27); san = REAL compiler crash, `--code-header` left PcrecCodeHeader.file/.line uninitialised (INLINE-C stage 3, 95832f09c); fixes on lane/fsfix (crash zero-init + MALLOC_PERTURB_ arm, named simd witnesses, text-keyed allowances, test-only path fix). mech = unexpected 2 (S1085, S1171: witnesses became cover artifacts under D172 S3 cover-by-default, lost reach) + new anomalies S1682/S146; fixes on lane/fsfix2. recidentity = only the known (A), (B) 0 differing on all four; (A) 167/382/167/111 (vm +1 vs 381). Triage: scratch reports citriage/axtri/santri/mechtri (summarized here).

RED: 2026-11-04 4bd002e20 test=green strict=green axes=RED(rc=2) san=RED(rc=2) alloc=green lint=green mech=RED(rc=2) recidentity=RED(rc=2) log=build/full_suite/20261103_4bd002e20 duration=44409s
RED run 2026-11-04 4bd002e20: counters do not reset. Dispositions (all triaged, no product defect so far): axes = memfn_arm reach floors stale after P1's landmark walk (lane/axtri3, re-check 320-main-axtri3); san = two faults in tests/code/run_code_tests.sh under sanitizers, no sanitizer report (lane/santri3, re-check 321-main-santri3); mech = S512 floor stale after p1build plus six vmrec-stale build-failed plants re-aimed, no real miss (lane/mechtri3, re-check 322-main-mechtri3); recidentity = known [RECID-A] part (A) only (168/383/168/111, bref bucket 330 vs 413, unchanged since P1's landing); part (B) clean (lane recidtri3).

2026-11-05 daf6f002b test=green strict=green axes=green san=green alloc=green lint=green mech=green recidentity=green log=build/full_suite/20261104_daf6f002b duration=44139s

GREEN run 2026-11-05 daf6f002b: the first fully green full suite on record; counters reset (D177). mech: 1102 rows, unexpected 0, undetected 18, unreached 16, anomalies 7. Landings covered: the block below.

### Covered by run 2026-11-05 daf6f002b

The first fully green full suite on record: every landing up to and including daf6f002b is covered. The lines
below moved here verbatim from "Since the last green full suite" (the D177 reset), followed by the landings that
had no line yet (added at the reset, classed by the rule in the header). Merges before 2026-11-02 that were never
given a line (mostly docs/design/kit-docs merges) are covered too: the run froze at daf6f002b, so
`git log --first-parent --merges` through it is the covered set.

**major**

- 2026-11-02 f5de088bf major — merge lane/p1build: [LANDWALK] stage 1, the `landmark-walk` LOCATE row (D184; reverse machine of P·L from each landmark hit, inline anchored verify, reach guard to composite; RECOVER's asker derived; the `drop-landmark-walk` size rung; public deny `-fno-landmark-walk`, bit 57), abi 94 -> 95 (artifacts it does not take move in the abi digits only; numbered at landing over main's R-30 94, lane p1land). Validated on the branch: 709-p1tri-test make test, 706-p1pin-startset, 713/761 mech (S1824 DETECTED, S811 DETECTED, S1822 retired UNREACHED, S1855 DETECTED), 762 identity (B) 0 on all arms, (A) = the known [RECID-A] at 168/383/168/111 (+1 each from two NEW landwalk.rxt patterns identical to main; p1prep_report.md MOVER); 712 timing (p1prep_report.md TIMING). At landing: make strict, test-codegen, registry, rxtsource on the merge, make test queued as 830-p1land-test (p1land_report.md). Known loss recorded: [LANDWALK-PRES]. Owed: the next full suite.
- 2026-10-29 ebcc10aa1 major — merge lane/trailgc: [K134] VM trail compaction at checkpoints (D183; backward gotos + region returns, quarter-room stop, fast tier never compacts), abi 92 -> 93 (VM artifacts whose program writes the trail on a cycle gain the checkpoints and `trail_gc_floor`; every other artifact moves in the abi digits only). Validated on the branch: job 690 run 2 red ONLY on identity (A) = the filed [RECID-A] (make test 81/81 green, (B) zero-diff, trail-stripped regions = base on 4,983 patterns), 691 mech GREEN; the landing re-ran codegen/registry/rxtsource/identity (see trailgc3_report.md "Landing 2026-10-29 (landtgc)"). Owed: tonight's full suite.
- 2026-10-29 b156d8f18 major — merge lane/ic3: [INLINE-C] stage 3 (sha-pinned include/lib lines, every-chain rule, definition-site view, lib code-headers, `--include-block`, `--list-callouts`, F27, F38; no abi bump, main stays 92). Validated on the branch: 680-ic3-test GREEN (1519 s), 681-ic3-mech GREEN (5/5 rows); post-merge check queued as 696-landic3-check. D177 triggers: rows 1, 4, 5 already FIRED (counts only grow); row 3 not claimed (a capability, not a refactor).
- 2026-10-29 0f425c2d0 major — merge lane/memfn-s3m (+ lane/memfn-r30 notes 4a32fc474): kit D172 S3 (cover LOCATE row routed by default, D-hors), abi 91 -> 92 (artifacts it does not take move in the abi digits only); recursion-identity (B) FILEPIN re-pinned; [SWEEP-COMP-FLOOR] floor 100 -> 86. Validated: kit job 622 20/21 green (the one red = that floor); lands3 identity gate + test-codegen/registry/rxtsource per its report.
- 2026-10-29 02229045e major — merge lane/reqvm1m: [REQRUN-VM] required-run handoff and re-entry widened to VM consumers (VM-only attempt loop, VM-hybrid prefilter re-entry) + the drop-handoff fit rung; abi 90 -> 91 (emitted text moved). Validated: 660-reqvm1m-test GREEN (build, strict, mover census 0 unexpected vs 78627dbca@abi90, make test 81/81).
- 2026-10-28 c6707bb5a major — merge lane/ic2fix: [INLINE-C] stage 2 (tagged (?C`c: ...`), `--allow-code=c`, span helpers) + review 2026-10-27 r1 ic2 FIX-NOW fixes; abi 89 -> 90 (emitted text moved in callout/embedded-code artifacts). Validated: 640 test GREEN + strict GREEN, mover census rows=221 unexpected=0, 641 mech GREEN, 642 axes GREEN (14,448 s).
- 2026-10-28 c2f0344db none — merge lane/vartmp: temp files under /var/tmp/pcrec-<user> (PCREC_TMPDIR), prune at queue job start (Frank 2026-10-28; scripts/docs only)
- 2026-10-27 719a17ccb major — merge lane/ic1b: [INLINE-C] stage 1b, the callout call site (module callouts, `--callout`, firing classes, `once` reading-rule refusals with fix verdicts; abi 89). Validated: 563 test2 GREEN (80/80, movers 0/32,775), 561 mech GREEN (39 rows), 564 axes2 GREEN (13,654 s, batched shape).
- 2026-10-26 7234c2e86 major — merge lane/emitbidi: [EMIT-BIDI] one C-text escaper, emitted text ASCII-only, abi 86 (abi event: emitted text moves on every -fcomments artifact; job 800 green: strict, test-codegen, AXES=-fcomments, mech S1620-S1622, make test)
- 2026-10-25 415eade4d none — merge lane/benchres: [BENCH-RESERVE] bench reservations (scripts only)
- 2026-10-25 4dd8af50b none — merge lane/suiteresume: [SUITE-RESUME] owner-commanded resume of a red full suite (scripts only)
- 2026-10-25 82abd6b87 none — merge lane/queuemon: [MON-SCRIPT] script-only box-queue monitor (scripts + hook only)
- 2026-10-25 7592e1397 none — merge lane/hookguards: [HOOK-GUARDS] no_commit_all + lane_writes_in_worktree hooks (scripts/hooks + settings only)
- 2026-10-24 9ae59f5d4 major — merge lane/substland: [M4-SUBST] compiled substitution (job 623 make test green 79/79)
- 2026-10-24 731228fb2 major — merge lane/upropb: [UPROP-MORE] B, 55 binary properties, bc=, Block/Age
- 2026-10-23 b8c66a739 major — merge lane/iterland: find-all iterators, abi 84
- 2026-10-21 813f43ec8 major — Merge lane/m0build: [MEASURE-SET] M0, the measures kind + <PREFIX>_MEASURES / rx_info.measures, abi 81 -> 82 (
- 2026-10-20 73c2bb655 major — Merge lane/ctxp2d: P2d (\A/\z at the NFA layer), zero movers, abi 81
- 2026-10-20 d06b530f7 major — Merge lane/ctxbuild: [DD-11.5] P2a-P2c, (?m)^/(?m)$ into A_CTX, abi 80 -> 81 (heavy validation green)
- 2026-10-18 7c0a90479 major — Merge lane/e1: [ENTRY-TABLE] E1, the part-layout controls (abi 80; review r1 fixes)
- 2026-10-17 168a399c7 major — Merge lane/ksrc23: [KNOW-SRC] K2+K3 (ksgen, canonical/decoded views, analyze --dump-doc, test-knowledge R1-R3/
- 2026-10-17 a997a97ce major — Merge lane/int5: E-1 analysis object ([WINDOW-E1]) + kit R-24 (mf_prov bytes/fidelity, MF_SITE_ABI 15) + wirin
- 2026-10-13 206cf0a0b major — Merge branch 'lane/b3tri' ([OPT-REVEND] B3: match-end mark on rev-end, abi 78; b3land landing; b3tri instrumen
- 2026-10-13 e842fe537 major — Merge branch 'lane/cpb4' ([COMPOUND] B4, abi 76 -> 77)
- 2026-10-12 2a54c3e71 major — Merge branch 'lane/cpb02' ([COMPOUND] B0-B2: entry table, part mode, derive; zero movers)
- 2026-10-12 4cd82e8de major — Merge lane/seamtri (lane/seambuild + fold-check fix): [LOSS-REVIEW] candidate 1, seam helpers static inline; a
- 2026-10-11 00c97769e major — Merge branch 'lane/rlhbuild' ([REQ-HANDOFF-L1], abi 74 -> 75)
- 2026-10-10 67f59d244 major — Merge lane/flagacc: [FLAG-ACCESS] one accessor block for every option-word read + reader-census gate (S792); N
- 2026-10-10 b8337c33b major — Merge lane/sltri (contains lane/slbuild): [START-LANDING] SL1-SL4, abi 74, bits 53/54
- 2026-10-10 7388f1c0d major — Merge lane/revfloor: [OPT-REVEND] L1 + L2 with stage 2 (revbuild, abi 73) + triage fixes (revtri) + census flo
- 2026-10-10 a15fb77bc major — Merge lane/memfn-vmlazy: [MEMFN] R-12 VMLAZY (abi 72; slot19 clean)
- 2026-10-09 631771b7f major — Merge lane/rq3 (0890ed9b): memfn RQ-3 landing, abi 71
- 2026-10-09 82ff94323 major — Merge lane/memfn-r4e0b: [MEMFN] R-11 step R4e′.0b, SIMD-off routed through <fn>__body, abi 69 -> 70 (+139..+18
- 2026-10-09 32a1c91f0 major — Merge lane/decattr: [DEC-VAR-ATTRIB] + [DEC-COLLAPSE-WASTE], abi 68 -> 69 (declared movers: ENGINE_SEL on 9 nu
- 2026-10-09 131c173a8 major — Merge lane/memfn-r4e0: [MEMFN] R-11 step R4e′.0 (fn_rows[] BODY/PREFIX seam, one kit walk; zero movers, no abi
- 2026-10-09 09ce1b366 major — Merge lane/decfbB7: [DEC-FALLBACK] B7, the declared listing commit (--list-axes exactly as declared, 0 artifac
- 2026-10-08 7c5bef635 major — Merge lane/decfbB6: [DEC-FALLBACK] B6, the fallback listings project the tables (--list-axes byte-identical; m
- 2026-10-08 6e7fc41e5 major — Merge lane/memfn-m7: [MEMFN] R-8 / M7 (zero movers, no abi event; slot12+slot13 green: census, identity gate 7
- 2026-10-08 399eb53fb major — Merge lane/decfbB5: [DEC-FALLBACK] B5, the token derivations read the tables (no movers; light + heavy green, 
- 2026-10-08 ceff04211 major — Merge lane/decfbB4: [DEC-FALLBACK] B4, T2 replaces the prefilter admission (no movers; light + heavy green, me
- 2026-10-26 93ef76746 major — [INLINE-C] stage 1a: the per-kind attribute row kindrow.def read by 8 pass sites (refactor of a shared mechanism; 0 movers over 6,185 corpus artifacts; removes an A_VAR union misread in pcrec_bref_mark)
- 2026-10-26 456dbc09e major — [SCANEDGE-SET] scan edges over a byte-class set (abi 87; lane scanset + scansetfix)

**minor**

- 2026-10-29 0a6ca838d minor — merge lane/ic2d27m: [INLINE-C] stage 2 D27 spec-first suite (tests/code/d27, test arm 12, sabotage S1740-S1741) + two small CLI diagnostic fixes; no abi event (stays 91). Validated: 665-ic2d27m-test GREEN (strict 0, make test 81/81); landing build, strict, test-codegen GREEN with no re-pin.
- 2026-10-26 81454bbf4 minor — [INLINE-C] stage 0: shared-block call-site comment "traps on" -> "propagates" (abi 88; size pin +2 B re-recorded)
- 2026-10-24 f50d6372e minor — merge lane/qwquiet2: queuewatch QUIET/PENDING-STUCK
- 2026-10-24 91670a624 minor — merge lane/lockyield: boxlock waits for ready queue jobs
- 2026-10-24 b11b69add minor — merge lane/qwstart: queuewatch JOB-START once per real run
- 2026-10-24 187608482 minor — merge lane/flagfix: [FLAG-SPELL] empty-node removal in concatenations
- 2026-10-23 2c33a6515 minor — merge lane/casespell: case-spelling identity check in test-codegen (Frank's ask; no case leak on main)
- 2026-10-23 5c9bde73b minor — merge lane/recpin: recursion-identity (B) FILEPIN re-pinned to the corefix merge (abi 83); (A) left red pendin
- 2026-10-22 c4164f15b minor — Merge lane/memfn-ws: kit R-29 (D172 S2), MF_SITE_ABI 20, 586 green
- 2026-10-22 bf33d2dab minor — Merge lane/corefix: K128 (capture after empty repeat iteration), K129 (unset vars missed by _search), vm_count
- 2026-10-22 5db8c4c6a minor — Merge lane/substcase: simple case-map table (ucd-16.0.0 4th output) + case-map oracle check vs libpcre2 10.46 
- 2026-10-22 a623ced02 minor — Merge lane/memfn-r28: kit R-28 stack-frame trim
- 2026-10-22 ce54c42de minor — Merge lane/dd10b: [DD-10] stack depth
- 2026-10-22 3e8989e85 minor — Merge lane/vrepin: re-pinned lowered-cap variant floors (cause M0 stamps 813f43ec8; 715 green)
- 2026-10-22 cbb22bcc1 minor — Merge lane/hotpath: 4 KB limit row for hot-path CLAUDE.md (docs, docs/dev, docs/dev/lanes, scripts); text to N
- 2026-10-22 faa656ff3 minor — Merge lane/claudecap: CLAUDE.md is orientation only (12 KB / root 20 KB check, pre-commit + test-claudemd-size
- 2026-10-22 70cf1b9ef minor — Merge lane/ctxfix: no_stale_claudemd hook (32 KB), tests/harness CLAUDE.md de-bulk, 6 worktrees pruned
- 2026-10-22 19be546b1 minor — Merge lane/langfix2: pattern-language spec + language fixes (K115-K118, K122-K127)
- 2026-10-21 5893e47dc minor — Merge lane/memfn-b4scope: kit B4' (walk default lockdown; R0/R5/R7 withdrawn; MF_SITE_ABI 19; no pcrec abi eve
- 2026-10-21 6a0ad4029 minor — Merge lane/k113: K113 compound parts inherit the walk's analysis chain and object
- 2026-10-21 4c9c19e7b minor — Merge lane/stfix: sectiontimes reads/writes bytes so a non-UTF-8 byte can no longer kill make (610 truncation)
- 2026-10-21 65ae3041c minor — Merge lane/debulka: src/ cli/ lib/ memfn/ scripts/ tools/ docs/ CLAUDE.md files over 200 lines become short in
- 2026-10-21 a2e4b990c minor — Merge lane/debulkb: tests/ and studies/ CLAUDE.md files over 200 lines become short indexes (21,267 -> 1,981 l
- 2026-10-21 aeb381c25 minor — Merge lane/z2build: [KIT-VERIFY] U1 Z2, pcrec's producer, cover row and emitter, routed ONLY through the harne
- 2026-10-21 6a4b90dbd minor — Merge lane/runnerfix: boxqueue runner logs every skipped job with a reason; re-execs itself between jobs when 
- 2026-10-21 83ff3efad minor — Merge lane/partmeas: compound parts inherit the parent's RESOLVED measure set (PcrecEmitIn.meas); MEASURES uni
- 2026-10-21 f99b335f3 minor — Merge lane/watchidle: [WATCH-IDLE] queue honesty checks (shapes 1-3) + the idle-box alarm (IDLE-SUSPECT, never
- 2026-10-21 1f277f27f minor — Merge lane/memfn-setdig: kit interim-set digests fixed (all five kit sets load under measures.md; kit-syntheti
- 2026-10-21 c7c4ce015 minor — Merge lane/memfn-b4prep: B4 pre-brief items closed (manifest of record at abi 82: 1,766 movers, lost 0; trace-
- 2026-10-21 ec10382cf minor — Merge lane/memfn-r26 @ 838c6f51e: kit R-26.6 Zk (REPORT row UNROUTED, mf_preview; no pcrec file, no abi or MF_
- 2026-10-21 5cc3d7179 minor — Merge lane/memfn-r26 @ 6ff4ea64b: kit R-26 Z1 (R-26.1-R-26.5; MF_SITE_ABI 17->18, no pcrec abi event, 0 movers
- 2026-10-21 a9e10b53c minor — Merge lane/reachonly: [MECH-REACHONLY] REACH_ONLY=1 sweep (847 rows, 0 undeclared unreached, 89 s)
- 2026-10-21 f2dae53f9 minor — Merge lane/adm1021: F-3 registry ^ text (A_CTX pin row), [MECH-REACHONLY] + [RECUR-AUDIT] filed
- 2026-10-21 ee183c004 minor — Merge branch 'lane/ctxp2e'
- 2026-10-21 b42c0e8f1 minor — Merge lane/boxqueue: [BOXQUEUE] the box-wide job queue (scripts/boxqueue), TOOL: DONE completion convention
- 2026-10-20 20e0fe126 minor — Merge lane/cifix: test-lookaround population pins re-pinned for 2619ced1b's three multiline blocks (CI 3948422
- 2026-10-20 8b89477df minor — Merge lane/memfn-r25: kit R-25, proven0/proven_prev honour need (heavy slot at d49ff5515: 0 movers every arm, 
- 2026-10-20 e294c1a62 minor — Merge lane/hooks: light pre-push gate (installed), no-cd PreToolUse hook (project settings), box lock on sanit
- 2026-10-20 a0c2ec9c4 minor — Merge lane/runkit: boxlock + chainrun + watchrun + verdict, one tool family with self-tests; heavy entry point
- 2026-10-18 5e1333b40 minor — Merge lane/memfn-pinfix: emit_sweep --arms start back to rc 0 (a.{1,5}z joins presence_deny.rxt; pins re-deriv
- 2026-10-18 fe3eb5c86 minor — Merge lane/memfn-rowfix: S689/S1085 restored; n2_census floors read by field
- 2026-10-18 d18cee085 minor — Merge lane/memfn-b3b: kit R17-b' B3b
- 2026-10-18 be008236f minor — Merge lane/spechook: conditional spec checks in the opt-in pre-commit hook (staged content)
- 2026-10-18 18e1421b8 minor — Merge lane/wtpforce: wtprune --force for named dirty/unmerged/nested worktrees (friendly first, never rm -rf)
- 2026-10-18 7d3587441 minor — Merge lane/attrtab: [ATTR-TABLE] one guarded attribute-text table for the four GNU-attribute writers (zero mov
- 2026-10-18 82e48e806 minor — Merge lane/b3afix: R17-b' B3a (req_start_set one source, DELEG_SITE entry column, c17 use points, c10_presence
- 2026-10-17 1c06b8a0c minor — Merge lane/rpunion: RP (one render point after mf_art_end) + knowledge stamp = union over attempts (abi 79, D1
- 2026-10-17 d1a1fdf4b minor — Merge lane/lmfacts: landmark admission input as facts, one price source (proven0), memfn_sites.h D157 comment
- 2026-10-17 e71a5d256 minor — Merge lane/c1017: C10 one-byte fixtures by kind + C17 live site_kind rule (S1091)
- 2026-10-17 3f04dff85 minor — Merge lane/memfn-r23: memfn R-23 (mf_site.body a stated fact, MF_SITE_ABI 14)
- 2026-10-17 0ec28bddd minor — Merge lane/int4: memfn R17-b' B1+B2 (R-22/R-MS6) + main's review fixes
- 2026-10-16 6ca1589e6 minor — Merge lane/int3: e0c + ksrc + kit B0 (10d9f43f4) integration
- 2026-10-16 61c92ed22 minor — Merge branch 'lane/e0sw'
- 2026-10-13 ddfac0b93 minor — Merge branch 'lane/restri' (re-pin test-resource's a{5,25000} rescue size: +27 B from B4's RX_COMPOUND stamp)
- 2026-10-13 e34bcbeb4 minor — Merge branch 'lane/cishard3' (re-pin test-rxtsource census after s157tri's quantified.rxt cells)
- 2026-10-13 be9b255e5 minor — Merge branch 'lane/cishard2' (shard rebalance from runner seconds; SHARD -> CISHARD: make's exported SHARD col
- 2026-10-13 e656dfa56 minor — Merge branch 'lane/s636tri' (S636 detection gap since OPT-REVEND L2: sdr fstate cells + default-path seq-anchl
- 2026-10-13 f3aecbe71 minor — Merge branch 'lane/mechwit' (9 unreached mech rows get default-path witnesses: START-LANDING/OPT-REVEND moved 
- 2026-10-13 df5bf9750 minor — Merge branch 'lane/s157tri' (S157 detection gap since k93fix: uncalled-group a? witnesses)
- 2026-10-13 d67e07507 minor — Merge branch 'lane/cishard' (CI make test as a 3-shard matrix from a declared table; per-section timings uploa
- 2026-10-13 657d4fd0f minor — Merge branch 'lane/citri' (CI red since 2026-10-10: gcc 13 maybe-uninitialized in rxt_source.c row_check)
- 2026-10-12 6177d1189 minor — Merge branch 'lane/planlint' ([PLAN-LINT] step 3: format A rows, strict plan linter, opt-in pre-commit hook)
- 2026-10-12 e8ae2e4f4 minor — Merge branch 'lane/plclean' ([PLAN-LINT] step 2: plan.md cleanup)
- 2026-10-12 e1a6c9dc9 minor — Merge branch 'lane/k110fix' (K110: RX_ENGINE_WHY source offsets)
- 2026-10-12 fad634534 minor — Merge branch 'lane/sweeppins'
- 2026-10-11 14cce6e4a minor — Merge branch 'lane/memfn-r16' (memfn R-16: KB at w32 only; SIMD-off byte-identical)
- 2026-10-11 d37547755 minor — Merge branch 'lane/memfn-r15'
- 2026-10-11 f18935d44 minor — Merge lane/memfn-r14: R-14 vrun padded word + trimmed verify (deny vrun-pad / vrun-trim); SIMD-off byte-identi
- 2026-10-10 f5ad4a06a minor — Merge lane/sweepfloor: re-pin five start-sweep floors moved by REVEND (95 end-pinned patterns to rev-end, veri
- 2026-10-10 480ac70b9 minor — Merge lane/memfn-r13: [MEMFN] R-13 (SIMD-off byte-identical; slot18 clean)
- 2026-10-10 e33fb8219 minor — Merge lane/sstri: pin rev2corp's start-set movers (test-startset stale manifests)
- 2026-10-10 c85a1aac9 minor — Merge lane/lfl0: locate x finish L0 (no-mover)
- 2026-10-10 0259253e6 minor — Merge lane/rxtread: [RXT-READERS] one .rxt grammar for oracle/var across all three readers
- 2026-10-10 2c6779489 minor — Merge lane/rev2corp: [OPT-REVEND] stage-2 capture corpus (tests/revend/stage2_captures.rxt, 119 blocks, libpcr
- 2026-10-10 59ecac1b0 minor — Merge lane/spectune: [SPEC-CLEAN] tuning.md facts-only, numbered (every section number kept)
- 2026-10-10 25ea505e2 minor — Merge lane/specrxt: [SPEC-CLEAN] rxt_format.md numbered, facts-only
- 2026-10-10 4d6beafb8 minor — Merge lane/specsmall: [SPEC-CLEAN] facts_listing/ir_listing/findings facts-only; -i --help follows the encodin
- 2026-10-10 63d0f4a41 minor — Merge lane/speclim: [SPEC-CLEAN] limits.md + cli.md facts-only, numbered
- 2026-10-10 51f4b625b minor — Merge lane/specreg: [SPEC-CLEAN] registry.md + table_contract.md facts-only, numbered
- 2026-10-09 709c8ff6b minor — Merge lane/specnum: [SPEC-CLEAN] match_api.md facts-only + spec numbering/TOC; S748/S749; spectri triage
- 2026-10-09 7b98a046f minor — Merge lane/rq2 (9c830637): memfn RQ-2 — D157 ranked rarity array (MF_SITE_ABI 9), S731-S737, emit_sweep varian
- 2026-10-09 5761cd03e minor — Merge lane/clibundle: [SIZE-CAP-FLAG] --fast-or-fail -> --size-cap=refuse
- 2026-10-09 2b7f403ab minor — Merge lane/k100: K100 (restart restores the caller's K) + K98 (--pattern-esc honoured by --emit-ir/--emit-fact
- 2026-10-09 223134c7a minor — Merge lane/mechpar: [TT-MECHPAR] mech rows as a slot pool (the PROCS>1 throttle waited on the OLDEST row's pid
- 2026-10-09 287133bae minor — Merge lane/memfn-m6: [MEMFN] R-10 / M6 (N6 + VMSTRIDE, zero movers, no abi event; slot14 green: identity gate 
- 2026-10-08 1debbd043 minor — Merge branch 'lane/decfbB3' ([DEC-FALLBACK] B3: the dispatch replaced — one fit_walk over the arrival labels, 

- 2026-11-04 693f61c98 minor — merge lane/mechtri3: full suite 20261103 mech red: S512 re-pinned (C17_ROW_FLOOR 15 after p1build); six vmrec-stale plants re-aimed (S41 S53 S56 S57 S709 S86)
- 2026-11-04 5a5d30222 minor — merge lane/santri3: run_code_tests.sh under sanitizers (library link takes SANFLAGS; the segfault control aborts on the sanitizer's report)
- 2026-11-04 dbaeed6ba minor — merge lane/axtri3: memfn_arm reach floors re-pinned after P1's landmark walk (fd-pres-pick 144/225, precheck-assign-byte 153/220)
- 2026-11-04 ffe68b3c1 minor — merge lane/smallfix1: temp prune skips ref; VALIDATE_ONLY mech line carries mode marker; pcrec.h landmark-walk cite 2.54 (comment only); boxqueue add refuses a job with no --ready case ([BOXQUEUE-READY-GUARD])
- 2026-11-04 7f7b7b8f1 minor — merge lane/recida: [RECID-A] recursion-identity (A) re-based onto 4bd002e20, exception machinery removed (check-side)
- 2026-11-04 c9642c095 minor — merge lane/mechfix1: [MECH-NOCOMPILE] part 1: 10 -Werror plants made warning-clean, S271 re-anchored, S53/S57 marker \x01 -> \x02; all 12 DETECTED (mech plants only)
- 2026-11-04 94f37cfd5 minor — merge lane/memfn-sp1g: span_pick stage 1 unit 1g (provenance off the kit seam; MF_SITE_ABI 22; byte-identical, no pcrec abi event)
- 2026-11-04 cb24c5aa5 minor — merge lane/memfn-sp1b: span_pick stage 1 unit 1b (one mass primitive + NONE row; zero movers, no abi)
- 2026-11-04 509c94908 minor — merge lane/memfn-sp1c: span_pick stage 1 unit 1c (U2; D187 set-only step: kit_mass set-only, cube path deleted, normal form refused at kit_presence_check; MF_SITE_ABI 23, no pcrec abi; zero movers); classed minor like 1a and 1f (byte-identical kit-internal step)
- 2026-11-02 c5fecdf89 minor — merge lane/memfn-k1102: kit R-32 (S526 reads DETECTED) touched tests/mech/sabotages/S526 and tests/memfn/form_checks.py (check-side)
- 2026-11-03 499b7430d minor — merge lane/pinbis: fd-pres-pick differ floor drop explained (P1 landmark walk; the re-pin is ef179b9f4's)

**none**

- 2026-10-23 f04019218 none — merge lane/fileq: D176 stop-ranking rulings, three plan rows, kit addendum rules (Frank)
- 2026-10-23 9fbca5b9e none — merge lane/guide: living coding/architecture/style/critics guide in docs/dev/guide/ (Frank)
- 2026-10-22 c3ea619c3 none — Merge lane/r29rev: review of kit R-29 (verdict MERGE)
- 2026-10-21 c24a6c458 none — Merge lane/memfn-r27: walk_vs_v1 record, ruling notices, R-27 design, kit wake/journal
- 2026-10-21 8f4075694 none — Merge lane/memfn-adatwin: kit adatwin work
- 2026-10-21 84ddb7926 none — Merge lane/memfn-flat: kit flat work
- 2026-10-21 5919896ac none — Merge lane/memfn-e8min: kit e8min work
- 2026-10-21 735b91865 none — Merge lane/covertime: part 1 cover timing harness + RESULT (1080 rows, gate passed; NO-GO for B1 as routed: co
- 2026-10-21 d6145f838 none — Merge lane/memfn-setdig @ 0d713d053: kit wake + journal
- 2026-10-21 c5535bbb6 none — Merge lane/parity: [FINDALL-NEXT] pre-build parity slot (twin rev 3 + timing driver); result: batch cell OFF, 
- 2026-10-21 5cceda570 none — Merge lane/x0fix: kit_proof rev 2.2 (R1 emitted-entry read, R2 true set incl. view bytes, K35 recount, U20); X
- 2026-10-21 63a7c3315 none — Merge lane/x0oracle: kit_proof X0 run (NOT passed: R1 unseeded-entry reading, R2 eol-view hull; clean core 0 d
- 2026-10-21 4c46ddcba none — Merge lane/memfn-b4: r17b_prime rev 4.1 (B4 design, docs only; D169 default)
- 2026-10-20 a6b539ffd none — Merge lane/b4ruling: D169
- 2026-10-20 2967e9f0a none — Merge lane/memfn-r25: kit wake.md in-flight note (c111ca99b)
- 2026-10-20 9b3b2dc11 none — Merge lane/qskill: /q (owner's next question) and /idle skills
- 2026-10-20 72c8dccaa none — Merge lane/procdocs: BRIEF_TEMPLATE + build-go stop rule; superseded doctrine refreshed (apply_here 1, 7)
- 2026-10-20 441ce7e6f none — Merge lane/devmethods: dev-methods handoff for other projects + apply_here proposals (docs only)
- 2026-10-18 f5fc8dcd6 none — Merge lane/citri4: ctx_span readers.txt no longer cites plan.md by line (PL14; CI 39187335028 red)
- 2026-10-18 3a3e1c271 none — Merge lane/ctxspan21: ctx_span.md rev 2.1 (re-check R1-R4 applied; per-thread narrowing; row-gated absent)
- 2026-10-18 891df789c none — Merge lane/ctxspan2: ctx_span.md rev 2 (9-cell table, A1 fix, derived lists, \A/\z census) + kit_proof r4 edit
- 2026-10-18 cb9f4f801 none — Merge lane/ctxspan: ctx_span.md design note for re-scoped [DD-11.5] (D168)
- 2026-10-18 e90028226 none — Merge lane/lostset (dd11set): the [DD-11] family survey for the DD-11.5 review
- 2026-10-18 b1effe937 none — Merge lane/u1rev21: kit_proof.md revision 2.1 (re-check applied; admitted-set delta 0)
- 2026-10-18 25489ec59 none — Merge lane/u1rev: kit_proof.md revision 2 (r3 panel applied)
- 2026-10-18 03c469692 none — Merge lane/u1design: [KIT-VERIFY] U1 design note (kit_proof.md), PROPOSED, panel next
- 2026-10-18 1be8db215 none — Merge lane/kvcensus: [KIT-VERIFY] proof census (D161 add. 16 gate): whole-cover 87 bench / 1,060 corpus, DFA p
- 2026-10-18 b39a69c2e none — Merge lane/rwfix: [REGIME-CORPUS] four bad nonenglish files replaced, CRLF/head-bias caveats recorded
- 2026-10-18 550d91f9a none — Merge lane/memfn-b3: kit docs (journal, responses, wake)
- 2026-10-16 a96934d59 none — Merge branch 'lane/iterrev3' (findall_iter.md rev 3: panel r5 discharged, no owner check, batch setter)
- 2026-10-16 dbd7498ca none — Merge branch 'lane/cmprev4' (compound_entries.md rev 4: part-layout controls, dial presets)
- 2026-10-16 37df1ab28 none — Merge branch 'lane/wcfix' (window_contract.md rev 3.1: r4 panel discharged, C-PERT, one render point)
- 2026-10-16 335551be7 none — Merge branch 'lane/iterrev' (findall_iter.md rev 2: iterator as compound controllers)
- 2026-10-16 ee858ac95 none — Merge branch 'lane/cmprev2' (compound_entries.md rev 3: panel r3 discharged)
- 2026-10-16 64e77cf9a none — Merge branch 'lane/wcrev3' (window_contract.md rev 3: E-1 design, C-1..C-16 applied)
- 2026-10-16 14feaf4d9 none — Merge branch 'lane/msrev3' (measure_sets.md rev 3: r2 re-check discharged)
- 2026-10-16 74ac73f7f none — Merge branch 'lane/cmprev' (compound_entries.md rev 2: five pinned part-layout positions, L0-L11 first-match t
- 2026-10-14 9044e42c1 none — Merge branch 'lane/cmpentry' (compound_entries.md: entries as compound controllers, the dial's part-layout row
- 2026-10-14 86a9638da none — Merge branch 'lane/rwquest2' ([REGIME-CORPUS] J1b sealed reserve: 165 blinded questions, hash-only)
- 2026-10-14 e735ea26d none — Merge branch 'lane/iterdes' ([FINDALL-NEXT] D165 iterator design note, docs + compile-only probes)
- 2026-10-14 54f350c44 none — Merge branch 'lane/msetrev' (measure_sets.md rev 2.1: panel r1 applied, D166 add. 2 ruled, [KNOW-SRC] module +
- 2026-10-14 24c914758 none — Merge branch 'lane/rwquest' ([REGIME-CORPUS] step 2: 177 blinded user questions over the real-world corpus)
- 2026-10-14 7fd669ea9 none — Merge branch 'lane/msetdes' ([MEASURE-SET] design note, docs only; D166 + add. 1/1.1)
- 2026-10-14 c63e272e0 none — Merge branch 'lane/rwcorpus' ([REGIME-CORPUS] step 1: licensed real-world subject corpus, fetch script + manif
- 2026-10-14 9afeee362 none — Merge branch 'lane/memfn-docs' (kit design/record docs onto main: regime_eval, r17b_prime, costmodel/gridread,
- 2026-10-13 32adad7ea none — Merge branch 'lane/armread' (facts: per-engine C_call/C_match/c_byte from the joint regime slot)
- 2026-10-13 3182dddf5 none — Merge branch 'lane/slotarms' (pcrec engine arms for the joint regime slot, kit harness contract layout)
- 2026-10-13 c4e30f413 none — Merge branch 'lane/regimefacts' (facts: liner/dinghy cost constants and crossovers from existing data)
- 2026-10-13 5fede9b20 none — Merge branch 'lane/origsurvey' (search-origin survey over the kit's R17-b loss table)
- 2026-10-13 ebb90adce none — Merge branch 'lane/o101ans' (facts for bench O-101's four asks)
- 2026-10-13 68bd5fea6 none — Merge branch 'lane/memfn-g2isa' (kit: G2 SIMD arms gated on host ISA; loud named skips)
- 2026-10-13 37084389c none — Merge branch 'lane/ci4tri' (CI shard 1 red: kit G2 x86-64-v4 SIGILL on a non-AVX-512 runner)
- 2026-10-13 43e741e25 none — Merge branch 'lane/memfn-g2pin' (kit: G2 SIMD taskset pin derives from available CPUs; CI shard 1 red)
- 2026-10-13 52c2c3917 none — Merge branch 'lane/citime' (CI make test timeout: growth, not a hang)
- 2026-10-12 acd382238 none — Merge branch 'lane/plantri' (plan.md triage report)
- 2026-10-12 690dc4e03 none — Merge branch 'lane/cprev22' (compound.md rev 2.2)
- 2026-10-12 c8b7a7e9e none — Merge branch 'lane/b3rev'
- 2026-10-12 3e6a15424 none — Merge branch 'lane/cpcall'
- 2026-10-12 076431df5 none — Merge branch 'lane/wcrev2'
- 2026-10-12 2a8eda971 none — Merge branch 'lane/wcrev'
- 2026-10-12 faefb587d none — Merge branch 'lane/b3meas'
- 2026-10-12 9ca57e4d3 none — Merge branch 'lane/d161note'
- 2026-10-12 096f7d703 none — Merge branch 'lane/b3cost'
- 2026-10-12 3bcb4fe0a none — Merge branch 'lane/endmark'
- 2026-10-12 cb1b9e68f none — Merge branch 'lane/mscomp2'
- 2026-10-12 f24c81282 none — Merge lane/mssurvey: [MATCH-SPLIT] step-0 survey (pin-only 35, bench 0; quadratic confirmed on 11 trim shapes;
- 2026-10-12 9a1381a24 none — Merge branch 'lane/a5inv'
- 2026-10-11 f9250a4e4 none — Merge branch 'lane/wingame2' (window-search game: Frank's refine policy)
- 2026-10-11 d56ae8231 none — Merge branch 'lane/wingame' (D161 window-search game, counts only)
- 2026-10-11 6d80ba45d none — Merge branch 'lane/twintime' ([LOSS-REVIEW] quiet-box twin timing: seam helpers, T5)
- 2026-10-11 6a697d72a none — Merge branch 'lane/pcureport' (report: the cost family's input formulas)
- 2026-10-11 bf460fa33 none — Merge branch 'lane/pcurev' ([PRIOR-COST-UNIFY] design note rev 2)
- 2026-10-11 2a3b839d0 none — Merge branch 'lane/pcudes' ([PRIOR-COST-UNIFY] design note rev 1)
- 2026-10-11 7768e74dc none — Merge branch 'lane/msthink' ([MATCH-SPLIT] requirements note)
- 2026-10-11 edddc3812 none — Merge branch 'lane/lrrev' ([LOSS-REVIEW] fixes.md revision 2)
- 2026-10-11 211bc5f3d none — Merge branch 'lane/lrfix'
- 2026-10-11 28b3df8aa none — Merge branch 'lane/lrdfa'
- 2026-10-11 c32eb1e15 none — Merge branch 'lane/lrvm'
- 2026-10-11 df949ed41 none — Merge branch 'lane/lrmisc'
- 2026-10-11 a7715af43 none — Merge branch 'lane/memfn-ideas3'
- 2026-10-11 48343196e none — Merge lane/memfn-r15: R-15 scoping notice + report (docs only)
- 2026-10-11 873041927 none — Merge lane/rewtwin: rev-end-width measurement (K103 fix (b); scratch tier; docs/harness only)
- 2026-10-11 8c11e4bd2 none — Merge lane/rlhtwin: one-byte handoff measurement — entry-only captures 0-6%, re-entered handoff 109-120% of re
- 2026-10-11 5950c406e none — Merge lane/rincensus: rev-inner census under the ruled gates + multi-branch model (branch composition finding)
- 2026-10-11 50835b064 none — Merge lane/rinmodel: rinner_model gains the factor-free G2 arm (D151 add. 5): 0 wrong arm-only on libpcre2 10.
- 2026-10-11 3d8f1143a none — Merge lane/memfn-ideas2: Q-RQ4-1 ruled by Frank (keep KB; trim vrun verify; re-time) — notice, ideas, journal
- 2026-10-10 6e925916b none — Merge lane/et1twin: [ENG-TACTICS] stage 1 trigger (K12 recount under G2 + reverse-inner hand twins; docs/harne
- 2026-10-10 2aaa2bd15 none — Merge lane/memfn-rq4: RQ-4 tier-U timing (kit slot20) — harness, table, report addendum, responses notice (doc
- 2026-10-10 a2f66450f none — Merge lane/memfn-ideas: memfn/docs/ideas.md (docs only)
- 2026-10-10 f9eb4094a none — Merge lane/revpred: REVEND acceptance-cell predictions for bench O-91 ask 2
- 2026-10-10 6dd1394ef none — Merge lane/planaudit: plan STATE audit (ART-POSS-ARMS closed; 6 rows retagged with landed/remaining notes)
- 2026-10-09 856b632d7 none — Merge lane/landrev: [START-LANDING] rev 2 (24 panel ids; linear skip guard; derived edit set)
- 2026-10-09 f008e1fbb none — Merge lane/landdes: [START-LANDING] design note + twins (design only)
- 2026-10-09 34766669a none — Merge lane/locfin21: locate_finish.md rev 2.1 (path derivation in L0; 27 re-check ids dispositioned)
- 2026-10-09 1ec2d53bc none — Merge lane/locfin2: locate_finish.md rev 2 (all 38 panel ids dispositioned), where_to_start.md §2.2 E1 fix, ce
- 2026-10-09 d8c1b489c none — Merge lane/encinv: [ENC-DATA] encoding data inventory + layout proposal (design only)
- 2026-10-09 bd8c41867 none — Merge lane/walksurvey: gratuitous-walk survey (docs/dev/walk_survey.md + studies/walk_survey; measurement only
- 2026-10-09 57fe04efb none — Merge lane/locfin (6d64f4b0): D156 locate x finish design note + census (design only)
- 2026-10-09 8536a75a4 none — Merge lane/u8pick0 (1a02f131): [U8-PICK] STEP 0 twin (studies only)
- 2026-10-09 49bc507bb none — Merge lane/revrev (82763dc0): [OPT-REVEND] rev 2 (walk-only primary, X1-X13 dispositioned) + r2 twin/timing
- 2026-10-09 d33d38990 none — Merge lane/revq1: REVEND Q1 bounded-pattern timing (studies only)
- 2026-10-09 7a6c7d506 none — Merge lane/revdes (a161e4e4): [OPT-REVEND] design note + hand-twin (docs/studies only)
- 2026-10-09 df66a0323 none — Merge lane/memfn-r12 (f7811f57): R-12 step 1 scoping, VMLAZY + N7U (docs only)
- 2026-10-09 47842ee33 none — Merge lane/memfn-r4e0b tail (2c1ff669): kit journal + wake.md, R-11 complete (docs only)
- 2026-10-09 6b70cd391 none — Merge lane/memfn-skill: pcrec-memfn-manager skill, deadlock check folded into the heartbeat (Frank 2026-10-09)
- 2026-10-09 ee1c79b23 none — Merge lane/r9d (ad3d9ea4): [MEMFN] R-9 done, r9b light re-check applied (docs only)
- 2026-10-09 f27ff639f none — Merge lane/memfn-m7: kit wake.md + journal at session reset (docs only)

- 2026-11-04 416eee8f4 none — merge lane/memfn-k1102: unit 1c done line, review 2026-11-04-r2, critic skill, journal, wake (docs)
- 2026-11-04 7b671bc2c none — merge lane/memfn-k1102: unit 1b done line, review 2026-11-04-r1, critic skill, journal (docs)
- 2026-11-04 b0f3d0339 none — merge lane/memfn-k1102: unit 1g done line, review r5, critic lessons, kit journal and wake (docs)
- 2026-11-04 260a64f6d none — merge lane/manif1: manifesto owner ruling 2026-11-04 (docs)
- 2026-11-05 daf6f002b none — roadmap §5 R24 restated (docs; the commit the run froze at)
- 2026-11-03 564db08c5, 2636dee99 none — merges lane/memfn-k1102 (span_pick rev 5.2 + review r2) and lane/krat (kit ratchet rows, plan rows); docs
- 2026-11-02 f765579fa, 6c0510439, 0aad640a4, 884996ef6, b921496ac, 42668dd6a, 80e549c9c, 00529d7fa, 60825d388, 2f21bc9ae none — merges (lane/memfn-k1102 span_pick revs 1-4 and reviews, R-33 simulation, D186 units inventory, kitunits survey, 588 bar re-read; lane/memfn-pricesurvey; lane/rulepilot pilot; lane/kdoc136); no src/ cli/ lib/ memfn/src/ tests/ scripts/ change (docs, studies, ledgers)
- 2026-11-02 dc6a40dfb major — merge lane/p1build, the merge of record of the f5de088bf landing already listed above (P1 landmark walk, abi 95); one landing, not a second major

**loose landing lines** (as recorded in the Runs section before the reset)

Landing 2026-10-30 62383db53: lane/fsfix (code-header crash fix + test pins; minor, test-side + cli) and the kit's simdset (zero movers) merged; full-suite triggers per D177 unchanged (no abi event).
Landing 2026-10-31 3bc599c92: lane/vmrec (VM record-first refactor, step (a), D182; class major: an emitter rewrite, byte-identical, no abi event); identity 744-vmrecm-ident 68 arms movers=0, full make test green (745), mech 9/10 + 7/7 detected; full-suite triggers per D177: an emitter rewrite counts as major.
Landing 2026-10-31 73f1ea820: lane/axtri (form-census floor re-pin for kit S3 cover, abi 92; class none: test-side floors only, no emitted change); 763-axtri-census checks failed: 0. Closes the 758 axes red (the stale floors); full-suite triggers per D177 unchanged.
Landing 2026-11-01 (merge of lane/qorder): queue tooling only (scripts/boxqueue, queuewatch, boxlock, boxqueue_window); class none for the product (no src/ change); full-suite triggers per D177 unchanged.
Landing 2026-11-01 (merge of lane/scensus): docs plus a lane evidence script (docs/dev/lanes/scensus_*, scensus_evidence/); class none, no src/ change; full-suite triggers per D177 unchanged.
Landing 2026-11-01 (merge of lane/stream2): design docs only (docs/design/stream/, reviews r2/r3, plan [STREAM], D185 PROPOSED, critic skill rows); class none, no src/ change.
Landing 2026-11-01 (lane landr30, branch lane/landr30; merges lane/memfn-r30b and the kit wake lane/memfn-wake1030): [MEMFN] R-30 widened option A, abi 93 -> 94 (an abi event; a pre-check run window implied by its whole run is not asked); class major, naming D177's trigger (an abi bump / emitted-scaffolding change). Recursion-identity (B) pin re-pinned to cd4c36b92. Validation: queued job 799-landr30-test (make test). Full-suite triggers per D177: counts as major.
Landing 2026-11-02 f5de088bf: lane/p1build ([LANDWALK] stage 1, D184; class major: a new capability, an abi event 94 -> 95, a new search path); recursion-identity (B) pin re-pinned to f5de088bf; full-suite triggers per D177: major +1; recidentity's known (A) moves to 168/383/168/111 (population, not a move). Validation: queued job 830-p1land-test (make test).
Landing 2026-11-03 ef179b9f4: emit_sweep no-fd-pres-pick c-default floor re-pin (cause: P1's landmark walk, pinbis_report.md); class minor (a re-pin).
Landing 2026-11-03 8bc066f96/761521515: span_pick stage 1 unit 1a (dead code removed: mf_set_terms, finder rows R3a/R3b/R4; MF_CLASS_V 6; byte-identical, no pcrec abi event); class minor.
Landing 2026-11-03 c17e43ce8: R-34, G2 test generator use-after-free (test-only); class minor (a fix).
Landing 2026-11-03 a33ca7b0a/c0f0d543b: span_pick stage 1 unit 1f (finder rows R8/R1/R2 and denies fd-r8/fd-ndisp retired, pay rule deleted; registry floor 14->12; MF_SITE_ABI 21, MF_CLASS_V 7; byte-identical, no pcrec abi event); class minor. D177: row 4 (two majors, abi 94 and 95) still pending since 10-27's run; minors accrue under row 5 as well; one run covers every trigger, window awaiting Frank.

Landing 2026-11-07 692ec83b7: lane/memfn-s2e (kit span_pick S2c + S2e: measurement set zen4-grid3@1, measure_store/DEFAULTS idk -> zen4-grid3@1 with 0 movers, libpcrec +16 KB, standing rule span_cards.md §3.5, checks S2952 + est "class NOT fused" self-test; byte-identical emission, test-codegen green, no pcrec abi event) plus the kit's done line (memfn/docs only); class minor (kit data/check landing, no emitted-byte change, no new engine path). D177: row 5 already fires and stays pending; no full suite queued.

Landing 2026-11-07 f77ed1130: lane/altbuild (alternation folds, [RUN-POS-SET] stages 1/2p/2b, abi 97, new engine paths: altnf.c owner, rr_alt hull, drop-islands rung, K139 retry); class MAJOR (lane validated: make test at def03a8cf, mech + reach, full axes GREEN 19:13). D177: row 5 fires (minors accrued); row 4 (2-3 majors: abi 94, 95, 96, 97) now fires too. No suite queued by the landing lane; the manager queues the night battery.

Landing 2026-11-09 cf578177e: lane/u3mech (kit U2 per-CPU SIMD seam + pcrec U3 targets, abi 98, MF_SITE_ABI 26, review 2026-11-08 r5 xarch ruled); class MAJOR. D177: row 4 (2-3 majors since the last green run: abi 96, 97, 98) FIRES; row 5 already fires and stays pending; the 2026-11-08 a0a829246 run was RED (mech), which resets nothing. A full run IS triggered; not queued by the landing lane (the manager schedules the next window).

RED: 2026-11-08 a0a829246 test=green strict=green axes=green san=green alloc=green lint=green mech=RED(rc=2) recidentity=green log=build/full_suite/20261108_a0a829246 duration=45759s

Landing 2026-11-09 df9f79996: lane/sae1 (b819993a4) + lane/sae2 (ce02a975d), span arms E1+E2 ([REQ-EMPTYCAT], D191; empty quantified pieces and zero-width items as run units via the walk-arm table and first-match rb_rep_rows; test-only restore lever --harness=restore=empty|zero; no abi event; answers unchanged; E1 and E2 each validated ident/census/axes/mech/make test GREEN, reviews 2026-11-09 r3 and r4); class MAJOR (new walk-arm capability and lever, new check/identity tooling). D177: row 4 already fires from the U2+U3 MAJOR of cf578177e, now with a second major accrued; the one full run covering both is still OWED, not queued by the landing lane (the manager schedules the next window).

Landing 2026-11-10 2d72849ed: lane/memfn-s30a (f5c2f416a), kit R-35 3.0a (kit-only; no src/lib/cli change, no pcrec abi or MF_SITE_ABI event; one docs conflict in the lanes archive resolved as a union). MAJOR; the Wednesday 01:00 full suite covers it. make + make strict green; test-codegen and the test-memfn sections queued under boxlock (kitland3 scratch), verdicts OWED.

Landing 2026-11-10 f7eb10528: lane/sar1mrg (22b7da3f0), span arms R1 merged onto E1+E2 (no pcrec abi or MF_SITE_ABI move; one docs conflict in the lanes archive resolved as a union; post-merge make/strict/test-codegen/test-rxtsource/facts checks green). MAJOR; the Wednesday 2026-11-11 01:00 full suite covers it

Landing 2026-11-10 7658295b3: lane/memfn-k381 (b8ca72ccb), kit R-38 K38-1, one run decision kit_run_decide (kit-only plus tests/memfn; zero emitted bytes; no pcrec abi or MF_SITE_ABI event; kit gates 530-539 GREEN vs 25c5094ec; post-merge make strict green). MINOR: covered by the Wed 2026-11-11 01:00 full suite.

Landing 2026-11-10 79440bf19: lane/sartie (e947f70c9), R1 tie rule test-only restore switch restore=tie (no abi or MF_SITE_ABI event; default emitted bytes unchanged; gates 231/233/234/235 GREEN; post-merge make strict green; critic round waived: test-only lever). MINOR: covered by the Wed 2026-11-11 01:00 full suite.

Landing 2026-11-10 092516b60 + 2cc59b95e + 39da816d7: lane/dixcite and lane/dixt1b, [DOC-INDEX] tooling (doc_cites.py resolver + baselines; scripts/INDEX.md, entry scripts profile + --lint-scripts, discoverability lines). Docs/tooling only, no src/lib/cli. NONE (rides the 2026-11-10 evening full suite).

RED: 2026-11-11 7d74499bc test=RED(rc=2) strict=green axes=RED(rc=2) san=RED(rc=2) alloc=green lint=green mech=RED(rc=2) recidentity=RED(rc=2) log=build/full_suite/20261110_7d74499bc duration=48971s

Triage 2026-11-11 (run 7d74499bc): every red is TEST TOOLING, no product bug, no wrong answer. test + san = the K37 compiler-token check on tests/doc_lint/run_doc_lint.sh:33 (fixed on main dc1988069). axes = [RUNAXES] --memfn= arm reach floors stale after span arms R1 f7eb10528 (re-pinned, lane/axtri). recidentity = FILEPIN stale after 001c0faf5 moved the RX_REQ_RUN stamp value, abi unchanged, program region 0 diffs (re-pinned, lane/ridtri). mech = 4 check gaps (S1868, S706/S708/S711: tests added), 2 stale anchors (S268, S465: re-anchored), 1 declared COMPILE-CATCH (S1896) (lane/mechtri2). Each fix's gate queued; next full run covers all.

Landing 2026-11-12 7c16349d7 (+ kit done-line merge): lane/memfn-k382 (f95739f5f), kit R-38 K38-2, the seam event (run handed to the kit uncut in set form, kit_run_decide answers mf_class.run, omin<0 admitted, head_max int64_t; pcrec-side window cut and scan pick deleted). MAJOR: artifact abi 103 -> 104, MF_SITE_ABI 27; FILEPIN re-pinned to the merge; post-merge make strict green (after make rebuilt a stale libpcrec.a). Cloud kinds green; mech red S708 (witness subjects under 7 bytes) fixed in the same landing lane. Needs the next full suite.

Landings 2026-11-12..15 (recorded late, 2026-11-15 by main): REQ-PAST-LAST (reqpast, abi 105); S2 (lane/s2land, run-pos-set stage 3 + R-38 Part D; abi 106) with the arms re-pin, the D27 Part D witnesses, mech re-aims, R-43; rule (1) alt_union ON (13f46ea50, abi 107); CI fixes 62a5aae77, a518df820; axtri1115 test-axes allowances for the D27 budget witness (65551ae98). MAJOR (abi 104 -> 107). Covered by the cloud full suite dispatched on 65551ae98 (Frank 2026-11-15: run it in the cloud, alongside other work; alloc and lint stay local).

RED: 2026-11-15 cloud full suite on 2275777e0 (suite-2275777): test GREEN, axes GREEN, ubsan GREEN, asan GREEN, recidentity GREEN, mech RED (1 of 90 shards: S486-dfahat-t-widened UNREACHED, a stale witness, no answer finding). alloc and lint (local) owed. Re-aim of S486 owed after the owner stop of 2026-11-15 03:05 lifts.

Landing 2026-11-15 ac91d48bb: lane/s486re, S486 reach probe re-aimed (tests only; no src/lib/cli; no abi event). MINOR. Closes the 2026-11-15 cloud suite's one red (mech S486 UNREACHED) with run 43735287840.

Landing 2026-11-15 c6308ddc8: lane/fixposts2 (825af3c1e), post-S2 review fixes (r1/r3/r4): one src/facts/req.c respell with emit identity 490 pairs SAME, restore-table row scan, S711/S474 re-aims, floors re-pinned to measured; tests and floors. Proven on the branch tip by cloud make test, cloud axes, cloud mechrows S474/S711/S3012, box job 702. Post-merge make/strict/test-plan-lint/sabotage anchors/CLAUDE.md size green; three docs conflicts (critics.md, lanes archive, reviews/CLAUDE.md) union-resolved. MINOR.

Landing 2026-11-15 fff636eda: lane/covs1f (tip 0be2db691, contains lane/covs1), [COVER-CAP] stage 1, abi 107 -> 108. MAJOR: a default route changes (the cover's exact stretch is read off the anchored machine, the NFA span slice is deleted). Proven on code commit 0fd00688f by cloud make test (run 43773092490), cloud mech rows (43770809120), box prediction check (lost=0 unexplained=0, 13 gained movers), sanitizer battery, sections/reach/ctime/z2; code round r9 and re-check r11. Identity gate re-pinned to the merge (afb80ba68). D177 trigger fires: offer the owner the full suite.

Landing 2026-11-15 4c8cf3c38: lane/memfn-mfind (kit tip 363fec82e), the kit's finder instrument (fused inline one-member finder, an UNPICKED measuring instrument, Frank 2026-11-15) plus the slot harness extension. No abi event (abi stays 108), 0 emitted-byte movers against the kit's base; the identity gate's pins untouched. MINOR. Three conflicts resolved (two index files kept both sides; tests/axes/run_axes.sh kept main's walk_arms.def derivation plus the `--harness=mfind` arm, ruling R-1). Post-merge make, make strict and make test-plan-lint clean. Cloud evidence OWED on 4c8cf3c38: test run 43783139214 (cloud/main/test/land1115d-test), recidentity run 43783186359 (cloud/main/recidentity/land1115d-recid), axes run 43783234904 (cloud/main/axes/land1115d-axes).

2026-11-16 db7aab3de alloc=green lint=green log=build/alloclint/20261116_db7aab3de

LOCAL STAGES GREEN: 2026-11-16 db7aab3de alloc=green lint=green (job 300-main-alloclint, docs/dev/lanes/alloclint_job; log build/alloclint/20261116_db7aab3de). Covers the alloc and lint stages owed since the 2026-11-15 cloud full suite on 2275777e0; main at db7aab3de carries [COVER-CAP] stage 1 and the kit finder unit. The other stages at this commit are NOT run: a full suite is still due (stage 1 was a major landing).

Landing 2026-11-16 7875d630d: lane/shardfix, tests/ci/cloud_mech_shards.tsv regenerated from the committed measurements (S3170, S3198 had been dropped; cloud_mech_check red on main). Test table only; none.

Landing 2026-11-16 ce6bfe8d5: lane/memfn-d3wire, the kit's R-44 D3 floor gate (tests/memfn, tests/lib, tests/ci, Makefile, reviews; tests only, no emitted byte, no abi event; cloud make test and axes sweep GREEN on this tip, runs 43908143424 and 43908234585). MINOR.

Landing 2026-11-16 f6274c11b: lane/memfn-scanrow, the kit's timing-harness scan-row fix (docs/design/memfn/span_cards/slot harness + docs; no src/lib/cli/memfn/src change). None.

Landing 2026-11-16 591ed0f5a: lane/r45chk, lane/revjc, lane/jcfix (with lane/jcfold2): read-only R-45 check reports, critic review r26 jointcond + critic-skill process changes, docs/design/joint_condition.md and its reports/evidence scripts (docs and design only). None, one line for the three.

2026-11-16 e43603862 test=green(cloud) strict=per CI axes=green(cloud) san=green(cloud ubsan+asan) alloc=green(local db7aab3de) lint=green(local db7aab3de) mech=green(cloud) recidentity=green(cloud) log=cloud runs suite-e436038 duration=cloud-sharded

This is the CLOUD full suite (`scripts/cloudrun --suite`, run names suite-e436038, six stages) plus the two stages the cloud does not run, alloc and lint, run locally on db7aab3de (`git diff --stat db7aab3de e43603862 -- src lib cli memfn` is empty, so that verdict speaks for e43603862). strict: not run by the suite; CI's strict step is green on ed9677782, a descendant of e43603862 (CI run 43912647999); CI on e43603862 itself was cancelled by later pushes (main CI cancels on push). mech counts not extracted (cloud mech run 43901505325: 90 of 90 shards green, 0 red).

GREEN run 2026-11-16 e43603862: the first fully green full suite since 2026-11-05 daf6f002b, and the first green CLOUD full suite; counters reset (D177). Landings covered: the block below.

2026-11-16 note on the RED line of 2026-11-15 (cloud full suite on 2275777e0): its owed items are discharged. alloc and lint: yes, by the db7aab3de LOCAL STAGES GREEN line above (and this run's table row). The S486 re-aim: `git log --oneline 2275777e0..e43603862 --grep S486` finds ac91d48bb (merge lane/s486re: S486 reach probe on the detector's own arm; reach sweep 1299 rows 0 unreached; cloud mechrows S486 green) and 3e58cf0de, both ancestors of e43603862, and this run's mech was green on all 90 shards. The 2275777e0 red is closed.

### Covered by run 2026-11-16 e43603862

The first green cloud full suite: every landing up to and including e43603862 is covered. The lines below moved here verbatim from "Since the last green full suite" (the D177 reset). The loose `Landing ...` lines of 2026-11-15 and 2026-11-16 earlier in this section whose commits are ancestors of e43603862 (ac91d48bb, c6308ddc8, fff636eda, 4c8cf3c38, db7aab3de, 7875d630d) are covered too and stay where they were recorded; the ones for ce6bfe8d5, f6274c11b and 591ed0f5a are not ancestors and are counted in "Since the last green full suite".

**major**

- 2026-11-07 c44649a69 major — [VLOOKBEHIND] stage 1 merge (lane vlbbuild, landed by vlbland): bounded variable-width lookbehind, a new construct class (supersedes [DD-14.LB]'s refusal), abi 95 -> 96, new seam entry fwd_step; recursion-identity (B) pins re-pinned to the merge; post-merge test-registry, test-codegen, test-plan-lint green; branch validation: make test, mech 1-4, reach, abisweep, axes 495 green
- 2026-11-09 cf578177e major — merge lane/u3mech edf78bcbf ([XARCH-DEV] kit U2 per-CPU SIMD seam + pcrec U3 targets), abi 98, MF_SITE_ABI 26; review 2026-11-08 r5 xarch ruled, fixes in; landing lane landu3; recursion-identity FILEPIN/ABASEPIN re-pinned to the merge; lane gates: make test, strict, axes, mech, movers, sections, sweep (landsweep 080 green on edf78bcbf), kit 560-569 + 089
- 2026-11-14 9cecc3caa major — merge lane/s2land (23700b344, [RUN-POS-SET] stage 3 S2 + kit Part D + R-41), abi 106; recursion-identity FILEPIN/ABASEPIN re-pinned to the merge (65ef919fc); landing lane s2fin; lane gates: cloud test GREEN at 692e5f431, cloud axes GREEN at 23700b344; post-merge make and make strict green, test-codegen/test-registry/test-rxtsource per the s2fin report
- 2026-11-14 e711c6fe6 major — merge lane/r1on (14325654b, [RUN-POS-SET] stage 2a rule (1) alt_union default ON), abi 106 -> 107; recursion-identity FILEPIN/ABASEPIN re-pinned to the merge (ceaa058c9); landing lane r1land; lane gates: cloud test, axes r1on-axes2 and mechrows GREEN at 14325654b; post-merge make strict green, test-codegen/test-registry/test-rxtsource/test-startset/test-cand-oracle per the r1land deliver

**minor**

- 2026-11-08 bfecd6143 minor — merge lane/p1cpu ([XARCH-DEV] P1: -fmemfn-simd[=TOKEN,..] option, kit token parse at option parse, --list-cpu-targets, pcrec_options.memfn_simd; 0 emitted bytes (sweep GREEN); its make test (p1tri re-run) and 6-row mech GREEN)
- 2026-11-08 25d80f2c0 minor — merge lane/mechtri (battery mech triage: 3 witness re-aims/new cells, test-only; its 3-row mech GREEN)
- 2026-11-08 d9df92c0d minor — merge lane/memfn-k0 (kit unit K0, R-36: the CPU target table, new kit TU memfn/src/targets.c + table check at make/strict + 7 sabotage rows S2975-S2981; no emitted byte, no abi event; its gates strict/sections/make test/mech GREEN)
- 2026-11-06 e7341f87e minor — span_pick stage 2 unit S2a merge (kit measurement set format 2 / loader change, limits_check moved; no pcrec abi; test-registry and test-plan-lint green at the landing)
- 2026-11-06 6b04768ed minor — span_pick stage 1 unit 1e merge (fd_route merged into fd_find, renderer rows declared, MF_CLASS_V 7 -> 8; zero movers, MF_SITE_ABI 23, no pcrec abi; its gates 430-439 green; kit k1102 merge is docs)
- 2026-11-05 39e7b20c5 minor — span_pick stage 1 unit 1d merge (memfn/src/window.c planning core; byte-identical kit refactor, zero movers, MF_SITE_ABI 23, no pcrec abi; like 1a/1c)
- 2026-11-05 564b0e804 minor — lane/mechfix2 merge ([MECH-NOCOMPILE]: sabotage plants fixed/declared, test-only; its own full mech GREEN, job 433: 1102 rows, 0 unexpected, 0 anomalies)

**none**

- 2026-11-06 3686da9be none — span_pick stage 2 unit S2b merge (instruments only; strict and build clean)
- 2026-11-05 f8ba7021c none — ledger: full suite green (docs)
- 2026-11-05 442686b7b none — journal: session 129 evening close (docs)

- 2026-11-16 e3b61292c none — review r30 filed, critic-skill process changes, COND-FAMILY remarks (docs)
- 2026-11-16 57dba69d4 none — plan row COVER-SIZE-LADDER filed, r30 framework note (docs)
- 2026-11-16 5fd97ecbe none — condition_kind.md exploration note and its evidence scripts (docs)
- 2026-11-16 6b32b4ce6 none — condition_kind.md Part II (no-mark exploration) and its evidence (docs)
- 2026-11-16 e2526dc66 none — condition_kind.md Part III (default scope exploration) and its evidence (docs)
- 2026-11-16 0ac65188a none — review r31 filed, critic-skill process changes (docs)
- 2026-11-16 634c67d39 none — review r32 filed, critic-skill process changes (docs)
- 2026-11-16 f646f083e none — condition_kind.md Part IV (searched mode exploration) and its evidence (docs)
- 2026-11-17 910b202ef none — predicates_draft.md rev 23 and its evidence (docs)
- 2026-11-17 b333a2a17 none — predicates_draft.md rev 23 body completed, whole-text routes (docs)
- 2026-11-17 27ae71c9a none — review r33 filed, critic-skill process changes (docs)
- 2026-11-17 522ea5ad6 none — predicates_draft.md rev 23.1 (review r33 fixes) (docs)
- 2026-11-17 e3dd58f2d none — review r34 filed, critic-skill process changes (docs)
- 2026-11-17 4e45dabdb none — predicates_draft.md rev 23.2 (review r34 fixes) (docs)
- 2026-11-17 f36a63f27 none — scripts/loadshame watch list + --present (scripts)
- 2026-11-17 2b374961f none — lane pathimpact: predicate draft re-run under branch-scope (ii), evidence (docs)
- 2026-11-17 1eec5b211 none — lane rxmodel: regex models of the open predicate choices on libpcre2, evidence (docs)
- 2026-11-17 f857b3132 none — lane lastpass: evidence for last-pass-default (docs)
- 2026-11-17 4f820eef4 none — lane archhist: refactor-history survey, ARCH-STEP unit A1 (docs)
- 2026-11-17 1c353a118 none — lane archreview: architecture-level tree review, ARCH-STEP unit A2 (docs)
- 2026-11-17 194b33161 none — lane rxlib: rx_module.md design note, PROPOSED rev 0 (docs)
- 2026-11-17 88885b3a2 none — lane archgoals: architecture goals document, ARCH-STEP unit A3 (docs)
- 2026-11-17 092e0fd1a none — predicates_draft.md rev 24 (the 11-17 rulings) (docs)
- 2026-11-17 d386a7786 none — lane archroles: pcrec-architect skill, critic architecture mode, ARCH-STEP unit A4 (docs, skills)
- 2026-11-17 b23e05000 none — lane archgoals2: architecture goals revised to the owner's review (docs, skills)
- 2026-11-17 a4e27e3bf none — lane archgoals3: four architecture goals + the judgement section (docs, skills)
- 2026-11-17 90e24afcd none — review r40 filed (predicates_draft.md rev 24), critic-skill process changes (docs)
- 2026-11-17 b0d6890d1 none — predicates_draft.md rev 24.1 (review r40 fixes) (docs)
- 2026-11-17 ddd83fb1c none — predicates_draft.md rev 24.2 (per-pass labels, the evening's rulings) (docs)
- 2026-11-17 299d43c27 none — lane archtiers: architecture document in five tiers (docs, skills)
- 2026-11-17 b8dac2188 none — review r42 filed (predicates_draft.md rev 24.2), critic-skill process changes (docs)
- 2026-11-17 6a9a1afe7 none — predicates_draft.md rev 24.3 (review r42 fixes) (docs)
- 2026-11-17 0cf299152 none — predicates_draft.md rev 24.4 (one label rule; the evening's rulings) (docs)
- 2026-11-18 453643836 none — architecture notes dense_hit_arch.md and req_lookaround_arch.md ACCEPTED (reviews r49, r50), register rows entered (docs)
- RUN 2026-11-19 52afb3a81 / ab7e87c02 CLOUD suite (suite-52afb3a + covtri1119 re-runs): ubsan, asan, axes, recidentity GREEN on 52afb3a81; test RED (g2 shard timeout, limit 35 -> 50 min) re-run GREEN on ab7e87c02; mech RED (S526, S1138 plants outdated) rows re-run GREEN on ab7e87c02 (triage lane covtri1119). Local alloc + lint GREEN on f8789cd2e, 2026-11-20 (build/alloclint/20261120_f8789cd2e). Covers the [COVER-CAP] landing 77edff7ae.
- RUN 2026-11-20 d68a1294c / 47ba76682 CLOUD suite (suite-d68a129 + re-runs): ubsan, asan, mech GREEN on d68a1294c; test RED (shard 10 setup step, exit 100, infrastructure; l1cltri) re-run GREEN on d68a1294c (suite-d68a129-r2); recidentity RED (FILEPIN, 49 call-free patterns, all census movers, program region identical) and axes RED (D3-FLOOR census only, 0 answer mismatches in 90,887) re-pinned on lane/l1pins (kit OK on the census) and re-run GREEN on 47ba76682 (suite-l1pins). Local alloc + lint GREEN on f8789cd2e (build/alloclint/20261120_f8789cd2e). Covers the lookaround L1 landing d68a1294c.
- 2026-11-21 f9b1b21eb minor — merge lane/k152r67 6f48ec987 (K152 compile-stack fix: the NFA builder's compile_ast arms on their own frames, dispatcher 384 -> 32 B, every DEPTH_FAMILIES row at 250; review r67 fixes; a bug fix, zero emitted-byte movers); cloud make test GREEN (run 44875195557)
- 2026-11-21 559289e85 minor — merge lane/specfix2 25b136047 (the spec-first suite tests/spec_mod0 repaired and wired into make test; K153 registry rows as a flip-proof ratchet; review r70 fixes; a test-suite repair, no src/ change); cloud make test GREEN (run 44877309854)
- 2026-11-21 c279e7e26 minor — merge lane/memfn-k1108 0481a4130 (R-47 U1, the block-span form-table remodel plus the SPAN-SEED .rxt; an answer-identical kit remodel, 0 emitted-byte movers, no abi event); kit reviews r68/r69/r71/r72; box 713-716 GREEN
- 2026-11-21 2d8beeb2a major — merge lane/memfn-k1108 994de281c (R-47 U2+U2b, the block span's vector wrapper: a window walk's one-class stretch calls an always_inline selector, new gate span_vector_identity.py, review r75) re-pinned to abi 110 at 1feeb3fe1 (kit stamped 111; L3 takes 111): a kit byte move + abi event; D177 row 3 (a major refactor/new engine path lands) FIRES again, row 4 (2-3 majors since the last green full suite) now counts 2 (L3-remodels 1c26d77ea, this one; L1 d68a1294c is covered by the baseline); full-suite owed per the schedule; local test-codegen/registry/rxtsource: see u2land_report.md
- 2026-11-22 e4f861642 major — merge lane/memfn-k1108 d04ee5047 (R-47 U3, the block span's vector w32 level block: at a target admitting the 32-byte level each vector span selector gains a bracketed `__w32`/`__w32_b` block, `MEMFN_FORMS` span-vector@w32; SIMD-off movers 0, SIMD-on movers only the V sites; kit reviews r76-r80) re-pinned to abi 111 (kit stamped 112; L3 re-pins to 112 after): a kit byte move + abi event; D177 row 3 FIRES again, row 4 counts 3 majors since the last green full suite; full-suite owed per the schedule; local test-codegen/registry/rxtsource and cloud runs: see u3land_report.md
- 2026-11-22 d912756d1 minor — merge lane/k159r81 8b207bb67 (K159 width-walk repeat stop + r81 fixes; answer-identical, no abi event)
- 2026-11-22 508bbaf3c none — merge lane/pred-rev28 399ef98f4 (predicate rulings 11-19..22 folded, review r77; docs only)
- 2026-11-22 2d9f31306 none — merge lane/pred-rev28 30ca2520d (predicate rulings of 11-22 folded, review r82; docs only)
- 2026-11-22 d92d672be major — merge main (U3 at abi 111) into lane/l3land (lookaround unit L3 ([REQ-LOOKAROUND] span_arms L3): a required run may begin inside a positive lookbehind, the signed landmark move with its end clamp, per-sign re-ask stale test; the forward-scan re-entry declined at K < 0; reviews r65/r66; owner 2026-11-22 "back-findall-cost: land it with your lean") re-pinned to abi 112 (the lane stamped 110; U2 and U3 landed first): a new engine path + abi event; D177 row 3 FIRES again, row 4 counts 4 majors since the last green full suite (L3-remodels 1c26d77ea, U2 2d8beeb2a, U3 e4f861642, this one); full-suite owed per the schedule; local test-codegen/registry/rxtsource and cloud runs: see l3land_report.md
- 2026-11-22 b4c2d4431 major — merge lane/l3mechtri 6dd4a4c7c ([REQ-LOOKAROUND] L3 at abi 112, D3-FLOOR re-pin, S501 re-aim)
- 2026-11-22 dca22c35e minor — merge lane/memfn-k1108 3e62406e2 (R-47 U4, block-span checks only: G2-V with guard pages, 22 pin cells, span_ksource, C18 amendment, routing V leg, FLOORS 74/105, sabotage rows S3525/S3526/S3530-S3536; one edit outside memfn/: tests/compound/run_lever_fence.sh ALLOW; no abi event)
- 2026-11-22 9b36e5685 none — merge lane/pred-rev28 75d2318bd (predicate default-export + export-list, review r83; docs only)
- RUN 2026-11-22 b204ffd8c CLOUD suite (suite-b204ffd): test, axes, ubsan, asan, mech, recidentity ALL GREEN on b204ffd8c (first try), covering L3 (abi 112), U2, U3, U4, K159
- 2026-11-23 f27256133 minor — merge lane/memfn-k1108 6465df2c7 (R-47 U5: measurement cards C6/C6c, formhash span fold; no emitted byte, no abi event; kit 750 test + 751 mech GREEN at 26ef32ad5)
- 2026-11-23 ffddc2380 none — merge lane/pinmsg df072ce0a ([PIN-MSG-DEPTH]: S1760/S1761 reach probes on a short temp path; test-only; review r85)
- 2026-11-23 fc3824516 none — merge lane/pred-rev28 014ebc42f (review r84 applied; docs only; P-25)
- 2026-11-23 b291a2f7c none — merge lane/memfn-k1108 e1b36b5cb (kit U6 addendum: parpool.py, parallel cards.py selftest; review r87; cloud test GREEN run 45258851130)
- 2026-11-23 8769b1c09 none — merge lane/pred-rev28 7b61fd62a (fold of 11-22 late + 11-23 rulings, review r86 applied; docs only; P-26)
- 2026-11-23 880bf4c9c none — merge lane/skilled (predicate P-17..P-26 skill/guide edits; docs only)
- 2026-11-23 aa75d837e none — merge lane/grow9fix ([GROWTH-SWEEP] runner: CPU bounds, doubling report, empty occasional tier, -j pool, 96 shards; review r89; cloud test GREEN run 45302540051; growth run reds all known: K155 x13, K158 x2)
- 2026-11-23 6265ab59c none — merge lane/pred-rev28 0dda97065 (fold after zero-open, review r88 applied; docs only; P-28)
- 2026-11-24 d60949598 none — merge lane/memfn-k1108 a39e4f15e + 89f9984d3 (kit R-47 DONE: U6 timing record, job-shape fix, hand-off wake; cloud test GREEN run 45338584207)
- 2026-11-26 ddaddfcf4 minor — merge lane/mgfix ([ARENA-SCOPES] F2+F6: clskit and uprops_produce as scope clients, answer-identical, no abi event; r105 + r106 fixes; memgate instr under ASLR off; make test, mech, alloc, core, memgate GREEN). NOTE: the 11-24/25 landings (K155 15e37b005, DATA-PLAN compact, kit PRs #1/#2, ARENA-SCOPES core) have no ledger lines yet: recount D177's triggers before the next window.
- 2026-11-27 11ca416c7 minor — merge lane/f3fix ([ARENA-SCOPES] F3: K155's three rewrites as STRBUF scope clients, answer-identical, no abi event; r107 fixes; make test, mech, alloc, memgate green; cloud growth 46006280689 leak shards green)
- 2026-11-27 398a92616 minor — merge lane/scope4fix ([ARENA-SCOPES] emit_whole + whole_bytes scope clients, answer-identical, no abi event; memgate MG_ENC/MG_ENG levers; r108 fixes; make test, mech, alloc, memgate green)
- 2026-12-04 332c71e3e major — merge lane/armfix ([CHECKERS] U2c-2..U2e: decline frame, priming + machine facts, reverse RESOLVE, decline readers, product lever; new engine mechanism, dark, default byte-identical; reviews r159-r165; sweep 226, asan 227, make test 240 green, mech 74/75 then green on the fixed row). D177: a new engine mechanism is major; with no green full run recorded since 11-27 the 2-3-major trigger (row 4) is already met: next window, not queued here

2026-12-04 b8bc11baf alloc=green lint=green log=build/alloclint/20261204_b8bc11baf
- 2026-12-04 e716b870a major — landing lane/land1204 (lane/wclassfix stack: [CHECKERS] U2e-2 step 1, K172 + K175 abi 113, rxtfix3/u2e2b1fix test fixes, wclassfix [5b]; + lane/suitefix: S888 re-aimed at acc_same, recursion-identity FILEPIN re-pinned). The last full suite on b8bc11baf was green except S888 and FILEPIN, both fixed here; branch queue verdicts make test 295, mech 291, emit sweep 292 green; cloud test/recid/mech runs on the landing sha pending
- 2026-12-04 f3538fcc4 major — landing lane/land1204b (lane/u2e2b2tri stack: [CHECKERS] U2e-2 step 2 emitter (a) PRIME, a new engine path, dark; r171 fixes; K176 precise fact (dead seeded entries), abi back to 113, no default emitted move; recursion-identity FILEPIN re-pinned to the merge). Local gates and cloud test/recid/mech runs on the landing sha: see land1204b_report.md
- 2026-12-05 e4220e813 major — landing lane/land1205 (lane/u2e2b3cfix stack: [CHECKERS] U2e-2 step 3 (c): S4063 header, (a) pooling fix, the accept value + adist, r172 fixes; abi 113, no default emitted move; recursion-identity FILEPIN re-pinned to the merge). Branch queue verdicts make test 370, mech 371, sweep 372 green; local gates and cloud test/recid/mech runs: see land1205_report.md
- 2026-12-06 1bf91ad43 minor — landing lane/land1206 (lane/tmpfix [tmporphan: temp-root census + bare-tmp rooting across tests/ and scripts/] + lane/slowfix [cloudslow: cloud-slow gestalt line]; tests/scripts/harness only, no src/, no emitted byte, no abi event; the merged tree went red on test-gentimeout (cloud_slow.test unrooted) and was fixed in 1bf91ad43). Gates: strict, test-plan-lint, watchdog.test, cloud_slow.test, test-gentimeout 24/0 green; make test queued as land1206-test. D177: this landing fires no row by itself; row 4 stays met from the earlier majors with no green full run since
- 2026-12-05 250287db0 major — landing lane/land1205b ([CHECKERS] U2e-2 steps 4+5: (b) RESOLVE + (d) EDGE, r173/r174 fixes; lever-only, abi 113, no default emitted move). Line added late (session 151).
- 2026-12-05 e5133ca53 major — landing lane/land1205c ([CHECKERS] U2e-2 step 6: (f) product-unemitted deleted, (i) deletion plants, (j) accept-uniform pin, r175 fixes; abi 113, default byte-identical). Line added late (session 151).
- 2026-12-06 943363c13 minor — merge lane/gitfree3 (checks needing git no longer fail or pass over nothing in plant trees; tests/scripts only; make test 472 green). Line added late.
- 2026-12-06 b5d43956f none — merge lane/docsland (design_move tool, findall_iterator/ moved, D205 docs-subdir pre-commit check; docs/scripts only). Line added late.
- 2026-12-06 37f47e4aa minor — merge lane/k177tri3 (K177: under auto an over-size-cap DFA declines to the VM, limits §8.4 rung 4b; no abi event) + a6a104bbd pins regen. Line added late.
- 2026-12-06 23b104038 minor — merge lane/k179fix3 (K179: under auto the NFA state cap declines to the VM; no abi event; make test/mech green, CI green). Line added late.
- 2026-12-06 d5bf65ea0 major — merge lane/k178fix4 (K178: reachable never-match proof, never-matching artifacts move to the empty engine, abi 113 -> 114) + 168ac86f2 (pins regenerated on the merge tip, recursion-identity FILEPIN re-pinned; ABASEPIN 354daf172 held pending cloud recidentity k178land-d5bf65e). D177: the last full suite was b8bc11baf (12-04); majors since: e716b870a, f3538fcc4, e4220e813, 250287db0, e5133ca53, d5bf65ea0 = row 4 FIRED (2-3 majors). A full suite is DUE.
- 2026-12-06 01d5cdaa1 minor — merge lane/shardfix (cloud shard tables for axes/san/mech regenerated by cloud-reweight: 186 rows had been in no shard since ~12-02, 183 of them mech plants S3781..S4411; word_of maps --window-search-width to its selectable bare word; tests/ci only). Cloud FULL SUITE dispatched on 01d5cdaa1 (6 kinds, suite-01d5cda; owner full-suite-now 'go').
- 2026-12-07 34a4e4412 minor — merge u2fd27 ([CHECKERS] U2f: tests/checkers_d27 as make test section test-checkers-d27; tests/docs only, no src) + recidk177 (ABASEPIN -> d5bf65ea0; [linkage] normalises only the declined-size digits; cloud recidentity recidk177 GREEN on 0b5afdbe5). Suite 01d5cdaa1 so far: test GREEN; ubsan/asan RED (two test-infra defects, fix on lane/nodumpsan, cloud re-run nodumpsan2 owed); recidentity RED (fixed by recidk177); axes RED (K177/K179 size rows undeclared under --engine=dfa, lane axesdoc); mech owed.
- 2026-12-07 d251d5ae1 minor — merge lane/nodumpsan (sanitizer builds: nodump.h steps aside under PCREC_SANITIZED; gen-timeout section 6 GENRUNTIMEOUT_SAN; tests/Makefile only; cloud ubsan + asan GREEN on de6f7fe8c). Suite 01d5cdaa1 final kinds: test GREEN, mech GREEN (incl. the 183 re-sharded plants), ubsan/asan/recidentity RED all from test-infra defects now fixed and cloud-GREEN on their fix commits; axes RED = the undeclared K177 size refusals, fix lane/axesdoc, cloud axes on 0232d420b owed.
- 2026-12-07 04e51eef8 minor — merge lane/axesdoc (axes REFUSAL_PATTERN declares the emitted-size refusal under forced --engine=dfa; tests only; cloud axes GREEN on 0232d420b).
Runs: 2026-12-06/07 cloud full suite on 01d5cdaa1 (owner full-suite-now 'go'): test GREEN, mech GREEN; ubsan, asan, recidentity, axes RED, every red a TEST-INFRASTRUCTURE defect (nodump.h vs sanitizer deaths, e395fadd3; gen-timeout section 6 SAN budget, 85fee5311; recid [linkage] reading the declined-size figure + ABASEPIN re-pin after K177/K178; K177's size rows undeclared in the axes refusal table), each fixed and its kind re-run GREEN on the fix commit (nodumpsan2 ubsan+asan de6f7fe8c, recidk177 0b5afdbe5, axesdoc 0232d420b); all four fixes on main 04e51eef8. No compiler defect. D177 row 4: DISCHARGED by this run (counts restart from 04e51eef8).
- 2026-12-07 fe8f27d03 minor — merge lane/landfix (+landproof): [CHECKERS] LANDING-DELETE-OR-PROVE closed (B); one src condition (start_landing_assert_unseeded reads the seed primitives; internal-error path only, default byte-identical per r188's 315 pairs); S4412 new, S4302 re-described; census row deleted; branch make test GREEN.
- 2026-12-07 df191d3f8 minor — merge lane/pinfix (+pinproof): r188 F7 closed; one new seed primitive and the pinned assert reading it (internal-error path only; r189 360 compiles byte-identical); S4413 new, S4255/S223 re-aimed; census rows; branch make test GREEN.
- 2026-12-08 72395d6e0 minor — merge lane/u3s1: [CHECKERS] U3 step 1, four answer-free remodels (byte-identical default + lever, emit_sweep 0 movers full corpus) + r195 fixes; new sabotages S4414-S4422; src: dfa accessors, per-attempt product record, node-keyed nfa_chk
- 2026-12-08 8f659ee4b minor — merge lane/u3s2: [CHECKERS] U3 step 2 (D206), public deny -fno-long-lookaround-dfa bit 58, row 2 yields_to -fprefilter, --list-axes row 2, S4423/S4424, S3953 retired; emit_sweep 0 movers; spec tuning 2.57/2.32/2.5, registry 6/7
- 2026-12-08 6a59f8296 axes — cloud make test-axes on U3 step 2's merge GREEN (run 48116523846)
- 2026-12-08 820df1b05 minor — merge lane/u3s3: [CHECKERS] U3 steps 3+3c under the lever (size policy declines, public raise-only dial --max-lookaround-dfa-cells, island one string) + r197 fixes incl. library raise-only enforcement for all max_* members (caller-visible); default byte-identical
- 2026-12-09 e49e31d23 minor — merge lane/u3debt: [U3-CHECKDEBT] 7 check-debt items (DFACT_TAGGED declared guard, S1140 retired, S3998 re-aimed, VARIANT_PINS + composition floors re-pinned, TT-9 run_*.py audit, match_api 6.3.3 K177 row) + r198 fixes (S1047/S1048 re-anchored, whole-cell pins); src/ir/dfa.c comment only; make test + mech GREEN on branch tip
- 2026-12-09 b6f5bf43c minor — merge lane/k182fix (K182: a scan restart dropped an in-flight match on seeded DFA machines, a default wrong answer on 19 corpus patterns; `pf_emit_ofs_land` re-seeds only where the skip moved; program-only, abi 114 unchanged per D207, (B) re-pinned; review r200 + fixes k182f2; make test GREEN, mech S4443/S4444 GREEN on lane tip 855a0ae22); D177: rows 4/5 already FIRED before this landing (many majors/minors since the last green full suite), this one adds a minor; no new row fires
- 2026-12-10 d08620c56 major — merge lane/u3bc (U3 step 3d-C, abi 114 -> 115, an abi event: the one twin rule, intra-artifact calls go to static twins with exported forwarders); r204 fixes, u3bctri re-pins, mech shard table reweighted (CHECK-5), recursion-identity FILEPIN re-pinned to the merge (LANDING-3); make test + mech rows GREEN on lane tip 01c77649a; cloud test/recidentity/mech dispatched on the landing tip (land1210a); D177 row 3 FIRES (abi event)
- 2026-12-10 5eec0ed43 minor — merge lane/u3ba: [CHECKERS] U3 step 3d-A under the lever (one priming walk per direction, three shapes), r205 fixes, checkers.md REVISION 12.2, K185 filed; default output byte-identical, abi 115 unchanged; pins regenerated (regen_pins lost=0), mech shards reweighted, recursion-identity FILEPIN re-pinned to the merge; make test GREEN on lane tip 8a3673b11; cloud test/recidentity/mechrows dispatched on 1261c2080 (land1210b); no new D177 row fires
- 2026-12-11 a2b7160e1 minor — merge lane/k185 (K185: the seeded scan-edge entry dropped its fall-through `&& !is_dead` conjunct, so gcc -O2/-O3 -Werror refused 15 lever artifacts on -Warray-bounds; fix moves emitted bytes on the scan-edge entry of 26 artifacts, program-only: abi 115 unchanged per D207, no interface or scaffolding bytes, so a fix by D177's rule, not an abi event; review r218 fixes in; S227 re-anchored and CAUGHT on the final tree; new check tests/codegen/run_opt_werror.sh in make test-codegen)
- 2026-12-11 35e9ff4c0 major — merge origin/lane/memfn-winsplit ([KIT-WINSPLIT], kit PR #3: window.c split into one file per table and its search functions; a refactor of a shared kit mechanism, so major by D177; answer-identical, Linux arms L1-L11 green, zero movers per commit, kit code review r206)
- 2026-12-11 08daa255c none — merge origin/lane/memfn-r51 (kit ledger branch: memfn/docs journal, responses, ideas, wake only; no code)
- 2026-12-11 88125ae57 minor — merge lane/p1inc ([MF-INC-LEVEL], NEON V's P1: kit include lines follow the target LEVEL, not a placed region; a pcrec site fix in src/gen/memfn_targets.c; zero emitted-byte movers (identity sweep 200-p1inc-identity 0 movers, 5 targets; r220 re-confirmed); review r220 READY)
- 2026-12-11 dfb419666 minor — merge lane/arfresh (build-system fix: a fresh library archive so stale members cannot linger in build/libpcrec.a; Makefile + examples/makefile/Makefile; no emitted bytes)

2026-12-10 e9f41bd50 alloc=green lint=green log=build/alloclint/20261210_e9f41bd50
- RUN 2026-12-10 e9f41bd50 / 5c286f04c / 5b19f333f CLOUD suite (suite-e9f41bd) + local alloc/lint: test, axes, ubsan, asan, recidentity GREEN on e9f41bd50; alloc + lint GREEN; mech RED on 4 rows, all test-row drift, no product defect: S3909/S3904 (count/read-window margins after U3 step 1; re-aimed, lane s3904fix, cloud rows GREEN on 850694ae4), S512/S3934 (reach lines anchored on text 3d-A/s44tri changed; lane unreachtri, cloud rows GREEN on 5b19f333f). Covers U3 3d-C (abi 115), 3d-A, K182. Owner ruling full-suite-3dc.

2026-12-11 09c993a41 alloc=green lint=green log=build/alloclint/20261211_09c993a41

2026-12-13 7d9698527 alloc=green lint=green log=build/alloclint/20261213_7d9698527
- RUN 2026-12-13 7d9698527 / ef781ca14 CLOUD suite (suite-7d96985) + local alloc/lint: test, axes, ubsan, asan, recidentity GREEN on 7d9698527; alloc + lint GREEN; mech RED on 2 rows, no product defect: S3582 (its control was satisfied by a different failure, the layers_c population pin added by countpins; control now requires each floor's own message, lane s3582tri, cloud rows S3582+S3583 GREEN on ef781ca14), S3061 (known kit row: planted recorder spins to its cap and reports no count; on the kit's next-session list). Covers the kit window split, NEON V N0-N4 (abi 116), K185, P1, D209, restart corpus. Owner request: "Run the full suite cloud portion and save the local portion for when the box is free later".
- 2026-12-13 7f3f7f591 minor — merge lane/fixu1fix ([ENG-TDFA] stage 1 U1: RF-2, the captures verdict recorded at its row, and K188's refusal text; C streams 0 movers, only --emit-ir refusal text moves (sweeps 100-main-fixu1-k188, 100-main-fixu1fix-sweep); make test green but test-doc-lint (inherited census table, fixed by merging main); review r231)
- 2026-12-15 0fc9a6b73 minor — merge lane/tdfau2fix ([ENG-TDFA] U2 = RF-3: one DFA success writer + r233 fixes; byte-identical C on every stream and arm; new sabotage row S4538; cloud test + 11 bound rows GREEN at 184186f85). No D177 trigger (no default move, no abi).
- 2026-12-15 999d834f0 none — merge lane/armfloor (tests/axes/run_arm_floors.sh: emit_sweep --arms start DIFFER floors now run by make test-axes and cloud axes shard 1; review r234; cloud axes GREEN at d60d583e4, shard 1 85 min, the slowest of 20: weigh at the next axes re-weight).
- 2026-12-16 9d3f6fb0b minor — merge lane/u3land ([ENG-TDFA] U3: the group_offsets fact, dark; r240 fixes + u3tri wide-class arm; no emitted byte moved on any stream; make test on the merge green (100-main-u3land-test); cloud test + 11 mech rows green at aff17f544)
- 2026-12-16 5a55e750e minor — merge lane/flagland ([FLAG-DEMOTE]: 20 deny flags demoted to test-only levers, alias dropped, 21 macros, 26 free bits, abi 116 kept per D195 add. 1; r245 fixes; default bytes identical (186-pattern spot check on the merge, earlier sweeps 40/42 + 2 tooling); cloud test green on the merge 49813817514; asan/ubsan/axes/mechrows green on 06cba374e/24b826e08; mech + axes on the merge owed)
- 2026-12-16 746bb172c minor — merge lane/esfloor (kit K187 + S3061, PR #6 via lane/kitland 239072e93; emit_sweep composition floors 39/90 -> 40/94, cause 9d3f6fb0b deliver_zerocall fixture; emit_sweep.py.test 38/0); cloud test + S3061 row green at 239072e93; b7ecccc9b merge kit R-56 (text only)
- 2026-12-20 f4fa224e6 minor — merge lane/lc0land (kit R-55 LC-0 via lane/memfn-lc0 9a57d395d: presence accessors + fn_define decide/render split, byte-identical on 5 arms (Mac), r255; Linux: 312 mech 11/11 DETECTED, 314 make test GREEN, 315 G2 plants S3064/S3111 RED as expected). No abi event. NOTE: the 12-18/12-19 [FLIP-LOSSES] 2a-2d landings are not yet in this ledger; recount owed (admin).
- 2026-12-20 e19f46310 minor — merge lane/lc1aland (kit R-55 LC-1a @ c08ceec40: widened presence entry, `ctx_exact`, MF_SITE_ABI 30->31 = kit seam event, no pcrec abi/byte move; r256; Linux: 316 mech S4660-S4665 6/6, 317 make test GREEN, 318 whole-matrix REACH_ONLY rows=1766 unreached=0). r256 F7/F12 applied to flipcand_arch.md S24 addendum.
- 2026-12-20 73ce50519 minor — merge lane/lc1bland (kit R-55 LC-1b via origin/lane/memfn-lc0 87794f68d: the `pc` landmark-context table, public `--memfn=no-pres-ctx` deny row, G2 pctx family; r257; MF_SITE_ABI stays 31, no pcrec byte move). Linux: pctx FLOORS re-pinned (752 held), d27frame 8,566,050 green, arm pins 407/0, axes no-pres-ctx ASSERT_ZERO 8/8; test-memfn-g2 RED on rows (b) pc/PC1 never chosen (kit-side, unfixed here); sabotage matrix + make test queued.

Recount 2026-12-21 (lane adm1221): every first-parent merge since the last RUN line (2026-12-13 7d9698527) that changed src/ cli/ lib/ memfn/src/ tests/ scripts/ is now listed; the lines below were missing and are added late. Docs-only merges are not listed one by one (a5b6b43c3 and b096a5b8d touch memfn/ docs only: none). 95df174e3 is the main merge carrying 73ce50519 (listed above); b65777da2 is 7f3f7f591's own sync from main.

- 2026-12-15 7e62eefe3 minor — merge lane/sumfix (summary tier: scripts/summary_lint.py + fixtures, gestalt; check tooling, no compiler source; r236)
- 2026-12-15 81ef08c3e minor — merge lane/ci999 (run_arm_floors.sh registered in tests/lib/san_excluded.txt)
- 2026-12-15 a244b66ae minor — merge lane/u3floor (four emit_sweep arm DIFFER floors re-pinned after the lookaround flip)
- 2026-12-18 1e10883ba minor — merge lane/citri5 (S1047/S1048 re-anchored on the 40/94 vm-arm pins)
- 2026-12-18 052ba7550 minor — merge lane/trsite (emit_sweep TRACE_SITES drops the retired 'ofs-need')
- 2026-12-18 d8f9ea6b9 major — merge lane/fliprefx: [FLIP-LOSSES] units 2a (RM-5, the pure-stay primitive dfa_edge_stays) and 2b (req_pres_byte + pcrec_memfn_pres_kind), r246; refactors of shared mechanisms, byte-identical (0 movers); make test + 11 mech rows GREEN
- 2026-12-18 42f38f2f2 major — merge lane/flipref2x: [FLIP-LOSSES] unit 2c (RM-1, the shared seed iterator in src/ir/dfa.c), r247; refactor of a shared mechanism, byte-identical; make test + mech S4620-S4622 GREEN
- 2026-12-19 dfe1e19e5 major — merge lane/flipref3x: [FLIP-LOSSES] unit 2d (RM-7, desc.c owns the piece description's per-kind rule, req.c reads it), r250, K191 filed; refactor of a shared mechanism, byte-identical
- 2026-12-21 c447dc008 minor — merge lane/lmspine: K148 + K150, the lookbehind walk's facts and widths built once per element (src/gen/lmwalk.c), r269; emitted C byte-identical over the corpus; cloud make test + 5 mech rows GREEN
- 2026-12-22 e6b866f10 major — merge lane/u4merge ([FLIP-LOSSES] unit 4, the lookbehind filter: facts lookbehind_descs + landmark_ctx, the pre-check states each presence entry's landmark context; abi 116 -> 117; r258 fixed; landing re-pins of (A)/(B) to faca4d8bb; cloud test + recidentity on the branch). Timing verdict (re-run 2026-12-22): V2, its only scalar losses the accepted `(?<=é)x` utf8 one (D212 add. 6); `lookflip/reach-dense` is steadily about 4 % slower on dense text, inside the 4.4 % limit. D177: an abi event; the full suite runs in the cloud on the landing commit (owner 2026-12-21 "full suite: yes. in the cloud").
- 2026-12-22 01ced3599 minor — merge lane/k192fix2 (K192: a re-entry's byte gate keeps its last hit, so one search reads the text once per gated byte; K101 confirmed fixed), r273 fixed; emitted bytes move only at artifacts with a kept gate, abi 117 unchanged (D207); landing re-pins of (A)/(B) to 01ced3599; cloud test + recidentity on the branch (landk192)
- 2026-12-22 fc26015de minor — merge lane/earlyrefuse2 (K151, K154, K194: a pattern whose artifact cannot fit is refused before the work, call-graph reach walked on demand, smaller Ast nodes), r274 fixed; no emitted byte moves (emit_sweep against the K192 landing: 0 movers over 8,140 patterns, only the refusal figure of 5), abi 117, (A)/(B) stay at 01ced3599; cloud test + recidentity on the branch (landearly)
- 2026-12-22 71e5379cc major — merge lane/lookrmfix ([LOOK-LOCATE] unit RM: the necessary run is chosen where the machine is known; one first-row walker with a fallback policy, a refactor of a shared mechanism), r281 fixed; no emitted byte moves (emit_sweep against the two landings before it: 0 movers), abi 117, (A)/(B) stay at 01ced3599; cloud test + recidentity on the branch (landrm)
- RUN 2026-12-22 c4a8b0d5d CLOUD suite (suite-c4a8b0d): test, axes, ubsan, asan, mech (92 jobs), recidentity ALL GREEN. Local alloc + lint GREEN on main c49c9b93b (2026-12-22). The three landings after that commit (01ced3599, fc26015de, RM) each had cloud make test + recidentity on their own code; the next count starts at them.
- 2026-12-22 78ca1dec1 minor — merge lane/quadwalkfix ([COVER-WALK-QUAD], [KSET-QUAD]: the cover walk on one-byte loops and the byte-width walk expand each state once; pcrec_scc shared; review r282 fixed; rows S4821-S4826), compile time only, no emitted byte, refusal text or facts line moves

Count base (r267 CHECKS-8): the 2026-12-13 RUN line records mech RED on 2 rows and D177 says a red run resets nothing; this does not change the trigger conclusion below.

Trigger state (D177), recounted 2026-12-21 from the 2026-12-13 RUN line: majors 4 (0ee804f35, d8f9ea6b9, 42f38f2f2, dfe1e19e5), minors 13 (7f3f7f591, 0fc9a6b73, 9d3f6fb0b, 5a55e750e, 746bb172c, f4fa224e6, e19f46310, 73ce50519 and the five check-only merges above). FIRED: row 3 (a major refactor), row 4 (2-3 majors), row 5 (4-6 minors): a full suite is due at the next window. A cloud run of about 2026-12-14 on the lookaround flip (docs/summary/FRESH.md: green except 8 stale mech rows and S3061) has no RUN line here, so it is not counted as a reset; counted from it instead, the three refactors alone still fire rows 3 and 4.
- 2026-12-22 a1da48f83 minor — merge lane/altboundfix (K197, K198: the alternation merge builds each branch once and charges its passes, so a huge alternation compiles or stops in bounded work), r283 and its fixes; no emitted byte moves; cloud test + recidentity on 034e2d718, sweeps 0 movers, mech green but S1881, whose plant could no longer reach an answer: re-aimed 7efebc3f6, DETECTED
- 2026-12-22 0180b09c3 none — merge lane/toolrows (tools and checks only: cloudrun clean-up, sweep options, temp prune, gather), r285 and its fixes; no file under src, cli, lib or memfn; its queue jobs and script tests green, test-rxtsource green on the merge
- 2026-12-22 8e45b0814 minor — merge lane/landcpset (lanes cpset, cpset2; K160: the code point set builders add and unite interval lists in linear work), its review's fixes included; no emitted byte moves; cloud test and recidentity GREEN on 7a3297e87, whose src, cli, lib, memfn and tests are main's; build, strict and doc checks green on the merge
- 2026-12-22 merge lane/growthtri none — 24 rows of tests/growth/plus_edges.tsv name the VM limits (K179), growth shard table regenerated; no file under src, cli, lib or memfn; its 288 cells pass, --pairs and --shard-check green on the merge
- 2026-12-22 direct commit none — tests/growth/run_growth.py library mode runs ASan with intercept_strstr=0; no product file; the red cell passes on main and ledgerfix
- 2026-12-22 merge lane/landposmass 12bd50e18 — posmass2 (r-round fixes, K193) and subsetwide (the subset build on large classes), no abi event; cloud test 51158485645 and recidentity 51158482826 GREEN on d8c05a69e, both mech batches GREEN; K200 stays open
- 2026-12-22 merge lane/landstack2 fc0de80a5 minor — ledgerfix (K196, K208), bool7afix + bool7bfix (U7a, U7b: `&` and `~` parsed under `bool-ops`, not compiled), eqclassfix (K203), K214 (emitted bytes move only for atomic or possessive exact counts), smallfix (K205, r301), no abi event; cloud test 51186212287, recidentity 51186354662, mechrows 51186492650 GREEN on 8f6b40cfb, growth 51179576099 GREEN on e2b9da319
- 2026-12-22 merge lane/landloop 88b10c6cd minor — loopctx + loopctx2 (the DFA closure reads the open-loop stack top; K204 stays open for the walk itself), no abi event, no emitted byte moves; cloud test 51195522379, recidentity 51195683776, growth 51195837998 GREEN on 21426d7a2, box mech batch GREEN, 1,400 generated loops x six arms 0 moved
- 2026-12-23 merge lane/watchfix 6ab45aeac none — scripts/queuewatch only (a quiet poll is one process walk); its six test files green
- 2026-12-23 merge lane/landstack4 e073a6538 minor — possquadfix (K161, K165, K206, K210), classfold (K211, K212), unrollfit (K207, K214), defchain + defchainfix (K213, K217, K218), bool7cfix + bool7cmemo (U7c's machines), undefcrash (K221), toolfix1, stackfix (r302 to r304), no abi event; default bytes move only where K207/K214 say so; cloud test 51303624007, recidentity 51303622599, growth 51303623343 and mechrows 51303767994 GREEN on 7e3ecda9b, asan 51308287062 GREEN on 8d5029b20 (test limits only since), mechrows of 58 more rows GREEN on c182c2e05
- 2026-12-23 merge lane/revend d0b1b0211 minor — K224: a crash in generated code under default options (a counted run that ends dead), two older corpus patterns move, no abi event; cloud recidentity 51337377950, growth 51337497753, mechrows 51337740510 GREEN on 4c642fe73; test 51337251785 and asan 51337620049 there red on one thing only, the pinned block counts of run_expansion_diff.sh, re-read and green here (90ae00f44); S5151 to S5153 detected on 86b9e669b
- 2026-12-23 merge lane/keepbyte3 b3a7800cf minor — KEEP (D221, add. 1): the kit keeps and tests the one needed byte the search does not imply; 29 byte and 51 utf8 patterns move as designed, no abi event; cloud test 51355345148, recidentity 51355339916, growth 51355337382 GREEN on f2f8cbf17; axes 51355340796 there 18 of 20 shards green, the two red only on tests/size/small_counts.rxt (K207's file, same red on main), allowed as documented in c1e045327 and re-run here for both arms; the whole axes run repeats as 51372566971
- 2026-12-23 merge lane/landstack6 28c9a6624 minor — slowwalks + slowfix (K215, K216, K220: slow compiles), bool7d + bool7dfix (U7d: `&` and `&~` compile and run when module `bool-ops` is named; provisional), vmreachfix (K219 for chains), oldcrash + oldcrashfix (K99, K180, K184, K227), no abi event; cloud test 51384519558, recidentity 51384515402, growth 51384514742, asan 51384514085, axes 51384517748 and four mechrows runs (87 rows) GREEN on 470873235; main differed from it in three documents only
- 2026-12-23 merge lane/armbase c45a35f5a minor — K225 (tests only): a sabotage arm counts as red only where the clean tree passes it; of the 96 rows that name `codegen` 83 are truly caught, the other 13 re-aimed; cloud test 51455632688 and mechrows 51455772940 (22 rows) GREEN on b718133b3; main differed from it in documents only; build, strict, population and anchors green here
- 2026-12-23 merge lane/landstack7 ac26c9637 minor — bool7e (the `A & B` pages, with r316's fixes), anafix2 (K230, K231: pcrec-analyze crashes) and K232 (a null pointer handed to a library call in emit_vm.c), the axes run's reader of `--engine=vm`'s refusals; 0 movers in 8,337 patterns, no abi event; cloud test 51443934564, recidentity 51443934601, asan 51443936243, ubsan 51443936470, mechrows 51443936259, growth 51443936802 GREEN on 11989be4e; axes 51455711806 GREEN on e4986f13f; main differed from it in documents and the generated shard table only; build, strict, test-bool-ops, population and the doc lints green here
- 2026-12-23 merge lane/k50harvest ec250e48a minor — tests only: the hot-loop encoding check compares the whole corpus by rule, S5221 to S5230 and S5269 to S5276, the battery's differential takes the whole corpus; cloud test 51478505121 and mechrows 51478595033 (18 rows) GREEN on d908d9708; main (landstack7) merged in after that, and on the result build, strict, population, anchors, run_encoding_checks.sh (13 of 13) and the doc lints are green
- 2026-12-23 merge lane/oom2 4bad5042d minor — K226, K228: a compile that runs out of memory always says so, inside a compound part too, and an arena that belongs to no compile no longer ends the caller's process; no abi event; cloud test 51488678660 and ubsan 51488561659 GREEN on 8a7913240 (main merged in), asan 51470308973, mechrows 51470600045 and recidentity GREEN on a32d8ad15; main differed since in tests and documents only; build, strict, population and anchors green here
- 2026-12-23 merge lane/scratchprune c76d9ab68 minor — scripts only (D226): `scripts/scratchprune` and `saferemove.py`, the age rule of `tmpdir.sh` and `wtprune --dir` on the same remover; cloud test 51496217488 GREEN on be6dc852d; main differed since in documents, tests and oom2; on the result build, strict, population, the doc lints, `test-remover` (169 planted faults, 169 caught) and `wtprune.test` (85) green here
- 2026-12-23 merge lane/lbcount 7d2ff0cad minor — K143 closed, K168 a stated divergence (U26), the pattern error channel's offsets pinned; no abi event; cloud test, ubsan (51497119690) and asan (51497031492) GREEN on 0223b2203; main differed since in documents and scripts; on the result build, strict, population, anchors and four doc lints rc 0
- 2026-12-24 merge lane/stampabi 9cdf469d0 minor — K209, K233, K36: three small faults in the emitted text (abi 118, FILEPIN 64ea312d0); cloud test 51506727057, ubsan 51506727626, asan 51506727522 and recidentity 51506726806 GREEN on 505e1b273; main differed since in documents and scripts; on the result build, strict, cloud population and doc lints rc 0.
- 2026-12-24 merge lane/notknown beb63c2e6 minor — K234: a data file that cannot be read is no longer taken for "not known"; no abi event; cloud test 51507406980, ubsan 51507409292, asan 51507405495 and mechrows 51507408016 GREEN on 73e8c0439; main differed since in documents and scripts; on the result build, strict, cloud population and doc lints rc 0.
- 2026-12-24 merge lane/train1 bbddcdc4e minor — four branches in one landing: utfmemchr (K237, searches like `$|a` in UTF-8), compmatch (K243, a wrong match-here answer), charstart (K242, K245, starts inside a character), slowlist (K223, slow compiles); abi 118 unchanged (D207), FILEPIN e7deee956; cloud test 51528681725, ubsan 51528779070, asan 51528880811, recidentity 51528977229 and mechrows 51529177040 (27 rows) GREEN on 6cbedcd2e, axes 51529076274 still running at the landing; main differed since in documents and review rules; on the result build, strict, cloud population, anchors and doc lints rc 0.
- 2026-12-24 merge lane/smallchecks e11567212 minor — checks only: K241 (the pre-commit hook runs every check that exists; D205 addendum 1), emit_sweep ends by name on a corpus file it cannot list, r340; abi unchanged; cloud test 51546211158 and mechrows 51546211146 (4 rows) GREEN on b92b93633; since then the script's merge rule (r340 F1) with its two test cases, and documents; on the result strict, cloud population, hook tests and doc lints rc 0.
- 2026-12-24 cloud axes 51529076274 on 6cbedcd2e (lane/train1, landed as bbddcdc4e): GREEN; part 14 passed on a re-run after its first runner was lost.
- 2026-12-24 merge lane/readfix 9c32aed71 minor — three lanes in one landing (inputfix, analyzemem, readfix): K246, K247, K239, K240 (input files and pins), K250 (the analysis tool out of memory), K251 to K254, K256 (a broken pinned file, include names, failed writes, control bytes in messages, a real path that cannot be learned); r338, r342; abi 118 unchanged; cloud test 51567671388, ubsan 51571103298, asan 51571103442 and mechrows 51567671920 GREEN on 2e19c75de, mechrows 51564333307 (20 rows) GREEN on 918e989b4; on the result strict, cloud population, anchors and doc lints rc 0.
- 2026-12-24 merge lane/borrowtree 98912ceb5 minor — scripts/borrowtree (D230), scripts and docs only; test-remover, population and doc lints green on the branch.
- 2026-12-24 merge lane/lazystar a159b23cc minor — K258 (WRONG ANSWER, a cut lazy loop with a minimum of 8 or more matched too little) with landing train train2: K244 (a compile refused for its size returns a smaller form), K248 (padding of code blocks, abi 119), K255 (library paths), K257 (corpus readers); r345, r347, r349, r350 F2; cloud test 51630415563 and ubsan 51630617917 GREEN on cec4fc83c, recidentity 51633188457 on a32c4f129, asan 51620763523 and 21 mechrows on f1410ddfc, axes 51608110306 on 3d11eb8f3, S5399 on 41766bf7e; since then main merged (scripts and docs); strict, population, remover and doc lints green on the result.
- 2026-12-25 merge lane/capu4a 9aacaa7c4 major — [ENG-TDFA] U4a: the analyses table's recorded-answer column (register row 54) and `cand_finish_of` takes its asker (refactors of shared mechanisms), the success-writer census, r359 fixes; no emitted string changed, sweeps 300/301 0 movers, no abi event; cloud test/u4a2 and mechrows u4a2a, u4a2b GREEN; make test on the merge queued by the landing lane.
- 2026-12-25 merge lane/capu4b c93b8c815 minor — [ENG-TDFA] U4b: `--emit-facts` lists one target of a `.rxt` file (`--target`), sabotage S5431, r361 fixes; no emitted string changed, no abi event; cloud test and mechrows S5431 GREEN on e1aacbfd3 (since then tests and documents); on the result build, strict, facts checks, S5431, cloud population and doc lints rc 0; make test on the merge queued by the landing lane.
- 2026-12-25 merge lane/mechtrust a0a30824f none — planted-bug judging: a stopped runner is unmeasured (K259), [SABCOMPILE] beside [SABANCHOR], r362's repairs; tests, scripts and docs only, no src/ change.
- 2026-12-25 merge lane/needbyte 764a4a337 major — K249 (a search keeps its test for the needed byte unless its own search proves it: the landmark walk and the character walk) and D232 (the Unicode word search starts at the word its pre-check found); selection and emitted code of those two scans move, abi 119 -> 120; r344, r348, r357; cloud test, asan, ubsan and recidentity GREEN on 49fef799a, its mech reds are main's own or repaired by K259; make test on the merge queued by the landing lane.
- 2026-12-25 merge lane/capu4c 57a6a9386 major — [ENG-TDFA] U4c: a full DFA artifact reports groups at fixed places (`--engine=dfa`, `&`, the UCP boundary), a new capability, r364 fixed (S5436-S5446); no artifact that compiled before changed, no abi event; on the merge build, strict, the two new checks and S5436-S5446's compile pass green; make test and the `--engine=dfa` axis queued by the landing lane. D177: majors since the 2026-12-22 green run (71e5379cc, U4a, this) reach row 4; a full suite is due.
- 2026-12-25 merge lane/pairfix 977bde9b2 major — PAIR (D221 addenda 2 to 6): what to search for is priced in processor cycles and a hit's text is tested first; selection and emitted search code move (32 byte, 24 utf8 and 5 forced-VM corpus patterns), no abi event (D207); r313, r360; cloud test, asan, ubsan and recidentity GREEN on the branch, mech reds explained, timing job 297 GO; make test on the stack queued by lane landstack8.
- 2026-12-25 merge lane/ceiling 8dd599d6e minor — K236: `subject_ceiling` counts the work no byte pays for, so a figure over 1 is a promise; the figure falls on corpus patterns and rises on none, no abi event (D207); r350, r358, r363; S5434 and S5435 DETECTED; make test on the stack queued by lane landstack8.
- 2026-12-25 merge lane/onecause 7c42a70c3 minor — K235: a failed compile carries one cause (`PcrecCause`), and only a compound part that declines falls back to the plain form; no emitted byte or message moved on the corpus, nor on every corpus pattern made a branch of a compound; r343; make test on the stack queued by lane landstack9.
- 2026-12-25 merge lane/slowuni e053021b4 minor — K158 fixed, K164 narrowed, K162 and K166 closed: the finished VM body is read once, a cycle's widths are evaluated only where a value they read fell; no emitted byte moved; r351; make test, asan, ubsan and growth on the stack sent by lane landstack9.

2026-12-25 e70a75292 alloc=green lint=green log=build/alloclint/20261225_e70a75292
- 2026-12-25 merge lane/rangemem a24a70d8b minor — K260 narrowed: equal wide classes are lowered once (memory before a refusal); no emitted byte, answer or refusal text moves; S5450-S5452, S5467; r369.
- 2026-12-25 merge lane/backfloor 8c161802a minor — U-F (D208 add. 10): a DFA search's backward pass stops where the handoff started the forward scan; 166 byte and 224 utf8 corpus patterns move, no answer, no abi event; S5453-S5457; r371.
- 2026-12-25 merge lane/k261 5b409a781 minor — K261: end-pinned patterns refused with an internal error compile; no other artifact moves, no abi event; S5458-S5460, S5468; r372.
- 2026-12-25 merge lane/capu4d2 64656103f none — [ENG-TDFA] U4d-ii groundwork: no emitted byte moved; S5471; r373.
- 2026-12-25 merge lanes corpwalk 54e2ef2b0 and shownpat 6c25996a2 none — tests only (captures check reads through the shared corpus walk, S5470; tests/shown); r374.
- 2026-12-25 merge lane/caretrm 6be4e03cf minor — K263: `(?:c^)?+` and its class compile (51 test patterns newly accepted, no existing artifact moves); [ENG-ABS-CARET] RM-1, RM-3 (no corpus or realistic pattern moves); S5472-S5481; r376, r380.
- 2026-12-25 merge lane/caretua2fix 3bcde8de5 none — [ENG-ABS-CARET] U-A2: a second run answers a one-pass run that does not fit, behind `--harness=first-run-over`; 0 bytes move; S5490-S5504; r382.
- 2026-12-26 merge lane/landua1 b78705ebc none — [ENG-ABS-CARET] U-A1: the scan-choice table reads one record and says ahead which row a pattern will take; 0 bytes move; S5520-S5531; r383.
- 2026-12-26 merge lane/landua3 3f3d90178 none — [ENG-ABS-CARET] U-A3: the one-pass `^` search behind `--harness=one-pass-caret`, off; 0 bytes move with the lever off; S5535-S5562; r385, r386.
- 2026-12-26 merge lane/landk262 37b0b6ec8 minor — K262: a VM search that would return a give-up first asks whether a needed byte or run is absent; VM artifacts that can give up gain a cold function (185 to 590 bytes); S5505-S5514, S888 re-aimed; r377, r379, r381, r384. FULL mech, axes, asan, ubsan, 110,000-pattern sweep GREEN on its branch.
- 2026-12-26 merge lane/shown2 c59ce6bc3 minor — tests only: tests/shown/anchored_starts.rxt, 39 blocks.
- 2026-12-26 merge lane/capu4d3fix 7c6420a52 minor — [ENG-TDFA] U4d-iii: a captures VM may take the DFA search first, behind `--harness=vm-free-search`, off; abi 121 (stamp `RX_VM_SEARCH`); S5600-S5622 less S5603; r388. Suite on its branch: test, axes, asan, ubsan, recidentity, growth GREEN; full mech red only on S668, S689 (K229).
- 2026-12-26 merge lane/joinp1fix b53277504 none — [CHOICE-TIES] phase 1: a scan answers what its result says (span, needs, loosened, machine), readers ask it instead of naming methods; 0 bytes move; S5563-S5584; r389. On its branch: test, recidentity and its 50 mech rows GREEN.
- 2026-12-27 merge lane/kitbugs c489650bc minor — the kit's R-59 (K222: out of memory is reported as such), R-61 (K223), R-63 (K229: S668 and S689 measure again); section test-memfn-n2sample; S5700-S5709, S5720-S5723, S5730-S5734; r392. On its branch: test, asan and its 24 mech rows GREEN.
- 2026-12-27 merge lane/shown3 e53424dfd minor — tests only: tests/shown/repeats.rxt (22 patterns), search_loops.rxt (lane/loopmend); three comparisons set the declined size's digits aside in both wordings. On its branch: test 17 of 18 shards GREEN, the 18th's one red repaired and whole on the box; recidentity GREEN.
- 2026-12-27 merge lane/armtotal 242b6fd78 minor — tests only: two sed patterns made portable to BSD sed (the kit's mech arm on the Mac). test-memfn-finder, test-resource GREEN on the box.
- 2026-12-27 merge lane/libmem 01d8ed82f minor — tests only: the K247 library-loop checks run under a 1 GB limit (S5311 took three cloud runners down). test-rxtsource 348/0, S5311 DETECTED on the box; r399.
- 2026-12-27 merge lane/k264 c0165a8bb minor — K264: every length pcrec quotes or decides on is the SIMD-off length (record StrBuf.simd_instead); default output 0 movers. Cloud test GREEN 52098321836, mechrows 18 GREEN 52098380961; r398. K264 stays open for the kit's P4 clause (R-65).
- RUN 2026-12-27 132a851ef CLOUD suite (mainjoin1): test, recidentity, asan, ubsan, axes, growth GREEN; mech (run 52047504500, 90 shards) RED as a run, every row GREEN BY PARTS: 85 shards green; shards 14 and 38 red only on S668 and S689 (K229), both green on its fix (kitbugs1, 1abcc4165); shards 40, 81, 82 gave no verdict (a machine lost to S5311's memory; two 180-minute walls) and their rows ran again at the same commit (52099702112, 52099768997, 52099833025, 52099155845), S3796 and S5311 at 01d8ed82f (52101646655). Since that commit: 5 minor (kitbugs, shown3, armtotal, libmem, k264), so D177's row for 4 to 6 minors has fired: the next suite goes out after the kit's R-62 lands, with the shard times measured again first.
- 2026-12-27 merge lane/libmem2 91141e0a2 minor — tests only: the K247 loop checks go through pcrec_run --hostile (main was red on [K37], my lane/libmem). Cloud test GREEN 52109559853.
- 2026-12-27 merge lane/shardtimes bfd9754d4 none — cloud data: mech times measured again, 120 shards; no test's content changes.
- 2026-12-27 merge lane/memfn-r64 69c92d4f6 major — kit R-64 U1: one (form, level) table that vrun, vany and V read (refactor of a shared mechanism, D177 row 3 fires; rides the suite already due after R-62); 0 bytes of output (emit_sweep), no abi step. Branch: cloud test 52136444839 and mechrows 52124525809 GREEN; r391.
- 2026-12-27 merge lane/caprepc 5b4de1840 (in lane/stackd27) minor — captures repair 1 (D241/D245): a DFA capture span end is stored unsigned so gcc keeps the two stores apart; emitted bytes of capture artifacts move, abi 121 unchanged (D207); r400/r402.
- 2026-12-27 merge lane/k266 47fb6c8ef (in lane/stackd27) minor — K265 and K266 fixed in possessify (two wrong answers; K266 in all three releases); default output of patterns with nothing to read the group unchanged; r403, r404 pending at the stack build.
- 2026-12-27 merge lane/shown4 a6b0bc0fd (in lane/stackd27) minor — tests only: the patterns shown on 2026-12-27, scripts/mentioned_patterns.py; r406 B fixes in the stack.
- 2026-12-27 merge lane/mactools 890342ba7 (in lane/stackd27) minor — K267-K270 Mac tooling fixes; r406 A-1/A-3 fixes in the stack.
- 2026-12-28 merge lane/shown5 ef6e3aa4f (in lane/stack2) minor — tests only: 23 small shapes shown to the owner, both encodings.
- 2026-12-28 merge lane/refloop ca9a6dc6e (in lane/stack2) minor — possessify: a loop whose body holds a reference no longer makes its groups vary (r403 F3); fewer frames in 4 corpus patterns; r409.
- 2026-12-28 merge lane/k275 e8e668573 (in lane/stack3) minor — K275: an unlimited count on a lookaround is minimum + 1 (parser; Ast.look_item); spec 7.4; 78 patterns, S5846.
- 2026-12-28 merge lane/hunt1 25078ae0f (in lane/stack3) minor — docs and generators only: the rule hunt's first group.
- 2026-12-28 merge lane/k276 589daceac (in lane/shown6) minor — K276: a lazy loop on the backward walk is priced for its second runs; new check need_check.py; 26 patterns, S5847.
- 2026-12-28 merge lane/shown6 e3974ddf2 minor — tests only: patterns shown to the owner; S5405's witness repaired after K275.
- 2026-12-29 merge lane/caretland eb36f4a30 (in lane/stack5) major — the one-pass `^` search, on by default (a DEFAULT flip, D246; off switch `-fno-one-pass-caret`); K199, K238.
- 2026-12-29 merge lane/memfn-r62 794c3c778 (in lane/stack5) minor — kit R-62: the window search's byte walk reads a stop table at six compares or more (deny `--memfn=no-byte-table`), no abi step.
- 2026-12-29 merge lane/k277 515b7fa05 (in lane/stack5) minor — K277: a counted run's own start was dropped beside a pending lookbehind (a wrong answer on main only).
- 2026-12-29 merge lane/hunt2 142aa40f4 (in lane/stack5) none — the rule hunt's group 2: report, evidence and generators under docs/.
- 2026-12-29 merge lane/hunt3 bc93625a4 (in lane/stack5) none — the rule hunt's group 3: report and generators under docs/.
- 2026-12-29 merge lane/hunt4 2a2fd6ba6 with lane/runrows eaddd361d minor — tests and documents: the rule hunt's group 4 and the counted-run shapes beside a lookbehind, with their pins.
- 2026-12-29 the stack's runs: cloud test/stack5c GREEN (66e4d9d65); mech/stack5c (run 52410013500, 66e4d9d65), 120 shards, one unexpected miss, S81, its witness moved by the flip, re-aimed at 3b9166b12, mechrows/stack5d GREEN; asan/stack5b, axes/stack5, recidentity/stack5 GREEN; test/runrows2 GREEN (eaddd361d). Not a full suite (no ubsan or growth run).
- 2026-12-29 merge lane/growth85 none — the growth check's limit cell alt_lit 70586 -> 70578 (60 fixed bytes of a4f5dba4b, D245, on a cell 5 under the limit); the largest accepted pattern of that shape is 8 alternatives of 70,586 smaller.
- RUN 2026-12-29 216d80156 CLOUD suite (main1229): test, recidentity, asan, ubsan, axes GREEN; growth (run 52487891866, 96 shards) RED on spine/alt_lit@70586 alone, GREEN BY PARTS: the moved cell passes with run_growth.py on the dev box; mech (run 52487701991) 119 of 120 shards GREEN, shard 88 RED on a CPU-clock limit before any plant (stair 600 over 4 s on a slow cloud machine; 9.554 G instructions against 9.524 G at 132a851ef, 2.2 s here), its three unmeasured rows S5065, S5217, S5280 GREEN in mechrows run 52564375231: GREEN BY PARTS. SUITE CLOSED 2026-12-29 13:35. Axes shards took 80 to 141 minutes against 65 measured (wall 150): re-measure tests/ci/measured_axes.tsv before the next suite.
- 2026-12-29 merge lane/suitefix b3999e8f3 none — tests only: the factoring's compile limits judged by a count of work (S5900), CPU stops 8 and 30 s, the axes kind on 24 shards with times measured again.
- 2026-12-29 merge a86c1daa7 lane/tagt1fix major — step T1 of the moving groups on the DFA: the finish's machine and its registers, reached by a harness lever alone; 0 movers (recidentity GREEN). Cloud at ee6a644e4: test, asan, mechrows (34) GREEN; ubsan RED on one compile cap in tests/vm/need_check.py (900 s for a batch), GREEN BY PARTS: the mended check passes under ubsan on the dev box, 1,165 of 1,165.
- 2026-12-29 merge cf579b32d lane/tagt2fix major — step T2 of the moving groups on the DFA, `--engine=dfa` only; 0 movers without the flag. Cloud at ec1b7d206: test, recidentity, ubsan, asan (shard 1 on its second try, the first machine was lost), axes (`--engine=dfa` over the corpus in shard 1) GREEN; mechrows (40) GREEN at db002b900, which differs in tests/ only.
- 2026-12-29 merge lane/shown7 minor — tests only: the 38 patterns shown to the owner on 12-29 (964 cases).
- 2026-12-29 merge lane/shown7pins none — the corpus counts, the forced-VM start-set list and the D3 census moved by lane/shown7 (CI red at 4dc2c14df on them alone).
- 2026-12-29 merge 43146529c lane/memfn-r64u2p major — the kit's byte loop is a named macro in every artifact that has it (R-64 U2', D240 add. 1): text moves, machine code does not (censuses on gcc 15.2, gcc 16, clang). Cloud test green at fa940c740.
- 2026-12-30 merge 257de4a43 lanes tieredred, unrun6 none — tests only: test-tiered-entry mended and part of make test; the specimen check mended.
- 2026-12-30 merge 23adf6783 lane/k278b minor — K278, K281: patterns refused for size that compile without their prefilter now compile (7 of 7,655 corpus patterns; no other artifact moves). Cloud green on the branch: test, recidentity, axes (one arm locally), 15 mech rows.
- 2026-12-30 merge 0712ea449 lane/k283 minor — K283, K284: memory faults in a harness listing and in a declined DFA; no emitted text moves (4,530 pairs). Cloud test green at 0e63257b0.
- RUN 2026-12-30 c18bf8e29 CLOUD suite GREEN (seven of seven parts; the last, mech, run 52681643698, 14:01; growth run 52681820088). Landed since that commit: 257de4a43 (tests), 23adf6783 (K278, K281), 0712ea449 (K283, K284).
- 2026-12-30 merge lane/k285b minor — K285: no internal error on very large patterns or lowered limits (0 of 1,320 extreme inputs, was 211); no corpus pattern's text moves, 169 inputs past the size limits do, as ruled. Cloud test green at ae453b974; growth and 13 mech rows green at 7864a9069 (code the same since).
- 2026-12-30 merge lane/reachlint none — tests only: a sabotage row whose reach probe cannot fail is refused; four rows mended, each DETECTED.
- 2026-12-30 merge lane/k286 minor — K286: a pattern near the size limits keeps its prefilter where a smaller unroll factor fits (40 of 1,320 extreme inputs; 0 corpus movers); K288 in part.
- 2026-12-31 merge lane/reachprobe none — tests only: a reach probe is run again with two compilers that do nothing; two rows that passed both are mended. Cloud test green at 2e38029db, five rows DETECTED.
- 2026-12-31 merge lane/laneclose none — scripts and docs only: a lane puts away its own leftovers over 100 MB before it ends (D256). Cloud test green at d4a67ec61.
- 2026-12-31 merge a338a8632 lane/capu4d4 major — groups at fixed places end their search on the DFA by default (`-fno-vm-free-search` off switch; D257), one TEMPORARY row `narrow-place`. 585 of 8,271 option-pattern pairs move; answers against libpcre2 green. Cloud at af51b7455: test, recidentity GREEN; axes, mechrows (51) running at the merge. D177: a default flip, the suite goes to the cloud after the push.
- 2026-12-31 merge d87406dc9 lane/finc none — who finishes a match is one table (`finisher_rows[]`, D253); 0 artifacts move over 9,633 patterns at seven settings and four lowered limits, 0 over the intersection list. Cloud at 40a5a4cf2: test, recidentity, 23 planted bugs GREEN. The suite sent at 1438b4f50 does not hold it.
- 2026-12-31 merge cfd059819 lane/onewab + lane/featmix minor — one writer for a DFA written as code (src/gen/state_code.c, units A and B of D255; 0 artifacts move, D207 abi unchanged) and the mixed-feature pattern set (tests/mixed/). Cloud: test GREEN on the merge itself (352f62a8c); recidentity, asan, ubsan, 19 planted bugs GREEN at 282d300e9; axes and 12 planted bugs GREEN at 97346d423.
- 2026-12-31 merge ef1fc7513 lane/land3 (kit U3 b65fdb7f6, lane/mechtrim a5f7c4b12, lane/vmtwin 2bf616fdc) minor — opt-in vector rows of the byte walk (abi 122, 0 default artifacts move); 116 planted-bug rows run only the part that catches them; the corpus runs patterns whose search left the VM on the VM again (K289). Cloud: test and recidentity GREEN at 1de4046d8 (without vmtwin), test and 28 rows GREEN at 2bf616fdc; the union was red on one count (7 `&` blocks the VM refuses), fixed 4b650786a, corpus 137,801 cases green. D177: major a338a8632 is still without a whole suite; it goes out at this tip.
- 2027-01-01 merge 416e1d553 lane/k290 major — the range test stands first in both default DFA search bodies (K290, r452; abi 122 -> 123; 1,670 of about 34,000 compared artifacts gain the line, 8,547 have it moved, VM none). Cloud at 686e2c82c: recidentity, mechrows GREEN; test and asan RED on one census row only (`^foo$` +48 bytes, the line), re-recorded in 16ce66092. Full suite at b7e963b89 (before this merge): test, recidentity, ubsan, asan, growth, axes GREEN; mech cancelled by main, owed.
- 2027-01-01 merge 9d2c315e2 lane/memfn-r72 major — the landmark walk's rotated byte loop on by default for gcc, clang keeps the plain loop, one file-scope macro with two arms (R-72, D258, r454; abi 123 -> 124). Object code equal to the timed arm on gcc and to main's on clang, 684 of 684 each. Here: strict, test-codegen, test-memfn-stamps, test-memfn-simdfloor GREEN. Cloud at 71d2649d8: recidentity, mechrows GREEN, test and axes named in the journal.
- 2027-01-01 merge d68baa8e0 lane/k287 minor — the test scripts' temporary files stay under the temp root on the Mac too (K287, r455): 104 `mktemp` sites with a template, tests/lib/keep_tmpdir.sh, a census that refuses a bare one. No product code. Cloud at 874444b5a: test and 2 planted bugs (S6125, S6126) GREEN.
- 2027-01-01 merge 5132b7e7f lane/mechblind minor — three planted bugs that could no longer fail are mended, the reverse-end twin check counts what it compares, and time limits are read as limits, not verdicts (K291, K292, r456). Tests and cloud scripts only, no product code. Cloud: test GREEN at 4b6fa48b5, eight rows GREEN at 311f408be. Here: make strict, test-plan-lint, test-gentimeout, cloud_gather.test 40/0.

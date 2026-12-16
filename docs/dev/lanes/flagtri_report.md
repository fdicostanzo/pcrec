# Lane flagtri — [FLAG-DEMOTE] red triage, the two witnesses, re-dispatch

Lane flagtri (opus), branch `lane/flagtri` from lane/flagbuild2's tip
3d8be07ef (code tip 6ca31bc66), 2026-12-15/16. Brief: triage every open
[FLAG-DEMOTE] red, build the R-6/R-7 witnesses, re-dispatch the cloud suite.
Rulings file `docs/dev/lanes/flagtri_rulings.md`: empty at every re-read.
Scratch: `$PCREC_TMPDIR/scratch/flagtri/`.

## Summary

All four reds are triaged. None is an answer change, and no default artifact
byte moved. Two are instrument or pin defects, one is infrastructure, and one
was already known. Along the way, `run_fallback_table.sh` turned up a third
class at the tip: 11 reds of C4's making, now fixed. Both undetected rows now
have a witness that goes red under the plant; each was proved by running the
planted tree.

- **Size-reason movers** (validation job, C3 `atomic-discharge` and
  `poss-ctx-follow`): not a compiler defect.
  - The quoted size of a declined attempt counts every non-comment byte
    (limits.md §8.1), so it includes that attempt's own `.flags` line.
  - The old flag kept bit 12 (or 50) in `.flags`. The lever does not. The
    figure moves by exactly the value's digit-count change: 3 bytes for
    `4096`, 15 bytes for `1125899906842624`.
  - Fix: declare it as G6's derived line class (map and `emit_sweep.py`).
- **Registry red** (cloud C2 shard 9): the axes-registry COVERAGE pin, not
  `(*FAIL)`. That line is only the log line printed just before make's error.
  - C2 measured 269 against a pin of 251; C0+C1 measured 257.
  - The pin moved to 281 at 1a5bbbc50 (C3) but not for C4-C6.
  - Re-measured at the tip: 311 (+3 per key, x0..x19). Pinned as one
    variable.
- **Undetected rows S4569 and S4570**: each now has a reaching witness in
  `tests/codegen/run_fallback_table.sh`.
  - Tip: 0 failures.
  - S4569 planted tree: the 2 new checks red.
  - S4570 planted tree: the 1 new check red.
  - R-7's question: no, the C1 identity arms never reach either site.
- **Mech shards** (C0+C1 run):
  - 22/90 is infrastructure: `apt-get update` failed on a 403 from
    packages.microsoft.com, exit 100 in 32 s, before any row ran.
  - 84/90 is S3061, the kit's known ANOMALY: its g2pres arm hits its 3600 s
    cap and no count is scraped. It is not ours and not new.
- **New class found by running the gates**: a `--harness=` lever reaching a
  reference compiler built without `-DPCREC_HARNESS`.
  - The lever rule only reroutes a binary named `pcrec`, so these builds
    refuse the lever.
  - Sites: `run_fallback_table.sh`'s `trplain`/`trlowboth` (11 reds since C4
    demoted start-landing) and `run_rev_end.sh`'s lowered-cap reference
    (C4's rev-end-onewalk).
  - The lane's census found no other site.

Commits:
- e8bfca410: G6 line class and registry pin;
- 11b71057a: R-7 witness and the trace refs;
- d5504531c: R-6 witness and the row headers;
- 0e703a265: run_rev_end;
- then this report.

## Red table

| item | check | cause | fix | proof |
|---|---|---|---|---|
| 1 size-reason movers | flagbuild2 validation job, two-binary arms `c3_atomic-discharge_*`, `c3_poss-ctx-follow_*` (2 movers each, tests/size/size_decline_dfa.rxt) | CLASS: a DERIVED figure counts a declared line. The over-cap reason quotes the declined attempt's measured size (§8.1: all non-comment bytes), which includes `.flags`. G6 declared `.flags` (bits 12/50 leave `kept`) but not the figure derived from it. Siblings: 2 texts quote a measured size (compile.c FIT_CARRY_SIZEWHY `dfa over the emitted-size cap: N bytes`, FIT_CARRY_LOOKWHY `lookaround DFA: emitted size N >`). Of the 20 keys, 2 were KEPT bits. House rule: G6 "each only in the named lines" (the declared list was incomplete) | map G6 gains the derived size-figure class under items 3/4. `emit_sweep.py` `_flags_bit_rule` lowers the REFERENCE side's quoted N by exactly `len(str(v)) - len(str(v & ~bit))`; any other size difference stays a mover | premise reproduced by hand (`[ab]*a[ab]{13}c?d?e?f?`, base `-fno-atomic-discharge` vs tip lever: 1071150 vs 1071147, `.flags = 4096ULL` vs `0ULL`, the only other diff). Rule unit check: both keys declared-equal True; a +1 perturbed figure declared-equal False. Tip sweeps: OWED (job 150-main-flagtri-sweeps) |
| 2 registry red | cloud test C2 49685665526 shard 9/18, test-registry (C0+C1 49682297603 shard 9 the same) | CLASS: a hand-written count pin not moved in the commit that moves the count. Each demoted key adds 3 axes-registry checks; C2 moved it to 269 against 251; 1a5bbbc50 re-pinned 281 for C3 only. The `(*FAIL)` tail is the survey line printed before make's error (artifact `errors.txt` takes the last lines). The stale `236`/`229` numbers in the same message are siblings | pin 311 measured at the tip (`axes_registry_check.sh` 311 PASS / 0 failed), held in one `AXES_PIN` variable that all three messages read | `tests/registry/axes_registry_check.sh` on the tip build: `checks passed: 311`, `checks failed: 0`. Cloud test at the tip: dispatched (Cloud runs) |
| 3a S4569 fitsel_no_xdeny UNDETECTED | mechrows 49682844668 shard 8 | no check read an output the plant moves. With the plant, an over-cap DFA under a premul denial fires a no-op `drop-premul`, whose only outputs are its stderr drop note and a trace record | witness `note-decl-nopremul` (`--harness=no-premul-table`) and `note-decl-tune2` (`--tune=-2`, the dial's write): the drop notes are exactly the decline's. Control: `note-decl`, undenied, carries the premul note | planted tree ($S/plant69): `run_fallback_table.sh` FAIL on both new checks; tip 0 failures |
| 3b S4570 compound_part_drops_xdeny UNDETECTED | mechrows 49682844668 shard 9 | the carrier is reached ONLY by a LADDER-WRITTEN key. The lever reaches a part through the harness record and the dial through `o = *parent`, so the row's suites (`compound island`) could never see it. The plant makes the part's own ladder re-fire `drop-premul` after the shell wrote x0; the artifact does not move | witness `seq-cmppart` on trlowsize's caps: split compound `^[ab]*a[ab]{7}\|z$`, expected trace rows `drop-premul@size > refuse@size > drop-premul@size > refuse@size > decline-dfa-size@size`. The row's suites become `fallbacktable`; the SITE is unchanged | planted tree ($S/plant70): FAIL `seq-cmppart`, with one extra `drop-premul@size` record; tip 0 failures |
| 4a mech shard 22/90 | mech 49682655938 | infrastructure: apt mirror 403 (`packages.microsoft.com ... InRelease 403 Forbidden`), exit 100 before any row ran | none (re-dispatched) | job log via `gh api .../jobs/153040284541/logs` lines 737-739 |
| 4b mech shard 84/90 | mech 49682655938 | S3061 run-floor-wraps-unclamped ANOMALY. Its g2pres arm hits the 3600 s cap and no count is scraped. Kit-known: full_suite_ledger.md, "S3061 still the kit's"; mech1211tri_report.md; queue job 200-kit-s3061bt is pending | none (not ours) | artifact `test.log`: S3061 3629 s, `no-count-scraped`; every other row of the shard DETECTED |
| 5 (new) fallback table at the tip | `tests/codegen/run_fallback_table.sh` (in make test) | CLASS: a lever passed to a reference compiler built without `-DPCREC_HARNESS` (tests/lib/lever_bin.sh reroutes only a binary named `pcrec`). C4 demoted start-landing; 11 rows on trplain/trlowboth then REFUSED `--harness=no-start-landing`. Siblings, by census (files that build `cli/main.c` and pass `--harness=no-`, 15): run_rev_end.sh's lowered-cap REF (`--harness=no-rev-end-onewalk`, C4) has the same defect; run_resource_tests.sh and run_wordctx_identity.sh already define it; the rest pass levers only through pcrec_run | `-DPCREC_HARNESS` on trplain, trlowboth and run_rev_end's REF, with a comment naming the rule | fallback table: 176/11 FAIL before, 187/0 after (then 189/0 with the witnesses); run_rev_end.sh 0 failed, `[ladder]` PASS |

## Size-reason movers

**Decision: the counted size is MEANT to include that line.** limits.md §8.1
measures "bytes of emitted C source with comments excluded". Stamps are
emitted bytes, and §8.4¶4 already says two figures "differ only by the stamped
attribution text". So the size does not depend on how a deny is spelled. It
depends on the `.flags` VALUE, which is part of the artifact.

- **Before the demotion**, `-fno-atomic-discharge` set bit 12 in
  `rx_info.flags`, so its artifact really was 3 bytes longer.
- **At the tip**, the lever leaves `.flags` as the default has it.
- So the lever's sizes equal what an undenied compile would count for the
  same text. No demoted deny moves a size number any more.

The fix is therefore the map's declared-lines list, not the count. G6 items 3/4
gain one derived line class: the quoted size of a declined attempt.
- Only these two keys show it, because only bits 12 and 50 were KEPT. The other
  18 old flags never reached `.flags`: their sweeps show no c-stream declared
  line at all.
- Only an over-cap compile quotes N.
- In the sampled corpus, the only patterns quoting N are size_decline_dfa.rxt's
  two.

**Boundary margin.** The largest possible shift is 15 bytes (bit 50; 3 for
bit 12), so a flip needs an attempt measured within 15 bytes above a cap.
- The two quoting compiles sit 71,242 B and 142,498 B over the 1,000,000 B
  total cap, nowhere near the margin.
- A compile within the margin would flip engine or rung. That shows as an
  UNDECLARED mover, not as a figure change.
- The every-6th sample of the validation job had none. The FULL population
  for both keys, byte and utf8, is in the owed job.
- Forward-looking, the question is closed: at the tip the lever's `.flags`
  equals the default's, so no demoted deny can move a size.
- Public KEPT flags still add `.flags` digits. That is by design under §8.1
  and outside this map.

Hand proof (`$S/old.c`/`new.c`): the base `-fno-atomic-discharge` artifact and
the tip lever artifact differ in exactly these lines:
- the `#include` (the output name);
- `RX_ENGINE_WHY`, 1071150 vs 1071147;
- `.flags`, `4096ULL` vs `0ULL`;
- `.engine_why`, the same figure.

The default compile quotes 1071147, the lever's figure.

## Registry red

Both registry reds were the axes-registry COVERAGE check, `run_registry_tests.sh`
§[CHK-2] 1(a). Neither was the survey: `survey-only: (*FAIL)` is an INFO line
the shard's `errors.txt` caught because it sat just before make's error line.
- C0+C1, run 49682297603: 257 vs 251.
- C2, run 49685665526 (artifact `cloud-shard-9of18`, `test.log`): line 1080
  reads `COVERAGE CHANGED — 269 passing checks, expected 251`, and make's error
  is `*** [Makefile:678: test-registry] Error 1`.

flagbuild2's R-5 fix (281) was measured on C3 and was correct for C3 only.
- Each demoted key adds 3 checks: the key in the `--list-axes` xrow, the lever
  RUN on pcrec-harness, and the shipped compiler REFUSING it.
- 251 + 3 × 20 = 311, measured at the tip: 311 PASS, 0 failed.
- C6's reserved-block rule changed the count by nothing.

The pin is now one `AXES_PIN` variable. Before, three messages each spelled
their own number, and the "fix failures first" branch still quoted 236 and
229.

## Undetected rows

**R-7's question: do C1's identity arms exercise the internal-deny path at the
fit or compound sites? No, for either site:**
- The arms compile the corpus at the shipped caps. The fit ladder runs only on
  an over-cap attempt.
- `fit_premul_applies`' xdeny read matters only for an over-cap DFA under a
  premul denial.
- The compound part's `xdeny` carries only LADDER writes. The lever reaches
  the part through the harness record and the dial through `o = *parent`.
  Probe: the S4570 plant left all 36 lever and dial compiles of 4 split
  compounds byte-identical, with the plant artifact equal to the tip artifact
  under 9 levers and dials.
- Even where reached, neither plant moves an artifact byte. S4569 moves a
  stderr note; S4570 moves a trace record.

Both blind spots come from one mechanism: the shared check compared artifacts.

**S4569 witness.** Two checks in `run_fallback_table.sh` §(e), the notes
section, on `W_DECL = [ab]*a[ab]{13}c?d?e?f?` at the shipped caps.
- `note-decl-nopremul` (`--harness=no-premul-table`) and `note-decl-tune2`
  (`--tune=-2`, the dial's own write) each expect exactly one drop note, the
  decline's.
- With the plant, a false "dropped the premultiplied DFA transition table"
  note appears first.
- Control: `note-decl` (undenied) expects the premul note, and has it.

**S4570 witness.** `seq-cmppart`, also in `run_fallback_table.sh`, on the
existing trlowsize trace build (caps 60,000 total, 31,920 VM code). The split
compound `^[ab]*a[ab]{7}|z$` meets the shell's `drop-premul`, which writes x0,
before a part compile.
- Tip trace: `drop-premul > refuse > drop-premul > refuse > decline-dfa-size`.
- Plant trace: one extra `drop-premul` record, where the part's own ladder
  re-fires because the part never received x0.

The SITE (compound.c part_compile's `.xdeny`) is unchanged. Only the row's
`SAB_SUITES` moved from `compound island`, which can never see it, to
`fallbacktable`. Both row headers name their witness.

Row checks:
- `tests/ci/cloud_population.sh`: all kinds hold their populations.
- `check_sab_reach_arms.py --selftest`: green.
- `m6read_check_sab_anchors.py`: every runner plant applies.

Neither row is UNREACHED.

## Mech shards

| shard | verdict | evidence |
|---|---|---|
| 22/90 (C0+C1, 49682655938) | INFRASTRUCTURE | the shard-setup step's `sudo apt-get update` hit `E: Failed to fetch https://packages.microsoft.com/ubuntu/26.04/prod/dists/resolute/InRelease 403 Forbidden`, exit 100, 32 s; `units.tsv` empty, no row ran |
| 84/90 (same run) | KNOWN, not ours | S3061-run-floor-wraps-unclamped (memfn/src/presence.c, arm g2pres) ANOMALY `no-count-scraped` after 3629 s. Kit-known since 2026-11-11 (mech1211tri_report.md: "once the local S3061 arm exits at its 3600 s cap"; full_suite_ledger.md: "S3061 still the kit's"; kit queue job 200-kit-s3061bt). The 18 other rows of the shard DETECTED. C0+C1 touched no memfn source |

## Cloud runs

**Dispatched as this lane's last act, at the report tip** (code tip 0e703a265):
- `scripts/cloudrun --suite --owner main --name flagtri --ref <tip>`;
- `scripts/cloudrun --kind mechrows --name flagtri-rows` over S4569, S4570
  and the 47 rows the flagbuild2 job owed but never dispatched (its validation
  went red before the cloud). Those are the 15 added rows S4577-S4591 and the
  32 modified or re-anchored rows, as listed in that job's ROWS1/ROWS2.

The `git ls-remote` proof is in the handback message. It was run after this
commit, because the ref includes this report.

**Owed: the local sweeps.**
- Job: `150-main-flagtri-sweeps` (boxqueue; script
  `$S/job_sweeps.sh`).
- Verdicts: `$S/job/SWEEPS`, one `SWEEP <tag> ok|RED` line per sweep, then
  `SWEEPS: DONE red=N skipped=M`.
- What it runs: the tip vs the pre-demotion merge-base 39349f6ef (built at
  `$S/base`):
  - default identity, byte and utf8, every 6th pattern;
  - all 20 keys' two-binary arms, byte and utf8, every 6th;
  - atomic-discharge and poss-ctx-follow over the FULL population, which
    answers the boundary question.
- Why it is queued: a sweep takes the box lock, and the box was held by
  main's u3land make test.
- It starts no sweep after 06:15 (the 07:00 timing job).

Local gates run by this lane at its code tip:
- `make strict`: clean;
- `run_fallback_table.sh`: 189 passed / 0 failed;
- `run_rev_end.sh`: 0 failed;
- `axes_registry_check.sh`: 311 / 0;
- `cloud_population.sh`, `check_sab_reach_arms.py --selftest`,
  `m6read_check_sab_anchors.py`: green.

Summary drift: `summary_lint.py --drift` names
`docs/summary/captures_tdfa.md` ([ENG-TDFA]) and
`docs/summary/checkers_lookaround.md` (tuning.md §2.32/§2.57). This lane did
not cause either drift.

## STATE AT HANDOFF

STATE: delivered. Every red is triaged, and both witnesses are built and proved
red under their plants. The last ruling applied: none (the rulings file was
empty at every re-read).

- Code tip 0e703a265, then the report commit.
- No ANSWER change. No default artifact byte moved; the sweeps' `id_*` lines
  are the owed proof.
- The only map change is the declared line class.

OWED: none by this lane. Queued and dispatched runs whose verdicts the manager reads:
- `150-main-flagtri-sweeps` (above), read from `$S/job/SWEEPS`.
- The cloud verdicts of suite `flagtri` and mechrows `flagtri-rows`, read
  with `gh run list --branch cloud/main/<kind>/flagtri...`.

For main, from flagbuild2's report, unchanged: the D195 addendum, the plan row
text, and the bench inbox item at the landing sha.

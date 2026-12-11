# classjump2 — lane report (DESIGN rev 2, R-52 [KIT-CLASSJUMP]; answers review r216 by id)

Lane classjump2, opus, 2026-12-11, worktree `worktrees/classjump2` (branch `lane/classjump2`). Design and directional
Mac measurement only (NO BUILD GO). Nothing under `memfn/src/`, `src/`, `cli/`, `lib/` or `tests/` was touched.
Subject: `docs/design/memfn/class_jump.md` rev 2 and its evidence directory `docs/design/memfn/class_jump/`.
Rulings applied: R-1..R-12 (`docs/dev/lanes/classjump2_rulings.md`).

## Summary

- **§R2** answers every r216 id (F1-F44) plus R-11 and R-12: 46 rows. Each row names where it is fixed, and the text
  carries in-place `[r216 Fn]` tags.
- **F1 (soundness)**: the uniform-window fact is now over OFFSETS. The design's text is ONE block in §2.3, and a
  battery (`class_jump/jsplice.sh`, §5.6) splices that block into W's real `build/pcrec` artifacts. Results:
  - all 88 hole sites DECLINE, with 0 mismatches over 2.48 M runs;
  - under rev 1's fact, 252 of 260 plants mismatch (492,296 mismatches). The 8 that do not are controls or a stated
    coverage limit;
  - controls: 432 admitted sites and 77 re-based shapes, 0 mismatches over 9.2 M runs;
  - 9 of 10 text mutants bite. M8 is equivalent, with the proof in §5.6.

  The STOP RULE is not met.
- **F2/F3/F4/F9 are fixed in the text and splice-checked**: one q/x convention, `G = C + wlo` written after RAISE,
  arm-4 exits that re-enter the skeleton, and PROVED before TEST.
- **Constants were re-derived from cells that agree** (F6/F7, against J-front; MAC DIRECTIONAL):
  - JUMP_V_K_MIN = 64 at `\d`: the solved inequality (derived 54-64) AGREES with the measured 64.
  - At the dense class (`[0-9a-f]`) the derived 30-40 is refuted by an `exactk` LOSS at K 32. The measured boundary,
    64, governs; the regime split is stated in §2.5.
  - JUMP_HEAD is derived per class: 4 at `\d`, 8 at `[0-9a-f]` and `\w`.
  - JUMP_K_MIN stays 16 (UNMEASURED DEFAULT).
  - Every arm-4 boundary exceeds the cover width 32, so arm 4 waits on [COVER-WIDTH-KIT] (§3.4).
- **Composition (F8)**: the K rule is withdrawn. The composition is a measured REGIME TRADE (4c wins 7 cells, loses
  1), with 4c at head 4 as the default.
- **Forward resume**: chosen PER COMPOSITION. 4c uses `F-lane` because `F-v` reads one LOSS (`\d{128}` dlog, 1.60);
  4a uses `F-v`, which ties everywhere.
- **R-11's POS-HEAD**: built, proved, spliced (34 sites with 0 mismatches; 3 of 3 mutants bite) and timed. It does
  NOT remove the `\d` pass-regime LOSS: `exactk` is 1.19-1.24x A, the same as J-front, so Q-2 is NOT moot. It costs
  nothing against J-front. It is not proposed as D-jump's spelling.
- **The L0 job is FINAL and re-rehearsed** under Rosetta (`DONE rc=0`, 318 arms built, each with 0 oracle
  mismatches), so it is ready to queue for the owner's window (R-12).

## Premise

Rev 1's premise, that B is sound at every uniform window it admits, was refuted by r216 F1. Its plan-position fact
admitted windows that contain an UNTESTED offset, so B jumped past real matches. This lane re-ran r216's own harness
on rev 1's text and reproduced its numbers (`class_jump/premise_run.txt`):

| site | mismatches | runs |
|---|---|---|
| `[0-9a-f]{8}[\s\S][0-9a-f]{7}` | 6,421 | 36,994 |
| `[0-9a-f]{12}(?s:.)[0-9a-f]{12}` | 3,573 | 27,329 |
| control | 0 | |

Rev 2's fact counts OFFSETS: the window has exactly K entries, every entry is in the core and tests X, and the probe
offset is one of them. On the real artifacts it declines every hole shape r216 named. It also declines three shapes
r216 did not name: a hole at offset 0, a hole AT the probe offset (D-hors probes an untested offset there), and the
other full-set spellings.

The second premise, that the measured constants agree with the derived ones, holds at `\d` and fails at the dense
class. The split is stated rather than averaged (§2.5).

## By-id answers

The full table is `class_jump.md` §R2. In brief:

- **F1**: offsets fact (§1.4); splice battery (§5.6); G2-J hole draw (§5.1); sabotage row S<TBD-14> with the F1
  witness (§5.3).
- **F2**: q sits one above the miss, and the miss is named x.
- **F3**: G = C + wlo, written after RAISE.
- **F4**: arm-4 exits re-enter the skeleton.
- **F5**: SIMD-on admission waits on card CJ's `on` arm.
- **F6**: arm 4 is re-measured against J-front (Q-1's provisional default) in one batch.
- **F7**: the inequality is solved; the regime split is stated.
- **F8**: a REGIME TRADE, default 4c; d128, d256 and h64 cells added.
- **F9**: PROVED before TEST.
- **F10**: `F-v` is built, oracle-run, splice-run and timed.
- **F11**: the block writer returns a FAIL MASK and callers reduce it.
- **F12**: the real count of what is new.
- **F13**: one generic SIMD-off membership column.
- **F14**: the owner's; deferred.
- **F15**: in §6.
- **F16**: MF_COST rows.
- **F17**: JUMP_HEAD ships with its script (R-10).
- **F18**: an interim row folded by D176 Q2.
- **F19**: re-homed to [COVER-WIDTH-KIT].
- **F20**: the cells are named; main re-asks (R-10).
- **F21**: the owner's; deferred.
- **F22**: applied as program text (R-10).
- **F23**: membership rides U2.
- **F24**: L0 first.
- **F25**: Goal 2 restated.
- **F26**: R0 has five readers.
- **F27**: `decide.py`.
- **F28**: the manifest, with MISSING/FAILED.
- **F29**: `%.6f`, re-measured.
- **F30**: the counts run on the box.
- **F31**: AVX flags only on `b4*`/`c4*`.
- **F32/F33**: card populations, and `exactk`/`solid` in every card.
- **F34/F35**: witnesses and binders.
- **F36**: detectors and force levers.
- **F37**: mutant counts restated from the re-run.
- **F38/F39**: sentences replaced by outputs, with the MAC DIRECTIONAL label.
- **F40**: attributions (doc fix).
- **F41/F42/F43/F44**: D204 (3), the F-v label with `_Static_assert`, the 4c clamp, and the `\w{1000}` cells.
- **R-11**: POS-HEAD (§2.3, §2.6a, §5.6 part P, L0 arms).
- **R-12**: the job is final and re-rehearsed.

## Evidence

Every number below is MAC DIRECTIONAL (D144 add. 1): M1 Max, gcc-16 `-O2 -march=armv8-a`.

**Splice runs**: `class_jump/jsplice_run.txt`, run on the doc's own block (sha256 prefix e009372436faeafb).

| part | cases | runs | mismatches | control / required |
|---|---|---|---|---|
| A holes, rev 2 fact (w32 / wide) | 84 / 4, all decline | 2,446,533 / 32,990 | **0 / 0** | 0 required |
| A, same sites under rev 1's fact (plant) | 252 / 8 | 6,636,624 / 60,268 | 489,264 / 3,032 | 252 of 260 plants bite |
| B admitted sites (control; w32 / wide) | 208 / 224 | 5,520,640 / 1,608,065 | **0 / 0** | 0 required |
| C re-based shapes (control) | 77 | 2,071,289 | **0** | 0 required |
| D doc-text mutants | 10 | 257,460 | 9 bite | M8 equivalent |
| P POS-HEAD (R-11) | 34 (32 admit, 2 decline) | 850,594 | **0** | 0 required |
| P POS-HEAD mutants | 3 | 81,305 | 3 bite | each bites |

The control's independence: the reference is W's own unmodified artifact (`-p ro`).

**Oracle** (python3 `re` cases, both guard layouts):

| run | runs per head | mismatches | mutants |
|---|---|---|---|
| NEON (`oracle_run.txt`) | 7,803,900 | 0 | 30, of which 25 killed and 5 survive (equivalent, argued in §5.2) |
| x86 AVX2 under Rosetta (`oracle_x86_run.txt`) | 7,803,900 | 0 | 5, all killed |

The x86 run includes rev 2's new `cs_B4b`. Every timed arm was artchecked:

| file | arms | mismatches |
|---|---|---|
| `artcheck_rev2.txt` | 196 + 17 | 0 |
| `artcheck_poshead.txt` | 18 | 0 |

**Timing**: all batches ran under the Mac suite lock; load averages are in `out/load_rev2.txt`.
- rev2 batch: `out/rev2_g16_{1,2}.txt`. The A/A deviation is 0.176, so FLOOR is 0.176.
- h64 cell: `out/rev2h64_g16_{1,2}.txt`.
- `decide.py` read the four files together: `out/decide_g16.txt`.
- R-11's batch: `out/poshead_g16_{1,2}.txt`, read by `poshead.py` into `out/poshead_g16.txt` (A/A 0.060, FLOOR 0.15).

POS-HEAD against A and J-front:

| cell | spelling | vs A, `exactk` | vs A, `solid` | vs J-front, rand / eng |
|---|---|---|---|---|
| `\d` | range | 1.19-1.24 (LOSS) | 1.12-1.18 | 0.65-0.73 (code layout) |
| `\d` | table | 1.10-1.18 (`\d{20}` exactk is a LOSS) | 1.05-1.13 | |
| `[0-9a-f]{32}` | table | | | |

At `[0-9a-f]{32}` the table spelling wins every regime against today.

**L0 rehearsal** (`rehearse_run.txt`): `--dry-run` rc 0 and the work `DONE rc=0`. 318 x86 arms are built, each with
0 mismatches, and both manifests are complete. A deleted line, a FAILED line, or a single round makes `decide.py`
and `poshead.py` exit 1.

The rehearsal found and fixed four defects:
- the AVX2 header lacked `cs_B4b`;
- `b0t` hangs at K 256, because its uint8 shift wraps; the job now skips it at K >= 256;
- clang refuses an unused `__label__`;
- `cjcount` hard-coded W 16 and had a bad include path.

## Open questions

- **F22, F20, F17 (main)**: R-10 answered these, and rev 2 applies them:
  - F22: on-demand static declarations are program text.
  - F17: JUMP_HEAD ships with its recomputing script.
  - F20: the named cells are `[0-9a-f]{64}`, `[0-9a-f]{1000}` and `\w{1000}` at width 4095. The comparison is J vs H
    at SIMD-off. Main re-asks Q-4 with them.
- **F21 and F14 (owner, deferred per R-9)**:
  - F21: NEON arm 4 is not accepted; the add. 8.1 question is asked when U3's trigger fires.
  - F14: the arm64 membership column stays `M-range` until the owner admits a Mac reading.
- **Q-2 (owner, with L0)**: K-1 at rare classes. R-11's POS-HEAD does not make it moot. The table spelling narrows
  the loss; L0 re-reads both spellings.
- **Q-8 (kit)**: the forward resume per composition (`F-lane` with 4c, `F-v` with 4a). CJV reads both.
- **[COVER-WIDTH-KIT]**: arm 4's K_MIN of 64 is reported as a candidate trigger reading (§3.4); it is directional.

## STATE AT HANDOFF

- OWED: none. This lane queued nothing; main queues L0 (`300-classjump-dirtime`) for the owner's window, 01:00 on
  2026-12-12 (R-12). The job is FINAL and rehearsed, and its commands are in `class_jump.md` §4.4.
- The last ruling applied is **R-12**; R-1..R-12 are all applied (R-11 in §2.3, §2.6a and §5.6 part P; R-12 in
  §4.2 and §4.4). The rulings file was re-read before each commit, before each timing batch and before this report.
- The Mac suite lock was released after every batch: rev2 rounds, h64 at 01:36, POS-HEAD at 01:43.
- Scratch (`/var/tmp/pcrec-claude/scratch/classjump2/`) holds rendered artifacts, binaries, battery work dirs and the
  rehearsal; none of it is committed.
- Placeholders that remain are intended: sabotage ids S<TBD-n>, the deny name `<TBD-jump>` and card ids.

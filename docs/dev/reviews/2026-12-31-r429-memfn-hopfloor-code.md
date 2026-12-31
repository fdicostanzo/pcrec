# Review r429 — memfn-hopfloor-code (code): R-68 unit (a), the hop's shortest window, and its timing job

DRAFT by the coordinator, 2026-12-30 ~22:15, with PROPOSED dispositions for the manager to rule.

## Subject and freeze
- SUBJECT `41d5fff76` (origin/lane/memfn-r68a at the freeze, 21:43). BASE `5d1fc1cb1` (R-67's final tip, the lane's merge parent).
  The job's `U_SHA` at SUBJECT: `6ee6d43ed` (emitted bytes = `d693e3adb`'s).
- Frozen rule `docs/dev/lanes/r68time_rule.md` rev 3.1 at `8243307c3`, sha256 `92f16d39...`: unchanged at SUBJECT (checked).
- Rulings R-1..R-10: `worktrees/r68a/docs/dev/lanes/r68a_rulings.md` (gitignored), copied read-only at the freeze,
  sha256 `6ef7f766...` (6,403 B). FREEZE NOTE: the rulings' only record is that gitignored file; the rule quotes R-7..R-10 of
  the DESIGN lane, not these lane rulings R-3..R-10.
- main `feb75f7a4`, origin/main `71612097e` at the freeze (decisions.md/plan.md last touched `3a6f14a21`/`4449426ab`); unchanged at hand-back.
- **FREEZE DRIFT:** the subject branch moved DURING the round to `af09f56dc` (4 commits: `02635374a` Mac drops re-made,
  `1751feded` R-11 the committed drop list (0 rows), `daf32c31e` the fake-leg selftest, `af09f56dc` U_SHA = daf32c31e). No
  emitted-byte source changed (`git diff 41d5fff76 af09f56dc -- src lib cli shared memfn/src memfn/data memfn/include
  measure_store third_party Makefile`: empty). Hand mapping: JOB-1 is STILL PRESENT at af09f56dc (the per-leg manifest line
  is job.sh:401; `same_inputs` unchanged; the new `--selftest-leg` runs the reader over ONE dir only). JOB-2's commit sequence
  is FOLLOWED at af09f56dc (U_SHA = daf32c31e holds the list) — its wtprune half still stands. R-11 was not reviewed.

## Coordinator setup (SC-62 and the skill's code-mode jobs)
- Builds: review tree at SUBJECT (gcc-16, rc 0); BASE clean from `git archive` (rc 0); five plants S6001-S6005 from the SUBJECT
  archive with each row's SAB_BEFORE->SAB_AFTER (SAB_COUNT 1 matched exactly, old binaries deleted, rc 0 each).
- **SC-62 census of the frozen population at SUBJECT**, from the rule TEXT ("The judged rows are read from the census"), text
  level, `--no-captures`: all 96 rows pass (M 16/16 in each of W/tab, R/tab, W/cmp, R/cmp: H holds `sh[256]`, W does not,
  W == `--memfn=no-window-skip`; N 16+16: H == W and holds `sh[256]`); no N census failure; H (`--memfn=no-skip-floor`) ==
  BASE default 96/96. Not checked here: the per-leg machine-code test (needs each leg's compiler; the lane's drops runs did it).
- **Dual identity sweep** (PATS.tsv, 6,511 patterns x cap/nocap x byte/utf8 = 26,044 compiles a side; rc + stderr + .c + .h):
  DENY == BASE 26,044 / 26,044 (1,810 refusals included). NEW != BASE: 18 compiles over 7 patterns — byte 13 (cap 6, nocap 7:
  the lane's 13), utf8 5 (cap 2, nocap 3): `..`, `[^a]{2}(?=a|)`, `[^abc]{2,4}?`, `\N{2}` (byte only), `\b(\w\w)\b` (nocap),
  `\b\w*?\B\w`, `\w\B\w`. The lane's census was byte-only; the utf8 movers are the same 7 patterns' (no new pattern).
- **REACH table** (each row's SAB_REACH on the clean tree, the plant, PCREC=/usr/bin/true, PCREC=/usr/bin/false): every row
  prints all its expects on the clean tree and not on its plant. S6002 prints its expect under BOTH fakes (COORD-1).
  main's new reach-shape lint (origin/main 7db27cb2c, not in SUBJECT) passes all five rows (0 refused): no landing red.

## Lenses as run
| lens | model | question | why chosen | state |
|---|---|---|---|---|
| code (contract + emitted + check adequacy + general form) | opus | is the fact, its deny and the pin package correct and complete, and can each check fail? (the ONE planting lens) | emitted C, a caller-facing deny, 5 sabotage rows, a floor re-pin | complete, 8 min, ~1,450 compiles |
| job (simulate-from-text + harness fidelity) | opus | does the job implement every clause of the frozen rule and R-3..R-9, and can the reader return LAND with a mark missing? | a timed subject with a frozen rule and a reader | complete, 8.5 min, 0 compiles |
Both wrote CRITIC COMPLETE; both final replies were lost (expected for nested agents). No verifier agent: JOB-1 was re-run by
the coordinator (drill1.py: per-leg manifests -> `VERDICT a FACT STOP the legs differ ...`; identical -> `LAND`); the
others are code reads checked by quoting the lines (job.sh:265/:337/:351/:361/:367; ana.py:360-373, :468-480;
corpus.py:244; floors.tsv:11-13).

## Findings, PROPOSED dispositions
| id | found by | severity | finding | proposed | reason |
|---|---|---|---|---|---|
| JOB-1 | job; verified by coordinator; still present at af09f56dc | **verdict** | The reader can never return `VERDICT a FACT LAND` on real leg dirs: job.sh writes a per-leg line into manifest.txt (`... whose code differs on $LEG ...`, :345, :401 at af09f56dc), and `r68a_ana.py same_inputs` (:360-373) demands manifest.txt byte-equal across dirs; each leg runs into its own dir. Fail-safe (always STOP), but the night's result is unreadable. The selftests write `same` into every manifest; the new fake-leg selftest reads one dir. | **FIX-NOW** (before 12-31 20:00) | Compare only the shared fields (U_SHA line, texts manifest, texts sha, the c/ sha lines, judged sha, drop-list line) or move the per-leg lines to manifest.line; add a selftest over SIX per-leg dirs with per-leg lines, LAND expected. Sub-question (SUSPECTED, low): the c/{H,W,H2} sha lines must match across the Mac and x86; the emitted text names `RX_TARGETS "none:generic"` and no host token was found, but confirm by diffing one row's c/ shas from the two boxes' drops dirs before the night. |
| JOB-2 | job; code read | maintenance (night sequence) | `list_file` reads the list from the U_SHA worktree, so U_SHA must be the commit HOLDING the list (followed at af09f56dc); AND `utree` STOPs (`$WU is not at $U_SHA`) when `worktrees/r68a-U` already exists at another commit — the drops runs created it at 6ee6d43ed on both boxes. A bare leg run fails there; only the dry run names it. | **FIX-NOW** (doc + main's night command list) | One `scripts/wtprune ... r68a-U` line per box before the first leg, and the U_SHA comment ("the commit that holds r68a_drops.tsv"). |
| JOB-3 | job; code read | verdict text | An N census FAILURE, a RED or a list disagreement writes verdict.txt and exits before legs.tsv; the reader then prints only `VERDICT a FACT STOP <dir> is not a leg dir (no legs.tsv)`, never the rule's `VOID RED` / `VOID census <row>`. Still STOP. | **FIX-NOW** (small) | The rule fixes the line's `<why>`; the reader can read the dir's verdict.txt last line into its STOP. |
| JOB-4 | job; code read | report (printed only) | Rule "What is reported": "the four strata are judged by mark E, their other marks printed". ana.py prints marks over the E_fail split and w_walk rows only; no per-stratum A-D line. | **FIX-NOW** (one tuple a stratum in the loop at :475) | A rule clause the report owes; no verdict change. |
| COORD-1 | coordinator (REACH table) | check (vacuous probe) | S6002's REACH (`... grep -q "sh\[256\]"; then echo K2-HOPS; else echo K2-DECLINED`) prints its only expect `K2-DECLINED` under PCREC=/usr/bin/true and /usr/bin/false: a compiler that emits nothing "reaches". Same class, half-rows: the `K2-DECLINED` lines of S6001 and S6004 are vacuous alone (their other line carries them). Every probe also ignores the compiler's exit code (a pipe). main's reach-shape lint does not see this shape (the expect is on the grep-failed branch, not on both branches). | **FIX-NOW** (tests only, no bytes) | Assert a positive marker for the decline (W's walk text, e.g. the no-window-skip row's own token) and the compiler's rc; a candidate for reach_shape.py's next class (a probe whose expect is printed when the compiler prints nothing). |
| CODE-1 | code | maintenance | `r68a_corpus.py:244` seeds the answer leg's planted subjects with `hash(rid) & 0xffff`; str hash is salted per process, so a STOP cannot be re-run on the same subjects and PASS names no seed. | **FIX-NOW** (trivial: `zlib.crc32`) | Reproducibility of an evidence leg; grep found no other `hash(` in tests/memfn/timing. |
| CODE-2 | code | doc | floors.tsv:11-13 (R-10's note) gives "417-427 over the seeds; seed 2 held at or above 438" — not seed 2's figure, and not the per-seed per-row shape of the neonk5 note that R-10 named. Value 375 is right (least 417 x 0.9). | **FIX-NOW** (doc) | R-10 asked for all three seeds' figures in the house shape. |
| CODE-3 | code | maintenance (latent) | wrap_shape_check.py's `sf_hops` reads k = D + 1 (assumes the window starts at offset 0); the fact counts `whi - wlo + 1`, and hors_window allows `wlo != 0`. No reached site has wlo != 0 (45 shaped probes). Its comment's "D + 1 equals the table's largest entry at all 59 corpus sites" is a coincidence: `\w\W\w` reads D+1 = 3, max shift 2. | **PLAN** (or a one-line checked assumption now) | No wrong verdict today; a future window with wlo != 0 would mis-read k in the detector. |

No finding changes emitted bytes or matches. JOB-1 changes the verdict the job can return (always STOP) and was sent to the
manager at once (21:59).

## PROBED-AND-HELD (summary; full lists in review/code.md and review/job.md)
- The fact is a site fact read from the stop's offsets (finder.c hors_facts), one number in plan_cost.def, no compiler or
  pattern in any table (D252); deny == BASE 26,044/26,044 (both encodings) plus the code lens's -fmemfn-simd and --engine=vm
  probes; only the 7 k=2 patterns move; k=1 windows never hop; k=3 keeps the hop byte for byte.
- utf8: no multi-byte window reaches D-hors; kit offsets are bytes, so "three bytes" (options.def) and "positions" (spec) agree with the code at every reached site.
- Answers: `r68a_corpus.py answers` R68AANSWERS PASS (141 rows, BASE/NEW/DENY x gcc-16/clang, six guard modes, + 585 short
  subjects of length 0..3), plus a utf8 leg 30/30. Minimum witness length 0.
- Sabotage: each plant reds the detector's own cell functions (all LOUD); sibling plants (need-mask removal, plan_cost edit,
  whi-wlo) collapse onto S6002/S6003/S6004's behaviour; no uncovered class.
- Pins by grep (`skip-floor`, `HORS_WIN_MIN`, `SF_HORS_LONG`, the old 438): every reader in the same change; `--list-axes` row present, registry section floor 23 -> 24; the spec tuning.md section for skip-floor (on the subject branch) says what the code does.
- The job: every rule clause and R-3..R-9 got a verdict (review/job.md "Clause verdicts"): FAITHFUL except JOB-1 (R-3 / FACT
  line), JOB-3 (verdict wording), JOB-4 (strata printing). 17 boundary drills against a rule-text reference agree with
  ana.py; 6 structural drills: no LAND or leg PASS with a mark missing (a PASS needs no INCOMPLETE, every stratum >= 8,
  every text >= 4 rows, no VOID text, then A, B (10 texts), C, D, E (4 strata) all computed). All four selftests PASS.

## By-id completeness
CODE-1..3, JOB-1..4, COORD-1: all dispositioned above. Verified: JOB-1 by re-run; JOB-2/3/4, CODE-1/2 by quoting the lines;
CODE-3 is SUSPECTED as filed (latent).

## Lessons for the guide
1. A reader that compares a per-leg FILE byte for byte needs a selftest over per-leg dirs written by the leg's own writer;
   a selftest that fakes the file (`same`) shares its source with the check (learnings §3). Proposed COMMON line for timed
   subjects: "drill the reader on dirs written by the job's own manifest code, one per leg".
2. The fake-compiler REACH drill (PCREC=/usr/bin/true, /usr/bin/false) found what the shape lint cannot: an expect printed on
   the "nothing found" branch. Propose it as a standing setup step beside the plant-vs-clean REACH run (skill §3).
3. The subject moved mid-round (lane still delivering on the night's deadline); a timed subject on a deadline should be
   frozen with the lane told, or the round re-diffs at each critic return (done here, by hand mapping).

## Addendum 1 (main's request via the manager, 22:05): the d27frame floor's D-hors count before and after (R-10)
Three plain-kit builds of d27_frame.c (each tree's own driver and memfn.h, gcc-16 -O2, the Mac), seeds 1-3 x 20,000 cases:
BASE `5d1fc1cb1` (22 deny options); SUBJECT `41d5fff76` (23: + `skip-floor`); FACT-OFF = SUBJECT with the fact's predicate
forced true (`if (1 || ...)`, plants/FOFF): the SAME 23-option deny draw as SUBJECT, so it isolates the draw shift from the fact.
`cell E-find/HORS/NO` and `method E-find/D-hors` are equal in every run:

| seed | BASE | FACT-OFF | SUBJECT | draw shift (FACT-OFF - BASE) | the fact (SUBJECT - FACT-OFF) | net |
|---|---|---|---|---|---|---|
| 1 | 494 | 497 | 427 | +3 | -70 | -67 |
| 2 | 536 | 548 | 471 | +12 | -77 | -65 |
| 3 | 500 | 509 | 417 | +9 | -92 | -83 |

- The fact alone removes 70/77/92 D-hors cases; the new deny's draw shift ADDS 3/12/9. So the drop is the fact's, and by
  construction the fact's cases are exactly the windows of fewer than three positions (FACT-OFF and SUBJECT differ only in
  `whi - wlo + 1 >= HORS_WIN_MIN`, the deny being in both draws).
- SUBJECT's Mac figures 427 (seed 1) and 417 (seed 3) equal the cloud's figures quoted in R-10 and floors.tsv; seed 2 reads
  471 here (the population looks host-independent for this cell; confirm against the cloud log for CODE-2's note).
  Least 417 x 0.9 = 375: the re-pin holds.
- All nine Mac runs read `checks failed: 0`; their floors read BROKEN on the Mac only through three SIMD-layer populations
  (`framed_simd_target`, `simd_bracketed_text`, `layer_pairs`), identically at BASE: the host family, not this change.
- Logs: review/d27/.

## Addendum 2 (the manager's question): the c/ shas Mac vs x86
EQUAL. The only host-dependent emission path is `mf_host_defaults` (memfn/src/targets.c:192, via src/gen/memfn_targets.c:106
ACT_HOST), reached only with `-fmemfn-simd` and no list; the job passes no SIMD flag, so every arm emits the portable target
(`RX_TARGETS "none:generic"`). Measured: SUBJECT built x86_64 (`clang -target x86_64-apple-macos`, run under Rosetta) vs the
arm64 gcc-16 build: emitted .c + .h byte-equal 412/412 (the 96 population rows, the fixed point and the 6 corpus patterns x the
H, W and Wd arms, plus the fixed point with groups). Residual: the Linux gcc 15.2 binary is not this binary; one row's c/ sha
from the Linux drops dir closes it. Also confirmed: `1751feded` (the list) is an ancestor of U_SHA `daf32c31e`, which equals
the list's U= `6ee6d43ed` in emitted bytes.

## RULINGS (kit manager, 2026-12-30 ~22:35)
- JOB-1: FIX-NOW, as the lane's R-12. Only shared inputs go in manifest.txt; each leg's own facts go in leg.txt. The selftest builds legs with the REAL writer for two or more legs. It also checks fields that may differ between hosts and that a reused r68a-U is at U_SHA. Main added R-13: the whole chain runs once on real leg dirs, reaching LAND, FAIL (planted) and STOP.
- JOB-2: FIX-NOW (the R-12 check plus R-14's wtprune lines per box). Main removed the stale r68a-U on Linux at 22:20.
- JOB-3, JOB-4, COORD-1, CODE-1, CODE-2: FIX-NOW as proposed (R-14).
- CODE-3: FIX-NOW in its small form: a checked wlo == 0 assertion and a corrected comment (R-14). There is no PLAN row.
- Process lesson (run every SAB_REACH under fake compilers at setup): ACCEPTED for the critic skill, to propose to main at delivery.

## Addendum 3: fix read at lane/memfn-r68b (rebuilt without R-67), 2026-12-31

# r429 fix read — R-68 (a) rebuilt without R-67: lane/memfn-r68b (coordinator, 2026-12-31 ~03:30)

Subject of the read: origin/lane/memfn-r68b `92b8abca6` (the GO). BASE `71612097e` (origin/main), built clean from
`git archive`. The kit hunks (finder.c, options.def, plan_cost.def) are line-identical to r68a's (diff of the two diffs:
empty). The tip moved during the read to `966f64adb` (b9559c231 the drop list, 78941fcc2 U_SHA, 966f64adb the report);
no emitted-byte source moved (`git diff --quiet 92b8abca6 966f64adb -- $EMIT`). Rulings read: R-12, R-14 and their
addenda (worktrees/r68a/.../r68a_rulings.md, copied to R/r68a_rulings_r12.md), r68b's R-0 (R/r68b_rulings.md).

## The checks, one line each
| check | verdict | evidence |
|---|---|---|
| 1. deny == BASE, byte + utf8 | **PASS** | dual sweep, PATS.tsv 6,511 x cap/nocap x byte/utf8 = 26,044 compiles a side (1,810 refusals included): DENY == BASE 26,044/26,044 (.coord/dualsweep2.txt) |
| 2. movers | **PASS** | NEW != BASE on 18 compiles over 7 patterns (byte cap 6, nocap 7; utf8 cap 2, nocap 3), the same list as r68a's at the R-67 base (`..`, `[^a]{2}(?=a\|)`, `[^abc]{2,4}?`, `\N{2}`, `\b(\w\w)\b`, `\b\w*?\B\w`, `\w\B\w`) |
| 3. the frozen population's census, as it stands at r68b | **PASS, 0 rows drop** | text level, the rule's tests: M 16/16 in each of W/tab, R/tab, W/cmp, R/cmp; N 16 short + 16 long; 0 N census failures; H == BASE default 96/96; population sha256 a4c30fca (unchanged). Agrees with r68b's committed list at b9559c231 (0 rows; judged M 48 N 24 on every leg), so no refill and no tenth-of-a-stratum STOP is reached. Machine-code test per leg: the lane's drops runs (not re-run here). |
| 4a. S6001-S6005 REACH (mended per COORD-1) | **PASS** | each row: every expect on the clean tree; NOT on its plant; NOT under PCREC=/usr/bin/true (`*-NEITHER`) nor /usr/bin/false (`*-RC1`). The decline is now a positive marker (`_MF1_WV(`) with the rc checked. main's reach_shape.py: 5 rows, 0 refused (.coord/reach2.txt) |
| 4b. S6001-S6005 detector | **PASS** | `wrap_shape_check.py --form skip-floor --every 50` on the clean tree: 0 failed; on the five plants (rebuilt from r68b): 60 / 48 / 8 / 16 / 28 failed, rc 1 each (.coord/det.txt) |
| 5. R-12 (manifest split) | **PASS** | manifest.txt carries only shared inputs (one writer, `write_manifest`, guards against a leg name in it); leg.txt per leg; reader compares manifest.txt whole, reads leg.txt per leg (`leg_facts`, `same_inputs`). `--selftest-manifest` builds six legs with the real writer: LAND on agreement, STOP on a planted mark, STOP on a real text difference. PLANT (the old per-leg line put back): red at the writer guard; with the guard also removed: red at the reader (`the reader LANDs: VERDICT a FACT STOP the legs differ`). The reused-r68a-U check refuses naming both commits. |
| 6. R-14 | **PASS** | JOB-3: the STOP line carries the leg's verdict.txt (`ended before timing: ... VOID RED`, selftest case). JOB-4: each stratum's marks A-D printed (ana.py, printed only). CODE-1: `zlib.crc32(rid)` (r68a_corpus.py `seed_of`, printed). CODE-2: floors.tsv note per seed per row (BASE/SUBJECT). CODE-3: wrap_shape_check.py's `sf_wlo_probs` CHECKS wlo = 0 and fails loudly by name. JOB-2: the U_SHA comment says it holds the list (the per-box wtprune lines are in the report, not read). |
| 7. d27frame re-measure (lane: 371 from 426/457/412) | **PASS, reproduced exactly** | my runs (Mac, plain kit, 20,000 cases a seed), BASE / FACT-OFF (same 22-option draw) / SUBJECT: seed 1 502/494/426, seed 2 529/536/457, seed 3 501/500/412. SUBJECT = the lane's figures exactly; least 412 x 0.9 = 370.8 -> 371. The fact alone: -68/-79/-88; the new deny's draw shift: -8/+7/-1 (mixed sign at this base); net -76/-72/-89. checks failed 0 in all 9 runs. |
| 8. c/ shas Mac vs x86 | **PASS (Mac side)** | r68b built x86_64 (clang -target x86_64-apple-macos, Rosetta) vs arm64 gcc-16: emitted .c + .h byte-equal 412/412. |
| 9. all selftests | **PASS** | at 92b8abca6 and again at the moved tip 966f64adb: --selftest-notbefore, -drops, -leg, -manifest; r68a_ana.py and r68a_census.py --selftest |
| 10. the tip's move (drop list, U_SHA) | **PASS, one note** | b9559c231 holds r68a_drops.tsv (0 rows, made at U=32b8a2264, equal to U_SHA b9559c231 in emitted bytes); 78941fcc2 sets U_SHA = b9559c231 and differs from it only in that line. NEW `self_line` (utree accepts a reused r68a-U at a commit whose ONLY change from U_SHA is the job's U_SHA line naming it): drilled on real commits, WANT b9559c231: 78941fcc2 ACCEPT; 966f64adb, 32b8a2264, 92b8abca6 refuse (b9559c231 itself passes by equality first). Note: no selftest covers `self_line` (FIX-1 below). |

## Fix-read findings (PROPOSED)
- **FIX-1 (maintenance, small): `self_line` has no selftest.** It is a new acceptance path in a refusal (utree's at-U_SHA check, R-12) and
  nothing in `--selftest-manifest`/`--selftest-drops` drives it; my drill above is its only exercise. Proposed: one case
  each way (the one-line child ACCEPTED; a child with any other change REFUSED), PLAN or FIX-NOW at the kit's choice; no
  verdict depends on it tonight (utree makes r68a-U AT U_SHA when it is absent; with the per-box wtprune lines it is absent).
- **FIX-2 (process, none in code): R-12 addendum's one-line Linux command was not found in the job's code** (the report was
  not read: lane reports are denied to this round). If the report lacks it, main can run this compile-only line in its
  tree at U_SHA (build/pcrec built there), and compare with the Mac's figures (r68b build, `-o -` stdout sha256, first 16 hex):

      for p in '[^aeiou][\w.-]' '[[:alnum:]][\w\s]' '(?<![0-9])[A-Za-z]{3}'; do for a in '' --memfn=no-skip-floor; do printf '%s %s %s\n' "$(build/pcrec -p rx --features all --no-captures $a -o - --pattern "$p" | sha256sum | cut -c1-16)" "${a:-W}" "$p"; done; done

  Mac:
  `35191fe55f8dca71 W [^aeiou][\w.-]` · `9abf37ef9ca40673 --memfn=no-skip-floor [^aeiou][\w.-]` ·
  `1f3faaed08a9140f W [[:alnum:]][\w\s]` · `2651df9fbb144079 --memfn=no-skip-floor [[:alnum:]][\w\s]` ·
  `a29ee1dcd60d675d W (?<![0-9])[A-Za-z]{3}` · `a29ee1dcd60d675d --memfn=no-skip-floor (?<![0-9])[A-Za-z]{3}`
  (rows r68a_000 W/tab, r68a_016, r68a_070 an N row: H == W by design).

No fix-read finding moves an emitted byte, a match or a verdict.

## Process
Mac suite lock taken 03:20, released 03:25 (sweep, plants, detector, d27 runs inside it). x86_64 builds kept:
`x86/tree` (41d5fff76) and `x86b/tree` (92b8abca6).

### RULING (kit manager): all eight checks PASS. FIX-1 (a selftest for the U-exemption self_line) is FIX-NOW and goes to r68b.

### Addendum 3, later: FIX-3 (CONFIRMED)
self_line matched the + line only as `^+U_SHA=<sha> `, so a line carrying `; EMIT=""` or `$(...)` after the sha was accepted and run. EMIT="" would empty the drop list's emitted-bytes check. It is not reached tonight. RULING: FIX-NOW, folded into FIX-1. Match the whole line, `^\+U_SHA=<sha>( +#.*)?$` (and the - line), with the injection cases in the selftest.

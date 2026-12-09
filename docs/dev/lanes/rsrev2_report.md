# Lane rsrev2 report (2026-12-09): restart theory revision 2 (review r202's rulings)

Branch lane/rstheory, continued from 3cbda3daf. Deliverable: `docs/design/checkers_model/restart_theory.md` REVISION 2
and its instruments `docs/design/checkers_model/restart/`. This is a documents-and-instruments lane. Nothing under
src/, cli/, lib/ or memfn/src/ was touched.

## Summary

Review r202 found the restart theory SOUND IN SUBSTANCE. It ruled every RS-n finding FIX-NOW except RS-15 (DOC plus
PLAN), and it accepted R-A, an executed-C verdict. Revision 2 applies all of them.

**No theorem changed.** The brief's STOP RULE did not fire. Every fix is one of these:
- a premise stated:
  - the window premise (i), restated semantically;
  - (ii) no BOT/`\G` on a scanned machine;
  - (E) the encoding;
  - (m) the minw exit;
  - D4 per RECOVER form;
- a row or column added: the PARKED row and Lemma D (e); ADMIT's SCOPE column; the `landing` precondition;
- a statement narrowed to what was proved: "every row that WRITES a state has Dom"; Lemma D (c) applies to the entry
  only;
- an instrument corrected.

Two statements are now narrower, and the re-plan should read them:
- **Lemma D no longer says "every row pcrec emits has Dom".** The parked rows write no state. They need no Dom and
  are not shown to have it. They are sound as WALKs, by construction.
- **ADMIT's "EN or ..." clauses are, on the evidence, "s0-fresh or ...".** The EN walk's distinguishing branch has
  never run, so 3d-B keeps s0-fresh (RS-13).

What the 3d-B/3d-D re-plan gates on (the review's three):
- RS-1: the parked memchr/byte-class rows are admitted by their own row. They are not gated on s0-fresh or on the move
  length.
- RS-2: ADMIT is scoped to exact, unerased machines. The VM hybrid's erased prefilter runs the same NEXT rows, and a
  change reaching hybrid artifacts is decided separately. In particular, K < 0 is never lifted there by ADMIT.
- RS-3: on `landing` artifacts, a row must also keep "last recorded landing = match start". 3d-D's elision must check
  this.

**Instruments**, the enforced verdict:
- `rssum.py` exits non-zero on any red condition.
- Plant controls catch a disabled faithfulness gate and a theorem verdict that shares the model's source.
- `rsmut.py` shows r202's three surviving mutants (C3, T7, G1) now go RED, and the move-rule mutant A1 is caught on
  two patterns (W = 2 and W = 3). This was RUN tonight (see Bounded check).
- `rssites.py` gives a grep-generated site census, GREEN at main.
- `rsexec.py` is the executed-C verdict over four configurations. Its control was run on 3 patterns.

**OWED:** the FULL rev 2 re-run and the executed-C verdict. Both are in one queued job, `300-main-rsrev2-check`.

## Fixes

Each RS-n, and where it landed (the note's REVISION 2 table carries the same map; inline corrections are tagged
`r202 RS-n`):

| r202 | where it landed |
|---|---|
| RS-1 | 1.3 PARKED (fifth landing kind, the emitter's premise cited: `reseeds`, `cand_from_escapes`, `!start_acc`); 1.4 Lemma D (e), proved as a WALK by induction; 3.3 row `parked`; 3.4; 1.6 census rows; rscheck restart kinds `park-bounded-*`, `park-unbounded-*`, `park-none` with ADMIT premise `park`/`park_end` read from the tables |
| RS-2 | 3.3 SCOPE column (P0, unerased); 3.4 K < 0 on hybrids + which rows run on hybrids (`emit_block`'s "the VM hybrid's inlined prefilter gets it by construction"); 2 gap (1) with the population; 5.8 relabel; 6 `erased-scope`, `seeded-k-neg` |
| RS-3 | 1.1 D4 as a per-RECOVER table; 3.3 precondition `landing` |
| RS-4 | 1.1 premise (i) semantic (`pt->before = pcrec_nfa_side_reach`, SYNC demoted to P0's business), premise (ii) with the routing cite; Lemma G; Theorem 3 |
| RS-5 | 1.1 premise (E); D7; 5.3 (THEOREM verdict byte-encoding-only) |
| RS-6 | 1.3 THE MINW EXIT paragraph; Theorem 1 premise (m) |
| RS-7 | 1.3 three forms by statement order; 2 gap (2) rewritten; 5.2, 5.3; rscheck `Machine.form` (accept-first / block-first / by-class), `traj`, `obsmodes`, `obsfree` keyed on it |
| RS-8 | 5.8 relabelled; 4's pointer to 5.7 corrected (and D-2's witness coverage stated); rscheck evaluates a folded `rx_forward_accepts` body (smoke: `(?<=ab)(?=c)` lever now modelled) |
| RS-9 | 5.2 (the entry is modelled abstractly; the C runs from h) |
| RS-10 | 5.8 "artifacts" with r202's machine estimate; rscheck `mhash`; rssum counts artifacts and distinct machines, machine level per distinct machine |
| RS-11 | 5.8 marks rev 1's counts as a rev 0/rev 1 hybrid, quoting r202's full re-run; rev 2 is a FULL re-run (job); the control slice stated (`0 120 127`, rsrun's new STEP argument) |
| RS-12 | rssum exits 1 (conditions in its header and 5.9); ONE `admits()` used by the per-restart verdict and `composed_run`; plants `RSPLANT=P3`, `RSGATE=off`; composed row `ct0` (pre-K182); `rsmut.py`; 5.5/5.8 say what "ungated wrong" counts |
| RS-13 | 3.2 AS COMPUTED vs AS DEFINED; 5.8's explanation of the 3 corrected; 6 `en-or-fresh` with the PLAN and trigger |
| RS-14 | 1.6, the output of `rssites.py` at main 5f8da2315 (29 table rows in NEXT/FIRST/RECOVER/LOCATE + 10 declared anchors), exit 1 on unmapped/stale; 1.3 names the other entry sites |
| RS-15 | 3.2 charge unit (one per visited (a, b, eq) triple) + PLAN (time at the cap when EN is built) |
| RS-16 | rsgen G3 (108 W = 3 patterns); 5.1; 5.9 (A1 caught on a W = 3 pattern too, RUN) |
| RS-17 | Lemma D (b) K = maximum offset; (c) exact -B cited (facts.h:113-115), floor arithmetic corrected, "applies to the entry only"; Theorem 4 corollary; 3.3 elision row's transitive coverage |
| R-A | 5.10; `rsexec.py`, `rsexec_drv.c`, `rsexec_oracle.c` (adopted from r202's modes lens); OWED in the job |

Not changed, and why: r202 RS-9 asked only for DOC (done); modelling the handoff entry concretely is left to the
executed-C verdict, which runs the real entry.

## Bounded check

OWED: job 300-main-rsrev2-check.

It is queued with `scripts/boxqueue add` and is not to start before 2026-12-10T03:00. Its cap is 14,400 s and its
estimate 7,200 s. It runs as ONE job by the brief; its header says why it exceeds the one-hour soft limit.

The job's steps:
1. Build main 5f8da2315 by `git archive` into `$PCREC_TMPDIR/scratch/rsrev2/job/src`.
2. `rssites.py`.
3. `rsrun.py` over the FULL population: 15,328 patterns, N = 7, 16 jobs.
4. The control slice (`0 120 127`), run serially and with 16 jobs. The two summaries must match byte for byte, minus
   the trailer.
5. Plant runs P3 with the gate on and with the gate off.
6. `rssum.py --plants`.
7. `rsmut.py` (N = 6).
8. `rsexec.py` and its control.

Its outputs go to `docs/design/checkers_model/restart/out/rev2/`, which is uncommitted until the follow-up lane commits
it. The job's verdict is its exit status. Its last line is `== rsrev2 DONE 15328 VERDICT GREEN|RED`.

**Validation RUN in this lane.** These are small probes at nice 19 with at most 4 workers. Each ran on the critic
kit's binaries, built at main 34c5a3f20 (src identical to 5f8da2315).

- **`rsmut.py` at N = 6, 4 jobs, over G2+G3, under the box lock:** `== rsmut VERDICT GREEN`. Log:
  `/var/tmp/pcrec-pcrec/scratch/rsrev2/mut.log`.

  | copy | rssum exit | caught by |
  |---|---|---|
  | base | 0 (GREEN) | - |
  | C3 | 1 | ungated composed wrong 0 |
  | T7 | 1 | plant THM-MISS 0 with the gate off |
  | G1 | 1 | the gate rejected nothing; admit-UNSOUND 411,233 |
  | A1 | 1 | admit-UNSOUND 40, gated composed wrong 60, on 2 patterns: `(?<!ab)c(?:abc)*b` and `(?<!abc)a(?:bca)*c` |

- **`rscheck.py` smoke at N = 5 on 5 patterns:**
  - Forms were classified as expected: K182's `\bab(?:cab)*d` is block-first; `a*b` and `(?<!ab)a` are
    accept-first.
  - The folded `(?<=ab)(?=c)` lever artifact is modelled.
  - Parked rows were all admit-sound.
- **`rssites.py` at main:** VERDICT GREEN, 29 table rows and 10 anchors.

## Executed-C verdict

OWED: job 300-main-rsrev2-check (the `rsexec.py` stage).

The check covers every pattern of the population across 4 configurations (dflt/lever x check flags/`--features all`).
It runs every subject over {a,b,c} up to length 7 at every start, plus find-all, against libpcre2 10.46.

Its verdict is RED on any wrong line, gcc error, driver error or oracle error. A pattern pcrec refuses is counted, not
red. The output files are `out/rev2/rsexec.txt` (the tally) and `out/rsexec_wrong.txt` (every non-ok record).

Validation RUN in this lane, on 3 patterns at N = 7, 3 jobs:
- **The verdict:** GREEN. 11 artifacts ran, and 1 was refused (`(?<!ab)c(?:abc)*b` under `--engine=dfa`).
- **The control** (`RSEXEC_CTLPAT=a`): RED, with 11 of 11 artifacts wrong. This shows the comparison can fail.

## STATE AT HANDOFF

- STATE: delivered; validation OWED.
- Rulings file `docs/dev/lanes/rsrev2_rulings.md`: empty at every checkpoint. The last R-n applied is none; the
  charter is the r202 "Manager rulings" section.
- OWED RUNS: `300-main-rsrev2-check`, queued and not to start before 2026-12-10T03:00. A follow-up lane reads the
  job's exit status and `out/rev2/`, fills the note's 5.11 and this report's two OWED sections, and commits
  `out/rev2/`.
- The job reads the instruments from this worktree at run time. Do not edit `restart/*.py` before it runs, or cancel
  and re-queue it if you must.
- There were no earlier queued jobs on this worktree to cancel. The r202 coordinator's `250-crit-rstheory-sweep` ran
  from the critic scratch and is done.
- Scratch: `/var/tmp/pcrec-pcrec/scratch/rsrev2/`. It holds the job script copy, the smoke outputs, `mut/` and
  `mut.log`. The job writes `job/`.

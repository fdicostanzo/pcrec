# l2rev36 report: span_arms unit L2, design rev 3.6 (review r131 as ruled)

Lane l2rev36, opus, 2026-12-01. Branch `lane/l2rev36`, cut from main `9753d0e8f`. Text only: the one file changed is
`docs/design/span_arms.md`. Nothing was edited under `src/`, `cli/`, `lib/`, `memfn/src/` or `tests/`. The lane built
`build/pcrec` in its own worktree to run the premise test.

## STATE AT HANDOFF

OWED: none

STATE: done. Rev 3.6 is committed on `lane/l2rev36`. Rulings file `docs/dev/lanes/l2rev36_rulings.md`: empty when I
re-read it before each commit and before this report, then R-1 arrived; last R-n applied: R-1. No runs are owed. Next, as
r131 ruled: ONE readiness critic on the changed L2 text (cells, routes, census columns), then the build (the owner's go is
recorded).

PREMISE TEST: HOLDS. Command, at the base build: `build/pcrec -p rx --features all --emit-facts [FLAGS] --pattern P`, run
under `scripts/watchdog`. Output is in `$PCREC_TMPDIR/scratch/l2rev36/premise.out` and `premise2.out`.
- `qz\w*x(?=yz)`, default route: `req_whole_run` `717a`, `req_landmark_maxoff` 0, `RX_REQ_HANDOFF "0"`,
  `RX_DFA_PREFILTER "handoff"`.
- `xyz\d*(?=abcd)`, default route: `78797a`, 0, `"0"`, `"handoff"`.
- Under `--engine=vm`, both have HANDOFF `"0"`. Under `-fno-req-handoff`, both have HANDOFF `none` and `memchr`.

STOP RULE ("widening `displaces` moves a built L3 or L1 cell"): did NOT fire. This is hand-derived, not built:
- L1 has no TOP rows.
- Every BACK candidate has `K = −lg.n < 0` (its `when` needs `lg.n > 0`).
- BACK's function takes the new parameter and does not read it.

The build's identity gate is the measured confirmation.

## FINDINGS APPLIED

Each item below is marked `[r131 <ID>]` in the note. The REV 3.6 status block is at the top of the note, and a REV 3.6
block sits under §14.4 L2's heading.
- **DISPLACES-1 (RULED (c))**, in §14.3 D-4:
  - The table gains a `displaces` column. BACK's built cell is stated there, unchanged.
  - AHEAD's cell: `cand K bounded || !fwd_reentry || BACK's (1) || BACK's (2)`.
  - The column's signature widens to `displaces(w, best, set, cand, lo, hi)`.
  - The two witnesses keep today's run and handoff on the default route (premise test above). `foo\d+xy(?=zwvu)` and
    `foo\w*(?=bar)` keep theirs too.
  - Plants for the build: the cell always true (the S3455 analogue), and the bounded disjunct dropped.
- **REENTRY-2**, in §14.4 L2:
  - The REV 3.3 line is struck and corrected: on the hybrid route the prefilter's exact language does consume the
    lookahead's bytes.
  - Sites R1-R5, with cites at the base.
  - The soundness argument: lookahead bytes are tied to the match END, which the in-flight thread and the fresh match
    share. The tail cannot straddle `scan_position` in the start state. A bounded AHEAD K implies a bounded `maxw`.
  - The emulation evidence, with its red control.
  - What the build writes: the `pf_emit_handoff` header restatement, the closed pointer at the kept-hit init, and the
    `[0-9]?xyz(?=abc)` witness with its K−1 plant.
- **ROUTES-1**: every L2 census and test row names its route, and so do §14.2's three L2 cells. `(?<=foo)bar(?=baz)` is
  `foobarbaz`@−3 under `--engine=vm` and `-fno-req-handoff` only. On the default route it is `barbaz`@0.
- **EXTENT-3**:
  - D-4's table and the Feature bullet set `hi = min(lg.n + head.n, r.n)` for BACK and `tail.n`/`head.n` for AHEAD,
    never `r.n`.
  - Check cells: `req_byte` 98 under vm and `run_pin` `0:3+3` under `-fno-req-handoff`, plus a plant that keeps
    `*hi = r.n`.
- **EMPTY-4**: §14.3 D-6 names the empty-extent AHEAD population: `(?=abc)`, `a*(?=bc)`, `[a-c]?(?=qz)` and
  `(?<=foo)(?=bar)`. Their today values are measured.
- **ROWS-5**:
  - S3383 is deleted by name, and so is its `tests/ci/cloud_mech_shards.tsv` row (a second reader, found by grep).
  - S3409 is re-aimed; S3413 is reused for W-S4b (WIT flags tuple `()`).
  - S3455 is re-anchored, because the signature widening edits its anchor line. r131 had said it re-aims only on reuse;
    this lane found the call-line anchor.
  - S3480-S3484 keep their anchors and get a REACH re-run.
  - The moving [facts-look] rows and comments are named.
- **CENSUS-6**:
  - New columns: `req_landmark_maxoff`, `RX_REQ_HANDOFF`, `RX_DFA_SCAN` and `RX_REQ_RUN`.
  - Run over L3's three routes.
  - A per-route predicted-mover table.
  - Population: 410 corpus `(?=` patterns (`grep -rh --include='*.rxt' -E '^\s*pattern' tests | grep -F '(?=' | sort -u
    | wc -l`) and 5 bench patterns.
  - The STOP reading.
- **SPEC-7**: D-13's L2 row now has three sentences for `facts_listing.md` §4.1.2¶8 (cited by section), plus the
  BACK-only comment readers.
- **COVER-8**: `req_run_in_cover` is listed as a reader, with `abc(?=d)`'s predicted `@` move. It is left to the census.
- **PLAN-9**: dispositions for [L3-CONS-REENTRY], [L3-BOUNDED-RUN-REFINE] and [L3-BYTE-LANDMARK-WIN], for the manager to
  file.
- **GO-10**: §14.0 records "L2: go" verbatim and cites r131's rulings as its committed record.
- **FORM-11**: the general form (one join `side(lg) ++ consumed ++ side(rg)`). U1 is the build's own decision; U2-U4 stay
  on their triggers.
- §8's order line and §5.2's TOP row get pointers. The standing questions are answered (§14.4 L2's last bullet).

## OPEN QUESTIONS

1. DISPLACES-1 off the default route. I applied (c) as r131 spells it, "on `fwd_reentry`": under `--engine=vm` and
   `-fno-req-handoff` an unbounded AHEAD candidate displaces as BACK's does there. HAND-DERIVED consequence: under
   `--engine=vm`, `qz\w*x(?=yz)` and `xyz\d*(?=abcd)` would move from K 0 / `RX_REQ_HANDOFF "0"` to an unbounded K. That
   loses the VM attempt loop's `c − K` move and keeps only the presence stop. If "keep today's handoff" was meant on
   every route, the cell drops its `!fwd_reentry` disjunct for AHEAD. That is one word in D-4, with no BACK effect. My
   leaning: drop it. Unlike BACK, an unbounded AHEAD K has no move on ANY route, so `fwd_reentry` is not the reason
   here. RESOLVED by R-1 (manager, 2026-12-01): the disjunct is DROPPED for AHEAD (BACK unchanged), applied in D-4
   marked `[r131 DISPLACES-1, R-1]`: AHEAD's cell is `cand K bounded || (1) || (2)` on every route; the census table and
   the witness rows now expect today's run and handoff under `--engine=vm` too, with a plant that restores the disjunct;
   since AHEAD can no longer call BACK's whole function, the build factors (1)/(2) into a shared predicate and
   S3481-S3483 re-aim with it (Tests).
2. REENTRY-2 is a reading, not a proof. Two critics argued it independently, and emulation shows 0 DIFF with a red
   control. The readiness critic should check the step "the tail cannot straddle `scan_position` in the start state
   (`tail.n <= minw`)" against a pattern whose tail follows an optional part.
3. These expected values are HAND-DERIVED, not built:
   - `barbaz`@0 for `(?<=foo)bar(?=baz)` on the default route;
   - the EMPTY-4 movers;
   - `62617262617a` for W-L4;
   - the plant reds (the extent `*hi`, the cell-always-true, the K−1 re-entry);
   - `abc(?=d)`'s `@`.

   The census and the plants confirm or refute them.
4. W-S4b's WIT flags tuple `()` assumes AHEAD displaces on the default route, which it does under (c) at K 0.

## SELF-CHECK

- Cites:
  - `docs/spec` is cited by section only (`facts_listing.md` §4.1.2¶8). Plan rows are cited by tag.
  - `git diff | grep '^+' | grep -E '\.md:[0-9]|plan\.md'` prints nothing.
  - The pre-commit staged checks passed (52/0).
- Code cites were read at the base:
  - req.c:1664-1758 (`RbTopRow`, `rb_top_back`, `rb_top_back_displaces`, `rb_top`);
  - emit_dfa.c:7990-8002, :9228-9256, :9450-9456, :14178-14193, :16453-16467;
  - S3455's anchor (`SAB_BEFORE` is the `displaces` call line).
- The only file changed is `docs/design/span_arms.md`, plus this report and its history-index line.
- Every number carries its command or its source: the premise outputs (scratch), the 410/5 counts (commands above), and
  the emulation counts (r131's critic files).

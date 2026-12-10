# Findings: lens remodel (round l2build, r140)

## Findings

### REMODEL-1 (CONFIRMED by reading; doc/maintenance, nit) req.c file header still describes TOP as BACK-only
`src/facts/req.c:79-84`: "At the walk's exit TOP offers the guards still standing at the root as candidate runs
(`rb_top_rows`; span arms L3: BACK, the left guard joined to the head, a run that begins up to the declared lookbehind
length before the attempt start, its CONSUMED extent kept beside it) and drops the rest." At SUBJECT TOP has a second row
(AHEAD, `tail ++ rg`, runs reaching past the match end) and BACK's `++ rg` clause; the right guard is no longer
"dropped". The lane updated `src/facts/CLAUDE.md` and the `rb_top_rows` comment (req.c:1657-1669) but not this header
paragraph, the one a reader of the walk meets first. Fix: add "L2: AHEAD, the consumed tail joined to the right guard, a
run that ends past the match end" and drop "and drops the rest" (or say which guard nothing reads). Effort: one comment.
Blast radius: none (comment). Cite: coding.md comment hygiene (comments say what the code does).

### REMODEL-2 (CONFIRMED by reading; doc, nit) rb_top_back comment: extent "[lg.n, n)" no longer true after `++ rg`
`src/facts/req.c:1688-1700`: "The consumed extent is the head's part, `[lg.n, n)` after the join keeps the first
`PCREC_MAX_REQ_RUN_SCAN` positions". With the `++ rg` clause `r.n` grows past the head's end; the code now stores
`hi = r.n` taken BEFORE the append (req.c rb_top_back: `int hi = r.n;`). The sentence "[lg.n, n)" reads as the final n;
the last sentence ("the extent still ends at the head's") repairs it, but the first states a range the code does not
build on the `all` route. Fix: write `[lg.n, hi)`, `hi` the head's end. Same for the 4-line reflow noise in kset.c:293-297
and :359-365 (ragged short lines "claims it)," / "match consumes (an empty" left by an in-place insertion; cosmetic).
Effort: trivial. Blast: none.

### REMODEL-3 (CONFIRMED by reading; design/maintenance, low) FORM-11's stated reason is only half true: the `all` split lives INSIDE the cand functions as an if
span_arms §14.4 L2 AS BUILT says TOP stays two rows because "the rows differ in K, extent and `displaces` cell, so one
join row would carry a per-side column for each". True for BACK vs AHEAD at the K/extent/cell level. But the design's own
count is FOUR forms (`lg ++ head`, `lg ++ head ++ rg`, `tail ++ rg`, `head ++ rg`) and the code encodes the `all`
selector twice as a branch inside the two functions: `rb_top_back` (`if (root->all && root->rg.n > 0) r = rn_app(r,
root->rg)`) and `rb_top_ahead` (`const RbRun *cons = root->all ? &root->head : &root->tail;` plus `r.off = root->all ? 0 :
rn_tail_off(...)`). That is a two-arm table (all / not all) spelled as a ternary pair, the shape coding.md's "tables used as
if-chains" rule names, and `rn_app(head, rg)` appears in both rows for `all` (BACK: `lg ++ head ++ rg`; AHEAD: `head ++
rg`), differing only by the `lg` prefix and K. So the stated reason holds for the ROW split but not for "each candidate is
one join with K and extent derived": K and `hi` are hand-set per branch. Not a bug. I do not argue to merge (the cells do
differ); I argue the AS BUILT note should say the four forms are two rows x an `all` branch, so the next member (a
`lookbehind(all)`-style or E2's end-mark row, U4) finds the real count (4, not 2) when it weighs the unify-at-3 threshold
in memory `pcrec-forest-for-trees`. Effort: one sentence. Blast: none.

### REMODEL-4 (SUSPECTED; design, low) `rb_top_landmark_free` is a third copy of "does a re-entry landmark exist", beside `rb_set_bounded_landmark` and `req_k_reentry_sound`
Family: (i) `rb_set_bounded_landmark(set)` (req.c ~1725, "a byte landmark at a static bound"), (ii) `rb_top_landmark_free`
(best empty and no bounded landmark, or best unbounded vs a consumed-keeping candidate), (iii) emit_dfa.c's
`req_k_reentry_sound` (K sign) and the AHEAD cell's `c->run.off < PCREC_W_UNBOUNDED` ("bounded"). They all answer "would
the forward scan's `c - K` move survive?" from the walk side while the emitter answers it from the emitted side; the two
agree only because REENTRY-2 / SPELL-6 were argued by hand (the sabotage S3677/S3676 are the only ties). Would confirm: grep
`PCREC_W_UNBOUNDED` readers (a count) and test whether a single `pcrec_run_keeps_reentry(const RbRun*)` in facts.h, read by
the walk's AHEAD cell AND `req_k_reentry_sound`, changes any byte (none expected). Measured trigger for the unification: a
third TOP row, or a `req_k_reentry_sound` edit that has to touch the walk (U2/U3, [L3-CONS-REENTRY]/[L3-BOUNDED-RUN-REFINE],
both already filed). Cite: the filed rows cover it; no new row asked.

### REMODEL-5 (GENERAL FORM + UNLOCKS; design, note) the general form is one JOIN `side(lg) ++ consumed ++ side(rg)` with K, extent and displacement DERIVED
What it points to: a candidate is (left bytes beyond the attempt start, consumed bytes, right bytes past the match end);
K = -|left| or the consumed tail's offset; extent = the consumed part clipped to the stored bound; `displaces` = "keeps a
re-entry the consumed best had". Today's two rows hand-write each of the three. Unlocks (beyond FORM-11's U1-U4): (a) a
future E2 end-mark / `\K`-style row is one more row of the same record at no new type, which `RbCand` already pays for;
(b) the `displaces` column can become declared data (a `reentry` enum: BACK_FWD | BOUNDED | ANY) instead of two functions
sharing one predicate, which makes the S3675-S3677 plant family one row-edit each; (c) the same record serving the VM
attempt loop's lookbehind-start bound (the cross-engine payoff of pcrec-stream-manifesto-roadmap, A-REV with lookbehind
first). Measured trigger: a third TOP row proposal, or a facts-movers census showing a pattern class (counted repeat in
a lookahead body, the L1 item limit the lane found) that needs a candidate with BOTH a left and right guard of the
non-`all` kind (today dropped). Build nothing now (D77).

## PROBED-AND-HELD


- IDENTITY (a): `kit/sweep.sh base c1` over `population_unique.q.tsv` (6,554 rows): MODE facts default route 4,765 SAME /
  1,789 ERR-BOTH / 0 DIFF / 0 ERR-A / 0 ERR-B / 0 DIFFMSG; MODE c default route 4,743 SAME / 1,811 ERR-BOTH / 0 DIFF /
  0 ERR-A / 0 ERR-B. `population_poslookahead.q.tsv` (545 rows) MODE facts under `--engine=vm`: 502 SAME / 43 ERR-BOTH /
  0 other; under `-fno-req-handoff`: 502 SAME / 43 ERR-BOTH / 0 other. About 28,400 compiles. Witness length: the pool
  holds patterns with runs up to the storage bound (corpus `a{32}`-style rows included); I did not synthesise a longer
  pool; commit 1 changes no code path that depends on length (only record packing), so the 0-diff is by construction
  and by sweep. ERR-BOTH rows are corpus error tests (identical messages, no DIFFMSG).
- COMMIT-1 CODE READ (src/facts/{facts.c,facts_derive.h,req.c}, 52+/47-): every hunk is mechanical. facts.c: `top.run`,
  `top.lo`, `top.hi` replace `run`, `cons_lo`, `cons_hi` (same sinks `req_run.cons_lo/hi`). rb_top: the default is
  `{root->best, 0, root->best.n}` (was `*lo=0,*hi=best.n`); `displaces` still receives `&root->best` (the CONSUMED best,
  not the running `best`, same as before) and the candidate by pointer carrying the same lo/hi the old `clo/chi` held;
  `rn_cmp` still compares running best vs candidate runs; the assignment `best = cand` copies run+lo+hi together
  (was three assignments). `cand` is still declared outside the RB_ROW_EACH body (macro argument rule kept).
  rb_top_back returns `{r, lg.n, r.n}` = old `*lo=lg.n; *hi=r.n`, and `r.off` is set before the return as before.
  `rb_top_back_displaces` reads `c->lo < c->hi` for `lo < hi`. No behaviour change found.
- RE-ANCHORS: S3383 (the planted `if (v->runs.all && v->runs.rg.n) {...} else ...` now assigns `run->run`, `run->lo = 0`,
  `run->hi = run->run.n`: same defect, the right guard kept as consumed at reach 0), S3455 (planted line drops the
  `displaces` call, keeps `rn_cmp`: same), S3483 (`|| false` replaces the `lo<hi && off>=UNBOUNDED` clause with the new
  spelling: same). Each keeps its `.sh` intent line and adds a RE-ANCHORED comment.
- ANCHOR CHECK: `python3 -I scripts/m6read_check_sab_anchors.py` from the review tree (absolute path) at SUBJECT:
  "sabotages checked: 1448 (1510 anchor sites), all anchors resolve; runner plants 81; twins 39", exit clean; its one
  stderr line is the known TT-6 TIMEOUT_BIN note.
- HOUSE RULES (b): no side effects in the new predicates (`rb_top_ahead_when`, `rb_top_ahead_displaces`,
  `rb_top_landmark_free` are pure; `(void)w` markers present); both TOP cells are table cells, not if-chains; every
  `lb_bytes` / `fwd_reentry` comment ("read only by TOP's BACK row") is still true because AHEAD reads neither (R-1);
  emit_dfa.c:14188 and :7995 comments updated and say what the code does; facts.h:116 consumed-extent comment updated;
  grep of src/ lib/ cli/ memfn/ for "L2's clause is not here", "no rows at L1", "BACK-only", "BACK row" found only the
  accurate uses plus REMODEL-1/-2.
  accurate uses plus REMODEL-1/-2.

CRITIC COMPLETE

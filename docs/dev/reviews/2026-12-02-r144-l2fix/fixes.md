# CRITIC fixes: l2fix (r144)

## Findings

### FIXES-1 — ¶8's new parenthetical "a run too short to be listed keeps no landmark" is false for the CONSUMED run (doc, nit)
CONFIRMED by reading + compile. docs/spec/facts_listing.md §4.1.2¶8 (rewritten): "judged ... against the run it would
replace: the consumed part's run, or a lookbehind run already chosen over it, if that run is listed (a run too short to
be listed keeps no landmark)". The code (`rb_top_judged`, req.c:1828-1831) falls back to the CONSUMED best whatever its
length, and a one-byte consumed run DOES keep a landmark: `q\w*(?=bar)` lists no run, `req_byte` 113 (`q`) at K 0, on
default and `--engine=vm` (reviewed and subject alike) — the unbounded `bar` is refused because `q` is a landmark. A
reader applying the parenthetical to "the consumed part's run" predicts `626172`. The paragraph's later sentence ("one
that is not listed ... is not empty") rescues the careful reader, but the two sentences now pull in opposite directions.
The parenthetical is true only of a LOOKBEHIND run (its bytes never join the set, so an unlisted one keeps nothing).
Fix: "a lookbehind run too short to be listed keeps no landmark" + `q\w*(?=bar)` as the contrasting example. Effort XS.
Blast radius: spec text only (D27 authors read it; l2_promise.tsv's cells were judged against it).

### FIXES-2 — the ¶8 sentences written for the D27 SPEC-SILENT items have no detecting cell; their six SILENT cells stayed SILENT (coverage)
CONFIRMED by grep. The r140 ruling: "its 73 SPEC-SILENT items become spec text where cheap (where the run stops for
`ba.`/`baz*`/`ba{2}z`; when the extension is declined)". The fix-up wrote that text (facts_listing.md §4.1.2¶8: "STOPS at
the body's first repeat ...", "A position of more than 128 bytes stops it ...", "The lookahead's bytes join only where
the lookahead stands at the end of every match ..." with `bar(?=baz*)`, `bar(?=ba{2}z)`, `bar(?=ba.)`,
`bar(?=ba(?:z|q))`, `barbaz{2}`, `bar(?=baz)x?`, `x{0,2}bar(?=baz)(?:xx)?`, `(?:bar(?=baz))+`, `(?:bar(?=baz)|bar)`), but
NONE of those examples is a [facts-look] cell (`grep -cF` over tests/codegen/run_facts_checks.sh: 0 each) or an .rxt
`pattern` line, and the D27 cells that observe exactly these — L2-073 (`x{0,2}bar(?=baz)(?:xx)?`), L2-182
(`(?:bar(?=baz)|bar)`), L2-186 (`(?:bar(?=baz))+`), L2-192 (`bar(?=ba.)`), L2-194 (`bar(?=ba{2}z)`), L2-195
(`bar(?=baz*)`) — still read `SILENT` (observe only, never red). Today's observations match the new text on every route
(my compiles: `6261726261`, `62617262`, `6261726261[717a]`, `626172` x4; `-fno-req-handoff` `626172`), so nothing is
wrong NOW; but a later unit that lets a lookahead body run through a repeat, or lets an optional tail keep the lookahead's
bytes (answer-class where unsound: `(?:bar(?=baz)|bar)` stating `62617262617a` would answer no match on `barx`, which
libpcre2 matches at 0-3), would pass every check. The
contract sentences are new in THIS fix-up, so their witness belongs to it. Fix: re-judge the six SILENT cells to the
quoted sentence (the d27_l2 CLAUDE.md's `# RE-JUDGED` form) and/or add the nine examples as [facts-look] rows. Effort XS.
Blast radius: tests only.

### FIXES-3 — ¶8's "only where a `handoff` row may take the run, the one reader that pays" is a ROUTE-FLAG test, not a per-artifact one; on the default route the run extends where no handoff row applies and the emitted pre-check reads it (doc; speed SUSPECTED, unmeasured)
CONFIRMED (stamps), against ruling R-3's wording only as the SPEC states it. R-3 asked for "an accessor reading
ReqWalkParams.handoff", and the code does exactly that (`rb_top_rg`, req.c:1709-1712; facts.c:262-263
`.handoff = !PCREC_NO_REQ_HANDOFF`) — compliant. But the new spec sentence (facts_listing.md §4.1.2¶8: "It extends there
only where a `handoff` row may take the run, the one reader that pays for the lookahead's bytes") and the req.c comment
("A run reaching past the match end pays only through a handoff scan") read as a per-artifact fact, and they are not:
default route, `kit/stamps.sh subject 'PAT'`:
  `\w+bar(?=baz)`        REQ_RUN `[30-3941-5a5f61-7a]62617262617a@6`, REQ_WHY `emitted`, REQ_HANDOFF `none`, DFA_PREFILTER byte-class
  `(?:a|bc)*bar(?=baz)`   REQ_RUN `62617262617a@5`, `emitted`, HANDOFF `none` (main: `626172@0`)
  `[^@ ]+@x(?=yz)`        REQ_RUN `4078797a@3`, `emitted`, HANDOFF `none` (main: `4078@0`)
(§2.41¶8c: "A VM hybrid and a DFA artifact do not take the [unbounded] row".) No handoff row takes these runs, yet they
extend and the emitted pre-check scans the longer needle (and its `@` index moves) — the very "elsewhere" R-3's
rationale (x1.26-1.29 on a dense subject under the flag) names. Answers agree (pre-check needles are sound). Whether
this costs is unmeasured here (no timing run; the lane's RESEED measurement covered the 16 `handoff` movers and the
flag, not the `emitted`-pre-check / HANDOFF-`none` class); it is the default route, which R-2 accepted as a trade.
Fix: DOC — say "only where the `handoff` rows are not denied (`-fno-req-handoff`)", and drop "the one reader that pays"
(the pre-check reads it on every artifact that emits one). PLAN (optional, D77): if a measurement shows the emitted
pre-check paying on that class, the general form is the per-artifact fact "a handoff row will take this run" — which
the facts layer cannot know (gen decides the handoff after the walk), so it would need the run's two variants
carried to gen, not a facts-side guess. Trigger: an instruction-count cell on `(?:a|bc)*bar(?=baz)` default, dense
`bar`-without-`baz` subject, main vs subject. Effort XS (doc). Blast radius: spec text + one comment.

### FIXES-4 — tuning §2.35¶1a: "A pattern whose prefilter becomes `handoff` therefore reads `adaptive-dense`" omits rows 1-3 (doc, nit)
CONFIRMED (stamps). The table is first-match; rows 1-3 (`exact`, `clamped`, `anchored`) win before row 4. Subject,
default route: `x{1,5}bar(?=baz)` — `RX_DFA_PREFILTER "handoff"`, `RX_VM_RESEED "clamped"` (an L2 mover-shape: its run is
`7862617262617a`, handoff 4). The sentence as written predicts `adaptive-dense`. The RESEED-1 doc ruling asked the flip
to be stated where the stamp is documented; it is, but as an unconditional. Fix: "...therefore reads `adaptive-dense`
where row 4 is reached (no row 1-3 applies)". Effort XS. Blast radius: spec text only.

### FIXES-5 — SIBLING OF A FAMILY: `rb_top_rg` and `rb_top_judged` are TOP's 2nd/3rd "view" accessors, and `ReqWalkParams` now carries TWO route booleans from ONE flag (design, NOTED; D77)
SUSPECTED as a design smell, nothing wrong today. TOP's rows now read their inputs through derived views, each added by
one review: `rb_top_landmark_free` (r66/r131), `rb_top_judged` (r140 MOVERS-1 + R-1), `rb_top_rg` (R-3); and the walk's
route facts are `fwd_reentry` (= `!NO_REQ_HANDOFF && (engine != VM || FORCE_PREFILTER)`, facts.c:259-261) and the new
`handoff` (= `!NO_REQ_HANDOFF`, facts.c:263) — `fwd_reentry` implies `handoff`, both copied field-by-field into `RbWalk`
(req.c:317-320, 1873-1874). That is three members of "what TOP may read on this route" (forest-for-trees threshold).
GENERAL FORM: one route record handed to the walk, `{ handoff_rows, fwd_reentry }` derived in one place from the
options (or one enum of route classes: none / attempt-loop only / forward scan), and TOP's per-row cells reading a
single "TOP input view" struct `{ rg (route-gated), judged best (floor-gated), set }` built once per `rb_top` iteration,
so a row's cell signature stops growing a parameter per review. UNLOCKS: REMODEL-5's declared `displaces` (a reentry
enum column) becomes a one-row edit; FIXES-3's per-artifact "a handoff row will take this run" would be one more field
of the same record rather than a fourth boolean. TRIGGER: a third route boolean, a third TOP row, or FIXES-3's
measurement asking for the per-artifact form. Effort S. Not a landing blocker.

MOVERS-1 DEFECT CLASS (a combining table's guard judging the table's INPUT instead of its running state), grep count:
`RB_ROW_EACH` (the one combining-table walker) has 1 user, `rb_top` (req.c:1843) — fixed here; the other "best of"
folds in req.c (`rn_better` at req.c:843, 844, 897) are unguarded (no per-row admission cell), so the class cannot occur
there. Sibling sites with the defect: 0.

## PROBED-AND-HELD


RULING BY RULING (evidence; reviewed = fa39cf2c7, subject = 1e48fd96c):
- MOVERS-1: DONE. `rb_top` passes `rb_top_judged(root, &best.run)` (req.c:1845). Facts sweep reviewed->subject over the
  whole population (6,562 rows, default; 6,145 SAME / 415 ERR-BOTH, the corpus's error rows, 0 DIFFMSG) moves exactly 2
  rows, both `(?<=foo)\w*(?=bar)` (byte; byte+vm): `626172` unbounded -> `666f6f` K -3. `--engine=vm` over the 551
  lookahead rows: 535 SAME / 14 ERR-BOTH / 2 DIFF (the same pattern). Plant S3713 red on its two [facts-look] cells.
- R-1 (floor): DONE, boundary exact. BACK run under 16 bits does not block AHEAD, at/over 16 does (default and vm):
  `f` (8) -> `626172` unbounded; `fo` (16) -> `666f` -2; `[ab]c` (15) -> `626172`; `[ab]cd` (23) -> `[6162]6364` -3;
  `[a-z]o` (11) -> `626172`; `(?i)fo` (14) -> `424152/dfdfdf`; `(?i)foo` (21) -> `464f4f/dfdfdf` -3; `\d\d` (10) ->
  `626172`; utf8 `(?<=é)` (one character, two bytes, 16) -> `c3a9` -2. Plant S3715 red on `(?<=f)\w*(?=bar)`.
  The fallback is always the consumed best, so a one-byte CONSUMED run still blocks (`q\w*(?=bar)`: none, byte `q`) — see
  FIXES-1 for the spec sentence. BACK-then-AHEAD generator (8 lookbehinds x 8 middles x 6 lookaheads = 384 patterns x
  default/vm): 24 movers, ALL of the predicted class (a listed bounded BACK run kept against an unbounded AHEAD), 0
  others.
- RESEED-1 doc: DONE (tuning §2.35¶1a; span_arms AS BUILT; S495/S605/S609 and run_codegen_tests.sh/cand_oracle comments
  restate which stamp moved). ` (?=the)` -e utf8: main `memchr`/`adaptive`, subject `handoff`/`adaptive-dense`, subject
  `-fno-req-handoff` back to main's. One overstatement: FIXES-4. The 2% STOP gate became R-2/R-3 (manager's own
  rulings; not re-measured here, no timing runs).
- CHECK-2: DONE. `\d*xyz(?=abcd)` cells (default + vm) in [facts-look]; spanarms.rxt blocks; S3483 comment names it.
- CHECK-3: DONE and equivalent. `hi` clip removed (`rn_app` only appends); the `all` branch folded to `tail ++ rg` at
  `rn_tail_off`. Equivalence on an `all` root at/past PCREC_MAX_REQ_RUN_SCAN (32): at the bound neither head nor tail
  takes an `rg` position, both are consumed runs <= the consumed best under `rn_cmp` (and BACK, if it displaced, beat
  that best), so neither displaces. Probed: 36/38-byte literals with a rare byte at the head or the tail end, with
  lookbehind `xyz`/`x`/`[xy]`, `(?i)`, `a{33}(?=b)`, `...{31}(?=QR)` (one rg byte fits): reviewed == subject on default
  and vm, 16/16. The population sweeps (0 unexpected movers) cover the rest.
- CHECK-4: DONE. `ab\d?c(?=de)` [facts-look] cells (`636465`, K 3) + spanarms.rxt answer blocks (default + vm);
  narrower plant S3714 red on [facts-look] (`61626465`) and WRONG ANSWERS confirmed through kit/tri.sh on
  `abcde`/`xabcde`/`ab1cde` (plant nomatch, libpcre2 0-3 / 1-4 / 0-4) — so its harness detector has a real target.
- REMODEL-1/2: DONE (req.c file header names AHEAD; `rb_top_back`'s `[lg.n, hi)`; kset.c:293-297/359-363 reflowed).
- D27 re-judge + ¶8 rewrite: DONE. L2-056/057/058 re-judged with `# RE-JUDGED` lines on the second disjunct
  (`x*bar(?=baz)` example in ¶8); L2-023/036/261 re-judged on R-3; `l2_check.py --pcrec <subject>`: PASS=463
  SPEC-SILENT=73 total=536, rc 0. SILENT items turned into spec text: yes; their cells/witnesses: FIXES-2.
- R-3: DONE as ruled (`rb_top_rg` reads `ReqWalkParams.handoff`; BACK's `++ rg` and AHEAD's `when`/join both through it).
  Spot: `(?<=fo)\w*(?=bar)` `-fno-req-handoff --engine=vm`: reviewed `626172`, subject `666f` = main `666f`. Spec
  wording: FIXES-3. (The full no-handoff identity sweep is lens `gate`'s.)

ANSWERS (libpcre2 10.46, kit/pcre2_oracle; my harness compiles each (pattern, route) once with --emit-main, startpos
patched as kit/tri.sh does, then runs every crafted subject x starts {0,1,2,mid,len-1,len} — all starts for len <= 3;
subjects: the pattern's literals at offsets 0..8, every pair/triple of them with fillers, dense near-misses, random
strings over the literal alphabet + `-x1\n `, one long repeat (literal+`-`)x30):
- kit/population_poslookahead.q.tsv: 551 rows (536 compiled, 15 refused on every route), routes default, `--engine=vm`,
  `--engine=vm -fprefilter`, `-fno-req-handoff`: 1,504,638 cells, 0 DIFF except (a) 162 cells where libpcre2 itself is
  `inconclusive -52` (recursion limit; `((?<=(?2)))(a(?=(?1)))`, `((?<=(?2))a)(b(?=(?1)))`) and (b) 2,820 GCCFAIL cells
  on `^a(?=${v})bc$` (a template row, gcc cannot build it on any route; not L2). Control: plant S3714 on
  `ab\d?c(?=de)` -> 3 DIFF (harness reaches).
- the 8 rows new since r140: 31,145 cells (5 routes incl. `-fno-req-handoff --engine=vm`), 0 DIFF.
- the r140 witnesses `(?<=foo)\w*(?=bar)`, `(?<=f)\w*(?=bar)`, `\d*xyz(?=abcd)`, `ab\d?c(?=de)`, `x*bar(?=baz)`: 18,945
  cells (5 routes), 0 DIFF.
- the 12 generator movers (MOVERS-1 class, e.g. `(?<=fo)x*(?=bar|baz)`, `(?<=[ab]cd)\w*(?=bar)`): 63,420 cells
  (4 routes), 0 DIFF. R-1 boundary set (11 patterns incl. caseless and utf8 `(?<=é)`): 49,870 cells (5 routes), 0 DIFF.
- MIN/MAX witness length: subject 0 .. 650 bytes (population), 0 .. 123 (witnesses); pattern 2 .. ~1,900 bytes (the
  (?x) inline-C scanner row, lits capped at 12, 17,046 cells).
- Plants: S3713 / S3714 / S3715 each red on its named [facts-look] cells (run_facts_checks.sh, rc 1); unplanted control
  (review tree) PASS 121 cells, rc 0.
- Compile spend: about 19,800 (sweeps 14,248; differential ~2,450; generator facts 1,536; D27 check; probes).
CRITIC COMPLETE

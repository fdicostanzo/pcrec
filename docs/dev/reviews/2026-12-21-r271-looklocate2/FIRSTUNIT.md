# CRITIC FIRSTUNIT: looklocate2 (r271)

## Dispositions checked

- F2: FIXED. RM keeps the option prediction as a row; the span unit deletes it and declares the VM movers. A prototype with exactly those rows is byte-identical (see PROBED-AND-HELD).
- F3: FIXED in substance. Two whole candidates with the lookahead part judged inside each reproduce today's rb_top. The one-line description of the carried judgement is loose (FIRSTUNIT-1).
- F5: FIXED. Question 6 constraints 1-4 carry the stage, the NEXT cycle, the deny-mask ban and the per-attempt rule.
- F6: PARTLY. S4 is SHARED and S4b names the fresh-start half. The site map misses a second hand spelling of S4 (FIRSTUNIT-2).
- F7: FIXED. Question 5: census (step 0), then RM, then the span unit.
- F20: FIXED. A command plus 24 rows; the list equals kit/anchor_map.txt (25 rows) once S3382, which the note adds by hand, is counted. Rows to retire are named. Tool remark in FIRSTUNIT-5.
- F21: FIXED. The census is the rule forced open, on T's own corpus; no `-fno-req-handoff` count is left as a census.
- F22: FIXED. Row S2b. `.handoff` reads only the deny, and it is the same for both candidates (facts.c:283-288).

## Findings

### FIRSTUNIT-1: the carried judgement is not a property of "the consumed part" alone
CONFIRMED. Severity: design (wording that misleads the build). Does NOT block acceptance: RM's identity gate catches it.
Where: "Remodels that land first", row "what changes shape", `today's judgement "the consumed part has a landmark to keep"`.
Today's test, `rb_top_landmark_free` (src/facts/req.c:1797-1801), also reads the WIDE candidate's own consumed extent: a consumed best at an UNBOUNDED K may be displaced only by a candidate with `lo < hi`.
Command: prototype RM with the judgement read as "a consumed run, or a bounded necessary byte, exists", against T (`FIRSTUNIT/cmpcc.py`, `cmpc.py`). Expected 0 differences; observed 3 corpus patterns in byte mode (`(?<=ab)a+b`, `(?<=b)a+(?<=ba)c`, `(?<=xyz)a+xyz`), and 9 byte / 12 utf8 with my 1,008 generated patterns added.
Fix: say "the answer of `rb_top_landmark_free` for BACK's own candidate, evaluated in the walk before AHEAD is judged".

### FIRSTUNIT-2: RM part (3) gives S4 one caller, and misses S4's second hand spelling
CONFIRMED by reading. Severity: maintenance. Does NOT block acceptance.
Where: RM part (3) "so the choice and NEXT ask one function"; "deletes: the private copy of S4's predicate"; site map S4.
(a) In RM the choice's rows are today's option prediction, so it asks neither "primed" nor S4. After RM only NEXT (`pf_handoff_applies`, src/gen/emit_dfa.c:10428) calls the moved function. The second caller comes with the span unit. In RM this is a move, not a deletion.
(b) `pf_emit_handoff`, src/gen/emit_dfa.c:8958, spells the same test by hand: `if (pcrec_bound_negative(kb) && !pcrec_dfa_primed(f->d))` then an internal error. The note names only the function and `pf_handoff_applies`. This is the copy worth deleting, and folding it is a no-mover.
Fix: add 8958 to S4's row and have RM fold it into the shared predicate (that is part (3)'s real deletion). State that the choice becomes a caller only at the span unit, or move part (3) there.

### FIRSTUNIT-3: the deletion ledger gives `rb_top_back_displaces` to the wrong unit
CONFIRMED by reading. Severity: doc. Does NOT block acceptance.
Where: RM "deletes: `fwd_reentry` as a walk parameter (its fields in facts_derive.h and `RbWalk`)", against "What the span unit then does, and deletes: ... `rb_top_back_displaces`", "What is deleted", and the appendix ("BACK's `displaces` cell leaves with the span unit").
The body of that function is `!w->fwd_reentry || rb_top_landmark_free(...)` (req.c:1816-1820). It cannot outlive the field RM deletes, and when BACK is admitted in one pass and refused in the other its cell is no longer a rule. Its clause `!fwd_reentry` becomes the choice's row; its other clause becomes the carried judgement.
`rb_top_landmark_free` itself survives BOTH units, since AHEAD's cell calls it (req.c:1834-1835). So S3481-S3483 are re-aimed at AHEAD, not retired.
Fix: move `rb_top_back_displaces` to RM's deletions; the span unit deletes the prediction row and the carried judgement.

### FIRSTUNIT-4: "--emit-facts unchanged" fixes three things the note does not state
CONFIRMED by reading. Severity: design (a constraint for decision 1). Does NOT block acceptance.
Where: question 6's constraints; RM's gate; the appendix row "the choice (new, src/facts)".
The listing prints each fact's epoch and owner file (src/dump/facts_dump.c, `fd_hook`, cells 3 and 8), and `why`. So in a no-mover RM: (1) `req_whole_run` stays epoch E2, and the "asked too early" refusal must be a guard inside the derivation, as `pcrec_never_matches` has, not a new epoch; (2) its owner stays src/facts/req.c, so the table lives there or the owner cell moves; (3) the walk's private result must also keep the NEVER bit (`why` = `dead`) and the restored arms (`why` = `harness:...`), which "run, bound, consumed extent" leaves out. All four walk facts are stored in one step today (facts.c:297-343).
Fix: one constraint line with these three.

### FIRSTUNIT-5: two small text points
CONFIRMED. Severity: doc. Does NOT block acceptance.
(a) Constraint 5 ("Compound artifacts share a pattern's facts between parts ... not traced here") can be closed. Each part is compiled by its own `pcrec_compile_driver` call (src/core/compound.c:85), with its own context, Job and facts record. Nothing is shared.
(b) The binding-check command reads only a row's first file, so S3382 is added by hand. `scripts/anchor_map.py`, already in T, reads every file/anchor pair and prints S3382 itself (kit/anchor_map.txt is its output). Fix: cite that script.

## PROBED-AND-HELD

Method: a working prototype of RM on both trees (`FIRSTUNIT/patch.py`; compiled with gcc directly, no make). The walk returns BACK-refused and BACK-admitted candidates and BACK's judgement; the run is chosen only when the run fact is asked, by today's option prediction; asking for the run while the route has a DFA scan and `dfa.n <= 0` is an internal error. It re-runs the walk instead of storing the candidates, so it does not test storage. Compared against the stock compiler: exit status, the C text, and `--emit-facts`.
- IDENTITY HELD. T: 7,239 patterns (6,231 distinct corpus patterns plus 1,008 generated lookbehind shapes) x 9 configurations: byte, utf8, `--engine=vm`, `--engine=dfa`, `--engine=vm -fprefilter`, `-fno-req-handoff`, `-fno-req-run`, `-fno-req-byte`, utf8 `-fno-req-run-fold`. 0 differences in the C and 0 in `--emit-facts`. Unit 4's tree: 7,269 patterns x the same 9, 0 and 0, so `landmark_ctx` follows the choice. About 6,700 compile in most configurations; `--engine=dfa` about 4,340. Not run: the harness's restored walk arms, the 30% table.
- CONTROL: always taking the wide candidate where a re-entry is possible gives 276 differing patterns in byte mode, and 0 under `--engine=vm`, as expected.
- NOTHING ASKS EARLY: the internal error never fired in those runs, nor in `--emit-ir` over T's pattern list (2,332 listings, 0 differences). gdb on five patterns: the first ask is the scan-edge pass for `(?<=qz)e`; the prologue at emission for `^(?<=qz)e` (attempt engine) and for `((?<=qz)e)\1` (VM, no prefilter).
- The never-matches rewrite of the engine verdict (compile.c:3594-3600) comes before the first ask on `(a)\b(b)` and `(?<=foo)(a)\b(bar)`, so it does not split the choice there.
- "The walk's other facts do not depend on the choice": held by reading (`rb_top` writes only the run) and by the identity above.
- AHEAD, the listing floor, the denied and empty paths: inside the identity runs. The floor may stay where it is, applied to the chosen run.
- RM brings in no feature behaviour. Its only ahead-of-need part is (3), FIRSTUNIT-2.
- After RM the span unit keeps the shape (two candidates, one table). It changes rows and drops the carried judgement; it does not reopen the walk's return.
- Disclosure: my first directory listing showed file names (no contents) under `.coord/`.

## End

CRITIC COMPLETE

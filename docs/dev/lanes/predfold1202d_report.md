# Lane predfold1202d: source-terms-diagnostics, `eval` into `pcrec`, every's `?:` item line, history lines (2026-12-02)

Branch `lane/predfold1202d`, cut from `lane/pred-rev28` at 195549592. Opus. Design only: nothing under src/ cli/ lib/
memfn/ tests/ scripts/ was edited.

## STATE AT HANDOFF

- STATE: done. Items 1 to 4 are folded, both manager readings are tested, and the evidence model and plants are
  committed.
- First pass: STOPPED on the premise test (commit d5bbb0443, the earlier version of this report). The manager's R-1
  re-worded the premise and restarted the lane. Rulings file `docs/dev/lanes/predfold1202d_rulings.md`: R-1 only,
  re-read before each commit and before this report. Last R-n applied: R-1.
- Premise as re-worded (R-1), checked at 195549592:
  - pred_doc_lint: "checks passed 12577, failed 1", the one failure being
    `L5 ... COND-FAMILY.md:15049: record tags: core/principles/source-terms-diagnostics names no piece`.
  - predfold1202c_model: "5 checks, 2 failed (SUCC1202C, DOMAIN1202C)".
  - Both hold as R-1 states them. Bisected: with only the record file at 41c4fe113, the same model gives
    "5 checks, 0 failed".
- Final verdicts:
  - `predfold1202d_model: 8 checks, 0 failed` (exit 0).
  - Plants s1..s8: each fails exactly its own check (exit 1).
  - pred_doc_lint: "checks passed 12620, failed 0". The L5 failure is cleared by item 1. WARN L7: parked.md is over
    its soft cap, as before.
  - `make -s test-plan-lint` and `make -s test-doc-lint` are green (rc 0).
  - The carried blocks checker: "8 checks, 0 failed; plants 8/8 caught; OK".
- Declared reds: predfold1202c_model now ends "5 checks, 3 failed (SUCC1202C, MODULE1202C, BLOCKS1202C)". All 36
  differing lines are declared by their own text in `predfold1202d_succ_decl.tsv`. The FAIL lines and their causes:
  - `FAIL SUCC1202C: 39 differing, 13 undeclared, 7 declared but not seen (its reds: SUCC142, DOMAIN142, BLOCKS142)`.
    The chain below moves by three things:
    - the added every line (predfix141's ANSWERS141 counts it as NEW);
    - the M-6 entry's word form, which the older extractors still cannot read (predfix141's CITES141, "1 without
      words");
    - one more entry read with words (QUOTES142's count).
  - `FAIL MODULE1202C: ['census.tsv differs from a re-run', 'R2: 1 answer lines moved']`. Two causes:
    - the census of math/assert/json moves only in core_details.md pcrec-member (1 -> 4): the statements history
      line names `pcrec.eval` "with `pcrec.math`, `pcrec.assert`, `pcrec.json`";
    - the one answer line R2 sees is the line ADDED by item 3. No existing line moved.
  - `FAIL BLOCKS1202C: blocks_check exit 1`: C4 fails on the new principle piece. The carried table covers it
    (BLOCKS1202D).
  - DOMAIN1202C, red at launch, is GREEN again: both new RULING entries are cited, so its extractor adds 0.
- Next: the manager reviews and merges.

OWED: none

## RULINGS FOLDED

- **source-terms-diagnostics** (record "2026-12-02 OWNER RULING — source-terms-diagnostics: agree"; his words,
  verbatim: "source-terms-diagnostics: agree").
  - NEW principle piece core/principles/source-terms-diagnostics in core.md, `ruled 2026-12-02`, after one-scope.
    - It quotes the asked statement and its three points as the record has them. PRINCIPLE1202D reads seven parts
      from the record entry and finds each one in the piece.
    - Point 1 ("ORIGIN SURVIVES EVERY REWRITE ... sent to main as a graph-form requirement") is stated as "a
      requirement on main's graph form, main's to build, not a rule of this language". The details entry names
      P-79 (docs/dev/pred/to_main.md) and [GRAPH-FORM].
    - Points 2 and 3: "a direction: "the message wording settled at build"".
  - core_details entry:
    - his concern, verbatim, as a `(class: DISCUSSION, a concern)` item citing "2026-12-02 OWNER — diagnostics must
      speak the source (concern); asked as source-terms-diagnostics";
    - the ruling item;
    - two readings, both SUPPORTED by the record.
  - Linked from core/diagnostics/errors (a new `see:` line) and core/diagnostics/warnings (its `see:` line).
    - `see:` rather than `by:`: both pieces were decided before the principle (the r141 C13 precedent).
    - The ruling is cited at both pieces' `rulings:` (its tags), plus a history line at each.
  - To stay under the L7 40-line cap, the errors piece's UNDER CONSTRUCTION bullet was joined onto one line (layout
    only).
  - The check of every existing diagnostic piece against the principle (report only, no meaning changed) is under
    WHAT MOVED.
- **zero-count-accept** (record "2026-12-02 OWNER RULING (on main's side, via M-6) — zero-count-accept: width;
  zero-count-lookbehind CLOSED by it").
  - Cited at both its tags with his words as the widened extractor reads them: "zero-count-accept: a 0 width section
    ... effectively ac ?", then "zero-count-accept: width", then "And let predicate know".
  - History lines only (item 4):
    - core/holes/count: a filled 0 is a written 0 (`x{0}`), accepted by width; zero-count-lookbehind is closed with
      no rule of ours.
    - core/principles/meaning-not-spelling: the withdrawn lean is not needed.
  - No base sentence moved (HISTORY1202D: the pieces are byte-identical to 195549592).
- **`eval` into `pcrec`** (MANAGER SETTLED, record "2026-12-02 MANAGER — predfold1202c merged; `eval` settled into
  `pcrec`"). Done as predfold1202c did math/assert/json:
  - `module: eval` -> `module: pcrec.eval`;
  - the statement's "a named module" -> "the explicit module `pcrec.eval`";
  - the bullet names `pcrec.eval` (`eval` under `{*} := pcrec`);
  - the library header: "`pcrec.eval` the same ... settled by the manager from the same ruling" (it was "`eval` its
    own module");
  - core/operators/statements and core/modules/default-set each gain a clause;
  - history lines at lib/builtin/eval, core/modules/default-set and core/operators/statements.
- **Queued with it: r142 GENFORM-7's last bullet** (`every`'s item-form `?:` equivalence). The run supports it, so it
  is written: a bullet plus the line "The item form, `?:`" in lib/counting/every (see MANAGER READINGS TESTED and
  ANSWERS CHANGED).
- **The sequence mark reopened** (record "2026-12-02 OWNER — "It's fine" (the join observation); the sequence mark
  reopened (OPEN, no decision)"). A history line only, at core/patterns/sequence: the join answer is accepted; `...`
  stays in force until he decides; slug sequence-mark is left as an owner question. Not ruled, so nothing applied.

## MANAGER READINGS TESTED

- **(R1)** Can-never-match at a sequence join is the emptiness of the joined automaton. Where a side is not regular,
  the compiler may not decide, and no warning is given.
  - Verdict: SUPPORTED as consistent with core.md's `pcrec.match.never` row, with one TENSION reported.
  - Runs (JOIN1202D):
    - The record's runs reproduce: `(?:a(?=b))(?:c)` gives "([False], None, [])"; `(?:\d+)(?:(?<=5)x)` gives
      "([True], ('25x', 4), [('15x', 0), ('5x', 8)])".
    - The concern's `/a(?=b)/ & /[a-z]+/ ... /c/`, through libpcre2 with the right side checked on the left's
      stretch, matches on none of `ac`, `abc`, `xac abc`, `ac abc ac`. A alone on `ab ac` gives [(0, 1)].
    - Over every string to length 6 on `a`, `b`, `c`, `x` (5461 strings), three patterns match nowhere: the regular
      join, `(?:(\w+)\1(?=b))(?:c)` (a backreference side), and that side's regular over-approximation
      `(?:\w+\w+(?=b))(?:c)`. So a non-regular side does not by itself stop the decision, and "may not decide" (not
      "cannot") is the right word.
  - Consistency:
    - The `pcrec.match.never` row says "ONE warning for every piece known at compile time never to match". An
      undecided join is not known, so no warning is consistent.
    - TENSION: core/holes/pattern says, unqualified, "one that can never hold beside its neighbour draws the
      can-never-match warning". Under R1 that holds only where the compiler decides it. Reported, not changed (a
      manager form call).
  - The emptiness-of-the-automaton half is untestable by run: no automaton is built here, and the pool is finite.
- **(R2)** `eval` moving changes no printed answer: SUPPORTED.
  - EVAL1202D compares answer lines at 195549592 and now:
    - "core.md: 632 answer lines at 195549592, 632 now, 0 differing";
    - "library.md: 110 ..., 111 now, 1 differing", the one line being item 3's ADDED every line;
    - "parked.md: 1 ..., 0 differing".
  - No printed program names `eval` (census answer-line 0 at both revisions).
- **Item 3** (not a reading, a run): every's item form with `?:` equals `every`.
  - EVERY1202D runs `every` by its definition (a hand enumerator of PCRE's path order, the first path whose every
    SETTING is in S) against the item form `/(?:(?<d>\d)?${(d ?: S)},)+/` through libpcre2 (per-pass marker; absent =
    some member of d's domain in S).
  - Over every string to length 6 on `7`, `1`, `,`, `x`, in four loop shapes:
    - S = "7" and S = <5: 0 differing (8 runs of 5461 strings).
    - S = "x" (the domain meets it nowhere): 4368 and 1485 differing on the two optional shapes. On `,` the item form
      FAILS and every HOLDS.
  - The piece states this limit.

## ANSWERS CHANGED

None moved. One answer line ADDED in lib/counting/every:
"The item form, `?:`: WHOLE `7,7,` HOLDS, `7,,` HOLDS, `7,1,` FAILS, `,` HOLDS / SEARCHED `1, 7,,` `,`@1 / FIND-ALL
`7,, 7,1, 7,7,` [`7,,`@0, `7,`@4, `,`@7, `7,7,`@9] (`/(?:(?<d>\d)?${(d ?: "7")},)+/`)".

It is computed through libpcre2 and equals both `every` by its definition and the existing "Every setting" line.

## WHAT MOVED

- core.md:
  - the new principle piece;
  - a `see:` line on core/diagnostics/errors (and its UNDER CONSTRUCTION bullet joined onto one line);
  - the `see:` of core/diagnostics/warnings;
  - `pcrec.eval` clauses in core/operators/statements and core/modules/default-set.
- library.md: the header's home statement; lib/builtin/eval (statement, `module:`, bullet); lib/counting/every (a
  bullet and a line).
- Details:
  - core_details: the new entry, five ruling items (by the widened extractor), and history lines at errors,
    warnings, holes/count, meaning-not-spelling, patterns/sequence, default-set and statements;
  - library_details: history lines at eval and every.
- docs/dev/pred/building_blocks.md: a CARRIED paragraph. The data is now `predfold1202d_evidence/blocks/`: the new
  principle piece is in compile-error-refusal and warning-framework, and the eval noblock row names `pcrec.eval`. No
  block, edge or category moved.
- `eval` census (`predfold1202d_evidence/census.tsv`, 195549592 -> tip):
  - library.md: `module: eval` 1 -> 0, `module: pcrec.eval` 0 -> 1, "`eval` its own module" 1 -> 0, `pcrec.eval`
    0 -> 4;
  - core.md: `pcrec.eval` 0 -> 2;
  - details files: `pcrec.eval` 0 -> 2 each;
  - `import("eval")` and answer lines naming eval: 0 -> 0 everywhere.
- THE CHECK OF THE DIAGNOSTIC PIECES against source-terms-diagnostics (report only; no meaning changed). Checked:
  core/diagnostics/errors, under-construction, warnings, dollar-form, nullable-hit, consuming-test, looped-compare,
  and the can-never-match sentences of core/holes/*. Most messages already name source spellings: the `$x & S` form,
  a bare pattern as the `when` test, "it names `~`", the `{*} := pcrec` suggestion, the explicit-default request.
  These state a trigger or cause in LOWERED terms, so a message worded from them would speak the lowered form
  (PRINCIPLE1202D checks each phrase is still present):
  1. core/diagnostics/warnings, `pcrec.match.never`: "its cause in its text: ... every copy of a product removed".
     A copy of the product is the count holes' lowering; in source terms the message names the count holes and the
     values that removed every copy.
  2. core/holes/count: "Every copy removed: that literal never matches, with the can-never-match warning". The same
     cause as 1.
  3. core/diagnostics/warnings, `pcrec.case.fixed`: "a letter made by `&` whose `fixed` mark changes an answer". A
     letter of the intersection's result; in source terms, the two `&` operands and the literal each letter came from.
  4. core/diagnostics/warnings, `pcrec.search.empty`: "a searched final pattern that can report an empty find". The
     final pattern is the composed result; in source terms, the parts that make it nullable.
  5. core/diagnostics/warnings, `pcrec.anchor.whole`: "an explicit anchor that provably sits at the edge of a filter
     role's stretch". It is decided on the macro-EXPANDED text (warn-in-macro-body); in source terms, the anchor where
     written (inside a body included) and the call that placed it.
  No error row of core/diagnostics/errors states a message in lowered terms. Several give no wording at all, which
  the principle leaves to build (points 2 and 3).

## DRAFT READINGS ADDED

- core_details core/principles/source-terms-diagnostics, readings:
  - "point 1 is a requirement on main's graph form, not a rule of this language: main's block (P-79 ...)":
    SUPPORTED by the record;
  - "points 2 and 3 are a direction, the message wording settled at build": SUPPORTED by the record;
  - a pointer to this report's list of lowered-form diagnostics.
- library.md lib/builtin/eval: "`eval` under `{*} := pcrec`" is the manager's settled home applied as math's was. The
  opt-in it names ("only as the explicit module ..., never by default") is unchanged (see OWNER QUESTIONS LEFT, the
  form call).

## OWNER QUESTIONS LEFT

Not ruled, and not applied:
- sequence-mark (one character wanted; `...` in force);
- tuple-parts;
- zero-bound-alone;
- restriction-limit-spelling;
- the explicit-default spelling inside a computed value.

Manager form calls noticed, not decided here:
- core/holes/pattern's unqualified "draws the can-never-match warning" against R1's "where the compiler cannot decide,
  no warning" (the `pcrec.match.never` row already says "known at compile time"). Qualify the hole line?
- `eval` is reachable bare under `{*} := pcrec`, while the piece says "never by default". Today the reading is that
  the line brings the NAME, and the feature stays an explicit opt-in ("requires module 'eval'", as `options.on("vm")`
  before its unit). Confirm or rule.
- The five lowered-form diagnostics above: a wording pass at build, or restate their triggers' cause text now in
  source terms?

## EVIDENCE AND COMMANDS

Run from the worktree root /home/pcrec/projects/pcrec/worktrees/predfold1202d:
- `timeout 900 python3 -I -B docs/dev/lanes/predfold1202d_evidence/predfold1202d_model.py` gives
  `predfold1202d_model: 8 checks, 0 failed` (committed: `predfold1202d_evidence/predfold1202d_model.out`).
- `PREDFOLD1202D_SABOTAGE=sN` for s1..s8 (committed: `predfold1202d_evidence/predfold1202d_sabotage.out`). Each run
  exits 1 with only its own check FAIL:
  - s1 SUCC1202D (1 undeclared);
  - s2 PRINCIPLE1202D (no see: link at warnings);
  - s3 EVAL1202D (module lines ['eval']);
  - s4 EVERY1202D (D = {} differs);
  - s5 HISTORY1202D (count history);
  - s6 CITES1202D (not cited at the principle);
  - s7 JOIN1202D (the record join runs);
  - s8 BLOCKS1202D (exit 1).
- The extractor, carried and widened per R-1 (`predfold1202d_evidence/add_rulings.py`). Three changes:
  - the opener `His words <qualifier>, verbatim (<source>):`;
  - the quote boundary `". Class:`;
  - the item date from its entry title.
- Diagnosis of the launch "no words: 2": it is ONE entry (M-6) counted twice. predfold1202c_model calls the
  extractor's `entries()` and then `main()`, and the module-level NOWORDS list is not reset (CITES1202D: "after one
  entries() 1, after a second 2"). The smallest fix, on the evidence side: reset it per call.
- A second extractor gap, found here: predfix142's quote rule read the source-terms entry's words as
  `"source-terms-diagnostics: agree". Class: RULING (a principle).`, because the record closes the quote with `".`
  before Class. The widened rule reads `source-terms-diagnostics: agree`. Every other entry's words are unchanged
  (CITES1202D: words differ on that one entry only).
- The record was not edited.
- `python3 -I -B docs/dev/lanes/predfold1202d_evidence/add_rulings.py`: "add_rulings: 0 items (dry run); RULING
  entries with no words: 0".
- `python3 -I -B docs/dev/lanes/predfold1202d_evidence/census.py 195549592 WORKTREE` reproduces `census.tsv`.
- `python3 -I -B docs/dev/lanes/predfold1202d_evidence/blocks/blocks_check.py --root .` gives "8 checks, 0 failed;
  plants 8/8 caught; OK".
- Further commands, all green:
  - `python3 -I scripts/pred_doc_lint.py`: "checks passed 12620, failed 0";
  - `make -s test-plan-lint`: rc 0;
  - `make -s test-doc-lint`: rc 0, "checks failed: 0".
- Record lines read, whole: every entry of docs/design/plan_row_bodies/COND-FAMILY.md from "2026-12-02 MANAGER —
  predfold1202c merged; `eval` settled into `pcrec`" to "2026-12-02 OWNER RULING — source-terms-diagnostics: agree".
  Also read: review docs/dev/reviews/2026-12-02-r142-predfold1202b.md GENFORM-7.
- Edits:
  - `fold1202d_apply.py` (record), then `add_rulings.py --apply`;
  - hand fixes: the eval history line's lane name, the every bullet's limit sentence (also in the apply script), and
    the errors bullet join;
  - `blocks_fold1202d.py` for the blocks carry and the building_blocks.md paragraph.

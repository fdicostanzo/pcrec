# Lane predfix142 — review r142 filed, its ruled fixes applied (2026-12-02)

Branch `lane/predfix142`, cut from `lane/pred-rev28` at 2776bc432. Opus. Design only: nothing under src/ cli/ lib/
memfn/ tests/ scripts/ was edited.

## STATE AT HANDOFF

- DONE: F1 (review filed), F2 (every FIX-NOW and DOC item as ruled), F3 (the new chain-head model).
- Rulings file `docs/dev/lanes/predfix142_rulings.md`: empty at every re-read (launch, each commit, before the
  report). Last R-n applied: none.
- Premise test: `scripts/pred_doc_lint.py` "checks passed 12470, failed 0" on the launch tree; predfold1202b's model
  re-run there was BYTE-IDENTICAL to its committed `.out` (no difference to name).
- Final verdicts: `predfix142_model: 13 checks, 0 failed`; plants 13/13, each failing exactly its own check;
  pred_doc_lint "checks passed 12516, failed 0" (WARN L7: parked.md over its soft cap, as before); `make -s
  test-plan-lint` and `make -s test-doc-lint` green; blocks checker "8 checks, 0 failed; plants 8/8 caught; OK".
- Declared reds: the predecessor predfold1202b_model goes red in SUCC1202B, INLOOP1202B and FOLDS1202B, every
  differing line declared (26, `predfix142_succ_decl.tsv`). The FAIL-line texts:
  - `FAIL SUCC1202B: 38 differing, 16 undeclared`. The chain below re-reads core.md: predfix141's ANSWERS141 sees the
    answer lines r142 printed or moved.
  - `FAIL INLOOP1202B: got WHOLE `3;;` FAILS, `3;` HOLDS / ...`. EXAMPLES-2 added `4;` and `5;` to the line.
  - `FAIL FOLDS1202B: present 10/10, stale left 1: ... 'compile error for now (`/(?<a>'`. This is a substring false
    positive: the check's stale text matches the new GENFORM-3 line "A read in the set: modes: a compile error for
    now (`/(?<a>\d)...`". The retired joint line stays gone.
- Next step: the manager reviews and merges, and asks absent-domain (below).

OWED: none

## RULINGS FOLDED

Source: the review's "Dispositions RULED" section (appended verbatim to the filed review) and the record entry
"2026-12-02 MANAGER — predfold1202b merged; consequences of optional-general told; the lane's questions settled"
(read whole), with the 2026-12-01 entries it builds on (export-choice, condition-group/number-in-loop,
optional-general, brace-count-underscore for "it will fail if it can't figure it out statically").

- F1: `docs/dev/reviews/2026-12-02-r142-predfold1202b.md` (the draft with its RULED section appended verbatim),
  `docs/dev/reviews/2026-12-02-r142-predfold1202b/` (COMMON, three briefs, three critic files), an INDEX line.
- GENFORM-1 (FIX-NOW, a reading): core/conditions/form/optional-entry has a DOMAIN bullet. It is the values the label
  holds in some match of the pattern, conditions excluded. The rest of the bullet covers several groups and a label
  no match can set. W1's pair is printed: "A group narrowed by its context" and "The same labels, spelled plainly".
  Defaults now says "h's domain".
- EXAMPLES-3 (follows GENFORM-1): optional-edges says an absent part ranges over its group's TEXTS (`00`..`99`), with
  their numeric reading taken from the number domain. New line: "Two digits".
- GENFORM-3 (FIX-NOW): optional-edges says a `$` read in a `?:` set is a compile error for now. The alternative, a
  compile-time function of the reads, is stated. Line "A read in the set: modes: a compile error for now". The
  errors table gains the row.
- GENFORM-4 (FIX-NOW): optional-entry says each entry is its own witness, with the lines "Two entries" (W6) and "One
  entry". parked/ideas/default-set says `?:` is now the existential and only an explicit set is left. The
  parked/ideas/macro-warning bullet loses "a different, one-row test" and says why mark-in-none still does not
  return. The optional-entry history line names the three retired questions the refinement re-opens. The told note
  to the owner is the manager's.
- GENFORM-5 (FIX-NOW). Changed:
  - core/labels/one-rule: "its outcome is fixed" (`never` / `always`);
  - the warnings row: "a test whose outcome is fixed";
  - the complement line retitled "Outside, or absent with a group value outside";
  - the `!` bullet now says "domain".
  Qualified in core_details: readings (c), the empty pass, complement's two readings (the record De Morgan is now
  NOT SUPPORTED in general, with a witness), and family's rejected line. In library, capture's "with `?:` it never
  rejects" now carries the exception.
- GENFORM-6 (FIX-NOW instead of PLAN): the compile-error rule is restated by ABILITY within the budget, in count's
  shape. The fix lane ran the `\d+` line, so it moved to its answers (decided by an interval). The errors-table row
  was restated the same way.
- GENFORM-8 (FIX-NOW): one absent label stands for one value in an entry. New line "One label read twice".
- GENFORM-7 (PLAN): NOT recorded. The review gives no parked or plan home, only where the statement would go, so
  per the brief no line was added.
- RULING-1: `add_rulings.py` was copied here and its quote boundary fixed: the words end at the closing quote
  followed by `Class:` or by the paragraph's end. The three `"1,2: yes."` items were cut there. `grep '" Class:'` over
  every details file found only those 3. One case was not rewritten: the extractor joins the record's line-wrapped
  `forgotten-semicolon-\nwarning` as `semicolon- warning`, while the documents carry a hand-joined
  `semicolon-warning`. That item was left as it is, since the defect class is `" Class:` only. QUOTES142 compares
  whitespace-insensitively.
- RULING-2: the 2026-12-02 entry is cited by a `(class: MANAGER, no owner words)` rulings item at all four tagged
  pieces (optional-entry, optional-edges, lib/builtin/export, core/modules/default-set). Also:
  - lib/builtin/export and core/modules/export state `export("_x")` as the selector's compile error;
  - library_details' NOT STATED line is flipped;
  - the model's EXPORT row now gives ERROR;
  - core_details' "not put to him" is now "TOLD to him 2026-12-02";
  - the unbounded no-arithmetic intersection is stated, with a new line "An unbounded group, no arithmetic".
  `math`/`assert`/`json` are NOT moved (the entry says "folded next"); the default-set rulings item says so.
- RULING-3: core/modules/export's "Ruled:" bullet no longer holds the selector clause, which is now its own bullet
  marked as the manager's reading. "Exported alone" is marked as the manager's reading in core and library. The
  library statement's "matches whole" is marked.
- RULING-4: (a) readings (b) without "for now"; (c) condition-group "put to the owner 2026-12-01 and ruled (a)";
  (d) all-symbols "every member `.` reaches"; (e) conflicts: separate bindings are the two-spreads error unless
  explicit `_ :=` / rename entries handle the name (nested-binding-list (2), as ruled); (f) library header: a
  `module: ?` name is reached through `pcrec`.
- EXAMPLES-2: the in-loop line gains `4;` HOLDS and `5;` FAILS.
- EXAMPLES-4 (DOC): the placeholder `(@x.year ?: capture("years"))` is marked as no legal entry.
- Process change (ADOPTED by the manager): CITES142 checks the MANAGER consequences entry's tags like an owner
  ruling's.

## MANAGER READINGS TESTED

- GENFORM-1's domain ("the values the label holds in some match of the pattern, conditions excluded"): SUPPORTED.
  DOMAIN142 computes the domain from each pattern through libpcre2 (every path reaching the end, the label through a
  per-pass marker). W1's two patterns both give `5`..`9` and answer alike in every mode. Read alone, `\d` parts them
  on `x` (HOLDS against FAILS). A label no match can set (`/(?:(?<h>\d)(?<!\d))?x/`) has an empty domain and `?:`
  fails on it, so the "can never pass" warning stands for `?:` too.
- EXAMPLES-3 (texts, then the number domain): SUPPORTED. The `\d\d` domain computed is 100 texts `00`..`99`; `05x`
  FAILS under the number domain, where the engine's isdigit() reading would HOLD.
- GENFORM-3 (a `$` read in a `?:` set a compile error for now): SUPPORTED as to its reason. READSET142: with h
  absent, `0x` FAILS and `5x` HOLDS, so no constant serves. The refusal itself is a choice, untestable by a run.
- GENFORM-6's ability rule: SUPPORTED for the printed `\d+` line. ABILITY142: a + 5 is monotone, its least value 5,
  `<8` is met, and the line reproduces over canonical numerals 0..999. The budget has no number: UNTESTABLE.
- GENFORM-8 (one value per label in an entry): SUPPORTED. ONEVAL142 gives "never" with one value; a value per
  occurrence holds on `x` (1 + 2).
- None refuted.

## ANSWERS CHANGED

- "Over an unbounded group" (`/(?<a>\d+)?x/ & (math.add($a, 5) ?: <8)`) was "modes: a compile error". It is now
  WHOLE `x` HOLDS, `2x` HOLDS, `3x` FAILS, `02x` FAILS, `12x` FAILS / SEARCHED `3x x` `x`@1 / FIND-ALL `3x 2x x`
  [`x`@1, `2x`@3, `x`@6]. A compiler that cannot decide it within the budget still refuses it. This is GENFORM-6 as
  ruled, and only because this lane ran it.
- No other printed answer moved. The in-loop line only gained witnesses. The complement line was only retitled.

## WHAT MOVED

- core.md:
  - core/labels/one-rule, core/labels/numbers/in-loop;
  - optional-entry (bullets rewritten and compressed to the 40-line cap; four new lines);
  - optional-edges (the rule bullets; the `\d+` line; four new lines);
  - defaults, complement (title), all-symbols, conflicts, export;
  - the errors and warnings tables.
- library.md: the header lines on `module: ?`, lib/builtin/export (statement + two bullets), lib/structural/capture,
  and the capture add-on placeholder.
- parked.md: default-set, macro-warning.
- Details: a dated history line on every base piece moved; the rulings items (RULING-1 cut, RULING-2 added);
  readings flipped or qualified.
- building_blocks.md did NOT move. The blocks checker re-ran green anyway (BLOCKS142).
- Base-file text carries no date or review id (lint L6). "settled by the manager" / "told to him" are undated in the
  base and dated in the details.

## DRAFT READINGS ADDED

Each is marked "the manager's reading" in the base and has a `readings:` line in the details:

- the domain;
- one witness per entry;
- the ability rule;
- the `$`-read refusal;
- one value per label;
- texts then the number domain;
- the selector matched whole (already the manager's, now marked);
- "exported alone" as the worked example (marked);
- `?:` as what remains of parked default-set (parked; a reading).

## OWNER QUESTIONS LEFT

- absent-domain (GENFORM-1): which domain an absent part ranges over. The documents state the manager's reading.
  The manager asks it; this lane does not.
- Still open and untouched:
  - restriction-limit-spelling;
  - zero-bound-alone;
  - tuple-parts;
  - the explicit-default spelling inside a computed value (QUEUED by the 2026-12-02 entry; the details line stays
    NOT STATED).
- The told notes owed by the dispositions: GENFORM-3's refusal, GENFORM-4's re-opened questions (one-witness stated;
  match-context/domain-scope now absent-domain; zero-pass-empty now the `$`-read refusal). Both are the manager's to
  send.

## EVIDENCE AND COMMANDS

- `docs/dev/lanes/predfix142_evidence/` (its CLAUDE.md lists the files):
  - `predfix142_model.py`, the chain head, with `.out` and `_sabotage.out` committed;
  - `predfix142_succ_decl.tsv` (26 declared lines);
  - `add_rulings.py` (the fixed extractor);
  - `fix142_apply.py` (the edits as applied, plus the hand edits the lint forced, named in its docstring; the
    library_details `export("_x")` flip was made by hand after EXPORT142 found it missing).
- Runs, from the worktree root:
  - `timeout 900 python3 -I -B docs/dev/lanes/predfix142_evidence/predfix142_model.py` gives
    `predfix142_model: 13 checks, 0 failed`.
  - `PREDFIX142_SABOTAGE=sN` for N = 1..13: each gives `13 checks, 1 failed (<its own check>)`.
  - `timeout 900 python3 -I -B docs/dev/lanes/predfold1202b_evidence/predfold1202b_model.py` at launch was
    byte-identical; at the tip it has 26 differing lines, all declared.
  - `python3 -I scripts/pred_doc_lint.py --root .` gives "failed 0".
  - `make -s test-plan-lint` and `make -s test-doc-lint` are green.
- libpcre2 10.46 through `docs/dev/lanes/rxmodel_evidence/pcre2h.py` (callouts; labels through a per-pass marker
  group, never the carried capture).

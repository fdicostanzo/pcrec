# Lane predfix141 — review r141 filed, its ruled fixes applied (2026-12-01)

Branch `lane/predfix141`, cut from `lane/pred-rev28` at ab8ba7598. Opus. Design only: nothing under src/ cli/ lib/
memfn/ tests/ scripts/ was edited.

## STATE AT HANDOFF

- DONE: F1 (review filed), F2 (every FIX-NOW and DOC item as ruled), F3 (the new chain-head model).
- Rulings file `docs/dev/lanes/predfix141_rulings.md`: empty at every re-read (launch, each commit, before the
  report). Last R-n applied: none.
- Premise test: `scripts/pred_doc_lint.py` "failed 0" on the launch tree. predrespell1201's model
  re-run (`PREDRESPELL1201_READDUMP=1`, the successor read from its committed dump) gave output BYTE-IDENTICAL to its
  committed `.out`, R1LOOP included: at the launch tree the printed line still held the withdrawn capture answers,
  so its capture-reading R1LOOP passed. That is the C1 defect, not a different one. No other difference.
- Final verdicts: `predfix141_model: 10 checks, 0 failed`; plants 10/10, each failing exactly its own check;
  pred_doc_lint "checks passed 12338, failed 0" (WARN L7: parked.md is over its soft cap, as before);
  `make -s test-plan-lint` and `make -s test-doc-lint` green; blocks checker "8 checks, 0 failed; plants 8/8 caught; OK".
- Next step: the manager reviews and merges. The owner questions below are the manager's to ask.

OWED: none

## RULINGS FOLDED

Source: the review's "Dispositions RULED" section (appended verbatim to the filed review) and the record.

- F1: `docs/dev/reviews/2026-12-01-r141-predfold1201.md` (the draft with its RULED section appended),
  `docs/dev/reviews/2026-12-01-r141-predfold1201/` (COMMON, briefs, the five critic files, the coordinator's two
  .out files), and an INDEX line.
- C1: the label answers and the bullet are restored in core/conditions/form/optional-entry. The bullet now names the
  carried capture beside the label: "the label is the last pass's, PCRE's trailing empty pass, which left it unset
  (PCRE's capture keeps `7`)". In core_details, the CORRECTED history line is marked WITHDRAWN and a new history line
  cites the record entry "2026-12-01 MANAGER — WITHDRAWN: the empty-loop correction (review r141 C1); the label
  reading stands". R1LOOP is re-pointed at a per-pass marker (R1LOOP141).
- C3: the backreference NAME from a hole is allowed. This follows rx-text-boundary reading (2), marked the manager's,
  in core/holes/no-hole (statement and bullet), in the core/holes/insert table (a new row) and in the errors index.
  The NUMBER from a hole stays refused.
- C4: ", as is `{year}`" is dropped. `{year}` as a value is a one-element array.
- C5: the insert table's count `_` cell now reads `{0,}` (brace-count-underscore). The DOC rule on the two readings
  is a new bullet in core/operators/bindings/unspecified, marked the manager's.
- C6: `range`'s line "Its bounds may be tuples" is dropped.
- C9: one selector rule over four selectors (options, warnings, export, import): a selector that matches no name on
  its list is a compile error. A warning control whose selected warnings never fire draws `pcrec.warn.unused`.
  Written into options/names, warn, import, export and core/diagnostics/warnings, marked the manager's reading.
- C10: every selector, whether a string or an rx, is read with no program options; its own written flags apply. Added
  to lib/builtin/options, marked the manager's.
- C11 (readings, marked the manager's): the default is per ENTRY, using the manager's sentence. A restriction governs
  the whole program and binds imported elements, and a library's own `options.on("vm")` lifts nothing. A limit and
  `options.off` of a target have no spelling yet; that is asked. Two conflicting bundles in one selection are a
  compile error until ruled. "The stricter wins" is stated for restrictions only. core/patterns/literals' one-literal
  sentence now points at the entry default.
- C12: the no-VM default is marked as his lean, in the restrictions piece, the import piece and building_blocks
  section 8 item 2. The set-1 `vm` switch's role is marked as asked; vm-engine's move to category 2 is marked as the
  manager's reading (1).
- C13, all marked: one-scope's "worked examples" grouping, now the manager's reading, with `by:` changed to `see:`
  on the five earlier pieces (the four the review names plus stated-behaviour, by the same reason). The whole-library
  check (his lean plus the manager's answer). The `weak` reach (the manager's r122 reading) and `-i` over a result
  (open). The PCRE-letter aliases (his LEAN) and select-by-alias (the manager's reading (b)). "Every provided name in
  `pcrec`" (his ruling for the counting family, the manager's (b) beyond it). The lockstep `rejected:` line
  ("by the manager ... NOT adopted").
- C14: meaning-not-spelling names its ruled exception (case-flag-by-spelling) and its application
  (case-free-class-mark), with their `rulings:` items.
- C15: `add_rulings.py` is copied to `predfix141_evidence/` and fixed. It now matches `His\s+words,\s+verbatim:` and
  reports a RULING entry with no words (exit 1). The re-run added exactly the 8 missing items: one-strictness-control
  on 4 pieces, numeral-as-label on 4. History lines record both. library_details' `@warn` reading is marked
  SUPERSEDED by at-sign-roles.
- C16: the `pcrec.binding.unused` ground now cites the unused-definition-error entry's class line, not words he
  did not say.
- C17: the superseded spellings in base programs and tables are respelled: `<-date`, `sep := ","`, `min := n`,
  `ordinal := "i"` / `start := 1`, `{*} := import(…)`, `@h[k]`, the dropped-list sentences in
  reference/reference-call, his `B(x=A)` read as legal, export-list's line (it no longer says "placeholder"),
  `${{}}` five times, `{"9", "0"}`, `{"a", "x"}`, `left_of`/`left`, and `math.*` in core/values/functions.
- C18: doc_format.md gains "ELISION IN CODE": `…` (U+2026) marks elision inside a code span; the language has no
  Unicode ellipsis. `elide.py` applied it to 121 spans in the base files. It kept 11: regex dots, his quotes, and one
  verbatim example of his. The lint row is PROPOSED only, since scripts/ is outside this lane's scope;
  ELIDE141 checks it meanwhile.
- C19: the syntax summary is rewritten. It now has the missing forms, `;` as ruled, and old Ex2 folded into Ex1 with
  one-scope. Ex3 is now the label-slot rule with its slot list (marked the manager's). The stated exceptions are
  added (atomic/lookbehind, the two aliases, `{` by its next token and `*`, the condition default's `=` (C8, listed as
  a summary exception now), `[ ]`/`( )`). Old Ex4-Ex6 become one line pointing at core/diagnostics/errors, and
  "parentheses group" is qualified by the asked tuple. The placeholders table gains a ruled-forms row. The errors
  index gains rows for `pattern($x)`, the bare numeral and the empty selector, and "a bare `=` not first" becomes
  "a `*` not first". The header legend no longer says every spelling is a placeholder.
- C20: new pieces lib/builtin/return and lib/math/arithmetic (a new section `lib/math`). The library header states a
  `module:` rule, marked the manager's reading. The import example now names `isodate`, not the file `pcrec`.
- C21: doc_format.md gains the rename rule. Four pieces are retagged: lib/sets/between→range,
  lib/strings/strlen→length-of, lib/counting/occurs→exactly, lib/sets/prefix-in→left. Each new tag's entry has its
  `was:` line, and every reference in the three pairs moved with it (the record keeps the old tags as previous tags).
  range's `formerly:` now cites number-or-text-literal and dotdot-is-sequence.
- C22: each details file gets a head notice saying the spellings in its reading/rejected/history lines are those of
  their date. The five contradicting readings are marked SUPERSEDED, and predfold1201's `!occurs.none` line is marked.
- C23: building_blocks.md is carried through the respell. That covers the spellings and names, who-orders-shared
  CONFIRMED (two places), the builder PROPOSAL lines, size-policy item 10 now answered in its set-1 part, the waiver
  counts (87: READ 39, SHARED 33, LATER 10, RULED 5, OPEN 0), 18 `pred` blocks, the piece counts, `($0: …)`, and the
  C12 marking. Its data is carried by `blocks_fix141.py` into `predfix141_evidence/blocks/`, with predfold1201's
  files untouched. One new SHARED waiver: file-options -> warning-framework, for options/names. The checker is green.
- C26: core/principles/all-dfa's broken sentence is repaired. core/holes/flags `slugs:` gains explicit-case-category.
  The `#` precedence line is corrected. The two "forgotten-semicolon- warning" wrap spaces are removed. The `->_` row
  is marked as ruled with one-equals. A blank after a prefix mark is stated as layout (the manager's reading).
  r117's "Parked: default-is-alternation" now has its trace in parked/ideas/default-set. That reading is: "Parked"
  meant left as is, which r117 item 23 proposed.
- U2: an unlock bullet is attached to each of parked/ideas/restriction-per-section and restriction-per-definition.
- C24: the retirement is declared in `predfix141_succ_decl.tsv` (RETIRED: predfold1201's model and its 30;
  SUPERSEDED: predrespell1201's model). Non-declarable classes apply transitively (SUCCESSOR141).
- C25: the census OLD rows are derived from the ruling entries' as-put text (33 rows from 14 entries). Each row is a
  literal that must stand in its entry; no row has regex None. The plants for s1, s2 and s5 are replaced: a
  perturbed TRANSLATION (P2RUN141 s1), the label/capture question (R1LOOP141 s2), and a census reasons ROW
  (CENSUS141 s6).

## MANAGER READINGS TESTED

- C9's selector rule (an empty selection is a compile error everywhere): SUPPORTED by the record line, untestable by
  a run (compile-time). The reason the options reading gives, "a typo would otherwise silently do nothing" (the "options
  take ANY pattern" entry, reading (c)), applies word for word to warnings, export and import.
- C10 (a selector is read with no program options): untestable by a run, since there is no compiler for selectors.
  It is consistent with the existing exemption "a warning selector's names is unaffected" (lib/builtin/options) and
  extends it to rx spellings.
- C11's per-entry default: untestable as a refusal (no restriction engine). `readings141.out` runs only the PCRE side
  of `/(a)\1/`: libpcre2 holds on `aa` and fails on `ab`. Whether the program is refused depends on the entry, as the
  reading says. The record supports keeping pcrec proper unchanged: vm-scope says "plain PCRE outside the language is
  unchanged".
- C3's backreference-name hole: SUPPORTED. One name known at compile time places as the literal name:
  `(?<n>a)\k<${m}>` with m := "n" gives the same answers as `(?<n>a)\k<n>` on `aa`/`ab`/`a` (libpcre2;
  `readings141.out`).
- No reading was refuted.

## ANSWERS CHANGED

- core.md "A loop that can match empty" (`/(?:(?<h>\d)?)*x/ & (h ?: <5)`): `7x` FAILS → HOLDS; SEARCHED `x`@1 →
  `7x`@0; FIND-ALL [`x`@1, `3x`@3, `x`@6] → [`7x`@0, `3x`@3, `x`@6]. This restores the label answers. libpcre2 10.46, label read
  through a per-pass marker (R1LOOP141). The `:` variant is unchanged. The manager has told the owner.
- New: library.md lib/math/arithmetic's example, run by python `re` (P2RUN141).
- Every other moved line is a respelling with its answer unchanged (ANSWERS141 declares 2 MOVED, 2 RESPELL, 1 RUN).

## WHAT MOVED

- Base files: core.md, library.md, parked.md. Details: core_details.md, library_details.md, parked_details.md.
- docs/dev/pred/building_blocks.md and docs/dev/pred/doc_format.md (two conventions and a history line).
- New pieces: lib/builtin/return, lib/math/arithmetic (plus section lib/math). Retagged: lib/sets/range,
  lib/strings/length-of, lib/counting/exactly, lib/sets/left.
- The filed review and its directory, reviews/INDEX.md, and the lane history index (docs__dev__lanes.md).
- Evidence: docs/dev/lanes/predfix141_evidence/ (its CLAUDE.md lists the files).

## DRAFT READINGS ADDED

Every one is marked "the manager's" in the documents:

- the selector rule (C9);
- selectors read without program options (C10);
- the default per entry, restriction reach, the bundle-conflict refusal, "stricter" for restrictions only (C11);
- the set-1 `vm` switch's role, marked as asked (C12);
- the two readings of `_` (C5);
- the backreference name hole (C3), with its number refused as "a reading";
- the label-slot list (C19);
- the `module:` rule (C20);
- a blank after a prefix mark is layout (C26);
- the elision convention and the rename rule, both doc_format conventions (C18, C21).

## OWNER QUESTIONS LEFT

Not asked or decided by this lane:

- tuple-brackets (C7): which bracket owns the tuple. The summary now prints "parentheses group (a tuple `(9, 30)`
  aside, asked)".
- default-equals (C8): the spelling of the condition default `(h = "0": S)`. It is ALSO listed now as a syntax-summary
  exception (item 6), per the review.
- vm-switch-in-set-one (C12): is a set-1 `vm` switch, whose engine is category 2, a refuse-only switch?
- restriction-limit-spelling (C11): the spelling of a limit and of `options.off` on a target, to go with the
  spellings pass.

Also open, for the manager rather than the owner:

- the doc_format `..` lint row (C18) needs a scripts/ lane;
- GENERAL-FORM-9's one-table form (C19) is not built: PLAN;
- U1 and U3 are NOTED, U3 for main with the next P-n.

## EVIDENCE AND COMMANDS

Run each from the worktree root:

- `timeout 900 python3 -I -B docs/dev/lanes/predfix141_evidence/predfix141_model.py` →
  `predfix141_model: 10 checks, 0 failed`. Committed as `predfix141_model.out`.
- `PREDFIX141_SABOTAGE=sN` for s1..s10 → each prints `10 checks, 1 failed (<its check>)`. Committed as
  `predfix141_sabotage.out`.
- `python3 -I -B scripts/pred_doc_lint.py` → `checks passed 12338, failed 0`.
- `make -s test-plan-lint` and `make -s test-doc-lint` → green.
- `python3 -I -B docs/dev/lanes/predfix141_evidence/blocks/blocks_check.py --root .` →
  `8 checks, 0 failed; plants 8/8 caught; OK`.
- `python3 -I -B docs/dev/lanes/predfix141_evidence/census141.py` →
  `33 rows from 14 entries; ... unexplained 0; stale 0; bad rows 0`.
- `python3 -I -B docs/dev/lanes/predfix141_evidence/add_rulings.py` → `0 items (dry run); RULING entries with no
  words: 0`.
- `python3 -I -B docs/dev/lanes/predfix141_evidence/readings141.py` → `readings141.out`.
- Premise test: `PREDRESPELL1201_SUCCDIR=<copy of its succ_dump> PREDRESPELL1201_READDUMP=1 python3 -I -B
  docs/dev/lanes/predrespell1201_evidence/predrespell1201_model.py` → byte-identical to its committed `.out`.

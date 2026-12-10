# Lane predfold1201 — the 2026-11-30/12-01 rulings into the predicate documents (phases 1 and 4 done; 2 and 3 handed on)

Plan row [COND-FAMILY], DESIGN ONLY. Branch lane/predfold1201, cut from lane/pred-rev28 at 989b39fb2 (the record's
last entry there: "2026-12-01 OWNER RULING — plus-quantifier-or-addition: confirm"). Sources: the record
docs/design/plan_row_bodies/COND-FAMILY.md from "2026-11-30 MANAGER — review r117 (predconsist, ...)" to its end, each
entry read whole; the r117 draft and critic files; docs/dev/pred/building_blocks.md and predblocks1's data; the
rulings file docs/dev/lanes/predfold1201_rulings.md (R1-R4).

## STATE AT HANDOFF

OWED: none

- PHASES DONE: P1 (the meaning folds, with rulings-file R4 folded where the brief's restrictions land) and P4 (the
  parked pieces; done before P2 because P1's text points at them). PHASES NOT DONE: P2 (the syntax rulings and the
  scripted RESPELL of every printed program and rule sentence, with its before/after token census and the NAME-GRID
  check) and P3 (r138's FOLD and KEEP-DOCUMENT items, the SYNTAX SUMMARY piece and the placeholders table). The lane
  stopped at the P1/P4 phase boundary because of its context size, as the brief allows.
- NEXT STEP: a fresh lane runs P2 on this branch's tip, then P3. Every P1/P4 text is written in the OLD spellings
  (`@options(i)`, `SEQ`, `occurs.none`, `[a = A | b = B]`, `A(l=)` ...), so the P2 respell script must cover the new
  text as well; R1 (underscore-group-name, for P3's summary), R2 (numeral-as-label, a P2 respell row `(N:` ->
  `($N:`) and R3 (hit-name-or-call-label, the `label = "foo"` argument dropped from lib/search/occurrences) are P2/P3
  work and are NOT folded here.
- Rulings file: re-read before the WIP commit, before the full model run and before this report. Last entry applied:
  R4 (restriction-word-and-home). R1-R3 read, not applied (their phases were not reached).
- Premise: `pred_doc_lint` failed 0 at the branch point; predfix116's model (the newest in-force model) re-ran in full
  to `predfix116_model: 11 checks, 0 failed`, its output BYTE-IDENTICAL to the committed predfix116_model.out
  (cmp, 141 lines; about 25 minutes).
- At the tip: `pred_doc_lint` failed 0; `make -s test-plan-lint` and `make -s test-doc-lint` green; the blocks checker
  green; the model's verdict in EVIDENCE AND COMMANDS.
- A process slip to report: one `rm -rf` on this lane's own scratch directory (`$PCREC_TMPDIR/scratch/predfold1201/
  succtip`, empty or absent) before the full run; nothing else was touched, but the house rule says never.

## RULINGS FOLDED

- **r117 filed** as docs/dev/reviews/2026-11-30-r117-predconsist.md (the draft, its status line FILED, a
  "Dispositions RULED" section quoting the record entry "2026-11-30 MANAGER — review r117 (predconsist, ...)" whole)
  with the critic files in `docs/dev/reviews/2026-11-30-r117-predconsist/` and an INDEX line. Its DOC items folded:
  zero-from-several (core/holes/zero-values states the one rule); value-hole-flags (core/holes/value follows
  core/holes/flags); shorthand-is-default-name (core/labels/rule line 3: the use's DEFAULT NAME); settings-natives
  (`some` is `defined: language`, `!occurs.none(@d, S)`; `occurs` keeps native with the `count` equivalence and its
  budget note); pattern-reuse-flags (lib/builtin/pattern placed as any placed pattern; a new line); call-is-body
  (stated-behaviour a consequence of core/holes/resolve); the settings array's reason (multiplicity, core/arrays/lift);
  NAMES-C2 ("a nameless step, always passed"); known-nothing-warning (trigger met: ONE `pcrec.match.never` row,
  `pcrec.dead.branch` and `pcrec.arith.nothing` merged; parked/ideas/known-nothing retired by a `was:` line). The
  evidence items: E's documented gaps are stated in the evidence CLAUDE.md; FLAGS-C3's libpcre2 certification of
  "A loop that can match empty" is NOT done (listed for the next lane).
- **one-scope-rule** ("one-scope-rule: yes"): a new principle core/principles/one-scope, its five faces given `by:`
  lines and "worked example" lines; binding-fixed's open list read under it; bound-and-environment SETTLED in
  core/holes/resolve with a new RUN line "Bound below the options".
- **case-flag-by-spelling** ("case-flag-by-spelling: yes"): core/holes/resolve states the named exception (operators
  evaluated where written, lookarounds in regex text where placed) with both witnesses; flag-inside-and-side
  SETTLED, a new line "Its own flag survives".
- **The case marks** (and-edge-mark (b) + "Warning confirm"; case-free-class-mark "confirm"; paren-caret-mark `own`;
  explicit-case-category; the "open covers file" reading; the marks renamed `fixed`/`free`/`weak`): one bullet in
  core/holes/flags; two RUN witness lines in core/holes/flags/in-filter ("Either side fixed", "Its class free").
- **vm-scope, size-policy, restriction-targets, default-target-extras, "restrictions are on what is WRITTEN"**, with
  **R4 restriction-word-and-home**: one piece lib/builtin/options/restrictions (restrictions are options,
  `options.off("vm")`, `options.on("simd-dfa")`; one noun, "capability level" folded; the stricter of command line
  and source wins); lib/builtin/import and core/principles/all-dfa reworded to "restriction". R4's record entry is on
  lane/pred-rev28 after this branch's pin, so it is cited in the details history, not as a `rulings:` item.
- **unused-definition-error**: core/operators/statements (an error, used or not, program and loaded libraries) and
  lib/builtin/import (whole-library well-formedness, his lean; the level check on referenced elements).
- **label-only-group-home**: core/labels/label-only-group states it as the one exception to rx-text-boundary.
- **The month map** (observation): core/values/metadata states the position-only limitation; P4 parks the general
  forms.
- **building_blocks.md**: explicit-case-category (2), zero-in-set-one (match-so-far-zero to category 1, the waived
  pair now an edge, phase 14), effects-capture-category (effects-capture to category 1; effects-capture-array, category
  2), who-orders-shared (confirmed), vm-scope (vm-engine to category 2, mode-driver over the DFA), size-policy (the
  restriction mechanism, state-cap-behaviour), the marks renamed. Data re-derived in this lane's evidence: 73 blocks,
  33/27/13; 15 main and 18 pred in category 1.
- **P4 parked pieces**: parked/ideas/value-mapping, value-capture, bracket-math (with its `[x = /a/+]` conflict),
  restriction-per-section (his names, his correction), restriction-per-definition, free-within-literal (the
  paren-caret-mark reading's parked idea), each with source and trigger.

## MANAGER READINGS TESTED

- one-scope-rule decides only resolution, not run-time carry in a loop: UNTESTABLE as a ruling (not asked with it);
  bound-argument-in-loop stays OPEN.
- The five principle pieces become one with worked examples: SUPPORTED (no printed line of the five moved; each keeps
  its text).
- bound-and-environment settled as printed: SUPPORTED, RUN (P1RUN1201 rows bound-library, bound-below,
  written-in-hole).
- Item 9 spelling-by-scope follows by derivation: SUPPORTED, RUN for the printed program (row by-its-path); kept OPEN
  as his question.
- Item 14 zero-bound-alone follows by derivation: NOT SUPPORTED as a fold. The derivation gives "never holds", but the
  for-now compile error is his own ruling ("better to say it's an error and reconsider later"); one-scope makes the
  other reading consistent, not ruled. Not folded; still an owner question.
- Item 24 call-is-body: SUPPORTED by reading, folded.
- binding-fixed's list closes to regex at the edges plus the explicit case flag: SUPPORTED by reading.
- vm-scope (1) vm-engine leaves set 1: SUPPORTED (blocks checker green, C6 closed after mode-driver's VM edge went);
  (2) the capability-opt-in lean confirmed for the VM: SUPPORTED, and its spelling now ruled by R4 (options); (3)
  without the opt-in no VM fallback at the cap: SUPPORTED by reading.
- size-policy (1) one mechanism with vm-scope: SUPPORTED by reading (his clarification); (2) a compile-time refusal
  naming the piece and ways out: SUPPORTED (his clarification); (3) a target's own size limit, lockstep a target
  question: UNTESTED.
- restriction-targets (1) an override the engine cannot carry out is an error: UNTESTED; (2) spelling parked:
  SUPERSEDED by R4; (3) per-definition later: parked (P4).
- default-target-extras (1) and (3): WITHDRAWN by his clarification (recorded as rejected); (2) distance and priming
  on the graph: UNTESTED (a design reading for main).
- unused-definition-error, two checks with two scopes: UNTESTED (no build); folded as a reading.
- case-free-class-mark, the set rule meets the spelling requirement by construction: SUPPORTED, RUN (MARKS1201, 22
  atom/mode cells over U+0000..U+21FF, python `re`: `.` `[\s\S]` `[^\n]` `\d` `[0-9]` `\w` `[aA]` free in both modes;
  `[a-zA-Z]` and `[kK]` free in ASCII, fixed in Unicode; `[a-z]`, `a` fixed).
- paren-caret-mark, PCRE's behaviour: SUPPORTED, RUN (libpcre2: `(?^)ab` CASELESS on `AB` False, `ab` CASELESS True;
  `(?i)a(?^)b` on `Ab` True, `AB` False, FIND-ALL `Ab aB AB ab` at 0 and 9). "Free" reachable across literals:
  SUPPORTED by reading (a literal inherits no flags); within one literal parked.
- "open covers file": SUPPORTED by hole-flags' text ("A weak value does not propagate").
- and-edge-mark's witness: SUPPORTED, RUN (mark model: `/(?i)${/ab/ & /(?-i)a./}/` `ab` and `aB` hold, `Ab`, `AB`
  fail; the record's r125 run agrees).
- zero-in-set-one's mechanism (a definition-start tag plus a checker): UNTESTED (unmeasured).
- The P2 readings (options selection by whole match, a selector selecting nothing an error, `return` an effect, `{}`
  empty array, `range` arguments single and compile-time, 0 in range's domain, `..` one token, the namespace holding
  every provided name): NOT TESTED; P2 was not reached.

## ANSWERS CHANGED

- lib/builtin/pattern, `/(?<x>ab),(?i)${pattern($x)}/` on `ab,AB`: FAILS under the earlier reading (the group's flags
  come along over the hole's flag), HOLDS now (a new printed line "No flag at the group"; libpcre2 run).
- core/holes/resolve, `/(?i)${A & A}/`, A := `/(?-i)ab/`, on `AB`, `aB`, `Ab`: HOLDS under the earlier widening
  reading (prose, not a printed line), FAILS now (a new printed line "Its own flag survives").
- No printed line kept verbatim moves (P1RUN1201 re-runs every line it names; the successor run checks the rest).
- Owed to P2 and not yet in the documents: `[x = /a/ | /b/]` labels the whole alternation (one-equals); his earlier
  spellings such as `[a = A | b = B]` become compile errors naming `[a = A, b = B]`; the `(N:` group-number reads move
  to `($N:` (R2).

## WHAT MOVED

- New pieces: core/principles/one-scope; lib/builtin/options/restrictions; parked/ideas/value-mapping, value-capture,
  bracket-math, restriction-per-section, restriction-per-definition, free-within-literal.
- Retired: parked/ideas/known-nothing (a `was:` line on core/diagnostics/warnings; its history moved there).
- Statements rewritten: core/holes/zero-values, core/holes/value, core/labels/rule/list-over-label.
- `defined:` changed: lib/counting/some (native -> language).
- New printed lines, all RUN: "By its path", "Bound below the options", "Its own flag survives", "Either side fixed",
  "Its class free", "No flag at the group".
- Warnings table: three rows merged into one `pcrec.match.never`.
- building_blocks.md: the categories, phases, tables and section 8-11 statuses above; data in this lane's evidence.

## DRAFT READINGS ADDED

- core/principles/one-scope: what it does not decide (run-time carry), the manager's.
- lib/builtin/options/restrictions: an impossible override is a compile error; distance and priming on the graph.
- core/operators/statements and lib/builtin/import: the two scopes of unused-definition-error.
- core/holes/flags: the mark names and "free across literals" are the manager's.
- lib/builtin/pattern: the alignment with core/holes/flags.
- building_blocks.md: the C8 waiver state-cap-behaviour -> file-options / warning-framework (the restriction
  statement is an options statement by R4; read as SHARED so the mechanism stays set 1): a question for the manager,
  whether the options statement itself belongs in set 1.

## OWNER QUESTIONS LEFT

- Ruled after this branch's pin, received as R1-R3, NOT folded (P2/P3 work): underscore-group-name,
  numeral-as-label, hit-name-or-call-label.
- Not ruled (kept as the documents have them): the naming items (name case convention, count-argument position,
  sort/sorted, image/preimage names, rx-name-collision, capture-name-spelling); brace-count-underscore; the open "to
  confirm" readings of each entry.
- From r117, still open: bound-argument-in-loop, direct-first, list-under-label, underscore-everywhere,
  spelling-by-scope (derivation run, not ruled), flag-reach-criterion, count-member-edge, zero-bound-alone,
  boundary-in-filter, infinite-operand-tier, quantified-test, class-member-case, case-flag-in-condition,
  case-over-backreference; minus-i-over-result.
- From the restrictions: which remedies exist at a size cap and which targets admit them; the default's direction (a
  lean).

## EVIDENCE AND COMMANDS

- `docs/dev/lanes/predfold1201_evidence/` (CLAUDE.md, `predfold1201_model.py`, `predfold1201_model.out`,
  `predfold1201_sabotage.out`, `predfold1201_succ_decl.tsv`, `blocks_fold1201.py`, `blocks/`).
- Premise: `PREDFIX116_SUCCDIR=<empty dir> timeout 15000 python3 -I -B docs/dev/lanes/predfix116_evidence/predfix116_model.py`
  gave `predfix116_model: 11 checks, 0 failed`, byte-identical to its committed output.
- Model (full): `PREDFOLD1201_SUCCDIR=<empty dir> timeout 15000 python3 -I -B docs/dev/lanes/predfold1201_evidence/predfold1201_model.py`:
  `predfold1201_model: 4 checks, 0 failed` (committed: `predfold1201_model.out`, written with `PREDFOLD1201_READDUMP=1`
  from the full run's dump at this tip; the full run itself ended `4 checks, 1 failed (SUCCESSOR1201)` until the
  four reds were declared). SUCCESSOR1201 read predfix116 `11 checks, 4 failed (OPEN116, SWEEP116, QUOTES116,
  SUCCESSOR116)`, each FAIL line declared verbatim in `predfold1201_succ_decl.tsv` with its reason: its open cells now
  ruled; its re-casing engine (no marks) on the three new mark lines; quotes past its record pin; predfold1132's keys
  moved with the same text. No traceback.
- Sabotage: `PREDFOLD1201_SABOTAGE=sN` for s1..s6 with `PREDFOLD1201_LIGHT=1`, s7 with `PREDFOLD1201_READDUMP=1`:
  `PLANTS1201: 7 plants, caught 7` (committed: `predfold1201_sabotage.out`; s1-s4 P1RUN1201, s5 MARKS1201, s6
  TAGS1201, s7 SUCCESSOR1201).
- Blocks: `python3 -I docs/dev/lanes/predfold1201_evidence/blocks_fold1201.py` then
  `python3 -I docs/dev/lanes/predfold1201_evidence/blocks/blocks_check.py --root .` gives `blocks_check: 8 checks, 0
  failed; plants 8/8 caught; OK` (committed: `blocks/blocks_check.out`).
- Lints: `python3 -I scripts/pred_doc_lint.py` (failed 0); `make -s test-plan-lint`; `make -s test-doc-lint`.

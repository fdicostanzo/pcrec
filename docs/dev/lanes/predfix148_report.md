# Lane predfix148: review r148's ruled dispositions, the manager's three form calls, the review filed (2026-12-02)

Branch `lane/predfix148`, cut from `lane/pred-rev28` at 6f02b5ebe. Opus. Design only: nothing under src/ cli/ lib/
memfn/ tests/ scripts/ was edited.

## STATE AT HANDOFF

- STATE: done. Every disposition the brief assigns to this lane is applied, as are the three form calls. The review
  is filed. Both manager readings are tested. The evidence model and its plants are committed.
- Rulings file `docs/dev/lanes/predfix148_rulings.md`: empty at every re-read (before each commit, before the
  sabotage run, before this report). Last R-n applied: none. So domain-context did not arrive and stays unstated in
  the base files.
- The premise held at 6f02b5ebe:
  - pred_doc_lint gave "checks passed 12622, failed 0";
  - predfold1202d_model gave "8 checks, 0 failed".
- Final verdicts:
  - `predfix148_model: 12 checks, 0 failed` (exit 0);
  - plants s1..s12: each fails exactly its own check (`predfix148_sabotage.out`);
  - pred_doc_lint: "checks passed 12661, failed 0". The WARN L7 (parked.md over its soft cap) was there before;
  - `make -s test-plan-lint` and `make -s test-doc-lint`: both green (rc 0);
  - the carried blocks checker: "8 checks, 0 failed; plants 8/8 caught; OK".
- Declared reds: predfold1202d_model now ends "8 checks, 5 failed (SUCC1202D, PRINCIPLE1202D, EVAL1202D, HISTORY1202D,
  JOIN1202D)". Each FAIL line is declared by its own text in `predfix148_succ_decl.tsv`. The causes:
  - the manager's form calls (a) and (c) move the phrases that PRINCIPLE1202D, HISTORY1202D and JOIN1202D pin;
  - the four ADDED answer lines show up in EVAL1202D's R2 and in the chain under SUCC1202D. No existing answer line
    moved (ANSWERS148);
  - the eval census moved through the details lines only (library.md's base is unchanged);
  - GENFORM1202C, deep in the chain, sees the parked piece restored and extended (RULING-4, GENFORM-6, GENFORM-7).

OWED: none

## RULINGS FOLDED

Every item below comes from the dispositions file (/var/tmp/pcrec-pcrec/scratch/pred/r148_dispositions.md, quoted
whole in the filed review) and from the record entry "2026-12-02 MANAGER — review r148 (absent-domain fold +
predfold1202c): dispositions ruled; domain-context asked". Each finding's text is in
docs/dev/reviews/2026-12-02-r148-predfold1202c.md.

- **GENFORM-1, FIX-NOW.** In optional-entry and optional-general, `(h ?: <5)` = `(h = "0": <5)` becomes "`(h ?: S)`
  is `(h = v: S)` for any v of the domain in S; with none, never".
  - optional-entry also keeps the example "(`"0"` for `<5` on `/(?<h>\d)?x/`)".
  - The defaults line was already qualified and is left as it was.
- **EXAMPLES-1 = GENFORM-4, FIX-NOW, written as the manager's reading TOLD to the owner.** A new bullet in
  optional-general: "The pattern is the FINAL pattern of the definition holding the condition: every `&` pattern
  operand, `~` and lookaround applied, conditions excluded".
  - It quotes his words, "applying a lookaround over a pattern to get the final pattern. ultimately, thats what the
    intersection operation is".
  - The domain is the definition's own, never its use site's (core/principles/binding-fixed).
  - Printed pair: "A second `&` operand" and "A `~` operand". optional-entry's domain bullet points to this bullet
    ("which pattern").
- **RULING-1, FIX-NOW.** "a label of several groups ...; a label no match can set has none" is now marked "the
  manager's reading", after the Ruled clause.
- **RULING-2, FIX-NOW.** Already met by predfold1202d: the library header reads "`pcrec.eval` the same", and "`eval` its
  own module" is gone (FIX148 checks both). A history line says so.
- **RULING-3, FIX-NOW.** In the default-set rulings item, "folded next (not by this lane: ... until that fold)" becomes
  "folded by lane predfold1202c (the pieces now `module: pcrec.math`, ...)".
- **RULING-5, FIX-NOW.** The eval MANAGER entry is now cited as a `(class: MANAGER, no owner words)` rulings item at
  both its tags, core/modules/default-set and lib/builtin/eval. The history lines were already there. The process
  proposal is the manager's and is not done here.
- **GENFORM-2.**
  - DOC: optional-edges' first bullet says "a constant per presence pattern: with every part absent a truth value,
    otherwise a set the present parts are tested against", with the printed `5,` / `4,` pair. The parked piece says
    its scope is ONE label.
  - PLAN: a PROJECTION form in parked/ideas/absent-set, run on `4,` and `,9`. UNLOCK: the read-in-set refusal.
    TRIGGER: the first program that meets it.
- **GENFORM-5, PLAN (done here).** A category-2 block `label-domain` sits between the product and defaults-optional,
  which now depends on it. Its builder is main (the manager's reading). It goes in the carried blocks table and in
  building_blocks.md (counts 74 / 28, the table row, a CARRIED paragraph).
- **GENFORM-6, DOC.**
  - The four warnings are named: `pcrec.test.never`, `pcrec.test.always`, `pcrec.match.never` (a `label:`
    alternative) and `pcrec.default.unused` (generalised, marked a reading).
  - The trigger cites the rule, not "GENFORM-6".
  - It names the remedy that cannot yet be written: the explicit-default spelling inside a computed value, queued.
- **GENFORM-7, PLAN.** A QUANTIFIER form (Q, D) in the parked piece. `!` maps (some, D, S) to (every, D, ~S), run on
  three domains. "With neither D is empty" holds under `some` only. UNLOCK: default-set's every-value form. TRIGGER:
  default-set's own, or the first `!` over a joint or a computed value.
- **GENFORM-8, PLAN.**
  - The model-limit line is in `predfix148_evidence/CLAUDE.md`.
  - The two-depth printed line "A label at two depths" pins "at the read".
  - optional-general has a bullet citing core/labels/one-rule.
- **RULING-4, DOC.** The parked statement is restored to the critics' words ("and with neither D is empty").
  - The proposed home is kept as a bullet.
  - The D-entry sentence and the trigger are marked "(a reading)".
  - The quote of defaults is completed ("at every polarity").
  - The `every` line now points at lib/counting/every, which predfold1202d folded.
- **RULING-6, DOC (yes).** optional-entry and optional-general are dated `ruled 2026-12-02`, with a history clause.
- **RULING-7, DOC.** optional-entry's statement says "some value of its domain (the values it holds in the pattern)".
- **EXAMPLES-2, DOC.** "A condition does not narrow the domain", with the printed line "A narrowing written as a
  condition" against "The same labels, spelled plainly". With `(h: >4)`, only the warning differs.
- **EXAMPLES-3, DOC.** lib/assert/each drops `@each(…)` ("Effects are calls; there is no `@` form").
- **The manager's form calls**, each marked as a manager's reading:
  - (a) core/holes/pattern: the edge warning is given "where the compiler can decide it";
  - (b) lib/builtin/eval: the name comes with `{*} := pcrec`; USING it needs `options.on("eval")`, as the `vm` switch
    does, and is a compile error naming the option until its unit lands; "never by default" stays. The
    core/diagnostics/errors row names `options.on("eval")` too;
  - (c) the five lowered-form causes are restated in source terms:
    - `pcrec.match.never`: "a literal whose count holes' every combination of values is illegal (it names the holes
      and values)";
    - core/holes/count: "Every combination illegal ... naming its count holes and their values";
    - `pcrec.case.fixed`: "an `&` side whose own case flag keeps a letter of the result `fixed`, where that changes an
      answer; it names that side and its flag";
    - `pcrec.search.empty`: "a searched program ...; it names the written parts that can match empty";
    - `pcrec.anchor.whole`: "named where it is written (in a macro body: there, and the call that placed it)".
- **Citations.** Every record entry from absent-domain to the end of the record is cited at each of its tags: 10
  entries, 22 tags. The MANAGER entries are included; the DISCUSSION and OBSERVATION entries get citation-only history
  lines.
- **The review is filed:** docs/dev/reviews/2026-12-02-r148-predfold1202c.md, the critic files in the directory of the
  same name, an INDEX line, and a "Dispositions RULED" section quoting the dispositions whole.

## MANAGER READINGS TESTED

- **(R1) The domain is over the FINAL pattern: SUPPORTED.** DOMAIN148 ran `/(?<h>\d)?x/ & /(?:[5-9])?x/ & (h ?: <5)`
  through libpcre2, with the `&` operand checked whole on the stretch.
  - The final-pattern domain is `5` to `9`. The run gives "WHOLE `x` FAILS, `3x` FAILS, `7x` FAILS / SEARCHED `7x x`
    FAILS / FIND-ALL `7x 3x x` []" (`pcrec.test.never`).
  - `& ~/[0-4]x/` gives the same.
  - Both equal the plain spelling `/(?:(?<h>[5-9]))?x/` in all three modes. So one meaning gives one answer under
    three spellings, as "a group narrowed by its context answers as its plain spelling" already holds for a
    lookaround.
  - The other reading, the domain of the left operand alone (`0` to `9`), parts from it: "WHOLE `x` HOLDS ... /
    SEARCHED `7x x` `x`@1 / FIND-ALL [`x`@1, `x`@4, `x`@6]".
- **(R2) binding-fixed excludes a per-use-site domain: SUPPORTED (no line contradicts it).**
  - Census: 22 printed `?:` lines. None puts a `?:` condition inside a binding that is used elsewhere. The only `?:`
    lines with `...` are single programs (optional-edges, "His example" and "The absent label").
  - Tension, reported and not changed: the record entry "lookarounds at a sequence join" says an edge assertion reads
    the neighbour, so a binding's PATTERN answer can depend on its use site. Under R2 its conditions' domain still
    does not. That is binding-fixed's own split ("What its regex text matches follows regex at its edges"), so it is
    consistent. The domain-context question asks the neighbouring case.

## ANSWERS CHANGED

None moved. ANSWERS148 confirms 0 answer lines moved or removed in core.md, library.md and parked.md against
6f02b5ebe. Four lines were ADDED in core/conditions/form/optional-general, each computed through libpcre2 by
runs148.py:
- "A second `&` operand: WHOLE `x` FAILS, `3x` FAILS, `7x` FAILS / SEARCHED `7x x` FAILS / FIND-ALL `7x 3x x` []"
- "A `~` operand: WHOLE `x` FAILS, `3x` FAILS, `7x` FAILS / SEARCHED `7x x` FAILS / FIND-ALL `7x 3x x` []"
- "A narrowing written as a condition: WHOLE `x` HOLDS, `3x` FAILS, `7x` FAILS / SEARCHED `7x x` `x`@1 / FIND-ALL
  `7x 3x x` [`x`@1, `x`@4, `x`@6]"
- "A label at two depths: WHOLE `3` FAILS, `3,7` FAILS / SEARCHED `3,7 4` FAILS / FIND-ALL `3 3,7` []"

## WHAT MOVED

- **core.md:**
  - optional-entry: status date, statement, the general-form bullet, the domain bullet (the piece is now at its 40-line
    cap);
  - optional-general: status date, the identity bullet, three new bullets and four printed lines, which replace
    `modes: n/a`;
  - optional-edges: the first bullet;
  - core/holes/pattern: the edge line;
  - core/holes/count: the cause sentence;
  - core/diagnostics/warnings: four rows;
  - core/diagnostics/errors: one row.
- **library.md:** lib/builtin/eval (the bullet) and lib/assert/each (the statement and the bullet).
- **parked.md:** parked/ideas/absent-set (statement, trigger, source and bullets, including the quantifier and
  projection forms).
- **Details:**
  - rulings items: the r148 MANAGER entry at optional-entry and optional-general; the eval MANAGER entry at
    default-set and lib/builtin/eval;
  - readings: see DRAFT READINGS ADDED;
  - history lines at every touched piece, plus citation-only lines for the uncited record entries in the range;
  - RULING-3's item.
- **docs/dev/pred/building_blocks.md:** the label-domain row, defaults-optional's depends, the counts and a CARRIED
  paragraph. The data is now `predfix148_evidence/blocks/`.
- **docs/dev/reviews/:** the filed review, its directory and the INDEX line.

## DRAFT READINGS ADDED

- optional-general, three readings:
  - the FINAL pattern (TOLD): SUPPORTED as run (DOMAIN148);
  - a condition does not narrow the domain: SUPPORTED as run (COND148);
  - two depths "at the read": SUPPORTED as run, with the model limit (TWODEPTH148).
- optional-entry: `(h ?: S)` = `(h = v: S)` for v in domain ∩ S: SUPPORTED as run (IDENT148). On the narrowed
  pattern, `(h = "0": <5)` holds on WHOLE `x` while `?:` never holds; v = `5` answers as `?:`.
- core/holes/pattern: "where the compiler can decide": SUPPORTED as consistent (predfold1202d JOIN1202D).
- core/diagnostics/warnings: the source-terms causes: UNTESTABLE (wording; no answer moves).
- lib/builtin/eval: `options.on("eval")`: UNTESTABLE (no matching involved).
- parked/ideas/absent-set:
  - the `!` dual: SUPPORTED as run on three domains (PARKED148);
  - the projection's per-presence `!`: SUPPORTED as run (PARKED148).
- In the parked piece, the scope "ONE label" is the manager's reading, and the generalised `pcrec.default.unused` is a
  reading.

## OWNER QUESTIONS LEFT

Not ruled, so none is applied:
- **domain-context** (ASKED 2026-12-02): is the domain taken over the stretch alone or over any surrounding text, for
  a lookbehind reaching outside the stretch? It did not arrive in the rulings file, and the domain sentence leaves the
  context unstated.
- **sequence-mark**: one character wanted; `...` stays in force.
- **tuple-parts.**
- **zero-bound-alone.**
- **restriction-limit-spelling.**
- **The explicit-default spelling inside a computed value.** The parked piece now names it as the missing remedy of
  the refusal by ability.

Noticed, for the manager:
- The parked piece's generalised `pcrec.default.unused` ("a default or `?:` on a left part that can never be absent")
  is the critics' proposal. The warnings table still states the narrower row.
- predfold1202d did not add a lane-history index entry, and neither does this lane. That follows the predicate lanes'
  precedent; docs/dev/lanes/CLAUDE.md asks for one.

## EVIDENCE AND COMMANDS

Run from the worktree root /home/pcrec/projects/pcrec/worktrees/predfix148:
- `timeout 900 python3 -I -B docs/dev/lanes/predfix148_evidence/predfix148_model.py` gives
  `predfix148_model: 12 checks, 0 failed`, exit 0. Committed as `predfix148_model.out`.
- `PREDFIX148_SABOTAGE=sN` for s1..s12 is committed as `predfix148_sabotage.out`. Each run exits 1 with only its own
  check FAIL:
  - s1 SUCC148 (an undeclared FAIL line);
  - s2 FIX148 (GENFORM-1's old identity);
  - s3 FORM148 ((a) unqualified);
  - s4 DOMAIN148 (the left-operand domain);
  - s5 COND148 (the condition narrows);
  - s6 IDENT148 (`"0"` taken as `?:`);
  - s7 TWODEPTH148 (the union domain);
  - s8 PARKED148 (`!` to `some`);
  - s9 ANSWERS148 (an answer line altered);
  - s10 CITES148 (a citation dropped);
  - s11 REVIEW148 (the INDEX line);
  - s12 BLOCKS148 (the label-domain row dropped).
- `python3 -I -B docs/dev/lanes/predfix148_evidence/runs148.py` prints every run line and domain, including the
  alternative readings.
- `python3 -I -B docs/dev/lanes/predfix148_evidence/blocks/blocks_check.py --root .` gives "8 checks, 0 failed; plants
  8/8 caught; OK".
- Further commands, all green:
  - `python3 -I scripts/pred_doc_lint.py`: "checks passed 12661, failed 0";
  - `make -s test-plan-lint`: rc 0;
  - `make -s test-doc-lint`: rc 0, "checks failed: 0".
- Edits:
  - `fold148_apply.py` (record), plus two hand trims mirrored into it (optional-entry to its 40-line cap; the
    `pcrec.case.fixed` wording);
  - one marked reading in the parked piece;
  - `blocks_fix148.py`.
- The record was not edited.
- Read whole: the record from "2026-12-01 OWNER RULING — optional-general" to its end; the r148 draft and its three
  critic files; the dispositions file; predfold1202d's report and model.

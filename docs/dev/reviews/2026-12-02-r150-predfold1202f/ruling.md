# CRITIC RULING — r150 predfold1202f

## Findings

### RULING-1 — CONFIRMED — doc — effort S — blast: 3 details entries
The superseded ruling ellipsis-sequence ("ellipsis-sequence: let's do it.", `...` the sequence, `..` a compile error)
is still in the `rulings:` field of core/patterns/sequence, core/operators/precedence and core/spellings/syntax-summary
(core_details.md) with no mark. The house marks a ruling that a later one revised in a `rulings:` field this way:
`[REVERSED <date> by <slug> ...]` / `[REVISED IN PART ...]` (12 REVERSED and 15 REVISED in core_details.md). The record
says it outright: sequence-mark "Supersedes ellipsis-sequence's `...` (2026-12-01)". As things stand a reader of the
rulings field sees two live rulings that contradict each other (`..` an error / `..` the sequence). The syntax-summary
slugs line still lists `ellipsis-sequence` and does not list `sequence-mark`.
Repro: `grep -n 'ellipsis-sequence: let' R/subject/core_details.md` → lines 579, 3713, 4669, none prefixed.
Fix: prefix each with `[REVERSED 2026-12-02 by sequence-mark (record "... sequence-mark ...")]`.

### RULING-2 — CONFIRMED — doc — effort S — blast: 5 sentences in core.md + parked.md
Two of the manager's readings appear as rules in the gathering pieces. The record's sequence-mark entry says: "The
manager's readings, to test at the fold: `...` becomes a compile error naming `..` ...; a run of three or more colons
is reserved (a compile error) for a stronger verb." The home pieces mark both as readings (core/patterns/sequence
bullet 1, core/patterns/no-go-back bullet 7, core/operators/precedence's tokens bullet). The places that gather them
do not:
- core/diagnostics/errors, first table row: "three or more dots, `...` (it names `..`); three or more colons (reserved
  for a stronger verb)". The other rows mark their readings "(a reading)".
- core/spellings/placeholders, SEQUENCE row: "`...` a compile error"; ATOMIC row: "a run of three or more colons
  reserved for a stronger verb". Both sit next to "(ruled ...)".
- core/spellings/syntax-summary (status "ruled", "The ruled syntax in one place"), Patterns bullet: "`..` the sequence
  (`...` a compile error; no spacing rule)".
- core/patterns/atomic bullet 3 and parked/ideas/atomic: "a stronger verb (a longer colon run, reserved)". Here the
  idea of keeping a longer colon run for something stronger is his LEAN ("it allows something stronger if we need it").
  Making it a compile error now is the reading.
The reverse also checks out: `::` at `..`'s precedence is marked a reading (precedence row 4, no-go-back bullet 4).
Nothing ruled is presented as a reading.

### RULING-3 — CONFIRMED (by the stated token rule) — design — effort M — blast: precedence, syntax summary, sequence
The fold writes "no spacing rule, the grammar uses no whitespace" (core/patterns/sequence bullet 1; syntax summary
exception 9 cites his "we don't use whitespace in the grammar"). Two things contradict it:
(i) Under its own token rule, "Tokens are read longest first, no spacing rule: `..`, `::`, `?:` are one token each"
(core/operators/precedence), the program `A?::B` (an optional part, then the no-go-back point) reads as `A`, `?:`, `:`,
`B`, not as `A?`, `::`, `B`. So `A?::B` and `A? :: B` differ, and a space is needed: that is a spacing rule. The
precedence details reading "tokens read longest first with no spacing rule ... SUPPORTED as consistent" checked only the
printed programs, and none of them writes `?` before `::`. `A??::B` and `A+?::B` are not affected. Only the bare `?`
collides, through the token `?:`.
(ii) Readings that the fold left in place make whitespace significant: precedence "a blank before a postfix mark
(`x+ ?`, `x {2}`) is a compile error (a reading)", and braces "a `{` standing directly after an operand is a count".
They stand against his "we don't use whitespace in the grammar and i don't want to start now", which the fold now
states as a grammar-wide fact.
Neither is a defect in the ruling. The fold states a principle more broadly than the readings around it allow, and the
`?::` collision is a new consequence for the owner to see (the "adjust later" clause).

### RULING-4 — CONFIRMED — doc — effort S — blast: 1 readings line
core_details.md core/patterns/literals, `readings:`: "the strict subset inside a larger program (`\K`, `(*ACCEPT)`,
`\G`, verbs, callouts refused) — ... RULED on an informal 2026-11-13 entry ... — UNTESTED". The no-go-back ruling admits a
bare `(*SKIP)`, so "verbs ... refused" is now wrong in part. The line is not marked. The file header says: "A reading a
later ruling contradicts is marked SUPERSEDED where found". The base text (core.md literals bullet) and the history line
are correct. This was the one stale sentence the verb-refusal census found. Every other sentence about the verbs
(core.md 321-323, 467-469, 482-483, 3733; parked.md 143) was updated.

### RULING-5 — CONFIRMED — doc (nit) — effort S — blast: parked/ideas/atomic
The fold rewrote this line in parked.md: "Atomic stays here as it was; `(*COMMIT)`, `(*PRUNE)` and a stronger verb ...
are parked with it." But atomic is in the language: core/patterns/atomic is "ruled 2026-12-02", the body is
lib/control/atomic, and its spelling `atomic(…)` was ruled by zero-width-family-spelling. What is still parked is the
other verbs, not atomic. The piece's status date also stays "parked 2026-11-19", although two folds in range
(predfold1202e, predfold1202f) changed its text. Other parked pieces carry later dates.

### RULING-6 — CONFIRMED (PCRE behaviour), SUSPECTED gap — design — effort M — blast: core/patterns/no-go-back, literals
As ruled, the point stands "wherever a sequence can put a point", and a bare `(*SKIP)` in rx text has "the same
meaning". The subject's statement and bullets describe only the top-level case: "a search resumes after it". A sequence
can also sit inside `^A`, `!^A`, `atomic(…)`, a quantified group, or an `&`/`~` operand. In those places PCRE's
`(*SKIP)` behaves differently, and the subject says nothing about them. Run (libpcre2 10.46, default options,
ruling/ctx.py), FIND-ALL `aab ac`:
- `(?=a(*SKIP)b)\w` gives [(1,2)], the same as `(?=ab)\w`: no effect inside a lookahead. `(?!a(*SKIP)b)\w` matches
  `(?!ab)\w` the same way.
- `(?>a(*SKIP)b)|a` gives [(1,3)] where `(?>ab)|a` gives [(0,1),(1,3),(4,5)]: inside atomic the verb escapes and kills
  the sibling branch.
- `(?:a(*SKIP)b)+|a` gives [(1,3)] where `(?:ab)+|a` gives [(0,1),(1,3),(4,5)].
So `^(A :: B)` would be a silent no-op, while `atomic(A :: B) | C` changes answers outside its own operand. For a
filter operand (`X & (A :: B)`) the sentence "a search resumes after it" has no search to apply to. Confirming the gap
needs a ruling or a marked reading on these placements, or a compile error. The ruling itself is folded faithfully.
This is a gap the ruling's "wherever" opened.

### RULING-7 — SUSPECTED — doc — effort S — blast: one reading
The no-go-back bullet "It does not by itself push a program onto the VM: the search restarts at the point" (the
manager's reading, UNTESTED) gives the restart as its only ground. The fold's own WHOLE witness, and the after-freeze
record entry ("`(*SKIP)` also forbids going back INTO the left part's choices"), show the verb also cuts paths by
priority within one attempt (`/a|ab/ :: "c"` fails on `abc`), as an atomic group does. The reading's stated ground does
not cover that half. Its details line admits it ("cuts paths by their order, as an atomic group does"), but the core.md
bullet does not. To confirm: the DFA category of atomic in today's documents (the all-dfa request), applied to the
point.

### RULING-8 — CONFIRMED — drift map (for the NEXT fold; not a defect of this one) — blast: syntax summary, export
How the FREEZE DRIFT entries map onto the subject's sentences:
(1) "`A :: B` of 2026-11-17 was not atomic". CONFIRMED by core/patterns/atomic bullet 3 ("a different thing, not
atomic"), the no-go-back bullet "Not atomic", its rejected line (`(?>A)B` restarts inside A's text), and the bracketed
correction inside parked_details' copied item-19 text. Its "within one attempt the two agree" is consistent with the
header ("nothing before the point is retried"). No contradiction.
(2) "pcrec-first-level: adopt" (`import`, `export`, `options`, `warn`, `eval` under `sys`). CONTRADICTED by
core/spellings/syntax-summary bullet 1: "an effect is a call standing alone (`options.on(…)`, `warn.off(…)`,
`export(…)` ...); the provided names live in `pcrec` (`{*} := pcrec`)". After the drift, `{*} := pcrec` no longer makes
these bare; `{*} := pcrec.sys` does. It also contradicts the corrected re-export spelling "`rx := import("rx")` then
`export("rx")`" (lib/builtin/export and core/modules/map rulings fields), which is bare under `{*} := pcrec`.
(3) Tip "WITHDRAWN ... `::` does change WHOLE answers". CONFIRMED: core.md no-go-back bullet 6 ("It changes a WHOLE
answer too ... `/a|ab/ :: "c"` fails on `abc`") and the line "Before alternatives". No subject sentence says `::` never
changes a WHOLE answer (grep "never change|no later start": only the NOT SUPPORTED reading in core_details). One gap:
that reading says its source is "brief predfold1202f R4", but the tip entry says the line was TOLD to the owner while
asking no-go-back. The next fold should record it as told, then withdrawn.

### RULING-9 — CONFIRMED — maintenance (nit) — effort S — blast: wording
Defined terms that already have another sense:
- "domain": the number domain (core/values/number-domain: "ONE domain for every number operation"; core/principles/
  nothing-outside-domain: "Arithmetic outside its domain"). The fold's "one domain for every mode" (optional-general)
  echoes that wording for a different thing, the label's value set. optional-entry's computed-value lines
  (`math.add($a, 5) ?: <8`) use both senses in one program. Suggestion: write "the label's domain" at first use in
  domain-context's sentence.
- "point": this matches the existing sense "at its point" (the zero-width table in core/model; core/conditions/
  in-sequence "Zero width at its point"). Consistent, HELD. Not to be confused with composed-at-point, which is a point
  of use in the source. That is a different sense but does not collide.
- "no-go-back": no other sense. HELD.

## PROBED-AND-HELD

- TAGS: every in-range entry (5: predfix149, domain-context DISCUSSION, domain-context, no-go-back, sequence-mark)
  is cited by its record heading in the details entry of EVERY tag on its tags line. 15 of 15 tag×entry pairs were
  checked by ruling/tagcheck.py. The r148 asking entry is cited in optional-general/optional-entry.
- QUOTES: every quoted owner string in the fold.diff added lines and across the six documents (keyword-filtered, joined
  across lines) was checked word for word against COND-FAMILY.freeze.md (ruling/quotes.py, quotes2.py). All of his
  words match. The one exception is a marked elision: "no spaces restriction ... we don't use whitespace in the grammar
  and i don't want to start now" (sequence rejected line). It omits "to me, the date..month is clear. also,", which is
  acceptable. Unmatched strings were code fragments, line names, or verbatim old document text.
- Ruled vs reading: domain-context (b), "one domain for every mode, decided once at compile time", is ruled as asked.
  The empty-domain sentence is marked as the manager's reading. The meaning of no-go-back is all present and none added
  (`(*SKIP)` at the point; wherever a sequence puts a point; `(*SKIP)` admitted in rx text; COMMIT/PRUNE parked; only
  where written). "never added by the compiler" is equivalent to "only where written". The sequence-mark (b) fold has
  `..`, `::`, no spacing rule, and the dropped-dot risk with "adjust later". `::` at `..`'s precedence is marked a
  reading. Exceptions: RULING-2.
- Pairs with earlier rulings: ellipsis-sequence is superseded explicitly (marking: RULING-1). dotdot-is-sequence and
  number-or-text-literal ("`..` freed") agree again. The 2026-11-17 atomic-search/`A :: B` entry agrees ("don't go back
  into A" = no retry before the point; atomic keeps PCRE's meaning). The verb refusal in literals is narrowed correctly
  in the base text (stale reading: RULING-4). optional-general/absent-domain (a) agree: the domain is still "the values
  the label holds in some match", now with any surrounding text.
- FOLD CENSUS: base documents. `...` remaining: core 19, library 4, parked 2, building_blocks 3. All are quotes,
  English "etc." ellipses, or code elisions; none is an operator. The census.out classes mislabel some of them (core
  3085/3131/99/132 are his words but tagged "prose"; parked 458/542 are the manager's readings but tagged "his-words";
  core 607 is a line name). That is harmless: no operator use. No sentence describes `..` as an error naming `...`
  outside history. No base sentence equates `::` with `(?>A)B` (parked_details' copy carries a bracketed correction).
  No unmarked domain-(a)/stretch-alone sentence: core 506/517 are operand-context's filter-operand rule, a different
  matter.
- Default options vs the helper's NO_START_OPTIMIZE/NO_AUTO_POSSESS/NO_DOTSTAR_ANCHOR: for `(*SKIP)` the answers are
  identical. The 3 printed no-go-back lines all reproduce under both option sets. A pool of 12x12 `(?:A)(*SKIP)(?:B)` x
  121 subjects over `ab ` of length 0-4 gave 17424 mode-triples and 0 differences (ruling/opts.py, libpcre2 10.46).
- MINIMUM WITNESS LENGTH: 3 (`abc` for `/a|ab/ :: "c"`; `?::` collision: 5-character program `A?::B`).
Counts: 9 findings (CONFIRMED 7, SUSPECTED 1, CONFIRMED-PCRE/SUSPECTED-gap 1); 15 tag pairs; 5 in-range entries;
17424 + 8 + 3 probe cases.

CRITIC COMPLETE

# Predicate-language manager: wake-up brief

Rewritten 2026-12-02 (evening), thirteenth session. NOTHING IS IN FLIGHT on the predicate side: no lane, no round,
no cron. Committed docs win on any disagreement.

## State

- Branch `lane/pred-rev28` (worktree `worktrees/pred`), synced with main after main merged P-81 (ef30dacf0, pushed).
  plan-lint, doc-lint, pred_doc_lint green. Chain head: docs/dev/lanes/predfix150_evidence/predfix150_model.py
  ("16 checks, 0 failed"); chain models pin their record range at an END entry (r150 EVIDENCE-1).
- Delivered today: P-79 (graph-form source-origin need; main carried it into [GRAPH-FORM]), P-80, P-81. Reviews
  r148, r149, r150 filed. Main prunes lanes predfold1202c..g, predfix148..150.

## Ruled 2026-12-02 (the record wins; COND-FAMILY.md)

absent-domain (a) (the values the label holds in the DOMAIN PATTERN: the definition's final pattern with its
conditions removed, control constructs kept); domain-context (b) (over any surrounding text, one domain for every
mode); source-terms-diagnostics (every diagnostic speaks the source; origins survive rewrites, main's block);
zero-count-accept (main's side, M-6: a `{0}` section vanishes before the lookbehind bound check);
no-go-back (`::` = PCRE's (*SKIP)); point-scope CONFINED (to the operand written in, `|` alternatives included: the
manager's reading, told); sequence-mark (`..` the sequence, `...` an error, no spacing rule, dropped-dot slip a known
risk); colon-lexing (`x?::y`; extra-colon slip to the warning; a leading `::` an error); pcrec-first-level (short
first level; `sys` = import/export/options/warn/eval; families date/json/file/text; eval only under
`sys.options.on("eval")`). Settled by the manager: math/assert/json/eval into `pcrec` (then by first-level).
Ideas parked: absent-set (general form of an absent part), skip-over (a search-level "step over X").

## Question queue (one per turn; /q)

1. rx-skip-scope: does confined bind a `(*SKIP)` written inside rx text (`/"[^"]*"(*SKIP)(*FAIL)|\w+/` gives PCRE's
   [`say`, `now`] alone, every word as a `|` operand)? predfix150's report lists the contradictions.
2. bare-label-pattern (his proposal 3: a bare label in a binding position read as `pattern(label)`; paths already
   place the part, ruled 2026-11-28).
3. namespace-construction (sub-namespaces: a file imported and re-exported with `export("rx")` now; an inline
   namespace literal with `:=` entries later).
Deferred by their own triggers: tuple-parts, zero-bound-alone, restriction-limit-spelling, the explicit-default
spelling inside a computed value (spellings pass).

## For the next fold

r150 RULING-9 (doc nit: "the label's domain" at first use; "domain" also names the number domain).

## Housekeeping

- worktree `predref` has old uncommitted changes: mine to resolve; look before touching.
- r114 F21 (no blank line inside a bullet lint clause): pred_doc_lint code, a scripts lane (main's).

## Lessons (this session)

- Re-run the premise test MYSELF at a lane's cut commit before launching; my own record appends broke one premise.
- A record entry I append after a lane's cut is out of its range: say so in its rulings file at once.
- Never tell the owner a property I have not run on a pool ("WHOLE never changes" was false).
- libpcre2 runs on backtracking-control questions: compile with no-auto-possess and no-start-optimize.
- Never SendMessage a stopped lane unless I want it resumed (it was wanted once today: predfold1202d).

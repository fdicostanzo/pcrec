# Predicate-language manager: wake-up brief

Rewritten 2026-12-03 (early), closing the thirteenth session. NOTHING IS IN FLIGHT: no lane, no round, no cron.
Committed docs win on any disagreement.

## State

- Branch `lane/pred-rev28` (worktree `worktrees/pred`). Delivered P-82 to main (pending merge at close). plan-lint,
  doc-lint, pred_doc_lint green. Chain head: docs/dev/lanes/predfix151_evidence/predfix151_model.py ("20 checks, 0
  failed"); chain models pin their record range at an END entry.
- Reviews filed 12-02: r148, r149, r150, r151. Main prunes lanes predfold1202c..h, predfix148..151.

## Ruled 2026-12-02 (the record wins; COND-FAMILY.md)

absent-domain (a); domain-context (b); source-terms-diagnostics; zero-count-accept (main's side); no-go-back (`::` =
PCRE's (*SKIP)); point-scope CONFINED (`|` alternatives included); sequence-mark (`..`; `...` an error); colon-lexing;
pcrec-first-level; rx-skip-scope (a) (PCRE's inside a literal, confined at its edge, a warning); bare-label-pattern (a
bare label is its PATTERN; `$x` the exact text); bare-label-clash; own-name recursion (UNDER CONSTRUCTION; label cycles
and forward use too, a reading); namespace-construction ((a) file per namespace now; (b) inline literal his lean for
later, parked); bare-name-conditions (left of `:` a bare label is the PLACEMENT, his word: the labelled group where it is
set; elsewhere its pattern); optional-on-always-set (a warning); label-rhs-binding (a label may not be SET to the name of
a binding in scope; the shorthand reads through the placed binding); clash-spread-names (spread names are bindings;
`{*}` the ad hoc convenience); strict-spelling (`pcrec.names.spread` warning off by default; strict =
`sys.warn.error`). Withdrawn readings: "WHOLE never changes", "only the label form takes `?:`", "a placed copy sets no
labels" (placed-part rules: its labels come with it, behind its gate).
Ideas parked: absent-set, skip-over, namespace-in-file, spread-names-yield.

## Vocabulary (his)

"placement" = the labelled group where it is set (its match); the pattern put in position is "the pattern", never
"placement".

## Question queue (one per turn; /q)

1. named-group-binding-name: does label-rhs-binding also cover a named group `(?<A>…)` in rx text named like a binding
   in scope? (predfix151's reading (3) assumes yes; PCRE's own names make it less obvious.)
2. bare-name-in-hole (r151 F11): is a bare label inside `${x}` pattern position (the hole's content is "the value side")?
Deferred by their own triggers: binding-own-name (when recursion's meaning is built), tuple-parts, zero-bound-alone,
restriction-limit-spelling, the explicit-default spelling inside a computed value.

## Tell him at next wake

One printed answer moved under clash-spread-names: call-prefix's "A part label named like the macro" is now a compile
error.

## Housekeeping

- worktree `predref` has old uncommitted changes: mine to resolve; look before touching.
- r114 F21 lint clause: a scripts lane (main's).

## Lessons (this session)

- Re-run the premise MYSELF at a lane's cut; my own record appends broke premises twice (a tag the lint did not know).
- A lane that backgrounds a long run can idle for hours on a missed notice: check its run log when it goes quiet.
- A same-night ruling can make an older shorthand illegal: re-derive documented expansions (r151 F1).
- Never tell the owner a property I have not run or read in the ruled text ("only the label form takes `?:`" was false
  by optional-edges).
- libpcre2 runs on backtracking-control questions: no-auto-possess and no-start-optimize.

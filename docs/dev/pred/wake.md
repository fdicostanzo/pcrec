# Predicate-language manager: wake-up brief

Rewritten 2026-11-28 (night), at the CLOSE of the eleventh predicate-manager session (the owner typed /close).
NOTHING IS IN FLIGHT: no lane, no round, no cron, nothing in the box queue. Committed docs win on any disagreement.

## State

- Branch `lane/pred-rev28` (worktree `worktrees/pred`), tip = the close commit; pred_doc_lint 11412/0; plan-lint
  and doc-lint green.
- ON MAIN (pushed): P-37 (0e9b4366c, review r114) and P-38 (85610ad5d, review r115): everything ruled 2026-11-28
  through gate-beside-optional.
- ON THE BRANCH, FOLDED BUT NOT REVIEWED, NOT DELIVERED (lane predfold1132, merged at cf2c854a4; report
  `docs/dev/lanes/predfold1132_report.md`; model 10 checks 0 failed, plants 13/13):
  settings-counted-where-set; reference-forms; resolve-then-insert (new piece core/holes/resolve; in-filter
  restated; the `pcrec.flags.filter` warning withdrawn; `any_case` defined by its body); r115's two
  simplification units (one sentence for "a level and its names" in core/labels/rule/gates; "the last placement"
  once in core/labels/flow). Two printed lines moved, HOLDS to FAILS: `/(?i)${C}/` with
  C := `/[a-z]x/ & /[A-Z]x/`, and any_case's row three. TOLD to the owner: the first; NOT YET TOLD: that exactly
  two moved and no other answer did.
- FIRST WORK next session, BEFORE the first question: ask main for the next review number (r116 was next free),
  launch ONE critic round (design) on the fold af66eb13a..cf2c854a4, rule its dispositions, run a fix lane that
  files the review, merge, three checks, deliver as P-40. In the coordinator prompt say: delete in a scratch
  clone only by absolute path (`git -C clone rm`, `find clone -delete`), never `rm` over `$(ls glob)` (P-39).
- Worktrees predfold1129, predfix114, predfold1130, predfold1131, predfix115 are main's to prune; predfold1132
  after P-40.

## What the session ruled (2026-11-28; the documents and the record win)

- Morning (P-37): one gate rule for bindings, calls and parameters; last-placement; one-path over full paths;
  stacked labels ordered; a list is no step; branch-in-loop an error for now.
- Evening (P-38): group-over-hole; gate-beside-direct-branch and gate-beside-optional (THE SENTENCE: a read never
  reaches a setting by passing a gate, per match); reference-placed-twice ("one rule for a read whichever way it
  is spelled"); argument-level-names (a label on a use sets the level's name, never adds a level; one level, a
  name on each side); caller-reads-placed-part; last-placement-warning (off by default); argument-kinds (symbol
  `a=`, label reference `=date` / `=(=year)` sent plain; `$`, `@` are uses); symbol-two-names (`S(_=)` declines;
  the chain dropped); symbol-through-call (the parameter's name is internal); two-caller-names (both legal).
- Night (on the branch): settings-counted-where-set; reference-forms ("a reference argument is anything a plain
  read could name at that point"); resolve-then-insert (his model: macros are "more like functions with local
  scope"; a pattern argument and a hole's expression resolve to ONE pattern, which is sent or placed; an explicit
  `i` applies to that pattern, PCRE's rule on regex text, widening by case on the result of `&` or `~`; what
  cannot yield a pattern is a compile error; reverses flags-in-filter of 2026-11-19; hole-flags stands).

## The question queue (one per turn; each carries its DFA category)

1. From predfold1132: **minus-i-over-result** (what an explicit `-i` around a place does to the result of `&` or
   `~`; unruled, the evidence refuses it); **grid3-d-where** (a name both sides of `&` set, sent as a reference:
   is the ambiguous-reference error reported at the call? my reading: yes).
2. Told, no objection yet (stay "the manager's reading"): `$a` on a symbol inside its own body is legal; the
   warning covers an explicit label mentioned twice; how the warning is turned on; `$n` in a body's value hole.
3. NOT questions (the record answers them; do not ask): leaving out a symbol argument (never omitted without a
   declared default, 2026-11-23); `!A` on a consuming pattern and a lookbehind operator (errors / no operator
   "for now", 2026-11-27).
4. Older open pieces (`scripts/entry -g . -p predicates --state open`): condition-group (a group holding only
   conditions under a quantifier); number-in-loop; optional-entry-edges, optional-label-general; tuple-parts
   (positional); export-choice; default-imports; the map's open edges. Parked with triggers: branch-last-pass,
   declared label interface, chain, array argument, placed-path-name.

## Lessons of this session (rules went to main as proposed skill edits in P-37, P-38, P-39)

- A direct fold that MOVES A PRINTED LINE reddens the in-force model: run the newest model after the edit (2 s);
  if a sweep reddens, record only and batch into a lane.
- Lanes stall if they end a turn waiting for an event: every brief now says "nothing will notify you; run in the
  foreground". Check a quiet lane with `ps` and its scratch logs.
- One critic round can cover two folds; late owner answers travel to the FIX lane as R-n.
- A ruling that reclassifies a construct moves lines outside the diff (`hits.g`): briefs ask for a grep of every
  printed use.
- DELETIONS by agents: absolute paths only; an agent's `rm` over `$(ls glob)` deleted main's root CLAUDE.md.
- I told him something as "Run" before running it (the `anysmall` line), and one false "same answers either way"
  (the negative lookahead). Run first; when I say "no difference", say over what.
- When two readings are offered, look for the third and say so (the alternation's "own label, unset otherwise").
- His corrections this session were all UNIFICATIONS: labels are to placements; a label sets a level; symbol and
  reference differ by direction; macros are functions and a hole is the same. When two of his rulings meet, bring
  him the conflict as a table and ask what the one rule is; do not defend the special case (I leaned to the
  any_case body, then to native; his resolve-then-insert made both the same).
- Before asking from a "later" list, grep the record: three of four queued items were already answered.

## READ, IN THIS ORDER, next session

1. The skill; the memory index to its END.
2. This file; `from_main.md`; `to_main.md` from P-38.
3. The record from "2026-11-28 OWNER RULING — settings-counted-where-set" to the end.
4. core.md pieces core/holes/resolve, core/holes/flags/in-filter, core/labels/rule/gates, core/labels/flow,
   core/operators/bindings/reference-call; library.md lib/modifiers/any-case; `predfold1132_report.md`.
5. `journal.md` from "2026-11-28 — eleventh session".

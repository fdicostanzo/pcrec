# Predicate-language manager: wake-up brief

Rewritten 2026-11-28 (evening), in the eleventh predicate-manager session. NOTHING IS IN FLIGHT: no lane, no round,
no cron, nothing in the box queue. Committed docs win on any disagreement.

## State

- Branch `lane/pred-rev28` (worktree `worktrees/pred`) = main 85610ad5d plus record/journal commits; pred_doc_lint
  11309/0; plan-lint and doc-lint green.
- ON MAIN (pushed): P-37 (0e9b4366c: the morning's eleven rulings, review r114) and P-38 (85610ad5d: the evening's
  rulings, lanes predfold1130, predfold1131, predfix115, review r115). Worktrees predfold1129, predfix114,
  predfold1130, predfold1131, predfix115 are main's to prune. Next free review number: r116 (ask main first).
- RULED 2026-11-28 evening and IN THE DOCUMENTS: group-over-hole (a group exactly around a hole is the gate's
  name); gate-beside-direct-branch (error) and gate-beside-optional (THE SENTENCE: a read never reaches a setting
  by passing a gate, per match; sequence and `&` legal, `|` and optional errors); reference-placed-twice (the
  last; "one rule for a read whichever way it is spelled"); argument-level-names (a label on a use sets the
  level's name, never adds a level; an argument's place is one level with a name on each side);
  caller-reads-placed-part (an argument never placed, or only a part placed: reads are errors; path-as-name
  parked); last-placement-warning (exists, OFF by default); argument-kinds (pattern; symbol `a=` head and call,
  replacing `a:`; label reference `=date`, with a list `=(=year)`, sent plain; `$` and `@` are uses; array
  argument parked; line 3 WITHDRAWN); symbol-two-names (the parameter's name inside, the caller's name or none
  outside; `S(_=)` declines; the chain `[a = b = A]` DROPPED, parked); symbol-through-call (the parameter's name
  is internal: `S.a` an error); two-caller-names (both legal: a symbol adds a caller-side name, never removes one).
- RULED and NOT FOLDED: **settings-counted-where-set** (a body placing its argument twice gives the caller's name
  two settings; plain read the last, group question both, index both, the warning fires). Fold it in the NEXT
  FOLD LANE with r115's PLAN items: ONE defining sentence for "a level and its names/sides" (stated about nine
  times; home core/labels/rule/gates), "the last placement" stated once (home core/labels/flow).
- INCIDENT (closed): the r115 coordinator deleted the main tree's root CLAUDE.md by `rm` over `$(ls glob)`; main
  restored it; P-39 notice with a proposed critic-skill line. In coordinator prompts say: delete in a scratch
  clone only by absolute path (`git -C clone rm`, `find clone -delete`).

## The question queue (one per turn; each carries its DFA category)

1. Leaving out a symbol argument (today: an error, "never omitted", 2026-11-23; "omitted means `_=`" was told,
   not ruled; ties to the open rule on omitted arguments/positional).
2. `!A` on a consuming pattern as `(?!A)`; a lookbehind operator's spelling.
3. Told, no objection yet (mark stays "the manager's reading"): `$a` on a symbol inside its own body is legal;
   the warning also covers an explicit label mentioned twice; how the warning is turned on (a spelling).
4. Reference argument forms left as open cells by r115 GRID-3: a path as the argument (`small(d.year)`), a
   reference forwarded by a body (`R2(=n) := big(n)`), a symbol's caller name as a reference, `$n` in a value hole.
5. Older, from the documents (`scripts/entry -g . -p predicates --state open`): the map's open edges;
   export-choice; any-case-body; numbers in a loop; optional-edges; quantified group; default-set members;
   positional. Parked with triggers: branch-last-pass, declared label interface, chain, array argument,
   placed-path-name.

## Lessons (mine to keep; rules went to main in P-37/P-38/P-39 as proposed skill edits)

- A direct fold that MOVES A PRINTED LINE reddens the in-force model: run the newest model after the edit (2 s);
  if a sweep reddens, record only and batch into a lane.
- Lanes stall if they end a turn "waiting for an event": the brief says run in the foreground, nothing notifies.
  Check a quiet lane with `ps` and its scratch logs; nudge with the log's last line.
- One critic round can cover two folds; late owner answers travel to the FIX lane as R-n (three did).
- A ruling that reclassifies a construct moves lines outside the diff (`hits.g`): grep every printed use.
- I told him something as "Run" before running it once (the `anysmall` line); run first, always.
- When I offer two readings, look for the third ("own label, unset otherwise" at the alternation) and say so.
- He supplies the unifying premise ("labels are to placements"; "a label sets a level"; direction of symbol vs
  reference). Bring him the conflict of two rulings as a table, not my derivation.
- The hook blocks every `cd X && ...`: use `(cd X && ...)` or absolute paths. Lanes reply to `main`.

## READ, IN THIS ORDER, next session

1. The skill; the memory index to its END.
2. This file; `from_main.md`; `to_main.md` from P-38.
3. The record from "2026-11-28 OWNER RULING — group-over-hole" to the end.
4. core.md pieces core/labels/rule/gates, one-path, group-node, core/labels/paths/placed-part, binding-prefix,
   core/operators/bindings/label-variables, reference, reference-call.
5. `journal.md` from "2026-11-28 — eleventh session".

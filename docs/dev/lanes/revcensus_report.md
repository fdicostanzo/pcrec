# Lane revcensus report: pcrec-to-predicate reverse census

STATE: delivered. Deliverable: Part 2 of docs/dev/twin_census_2026-12-04.md (pointer line under Part 1's title; docs/dev/CLAUDE.md line updated). Read-only census; no src/, no make, no suites.

## Premise test

`build/pcrec --list-syntax | grep -v '^#' | wc -l` prints 144 rows (116 built, 11 unbuilt, 17 not applicable: 11 base + 6 rejected). `--list-families` 114 families; `--list-verbs` 50 rows (separate table). No `--list-modules` exists; the module column (21 values with `code-c`) is the list, per cli.md 1.17¶3. The registry listing was produced, so the stop rule did not fire.

## Method

Rows grouped by module and spelling family into 25 feature groups with a script (scratch grp.py; every one of the 144 rows assigned once, total checked) plus the base grammar (not registry rows). Caller-facing features (22) taken from cli.md, rxt_format.md, match_api.md, vars.md, subst_api.md, limits.md, tuning.md headings and `--help`. Predicate homes read from core.md, library.md, parked.md and building_blocks.md by line; "home by literal" rests on core.md:299-303 (a literal is full PCRE plus the hole). RUN checks: 30 single compiles with the main tree's build/pcrec (built, unbuilt, refused, vars, subst). No libpcre2 run; no PCRE2 source read.

## Summary

Table P: 144 rows in 25 groups: HOME 88, PARTIAL 56, NONE 0 (all carried by the literal clause; narrowed for `\G`, `\K`, `(*ACCEPT)`, callouts in a larger program, UCP/UTF, recursion root, program options). Table K: 22 caller-facing features: HOME 1, PARTIAL 12, NONE 9. Eight spelling clashes (clash 1 is the owner's `${...}`). Predicate leans on two pcrec forms that are unbuilt or refused: `(?|` (unbuilt, used by `rx.repeat`) and `(*SKIP)` (refused, the no-go-back point).

## No-home list

1. Runtime variables `${name}`: the spelling is taken by the compile-time hole; nearest piece `param(rx)`.
2. Substitution templates (`--subst`).
3. Match-time budgets and give-up outcomes.
4. Start offset, anchored match-here, working-storage entries.
5. (mirror) 11 unbuilt registry rows; predicate leans on `(?|` and `(*SKIP)`.
6. `.rxt` test machinery.
7. Introspection and listings.
8. Optimization and size axes (restriction mechanism exists, no axes).
9. Module gate `--features`.
10. Emission controls (`-p`, `--emit-main`, `-o`, `target`).
11. Analysis/measurement data surfaces.
12. Encoding as a program option.
13. User-written embedded code in rx text.

Spelling clashes: `${...}` (variable vs hole), template `${n} $name $0 $&` vs predicate reads and `$0`, `(?&name)` vs a bare label, `(?<_x>` private names, `\k<x>` capture vs `$x` label, `site.group` name vs path, `^` operator vs anchor, `$` before `{`.

## STATE AT HANDOFF

Committed on lane/revcensus. Last ruling applied: none (revcensus_rulings.md empty at start and at the last check; no R-n). Owed runs: none. Part 2 counts are the author's reading of the cited lines (stated in the memo); nothing was run against libpcre2.

OWED: none

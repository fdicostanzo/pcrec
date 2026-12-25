# blockstate: main's 15 shared core blocks, what is built, and which one is next

Facts only; tree `0f394d05b` (2026-12-25). Nothing was built, run as a census, or designed.

## Summary

1. Main has 15 category-1 blocks: **3 built, 9 built in part, 3 not built** (tag edges, pattern holes, tag registers).
2. **Next block: tag edges** (`tag-edges`, [CHECKERS] U5). All it needs is built, and four later blocks wait for it.
3. **Its size, a judgment from landed units:** about 1,500 to 5,000 changed source lines and 3 to 6 days, after a design step.
4. **Alone it moves no pattern of ours.** The gain comes with the next block, tag registers: up to 374 captures-only patterns.
5. That 374 is a count of patterns, not of speed. No run shows how much time they would save.
6. The exact-span checker row is already built (`A & B`). What is left of it is the label-bounded form, which needs tag edges.
7. The captures steps under way (U4c, U4d) use fixed offsets. They build no tag edge and no register.
8. Second choice: the case mark (`char-edge-case-mark`), if predicate front-end work starts first; it would be its first writer.

## Decisions

None taken. No owner question is added by this lane.

## 1. The 15 blocks today

Count check: rows of `predfix149_evidence/blocks/blocks.tsv` with category 1 and builder's first word `main` = **15**.
The TSV's status column is from 2026-12-02 and is out of date for rows 2, 7, 13 and 14 at least.

| # | block: meaning (example) | today, proof | missing | waits for |
|---|---|---|---|---|
| 1 | `char-edge-case-mark`: each character edge remembers who decided its case (`(?i)a` against `a` under `-i`) | IN PART. `CaseMark` and `NState.mark` declared, `src/core/internal.h:3036`, `:3190`; always UNRECORDED. Fold still at `src/parse/parse.c:686` | the AST marks, the as-written set, a writer (checkers.md U8) | no block. U8 names the front end's first writer. Owner: case-relation-beyond-ascii |
| 2 | `syntax-graph`: the syntax tree both languages lower from | IN PART. Today's AST, widened with `A_BOOL` (`internal.h` AKind; U7) | a hole kind, an evaluated-region kind, the case leaf | row 1. No writer exists for the missing kinds |
| 3 | `pcre-literal-parse`: a `/.../` literal read as full PCRE | IN PART. `src/parse/parse.c`; `&`/`~` package `registry.c:158`, pattern_language.md §7.13 | the hole mark; `(?<:name>...)` (ruled D208, 0 hits in `src/parse/`) | rows 2, pred's `compile-error-refusal` |
| 4 | `priority-nfa`: ordered-epsilon NFA | BUILT. `pcrec_build_nfa`, `src/ir/nfa.c:1349` | none | none |
| 5 | `subset-dfa-min`: subset DFA, minimized | BUILT. `src/ir/dfa.c:4520`, `src/opt/minimize.c:135`; [DFA-MIN-FAST] completed | none | none |
| 6 | `tag-edges`: group open/close marks in the automaton | NOT. No `N_TAG` in `src/`. Designed: checkers.md Part 4, tdfa_arch.md (accepted 12-12) | tag node, tags in the state key, operations column, minimizer input | row 4 (met) |
| 7 | `checker-product`: `A&B`, `A&~B` (`\d+&~13`) | IN PART. U7a-U7e landed, public, off by default (`ac26c9637`, `select_engine.c:625`, §7.13) | labels in operands (captures refused, §7.13¶3a); lockstep choice; product-edge case marks | rows 6, 1. Owner: right-labels-pass |
| 8 | `state-cap-behaviour`: what a program may compile into, and the error past it | IN PART. Cap 32,000 (`limits.def:163`), decline to VM or refuse under `--engine=dfa`; D219: `&` has no own cap | a stated target, `vm` switch, error naming the piece | pred's `compile-error-refusal`. Owner: size-policy remedies |
| 9 | `definition-scope`: a definition means what its own file says | IN PART. Composer, `src/parse/rxt_compose.c:1` ([DD-13b] completed) | label scope, arguments | pred's `expression-parser`, `set-value`. Owner: bound-argument-in-loop, spelling-by-scope |
| 10 | `hole-pattern`: `${X}` inserted as `(?:X)` | NOT. The composer binds calls by name; `${name}` today is the run-time `vars` module, a different thing | the textual hole, several values, zero values | row 9, pred's `kind-check`. Owner: underscore-everywhere |
| 11 | `label-tags-runtime`: a label's value while matching | IN PART. VM capture slots, with PCRE's rules; reset on entering a branching is not built | the label rule; values on the DFA | row 6. Owner: label-only-group spelling |
| 12 | `mode-driver`: whole, search, find-all | BUILT. Match, search, `_next` entries; whole = `(?:P)\z` (match_api.md §3.6) | none | none |
| 13 | `lookahead-obligation`: a lookaround judged inside the DFA (`(?=ab)a.`) | IN PART. Bounded, capture-free lookarounds, default since `0ee804f35` | unbounded mid-path lookahead, captures inside (U6); `^A` | rows 7, 6. Owner: look-label-past-stretch; U6 against D164 add. 2 client 8 |
| 14 | `tagged-dfa-registers`: the DFA finds group positions with registers (`(a+)(b+)`) | NOT. U1-U4b are fixed offsets (`9d3f6fb0b`, `21d1fe2ac`); U4c, U4d have no tags (fixcap_design.md §8) | determinization with operations, register allocation, emission | rows 6, 5, 11 (tdfa_arch.md: row 11 not needed for PCRE captures) |
| 15 | `effects-capture`: what the caller gets back as captures | IN PART. The match API's capture output (match_api.md §5) | the plain `capture("name")` request, never under `~` | row 11, pred's `path-resolver`, `condition-record` |

## 2. The blocks that can start

Not finished and needing only blocks that are built: rows 6 and 1 (row 2 follows row 1). Rows 14 and 13 follow row 6.

**Landed units to compare with** (`git log --no-merges --numstat -- src cli lib`, subjects by lane prefix, so approximate;
review counts are files in `docs/dev/reviews/`):

| unit | src commits | lines + / - | build days | review rounds |
|---|---|---|---|---|
| [ENG-TDFA] U1-U3 | 8 | 1,195 / 323 | 12-12 to 12-15 | 4 design, then code rounds r233, r240 and U1's |
| [CHECKERS] U2 (the dark mechanism) | 70 | 5,383 / 1,782 | 12-02 to 12-05 | about 17 |
| [CHECKERS] U3 (the default flip) | 43 | 1,491 / 508 | 12-07 to 12-14 | about 16 |
| [CHECKERS] U7a-U7e (`&`) | 14 | 2,439 / 661 | 12-22 to 12-23, design from 12-21 | 3 design, 5 code, 1 pages |

**Tag edges.** Size: between TDFA U1-U3 and CHECKERS U2 (it edits U2's payload, dedup, accept and minimizer sites). This is
a judgment; no sized estimate exists on record. Gain with no predicate language: none alone, since nothing reads a tag until
row 14 or U6. Gate: default byte identity and [ENG-TDFA]'s oracle (checkers.md U5 row). Census (D191 add. 1): none for a
no-mover unit by itself; run row 14's before it. Owner questions: none on the block.

**Tag registers** (row 14, the consumer). Size: at least CHECKERS U2's scale; no closer basis. Gain: of 877 captures-only
patterns, 503 have every group at a fixed place, so **374** remain (fixcap_design.md §3). An older split of 739 had 217
needing no register operation and 113 needing them (tdfa_eval.md). Speed: no figure; [CAPTURES-DFA-MB] records no bench cell
with a VM capture share of 10% or more. Census: split the 374 on today's tree (operation-free, operations, over a cap) and
time the VM share of each class. Owner: tag-default, tag-loss-bar, tag-cap-dial are ruled (12-12).

**Unbounded lookaround** (rest of row 13, U6). Needs tag edges first. Size: no landed unit of like shape beyond the table.
Gain: 88 patterns with a capture inside a lookaround (dfa_captures_research.md, census at `61dffa16a`, not re-run); unbounded
body in 3 of 493 lookaround-only patterns (lookaround_census.md). Census: the re-count of the 88 (r121 F7).
Owner: look-label-past-stretch, the U6-against-client-8 word.

**Case mark** (row 1, U8). Size: up to TDFA U3 (9 files, 814 / 83, one day, one code round). Gain for pcrec: none (byte
identity is its gate). Census: none needed. Owner: case-relation-beyond-ascii.

**Syntax graph** (rest of row 2). No size: its missing node kinds have no writer (D77). It rides with rows 1 and 10.

## 3. Ranking

1. **`tag-edges`**: by dependency it unblocks rows 14, 11, 13's rest and pred's `label-test-in-product`. Brief it with row
   14's census, so that its form is fixed against a real consumer.
2. **`char-edge-case-mark`**: the only other block that can start. It is the better pick **if the predicate front end is to
   start next**: every literal there becomes this edge, and row 2 waits on it. It gains pcrec nothing itself.
3. **`tagged-dfa-registers`**: the largest gain to pcrec, after row 1 of this list. Build it with tag edges as one set if the
   census shows VM capture time worth taking; if it shows none, the case for tag edges is the predicate language alone.
4. **U6**: after tag edges; smallest counted population.

Weighed: the **exact-span row** is built for an `&` stretch (U7c, U7d); `h: S` needs that row started at a label's open and
close, which is tag edges, and its meaning is pred's. **[ENG-TDFA] U4c, U4d** under way neither deliver nor block tag edges.
**Syntax graph** has nothing to write today.

## 4. Out of date in `docs/summary/pred_mapping.md` (not edited)

1. "NOT BUILT: the EXACT-SPAN row ... `A_BOOL`, a second kind, added with its first writer (unit U7). First writer: pcrec's
   optional `&`/`~` package": built and public (U7a-U7e, pattern_language.md §7.13). Only the label-bounded form is not.
2. "`label-test-in-product` = the exact-span row ... pcrec builds the row": the row, checker and cap exist; the label start
   and stop do not.
3. "The owner is 'almost certain' of the operators `&`, `~` (D214)": they are final (D214 add. 1, checkers_lookaround.md).
4. "no predicate-language block is built, only the checker rows": rows 4, 5 and 12 are built blocks, and others in part.

Seen on the way, not in that file: the plan's `next:` lines still say "next U7e" ([CHECKERS]) and "U4b = lane capu4b"
([ENG-TDFA]); both landed. `captures_tdfa.md` still lists U4b as not landed.

## Checks run

- The 15 count: a script over blocks.tsv (printed 15).
- Greps on this tree for the proofs in section 1; `git log --numstat` for section 2.
- No `make`, no test, no census. `scripts/lanecheck` before handback.

## State at handoff

Report only, committed on lane/blockstate. No ruling received (rulings file has no entries). Nothing owed.

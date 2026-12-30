# CRITIC recheck (opus): memfn-walkloop-recheck

Read `/var/tmp/pcrec-claude/scratch/crit-memfn-walkloop-recheck/COMMON.md` FIRST. Your findings file (pre-created,
APPEND only): `/var/tmp/pcrec-claude/scratch/crit-memfn-walkloop-recheck/recheck.md`. Your scratch:
`/var/tmp/pcrec-claude/scratch/crit-memfn-walkloop-recheck/recheck/`.

## The one question
Did rev 2 of walk_loop.md ANSWER r425's findings, without opening a new hole where it changed text? (fix-induced, with
soundness drills on the changed text.) Six ordered drills; work them IN ORDER and cut from the BOTTOM if time runs out.
Fill `## r425 by id` as each drill settles an id. HARD STOP: write `CRITIC COMPLETE` by 13:40 whatever is left.

1. **§2.5, the bit test (answer-level; the build is writing this writer now).** Implement, from §2.5's TEXT only, the
   candidacy rule ("written compares 3 or more, compared constants in one 64-value span") and the form (MASK/LO/SPAN
   over the members; "where the members span more than 64 values but the non-members do not", the same test over the
   non-members, negated). Then for EVERY candidate site of the population (`R/rerun/pop/*/a.c`, the WV body's stop) AND
   for constructed sets, check over all 256 byte values that the form equals the chain. Construct the sets the text's
   two cases do not cover: compared constants within 64 values whose MEMBERS and NON-MEMBERS both span more than 63
   (mixed one-sided compares plus equalities, e.g. members {190, 195} plus 200..255, written as a class like
   `[\xbe\xc3\xc8-\xff]`; also `-e utf8` and `(?i)` spellings). Does pcrec at the review tree EMIT such a walk with 3-4
   compares (compile it, read the WV body)? If yes, what does the text say the kit writes there, and what does the
   prototype (`census2.py`'s writer) write: a wrong mask, a crash, the chain? Also: the unsigned arithmetic with the
   byte promoted to int; SPAN 63 exactly; LO 0; a member 255; `P[d]` at d > 0.
2. **§2.2, the new start and limit (LOOP-3).** Hand-execute `P = S + C`, `L = S + (N > w ? N - w : 0)`, `P[d]` against
   today's contract at the edges (N <= w, C > N - w at entry, C = N, d = w). Test the premise "C <= N at entry": read
   E-find's emitted statement across the population and find where `<H>lo` comes from; can lo exceed subject_length
   when search_from <= subject_length (a fixed prefix, a lookbehind, a `\G`, a start offset)? If a site forms `S + C` past
   `S + N`, that is r425 LOOP-3's UB again. Run r425's `exdriver.c`/`gdriver.c` (copy them) on a few d = 0/1/2 rows of
   `R/rerun/pop/` r.c vs a.c if the reading leaves doubt.
3. **§4, the WL pair (R-2's condition, LOOP-4, LOOP-9).** Implement the place clause from §4's TEXT (compiler block,
   NEED, rules 1-3) and diff its verdicts against `u3place.py`'s `place_lint` on U3's real text (the U3 tree in COMMON).
   The check must REFUSE any pair that is not a byte copy of the SIMD-off text's own `#else` line for a `_WL` name that
   text defines, outside function bodies. Try non-copies the evidence's controls do not: another site's B under this
   site's `#undef` (two walk sites in one artifact), a byte copy of B whose `#undef` names a different X, a pair for
   `_WT` or for a `_MF<h>_W<letter>` name with no block, a trailing-space or CRLF variant, the pair before the WV pair,
   the WL pair between two WV pairs of different sites, a `#define` in a function body (leg (d)). Is "nothing else
   between" well defined? Is every refusal made WITHOUT a compiler?
4. **§3, the predicate as the build will write it.** The design says the plan decides ("`kit_set_cmps` 1 to 4", the
   set's constants, d >= 0, the plain resume, the bound), never the text; the prototype classifies by regex over the
   text. Read `kit_set_cmps` and the plan fields in `memfn/src/` at the review tree: does the plan carry what the rule
   reads (the constants and their span, d, w, the resume kind)? Does the plan's compare count equal the prototype's
   regex count at every site (a site where they differ would change the row's class, the size and the fold claims)?
5. **§8 against main's frozen rule** (`R/rule/r67time_rule.md`, `fresh3.tsv`). Diff every statement of §8.1 against the
   rule's text (populations, arms, nulls, VOID, marks, "different matches fail it", what the outcomes do). Re-derive the
   class claims from the list: build each of the 190 rows at the review tree as the rule says (`pcrec -p rx --features
   all ARGS`), apply rev 2's predicate (your drill-4 reading or census2's), and count: c rows holding `_WL(` (claim 120),
   bit-test (claim 26: 13 c3, 13 c4), guard (claim 34: 14 left, 23 right, 3 both), table/five rows whose text would move
   (claim 0). 190 compiles.
6. **§10a, D252.** Check each compliance item against R-D252/R-D252b as quoted in COMMON. Grep the kit's tables today
   (`memfn/src/*.def`, static row arrays) for compiler names, and run the proposed check's clause (a) by hand: which
   lines would it red on today's tree (true and false positives, e.g. `icc` or `gcc` inside other words, comments)? Can
   clauses (a)-(d) and S5999 each FAIL, and do (c)'s committed list and (d)'s "whole text" match the rulings?

Also, fold into whichever drill fits: the standing questions **sibling of a family** (is WL/WT the second member of a
family whose general form should be named now?) and **general form + unlocks** (with triggers).

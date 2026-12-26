# Review r380: lane/caretrm a9f7a504f, RM-1 and RM-3 in front of the one-pass `^` search

RULINGS (main, 2026-12-25), lane caretrmfix: F1 FIX-NOW: lane/k263 lands FIRST and is merged into the branch; the pattern and two siblings join the corpus there. F2 FIX-NOW (text): the mover `(?:^a)?^b` is ACCEPTED like the others, a generated shape, answers equal, and named in the design. F5 FIX-NOW (text). F3 and F4 PLAN: written into the design as the first commit of U-A1.

VERDICT: SOUND TO LAND, WITH ONE ORDER RULE: not before K263's fix (F1). No wrong answer, no false yes, no slower mover found.

## Findings, ranked
**F1 CONFIRMED. New refusals: patterns that compile today end in an internal error.** PROPOSED: FIX-NOW, by landing order.
`^b|(?!)(?:c^)?+` (default options): old rc 0, plain DFA; new rc 1, "internal error: compound part 'q' was refused where its whole pattern was
not: possessive quantifier requires the VM engine". 20 of my 220 aimed patterns do it, e.g. `^b|(?!)(?:^c)?+$`, `(?!)(?>(?:c\G)?)$|^b$`.
Cause: K263. The old A1 declined these (the machine is dead past position 0); the new A1p passes them on to Q's compile, where K263 waits.
With this lane's src diff on top of lane/k263 (0db018dda), all 20 compile, and no pattern of the 220 is refused that the old one took.
Do: land K263 first or in the same stack, and put `^b|(?!)(?:c^)?+` in its corpus file. R-3 accepted moved bytes, not refusals.

**F2 CONFIRMED. A second cause of movers, which the design and the report do not name.** PROPOSED: FIX-NOW (two sentences of text).
`(?:^a)?^b` and `(?:^ab)?^c$` become splits, and no branch of them is dead. The walk stops at the first item that can
consume, and an optional item says nothing, so the `^` behind it is not read. The answer is the safe one ("not known"). caret_scan_design.md
RM-3 and startanch.h say only "a branch that cannot match"; add "or an anchor behind an optional item that is itself anchored".
A walk that sees through it is not worth building.

**F3 CONFIRMED by reading. The table's shape does not carry U-A1's rows.** PROPOSED: PLAN, first commit of U-A1, no mover.
`applies(const Nfa *)` sees only the NFA. `pinned` needs the emission request, the tree and the look-behind question; `one-byte-before` the
encoding; `does-not-fit` the run's state; `ordinary` the deny set. The bound asks the same rows of the TREE, so a row needs a second question.
That changes `PcrecScanRow`, `pcrec_scan_choice` and both test callers. One input record (NFA or tree, Ctx) would do it once. Do it with U-A1.
With it: tests/core/product_check.c:1193 asks after `pcrec_nfa_wrap_unanchored` (line 1161); scan_choice.h says "before that NFA is wrapped".
Harmless for today's two rows, not promised for the next ones.

**F4 CONFIRMED. The new reading has no standing check of its truth.** PROPOSED: PLAN, in U-A1, before a false yes can cost a match.
`emit_attempt` asserts the machine against `pcrec_start_anchor` only. Today a false yes loses a split; later it is a miscompile. The check is
cheap: `pcrec_start_anchor_all` true and `pcrec_dfa_interior_dead` false on the attempt machine is an internal error. I ran it as a probe on
31,000 generated patterns: silent. Two plants of mine: "an optional item counts" is red only through three manifest rows (no named control:
add `(?:^a)?b$`); "a linked call is read too" is green in check_declines, as A1 stops every such pattern before the walk. U-A1 asks at
selection, before or after the links are set: there the guard matters (the arena's default is CALL_SPLICE), so it needs a witness then.

**F5 CONFIRMED, small. Words.** PROPOSED: FIX-NOW with F2. scan_choice.h: "every later reader takes the record"; every later reader takes
`job->engine`, and `pcrec_scan_choice_of` has one caller, one line after the write. Its NULL refusal has no witness (plant: green).

## The questions
1. OUTPUT. Own generator, old against new, C text, exit code and stderr. General set: 6,000 patterns under byte, utf8, `--engine=dfa`,
   `--engine=vm`, `--no-captures` (both encodings): 1, 1, 1, 0, 2, 2 move; 25,000 more in byte: 3. A set aimed at the movers, 6,000: 271 move
   (byte, utf8, dfa), 0 under vm, 287 without captures; `--size-cap=refuse`, `--tune=-2` and `2` ran too. Exit code changed: 0 in these sets.
   All movers of the two 6,000 sets go from one attempt to a split. Large patterns, 27: a split over the size cap is dropped again and the C
   is identical; only the size warning is printed twice, with the dropped text's figure first (the known [COMPOUND] line).
   Answers of the movers against libpcre2, groups included, subjects to 5 characters, every start: 584 artifacts, 13,117,224 searches, 0 wrong.
2. EVERY WAY. 3,619 distinct patterns with a yes: in libpcre2 a search from f equals an anchored match at f, 5,765,067 searches, 0 against
   (220 stopped at the match limit). Against our own machine: 0 false yes. Calls, recursion, `\K`, `{0}`, atomic, possessive, DEFINE,
   backreferences, `(?=^)`, `(?!^)` are in the generator and in 60 hand patterns. `&` was held to the machine only.
3. ONE HOME. The fork is the only writer. Still beside it: `bot_outside_looks` (select_engine.c, three askers), which U-A1 deletes, and
   `pcrec_start_anchor_of` for the `island` row; both share `pcrec_bot_node`. No test re-states the choice; the two programs ask the table.
   Order: two rows, the second the fallback, reason stated.
4. SPEED. Seven patterns (five move), 64 KiB of `a`, words, blanks, and `ab`, from 0 and from the middle: at most 21 instructions more a call,
   up to 4 fewer; no cost grows with the text that did not before. Bigger C, not slower.
5. SABOTAGE. S5476 to S5481 red in check_declines on the named controls; S5475 refuses every `^` with the stated message; S306 red in
   [facts-e3], green without the plant; S1188 makes `\z` read "anchored". The one-attempt conjunct has no row, but check_parts goes red (25).

## Not verified
`--harness=no-compound` over a population (my arm used the plain binary; two hand patterns: only the stamp moves). S5475 and S1188 through
their own suites (I planted and read the artifact). No test section, `make strict`, mech or timing run. Conditionals other than DEFINE: refused.

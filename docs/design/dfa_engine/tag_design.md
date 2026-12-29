# Moving groups on the DFA: marks and registers

## The owner's page

**What it is.** In `^(.*),(.*),(.*)$` nobody can say beforehand where a group will stand. Today the fast engine (the DFA)
finds the match, and then the backtracking engine runs over it again to find the groups. On a pattern with many such groups
that second run tries split after split. This design lets the DFA write the groups down itself while it walks over the match
once more. The backtracking engine is then not needed for such patterns.

**What changes for a user.** The same answers, sooner. Matches that end today with "gave up" (`(?:(a+)+b|(a+)c)` on 30 a's
and a c) are found. `--engine=dfa` accepts these patterns instead of refusing them.

**Your bet holds, by count.** 28 patterns: the four of your evening, and 24 more (log lines, CSV, URLs, versions, dates, nested
loops; some from the bench or published elsewhere). Instructions a match, find-all. NOT time: nothing was timed.

| pattern | groups | today | DFA with groups | DFA without groups |
|---|---|---|---|---|
| `(\w+)=(\d+)` | 2 | 617 | 401 | 348 |
| access log, ten `(.*)`-like groups | 10 | 159,963 | 3,158 | 1,606 |
| eight comma fields `(.*)` | 8 | 297,989 | 4,024 | 2,100 |
| twelve comma fields | 12 | 4,543,488 | 2,859 | 1,752 |
| `(?:(a+)+b\|(a+)c)`, 12 a's | 2 | 539,168 | 512 | 428 |
| nginx error line, optional parts | 10 | 21,739 | 4,184 | 2,731 |
| version number (semver.org) | 5 | 1,243 | 487 | 315 |
| all 28, middle one | | 1 | 0.39 of today | |

None of the 28 costs more than today in a search that finds something; the least gain is 0.67 of today. Writing the groups costs 15 %
to 100 % on top of the DFA that reports none. Where nothing matches, it costs nothing extra.

**The main risk was size, and it is gone.** The usual way to build such a machine makes thousands of states out of these
patterns (the access log: 7,813; ours without groups: 56). The way chosen here never has more states, before merging, than the
machine pcrec already builds without groups. Twelve comma fields take 13 states and 11 saved positions; the largest of the 28 takes
186 states, the most saved positions is 48.

**The risks that remain.** (1) Time is not instructions: a timing night decides, by a rule written below. For SMALL patterns
the study of 12-26 said no; that stands. (2) The matcher grows for some: 24 of 28 are smaller than today (middle: 0.62), but
the access log grows from 13 to 22 KB and nginx from 108 to 159 KB. (3) "Does it match HERE" gains less: 2 of 27 cost about
5 % more.

**The steps.** 1: the marks and the saved positions inside the compiler; no matcher changes. 2: `--engine=dfa` uses them; that
already serves the large patterns, for whoever asks. 3: the default can use them, switched off. 4: one timing
night, then the switch. Steps 1 to 3 change nothing for anyone who does not ask.

**Questions for you.**
1. `groups-on-dfa-build`: may steps 1 to 3 be built? Leaning: yes.
2. `groups-default-scope` (only step 4 needs it): on for every pattern that passes the timing, or only where today's engine can back up
   (`(.*),(.*)` can, `(\w+)=(\d+)` cannot)? Leaning: where it can back up; that is where the large gains are, and it leaves
   out most of the small patterns. The night times both.
3. `groups-match-here`: may "match HERE" move too, so that the backtracking engine leaves the matcher completely? It then
   never gives up there either; the price is about 5 % on a few. Leaning: yes, if the night agrees.
4. `groups-growth`: may a matcher grow for this, and how far? Leaning: by default up to half as large again, else today's
   form; at `--tune=-1` and `-2` never larger than today.

---

STATUS: DESIGN, no build go (lane tagdesign, 2026-12-28; D208 add. 11). Not reviewed by critics yet.
PATH: beside `tdfa_arch.md` (accepted 2026-12-12); section 9 says where that note is out of date.
MODEL: `docs/dev/lanes/tagdesign_evidence/` (`tagmodel.py`; study code over `studies/dfacap_spike/tdfa.py` and tagcensus's `gen.py`).
WORDS: a MARK is a group's open or close carried in the automaton (a tag). A SLOT is one mark's position as one thread knows
it. A REGISTER is a local variable that holds saved positions. The FINISH is the walk over the match [S, E] that fills the groups.
MOVING: a group the fact in `src/facts/groups.c` leaves `tracked`.

## 0. Goals

| # | goal | who benefits | measurable form |
|---|---|---|---|
| G1 | a large pattern's groups cost a DFA walk, not a backtracking run | callers with log, CSV, URL patterns | the 28 patterns: at most 0.80 of today's cycles at the middle (section 6) |
| G2 | no matcher that does not opt in moves until step 4 | everyone | the identity gate shows no mover in steps 1 to 3 |
| G3 | the groups are libpcre2's | everyone | section 8 |
| G4 | one mechanism for fixed and moving groups | later units, the predicate track | one fill table; no second derivation of "where does this group stand" |

On conflict G3 > G2 > G1 > G4. Non-goals: small patterns' speed; one-pass search with groups; backreferences (D208 (3)); SIMD (D210).

## 1. The mechanism

**Pipeline.** The DFA search finds [S, E] exactly as it does for a pattern with no groups. The finish then walks S to E in the
match-here machine, entered with the context of the byte before S. It cannot fail: the thread that won the search is
in its list at E. No mark is in the search, forward or backward, so a text without a match costs nothing new.

**What a state's identity gains: nothing.** Today a state is its ordered list of threads per view, plus the view states
(`view_same` and `intern`, `src/ir/dfa.c`). Two texts that lead to the same list have the same future, whatever was saved on the
way. What was saved differs, but that is data, held in registers. So:

- every (thread, mark) pair is a slot of its own;
- every step carries, for each thread of the new state, its ORIGIN: which thread of the old state it came from, and which marks it
  crossed on the way. The closure walk knows both when it appends a thread; today it does not write them down.

This differs from the published construction ([Lau00], [Tro19], [BT22]), which puts the register map into the state and copies
to land in an existing one. Measured, states / registers / most writes on one step (`grow.txt`, `sizes_thread.txt`, `sizes_other.txt`; "-": over 20,000 states):

| pattern | thread list (chosen) | register map in the state | equal positions in the state (the earlier study's) |
|---|---|---|---|
| `(.*),(.*)..`, 2 / 4 / 8 / 12 groups | 3/1/1, 5/3/3, 9/7/7, 13/11/11 | the same | 10/1/1, 46/3/3, 766/7/7, 12,286/14/11 |
| the same with ` - ` between, 8 / 16 groups | 37/13/13, 77/29/29 | 133/7/6, 525/15/14 | 3,500/8/7, - |
| `(?:(a)\|(b)\|..)*`, 8 / 16 arms | 2/16/2, 2/32/2 | 512/8/2, - | -, - |
| access log with dots | 56/48/30 | 7,813/34/20 | - |
| nginx error line | 186/21/13 | 3,772/18/4 | - |
| `(.*)a(.*)b..(.*)h` | 9/28/7 | 10,954/43/21 | - |

The price is registers and copies, which grow with (threads in a state) x (marks), not with their combinations.

**PCRE's order.** Unchanged: the list order IS the priority, and the first thread to reach an NFA state keeps it. The slots
of a losing thread are dropped with it. **A group in a loop** keeps its last pass's value because its mark writes again on
each pass; **a group not taken on the last pass** keeps the older value because nothing writes it. That is PCRE2's rule
(`(?:(a)|b)*` on `ab`: group 1 = 0..1). The empty-pass rule is the closure's own (K18) and is not touched.

**From slots to registers, one analysis.** In every state, find which slots stand at a constant distance from each other on
every path. The position, the start and "unset" are three slots like the others. Then:
- a slot tied to the position, the start or unset needs no register;
- every other tied set needs one register. After the comma, "end of field 3" and "start of field 4" share one;
- a set and the set it comes from share a register where no state needs both; loops are served first. What is left is a copy
  on a step. A step's writes happen all at once; the emitter orders them and uses one spare for a cycle.

It is a greatest fixed point by partition refinement, cost about (steps) x (slots of a state); it is charged to the existing
subset budget.

**Where the writes sit.** On the step, after the byte. A loop that stays in its state and always writes the same runs them once, at its
exit. This is right only where no copy reads a register the same list writes (`r1 = r2; r2 = p` is a shift). The model had
this wrong at first and the named patterns did not show it; random patterns did (3 of 1,500), and it is now plant `shift` of section 8.

**The minimizer.** The operation list joins the label of a step (`pcrec_minimize_dfa` labels by byte class, EOL, END and SW
today), and the final reading of the groups joins the first partition. So marks can only keep states apart. After minimizing:
the same count as without groups for 327 of 358 patterns; 37,722 states in all against 35,692 (`ratio.txt`); worst large ones
186 against 31 (nginx), 56 against 23 (access log).

**One construction, two machines.** Match-here (`Job.adfa`) and the finish have the same threads. Build once with origins;
minimize once ignoring them (`adfa`, as today) and once with them (the finish).

**What the emitted finish looks like.** Code, a label a state, registers as locals (D19). The table form (`next[]`, states that
write in the top range) needs more instructions on 26 of 28, and in the timed study it was the form that lost on long records. One
form is built: code.

**Reused:** the search and its choice; the match-here construction; `group_fill_rows[]` and the one success writer; the fact in
`groups.c`; the captures verdict (`CAPV_*`); the split's rule and its declined-split retry (`split_open`, U4d-iii); the subset
budget. **Deleted:** for a moved pattern its VM program (with match-here moved too). Nothing else goes.

## 2. Size and limits

- Raw states are equal with and without groups for all 358 patterns the model builds: that is the construction, not luck.
  So a pattern is over the state limit exactly when its match-here machine is.
- The limits today are 4,096 states for match-here (`PCREC_ANCHORED_MAX_STATES`) and 32,000 for the search
  (`PCREC_MAX_DFA_STATES_TABLE`). `((a)|ab){0,4000}c` needs 8,002 and stays where it is; so does `(.*)x(.{14})`, whose search is over 32,000 without
  groups too (today: the VM with a widened prefilter; run 2026-12-28 with `build/pcrec --features all`).
- Registers: 125 of the 358 need none, the middle one needs 1, nine in ten at most 4, the most is 49 (a date pattern with 35 groups).
- The size that can hurt is emitted text: states times ways out, times writes. Step 2 uses the existing emitted-size limits, no
  new number. Step 3 adds one row that compares the finish with the VM program it replaces (`groups-growth`).
- Past any limit: the artifact is byte for byte today's, by the decline that U4d-iii built for a failed split. Under
  `--engine=dfa` it is refused, as today.

## 3. The saving, bounded

`instr_*.txt`: user instructions, gcc -O2, 28 patterns, all groups of every match compared. "Tagged" is the `--no-captures` search plus the
finish as code. The table form is in the files.

| use | against today: least, middle, most | against the DFA without groups |
|---|---|---|
| find-all over the pattern's own text | 0.001, 0.39, 0.67 | 1.15 to 2.01 |
| one record a call | 0.001, 0.42, 0.83 | 1.06 to 2.00 |
| match-here (27 with a match) | 0.001, 0.55, 1.06 | 1.05 to 1.93 |
| 64 KB of prose, no match (24) | 1.00 to 1.01 | 1.00 |

- The two match-here losses are `(\w+)=(\d+)` (1.06) and two comma fields (1.05). Cause, by construction: match-here walks to find
  E and the finish walks again, two walks where today's engine makes one.
- The no-match text is easy: most patterns stop there at a missing byte. One pattern with a single match in that text reads
  1.037: its search without groups costs that much more, not its finish (0.1 %). This is the search-choice question U4d-iv already has.
- Not bounded here: time, cold caches, other compilers, compile time of the larger finishes.

## 4. What stays on the VM

| pattern | why |
|---|---|
| a backreference, a condition on a group | the saved text decides the match; outside this page (D208 (3)) |
| a group inside a lookaround | the group is on a path the match does not take ([CHECKERS] U6) |
| a group a subroutine call delivers; recursion | the fact's `read:delivered`; recursion is no regular language |
| an atomic group or possessive loop the rewrites do not remove | the cut is not in the DFA construction |
| `\K`, callouts, verbs | the fact's own reasons |
| over a limit, or larger than `groups-growth` allows | section 2 |
| `--engine=vm`, `-fno-vm-free-search` | the caller said so |

A call without delivery is spliced, and the copy carries no marks (`nfa_splice`). `&` with a group in it, and the character-stepped DFA, stay
refused in these steps. 17 of the 375 study patterns are outside the model's parser (`\G`, `\p`, possessive loops and the like) and are not claimed.

## 5. The rows it is (no special case)

| table, today | change |
|---|---|
| captures verdict `CAPV_NONE, DEAD, FIXED, LIVE` | one value, `MOVING`, between FIXED and LIVE: every tracked group's reason is `unset-path`, `repeated` or `width`; any other reason is LIVE |
| `group_fill_rows[]`: `none`, `unset-loop`, `per-group` | one row, `finish`: call the finish, which writes the groups |
| the split's rule (`split_open`): FIXED | FIXED, or MOVING with a finish built |
| the build sites of the DFA | one site, sharing match-here's construction |

**How fixed and moving become one.** A group's edge has a SOURCE: a constant from S, a constant from E, unset, or a register. The fact answers
the first three before any machine is built; the finish answers all four. Only groups the fact leaves tracked get marks, so
`(\d{4}):(.*),(.*)` carries marks for two groups. A pattern with no moving group builds no finish: that is U4 as it stands. The slot analysis
finds the fixed ones again when asked to mark them; a test asks it so and compares, two derivations of one answer.

**Lowering.** `A_CAP` with a mark becomes two epsilon nodes instead of being skipped (`ast_bare`). The prefix trie declines an
alternation in which a branch holds a marked group: sharing a prefix would merge the marks of two branches.

## 6. The timing night (rule written before any data)

It judges only step 4. Arms, one variable: the default artifact with the lever off (TODAY), on (TAGGED), and TODAY again (the null). gcc -O2,
the dev box, pinned, a cleared window.
Patterns: the 28 of `big.py` and tagcensus's 282, as the files stand at this commit. Regimes: dense find-all, one record a call,
one match in 4 KB of prose, no match in 4 KB, match-here. Cycles a match are reported beside every ratio.

Groups, each judged alone: today's VM program can back up or not (its `VM_FRAMELESS` stamp: 0 or 1), times four or more moving
groups or fewer. In each group the patterns are cut in half by sha256; nothing is chosen on the half that judges.

| row | applies (first match) | verdict |
|---|---|---|
| 0 | the null's 95th percentile in a regime is over 3 %, or a TAGGED arm multiplied by 1.06 does not read slower | that regime decides nothing; once more, then the owner |
| 1 | any answer differs from libpcre2 | red, no verdict |
| 2 | a group's middle ratio in a regime with matches is over 0.80 (four or more moving groups) or 0.95 (fewer) | that group stays on today's path |
| 3 | in the judging half a pattern is slower than 1.044 and the null's floor, in every round and in one re-run | its group stays on today's path, unless its cause is shown (D233) and he accepts it |
| 4 | otherwise | the group is switched on |

Match-here is judged by the same rows apart; if only it fails, search moves and match-here keeps the VM (U4d's split).

## 7. Steps

| step | what | who sees it | gate |
|---|---|---|---|
| **T1** marks, dark | the mark nodes, the trie's decline, the splice; origins beside the steps; the slot analysis and registers; the minimizer's label; a listing of a finish as text (states, registers, writes) | nobody | byte identity over the corpus; the listing replayed over subjects against libpcre2, so the machine is checked before any C exists; plants |
| **T2** `--engine=dfa` | the `MOVING` verdict, the finish as code, the `finish` row, search and match-here; the notempty retry gets its own start; spec: the "requires captures" refusal, `RX_NCAPS`, the give-up text | who passes `--engine=dfa`: refused before, compiles now. **First step that serves the large patterns** | `--engine=dfa` over every captures-only pattern against libpcre2 and the forced VM; no mover without the flag |
| **T3** the default, switched off | the split's rule takes MOVING behind the lever that exists; `groups-growth`'s row; the stamps | nobody | with the lever: all of section 8; without: identity but for a new stamp value |
| **T4** the switch | per section 6 | everyone | the manifest equals the movers; REACH sweep |

- T1's size is the unit [CHECKERS] U5 plus the analysis (blockstate row 6). T1 and T2 may be one set, landed apart.
- The switch-off is `-fno-vm-free-search`, which already means "no search without the VM"; it is public, and must be, because this can be slower for
  someone (D195). No new flag bit.
- OPEN, for T2's build design: whether the notempty retry's start needs a finish of its own. The retry forbids an empty match at
  S, so its thread list differs. The model did not run it. T2 declines a pattern that can match empty if it does.

## 8. Tests

| population | patterns | matches | wrong |
|---|---|---|---|
| the 28 large ones, their texts and 3,000 damaged lines each | 28 | 283,814 | 0 |
| the 70 hard cases of the first spike | 70 | 1,189,535 | 0 |
| the 375 with a moving group (17 outside the parser, 3 libpcre2 itself refuses) | 355 | 3,789,884 | 0 |
| random patterns from a small grammar | 7,500 | 31,458,939 | 0 |

Every group of every match, both emitted forms, against libpcre2 10.46. The same four populations test the build, with the forced VM as a second
witness (it shares the parser, so libpcre2 is the judge), and pcrec's corpus under the `--engine=dfa` axis.

| planted mistake | caught on the 28 | on 1,500 random patterns (two draws) |
|---|---|---|
| saved positions left out | 28 | not run |
| saved one byte late | 28 | not run |
| copies left out | 13 of the 14 that have copies (one only with subjects made for it, `verify_pieces.txt`) | 19 and 24 |
| a step's copies in the wrong order | 7 | 8 and 7 |
| a shift run once at a loop's exit | **0** | 3 and 0 |

The 14th pattern (`iso8601-moment`) cannot be caught: its copies sit on a step past a newline where the match has already ended, and the finish stops
at E. Such steps are dead in a finish; T1 drops them.

The last row of the table is why the random population belongs in the suite and not only in this study. The 11 patterns that caught plants are in
`witness.txt` with the subject; today's pcrec answers them right.

## 9. Where the accepted architecture note is out of date

- It puts the marks into the thread payload ("a tag version vector is one member"; `checkers.md` Part 4 says the same). Measured above, that is what makes the states
  multiply. Marks stay OUT of the identity: its site 9 is AS-IS, and RF-5 (payload members as rows) is not needed for them. A
  checker's payload is untouched: a thread there is (NFA state, payload), and an origin names such a thread.
- "Copy-free" as the condition of stage 1 is dropped: 14 of the 28 have copies, 13 need them.
- Sites 1, 2 and 14 (verdict, override, success writer) are built since; the fallback for a declined move exists as the declined split.
- Its remodel RF-4 (one accessor for a step's operations) still lands first, inside T1.
- `tdfa_eval.md`'s shared-sentinel table form is not built (section 1, code).

## 10. What the predicate blocks get

- **A label's value at match time:** a label is a mark pair; its rule "reset on entering a branching" is one more kind of write, `unset`, which the model already has.
- **A label tested in the product:** a test changes what matches, so exactly the tested fact ("set or not") joins the identity, for that label only.
- **Longer lookaheads:** a tentative end is a mark; its position comes from a register instead of a counted distance.

## 11. Standing questions (docs/design/CLAUDE.md)

1. **Regime.** Relevant. All cost figures are user instructions on hits in warm loops, gcc 15.2, dev box. Cycles can turn them: on ordinary text the study of 12-26
   counted 36 % and timed 9 %. That is why nothing is switched on by a count.
2. **Independent control.** Relevant. Answers: libpcre2, which shares nothing with the construction. State counts: the machine without
   groups goes through the same model, so its equality is a fact of the model; T1 must show it on pcrec's own machines.
3. **What moves on regeneration.** Not relevant: no table or calibration. T3's stamp value is a step of the abi number at landing (D207).

## 12. Reproduce

    E=docs/dev/lanes/tagdesign_evidence
    python3 $E/sizes.py; IDENTS=tag,value python3 $E/sizes.py; python3 $E/grow.py; python3 $E/ratio.py
    J=2 python3 $E/verify.py big      # cases, pop; SEED=1 N=1500 .. random; PLANT=shift ..
    python3 $E/instr.py               # MODE=record, here, none
    python3 $E/witness.py

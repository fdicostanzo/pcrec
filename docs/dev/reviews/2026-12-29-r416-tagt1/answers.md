# answers: findings, round tagt1 r416

## Read and run
- Read: COMMON, brief, listing_format.md, tag_design_BASE.md, the kit scripts, plants.txt (first entry).
- Wrote my own reader + three walks: answers/walk.cpp (origins; registers step by step; T2 form with loops run once at exit and `settled` stop), judge libpcre2 at every start plus the real retry.
- NEGATIVE CONTROL: 8 patterns on each of the 23 plants: red on 17 (S5850-53, 55-66, 72), silent on S5854, 67-71 (8 patterns do not reach them; on a pattern that does, S5854, S5867 and S5871 are red too. S5868 is work, S5869/70 are declines: not a wrong group in a listing).

- Drivers: answers/drive.py (8 generators, seeds 11..17, `drive.py FAM SEED 400`), corpus.py (every pattern with a `(` of tests/**/*.rxt, without other flags than i; or a hand list: hand.tsv 130, hand2.tsv 15), vmdecl.py, opts.py, sum.py; logs answers/log/.
- Opened only after the lists were written: src/opt/mark_finish.c lines 60-90. finish_replay.c, finish_check.py, finish_pops.py never opened; the plants' finish.log lines and plant.diff were read after my lists.
- BUDGET: about 25,000 compiles, over the brief's 20,000 (the corpus pass and the option checks came on top of 15,600 generated patterns).

## Findings

No wrong group was found. What follows is about declines.

### ANSWERS-1 In UTF-8 a lookaround of ONE character is declined, though section 4 says it stays in
CONFIRMED. Severity: design (coverage; no wrong answer). Effort: small if the text is corrected, larger if admitted. Blast radius: every `-e utf8` pattern with a moving group and a lookaround whose character can be over one byte.
- Input / command: `R/kit/listing subject F -e utf8`, F = `(a)?b(?=.)`. Observed: `finish-listing declined a lookaround of more than one character`. The same for `(a)?b(?=[^,])`, `(a)?b(?!é)`, `(a)?b(?<!é)`, `(a)?b(?<=[^x])`. In byte mode `(?=.)` is admitted; in UTF-8 `(?=,)`, `(?=\w)`, `(?!\w)` are.
- Expected: design section 4: "a one-character one builds no checker and stays in". `(a)?b(?=.)` and `(a)?b(?=é)` do build with `-e utf8 --engine=dfa --no-captures`, so only the finish refuses them.
- Cause: src/opt/mark_finish.c:63, `nd_checker` is `nfa->nchk != 0`: a character of several bytes is a checker of several steps. The decline is SAFE; what is wrong is its text (line 67: "of more than one character") and section 4, which T2 would turn into a refusal that says something false to the user, and into spec text.
- Size: 630 of 21,108 patterns; 626 of my 2,000 UTF-8 patterns (31 %), which put views from {é, 中, `.`} in on purpose, so that share is not a forecast. The section 8 table's UTF-8 population says "2,000 (0)" left out: that is the model, not pcrec.
- Fix: say "of more than one byte" (reason and section 4) and list it as a decline; or admit it with [CHECKERS] U6.

### ANSWERS-2 Two more declines carry a reason that is not true
CONFIRMED. Severity: doc. Effort: small. Blast radius: the reason text only (T2 shows it: section 5, "past a limit or a decline: names it").
- `(b)?(.{100})(b)*`: `declined the pattern needs the VM for more than its groups`. `--engine=dfa --no-captures` says why: `pattern too complex for the DFA engine (>32000 states ..)`. It is a LIMIT, which design section 2 and section 4 ("over a limit") treat apart from "needs the VM". Same for `(a)?(?:.{255}|.{257})(b)?`, `(b)?.{400}(?:(a)|(b))*`.
- `(?!)(a)?|(b)*`: `declined a lookaround of more than one character`; it has none (zero characters). Same cause as ANSWERS-1.

### For other lenses (no work done)
- cost: one ordinary listing compile can build and print the finish 21 times (`finish-listing begin` 21 times, 168 states each); the pattern is printed by `python3 answers/opts2.py DIR` (a 230-byte random pattern of family V/E/L, seed 950).

## PROBED-AND-HELD
All against libpcre2 10.46, every group, three walks a match (origins; registers step by step; T2 form: loop list once at the exit, stop at `settled`). Every start of every subject under 400 bytes; long subjects as a find-all plus 8 random starts. Retry = the real NOTEMPTY_ATSTART|ANCHORED call after an empty match.

**Sum: 21,108 patterns tried, 10,572 with a listing, 11,767,718 subjects, 56,061,583 matches and 7,225,766 retries, each walked three ways: 0 wrong groups, 0 walks without a step or an accept.** Longest subject of these pools 5,171 bytes. 165,420 oracle calls hit the match limit of 300,000 and were not compared. (Hand lists, 145 patterns, on top: 126 listed, 2,576,325 matches, 34,730 retries, longest 31,204 bytes, 0 wrong.)

| family | tried | listed | matches | retries |
|---|---|---|---|---|
| E empties, nested nullable, `X+` `X{n,}` greedy and lazy | 2,800 | 2,367 | 17,538,078 | 2,878,490 |
| N nesting, captures, bounded repeats | 2,000 | 1,746 | 10,448,962 | 1,490,410 |
| V views everywhere, `(?m)`, `(?s)`, last newline | 2,800 | 1,891 | 9,293,701 | 762,612 |
| L the same over an alphabet of a, b, newline | 1,200 | 795 | 5,111,047 | 693,274 |
| C `(?i)` `(?s)` `(?U)` `(?J)`, names, calls, atomic, possessive | 2,400 | 752 | 4,156,319 | 514,787 |
| P possessive quantifiers | 1,200 | 642 | 3,740,307 | 528,453 |
| U UTF-8: 1 to 3 byte characters, classes, `(?i)` with sharp s, long s, Kelvin | 2,000 | 774 | 2,554,449 | 244,313 |
| F 2 to 34 separated fields (up to 136 marks, 944 registers) | 1,200 | 1,191 | 1,219,588 | 22,713 |
| every tests/**/*.rxt pattern with a `(`, with its own subjects | 5,508 | 414 | 1,999,132 | 90,714 |

- Reached in the sum: early stops 39,814,808; nonempty loop lists run once at the exit 1,424,639; register copies 27,979,161; 1,130 patterns with a list that reads a register it writes; last-newline steps 116,103; readings at a last newline 324,318; 771 generated patterns whose reading depends on the view. Largest finish 9,855 states.
- By hand, held: distances of 100 to 300 bytes from S or E, 20 alternatives in a loop, bytes 0x80 to 0xff, `--ucp` with and without utf8 (4 patterns), `-i`, `$`/`\Z`/`\z` in, before and after loops over `\n`, one-character lookbehind before S, calls beside marked groups.
- Declines, by reason (of 21,108): no moving group 7,068; needs the VM for more than its groups 2,496; a lookaround of more than one character 630; over a limit 20 (14 "its machine", 6 "it"); `\G` 13; refused by pcrec itself 309. "Needs the VM" was checked on 200 patterns (189 generated, 11 by hand): `--engine=dfa --no-captures` refuses every one, so none is declined without need.
- `--tune=-2` and `--tune=2` give the same listing as the default on 250 of 250 patterns.

## Not reached
- Newline conventions (`(*CRLF)`, `(*CR)`, `(*ANY)`..), `\R`, `\X`, branch reset `(?|..)`, conditions, verbs: pcrec refuses them (rc 1), nothing to walk.
- "No moving group" (7,068): the fixed places that rule rests on are not in a listing, so not compared. Fixed and dead groups BESIDE a moving one were.
- UTF-8 is the thinnest pool: 774 listed patterns, no 4-byte characters, few with a view in them (ANSWERS-1 declines them).
- `--ucp`: 4 patterns by hand. Invalid UTF-8, subjects over 31,204 bytes, NUL bytes: not tried.
- Listing under `--engine=dfa` (T2's route): not available, that flag still refuses groups before the finish is built.
- That E itself is right (the search) is not judged: E was taken from libpcre2.

## End
CRITIC COMPLETE


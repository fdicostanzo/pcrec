# Critic owner, round r412 (tagdesign)

## Findings

Scripts: R/owner/recount.py (every figure of the instr files), frameless.py + groups.py (stamps and moving groups, 28 + 283 patterns), more.py, vary.py (other texts), drill.py (section 6 as code). "Count" = user instructions.

**OWNER-1** CONFIRMED | design | effort small | blast: question 2 and his decision. Lines 46-48, section 6.
Quote: "it leaves out most of the small patterns".
Observed: of the 283 small patterns of tagcensus's timed set, 248 CAN back up (`RX_VM_FRAMELESS 0`) and 35 cannot. The leaning leaves out 12 %, and keeps 88 %. (283 = the 282 and `(\w+)=(\d+)`, which was timed but had no vote.) Of the 28, two cannot back up: `(\w+)=(\d+)` and the access log written with classes, 11 moving groups, from main's own first look.
So the leaning drops a large log pattern and keeps nearly all small ones, the opposite of what he is told. (12-26's 11 losing patterns: 8 are among the 35, 3 among the 248, so the leaning does avoid most known LOSSES; that is the argument the page could make.)
Command: `slot 200 2g frameless -- python3 -I R/owner/frameless.py; python3 -I R/owner/groups.py`.
Say instead: "it leaves out 35 of 283 small patterns, 8 of the 11 that lost time on 12-26, and also an access log with eleven groups. A cut by number of groups (four or more) is the one that separates small from large." Offer that cut as a third choice.

**OWNER-2** CONFIRMED | design | effort small | blast: questions 3 and 4 against the page's own headline. Lines 51-52 against the table.
Quote: "Leaning: by default up to half as large again, else today's form".
Observed: the access log (159,963 -> 3,158, the table's second row) grows 13,341 -> 21,644 bytes = 1.62. Under the leaning it is refused and stays on today's path. Nothing on the page says so. nginx is 1.47, just inside. If match-here keeps the VM (question 3 no), today's text plus the finish is 2.16 and 1.54 (estimate: today + code - plain): both are out.
Also the units differ: the page asks about "a matcher", section 2 says the row "compares the finish with the VM program it replaces"; nginx's finish is 3.3 times `RX_VM_PROGRAM_BYTES` (object bytes over the stamp, rough).
Say instead: name what the limit excludes ("half as large again would shut out the access log; twice as large lets all 28 in") and use one unit.

**OWNER-3** CONFIRMED | design | effort small | blast: the whole timing night. Section 6 row 0.
Quote: "or a TAGGED arm multiplied by 1.06 does not read slower".
Input: the design's own expected outcome, ratio 0.40. 0.40 x 1.06 = 0.42 does not read slower than today, so row 0 fires in every regime where the design wins, and the night decides nothing. The rule it was taken from (fixcap_design.md section 6 row 0) multiplies TWIN2, a second TODAY arm.
Drill: `python3 -I R/owner/drill.py`, case 1 "nothing decided", case 1b (today's twin multiplied) "ON".
Say instead: "the second TODAY arm multiplied by 1.06 does not read slower than TODAY".

**OWNER-4** CONFIRMED | design | effort medium | blast: step 4, question 2. Section 6, groups and halves.
Quote: "In each group the patterns are cut in half by sha256; nothing is chosen on the half that judges."
Populations by (can back up?, moving groups), 28 + 283 (four patterns are in both sets): yes and >= 4: 20 + 5; yes and < 4: 6 + 243; no and < 4: 1 + 34; no and >= 4: 1 + 1.
(a) The fourth group is two patterns, one a half: one pattern is "the middle" and decides alone; swapping the halves turns the verdict (drill 4, 4b). It is the group question 2 turns on for large patterns.
(b) Nothing is chosen on the other half either, so half the evidence has no use. A loser there is seen by no row: with x1.90 in that half the group is switched on (drill 2b). Which half judges is not said, nor which one row 2 reads.
(c) Row 3 lets one pattern hold a whole group. 12-26 already timed 11 losers, 8 in "cannot back up, < 4" (4 in each half by the hash's low bit) and 3 in "can back up, < 4" (2 and 1). Unless the search U4d uses mends them, both small groups are decided today: they stay. The arms of that night were not the same artifact, so this is likely, not certain. Only "yes and >= 4" can realistically pass, and 20 of its 25 patterns are the lane's 28.
Say instead: judge on all patterns (nothing is selected), list the losers of 12-26 as guards, and do not judge a group under about ten patterns: report it.

**OWNER-5** CONFIRMED by reading and drill | design | effort small | blast: step 4. Section 6, undecided outcomes.
- today gives up or times out: no ratio is defined, and row 1 ("any answer differs from libpcre2: red") fires on the very case the page advertises. Say: a give-up of TODAY is a win for TAGGED, reported apart, no ratio; row 1 reads TAGGED only.
- row 0 speaks of a regime, rows 2 to 4 of a group: a group whose matching regimes are all undecided and whose no-match regime is quiet falls to row 4, "switched on" (drill 3b). On 12-26 the null's p95 was 3.0 % on no-match text and 4.4 % on prose, so row 0 is a real outcome.
- a pattern past `groups-growth` carries TODAY's text in the TAGGED arm; its ratio is 1.00 and it pulls the middle. Not said whether it counts.
- size is judged by no row, though questions 3 and 4 depend on it.
- "Match-here is judged by the same rows apart": so 0.80 and 0.95 hold there too. By count the class access log is at 0.98, over 0.80, and `(\w+)=(\d+)` at 1.06, over 0.95 (the other 34 of its group were not counted for match-here): that part looks lost before the night.
- a middle of 0.40 with five of twelve patterns at 1.04 passes (drill 6): rows 2 and 3 never show him that. Print how many are above 1.00.

**OWNER-6** CONFIRMED | doc | effort small | blast: his picture of the losses. Line 27.
Quote: "None of the 28 costs more than today in a search that finds something; the least gain is 0.67 of today."
Observed: true only for find-all over the pattern's own text. One record a call: `(\w+)=(\d+)` is 0.83 (instr_record.txt; section 3 prints it). The 64 KB prose run has one search that finds something and costs MORE: `(.*)a(.*)b..(.*)h` 431,516 -> 447,386 = 1.037 (instr_none.txt; section 3 explains it).
Say instead: "in find-all over their own texts the least gain is 0.67; one record a call 0.83; one of the 28 costs 4 % more on prose with a single match, by its search, not by the groups."

**OWNER-7** CONFIRMED | doc | effort small | blast: what he expects of the night. Lines 13-15, 35-36.
Quote: "Instructions a match, find-all. NOT time: nothing was timed."
Four of the 28 WERE timed on 12-26 (`ana_time.txt`, `ana_instr.txt`, column code, matching text), count -> time: `(\w+)=(\d+)` 0.76 -> 0.83 (on ordinary text 0.99 -> 1.01); ISO date 0.42 -> 0.57; user/password 0.66 -> 0.82; IPv4 0.44 -> 0.53. All four gave back a tenth to a third. The page tells him only that time "is not instructions"; the rate it knows (36 % fewer counted, 9 % timed) stands in section 11.
Say instead: put the four pairs on the page. The large gains (x50 and more) survive any such rate; the middle 0.39 may not stay under 0.5.

**OWNER-8** CONFIRMED | doc | effort small | blast: question 3. Lines 38, 49-50.
Quote: "the price is about 5 % on a few".
The counts are 1.060 and 1.047, two of 27. Eight of the 28 lie above 0.83 (also the class access log 0.98, eight `[^,]*` fields 0.97, a Python trace line without a match 0.90, quoted key=value 0.87, syslog 0.87, quoted CSV 0.86). With the give-back of OWNER-7 (x1.1 to x1.36) those may end at or over today. Of the 283 small patterns the page counted none for match-here but the four shared ones. The page's middle gain here (0.55) is not on the page.
Say instead: "by count 2 of 27 cost 5 to 6 % more and six more gain under 17 %; in time those may lose too."

**OWNER-9** CONFIRMED | doc | effort small | blast: main risk paragraph. Lines 30-33.
Quotes: "The main risk was size, and it is gone." / "makes thousands of states out of these patterns (the access log: 7,813; ours without groups: 56)".
(a) Next paragraph: "The matcher grows for some". Two of the 28 grow by half or more. The risk that is gone is the number of STATES.
(b) Thousands of states come out of 3 patterns, the access log, nginx, `(.*)a(.*)b..`; for the comma patterns of the table the usual way gives the SAME 9 and 13 (`sizes_other.txt`, grow.txt). "These patterns" is wrong.
(c) 7,813 is after merging, 56 is the count without groups before merging. Like with like: 7,813 against 56 WITH groups, against 23 without (`ratio.txt`). What the user gets is 56 for 23 and, on nginx, 186 for 31. He is not told that the finish has up to six times the states of the machine without groups.
Say instead: "The number of states no longer explodes: the access log takes 56 (23 without groups), where the usual way takes 7,813. The text of the matcher can still grow: see risk 2."

**OWNER-10** CONFIRMED (arithmetic), size with the VM kept is an estimate | doc | effort small | blast: questions 3 and 4. Lines 36-37.
Quote: "24 of 28 are smaller than today (middle: 0.62)".
`instr.py` measures the `--no-captures` artifact plus the finish: no VM, group 0 only in every entry other than the one tried. That is what ships only if question 3 is answered yes AND the night agrees. If match-here keeps the VM, today's text plus the finish is larger for 28 of 28 (middle 1.11, most 2.16). The two others that grow, quoted key=value 1.23 and user/password 1.08, are not named.
Say instead: "24 of 28 are smaller if match-here moves too (question 3); if not, all grow, about 11 % at the middle."

**OWNER-11** CONFIRMED | doc | effort small | blast: "your bet holds". Lines 13-25.
Quotes: "the four of your evening, and 24 more (...; some from the bench or published elsewhere)".
The first look has FIVE patterns (`first_look.txt`; `big.py` origin `look`: 5). The one not named is the access log with classes, 221 -> 159 ns that evening and 0.60 by count, the least flattering large one. Origins: 14 are this lane's own, 5 main's, 9 from elsewhere (3 bench, 4 regular use, 1 RFC, 1 semver.org). ALL texts are made up by this lane.
The table shows the four best of the 28 (ranks 1 to 4) among seven rows. The eight fields written as `[^,]*` cost 0.46 of today, not 0.014; that row is not shown.
Held: the middle without the lane's own 14 is 0.42, and without any `(.*)` 0.44, so the claim itself stands. Say that; it is stronger than the present sentence. And name the 14.

**OWNER-12** CONFIRMED | doc / design | effort small | blast: his first reason. D208 addendum 11: "The group marks checks off another item that requires the vm engine."
The page answers the bet and not this. It never says which item is ticked: under the leanings of questions 2 and 4 the default keeps the VM for `(\w+)=(\d+)`, for the class access log and for the dotted access log; and backreferences, groups in a lookaround, recursion, atomic groups stay (section 4, below the page). Line 11 "The same answers, sooner. Matches that end today with "gave up" are found" carries no condition: without a flag this is true only after step 4 and only for a pattern in a group that passes and under the growth limit.
Say instead: one line, "after step 2 a group is no longer a reason for the VM under `--engine=dfa`, save in a lookaround, recursion or atomic group; by default it stays one where questions 2 and 4 say so."

**OWNER-13** CONFIRMED by the records | design | effort small | blast: order of step 4. Lines 41-42 and 28.
Quotes: "4: one timing night, then the switch." and "Where nothing matches, it costs nothing extra."
The second is true against the DFA without groups. Against TODAY the move also changes the search: D208 addendum 9 measured x1.66 and x1.42 on no-match prose for `([^a-z ])` and `\b(\d{4})\b`, fixcap_design.md up to x2.3, and ruled that the search choice is mended before switching on. plan_main.md:604: U4d-iv "waits for D241's repair 1, D240's function, one timing night". The page names none of that. Its no-match text had `= , / @ "` removed, so most patterns stop at a missing byte (99 instructions a KB); it could not show such a loss. Even so semver and IPv4 read 1.012.
Say instead: "Writing the groups costs nothing where nothing matches; the search that comes with it can cost more than today's (up to 2.3 times on some small patterns), and that is mended first."
MISSING QUESTION: does step 4 wait for U4d-iv, and does the one public switch `-fno-vm-free-search` turn both off together?

**OWNER-14** CONFIRMED by reading | doc | effort small | plain words a reader without this page would misread:
- "saved positions" (lines 31-33): reads as memory a match; it is local variables. - "before merging": merging what is not said; drop it with OWNER-9's text.
- "all 28, middle one | | 1 | 0.39 of today": a ratio in a column of counts, next to 2,859.
- "only where today's engine can back up": never explained; "try another split" is the page's own phrase two paragraphs above.
- "does it match HERE" / "match HERE" : say "the call that asks whether the text matches at one given place (`rx_match`)".
- "Twelve comma fields": the text matters: 4,543,488 is for a line of 12 fields.

## PROBED-AND-HELD

- Every figure of the table, 0.39 / 0.67 / 0.001, "15 % to 100 %" (1.15 to 2.01), 24 of 28, 0.62, 13 to 22 KB, 108 to 159 KB, 186 states, 48 positions, 13 states and 11 positions: recomputed from the .txt files, all as printed (recount.py).
- `instr_findall.txt` re-run whole in my own copy (28 patterns x 4 arms): identical in the instruction and size columns. NOTE the round's own R/kit/logs/instr_*.txt and sizes_thread.txt are crashes (missing pcre2_ctypes.py), not a confirmation; mine is R/owner/all.txt.
- "The texts are the ones today's engine does worst on": no. Commas with exactly as many fields as groups: 0.303 (2), 0.075 (4), 0.008 (8), 0.001 (12); 14 fields under 12 groups 0.001. `(?:(a+)+b|(a+)c)` wins from the first a: 0.41, 0.31, 0.20, 0.04, 0.006, 0.001 at 1, 2, 3, 6, 9, 12 a's (var.txt).
- His bet by its own three conditions (large, many moving groups, can back up): 20 of the 28 have it, middle 0.385, worst 0.63 find-all and 0.66 a record. It holds by count.
- "The table form needs more instructions on 26 of 28" (section 1): holds; the two are four and eight comma fields.
- Drill outcomes that the rule decides rightly: one slow pattern in the judging half (stays), slower in one regime only (stays), clean win once row 0 is mended (on).
- Not checked: the four plain-word claims about libpcre2 (SOUND), "today" sentences (PREMISE).

## Patterns for the suite

None wrong. Two worth carrying for section 6, both answered right today and by the model:
- `(?m)^(\S+) (\S+) (\S+) \[([^\]]+)\] "(\S+) (\S+) ([^"]*)" (\d+) (\d+) "([^"]*)" "([^"]*)"$` : 11 moving groups, VM without backing up; source first_look.txt. The only real member of its timing group.
- `(a)(b)?(c)?(d)?(e)?(f)?(g)?(h)?(i)?(j)?` : the other member; source tagcensus build.tsv 53e5be457d.

<!-- in progress: scripts R/owner/{recount,frameless,groups,more,vary}.py; my re-run of instr.py (find-all, 28 patterns) equals the committed file line for line -->

## End
CRITIC COMPLETE

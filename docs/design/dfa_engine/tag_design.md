# Moving groups on the DFA: marks and registers

## The owner's page

**What it is.** In `^(.*),(.*),(.*)$` nobody can say beforehand where a group will stand. Today the fast engine (the DFA)
finds the match, and then the backtracking engine runs over it again to find the groups. When it has many such groups it tries
split after split. This design lets the DFA walk over the match once more and write the groups down itself.

**What you get, and when.** After step 2, whoever passes `--engine=dfa` gets these patterns compiled instead of refused: the same
answers, sooner, and matches that end today with "gave up" (`(?:(a+)+b|(a+)c)` on 30 a's and a c) are found. The default
changes only at step 4.

**Your item, "checks off another item that requires the vm engine".** Step 2 ticks it for `--engine=dfa`: a group is then no longer a
reason for the backtracking engine. By default it is ticked in two parts: step 4 for searching; asking "does it match at this one
place" (`rx_match`) keeps the backtracking engine until the DFA has a real entry for that. Everywhere, the backtracking engine stays for backreferences, recursion, `\K`, `\G`, callouts, atomic groups, a group inside a
lookaround, moving groups beside a lookahead or lookbehind longer than one byte (so also `(?=.)` in UTF-8), and patterns that grow too large. By default
also for patterns that can match the empty text, such as the web address below.

**Your bet holds, by count, on a trial version:** pcrec's own search plus groups written by a model of the new part. 28 patterns,
21 of them with four or more moving groups; half are published, from the bench or from your evening, half I made up, and so are all
texts. Machine instructions a match, finding all matches, in texts full of matches of up to about 200 bytes.

| pattern | groups | today | DFA with groups | of today |
|---|---|---|---|---|
| twelve comma fields `(.*)`, lines of 12 fields | 12 | 4,543,488 | 2,749 | 0.001 |
| access log, ten `(.*)`-like groups | 10 | 159,963 | 3,214 | 0.02 |
| nginx error line, optional parts | 10 | 21,739 | 3,999 | 0.18 |
| version number (semver.org) | 5 | 1,243 | 461 | 0.37 |
| access log, eleven groups like `(\S+)` | 11 | 4,095 | 2,253 | 0.55 |
| web address (RFC 3986), the least gain of the large ones | 9 | 1,454 | 900 | 0.62 |
| `(\w+)=(\d+)`, small | 2 | 617 | 401 | 0.65 |

The middle of the 28 is 0.38 of today, of the 21 large ones too; of the 14 I did not make up, 0.40. One record a call: middle 0.40,
least gain 0.83. With ONE match in 4 KB of prose the middle of the large ones is 0.82: there the search is most of the work.

**Time will gain less than the count.** Four of the 28 were timed on 26 December (count, then time): `(\w+)=(\d+)` 0.76, 0.83; ISO date 0.42,
0.57; user and password 0.66, 0.82; IPv4 0.44, 0.53. (These texts were others than the table's.)
The four gave back a sixth to a half of the gain, so a count of 0.2 may be 0.6 in time. The very large gains are safe: on 28
December the access log took 37 times as long with groups as without.
For SMALL patterns that study said no, and that stands.

**What can get worse.**
- *Long matches.* 32 cases with one match of 4 or 64 KB: today gives up on 6; of the other 26, 21 cost less, two the same, one 7 % more,
  and a line of nothing but commas (at both lengths) 22 % more. Counted since: twelve fields `(.+)` cost 2.0 times today on
  nothing but commas and 1.7 times on `a,a,a,..`; every byte or two moves eleven saved positions. With four fields or fewer, or
  fields of a few letters, it was always less than today.
- *Text without a match.* Writing groups costs nothing there. But the search that comes with it can cost more than today's (up to 2.3
  times on some small patterns). That is mended first, for the groups at fixed places.
- *Size.* The number of states no longer explodes (access log: 55; the usual way 7,812). The matcher's text still changes. With
  `--engine=dfa`, 24 of 28 are smaller than today, the middle 0.57, the largest growth 1.60. By default the backtracking program
  stays in, so ALL grow: 8 % at the middle, 2.1 times for the access log.
- *`rx_match` under `--engine=dfa`.* On 21 of the 28 a "no" costs time in proportion to the text: 384,912 instructions on 40 KB, 3,426
  today. `--engine=dfa --no-captures` does the same already.

**The steps.** 1: the bookkeeping inside the compiler; no matcher changes. 2: `--engine=dfa` uses it. 3: the default can, switched off. 4: after the
switch for groups at fixed places, one timing night, then you decide.

**The one question now.** `groups-on-dfa-build`: may steps 1 and 2 be built? They change nothing for anyone who does not pass `--engine=dfa`.

*What a yes costs.* One large piece of work in two landings; the risk in it is getting every group right. Nothing is timed before it is built. If step 4 is never taken, you keep `--engine=dfa` with groups and the default gains nothing. Where matches are rare there is little to gain (the middle is 0.82); there the rule asks only that it is not slower.

*Your hold.* On 15 December you said to hold off on most new optimizations until we understand how predicates affect them. `&` is built since then, conditions are not, and none of the 28 patterns is a predicate. I ask for an exception because the predicate language needs the same marks to report where a label stood. That is all it gets from steps 1 and 2: a moving group beside `&` stays refused, and tests on a label and longer lookaheads need later work. Of 52 predicate-like patterns none has all its groups at fixed places.

Leaning: yes.

**Later, not now.** With step 3: `groups-growth`, how much larger may a matcher get by default. With step 4, on the night's numbers:
`groups-default-scope` (every pattern; only where today's engine can try another split; or only with four or more moving
groups, my leaning), and whether the comma-only loss is acceptable.

---

STATUS: DESIGN rev 3, build go for T1 and T2 (D247, 2026-12-29), T1 BUILT (lane tagt1, 2026-12-29; what the build taught is marked [T1]), T2 BUILT (lanes tagt2 and tagt2fix, 2026-12-29, review r418; marked [T2]) (lanes tagdesign2 and tagdesign3, 2026-12-29; D208 add. 11). Reviewed r412 and r413; section 13 says where each finding is closed.
PATH: beside `tdfa_arch.md` (accepted 2026-12-12); section 9 lists every departure from it.
MODEL: `docs/dev/lanes/tagdesign_evidence/` (`tagmodel.py`). Every number is from the model of rev 2 unless its row names `build/pcrec`.
WORDS: a MARK is a group's open or close carried in the automaton (a tag). A SLOT is one live mark's position as one thread of one view
knows it. A REGISTER is a local variable holding a saved position. The FINISH is the walk over the match [S, E] that fills the groups.
A VIEW is one reading of a state: by the byte that stands next, at a last newline, at the end. MOVING: a group the fact in
`src/facts/groups.c` leaves `tracked`.

## 0. Goals

| # | goal | who benefits | measurable form |
|---|---|---|---|
| G1 | a large pattern's groups cost a DFA walk, not a backtracking run | callers with log, CSV, URL patterns | four or more moving groups: at most 0.80 of today's cycles at the middle (section 6) |
| G2 | no matcher that does not opt in moves until step 4 | everyone | the identity gate shows no mover in steps 1 to 3 |
| G3 | the groups are libpcre2's | everyone | section 8 |
| G4 | one mechanism for fixed and moving groups | later units, the predicate track | one writer of groups, one row a source; no second derivation of "where does this group stand" |

On conflict G3 > G2 > G1 > G4. Non-goals: small patterns' speed; one-pass search with groups; backreferences (D208 (3)); SIMD (D210).

## 1. The mechanism

**Pipeline.** The DFA search finds [S, E] exactly as it does for a pattern with no groups. The finish then walks S to E and returns
one value for each edge of a moving group; the group writer turns them into groups. No mark is in the search, forward or backward.

**Why it reaches E.** The thread that won the search is in the finish's list at E, provided nothing about that thread is still undecided
at E and the finish started where the search did. Section 4 declines the patterns where that is not so (F1, F2).

**Where it starts.** In the start state match-here has for S, chosen by the byte before S: none, or the context atom of that byte
(`s0`, `s1u[]`): `s0` and one for each context atom, at most 16.
It is not enough for a lookbehind of several bytes or `\G`; those are declined. A second start serves the retry after an empty match
(next paragraph). The analysis below runs from every start at once, one set of registers for all.

**The retry after an empty match.** The caller asks again at S for a match that is not empty. The ordinary start list is cut at its accept, so the
threads the retry needs are missing: without a start of its own every retried match of `(|a)(b)?` is wrong. The finish gets a second start, closed as
`build_notempty_dfa`'s root is: the empty accept is dropped and does not cut the list, also when it still waits on a view. It
leads into the same states, and into a few that match-here lacks (64 of 354 study patterns, 0.5 % more states in all).

**What a state's identity gains: nothing.** A state is its ordered list of threads per view (`view_same`, `intern`, `src/ir/dfa.c`). Two texts that
lead to the same list have the same future. What was saved on the way differs, but that is data, held in registers. So:

- every (view, thread, live mark) is a slot of its own;
- every step carries, for each thread of the new state, its ORIGIN: which thread of the old state, and which marks were crossed.

**Two views are two readings.** In `(a+)(\s*$)?` after an `a`, the end-of-line view holds the same threads as the plain one, and pcrec keeps one of
them. Their groups differ: group 2 is 1..1 at the end, unset before a `b`. So the finish keeps the slots of every view, also where the lists are equal;
that adds registers' names, never states. (The other mend, "views are one only if their marks agree too", was counted as well with pcrec's own
interning rule: 0 more states on the 28, 2 of 354 study patterns gain 1 state each.)

This differs from the published construction ([Lau00], [Tro19], [BT22]), which puts the register map into the state. Measured, merged states / registers /
most writes on one step (`grow.txt`, `sizes_thread.txt`, `sizes_other.txt`; "-": over 20,000 states):

| pattern | thread list (chosen) | register map in the state | equal positions in the state |
|---|---|---|---|
| `(.*),(.*)..`, 2 / 4 / 8 / 12 groups | 2/1/1, 4/3/3, 8/7/7, 12/11/11 | the same | 6/1/1, 30/3/3, 510/7/7, 8,190/16/11 |
| the same with ` - ` between, 8 / 16 groups | 36/13/13, 76/29/29 | 132/7/7, 524/15/15 | 3,244/7/7, - |
| `(?:(a)\|(b)\|..)*`, 8 / 16 arms | 1/16/2, 1/32/2 | 256/8/2, - | -, - |
| access log with dots | 55/48/30 | 7,812/28/17 | - |
| nginx error line | 185/21/14 | 3,740/12/4 | - |
| `(.*)a(.*)b..(.*)h` | 9/28/7 | 10,954/33/18 | - |

For plain comma fields the usual way gives the same; it explodes where two separators can overlap or groups are optional. The price here is registers and
copies, which grow with (threads in a state) x (marks), not with their combinations.

**From slots to registers.** In every state, find which slots stand at a constant distance from each other on every path. The position, the
start and "unset" are three slots like the others. A greatest fixed point by partition refinement. Then:
- a slot tied to the position, the start or unset needs no register;
- every other tied set needs one register, which holds a position PLUS a constant;
- a set and the set it comes from share a register where no state needs both, loops first; what is left is a copy on a step.

*Cost.* The worklist must be first in, first out. Then the visits are 2.0 times (steps x slots) at 8, 16, 32 and 64 comma fields (759,588 at 64,
`visits.txt`); [T1] That is for groups that follow one another; for groups nested in loops, `(a(b(c)*)*)*!`, it is 4.6 at 8
deep, 7.1 at 16 and 13.8 at 48. Last in, first out grows with the square of the slots. Every VISIT is charged to the subset budget; 64 comma fields is T1's test.

**Rules a builder needs** (each was a wrong answer somewhere; the plant that shows it is in section 8):

| rule | without it |
|---|---|
| the first thread to reach an NFA state keeps it, with its marks; a losing thread's slots go with it | plant `origin` |
| at E the groups are read from the view that holds at E: next byte's class, last newline, or end | `oneread`, `posview`, `atomview` |
| a value read at E is asked for its ORIGIN (which slot), never for the form it is stored in | F4, first fault |
| an assertion is decided in its view and never carried past a byte | F4, second fault |
| marks crossed in a view are at the position BEFORE the next byte; the step's writes run after the previous byte | `late` |
| the last step's writes run before the groups are read at E | `before` |
| a group with either edge unset is unset; unset is not 0 | `unset0` |
| a copy carries the constant: r1 = r2 + k | part of `nocopy` |
| the writes of one step happen all at once: order them, one spare for the cycles | `order` |
| if the walk remembers a step's target by its pre-set (`step_target`), it remembers the origins with it, as places in the pre-set | not in the model; T1's gate |
| [T1] `X{n,}`: the last required pass is the loop's first pass, one body for both, so an empty one ends the loop. pcrec's other machines write n copies of X, then `X*`: the same spans, other groups | `S5867`: `(?:()\|a)+?b` on `ab` sets group 1 |

**A group in a loop** keeps its last pass's value because its mark writes again; **a group not taken on the last pass** keeps the older value
because nothing writes it. That is PCRE2's rule (`(?:(a)|b)*` on `ab`: group 1 = 0..1). The empty-pass rule is the closure's own (K18), untouched but for the entry [T1] names above. The lowering's other copies of a body (`{n}`, the first n - 1 of `{n,}`, the optional ones of `{n,m}`, a called group's copy, which has no marks) agree with libpcre2 as they are: population `empties`, 7,776 patterns.

**Loops.** A state that steps to itself runs its writes once, when the loop ends, instead of at every byte. "Ends" is by a byte OR at E (plant `loopend`).
Right only if no copy reads a register the same list writes (`r1 = r2; r2 = p` is a shift, plant `shift`). Word bytes and separators
often write different lists in one state, so the rule goes by BYTES: among the self-steps with one and the same non-shift list, the widest group of bytes loops; the others
step and write. (Rev 1 asked for one list for all bytes; that cost 1.31 to 1.36 times today on long prose, F14.) The walk also stops early once nothing can be written any more
and every end it can still reach reads the same values. A value at a fixed distance from E counts as the same (D247, the owner's question; rev 3 left it out): E is known, so it is filled at the stop (`early_stop.txt`).

**The minimizer.** The operation list joins the label of a step, and the final readings join the first partition. So marks can only keep states apart:
after merging, 334 of the 354 study patterns and 2,781 of 2,999 random anchored ones have the count of the machine without groups; 13,096 states in all against 11,158, and
18,282 against 16,501 (`ratio.txt`). The worst large ones are nginx, 185 against 30, and the access log with dots, 55 against 22. Marks can keep far more apart:
`((?:([ab]){3}){1,2}(bb(?:\b)?(\w|(?i:a))|([^a].)))+\z` has 2,392 against 85; the state and size limits decide there. It joins the
largest finishes whose gcc cost step 2 records (r412 F18).

**Its machine.** A second NFA with marks, with its own build-site rows (section 2), outside the memo, minimized on its own.
`pcrec_build_min_dfa` returns the finish unminimized, as it does an island machine; the analysis runs, then the minimizer with the
operation labels. Not "one construction,
minimized twice": the search and match-here are built over one NFA, which must stay free of marks; `pcrec_minimize_dfa` rewrites in place and drops the
lists; the memo keeps only the minimized machine. The subset budget is charged for it as for any machine, so a moved pattern pays twice. It is rooted at the pattern's
start like two existing machines, and takes the limit of the one the pattern has (section 2). It fills no row of a view state that a walk
cannot enter: pcrec's own machine for the nginx line has 501 states because it does; the finish has 186 before merging.

**The emitted finish.** Code, a label a state, registers as locals (D19). The finish is one `static` function, not inlined, called
by the one place of each entry that holds S and E ([T2]: not from every success site, a scan has many). At E the finish turns the reading of its end state and view into one OUT
value for each edge of a moving group (unset, E-k, S+k or register+k). The writer's source `register` names that out value, never an
allocator register. The counts of section 3 are for a finish that stores the groups itself. [T2] Re-counted on the artifacts: `docs/dev/lanes/tagt2_evidence/instr28.txt`
(instructions a match, bytes, gcc's work, registers, all 28) and `own_cost.txt` (what pcrec and gcc spend); after r418 seven of the 28 are a little smaller, none larger. The table form needs more instructions on 26 of 28, and lost on
long records in the timed study. One form is built: code.

**The writer of groups.** The existing per-group row writes every edge from its SOURCE: a constant from S, a constant from E, unset, or `register` (an out value). So one
writer serves fixed and moving, and `(\d{4}):(.*),(.*)` carries marks for two groups only. Unlocks, each with its trigger: a label's value
(the front end's first label); group 0 at a moving place (`(?<0>B)`); the VM not saving groups the finish writes (T3's split).

**Reused:** the search; `group_fill_rows[]` and the one success writer; the fact in `groups.c`; the verdict (`CAPV_*`); the split's rule and its declined-split
retry; the subset budget. **Deleted:** under `--engine=dfa`, a moved pattern's VM program. By default nothing goes.

## 2. Size and limits

- **States.** Raw states equal those without groups on all 28 and on 354 of 354 study patterns, by construction. After merging they do not: marks keep states apart.
  The largest of the 28 is nginx, 185 against 30; the most registers is 48 (access log with dots).
- **What still grows** (`cost.txt`; bytes and gcc's work by `build/pcrec --features all` and gcc -O2):

| pattern | finish: merged states, registers | its C | gcc on it | gcc on today's artifact |
|---|---|---|---|---|
| nginx, 0 / 2 / 4 of its optional parts | 33 / 54 / 205, 6 / 10 / 21 | 6 / 17 / 121 KB | 0.3 / 0.7 / 6.0 G | 1.3 / 1.9 / 6.0 G |
| nginx, 5 | 332, 25 | 229 KB | 13.3 G | 11.2 G |
| `^(?:(\w+)[,;]?){1,34}$` | 1,158, 1 | 185 KB | 7.8 G | 2.7 G |
| `(.*)a(.*)b..`, 24 groups | 24, 276 | 51 KB | 7.7 G | 2.4 G |

  Without groups the merged nginx machine stays at 30 states throughout.
  (The `{1,34}` row was 432 KB and 99.6 G in r412's count: rev 1's model let a waiting `$` cross a newline, so every state had a newline
  step with writes and two copies of its end reading, 2,909 steps against 1,752.)
- **nginx with all six real optional parts is refused as a DFA even without groups**: its text passes the 1,000,000-byte limit (1,075,556, r412; `--no-captures --engine=dfa`
  refuses it). `((a)|ab){0,4000}c` and `(.*)x(.{14})` are over the state limits without groups. All three stay where they are.
- **State limit.** Two build-site rows, `finish-attempt` (`PCREC_MAX_DFA_STATES_GOTO`, 10,000) and `finish-search`
  (`PCREC_ANCHORED_MAX_STATES`, 4,096), picked by the scan choice, whether or not a match-here machine was built. Of the 28 the
  `attempt` machine searches 21; the other 7 have a match-here machine.
- **Text and compile time.** T2 uses the existing emitted-size limit; the finish counts in it. T2 records gcc's cost of its largest admitted finishes (F18, PLAN): if one
  costs over ten times its artifact without it, the next measure is a finish out of line or a register limit.
  **[T2] The mark is passed** (r418 F3): the walk is ONE function of n states, and gcc's work on it grows faster than n. `(a|b)*a(?:a|b){N}` for N = 7, 8, 9, 10 costs gcc
  6,336 / 20,225 / 72,779 / 271,296 million instructions, at 9 about 149 times the artifact without groups. No bound is set: a limit is a constant, wants its own measurement, and comes before T3.
  **Measured the same night** (docs/dev/lanes/gccwork_report.md): gcc starts again at every state entered from behind; entering the walk through one `switch` that names every state cures it in one function (N = 9: 10,302; N = 10: 24,637); 439 of 449 patterns cost gcc LESS with the group step than today. Its advice: no limit on compile time, one state limit of its own with an option (K280), the entry switch from 256 states, at T3.
  **Corrected 2026-12-31** (docs/dev/lanes/growth_report.md): the entry switch is WITHDRAWN (on nested loops it doubles gcc's work with each level); the walk stays one function. No compile-time limit holds; what drives gcc's work is the largest set of states that all reach each other, and the register writes, not the number of states.
  A run of bytes that decide nothing is one step (r418 F1), so literals no longer grow this way; states with a real choice do.
  A walk whose text alone is over the emitted-size limit is refused at once, for its groups (r418 F2).
- **T1 reports pcrec's own counts** for the 28 before any growth limit is set. The model reproduces pcrec's interned count on 24 of 28 (section 3a).
- **Past any limit** under `--engine=dfa`: refused, as today. In a split: today's artifact, byte for byte, by U4d-iii's decline.

## 3. The saving, bounded

`instr_*.txt`: user instructions, gcc -O2, every group compared with today's. "With groups" is the `--no-captures` search plus the finish as code.

| use | against today: least, middle, most | against the DFA without groups |
|---|---|---|
| find-all over the pattern's own text | 0.001, 0.38, 0.65 | 1.15 to 2.00 |
| one record a call | 0.001, 0.40, 0.83 | 1.06 to 1.98 |
| 64 KB of prose with a match (4) | 0.23, 0.85, 1.04 | 1.00 to 1.53 |
| 64 KB of prose, no match (24) | 1.00 to 1.01 | 1.00 |
| one match of 4 or 64 KB (16 patterns, 26 cases where today answers) | under 0.01, 0.66, 1.23 | 1.00 to 2.75 |

- **Losses, each opened.** 1.04 (`(.*)a(.*)b..(.*)h`): its search without groups costs that. 1.22 and 1.23 (twelve comma fields, text of commas only): every byte
  is a separator and shifts eleven registers. 1.07 (twelve `(.+)` between `\W`, 64 KB): the same at every space; at 4 KB it is 0.11. 1.01 (eight `(.*)` between `[a-z]`, both lengths): the finish costs what the second run cost.
- **Today gives up** on the other 6 of the 32 long cases (rc -2 or -3); the DFA answers.
- The no-match text is easy: most patterns stop there at a missing byte. A text that keeps those bytes is in the night's regimes. D208 addendum 9 counted up to 1.66 on no-match prose and
  `fixcap_design.md` up to 2.3 for the search choice; that is U4d-iv's, and T4 comes after it.
- **Match-here is withdrawn from the default.** `rx_match` at 0 of `(?m)^(.*),(.*)$`, a miss, at 400 / 4,000 / 40,000 bytes (`miss.py`, `build/pcrec --features all`, with and without
  `--no-captures`): today 3,426 at each; the DFA 3,977 / 38,607 / 384,912. On 21 of 28 the DFA's match-here calls the SEARCH and compares the start (`RX_DFA_MATCH "search-filter"`). It needs an entry that
  enters the `attempt` machine once; `groups-match-here` comes back when that exists. Where the text does match, count against today: 0.001, 0.54, 1.06.
- **Size** (`instr_findall.txt`, bytes compiled, against today). Without the VM (T2): 24 of 28 smaller, middle 0.57; larger: user/password 1.08, quoted key=value 1.23, nginx 1.27, access
  log 1.60. With the VM kept (T3, T4; today's plus the finish): all larger, middle 1.08, web address 1.27, nginx 1.35, access log 2.14.
- Not bounded here: time, cold caches, other compilers.

## 3a. What pcrec's machines have and the model lacks

The five answer-level findings of r412 all sat in this gap. `today.txt` has pcrec's own counts for the 28.

| pcrec has | the model | what the design does |
|---|---|---|
| views of a state by next byte, last newline, end; equal lists folded | has all three, never folded for slots | the finish keeps every view's slots; T1's listing is replayed against libpcre2 |
| rows filled also for view states no walk enters | counts them (`interned`), does not build them | the finish skips them |
| the starts, `s0` and one for each context atom (at most 16), chosen by none or the context atom of the byte before S (`s0`, `s1u[]`) | has them | one analysis over all |
| a start for the retry after an empty match | has it | built in T2 |
| priming over several bytes (long lookbehind), a start for `\G` | **lacks both** | declined, section 4 |
| obligations and tentative accepts (lookaheads over one character) | **lacks both** | declined, section 4; [CHECKERS] U6 |
| `&`, the character-stepped DFA, Unicode word boundaries | **lacks all** | not MOVING: the reader table, section 5 |
| atomic groups and possessive loops that a rewrite removes | lacks them; 17 of the 375 are left out by the parser or libpcre2, these among them | T1's listing against libpcre2 covers them, or they decline |
| nested loops over empty passes (`((?:(((?:$)*){0,2}){3}((b\|(?!a))){2,}){0,2}){1,2}?`) build | over 200,000 closure steps, left out: 4 of 10,000 random patterns and 3 of the 375 | T1 uses pcrec's own closure |
| `attempt` machine (21 of 28) or match-here (7) | one rooted machine | two hosts, section 2 |
| the scan-edge pass, stays, tables, compound parts | lacks them | the finish has none of them (section 9) |
| counts for the 28 | equal to pcrec's on 24; differ on nested-ab 4/3, kv-loop 13/9, loops-3 22/9, ISO date 49/50 | [T1] states a walk enters, merged states and registers are the model's on 27 of 28. The first three differed by the copies of `X+`. The ISO date enters 39 states for the model's 40 (38 merged in both): the trie shares the prefix of `\d\d-\d\d`, `\d\d\d` and `\d\d`, which hold no group |

## 4. What stays on the VM, or is declined

| pattern | why | until |
|---|---|---|
| a lookahead still undecided at the match's end: `(?:(a+)(?=bc)\|(a+))` | group 1 on `aabc`, group 2 on `aabd`, same S, E and next byte: the finish stops at E | [CHECKERS] U6 reads on past E |
| a lookbehind of more than one byte before S: `(?:(?<=fo)(a+)\|(a+))` | group 1 on `foaa`, group 2 on `xoaa`, from 2: the start has to know more than one byte | the finish takes the primed start |
| `\G`: `(?:\G(a)\|(a))` | the start has to know where the search began | the same |
| a group inside a lookaround | on a path the match does not take | [CHECKERS] U6 |
| a backreference | the saved text decides the match (D208 (3)) | - |
| a group a subroutine call delivers; recursion | the fact's `read:delivered`; no regular language | - |
| an atomic group or possessive loop the rewrites do not remove | the cut is not in the DFA construction | - |
| `\K`, callouts | excluded by their own rows | - |
| over a limit, or larger than `groups-growth` allows | section 2 | - |
| `--engine=vm`; by default `-fno-vm-free-search` | the caller said so | - |
| a lookaround with an unlimited repeat or an assertion in it: `^(?=.*\d)(\w+) (\w+)$` | no DFA form, groups or not | [CHECKERS] |

The first three are asked of the MACHINE, not of the text: its NFA has a checker (`nfa.nchk`), or an `N_GSTART`. That declines every
lookahead or lookbehind that is not a plain test of one byte beside a moving group, also one that is always decided inside the match
(`^(?!foo)(\w+) (\w+)$`); a test of one byte builds no checker and stays in.
[T1] So these are declined too, until [CHECKERS] U6: one character that can take several bytes (`(a)?b(?=.)`, `(a)?b(?!é)` in UTF-8), and a
lookaround that can read nothing (`(?!)`, `(?=a?)`). The reasons a user will read are the two tables of `mark_finish.c`; a search that
passed a limit has its own (`(a*)(.*)x.{14}`), apart from a pattern that needs the VM.
A condition on a group and the verbs do not stay on the VM: they do not compile (`(?:(a)|b)(?(1)c|d)`, `(a+)(*SKIP)b`). A call without delivery is spliced; the copy carries no marks.

## 5. The rows it is (no special case)

| table, today | change |
|---|---|
| captures verdict `CAPV_NONE, DEAD, FIXED, LIVE` | one value, `MOVING`, between FIXED and LIVE: every tracked group's reason is `unset-path`, `repeated` or `width` |
| `group_fill_rows[]`, row `per-group` | its source gains `register`; no new row |
| the build-site rows | two rows, `finish-attempt` (`PCREC_MAX_DFA_STATES_GOTO`) and `finish-search` (`PCREC_ANCHORED_MAX_STATES`), picked by the scan choice, whether or not a match-here machine was built |
| the split's rule (`split_open`): FIXED | FIXED or MOVING, each with its own default (section 7); a finish that is not built is a decline, not a condition of the rule |

**Who reads the verdict.** The reason is not a guard: the fact records only the FIRST reason met (`(?:(?=(a))a|b)` reads `unset-path`). What keeps such patterns out is that another row
already excludes the DFA (`others`). Every reader, with MOVING's answer:

| reader | today | MOVING |
|---|---|---|
| the full move (`select_engine.c`, "THE FULL MOVE") | FIXED, and `--engine=dfa` or no VM can run it | **only `--engine=dfa`**, no `&` in the program, not the character-stepped route |
| `sr_captures` (the refusal beside `&`) | speaks when LIVE | speaks when LIVE or MOVING; else `\w+&~(a+)b` dies as an internal error |
| `island_refuse` (`--ucp -e utf8`, `\b(a+)\|(\w)\b`) | captures text when LIVE | the same for MOVING |
| the `--engine=dfa` refusal | captures text when LIVE | past a limit or a decline: names it |
| `split_open` | FIXED | the row above |
| `ir_refusals[]` (`compile.c`, `irr_fixed`) | FIXED | a row for MOVING; else `--emit-ir` is an internal error |
| `gf_fixed`, `gf_unset` (`emit_dfa.c`) | FIXED; DEAD, NONE | `gf_fixed` takes MOVING |

`PcrecSuccess` gains the subject and its length: the finish needs them and the writer has only spans today. The search start joins
with the unit that admits `\G`.

**By default 27 of the 28 can move.** The split needs a prefilter that is exact, and a pattern that can match empty has none (the web address, `today.txt`).

**Lowering.** `A_CAP` with a mark becomes two epsilon nodes instead of being skipped (`ast_bare`), only in the finish's NFA. There the prefix trie declines an alternation in which a
branch holds a marked group: sharing a prefix would merge the marks of two branches. [T1] As built it leaves out that branch only; the branches beside it still share
their prefixes, which moves no mark (only neighbours are ever joined).

## 6. The timing night (rule written before any data; run as code on made-up outcomes, `drill.txt`)

It judges only T4. Arms, one variable: TODAY (the row `moving` off), TAGGED (on), TODAY2 (off again), one window, after U4d-iv, so the rest of the default is the same in all three. gcc -O2, the dev box, pinned.

**Patterns:** the 28 of `big.py`, the 16 of `long_rows()` in `instr.py`, tagcensus's 282, as they stand at this commit. **Groups:** four or more moving groups; fewer, where today's program can back up (`VM_FRAMELESS` 0); fewer,
where it cannot. **Regimes with matches:** dense find-all; one record a call; one match in 4 KB of prose; one match of 4 KB; one of 64 KB; dense separators. **Without:** 4 KB with no match in which the pattern's needed
bytes DO occur. No match-here. All patterns of a group judge; nothing is chosen from the data. Cycles a match, before and after, stand beside every ratio.

A pattern is SLOWER in a regime if TAGGED/TODAY is over 1.044 and over that regime's floor (1 + the 95th percentile of TODAY2/TODAY's distance from 1), and again in one re-run.

| row | applies to a group (first match) | verdict |
|---|---|---|
| 1 | an answer differs from libpcre2, or the DFA gives up | RED, no verdict |
| 2 | fewer than 10 patterns | REPORTED, not judged; stays on today's path |
| 3 | more than a quarter of its patterns decline on size | HIS: size decides, not speed |
| 4 | in a decided regime with at least 10 patterns the middle ratio is over its bar: where matches are frequent, 0.80 (four or more moving groups) or 0.95 (fewer); where they are rare (one match in 4 KB of prose, and no match), 1.00 | STAYS on today's path |
| 5 | a regime is undecided: TODAY2's middle is over 1 % from TODAY's; or TODAY2 times 1.06 does not read slower; or the floor is over 1.06 | UNDECIDED: that regime once more with twice the rounds, then the owner |
| 6 | a pattern is SLOWER, in any regime | HIS, with the cause read from the emitted code (D233); until he accepts, it stays |
| 7 | otherwise | ON |

Apart from the rows: a text on which today gives up and the DFA answers has no ratio and is listed as a win. A pattern past the growth limit is today's artifact and leaves the ratios.

| made-up outcome | verdict |
|---|---|
| every pattern at about half | ON |
| the middle at 1.10; at 0.88 with many moving groups; at 0.88 with few | STAYS; STAYS; ON |
| TODAY against itself reads 3 % apart; one regime with 9 % noise | UNDECIDED; UNDECIDED |
| the noisy regime beside a decided loss | STAYS |
| a group of one, a win; a group of two, one slow | REPORTED; REPORTED |
| one pattern 1.10, again in the re-run; gone in the re-run; slower only without a match | HIS; ON; HIS |
| today gives up on one text; the DFA does | ON, the win listed; RED |
| two of twenty too large; eight of twenty | ON; HIS |
| only the rare regime over 0.80, under 1.00 (middle 0.90); only the rare regime at 1.02 | ON; STAYS |

**Why the rare regimes have their own bar** (r413 C1, ruled before any timing): a rare match leaves the groups little to save, and goal G1 speaks of the cost of the groups.

**What to expect.** Fed with this study's counts, also with a third of every gain given back, the group of large patterns reads HIS (`drill.txt`): the middle of the one-match-in-4 KB regime is 0.82 (0.88 with a third back), under the rare bar, and row 6 finds the comma-only text and the 64 KB one of section 3. So the night will bring him that question, not a silent yes. The groups of small patterns hold 11 known losers of 12-26 and will most likely stay.

Before step 4 (PLAN, r413 C2 and C3): a regime under 10 patterns is printed NOT JUDGED, and the text and `drill.py` are brought together on the control, with `^(.+),..,(.+)$` (8 and 12 fields, `,,,` and `a,a,a,`) added to the pattern list.

## 7. Steps

| step | what | who sees it | gate |
|---|---|---|---|
| **T1** marks, dark | the finish's NFA with mark nodes, the trie's decline, the splice; its build-site rows; origins beside the steps; the retry's start; the slot analysis and registers; the minimizer's label; a listing of a finish as text. All only on request | nobody | byte identity over the corpus; the listing replayed against libpcre2 before any C exists; pcrec's counts for the 28; plants and reach of section 8 |
| | [T1] as built: `src/opt/mark_finish.c` (what has a finish, its build, the listing), `src/opt/mark_regs.c` (slots to registers, the loops, the early end), origins in `src/ir/dfa.c`; `pcrec-harness --harness=finish-listing` | | |
| **T2** `--engine=dfa` | `MOVING` and its readers; the finish as code; the register source; search, match-here, retry; `emit_match_def` asks for group 0 alone, no finish runs for it; the declines of section 4. Spec: cli.md 1.13 and 2.10, tuning.md 2.63, pattern_language.md 7.13, limits.md 8.4, `RX_NCAPS`, the give-up text, the cost of a missing match-here | who passes `--engine=dfa`: refused before, compiles now. **First step that serves the large patterns** | `--engine=dfa` over every captures-only pattern against libpcre2 and the forced VM; no mover without the flag; F6's two patterns still refused; gcc's cost recorded |
| | [T2] as built: `src/gen/emit_finish.c`, one function `<p>__groups`, a further reader of the walk of T1. The search is an entry of its own, `<p>__span`, that knows group 0 alone; `_search`, `_match_caps` and the retry call it and then the walk, `_match` calls it only. `moving.rxt`, `moving_check.py` | | |
| **T3** the default, switched off | the split's row for MOVING, off, with its own test lever; `groups-growth`'s row; the stamps, one for the finish's host | nobody | with the lever: all of section 8; without: identity but for a new stamp value |
| **T4** the switch | per section 6 | everyone | the manifest equals the movers; REACH sweep |

- **T1's listing**, on request: a lever of `src/core/harness_levers.def`; it holds for each start, state and view the step's target,
  its operations and the final reading, enough for a replay with no other input.
- **For T1's brief:** the machine needs both kinds of start, ordinary and retry, and `Dfa.notempty` is one flag a machine.
- **T2 waits for nothing**: not for U4d-iv, not for a timing night. All 28 are inside its declines.
- **T4 comes after U4d-iv.** Fixed and moving groups have a default each, so switching one on never switches the other. One public deny, `-fno-vm-free-search`, turns both off; public because this can be slower for someone (D195). No new flag bit.
- T1 is the unit [CHECKERS] U5 plus the analysis. T1 and T2 may be one set, landed apart.
- This is new optimization work under D212 addendum 1's hold; the go for T1 and T2 is an exception the owner gives or not.

## 8. Tests

Every group of every match against libpcre2 10.46: every start, and its real retry after an empty match. "Machine": the model's machine interpreted, plain and with collapsed loops. "C": both emitted forms through gcc.

| population | patterns (left out) | machine: matches, retries | C: patterns, matches, retries | wrong |
|---|---|---|---|---|
| r412's table and the named witnesses | 29 (5) | 474,121, 86,668 | 24, 474,121, 86,668 | 0 |
| the 28, their texts and 3,000 damaged lines each | 28 (0) | 281,991, 0 | 28, 283,814, 0 | 0 |
| two of the 28 on texts built from their own pieces | 2 (0) | 9,423, 0 | - | 0 |
| the 70 hard cases of the first spike | 70 (0) | 1,184,218, 114,374 | 70, 1,184,218, 114,374 | 0 |
| the 375 with a moving group | 375 (20) | 3,663,140, 333,307 | 355, 3,663,140, 333,307 | 0 |
| the critic's family for copies and shifts | 693 (0) | 1,626,928, 27,075 | 693, 1,626,928, 27,075 | 0 |
| random, small grammar | 15,000 (0) | 61,867,095, 6,323,900 | 1,500, 6,057,293, 740,309 | 0 |
| random, with assertions everywhere | 10,000 (4) | 85,708,344, 12,036,077 | 1,499, 13,336,942, 1,817,645 | 0 |
| the same in UTF-8 | 2,000 (0) | 16,129,026, 1,944,787 | 500, 4,169,328, 500,114 | 0 |
| **sum** | | 170,944,286, 20,866,188 | 30,795,784, 3,619,492 | 0 |

Left out: patterns outside the model's parser or limits (`answers.txt` names each reason); section 4's declined shapes are among them. On 16,927 matches libpcre2 gave up at a match limit of 300,000 and nothing was compared.

**Reach**, counted in each random run and red at zero: the least of the runs, small grammar / with assertions: a collapsed loop 210,381 / 415,603, a shift 3,652 / 49,521, a copy 29,731 / 166,471,
a reading that depends on the view none (it has no assertion) / 2,219,445, a last newline none / 32,005, and the retry's start.

**Plants** (`plants.txt`): each is red by a pattern NAMED in the suite, not only by chance.

| planted mistake | named patterns that catch it | the 28 | the 70 | family | 1,500 page | 1,500 anchored |
|---|---|---|---|---|---|---|
| `drop`: register writes left out | `(a)??`, `(a*)(b*)` and 14 more | 28 | 29 | 679 | 623 | 634 |
| `late`: writes one byte late | `(a)??`, `(a*)(b*)` and 14 more | 28 | 29 | 668 | 618 | 626 |
| `nocopy`: register copies left out | `(a)?(.)*.`, `(?:.b\|(a))*(a)` and 1 more | 12 | 0 | 433 | 14 | 49 |
| `order`: a step's copies in the wrong order | `(a)?(.)*.`, `^(.+)\W(.+)\W(.+)\W(.+)$` | 7 | 0 | 290 | 6 | 22 |
| `shift`: a shift run once at a loop's exit | `(a)?(.)*.`, `^(.+)\W(.+)\W(.+)\W(.+)$` | 0 | 0 | 220 | 5 | 11 |
| `label`: copies left out of the minimizer's label | `(?:.b\|(a))*(a)` | 0 | 0 | 0 | 0 | 2 |
| `origin`: the LAST thread to reach a node gives the marks | `(.)?.*`, `(a)?(.)*.` and 5 more | 15 | 7 | 668 | 427 | 412 |
| `posview`: a position view with the same list is the same view, whatever its marks | `a(?:$()\|)`, `(a+)(\s*$)?` and 2 more | 0 | 0 | 0 | 0 | 18 |
| `atomview`: the same for the views by the byte at the position | `(a+)(\b)?`, `a(?:\b()\|)` and 2 more | 0 | 0 | 0 | 0 | 20 |
| `oneread`: one final reading a state, whatever stands at E | `a(?:$()\|)`, `(a+)(\b)?` and 6 more | 0 | 0 | 0 | 0 | 74 |
| `ctx`: entered as if S were 0 | `(?:(?<=a)(b)\|(b))` | 0 | 5 | 0 | 0 | 96 |
| `finpart`: final readings left out of the first partition | `(.)?.*` | 1 | 0 | 2 | 8 | 41 |
| `loopend`: a loop's writes forgotten when the loop ends at E | `(?:.b\|(a))*(a)`, `^(.+)\W(.+)\W(.+)\W(.+)$` | 0 | 8 | 259 | 47 | 89 |
| `before`: final reading taken before the last step's writes | `(a)??`, `(a*)(b*)` and 14 more | 25 | 26 | 668 | 556 | 601 |
| `retry`: the retry entered at the ordinary start | `(\|a)`, `(a)??` and 4 more | 0 | 7 | 6 | 180 | 279 |
| `unset0`: unset written as 0 | `(a)??`, `(a)?(.)*.` and 7 more | 8 | 21 | 634 | 582 | 600 |

**[T1] The suite.** `tests/captures/run_finish.sh`, sabotage rows S5850 to S5883. It walks the listing three ways: by origins, by registers, and as the finish will
run (loops once, the early end). Against the table above: in pcrec a list is cut at its accept, so `origin` cannot show at an accept and `(.)?.*` does not catch it; `(a)?(.)*.` does. `(|a)`
has no moving group; `(a)??` and `(|a)(b)?` stand for `retry`. Last in, first out costs 3 looks a slot in pcrec's edge order, not the square; the test asks for at most 2.5.
`before` and `loopend` are mistakes of the walk, not of the machine: they are T2's to plant, in the emitted code. Added: a cycle of copies (`(.)?(?:(a)|b)*(.)b`), two for the early end
(`(a)??`; `(?:abc|(a))`), the copy form of `X+`, the call's copy (`x?(a)(?1)(b)*`), the step memo without its origins, the declines.

The last columns say why the names are needed: the 28 and the 70 miss `shift`/`label`/the view mistakes or catch them by luck. The suite gets the 29 patterns of `pops.py`'s `NAMED`, r412's table, the 693-pattern
family, both random grammars and the 28. Patterns of section 4 are tested to be DECLINED. [T1] Two tests move to T2, which has the artifacts they need: the forced VM as a second witness
(it shares the parser, so libpcre2 is the judge), and the groups of declined patterns under the default.

## 9. Departures from the accepted note

`tdfa_arch.md`'s sites, one line each. Not listed: as written there.

| there | here |
|---|---|
| the marks are a member of the thread payload (site 9; `checkers.md` Part 4) | outside the identity: measured, that is what multiplies the states. RF-5 is not needed for marks. A checker's payload is untouched; an origin names (NFA state, payload) |
| "copy-free" as stage 1's condition | dropped: 13 of the 28 need copies |
| sites 1, 2, 14: verdict, override, success writer | built since; section 5's readers |
| RF-4, one accessor for a step's operations | still first, inside T1 |
| site 5: the memo key covers the tags | the finish is outside the memo; nothing to add |
| site 6: about 29 tests on NFA node kinds decide the new kind | only the walks that see the finish's NFA: closure, step, trie, splice, `eps_edge` (the cycle test behind the empty-pass rule, K18) and `build_dfa_body`'s entry scan; the others assert they never meet a mark. [T1] Two pass it as an empty step without asserting, `wdrain` and `width_succ` (`src/facts/kset.c`): facts are asked of the search's NFA, never of a finish's |
| site 12: readers of a self-loop as a stay, the scan-edge pass | not run on the finish; it has its own loop rule |
| site 17, RF-8: a new Job machine joins four hand lists (prime pool, prime roles, frees, start-table bits) | joins frees; the other three do not apply, as primed machines are declined. RF-8 rides if it is open |
| site 25: a compound part that writes groups | a part calls the same writer; `(?:^\|,)(\w+)$` under `--engine=dfa` is T2's witness. [T2] So is `a*(c^)?+$`: the shell of a compound has a retry of its own, and that retry needs a walk of its own |
| site 26, RF-6: the lowering choice as rows | not needed: the finish has its own build site |
| site 33, RF-7: `_match_caps` as an entry row | the finish is a new callee of `_search`, `_match_caps` and `__retry`, all through the success writer. [T2] Not through every success site: a scan has many, the walk one caller each, so the caller that has S and E asks for the walk and hands its marks to the success writer |
| `fixcap_design.md` 8: a stamp for the route (D46) | T3: the host of the finish, or none |
| section 5's readers of the verdict | [T2] two more: `pd_no_moving` (`mark_finish.c`), `pcrec_mark_finish_attach` |
| the order of colouring in T1 (crowded sets first, a copy spared) | [T2] dropped: over 1,672 moving patterns no register fewer, 10 copies more; over the 28 no copy run differs (`docs/dev/lanes/tagt2_evidence/copies28.txt`) |
| `tdfa_eval.md`: the shared-sentinel table form | not built (section 1, code) |

## 10. What the predicate blocks get

- **A label's value at the match's end:** follows. A label is a mark pair; "reset on entering a branching" is one more kind of write, `unset`.
- **A label tested in the product:** follows for "set or not": that fact joins the identity, for that label only. A test of the label's TEXT does not follow; it is a backreference's problem.
- **Longer lookaheads:** do not follow from this page. A tentative end needs its register in the SEARCH, and no mark is in the search here. U6 needs marks there, or a finish that reads on past E.

## 11. Standing questions (docs/design/CLAUDE.md)

1. **Regime.** Relevant. All cost figures are user instructions on hits in warm loops, gcc 15.2, dev box; section 3 names the longest match of each row. Cycles can turn them: on ordinary text the study of 12-26 counted 36 % and timed 9 %. Nothing is
   switched on by a count.
2. **Independent control.** Relevant. Answers: libpcre2, which shares nothing with the construction. State counts: the machine without groups goes through the same model, so their equality is a fact of the model; the outside control is pcrec's own count (section 3a). The timing rule: made-up outcomes with the verdict
   written first.
3. **What moves on regeneration.** Not relevant: no table or calibration. T3's stamp value is a step of the abi number at landing (D207).

## 12. Reproduce

    make -j8; E=docs/dev/lanes/tagdesign_evidence
    python3 $E/lab.py named      # also big cases family pop pieces; page SEED N; anchored SEED N; utf8 SEED N
    python3 $E/verify.py big     # the same through gcc, both forms
    python3 $E/plants.py; python3 $E/today.py; python3 $E/ratio.py; python3 $E/visits.py
    python3 $E/sizes.py; IDENTS=tag,value python3 $E/sizes.py; python3 $E/grow.py; python3 $E/cost.py
    python3 $E/instr.py          # MODE=record, none, long, here
    python3 $E/miss.py; python3 $E/drill.py

## 13. Where each finding of r412 is closed

| finding | closed in |
|---|---|
| F1 lookahead past E | sections 1, 4 (declined), 10 |
| F2 context before S | sections 1, 4 (declined) |
| F3 two views, one list | section 1; the model keeps every view; plants `posview`, `atomview` |
| F4 two faults of the model | the model has no waiting assertions; anchored population, section 8 |
| F5 the retry's start | section 1; plant `retry`; T1, T2 |
| F6 MOVING's readers | section 5 |
| F7 its machine | sections 1, 2 |
| F8 match-here's cost | owner's page, section 3; `groups-match-here` withdrawn |
| F9 the VM stays by default | owner's page; section 3, both sizes; section 6 has no match-here arm |
| F10 the timing rule | section 6, `drill.py` |
| F11 one switch for two | section 7 |
| F12 the scope question | owner's page: third choice, my leaning; section 6's groups follow it |
| F13 growth | owner's page, sections 2, 3a |
| F14 the loop rule | sections 1, 3; long matches in section 6 |
| F15 the analysis's cost | section 1 |
| F16 the split's conditions | section 5 |
| F17 tests | section 8 |
| F18 compile cost | PLAN: section 2, T2 records it |
| F19 nginx with six parts | section 2 |
| F20 the owner's sentences | owner's page |
| F21 the predicate blocks | section 10 |
| F22 departures | section 9 |
| F23 the hold | owner's page, section 7 |
| F24 what does not compile | section 4 |
| F25 one writer; T2 first | sections 1, 5, 7 |

Review r413 (the re-check of rev 2):

| finding | closed in |
|---|---|
| A1, A2, A3, A9 the question | owner's page |
| A4, A5, A4b the headline table | owner's page |
| A6 what stays on the VM | owner's page |
| A7 time against count | owner's page |
| A8 comma-only worst case | owner's page |
| B1 lookbehind through the test | section 4 |
| B2 what the finish hands to the writer | section 1 |
| B3 one function | section 1 |
| B4 two limits | sections 1, 2, 5 |
| B5 unminimized | section 1 |
| B6 the walkers | section 9 |
| B7 the starts | sections 1, 3a, 5, 7 |
| B8 the listing | section 7 |
| B9 `rx_match` | section 7, T2 |
| C1 the rare regimes | section 6, `drill.py` |
| C2, C3 | PLAN before step 4, named in section 6 |
| D1 compile cost's reason | section 2 |
| D2 stale result files | evidence re-run; sections 1, 2, 3a, 8 |
| D3 the worst machine | section 1 |

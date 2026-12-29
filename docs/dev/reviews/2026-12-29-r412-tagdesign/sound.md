# Critic sound, round r412 (tagdesign)

## Findings


### SOUND-1 (draft; numbers follow) `view_same` compares lists and accepts only: two views with the same list but other marks are ONE view in pcrec's machine
Subject section 1, "What a state's identity gains: nothing. Today a state is its ordered list of threads per view, plus the view states (`view_same` and `intern`)".
Example `a(?:$()|)` on `a`: the EOL view and the interior view both hold the bare accept; only the marks differ.

### SOUND-1 (final text; replaces the draft above) A view with the same thread list but other marks is lost: "nothing" is wrong for pcrec's own machine
- CONFIRMED by code reading, today's artifact and libpcre2 (there is no build to run). Severity: **answer**. Mend: one rule in T1 plus a sentence. Blast radius: every pattern with `$`, `\Z`, `\z` (own view states) or `\b`, `\B`, `(?m)`, a one-byte lookaround (atom views).
- Attacks section 1: "**What a state's identity gains: nothing.** Today a state is its ordered list of threads per view, plus the view states (`view_same` and `intern`, `src/ir/dfa.c`)."
- Two TEXTS that lead to the same lists may share a state: true. Two VIEWS of one state with the same list may not share: they are read at the same place with the same registers, and only the view says which marks count. `view_same` (T/src/ir/dfa.c:3219) compares list, accept and payload; `make_state_t` interns `eolvar` only if a list or accept differs, and `intern` gives equal views one storage (`owner[]`).
- Input: `(a+)(\s*$)?`. libpcre2 (`python3 R/sound/w/o.py`): on `a` group 2 = (1,1); on `ab` group 2 is unset; both E = 1. After the `a`, both views hold [a, \s, accept]. Today's match-here machine (`--no-captures --engine=dfa`) has `rx_anchored_eol_view[4] = {65535,65535,65535,6}`: the state after `a` (row 1) has NO end-of-line view. A finish built on it has one reading there, so one of the two answers is wrong. Same: `(\w+)(\s*$)?`, `a(?:$()|)`, `(a+)(\b)?`.
- The model cannot show this: it has no views. It keeps `$`, `\b` and lookaheads as PENDING entries of the one thread list (keys `('M','Z')`, `('A',..)`), so the list itself differs. The page never says so.
- Follows: "Raw states are equal with and without groups ... that is the construction, not luck" (section 2) and "never has more states, before merging" (owner's page) are shown for the model only. In pcrec such patterns need view states the machine without groups does not intern.
- Say instead: "Two views of a state are one only if list, accept AND the origin and marks of every thread and of the accept are equal. A view state is a target of every step into its owner: that step writes its slots too. `adfa`, minimized ignoring marks, merges them again. Raw states can therefore exceed today's by the view states; T1 counts them."

### SOUND-2 The committed model gives wrong groups on small patterns; "wrong: 0" holds only for populations without the shape
- CONFIRMED. Severity: **answer** (of the model), **doc** (of the page's evidence). Mend: two lines. Blast radius: the reference T1's listing would be held against.
- Attacks section 8's four "0" rows and "Every group of every match, both emitted forms, against libpcre2 10.46."
- `python3 R/kit/chk.py '' '(?:(a)\b|.)' random 4000 alphabet 'ab \n'`: code-bad 3271, table-bad 3271 of 22,568 matches. On `a `: libpcre2 0(0,1) 1(0,1), model 1 unset. Same with `(?:(a)(?=b)|.)` (1,677 bad) and `(?:b(?:(\b)|)|a)` (1,503 of 9,957).
- Of 115 patterns from 15 templates x 8 one-byte assertions (R/sound/w/min.py), all strings to length 5 over `ab \n`: 21 give wrong groups, 28 more have no reading at E (the emitter writes `__builtin_unreachable()` there or falls on the only reading). In the anchored random grammar: 8 of 6,122 patterns.
- Cause (checked by changing only it): `Mach.__init__` asks "did this match end at E?" with `w[0][1]==('p',0)`, the SYMBOLIC form of the end mark. If every path to that state ends one byte after S, the analysis ties the end to the START (`('s',1)`), the test fails and the reading is dropped. Asking the ORIGIN instead (was the end mark crossed before this byte?) gives 0 wrong on the same 115 and on 10,011 patterns of the same random draw.
- The page does not state the end test at all. Say: "The reading at E is the reading of the accept in the view that holds at E, never of an accept made after the next byte; decide it by origin, not by the value's form", and add the anchored population to the table.

### SOUND-3 The notempty retry question is not open: it needs a start of its own, and pcrec's root for it already exists
- CONFIRMED. Severity: **design**. Mend: replace the OPEN bullet. Attacks section 7: "OPEN, for T2's build design: whether the notempty retry's start needs a finish of its own ... T2 declines a pattern that can match empty if it does", while T2's row says "the notempty retry gets its own start".
- `(a)??` on `a`: the retry matches (0,1) with group 1 = (0,1); the ordinary start's list is cut at its accept, so there is no thread. In my first pool the ordinary start was wrong on 22,074,656 of 22,110,920 retry matches (3,500 of 3,505 patterns).
- With an own start (no accept at S, walk not cut) the finish is right on every retry match run: see PROBED-AND-HELD. The ban must also cover an accept still waiting on the byte at S (`(?!b)`, `\b`); my first try banned only the start closure and was wrong on 645 patterns.
- So declining is not needed: `(.*)`-like patterns that can match empty are common. The root exists (`d->notempty`, dfa.c:4341-4348). It is one more START of the finish, and the slot analysis must run from it too.

### SOUND-4 The random population does not catch four likely mistakes at all, and `shift` only by luck; a 9-character pattern catches `shift` every time
- CONFIRMED. Severity: **design** (test plan). Mend: small. Attacks section 8: "The last row of the table is why the random population belongs in the suite".
- 1,500 patterns each, seed 21 (R/sound/out/plants_lab.txt): "page" = the page's grammar, "anchored" = mine (assertions, empty branches, flags, newlines, runs up to 531 bytes). "Anchored" carries 4 wrong patterns of its own from SOUND-2, so read it as above 4.

| planted mistake | page | anchored |
|---|---|---|
| origin of the LAST thread to reach a node, not the first | 396 | 340 |
| unset written as 0 | 464 | (many; run stopped by my own script) |
| final reading taken before the last step's writes | 434 | 413 |
| self-loop's writes forgotten when the loop ends at E | 42 | 60 |
| final readings left out of the first partition | 8 | 90 |
| **copies left out of the minimizer's label** | **0** | 9 |
| **one reading a state, whatever stands at E** | **0** | 95 |
| **finish entered with the wrong byte before S** | **0** | 114 |
| **mark behind a waiting assertion written after the byte** | **0** | 250 |

- `shift`: seeds 1 to 8 hold 3, 0, 5, 2, 7, 4, 4, 6 patterns with a shift on a self-loop; caught 3, 0, 4, 2, 5, 3, 3, 6. A draw of 1,500 can hold none (seed 2), so more subjects do not help.
- The directed family: an optional group, a loop with a group, a tail that takes the loop's last byte. Shortest: `(a)?(.)*.` on `abbb`, group 2 = (2,3), planted machine: unset. 693 patterns (9 heads x 7 loops x 11 tails, R/sound/w/shiftfam.py) hold 202 with the shape; **202 of 202 caught, in each of 5 seeds**.
- Say: add `(a)?(.)*.` with `abbb` by name, the family, and an anchored grammar; and let the suite COUNT the patterns with a collapsed loop, a shift, a copy and a view-dependent reading, failing at zero.

### SOUND-5 What the model's code does that the page does not say
- CONFIRMED by reading. Severity: doc, except where marked. "Wrong" = a builder with only the page gets wrong answers.

| rule in the code | page | builder without it |
|---|---|---|
| end test at E (`w[0][1]==('p',0)`) | absent | **wrong** (SOUND-2; the code is wrong as well) |
| readings keyed by the byte at E, end, last newline (`fin[i][c]`, `eof`, `nl`) | only "the final reading of the groups" | **wrong** if one reading a state (plant: 95 of 1,364) |
| assertions wait in the list; their marks are written at the position BEFORE the byte (`'Q'`) | "On the step, after the byte" | **wrong** if copied with waiting assertions (plant: 250); right with pcrec's views if every view has slots (SOUND-1) |
| one machine and one analysis per context of the byte before S, merged later; registers = the largest of them | "entered with the context of the byte before S" | right if the analysis runs from EVERY start, wrong if from one; one joint machine may need more registers than the page counts |
| `norm`: unset if either edge is unset | absent | right: open and close nest, so a thread in the accept has both or neither. A label read in mid-match (section 10) has no such guard |
| registers hold a value PLUS a constant; copies may add one | "a saved position" | right, but a copy without the constant is wrong; say it |
| the spare: `seq` reuses one spare for several cycles | "one spare for a cycle" | right: when only cycles are left, no reader of the spare is left |
| `loop_of`: no collapse if self-loop classes write different lists or the list is a shift; then the step writes every pass | "always writes the same", and the shift rule | right |
| the loop's writes also run when the loop ends at E | "at its exit" | **wrong** if exit is read as "by a byte" (42) |
| `settled`: the walk stops early once nothing can be written | absent | right, slower; the page's instruction counts include it |
| only LIVE marks have slots | "every (thread, mark) pair is a slot" | right, more registers than counted |
| (pcrec only) `step_target` remembers a target by its pre-set and skips the closure | "The closure walk knows both" | wrong if origins are not kept with the remembered target, as an index into the pre-set |

### SOUND-6 A second wrong answer of the committed model: `$` followed by a lookahead
- CONFIRMED. Severity: **answer** (of the model), **doc**. Mend: one condition. Not a fault of the construction: pcrec resolves `$` in views and does not wait.
- `python3 R/kit/chk.py '' '(a(?:$|b))(?!c)' random 4000 alphabet 'abc \n'`: code-bad 138, table-bad 138 of 1,716. On `ab`: libpcre2 1 = (0,2), model (0,1).
- Cause (one change checked): in `delayed` (studies/dfacap_spike/tdfa.py) a waiting lookahead reached through `$` stays alive after a byte was read, though `$` already failed. With SOUND-2's fix alone, 41 of 160 such patterns are wrong; with both, 0.
- Together with SOUND-2: the parser also refuses a quantified assertion and anything that consumes after `$`, `\z`, `\Z` (about 1 in 10 of my patterns). So the page's evidence on assertions is thin. Section 4 lists only "`\G`, `\p`, possessive loops and the like"; name these two there.

### SOUND-4, additions
- The page's other three populations against the same plants (R/sound/out/big3.txt; the 28 / the 70 / the 375; the 375 less one pattern that my own UTF-8 case folding gets wrong, 19 skipped, 2 over my time limit):

| plant | 28 | 70 | 375 |
|---|---|---|---|
| copies left out of the minimizer's label | **0** | **0** | **0** |
| `shift` | **0** | **0** | **0** |
| one reading a state | 0 | 2 | 6 |
| wrong byte before S | 0 | 7 | 11 |
| mark behind a waiting assertion written late | 21 | 11 | 14 |
| first partition without the final readings | 0 | 1 | not run |
| loop's writes forgotten at E | 0 | 6 | not run |
| last thread's origin | 15 | 10 | not run |
| reading before the last writes | 25 | 25 | not run |

- So the minimizer's label, a rule section 1 rests on, is guarded only by luck: random seeds 1 to 4 catch it in 1, 1, 4, 1 patterns, seed 21 in none, and my `shift` family does not catch it. Shortest witness of 66,684 tried: `(?:.b|(a))*(a)` on `abba`, group 1 = (0,1), planted: unset. Add it by name.
- The 693-pattern family also catches `order` in 286 and `nocopy` in 433 patterns (page: 7 to 12 and 19 to 26 per draw).
- "unset written as 0" on the anchored draw was not measured (my runner stopped on it).

## PROBED-AND-HELD
With the two model repairs (SOUND-2, SOUND-6) the CONSTRUCTION of section 1 held. Machines interpreted in C (R/sound/w/lab.py, drv.c), each match run twice (writes every step; loop writes once at the exit), all groups against libpcre2 10.46 find-all:

| population | patterns | matches | retry matches (own start) | wrong |
|---|---|---|---|---|
| the page's grammar, new seed 41, plus all strings to length 5 over 5 letters | 20,000 | 225,519,774 | - | 0 |
| anchored grammar, seed 31 (end test repaired) | 10,011 | 101,771,561 | 13,110,038 | 0 |
| the same, seed 51 | 6,873 | 68,098,523 | 9,649,284 | 0 |
| the same, seed 77 (both repairs) | 5,143 | 52,233,078 | 6,935,408 | 0 |
| UTF-8: `.`, `[^a]`, `[é-ü]`, 2 to 4 byte characters | 2,924 | 3,332,843 | 446,165 | 0 |
| counts to 30, nested nullable loops, runs to 3,000 bytes | 115 | 549,463 | 76,686 | 0 |
| the committed emitter through gcc, code and table (end test repaired) | 2,383 | 13,735,692 | - | 1 (SOUND-6) |

- Reach: every string up to 5 bytes over `a b A space \n` (`a é € \n` for UTF-8, to 4 characters) for every pattern, so a wrong answer with a witness of at most 5 of these letters would have shown. Longer witnesses only by random draw: to 14 bytes densely, runs to 531 bytes (3,000 in the last-but-one row). Largest machine there: 47 registers.
- Not reached: `\G`, `\p`, possessive, wide lookarounds, quantified assertions, consuming after `$`; matches where libpcre2 stopped at my match limit (300,000) were left out (under 1 in 10,000; 1 in 60 in the 3,000-byte row).
- Held by these runs: list order as priority; a losing thread's slots dropped; a group keeping its last pass; empty passes; unset as a slot at -1; start as a slot; shared edges; register sharing; parallel copies; loop writes once at the exit; S > 0; empty matches; `(?i)`, `(?s)`, `(?m)`.
- Held by argument: one spare is enough for several cycles (when nothing is free only cycles remain, and no reader of the spare is among them); `norm` never fires on an accepting thread (open and close nest).
- Agreed: `shift` is caught 3 and 0 times for seeds 1 and 2, as the page says. My re-run of the 28 and the 70: 0 wrong.
- DISCLOSURE: at 00:09 a shell glob over the session's tasks directory printed the opening lines of another critic's transcript (the owner critic's prompt, no findings). I opened nothing further, and nothing here uses it.

## Patterns for the suite
Right answers from libpcre2 10.46 (`python3 R/sound/w/o.py PATTERN SUBJECT`).

| pattern | subject | groups | why |
|---|---|---|---|
| `(a+)(\s*$)?` | `a` / `ab` | 2 = (1,1) / unset | SOUND-1 |
| `(\w+)(\s*$)?` | `ab` / `ab,` | 2 = (2,2) / unset | SOUND-1 |
| `a(?:$()|)` | `a` / `ab` | 1 = (1,1) / unset | SOUND-1 |
| `a(?:\b()|)`, `(a+)(\b)?` | `a` / `ab`; `aa ` | 1 = (1,1) / unset; 2 = (2,2) | SOUND-1, atom views |
| `(?:(a)\b|.)` | `a ` | 1 = (0,1) | SOUND-2 |
| `(?:b(?:(\b)|)|a)` | `b ` | 1 = (1,1) | SOUND-2 |
| `(a(?:$|b))(?!c)` | `ab` | 1 = (0,2) | SOUND-6 |
| `(a)??` | `a`, find-all | (0,0) unset, then (0,1) with 1 = (0,1) | SOUND-3 |
| `(a)?(.)*.` | `abbb` | 1 = (0,1), 2 = (2,3) | SOUND-4, `shift` |
| `(?:.b|(a))*(a)` | `abba` | 1 = (0,1), 2 = (3,4) | SOUND-4, minimizer label |

## End
CRITIC COMPLETE

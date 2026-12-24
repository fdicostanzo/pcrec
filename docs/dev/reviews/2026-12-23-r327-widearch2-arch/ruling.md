# r327 widearch2: ruling critic

## Read

COMMON; D227; D134 + addendum 1; widearch2_rulings; r325 review (rulings) and its ruling critic; the note whole; D206 add. 3, D130 add. 1, D212 + addenda, D129 item 4; plan rows [WIDE-CLASS-STEP], [DFA-TABLE-DIAL], [UCP-LOOKBUDGET]; wclass_timing.py.

## Status of prior findings

- W10 FIXED. "So for `\p{L}` the DEFAULT over the VM hybrid is ruled" (requirements); D134's measured row is kept as evidence and for unnamed classes, with a place (`yields`). Both account quotes match D227.
- W11 FIXED. "`--tune=2` is today's compile, whole, for every covered class, also where stepped is not slower and where today's form is a hybrid; this is the manager's reading of the owner". Code: `\p{L}+(?=ab)` and `\w+ --ucp` at --tune=2 keep today's route (560,175 -> 566,818; 614,200 -> 614,204). Residue: the D103 row, RULING-5.
- W23 PARTLY. The scope is limited as asked, and `\p{L}{2,30}@` is set apart; but the new wording leaves out two groups and states a wrong cost: RULING-2, RULING-3.
- W24 PARTLY. The owner's words (verbatim, D206 add. 3), D130's parity and the missing `\w` timing are in. "The slowdown" has no figure, the condition is absent, and the order of answer and timing is unclear: RULING-4.
- W25 FIXED. Goals: "For other large classes the exception waits on `which-classes`"; D186 row: "D227's for `\p{L}` and waits on `which-classes` for the rest".

## Findings

VERDICT: the note is READY WITH LISTED TEXT FIXES; its shape stands. The two questions are NOT ready to put as worded; replacement texts are below (RULING-3, RULING-4). No REWORK.

### RULING-1 CONFIRMED. "Your ruling covers it" is said of `\p{L}{2,30}@`, whose loss on text without `@` is the kind ruled NOT covered; the design may leave that loss in
Severity: speed / design. Effort: S. Blast: the condition table, S13, design item 7, `hybrid-prefilter`. TEXT FIX.
- R-2 keeps `landmark-walk` in the condition because "0.1 against 16 instructions a byte is the same kind of loss". The note's own G-3 gives that same figure for `\p{L}{2,30}@` and `\p{L}+@`, where the required-byte check answers, not `landmark-walk`.
- Re-run (instructions a call, no `@` in the text, 10,000 / 40,000 bytes): today 1,054 / 3,870 on all four texts; stepped 160,048 / 640,048 on English words, 812,548 / 3,250,048 on Cyrillic. About 150 to 840 times. (R/ruling/q.c, q_f.c, drv.c.)
- The condition table has no line for this check, and item 7 leaves open "whether the required-byte check ... runs before the walk". A design answering "no" would ship on D227's own example a loss the rulings exclude.
- Not a shape change: the check exists (S13: suppressed as "dominated"), and keeping it in front removes the case.
- Fix, a row for the condition table: "| the required-byte check in front (`\p{L}{2,30}@`, `\p{L}+@`) | a text without the byte is rejected at about 0.1 instructions a byte; stepped reads it at 16 or more | the required byte is known; the stepped form keeps the check in front, else the row yields |". Item 7 begins: "The required-byte check stays in front of the walk wherever today emits it (the condition). Open: how, and whether a skip to the first possible start is added." S13's last words: "its front is REQUIRED where today has one".

### RULING-2 CONFIRMED. `hybrid-prefilter` leaves out two groups that its answer decides
Severity: design. Effort: XS. TEXT FIX.
- Patterns the form CAN take but the condition keeps: `\p{L}{2,30}$` is a VM behind a byte DFA (509,631 bytes, `rev-end`; stepped builds, 40,563). It is neither "patterns the stepped form cannot take" nor covered by the ruling. The question's rule "cannot take = asked, can take = covered" is no longer true under the condition.
- P-2's event is "the owner's answer to `hybrid-prefilter`", and its "Where" includes "the attempt machine's build in compile.c for `^`". `^\p{L}+` (369,732 bytes) has no VM and no pre-filter, and the question never mentions it. A yes would start work he was not asked about.
- Fix: the question names the yielding pattern (RULING-3's text). P-2's event becomes "for the pre-filter, the owner's answer to `hybrid-prefilter`; for `^`, S14 landing or [UCP-LOOKBUDGET] opening".

### RULING-3 CONFIRMED. `hybrid-prefilter` states the cost of a yes wrongly, and its example argues against its leaning
Severity: speed / doc. Effort: S. TEXT FIX (replacement below).
- Claimed: "a yes means these patterns lose the skip or need a stepped pre-filter, a larger build". No figure for either answer beyond today's size.
- Observed with the shipped `-fno-prefilter`: `\p{L}+(?=ab)` is 40,777 bytes against 560,175, and uses FEWER instructions on every worded text tried: English 2,435,649 against 3,080,647; Cyrillic 2,168,087 against 2,899,612; Chinese 1,589,822 against 2,152,486 (10,000 bytes, no match); equal without letters. The DFA skips nothing here: every letter is a possible start.
- The other side exists: `(\p{Lu}\p{L}+)(?=ab)`, 692,780 against 44,558 bytes: 336,105 against 1,344,091 instructions on lower-case Cyrillic (4 times MORE without), but 2,373,862 against 1,711,341 on capitalised English (20,000 bytes).
- For some of these patterns today already has no such DFA: `(\p{L}+)x` loses it to the size cap, and the compiler's own message says "measured up to ~4x slower where matches are sparse" (docs/dev/lanes/pfdrop_report.md).
- These are instruction counts on made-up texts, not times. They refute the stated cost; they do not settle the answer.
- Replacement:
  "**`hybrid-prefilter`.** Some patterns with `\p{L}` keep running on the backtracking VM, because the stepped form lacks something they need or would lose what is fast today. Many have a byte DFA in front that skips to likely starts, and that DFA is the large table again. Should it, too, exist only at the fastest setting? EXAMPLES (run): `\p{L}+(?=ab)` is 560 KB of C with it and 41 KB without. Without it the search used about a quarter fewer instructions on English, Russian and Chinese words, because every letter is a possible start and nothing is skipped. `(\p{Lu}\p{L}+)(?=ab)` is 693 KB and 45 KB; without it, 4 times more instructions on lower-case Russian, a quarter fewer on capitalised English. `\p{L}{2,30}$` (510 KB) is in this group too: it is fast today because it reads from the end. A YES COSTS speed where likely starts are rare, up to about 4 times in what we measured. A NO COSTS the large file and its compile time at every setting. LEANING: no for now; decide after these patterns are timed. This does not touch `\p{L}{2,30}@`, which your ruling already moves to the stepped form."
- The leaning is the manager's: with these figures "no for now" needs the timing as its reason, not "a larger build".

### RULING-4 CONFIRMED. `which-classes` is not consistent with the condition, and a yes has no price
Severity: design / doc. Effort: S. TEXT FIX (replacement below).
- It says "the stepped form by default, even where it matches slower", with no exception. The row now yields for four kinds of pattern, so `\w+$` keeps its byte DFA (`rev-end`, 975,637 bytes, run) after a yes. The owner would believe otherwise.
- The narrowing also applies to `\p{L}` itself (`\p{L}+$`), is the manager's (r325), and reached the owner nowhere in this note. The note's own D212 line says "a narrowing made because of a loss is discussed with him first". This does not re-argue the ruling: he must be TOLD, and this question is the place.
- "WHAT A YES ACCEPTS: the slowdown" gives no number, though D227's account has two: 1.2 to 1.65 times slower than the byte DFA, 1.35 to 2.8 than the VM with its pre-check.
- A no's cost is only half said ("the same problem"); that the fastest setting keeps today's form is not said.
- "LEANING: yes, after a timing with `\w`": unclear whether he answers now or waits. r325 makes the `\w` run depend on his answer, so the question must ask now.
- Figures hold: `\w+` 614,200 and 37,145 with the harness's main; same program as `\p{Xwd}+` (only pattern text and option stamps differ). `\p{Lu}+`, his first example, has no figure: 204,439 and 30,728.
- Replacement:
  "**`which-classes`.** You ruled for `\p{L}`: the stepped form by default, even where it matches slower, and the byte DFA only at the fastest setting. Should the same hold for every class with a large non-ASCII part, such as `\p{Lu}`, or `\w` with Unicode rules on? TODAY (run): `\w+` is 613 KB of C as a byte DFA and 36 KB stepped; `\p{Lu}+` 204 KB and 30 KB. A YES COSTS speed: the hand-made trial for your ruling was 1.2 to 1.65 times slower than the byte DFA and up to 2.8 times slower than the VM with its pre-check; `\w` itself is not timed yet. A NO COSTS the large files and slow compiles for `\w` at every setting. You said of a related limit: \"perhaps we need one for \w and similar large classes\". ONE THING TO KNOW, for `\p{L}` too: I read your ruling as accepting a slower walk, not reading a whole text that today is hardly read. So a pattern such as `\p{L}+$`, which today reads only from the end, keeps today's form. Say so if you meant otherwise. LEANING: yes now; `\w` is then timed before the build, and an extreme loss comes back to you."

### RULING-5 CONFIRMED. Two sentences still give D227 what a manager's reading holds
Severity: doc. Effort: XS. TEXT FIX.
- D103 row: "the `max-speed` behaviour is D227's". D227 rules the byte DFA at `--tune=2`, "Where it is slower". Today's compile whole, hybrids included, is the manager's reading (W11). Fix: "the byte DFA at `max-speed` is D227's; keeping the whole of today's compile there is the manager's reading of it (r325)".
- Requirements quote: "Where it is slower, the byte DFA is kept for `--tune=2`" stops before "(`max-speed`) only". "Only" is the ruling's point. Fix: quote through "only".

### RULING-6 CONFIRMED (minor). Answer 4 can be read as undoing D227
Severity: doc. Effort: XS. TEXT FIX.
- "The condition on the preferred row (ruled, r325)" does not say by whom, and it says D227's own examples may keep today's form. Fix: "(the manager's ruling, r325; the owner has not been asked, see `which-classes`)".

## PROBED-AND-HELD

- Quotes: the owner's words in D227, D206 add. 3 and [DFA-TABLE-DIAL] (both sentences and the last clause) match word for word. D227's account and "No loss figure..." match and are not presented as his. D134 add. 1's trigger and its second clause, and D129 item 4's set-test words, match.
- Sentences on D227's scope that are right: goals; the requirements' three-way split of words, ruling and reading; D186, D195 and D212 add. 1 rows; T4 table "D227 ruled a position"; design items 3, 4 and 8; [DFA-TABLE-DIAL] "answered in part".
- decisions.md at T: neither question is answered by a D-row (D130, D134, D195, D206, D212 and their addenda read; both slugs grepped, 0 hits). owner.md: not checkable, denied.
- The questions' figures, less about 800 bytes of harness: 613,395, 36,338 and 559,369 all hold; the stepped form does refuse the lookahead.
- "Tonight's timing has no `\w` under Unicode rules": true (9 patterns in wclass_timing.py, none).
- 22 compiles of 60 used. No timing was run.

## End

CRITIC COMPLETE
<!-- started: COMMON, D227, D134, widearch2_rulings, r325 rulings, the note whole, D206 add. 3, D130 add. 1 read -->

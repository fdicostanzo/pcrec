# Critic premise, round r412 (tagdesign)

## Findings

Runs: `R/premise/survey.py` (`big.txt` = the 28; `sec4.out`, `s3.out` = the page's examples), `R/premise/pc2.py` (libpcre2 10.46), `R/premise/here.sh`, `R/premise/triecmp.out`. Code lines are T/src.

### PREMISE-1  CONFIRMED (answers and today's code run; the finish itself by construction) | severity: answer | effort: small (decline) or medium (walk on) | blast: every moving group beside a lookahead of more than one character
Section 1: "It cannot fail: the thread that won the search is in its list at E", with section 8's "the finish stops at E".
The winner is in the list, but the finish cannot tell WHICH entry it is. pcrec's DFA hosts lookaheads of more than one character: an accept behind one is TENTATIVE in the state at E (`src/ir/dfa.c`, N_CHK and `acc_admit`) and is decided by bytes after E.
| pattern | subject | libpcre2 | |
|---|---|---|---|
| `(?:(a+)(?=bc)\|(a+))` | `aabc` | 0..2, g1 = 0..2, g2 unset | same S, same E, same bytes up to E, same next byte `b` |
| the same | `aabd` | 0..2, g1 unset, g2 = 0..2 | |
Also `(?:(a)(?=bc)|(\w))` on `abc` / `abd`. The match-here machine walks on past E: `--no-captures` gives RX_ENGINE "dfa", match-here 6 states. `--engine=dfa` refuses for the groups ALONE, so T2's rule accepts exactly these.
Not seen by the study: the model answers "Unsupported lookaround body wider than one character". Of the 17 patterns outside its parser only two are of that kind, both `^(?!)`.
Say instead: the finish stops at E only where no lookahead is pending; else either it walks on (to the length of the lookahead) keeping the register values each tentative end had, or MOVING declines beside an upcoming-side checker. Section 4 has no row for it.

### PREMISE-2  CONFIRMED (same standing) | answer | small | lookbehinds of more than one character, `\G`
Section 1: "entered with the context of the byte before S".
Today's match-here is not entered that way: with a longer lookbehind it runs a priming walk and picks the start by (priming row, previous byte): `rx_prime_fwd` and `rx_anchored_primed_seed_state[]`, emitted for `(?:(?<=fo)a+b|a+c)`; `Dfa.seedcol`, dfa.c:4423 ff. `\G` has a start family of its own (`s1g`), chosen by whether S is where the search began.
| pattern | search | libpcre2 |
|---|---|---|
| `(?:(?<=fo)(a+)\|(a+))` | `foaa` from 2 / `xoaa` from 2 | g1 = 2..4 / g2 = 2..4; the byte before S is `o` in both |
| `(?:\G(a)\|(a))` | `ba` from 0 / from 1 | g2 = 1..2 / g1 = 1..2; same S, same bytes |
A trap in the first: without groups the two branches are one, and the emitted match-here has NO priming read (`anchored_state = 0`). With marks the start must be primed, so match-here's emitted entry cannot be reused as it stands.
Say instead: "entered in the start state the match-here machine picks for S: previous byte, priming row, and whether S is the search start". The finish therefore needs `search_from` as an input.

### PREMISE-3  CONFIRMED | design | medium | 21 of the 28 patterns and the page's opening example
Section 1: "Match-here (`Job.adfa`) and the finish have the same threads. Build once with origins"; section 5: "one site, sharing match-here's construction"; section 2: "a pattern is over the state limit exactly when its match-here machine is" (4,096).
A pattern searched by the `attempt` scan has no match-here machine: `build_anchored_dfa` is called only on the unanchored branch (compile.c, `PCREC_ENG_UNANCH` arm). `PCREC_DFA_BUILD_TRACE=1` with `--no-captures`: 21 of the 28 build one machine, `attempt` (`uri-rfc3986` also `retry`), with RX_DFA_SCAN "attempt" and RX_DFA_MATCH "search-filter"; only 7 build `match-here` (kv, nested-ab, kv-quoted, email-loops, py-trace, userpass, dots-any-8). `^(.*),(.*),(.*)$`, the owner's page's first line, is one of those without.
Say instead: the finish has TWO hosts, the `attempt` machine (`Job.dfa`, limit 10,000 = PCREC_MAX_DFA_STATES_GOTO) and the match-here machine (4,096). Both are rooted at the pattern's start, so the idea survives; the limit sentence, the build-site row and "one construction, two machines" do not.

### PREMISE-4  CONFIRMED | speed, OWNER'S PAGE | medium | question 3, risk (3), section 3
Lines 32-33: "'Does it match HERE' gains less: 2 of 27 cost about 5 % more"; question 3: "the price is about 5 % on a few".
For the same 21 patterns the DFA's match-here is `search-filter`: `rx__match` calls the SEARCH and then compares the start. When the text does not match at the position, it searches the rest of the text; the VM tries one position. `(?m)^(.*),(.*)$` at position 0, first match at the end of the text, instructions a call (1,000 calls minus 0 calls, `R/premise/here.sh`):
| text | today | `--no-captures` DFA |
|---|---|---|
| 400 bytes | 3,444 | 3,991 |
| 4,000 | 3,444 | 38,621 |
| 40,000 | 3,444 | 384,926 |
So the cost of a miss grows with the text, 112 times today's at 40 KB. The study's MODE=here measured lines that match, each its own subject, so it could not show this.
Say instead: match-here may move only where the DFA has a real match-here entry. The 21 need one first (enter the `attempt` machine once, no search); without it, question 3 must be withdrawn. Section 6 needs a regime "match-here that misses, long text".

### PREMISE-5  CONFIRMED by reading and by the fact's listing | design | small | the verdict row, T2's gate
Section 5: "`MOVING` ...: every tracked group's reason is `unset-path`, `repeated` or `width`; any other reason is LIVE".
(a) The fact records only the FIRST reason met (`go_rows[]`, groups.c). `--emit-facts`: `(a+)\1` g1 = `width`, though it is read by a reference; `(?:(?=(a))a|b)` g1 = `unset-path`, though it is in a lookaround; `(?:(a)|b)\K(c+)` g1 = `unset-path`. All three classes would read MOVING where section 4 says VM. No wrong answer today, only because ANOTHER row excludes the DFA (`\1`, a lookaround with a group and `\K` are VM-only). The page must name that as the guard (`others`), not the reason.
(b) That guard does not hold for the two cases the page says "stay refused". `&` and the character-stepped DFA exclude the VM and admit the DFA. `\w+&~(a+)b` is refused today only because `sr_captures` tests `caps != CAPV_LIVE` (select_engine.c:735); `\b(a+)|(\w)\b` with `--ucp -e utf8` only because the captures row removes the DFA and `island_refuse` reads the mask, LIVE choosing the text (:614). A verdict MOVING passes the first test, and if it is added beside FIXED in the full move (:1834, which fires with no flag where no VM can run the pattern) both compile BY DEFAULT in T2, against "no mover without the flag"; groups in a filter have no marks.
Every reader, for the row to list: select_engine.c:614, 735, 1710, 1834, 1882; compile.c:2950-2952; emit_dfa.c:2258, 2264. Only :1882 and :614 are message texts.
Say instead: two conditions more, "no `&` in the program" and "not the island route", and the list of readers.

### PREMISE-6  CONFIRMED | size, OWNER'S PAGE | doc now, size later | state counts
Lines 34-37: "never has more states, before merging, than the machine pcrec already builds without groups"; "the largest of the 28 takes 186 states"; section 1: "186 against 31 (nginx)".
The counts are the MODEL's, before and after. pcrec's own machines without groups (build trace, raw / after merging):
| pattern | page, without groups | pcrec, without groups |
|---|---|---|
| nginx | 195 raw (one start context), 31 merged | 501 / 447 |
| uri | 9 raw, 4 merged | 18 / 4 |
| loops-3 | 5 raw | 22 / 9 |
| comma-12 | 13 raw | 15 / 15 |
pcrec's states carry a list per view and view states of their own, which the model does not have. The first half of the sentence is sound in pcrec too (origins stay out of the identity). But a finish built on pcrec's machine starts for nginx from 447 merged states, not 186, so its emitted size (the page's 108 to 159 KB) is not known. Section 11 item 2 admits that the equality is the model's; the owner's page does not.
Say instead: "in the study's model"; and T1's listing must report pcrec's counts for the 28 before `groups-growth` gets a number.

### PREMISE-7  CONFIRMED | design | small | step 3
Section 5: "the split's rule: FIXED, or MOVING with a finish built"; section 2: "past any limit ... by the decline that U4d-iii built".
The split has conditions the page leaves out (`fixcap_design.md` 4.1; compile.c:4440, 4752): a prefilter is built, in the pattern's own language, and the size term does not apply (no live counter loop). A pattern that can match empty has no prefilter: `uri-rfc3986`, one of the 28, reads RX_VM_PREFILTER "none", and under the lever even the fixed `(a*)` keeps RX_VM_SEARCH "vm". So by default step 3 cannot serve it, whatever the timing says, while its gain is in the page's table of 28.
The decline itself HOLDS: `decline-split` takes any late refusal of a split attempt (rung 1, `FIT_L_ALL & ~FIT_L_BROKEN`), and the finish's size is comparable after emission, where the size term's test already sits. "With a finish built" cannot be part of the RULE, though: `fit.search` is written before any machine exists. It is a decline.
Say instead: 27 of the 28 by default; name the two conditions; the finish's failure and `groups-growth` are declines.

### PREMISE-8  CONFIRMED by reading | design | medium | T1
Section 1: "Build once with origins; minimize once ignoring them (`adfa`, as today) and once with them"; section 7, T1: "origins beside the steps".
Three things in the code prevent this as written: `pcrec_minimize_dfa` rewrites the machine IN PLACE and drops the thread lists (minimize.c, `ns[c].up[u].list = NULL`), so the raw machine must be copied first; `pcrec_build_min_dfa` builds and minimizes in one call and its memo keeps only the minimized machine, so a retry attempt that hits the memo gets no origins (dfamemo.c); and the search and match-here are built over ONE NFA (`cx->job->nfa`, compile.c:798-860), so mark nodes and the trie's decline put there would be in the search too, against "No mark is in the search".
Say instead: a second NFA with marks, its own build-site row, outside the memo or with origins in its value; `adfa` stays today's build. Then it is "one construction, run twice", and the subset budget is charged twice.

### PREMISE-9  CONFIRMED by reading | design | small | the switch
Section 7: "The switch-off is `-fno-vm-free-search`, which already means 'no search without the VM' ... No new flag bit"; section 6: "the group is switched on".
The bit exists and denies the split (tuning.md 2.63), so "no new bit" can hold. But the axis is one default (`PCREC_AXIS_DEFAULT_OFF`, axes.def:242) and one lever, shared with the FIXED split, which is itself still off and waits for its own timing. Flipping it switches on FIXED as well, and it cannot say "this group of patterns yes, that one no", which is what section 6 decides. The spec's text covers neither question 3 (it says the VM runs the match-here entries) nor `--engine=dfa` ("this axis does nothing there"), while section 4 lists the flag as a reason to stay on the VM without that exception.
Say instead: T3 adds rows (fixed; moving that can back up; moving that cannot) under the one deny; T4 turns on rows.

### PREMISE-10  CONFIRMED | doc | trivial | section 4
"What stays on the VM": a condition on a group and verbs do not stay on the VM, they do not compile: `(?:(a)|b)(?(1)c|d)` -> "module 'conditionals' is enabled but (?(...) is not implemented yet"; `(a+)(*SKIP)b` -> "outside pcrec's scope". The fact has no reason for verbs either (groups.c's header says so), against "the fact's own reasons".

### PREMISE-11  CONFIRMED by reading | doc/design | small | the notempty retry
Section 7 has it both ways: T2 says "the notempty retry gets its own start", the OPEN item asks whether it needs a finish of its own.
What the code has: a separate machine, `Job.nedfa` (`build_notempty_dfa`, site `retry`), over the same NFA and root. Only its START closures differ (unpruned, never accepting; dfa.c, `Mach ne`); every later state is made by the ordinary rule. So a second start family is enough for the construction, but it reaches states match-here does not have: `(a*)(b*)` has 2 match-here states and 3 retry states. "Never more states than match-here" fails for that start. In a split (T3) the question does not arise: the VM runs the retry.
Also for T2: `PcrecSuccess`, the one success writer's record, carries the start and end expressions but neither the subject nor its length, which a finish needs at all four call sites.

## PROBED-AND-HELD

- Refusal today: all 28, and the page's small examples give "this pattern requires captures ..." under `--engine=dfa`, for the groups alone; `(\d{4})-(\w+)`, `(a*)`, `(\w+)$`, `\G(a+)` (fixed groups) compile. As the page says.
- Section 4, run: `(a+)\1`, `(a(?1)?b)`, `(?>a|ab)(c+)`, `(a+)\Kb`, `(a+)(?C1)b`, groups in lookarounds (5 forms) are VM-only by another row. `(?>a+)(b+)` and `(a++)(b+)` lose their cut and are DFA under `--no-captures`, as "the rewrites do not remove" implies. `(a+)(?1)b` is spliced.
- `((a)|ab){0,4000}c`: 8,002 raw states, match-here declined. `(.*)x(.{14})`: ">32000 states" without groups; today the VM with a count-collapsed prefilter. Both as section 2 says.
- State identity: `view_same` / `intern` compare lists per view, accepts, payload, view states (dfa.c:3219, 3242). Origins kept outside cannot add states.
- "The closure walk knows both when it appends a thread": the append is one place (`clo_emit` / the N_CLASS arm); the crossed marks must travel in the deferred branch (`Cont`) as `ctx` and `pid` do. Buildable. First arrival keeps the state, so the winner's marks are the first's.
- The trie's decline does not change raw state counts: compiler built with `-DPCREC_NO_TRIE` against T, 257 alternation patterns (up to 6 words of 4 letters, in loops): match-here raw count equal in 257.
- Search forms that move an edge (`cover`, `landmark-walk`, `rev-end`, `attempt`): the split stops with an internal error on a scan that accepts more than the pattern (`SCAN_ASK_SPLIT_SEARCH`), so by that contract [S,E] is the exact match. Read, not swept over the forms.
- None of the 28 has a counter loop (RX_VM_RUNGS bit 0x10), so the size term drops none of them.

## Patterns for the suite

| pattern | subject, from | right answer (libpcre2 10.46) | why |
|---|---|---|---|
| `(?:(a+)(?=bc)\|(a+))` | `aabc`, 0 / `aabd`, 0 | 0..2 g1 0..2 / 0..2 g2 0..2 | PREMISE-1 |
| `(?:(a)(?=bc)\|(\w))` | `abc`, 0 / `abd`, 0 | 0..1 g1 0..1 / 0..1 g2 0..1 | PREMISE-1 |
| `(?:(?<=fo)(a+)\|(a+))` | `foaa`, 2 / `xoaa`, 2 | 2..4 g1 / 2..4 g2 | PREMISE-2 |
| `(?:\G(a)\|(a))` | `ba`, 0 / `ba`, 1 | 1..2 g2 / 1..2 g1 | PREMISE-2 |
| `(?:(?=(a))a\|b)` | `a`, 0 / `b`, 0 | 0..1 g1 0..1 / 0..1 g1 unset | PREMISE-5: reason reads `unset-path` |
| `\w+&~(a+)b` (bool-ops) | - | refused today; must stay refused | PREMISE-5 |
| `\b(a+)\|(\w)\b` (`--ucp -e utf8`) | - | refused today; must stay refused | PREMISE-5 |
| `(?m)^(.*),(.*)$` | long text, match-here at 0 misses | -1, work must not grow with the text | PREMISE-4 |

## End

CRITIC COMPLETE

# Critic steps, round r412 (tagdesign)

## Findings

(first notes, 00:10; the numbered findings follow) Under T3's lever an artifact is a SPLIT: `pcrec-harness --harness=vm-free-search '(a)b'` gives RX_ENGINE "vm", RX_VM_SEARCH "dfa", RX_VM_PROGRAM_BYTES 642: match-here is still the VM.

Paths below: T = borrow.19a46086. Runs: `steps/p*.txt` (inputs), `steps/all.log`, `steps/ne/` (the retry driver), `steps/look.py`, `steps/pc.py`.

**Verdict per step.** T1: READY WITH TEXT FIXES (STEPS-4, -9). T2: NOT READY (STEPS-3, -4, -5). T3: NOT READY (STEPS-1, -2, -7). T4: NOT READY (STEPS-1, -2, -6).

### STEPS-1: the night cannot judge "match HERE", and T3 as written never removes the VM
CONFIRMED (compiled, and code and spec read). Severity: design. Effort: a second route in T3 (or drop question 3 from this page). Blast radius: T3, T4, questions 3 and 4, the owner page's sizes.
Attacks: section 6 "Match-here is judged by the same rows apart"; T3 "the split's rule takes MOVING behind the lever that exists"; section 1 "**Deleted:** for a moved pattern its VM program (with match-here moved too)"; owner's page "The backtracking engine is then not needed for such patterns".
- The lever builds a SPLIT. `pcrec-harness --harness=vm-free-search --pattern '(a)b'`: `RX_ENGINE "vm"`, `RX_VM_SEARCH "dfa"`, `RX_VM_PROGRAM_BYTES 642`. The match-here entries stay the VM's.
- tuning.md 2.63¶1 and ¶5 publish this: "the VM's program runs for the match-here entries alone", "the match-here entries are unchanged". match_api.md 6.3.5¶9 says the same of `"dfa"`.
- So in section 6's arms (lever off, on, off) the match-here text is the SAME VM program in all three. The regime would read about 1.00 and "pass" while testing nothing. Question 3's yes has no step that builds it: T2 builds the whole-DFA form only under `--engine=dfa`; T3 and T4 build the split.
- The page's sizes are of a form T3 does not emit. `instr.py` compiles "code" as `--no-captures` + finish, with no VM program. A split carries search + finish + the match-here program. "24 of 28 are smaller than today (middle: 0.62)" is not measured for it.
Should say: which step builds the default whole-DFA artifact (`RX_ENGINE "dfa"`, no VM), by which rule and lever; the match-here arm of the night is that artifact; sizes stated for both forms; a yes to question 3 changes the published meaning of `-fno-vm-free-search` (spec hunk).

### STEPS-2: T3 is "switched off" only until U4d-iv lands, and the page never names U4d-iv as a gate
CONFIRMED (code read). Severity: design, breaks G2. Effort: small (a row or lever of its own). Blast radius: T3, T4.
Attacks: owner's page "3: the default can use them, switched off"; T3 "behind the lever that exists"; section 7 "No new flag bit"; G2.
- `vm_free_search_on` (T/src/opt/select_engine.c:1692) is one switch: deny bit, else the axis default, else the lever. `split_open` (:1707) reads it for every pattern it admits.
- U4d-iv turns that axis default ON for groups at fixed places. It is next in line (plan row [ENG-TDFA]: it waits for D241's repair 1, D240's function and one night), so it can land before T3. T3's one-word edit then switches MOVING on for everybody on the day it lands, untimed.
- In the other order, T4 cannot flip the default for MOVING without flipping FIXED too, which U4d-iv's own night (fixcap_design.md section 6) judges.
- Section 6's TODAY arm ("the lever off") has the same fault: after U4d-iv, lever off is no longer "off".
- D208 addendum 9 sets the order "the search choice studied and mended for every pattern ...; only then the question of switching on". Section 3 mentions that question in passing ("the search-choice question U4d-iv already has"); no step waits for it. A moved pattern gets the same `--no-captures` search, so the same loss (1.037 on `dots-any-8`).
Should say: MOVING has its own on/off row (value and test lever) under the same public deny; T4 comes after U4d-iv; the night's arms are named by that row.

### STEPS-3: the new verdict `MOVING` falls through five readers the page does not list
CONFIRMED by code read; the failures are predicted, as nothing is built. Severity: design (internal errors, and a possible mover without the flag). Effort: small, once listed. Blast radius: T2.
Attacks: section 5's table (four rows) as the change list; T2 "no mover without the flag"; section 4 "`&` with a group in it, and the character-stepped DFA, stay refused in these steps".
| reader (T/src) | today | with MOVING and section 5's four rows only |
|---|---|---|
| select_engine.c:1834, the full move | FIXED and (`--engine=dfa` or no VM possible) | not listed, though it IS T2. Written as "FIXED or MOVING" it also fires on `!(others & ENGM_VM)`, i.e. `&` and the UCP boundary, WITHOUT the flag: `(?:(a)\|b)+&~foo`, refused today, would compile by default |
| :735 `sr_captures` | refuses beside `&` only when the verdict is LIVE | returns NULL for MOVING, so the clean refusal ("captures need the VM engine, which cannot run '&'; pass --no-captures") becomes "internal error: no engine can compile this pattern" |
| :614 `island_refuse` | the `--no-captures` advice only when LIVE | the wrong text: "needs the VM engine" |
| :1882, the `--engine=dfa` refusal | the captures text only when LIVE | past a limit, or for an unsupported shape: the generic text |
| compile.c:2949 `ir_refusals[]` | five causes, else internal error | `--engine=dfa --emit-ir` on a moved pattern: "internal error: --emit-ir met a DFA artifact with captures verdict" |
Also unlisted: `PcrecSuccess` carries spans, start and end but no subject, length or search start, all of which a finish needs. Spec sites beyond T2's three: cli.md 1.13¶1 ("a group that a match can set at no fixed place is refused") and 2.10¶1, tuning.md 2.63¶1 to ¶6, pattern_language.md 7.13 (captures beside `&`), limits.md 8.4.
Should say: the reader table, one line each, with MOVING's answer; and the full-move row's condition for MOVING is `--engine=dfa` ALONE.

### STEPS-4: the finish has no rule for lookaheads longer than one character, and "It cannot fail" is not shown for them
CONFIRMED that they are in scope and unmodelled; the wrong answer is SUSPECTED (hand-worked). Severity: answer, if built as written. Effort: one admission row, or design plus model work. Blast radius: T1's machine, T2's population.
Attacks: section 1 "It cannot fail: the thread that won the search is in its list at E", "The finish then walks S to E", "entered with the context of the byte before S"; section 4's table (no row for these); section 4 "17 of the 375 study patterns are outside the model's parser (`\G`, `\p`, possessive loops and the like)".
- `(?:(a)(?=bc)|(a))`: `--engine=dfa --no-captures` gives a DFA artifact; its captures are its only reason for the VM; both groups are `unset-path`; so section 5 makes it MOVING.
- libpcre2 on `abd`: match 0..1, group 1 unset, group 2 = 0..1. On `abc`: group 1 = 0..1. At E = 1 both threads stand in the list, and the byte that decides is at E + 1. A finish that stops at E, with one class of look past it, has nothing to choose by. The search resolves this with the checkers' obligations (tentative accepts, `adist`); the page never mentions them.
- The model answers `SKIP Unsupported lookaround body wider than one character` for this, `(a*)(?=bc)(.*)d`, `(?:(a)(?!bc)|(a))` and `(?<=ab)(c)*(.*)d`. The one-character forms `(?=b)` and `(?<=b)` pass (3,000 subjects each, 0 wrong). `\G(\w+),(.*)` is also a DFA today without captures and also skipped: a finish needs the search start for it.
- "The context of the byte before S" is too little for a multi-byte lookbehind, whose machine is primed over several bytes.
Should say: T2 declines a machine that has obligations, tentative accepts, priming beyond one byte or `\G` (rows in section 4, "not modelled yet"), or the finish reads on until the obligations settle, with the model extended first.

### STEPS-5: the "open" notempty question has an answer: the retry needs its own start, and as written T2 drops one of the owner's 28
CONFIRMED (run). Severity: answer, if skipped; scope. Effort: small (a second start state). Blast radius: T2 (T3's split keeps the VM's retry).
Attacks: section 7 "OPEN ... whether the notempty retry's start needs a finish of its own ... T2 declines a pattern that can match empty if it does"; T2's row, "the notempty retry gets its own start" (the two sentences disagree).
- Run: the page's own verify driver with PCRE2's real empty-match retry (`NOTEMPTY_ATSTART|ANCHORED`; the committed driver steps one byte instead). 3,000 subjects a pattern. Wrong on every retried match, both forms: `(|a)` 3,520 of 3,520, `(|a)(b)?`, `(a??)(b*)` and `(a*?)(b*)` the same, `(?:|(a)(b))` 858 of 858. On `a`, libpcre2's retry gives group 1 = 0..1.
- Cause: the ordinary start closure is cut at its accept, so the threads the retry follows are not in the list. Patterns whose empty way is last (`(a)*`, `(a*)(b*)`) had no successful retry in the run and pass.
- By the page's own rule ("declines ... if it does") every pattern that reports an empty match is refused in T2. That is `uri-rfc3986` of the 28 and 42 of the 301 study rows that have a moving group and are not class `allfixed` (counted by `rx__retry` in the `--no-captures` artifact).
Should say: not open. The finish has a second start, closed as `nedfa`'s root is, into the same states; T2 includes it; the four patterns above are its witnesses.

### STEPS-6: the rule for switching on is keyed to a fact the compiler learns only after it has emitted the program
CONFIRMED (code read). Severity: design. Effort: medium. Blast radius: T4, question 2 and its leaning.
Attacks: section 6 "today's VM program can back up or not (its `VM_FRAMELESS` stamp: 0 or 1), times four or more moving groups or fewer"; row 4 "the group is switched on"; question 2 "Leaning: where it can back up".
- `job->vm_frameless = !v->has_push` is written at the end of the VM emitter (emit_vm.c:12141). Its own comment: "it is not a decision the compiler MADE before emitting ... it is what the emitted program turned out to CONTAIN, discovered by emitting".
- `split_open` is decided in selection, before any machine is built. So the owner is asked to choose a scope that has no home at the point of choice, and T4 ("the switch") names no row for it.
Should say: which fact on the tree stands for "can back up", checked against the stamp over the 282 + 28; or an emit-and-retry, with its compile cost. T4 then adds a declared row (that fact x number of moving groups), not a default flip.

### STEPS-7: `groups-growth` compares the finish with a program that a split keeps
CONFIRMED (follows from STEPS-1). Severity: design, small. Effort: text. Blast radius: T3, question 4.
Attacks: section 2 "Step 3 adds one row that compares the finish with the VM program it replaces". On a split nothing is replaced: the match-here program stays. Question 4 asks about the whole matcher ("up to half as large again"), which is another quantity. The VM program's size is also known only after emission.
Should say: the row compares whole-artifact bytes with today's artifact, and where today's size comes from (a second emission, or the size ladder's retry).

### STEPS-8: two of section 10's three promises are asserted, and the third contradicts section 1
CONFIRMED (text against text). Severity: design/doc. Effort: text. Blast radius: G4, the predicate track.
- "Longer lookaheads: a tentative end is a mark; its position comes from a register". A tentative end decides WHERE E is, so its register must live in the SEARCH. Section 1: "No mark is in the search, forward or backward", and the finish starts from a known E. This design does not give U6 its register; checkers.md Part 4 also needs the first-path rule and the shadow set there.
- "exactly the tested fact ("set or not") joins the identity". The predicate block is "a label's TEXT tested against a set" (building_blocks.md, `label-test`: "the entry `h: S`"), and checkers.md 7.5 builds it as a checker started at the label's open whose verdict is carried. Set-or-not covers only the "was it set" test; a test of text needs the checker state in the identity, and a comparison of positions is not finite.
- "one more kind of write, `unset`, which the model already has": the model writes unset into registers, but no population has a re-entry that must reset. PCRE has no such rule, so libpcre2 cannot check it.
Should say: this design gives labels their values after a match and the origin/register machinery; label tests and U6 still need their own members or a marked search.

### STEPS-9: what the page drops from the accepted note without saying so
CONFIRMED (grep of the subject: no hit for the memo, the entry rows, the lowering record or compound parts). Severity: maintenance. Effort: a table. Blast radius: T1, T2.
Section 9 reads as the full list of departures ("where that note is out of date"). Not mentioned:
| tdfa_arch.md | still true at T? |
|---|---|
| site 5: `NfaLower` gets a `tags` member and the DFA memo key must cover it | yes; the key reads named `lower` fields (dfamemo.c:160) and the memo deep-copies per-state arrays by hand, so origins and operations need an arm there |
| site 6: about 29 tests on NFA node kinds (kset.c, known.c, lmwalk.c among them) each decide the new kind | yes |
| site 12: "a self-loop is a stay" readers and the scan-edge pass, on a machine with writes | yes; section 1 has a loop rule, no word on the scan-edge pass |
| site 17 / RF-8: a new Job machine joins four hand lists (prime pool, prime roles, frees, start-table bits) | yes (`dfa_prime_of`, `prime_pool_emit` are there); "one construction, two machines" adds a machine |
| site 25: a compound part that writes groups | yes; `(?:^\|,)(\w+)$` under `--engine=dfa` is a witness shape |
| site 26 / RF-6: the lowering choice as rows | yes, still the ternary (`exact_lo`, compile.c:4450) |
| site 33 / RF-7: `_match_caps` as an entry row; the finish is a new callee of `_search`, `_match_caps` and `__retry` | yes |
| fixcap_design.md section 8: a stamp for a DFA artifact's route (D46) | not named; T3 says only "the stamps" |
Section 5's per-artifact `finish` row ("call the finish, which writes the groups") also departs from fixcap section 8 ("the per-group fill table KEPT, one row more: the source is a register") and from the page's own "a group's edge has a SOURCE". See GENERAL FORM.

### STEPS-10: the owner is asked for a build go without being told of his own hold
CONFIRMED (records read). Severity: doc, owner page. Effort: one sentence. Blast radius: question 1.
D212 addendum 1, his words: "We should hold off on certain new optimizations (most) until we understand how predicate impacts it"; "the manager names any exception to the owner". Tag edges are also the next shared block ([CHECKERS] "next U5, tag edges"), so there is a case for an exception. Question 1 mentions neither, and no pattern of the 28 or of the night is predicate-shaped (`&` with a group stays refused).
Should say: "this is new optimization work under your hold; it is also the next shared predicate block, which is why I ask".

### GENERAL FORM and a cheaper first step (proposals, not defects)
- **More general form:** the finish returns REGISTERS; the existing per-group row writes each edge from its source (from S, from E, unset, register). There is then one writer of groups, a mixed pattern (`(\d{4}):(.*),(.*)`) needs no second spelling of the fixed ones, and G4 holds in the emitted text. Unlocks: a label value (trigger: the front end's first label), group 0 at a moving place (trigger: `(?<0>B)`), the VM skipping saves of resolved groups on a split (trigger: STEPS-1's match-here kept on the VM).
- **First 90 percent sooner:** T2 with an admission row "no obligation, no `\G`, no priming beyond one byte" and STEPS-5's second start. All 28 of the owner's patterns were compiled and compared by the model, so all are inside it. The listing in T1 can stay a test tool. No measurement stands before T2, so T2 needs neither U4d-iv nor the night; only T3 and T4 do.

## PROBED-AND-HELD

- **Lookaround groups leaking into MOVING through "first reason met".** `(?=(a))a|b` has reason `unset-path`, not `lookaround` (go_body keeps the outer reason), so section 5's reason test alone would admit it. Held: a captured lookaround is a reason for the VM by itself (7 patterns refused under `--engine=dfa` or on the VM under `--no-captures`: `\w+(?=(;))|x`, `(?!(ab))\w+|;`, `(?<=(a))b|c`, ...). Worth one line on the page: the other rows, not the reason, exclude it. `\K` and callouts likewise.
- **Marks outside the identity (section 9's main departure).** The accepted note's payload vector is Laurikari's register map; the page measured that form (`IDENT=tag`) and shows it multiply. A checker's payload keeps threads apart and an origin can name (NFA state, payload). The reason is answered; RF-5 is not needed for marks. (Growth figures are GROWTH's.)
- **RF-4 first; sites 1, 2 and 14 built.** True at T (`CAPV_*`, `REC_CAPTURES`, one success writer).
- **T1 "no matcher changes".** Holds if marks and origins are built only on request: the trie's decline is keyed to marked groups and none is marked in a normal compile. The page should say "only on request".
- **T2 match-here against T4 and question 3.** Consistent: under `--engine=dfa` there is no VM, so match-here must use the finish; the owner's question is about the default only.
- **D195, D210, D26, D208 (3).** No sentence breaks one. The public flag is right, since it can get slower.
- **Goals.** Ranked, with a measurable form each. G1's bar (0.80) is reached only through T4; T2 has no speed gate, which is right for an opt-in.
- **One-character lookarounds.** `(?:(a)(?=b)|(a))` and `(?<=b)(c)*(.*)d`: 6,000 subjects, 3,767 matches, 0 wrong.
- **Retry where the empty way is last.** `(a)*`, `(a*)(b*)`, `(a|)(b|)`, `(?:(a)|(b)|)*`, `(a*)(c?)`: 15,000 subjects, 0 wrong; none had a successful retry, so they do not test it.
Sizes reached: subjects of at most 8 bytes; nothing here tests growth.

## Patterns for the suite

| pattern | subject | right answer (libpcre2 10.46, run) | why |
|---|---|---|---|
| `(?:(a)(?=bc)\|(a))` | `abd` | 0..1, g1 unset, g2 0..1 | STEPS-4 |
| `(?:(a)(?=bc)\|(a))` | `abc` | 0..1, g1 0..1 | STEPS-4 |
| `(\|a)` find-all | `a` | first 0..0 (g1 0..0), then the retry at 0: 0..1, g1 0..1 | STEPS-5 |
| `(?:\|(a)(b))` find-all | `abbb` | the retry at 0: 0..2, g1 0..1, g2 1..2 | STEPS-5 |
| `(\|a)(b)?`, `(a??)(b*)`, `(a*?)(b*)` find-all | random over a, b, c | libpcre2's, retry included | STEPS-5 |
| `(?:(a)\|b)+&~foo` (`--features all,bool-ops`), default and `--engine=dfa` | none | refused cleanly, naming captures | STEPS-3 |
| `(?<=ab)(c)*(.*)d`, `(a*)(?=bc)(.*)d`, `(?:(a)(?!bc)\|(a))`, `\G(\w+),(.*)` | random | not run; outside the model | STEPS-4 |
| `(?:^\|,)(\w+)$` under `--engine=dfa` | none | not run | STEPS-9, compound witness shape |

## End

CRITIC COMPLETE

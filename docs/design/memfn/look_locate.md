# [LOOK-LOCATE] + [UTF8-RATE]: search a lookbehind by its rarest byte, and a UTF-8 rate table: the design

STATUS: PROPOSED rev 3, 2026-12-22 (lane looklocdes3, opus), after reviews r275 and r277. No build go.
ARCHITECTURE: `look_locate_arch.md` rev 3 (ACCEPTED); site names S1-S14 and findings F-1 are its own. One new departure needs main's word: the kit's pick changes (unit PAIR, site S8).
UNITS: RM (the answer-identical remodel), PAIR (a pair of bytes priced as two searches), SPAN (the lookbehind span), TABLE (the rate table).
OWNER ANSWERS IN: `table-order`, table (b) (D215 addendum 2); `dense-in-new-byte`, yes (D186 addendum 4). Neither is a build go. One question is written and not yet asked: `pair-and-longer-compare`, at the end.
WAITS ON: RM on nothing. PAIR on main's acceptance. SPAN and TABLE on a re-check of this revision, and on the new question.
TREE: **N** = main eeedb8a06 plus the `src`, `cli`, `lib`, `memfn` and test changes of lane/k192fix2 56e4670f8, which contains
lane/u4merge bdb3c77eb. **M** is rev 1's older tree (no 56e4670f8). A number is from N unless it says M.
Counts are `instructions:u`, gcc -O2, the dev box: signs, not times and not verdicts. "x0.5" is after over before; under 1 is faster.
Evidence: `docs/dev/lanes/looklocdes3_evidence/` for what rev 3 counted, `looklocdes2_evidence/` for rev 2, `looklocdes_evidence/` for rev 1 (section "Instruments").

## Goals

| # | goal | for whom | measured by |
|---|---|---|---|
| 1 | No answer moves, and no search newly gives up | every caller | 0 differences from libpcre2, every start offset, over every pattern each unit moves; the two give-up cells of SPAN's tests |
| 2 | No search turns quadratic | callers with large inputs | counted loads at n, 2n, 4n grow at most x2.2 and x4.4 on every moved pattern, and on crafted text for every row **on every kind of scan it can reach** |
| 3 | A lookbehind's rare byte is searched for | callers whose lookbehind is rarer than what follows it | less work over the drawn population on real files (geometric mean under x0.95); a loss only where the new bytes, each counted as one search, are commoner in that text than the old ones, or is named in the owner's question |
| 4 | A `-e utf8` compile knows which bytes are common | every utf8 caller | the same two measures, for the table |
| 5 | Either half can be refused, exactly | a caller who loses; the test suites | SPAN: with its switch, the C is byte-identical to the C before it. TABLE: the same under `-e utf8`. "Before it" includes PAIR |

The order is the priority in a conflict. Two limits of these goals:

- Goal 4 does not promise that a script's shared byte is never searched. `(?<=é)e` searches 0xC3, a lead byte. `😀` still
  searches 0x80, and `é+`-like bounded repeats of one character still search a shared byte (the note's known misses).
- TABLE's switch removes the built-in rates under **both** encodings. So with `-e byte` it does not give today's C: `foo\d+bar`
  changes. That is on purpose (findings.md §2¶3 forbids testing the encoding next to a rate).

**Non-goals:** the pattern-driven raise of structural bytes (ruled out by the owner, 2026-12-15); lookbehinds on machines that
cannot restart early (unprimed, hybrids); picking from unit 4's context; any change to the kit's code beyond PAIR's one price; curing K199; tables for one language
([UTF8-LANG-TABLES], D215); closing [L3-BYTE-LANDMARK-WIN].

## Premise

- S1-S5 exist on N with the behaviour the note states.
- RM is answer-identical. On M its prototype compiled 7,396 patterns to the same C and the same `--emit-facts` under ten settings.
  On N, SPAN's prototype with its switch set runs RM's rows only: 0 of the 6,262 corpus patterns move, in byte and in utf8, and 0 of 2,799 generated ones under six settings (`dead.py`).

**Where this design departs from the accepted note:**

| the note says | this design | why |
|---|---|---|
| a second `freq` block needs no code | the schema refuses it: "a bundle has one 'freq'" | one word of `src/parse/rxt_schema.def` changes |
| SPAN deletes the option prediction and the carried judgement | both stay, as rows 2 and 3 | they make the switch and the no-rate case exactly today's |
| the kit's pick (S8) is as it is | PAIR changes how it compares positions | a caseless pair costs two searches; one rule then serves both units. Rev 2 had "any change to the kit's code" as a non-goal |
| `req_pres_spans` (S6) states every member as optional on a DFA scan | it states one as required, where `holds` would drop a test that leads today | r277 F5; the kit already takes mixed needs |
| the choice may read the verdict, primed, K's sign, the candidates and the options | rows 5 and 9 also read the byte rates | without rates the choice cannot know which byte is rare |
| the artifact states the widest span that still holds the consumed landmark | row 9 states the narrower run when the wide one would not change the search for the better | a longer comparison bought nothing on 73 patterns (M) |
| TABLE's switch gives back utf8's behaviour | the switch silences the built-in default for either encoding | findings.md §2¶3 |

## RM: the run is chosen where the machine is known

This section is complete on its own: it can be built first and alone. It waits on no owner answer, on no other unit, and on no timing.

**Data.** The walk returns both whole candidates; the facts layer keeps them private.

```c
typedef struct {            /* facts_derive.h; the walk's TOP answer */
    RbCand cand[2];         /* [0] BACK refused ("consumed"), [1] BACK admitted ("wide") */
    bool   keeps;           /* rb_top_landmark_free's answer for BACK's candidate, negated */
} RbTops;
```

`PatFacts` gains a private group: `req_top[2]` (each a `ReqRun`, the listing floor already applied), `req_keeps`,
`req_never`, `req_restored`, `req_walked`. No accessor, printer or reader outside `facts.c` names them.

**Algorithm.**

1. `pf_derive_req_walk` runs once and fills `req_set`, `req_set_maxoff`, `req_pieces` and the private group. It no longer
   writes `req_whole_run`.
2. `pf_choose_req_run`, the derivation of `req_whole_run`, walks one declared table, first match, and stores the winner.
3. `rb_top` runs twice, once per value of "is BACK admitted". AHEAD is judged inside each run, so each candidate is whole.

| RM's rows, in order | condition | takes |
|---|---|---|
| `no-reentry` | the OPTIONS rule a forward re-entry out: `-fno-req-handoff`, or `--engine=vm` without `-fprefilter` | wide |
| `landmark-free` | `!req_keeps` | wide |
| `consumed` | always | consumed |

**The guard.** If the attempt has a forward scan (chosen engine DFA, or a prefilter), its forward machine has no states **and
`Job.machines_final` is not set**, the choice stops the compile with an internal error of its own wording. The last condition matters:
a finished machine can have no states, when the pattern can match nothing. Without it `^\B\b` and `^\B\bx`, which compile
today, were refused, and so were 154 of 2,799 generated patterns made of contradicting assertions. "Has a forward scan" becomes one inline accessor beside
`Job.fit`, `pcrec_job_has_forward_scan`; `pcrec_artifact_has_dfa_scan` (src/gen) and `pcrec_never_matches` (src/facts/kset.c) call it.

**Commit (a): one first-row walker with a fallback policy** (register row 19; a no-mover).

| policy | spelling | what it does | who uses it |
|---|---|---|---|
| LAST-ROW-UNTESTED | `PCREC_FIRST_ROW(tab, row, test)`, unchanged | tests every row but the last, and answers the last untested | every table that walks on it today, and RM's new table |
| NONE | `PCREC_FIRST_ROW_OR_NONE(tab, row, test)`, new | tests every row, the last too; answers NULL when none holds | `req.c`'s four restore tables |

- Both are spellings of one macro in `src/core/internal.h` that takes the number of rows to test: the row count less one, or the row count.
- `RB_ROW_SCAN` is deleted. Its four uses (`rn_choice_rows`, `rr_alt_rows`, `rb_rep_rows`, `rb_zero_rows`) move to NONE. A plain swap to `PCREC_FIRST_ROW` would be wrong: it would take a row nobody tested.
- The restored-arm test, which `RB_ROW_SCAN` made for its caller, moves into each use's row test, first: `!(row->arm & w->restored) && ...`. A skipped row's own test still never runs, and each test still runs at most once per row, so a captured answer stays valid.
- Where the scan ran off the end, the caller now sees NULL and takes the same separate default as today.
- `RB_ROW_EACH`, the all-rows walker, stays in `req.c`.
- **The fallback-row check** that row 19 plans lands in this commit, as the accepted note asks: every table walked by LAST-ROW-UNTESTED ends in a row that no option denies and whose test is always true. A table under NONE is not in its population. The check counts the tables it read against a grep of the macro's uses.
- Register row 46 (one declared list of the tables whose rows are checked for reach) names the same event. It is answered "not taken" here: none of its three triggers fires, since the new table's rows are checked by the trace below.

**Commit (b): the choice** (a no-mover), with its record started from `pf_req_run_none()` (register row 23).
It deletes `rb_top_back_displaces`, `ReqWalkParams.fwd_reentry`, `RbWalk.fwd_reentry`, and every comment that names them. Outside `src/` these name `fwd_reentry` and are edited with it:
the comment above `[facts-look]` in tests/codegen/run_facts_checks.sh, the headers of S3480, S3484 and S3677, and docs/design/span_arms.md, which gets one dated note and no rewriting. `src/core/facts.def`'s owner cell for `req_whole_run` names the new derivation.

**Tests.**

- *Identity.* The sweep, re-run on the build, over the corpus **and** `dead.py`'s generated patterns: 0 moved artifacts. No corpus sweep could find the guard's fault, because the corpus holds no such pattern. `make test-codegen`, `test-prechecks`, `test-lookaround`.
- *Each row is reached.* The mechanism is a **harness lever**: member `run_choice` of `PcrecHarnessOptions`, row `PCREC_LEVER(RUN_CHOICE, BIT, "run-choice", run_choice, 0)` in `src/core/harness_levers.def`, read by `pf_choose_req_run`, which then
  prints one line `RUNCHOICE` and the row's name to stderr. The model is `kit_proof` and its `KITPROOF` line (`src/gen/known.c`). tests/core/harness_levers_check.py already holds every lever to one row and a reader. It is not on the public command line and moves no byte of C.
  run_facts_checks.sh asks for each row by name on one pattern: `no-reentry` on `(?<=nop)st --engine=vm`, `landmark-free` on `(?<=key=)[a-z]+[^#]*d(?:$|^)`, `consumed` on `(?<=ab)cd`.
- *The guard.* A core test in tests/core/product_check.c's style. No core test calls `pcrec_facts_seal_e2` today, so this one does, and it must build the state the guard is for: seal both, set `fit.chosen` to `ENGM_DFA`, leave the forward machine empty and `machines_final` unset, ask for `req_whole_run`, and expect the guard's own words.
  Two controls: with `fit.chosen` not set the same ask answers; with `machines_final` set it answers. Without the first line of that setup the guard never fires and the test would pass on nothing.

| plant | must be caught by |
|---|---|
| the choice takes the wide run when `req_keeps` | `[facts-look]` in run_facts_checks.sh |
| the guard is removed | the core test above. Asking before the second seal proves nothing: the epoch check already refuses |
| the guard asks for states only | run_dfa_stamps.sh's witness `^\B\b` |
| `req_restored` is dropped, so a restored arm is not listed | `[facts-look]`'s `h look` rows. The blinded listings cannot see it: they never pass `--harness=restore=` |
| a `req.c` table walks by LAST-ROW-UNTESTED | the identity sweep under `--harness=restore=` settings, which reaches the "none holds" answer |
| a table's last row gets a real test | the fallback-row check |

**Sabotage rows.** Re-aim S3455, S3480, S3484, S3677. S3677's planted text names the deleted field, so it needs new text. `SAB_BEFORE` stays; the new `SAB_AFTER` is

```c
    return w->cx->opt->engine == PCREC_ENGINE_VM || c->run.off < PCREC_W_UNBOUNDED || rb_top_landmark_free(best, set, c);   /* SABOTAGE S3677 */
```

Its witness runs `--engine=vm`, where this is the same plant as today's. It was not built; the builder confirms that the walk record reaches the options by that path and that the row goes red. Until then test-codegen's `[SABAFTER]` is red on it.
Re-anchor S474 (its anchor is the `RB_ROW_SCAN` line) and S494 (the body of `pcrec_artifact_has_dfa_scan`). Check S3713 and S3715 for reach. Run `python3 -I scripts/anchor_map.py FILE:FUNCTION` for every function either commit touches.

**Spec:** none. **Abi:** none, the C is byte-identical. **Timing:** none: identical C has nothing to time.
**Stop number:** 1 moved artifact.

## PAIR: a pair of bytes is priced as two searches

New in rev 3 (r277 F5). **It needs main's acceptance as a departure from the architecture note**, which has the kit's pick (its site S8) as it is.

**The fault.** A caseless letter is a pair of bytes. Both the kit and pcrec compare positions by the summed rate alone, so with a rate table `(?i)panną` gives up a search for one byte for a search for two at the same share, and runs x1.65. Looking for two bytes costs about twice as much.
Counted on 695 one-byte and 624 pair searches: an extra 0.364 instructions a byte for each percent of share for one byte, 0.645 for a pair, x1.77.

**The rule.** A position is compared by **its summed rate times the number of its bytes**. With no rates every form orders positions as today, so no-rate C does not move.

**Who owns it.** The kit chooses the method and pcrec states facts (D146, D157), so the rule is the **kit's**: one function, `kit_find_cost`, asked by `kit_run_member`, by `kit_run_decide`'s "after" member, by the set-leads compare in `presence.c`, and by the window's mass pick in `window_stop.c`.
pcrec states the same rates as before. Its own **estimate** of the pick (`pcrec_find_pos_mass`, src/core/findings.c) uses the same price, or the estimate and the pick would part; `req_byte`, the run choice and SPAN's row 8 ask that estimate. One rule then serves TABLE's pick and SPAN's row 8.

**How it was chosen.** Three forms: today's; *refuse* (never trade a byte for a pair); *price*. The first criterion was written before any count (`pair_rule.txt`).

| against no table; table (b), `-e utf8` | today's rule | refuse | price |
|---|---|---|---|
| 440 caseless words, 11 languages: slower / faster, mean | 158 / 100, x1.06 | 6 / 17, x0.95 | 53 / 52, x0.97 |
| 220 caseless phrases: slower / faster, mean | 54 / 90, x0.80 | 16 / 51, x0.79 | 31 / 84, x0.74 |
| 60 caseless English phrases, three ASCII texts | x0.20 | **x1.00** | x0.20 |
| the same in byte mode, against today's rule | | **x5.4, 60 of 60 slower** | x1.00 |

- *Refuse* is out: the only byte in a caseless phrase that is not a pair is the space, the commonest byte of a text, and refuse searches for it.
- *Price* did not pass the first criterion either: it leaves 44 of today's 94 "unexplained" losses, where a tenth was asked. That criterion counted a pair as one search, which is the thing in question.
- A second criterion, again written before its counts, on fresh words (660 searches): today's rule 207 slower, 200 faster, mean x0.95; **price 80 slower, 146 faster, mean x0.87**. Pricing a pair at 3 or 4 is 2% better on the mean, under the 5% that was asked for a tuned number. So 2 stays: it is a count of searches.
- That criterion too asked for a tenth of today's "unexplained" losses. By its new definition today's rule has 6 and price 7, so the test says nothing, and price does not pass it by the letter.
- **So price is a judgement on the parts that do tell the forms apart, not the output of a passed rule.** Main confirms or refuses it.

**What it moves with no other unit:** byte mode, 15 of 6,262 corpus patterns; utf8 with table (b), 14; no-rate, 0. On three ASCII texts the 15 read x0.72 in the mean over 57 cells: 32 faster, 6 slower. The six: `a[\18]b` x2.25 and x2.44 (a pair at 0.05% given up for one byte at 0.96%), `(a(?i)b)c` x1.50 and x1.29,
`(?:x(?<=ax)|y)cd` x1.23 and x1.10. In each the new byte is commoner in the text.

**Reds, from running the suites on the prototype:**

| suite | what fails | cure |
|---|---|---|
| run_prechecks `[3.1r]`, `(ab\|cd)e` | the run's scan position is `@2`, expected `@0`: `e` for a pair | new expectation |
| run_encoding_checks, 4 lines | byte mode now picks `s` in `(?:cat\|bat)s`, as utf8 does, so the pairs that fed the "run pick position" admission no longer differ, and 5 pairs differ outside the named places | a new witness for that admission; the 5 pairs are read and named by the builder |
| test-memfn-rows | a plant's anchor in `window_stop.c` moved | re-anchor |

Green on it: test-memfn-rank, -finder, -stamps, -forms, -deleg, test-cand-oracle, run_offset_skip, run_facts_checks, run_landmark_walk, run_startset_checks, run_dfa_stamps, test-registry, test-prefilter-collapse, test-fallback-table, test-possessify and both blinded listings. Not run on it: every other section.

**Switch.** D195 gives a public switch to a change that can be slower, and this one can. Main rules it. My leaning is one, in the same place as the other two; without it neither TABLE's nor SPAN's switch gives back today's C on these 15 patterns, and goal 5 holds only against the C after PAIR.
**Plants:** the kit's price dropped (the new `[3.1r]` expectation); pcrec's estimate not priced (a check that the estimate and the emitted byte agree on `(?i)panną -e utf8` with the table, and on `(ab|cd)e`).
**Abi:** none (D207). **Spec:** tuning.md's text on how the searched byte is picked, one sentence. **Kit:** a request, which main files.
**Stop numbers:** 1 answer difference; 1 no-rate artifact moved; more than 30 byte-mode corpus movers.

**If main refuses it,** SPAN keeps rev 2's two-part row 8 (its C was measured that way too), and TABLE ships with today's rule; the owner's question below then carries the first column's losses, 207 of 660, not 80.

## TABLE: rates for `-e utf8`

### The two tables

Both are a second `freq` block of `src/findings/default.rxt`, `serves byte-rate when utf8 via unigram`. They share every lead-byte
row and every ASCII row. They differ in the 64 continuation bytes only.
**(b) ships** (D215 addendum 2, "lets go with b"). (a), the table as first ruled, stays here as history: it is why (b) exists. Every red, mover and digest below is read on (b) unless marked.

| | (a), history | (b), ships: one rate for continuation bytes |
|---|---|---|
| continuation bytes 0x80-0xBF | each by its own count: 3,371 to 7,228 ppm | all 4,895 ppm |
| lead bytes | 7,228 (0xC3 and others) to 76,187 ppm (0xF0) | the same |
| ASCII letters rated commoner than every continuation byte | a d e h i l n o r s t | the same and c u |
| ASCII letters rated rarer than every continuation byte | b j k q v x z | the same and f g m p w y |
| share of the byte mass held by non-ASCII | 72.2% | 72.2% |

**How it is computed**, in integers (steps 1 to 3 are both tables'):

1. Count: every code point from U+0080 up that `UnicodeData.txt` assigns, except surrogates and private use, weighs 1. The 32 C1
   controls are in. Each credits every byte of its UTF-8 form. That is 154,935 characters and 562,349 bytes, 407,414 of them
   continuation bytes.
2. Raise each lead byte's count to the largest count among the continuation bytes **of any character that starts with it** (all of them, not only the byte next to it: the other reading gives 254 of 256 rows).
3. Scale. ASCII bytes keep the byte block's ASCII rows, scaled to 70% of the **characters**; the counts are scaled so that the
   characters of step 1 are the other 30%. Scale 10^12, round half up.

The 30% is a share of characters, before step 2. Step 2 and the longer forms of non-ASCII characters are why the bytes come to
72.2%, and why 0xF0 is the commonest byte of all, at twice the space. This reproduces `u8g2s30`: 256 of 256 rows, digest
`dfd200e9f5675d8f`.

**(b) adds one step:** the total of the continuation bytes' counts, 407,414, is divided evenly over the
64 of them, and scaled as in step 3. The rate comes from the same data and the same 30%; no measured word or text enters it. Digest
`6811cc0157aee659`.

**Why the order of continuation bytes matters.** With no rates, the search takes the last byte of the word. For most scripts that is a good
choice, because the last byte says which letter it is. A tie also goes to the last byte, by the kit's TIE table (`memfn/src/kit_pick.c`). So (b) keeps today's choice
between continuation bytes, and changes only the choice between them, the ASCII bytes and the lead bytes. (a) ranks them by how many
characters are assigned to each, which says nothing about use. In Thai that picks 0xB8, the middle byte of every Thai letter.

**The check the owner's ruling asks for:** with the default table, `ตลาด`, `日本語` and `Москва` still search for their last bytes, 0x94, 0x9E and 0xB0 (run positions 11, 8 and 11). It holds on the prototype with PAIR's price too. It lands in run_prechecks.sh beside `[3.6]`.

### What each does to ordinary text

The rule was written before (b) was counted (`tables_rule.txt`): a cell loses above x1.05, gains under x0.95; a language is **harmed**
when more than a quarter of its words lose. Words come from the odd lines of the Common Voice sentences (CC0) and are searched for in
the even lines; 40 words a language, seed 1221, 32 languages, find-all.

"Harmed" is that rule and no other: in four of (a)'s 17 languages, and in (b)'s Polish, the average word still gets faster. By average, (a) slows 13 languages and (b) none. All of these are counts; the bench has never timed (b).

| 1,280 cells | lose | even | gain | geometric mean | worst | languages harmed |
|---|---:|---:|---:|---:|---:|---|
| (a) | 445 | 239 | 596 | x0.88 | x33.4 | 17: Amharic, Arabic, Greek, Hebrew, Hindi, Georgian, Lao, Marathi, Polish, Russian, Sinhala, Thai, Ukrainian, Vietnamese, the three Chinese sets |
| (b) | 27 | 961 | 292 | x0.74 | x5.3 | 1: Polish |

- **Who wins under both:** languages in Latin letters, which hold most of the gain. German x0.16, Spanish x0.20 and x0.21, Portuguese
  x0.22, French x0.34 and x0.32, English x0.36, Turkish x0.47, Czech x0.63.
- **Who loses under (a):** Lao x6.18, Thai x4.56, Sinhala x3.69, Georgian x2.61, Chinese (mainland set) x1.34, Amharic x1.33,
  Russian x1.19 (means over 40 words). Cause in each: the shared middle byte, or the byte of a common letter (0xBE, `о`).
- **What only (a) gives:** gains on some words of the other scripts: Korean x0.65, Persian x0.69, Tamil x0.70, Japanese x0.71, Arabic x0.80.
  Under (b) these stay at x1.00.
- **Who loses under (b):** Polish, 17 of 40 words, x5.3 at worst, and 6 Czech words. Both tables' ASCII rows are English, so `z` is called
  rare; it is 4.5% of the Polish text. (a) has the same loss, 16 of 40. A language table is the cure (D215).
- **For these plain words no loss is unexplained:** in every losing cell of both tables the byte now searched is commoner in that text than the old one. Caseless words are another matter: PAIR.
- **Word length** (review r277 F4): outside Latin letters (a) slows short words by about a quarter and speeds long words and phrases, so on a wider mix of words the two tables tie on the mean. (a) is large wins and large losses; (b) is mostly no change.

**A second, independent text** (translated messages, nine scripts, 180 words) agrees: (a) 86 lose, mean x1.23, worst x20.2; (b) 0
move. Review r275's 15 words: (a) 10 lose, worst x16.2; (b) 0 move.

**The bench's own patterns** (history: they are about (a)). The bench timed (a) on 2026-12-17 (the run rev 1 did not know; it settles the note's
`six-table-run`). On the 20 patterns that move, over its 7 long texts, the times' geometric mean is x0.78: 9 faster, 7 slower. The counts here agree
in direction on 17 of the 19 distinct ones. The two that do not:

| pattern | bench, (a) | counts, (a) | counts, (b) | reading |
|---|---:|---:|---:|---|
| `(?<=é)x` | x0.36 | x1.00 | x1.00 | on the bench's older pcrec the counts agree; unit 4 has since made both sides fast |
| `(?i)straße` | x0.94 | x0.96 | x0.96 | either side of the 5% line |
| `日本語` | x1.71 | x1.64 | x1.00 | (a) searches 0x9C for 0x9E |
| `\bМосква\b`, `Москва` | x1.50, x1.46 | x1.45, x1.44 | x1.00 | (a) searches 0xBE |
| `(?<!日)本`, `(?:日本){2,}` | x1.22 | x1.19 | x1.00 | the middle byte |
| `日本語\|日本国` | x1.14 | x1.12 | x1.00 | the middle byte |
| `Straße` | x0.12 | x0.16 | x0.16 | `S` for `e` |
| `@é`, `user@例え.jp` | x0.20, x0.47 | x0.23, x0.48 | the same | `@` for a non-ASCII byte |
| `café` | x0.75 | x0.79 | x0.79 | `f` for 0xA9; x7.8 on its ASCII-only text |
| `\bcat\b`, `(?i)abc` | x0.64, x0.60 | x0.66 | x0.66 | an ASCII choice |
| `(?i)москва` | x0.60 | x0.84 | x1.00 | **(b) gives this gain up:** caseless pairs tie with the lead byte 0xD0 |

Over these 133 cells: (a) 38 lose, mean x0.83; (b) 8 lose, mean x0.76.

That is one of the bench's four pattern sets. The others, timed on (a), are ASCII patterns, where the two tables do the same: log lines x0.26, 36 cells, none slower; two sets of wide alternations x0.96 and x0.97;
literals on near-miss text **x2.37, 82 of 243 cells slower, x302 at worst**, on 9 of 14 patterns: such text is full of the literal's rare byte.

**ASCII patterns under `-e utf8`** (20 English words, 37 corpus patterns, three ASCII texts): the two tables do the same. 20 of 171 cells
lose. Mean x0.42 on words, x0.48 on corpus patterns. The worst are `(?<=(?:a{1,300}){0}x|b{1,2})y` x7.1, and among plain words `second`
x1.95 on a web log. `x86_64` is x3.4 on English, from very little to little. Today such a compile searches the last byte whatever it is.

**One observation, counted before PAIR and not offered as a third table.** With lead bytes raised further, above any two continuation bytes together, (b) keeps
everything above and also wins caseless Cyrillic: 20 of 20 Russian words, mean x0.20; 14 of 20 Greek, 2 lose, x1.8 at worst. Those words were chosen after
the `(?i)москва` cell was seen, so this illustrates and does not test.

### By regime

`(?<=é)e` stands for a non-ASCII lookbehind; `none` is instructions per byte of text without a table.

| pattern, `-e utf8` | text | none | (a) | (b) |
|---|---|---:|---:|---:|
| `(?<=é)e` | English; French; German | 3.08; 4.10; 4.39 | x0.03; x0.50; x0.23 | the same |
| | `e~` repeated | 17.5 | x0.01 | the same |
| | `é~` repeated | 0.09 | x277 | the same |
| | key=value lines; random printable; random characters | 3.00; 0.58; 0.09 | x0.03; x0.16; x1.10 | the same |
| `Москва` | Russian; random characters | 1.41; 0.80 | x1.36; x0.66 | x1.00 |
| `ตลาด` | Thai; random characters | 0.50; 0.65 | x19.8; x0.78 | x1.00 |
| `日本語` | Japanese; random characters | 0.19; 0.61 | x2.09; x0.96 | x1.00 |
| `café` | French; English; random printable | 0.77; 0.10; 0.09 | x0.59; x8.4; x6.6 | the same |

### Code, generator, switch

**Generator.** `third_party/ucd-16.0.0/generate.py` gains one product: `src/findings/default.rxt`, whole. It reads the file, keeps everything
up to the second line that reads `freq` at bundle depth, and writes the block after it to the end of the file. With one block it appends the second (the first run, since today's file has one); with two it
replaces the second; with more it refuses. There is no marker comment, because a comment inside a bundle is a parse error. Its other inputs are
`UnicodeData.txt` and the first block's ASCII rows. One constant, `SHARE = 30`. It computes in integers.
`--check` compares, as for its other products; `--list-products` names the file. `PROVENANCE.md` names the product.

**Provenance.** The block says `source authored`: the kit must be told a prior, not a measurement. A named source would need `bytes`, and without
`fidelity synthesized` the kit would read the rates as measured. Because the source is `authored`, §12 of run_findings_tests.sh does
not check this block against its generator; `make test-uprops`, which runs `--check`, does. Its sandbox must copy `src/findings` too.

**Code.**
1. `freq` in `src/parse/rxt_schema.def` changes from AT_MOST_ONE to REPEAT. Two blocks serving the same (query, encoding) are still
   refused, by findings.md §2¶4's own rule.
2. `--list-analysis` prints two `#section freq`; each comment and provenance row gains its `serves` text. `--list-analyses` lists a kind once.
   Both keep printing the default's rates whatever the switch says: they list the store, not a compile.
3. The note "declares no query under -e X" asks a new question: does any link **other than the built-in default** answer? Otherwise it could never print again, since the default now
   answers both encodings. Its text becomes: "analysis 'A' declares no query under -e X; the built-in default's rates are used", or, with
   the switch, "...; every rate reader takes its no-information answer". For the note, "the built-in default" means only the link at the end of the chain (`PCREC_FIND_STOP_DEFAULT`): with `--analysis default` the caller named
   it and it answers, so no note is due. The stand-in excluded that link too and printed a false note there (`sw.txt`).
4. **One identity rule, used by the note and by the switch** (r277 F9). A caller's bundle may `include <default>`, and then the built-in default is a link of the caller's own chain. The switch silences the built-in default **wherever it stands in the chain**, so such a bundle gets no rates from that link, and the note must say so:
   with the switch, every link that is the built-in default counts as not answering. Without it, only the one at the end of the chain does. Two test cases: such a bundle with the switch (stamp `none`, note printed) and without (the default's digest, no note).
5. `analyze/count.c`: `pcrec-analyze --dump-doc` keeps every block of a kind, in order, where today it keeps the last. Found by test-knowledge; it is product code outside `src/`.

**Off switch, public by D195:** `-fno-default-rate`, `PCREC_NO_DEFAULT_RATE`: the built-in `default` answers no query. One test in
`find_derive_byte_rate_status` (src/core/findings.c), after the chain answers. "Built-in" is decided by identity, never by name alone: the link's stop is
`PCREC_FIND_STOP_DEFAULT`, or `PCREC_FIND_STOP_STORE` with the name `default` (`--analysis default` reaches it that way). A caller's own
file named `default.rxt` still answers. On both stand-ins: with the switch, 0 of 6,262 utf8 corpus patterns give other C than today's; `-I DIR` with a caller's own `default.rxt`, and `--analysis weblog`, keep their digests; `--analysis default` gives `none`.

**What moves**, of 5,756 utf8 corpus patterns that compile, on (b); with PAIR on both sides in the second column:

| what | (b) | (b), after PAIR |
|---|---:|---:|
| C moves | 898 | 890 |
| the first `memchr` byte or another moves | 740 | 731 |
| `REQ_BYTE`; `REQ_RUN` (rarest member; tie-breaks) | 607; 502 | 607; 496 |
| `DFA_PREFILTER`, mostly from `offset-set` to `run-pinned` and from `memchr` to `handoff`; `DFA_PREFILTER_OFFSETS` | 236; 138 | 235; 137 |
| `REQ_WHY`; `REQ_HANDOFF` | 156; 131 | 155; 130 |
| `MEMFN_LIBC` (the kit's picks and forms); `RUN_WORDS` | 59; 15 | 59; 15 |
| `DFA_SCAN` (landmark admission and the landmark walk); `DFA_SCAN_EDGE` | 24; 1 | 23; 1 |
| `VM_RESEED`, from `adaptive` to `adaptive-dense` | 10 | 10 |
| `ENGINE_WHY`; `DFA_TABLE`; `DFA_START`; a member's own `REQ_BYTE`; `DFA_UNIFORM_FOLDS` | 2; 2; 2; 2; 1 | 2; 1; 1; 2; 1 |

(a) moved 936 and differs from (b) on 41 patterns. No engine choice and no accept or refuse moves.

**Who reads a rate.** All go through `find_derive_byte_rate_status`:

| reader | uses |
|---|---|
| the run choice, `req_byte`, the run pin (src/facts) | rarest member, tie-breaks by mass |
| landmark admission, set pick, run and byte leads, the walk's rarity row (src/gen) | mass, not member count |
| the hybrid retry's `adaptive-dense` row (src/gen) | mass times a fixed gap, against 1,000,000 |
| the kit's presence, finder and window code | picks, ranks, and the fixed `HORS_MIN` |
| the findings stamp, `rx_info.findings`, `--emit-facts`' why, both listings | text |

**Two fixed thresholds** (`adaptive-dense`, `HORS_MIN`) were fitted to byte-mode masses. A utf8 table holds ASCII at 27.8% of the mass, so ASCII reads 3.6
times rarer. The first does flip: on 10 patterns, 8 of which byte mode sends the same way. The two it does not,
`((?:a+){0}b)(?<=(?1))x` and `-{2,}(?!\b)\b`, cost x1.12 at worst over six texts. `HORS_MIN` flips too: `\b[a-z]{8}\b` goes from 21.3 to 7.1 instructions a byte on English, a gain. **No stamp shows it**; its sign in the C is a `_sh[256]` table. Re-fitting
either is not in this unit (D77); the trigger is a timed utf8 loss on a pattern whose stamp shows `adaptive-dense`, or whose C holds that table on one side only.

**Private-use characters.** 0xEE and 0xF4 get no row, so they read as the rarest bytes. With the table an icon-font character moves **to** its shared lead byte, away from its last byte: x1.94 on text full of icons. Accepted as a limit; raising
them would move the digest, so it is decided now or not at all.

**Bits.** This switch and SPAN's take the lowest positions never used (59 up). 24 stay free, above [IFACE-PUSH]'s trigger of 4.

### Tests

**Reds, from running the suites on (b)'s stand-in** (N itself passes each; some ran in review r277 or in rev 2):

| suite | what fails | cure |
|---|---|---|
| test-findings, whole: 1,566 lines | the next four rows are all of them | |
| §4 (2) | the utf8 stamp is a digest | expect the digest, as a literal; add the case with the switch, expecting `none` |
| §6 (1), "declares no query" | the note prints, the stamp is the default's | expect both; add the case with the switch |
| §14 (9) | `findings_ref.py` folds both blocks into one digest; row `prior-none` never fires | key blocks by encoding; one case takes the switch |
| §15 (1,554, one cause) | `c_pert.py` reverses both blocks' rows as one pool and adds a utf8 block of its own, now the second for utf8, so every compile is refused | reverse each block separately and add nothing. Run that way on (b) (`c_pert2.py`): passes, all floors held; `default/utf8` moves 130 artifacts, floor 26. Re-measure the utf8 floors |
| test-prechecks 3.6, 3.6r, 3.7c, 5.3, 5.8, 5.11: 8 lines | expect the last member under utf8 | keep each as is with the switch, and add its pair without |
| test-rxtsource `freq-two` (1) | two `freq` blocks are accepted | the case becomes two blocks for one encoding, still refused |
| test-lookaround, the blinded listings: 1 row of l1, 20 of l3 | the `why` cell says `rate:builtin-prior` for `rate:none(utf8)->rightmost` | a re-judgement, below |
| test-knowledge R5 (2) | `pcrec-analyze --dump-doc` keeps one block per kind and loses the first `freq` | **product code**: `analyze/count.c` keeps every block, in order. `findings_ref.py bundle-digest` takes the encoding |
| test-codegen, run_landmark_walk.sh (2), `a+b` | the picks have rates now | keep with the switch, add a pair without |
| test-memfn-finder, run_presence.sh (1), `(?:é.\|ü.){2,3}(?i:cat)` | the same | the same |
| test-cand-oracle, run_pres_picks.sh (3), `ba` and `x.*abc` | the same | the same |
| run_encoding_checks.sh, DD12a(i) (11) | see the pair check | see the pair check |

**The pair check** (run_encoding_checks.sh, DD12a(i)): 11 lines fail. It compiles each pattern for byte and for utf8 and allows the C to differ only in named places; several of its buckets, floors and the [K50] manifest exist
because only byte has a prior. Cure: its utf8 side takes the switch, so its inputs are exactly today's and every floor keeps its meaning. What it then no longer sees is an encoding condition that shows only when utf8 has rates.
So the build adds a second pass over the strict-identity pairs, **both** sides with the switch, which differ in the encoding alone; its exceptions are read once and named. No such pass was prototyped.

Green on (b)'s stand-in: test-registry (whole), test-memfn-deleg, run_facts_checks, test-encseam, run_startset_checks. Green on (a)'s only: run_offset_skip, run_vmhat_checks, run_dfa_stamps, run_product_emit, run_decline_pins, the blinded `l2_promise` table,
and the list "Green on both" in review r277, "Sections run by this round".
**Never run on (b)'s stand-in:** everything not named above; test-corpus, test-vm, test-prefilter, test-axes and mech on neither. **So the build's first step, before any cure is written, is a full `make test` and `make test-axes` on the stand-in**, and every red not listed here is explained first.
Two floors are expected to move there: the utf8 `-fno-offset-skip` floor (376) in `scripts/emit_sweep.py`, and tests/memfn/d3_floor.tsv lines `utf8`; both are planned re-pins.

**The blinded listings** are never edited to suit. For each of the 21 rows someone other than the builder checks the row's own specification column against the new
listing. In all 21 the run, its K and its set are unchanged; only the source of the rate moves.

**Sabotage rows.** S3485 stops reaching: it needs `(?<=a)(b)\1x -e utf8` to list no run, and it now lists one. S311's anchor sits in the function this
unit edits. Known from the note, to be given the switch: S301, S308, S993, S995, S3450, S4535 (stop reaching); S461, S294 (go silent); S1094-S1097,
S458 (lose their tie). To find the rest, run on the build every row whose reach line, detector or witness has `-e utf8`, and compare with N. A row given the switch is re-run and must go red.

| plant | must be caught by |
|---|---|
| the switch is ignored | the switched utf8 stamp case |
| the switch also silences a named analysis | `--analysis weblog -fno-default-rate`, expecting weblog's digest |
| the switch tests the name only | `-I DIR` with the caller's own `default.rxt` and the switch: its digest is stamped |
| the switch tests the terminal only | `--analysis default -fno-default-rate`: `none` |
| the generator skips step 2 | the property check |
| the generator gives continuation bytes unequal rates | the property check, and the three-word check |
| the note ignores a default that a caller included | the two `include <default>` cases |
| `--dump-doc` keeps one block | test-knowledge R5 |
| two blocks for one encoding are accepted | test-rxtsource |

**Property check**, independent of the generator's code: read the shipped rates back and assert, for each lead byte of an assigned character, a rate no lower than any continuation byte
of any character that starts with it, recomputed by Python's own encoder; and 64 equal continuation rates. **Its home** is tests/findings/run_findings_tests.sh §1, and the block's digest is a literal in §4, `6811cc0157aee659`. It cannot see a wrong share or a wrong
weight: only the digest pin and `--check` do.

**Spec hunks:** findings.md §1 ("at most one data block per kind"), §8.1, §8.2, §8.5, §2¶7, §2¶4 (two blocks of a kind), §4's table, §5¶1, §5¶3, §5¶9, §6¶1, §6¶3, §9's table row on the note, and one sentence in §8 that the listings ignore the
switch; rxt_format.md §1.10 (`freq` repeats); tuning.md §2.27¶3, §2.35, §2.41¶8a, §2.43¶3c, §2.54¶2, a new axis section for the switch with its rows in §2 and §4;
match_api.md §6.3.10¶10.
**Other texts that become false:** third_party/CLAUDE.md step 3; the header of third_party/ucd-16.0.0/generate.py; tests/knowledge/CLAUDE.md and tests/findings/CLAUDE.md; lib/pcrec.h's comment at `PCREC_NO_REQ_BYTE` ("`-e byte` only"); the `adaptive-dense` row's description in the axis listing; the header of
`src/findings/default.rxt` ("the one bundle with no generator", "answers NONE"); the header of `src/core/findings.c`; `src/findings/CLAUDE.md`; `src/opt/NOTES.md`; the products
column of `third_party/README.md`.
**Decision to record:** D160 is superseded in shape. It rated continuation bytes common and alike, and its addendum 1 asked for an order (two-byte lead, continuation, four-byte lead)
and an acceptance floor; the owner's choices of 2026-12-15 and 2026-12-21 (D215 addendum 2) replace both. (b) is close to D160's own text.
**At the landing** main files the kit request the note asks for: re-read register rows 31 and 32. [SPAN-PICK-UTF8] is re-scoped, not closed: it now has rates, and what is left of it is the known misses.
**Abi:** none (D207): the findings stamp takes a value of a form it can already take.

**Answers.** (b), on N: 890 of its 898 movers, 7.2 million cells, 0 differences
(5 are refused by libpcre2, 2 need a callout or a variable the driver lacks, 1 timed out). (a) gave the same on M. One pattern reads above the growth bar, `(?<=\1)(a{300})x` on text of `a` and `x`: x5.1 from 2 to 8 KiB. Rev 1 read it again to 32 KiB at x4.2: linear, with a start-up cost bounded by the pattern's 300.
**Stop numbers:** 1 answer difference; 1 pattern that newly grows more than x4.4 from n to 4n, re-read at four times the size before it counts; fewer than 100 movers (the block is not being read).

## SPAN: the run may start inside the lookbehind

**The choice's table**, first match. SPAN only INSERTS rows into RM's table, and like RM's it is walked by LAST-ROW-UNTESTED.

| # | row | condition | takes | from |
|---|---|---|---|---|
| 1 | `one-run` | the two candidates are equal | either | SPAN |
| 2 | `no-reentry` | the options rule a forward re-entry out | wide | RM |
| 3 | `landmark-free` | `!req_keeps` | wide | RM |
| 4 | `denied` | the off switch | consumed | SPAN |
| 5 | `no-rate` | no byte rate is served | consumed | SPAN |
| 6 | `no-landmark` | the consumed candidate states no run, no necessary byte has a static bound, **and the forward scan, if there is one, is not the attempt scan** (`PCREC_ENG_ATTEMPT`) | wide | SPAN (F-1) |
| 7 | `no-restart` | the artifact has a forward scan, and its machine cannot restart at the wide run's K (`req_k_reentry_sound`) | consumed | SPAN |
| 8 | `nothing-better` | the wide run's cheapest position that a byte search can find, at PAIR's price, is not in the lookbehind | consumed | SPAN |
| 9 | `holds` | the wide run still contains the consumed landmark, looked for **from its first consumed position on**: the consumed run as one stretch, or the picked necessary byte as an exact position | wide | SPAN |
| 10 | `landmark-out` | always | consumed | SPAN |

**What changed from rev 2, and why:**

- **Row 6 gained its last condition** (r277 F1). The attempt scan, used when a `^`, `\A` or `\G` can be reached inside the pattern, starts again at every position. On `(?<=key=).*d(?:$|^)` today's search looks for `d`, finds none and stops. With the wide run the kit drops that test, because `=` is rated rarer, and nothing ends the search.
  Loads on `key=ab ` at 2, 4 and 8 KiB: today 2,044, 4,095, 8,190; rev 2 2.1, 8.4, 33.5 million; now today's. The pattern then falls to row 7 and keeps today's C.
  On the ordinary scan, which reads the text once, the dropped test costs nothing of this kind.
- **SPAN avoids K199 and does not cure it:** `(?<=key=)[a-z]+[^#]*d(?:$|^)` is quadratic today through row 3, `landmark-free`, and stays so on the same C.
- **Row 8 is one rule, PAIR's, where it was two.** Rev 2 also refused a position that admits more bytes than the one searched today; the price now does that job and is less blunt. "That a byte search can find" means one byte, or two bytes that differ in one bit; the last such position wins a tie. Without those words a pair like `[=:]`, which no byte search serves, would
  win the row and buy only a longer compare (x1.05 to x1.14). The corpus gains two movers by it, `(?:(?<=xw)a|(?<=yw)b)cd`, which now searches for `w`, and `(?<=foo)(?i)bar`; it loses none. Among the lane's chosen lookbehinds 164 move where 144 did; the 20 are led by classes: `(?<=[àé]z)e` runs x0.05 to x0.22 and `(?<=(?i:ab))done` x0.29 to x0.98 on English and C source, up to x1.9 on a web log and x3.1 on random printable text.
- **Row 9 lost "with no landmark at all: yes".** Without a landmark the case is row 6's, or row 7's.

**What `holds` does not promise, and the kept test** (r277 F5, F10). `holds` keeps the landmark's bytes **compared**. It does not keep every byte that is **tested** today. `(?<=key=)on[a-z ]*,` needs a comma. Today the search tests for it, and on a text without one it ends at once; with the wide run the kit drops that test, x211 on such a text.
Cure: **the test is kept where it leads today.** When row 9 takes the wide run, and the set's cheapest byte is cheaper than the consumed run's searched position but not cheaper than the wide run's, the choice records that byte, and `req_pres_spans` states that one member as REQUIRED. The kit then tests it as it does any required byte. That is a fact pcrec states; the kit's code does not change.

| `(?<=key=)on[a-z ]*,`, loads at 2, 4, 8 KiB | today | without the kept test | with it |
|---|---|---|---|
| `key=on ` repeated, no comma | 2,044; 4,095; 8,190 | 2,058; 4,109; 8,204 | today's |
| `key=` repeated, at 8 KiB | 8,192 | 24,565 | 8,192 |

What it costs, on 60 of the 550 patterns that reach it among 2,240 generated lookbehinds, find-all:

| text | kept, over not kept | kept, over today | not kept, over today |
|---|---|---|---|
| English | x1.03, 12 slower, worst x1.11 | x0.11, 0 slower | in the evidence |
| C source | x1.00 | x0.23, 0 slower | in the evidence |
| web log | x1.00 | x0.28, 2 slower, worst x1.19 | in the evidence |
| JSON | x1.02, 5 slower, worst x1.26 | x0.26, 2 slower, worst x1.36 | in the evidence |
| synthetic log | x0.83 | x0.50, 0 slower | 12 slower, worst x8.4 |
| key=value lines | **x0.12** | x0.81, 0 slower | x6.6, 40 slower, worst x36.7 |

No corpus pattern reaches it, so its tests are named ones. Growth is linear on all, and no answer moves.

**Rows 1-4 are exactly RM.** So with the switch nothing moves: measured, 0 movers in byte and in utf8 with a table.

**Row 5, `no-rate`.** Without rates the pick is the last position, so a wider run hands the search a byte nobody chose. Without this row (M), on English-like text and utf8 without a table, `(?<=Content-Length: )\d` was x71 and
`(?<=foobar)\d*x` x11. *Which compiles reach it:* `-e utf8` before TABLE lands; `-fno-default-rate`; an encoding no block serves; and a named analysis when no bundle on its chain serves the encoding and the default does not either
or is switched off.

**Row 8 is an estimate.** It asks pcrec's own pick, `pcrec_run_scan_index`; the byte searched is the kit's choice (D157). A check counts the movers by `holds` whose emitted search is for a byte outside the lookbehind: 0 of 33
with a search site, in byte mode, on rev 2's prototype; pinned at 0, and re-read on the build now that both sides price a pair. There is no margin on the rates and none was measured. Trigger to add one: a timed cell where the two rates are
within x1.5 and the wide run loses.

**Row 10** keeps today's search on the note's witnesses: `(?<=the )e[0-9]{1,3}xqz`, `(?<=te)(?:z.|.z)`, `(?<=foobarbaz)x.{0,3}quux`, `(?<=qz)(?:a.|.a)`.

**Limit: long lookbehinds.** A run holds 32 positions and the lookbehind fills them first. From 32 bytes on (11 Thai or Japanese characters) no consumed position is left, so row 10 keeps today's search. Stated in the switch's tuning.md
section; test `(?<=[a-z]{33}q)ab`.

**Moved below src/gen:** `req_k_reentry_sound` becomes a facts-layer predicate over (K, machine), called by row 7 and by NEXT's `handoff-reentry` row. `pf_emit_handoff` **keeps** its hand-written test: it is the independent check
on the predicate, and an unprimed DFA has no other.

**Fact edges** (SPAN's, not RM's): `req_whole_run` gains `req_set` and `req_set_maxoff` in facts.def, for rows 6 and 9, and both rows read them through `pf_ask`, so that a denied fact is seen as denied. The prototype has neither.

**Off switch, public by D195:** `-fno-lookbehind-scan`, `PCREC_NO_LOOKBEHIND_SCAN`: row 4.

### What moves

**On the final prototype: 44 movers in byte mode** (38 by `holds`, 6 by `no-landmark`) **and 41 under utf8 with (b)** (35 and 6); 0 with the switch. The split below was read on rev 2's, which had the same patterns less two.

| | byte | utf8, (a) | utf8, (b) | utf8, no table |
|---|---:|---:|---:|---:|
| compiled patterns with a `(?` | 3,193 | 3,205 | 3,205 | 3,205 |
| movers | 42 | 40 | 39 | 0 |
| of them DFA / VM | 38 / 4 | 36 / 4 | 35 / 4 | 0 |
| by `holds` / by `no-landmark` | 36 / 6 | 34 / 6 | 33 / 6 | 0 |
| first searched byte changes | 29 | 26 | 25 | 0 |
| DFA movers that re-enter, before / after | 17 / 34 | 18 / 32 | 17 / 31 | 0 |
| lost a re-entry; engine or verdict changed | 0; 0 | 0; 0 | 0; 0 | 0; 0 |

Forced VM, in both encodings, and `-fno-req-handoff`: 0 movers. `--engine=vm -fprefilter`: 6, all by `no-landmark`.

**Answers:** every mover, and 156 chosen lookbehinds led by classes and non-ASCII letters, against libpcre2 at every start offset under byte, (a), (b) and the hybrids: 3.7 million cells, 0 differences, 0 newly growing.
3 patterns are refused by libpcre2.

**On the final prototype,** 3,796 patterns were asked (the corpus's with a `(?`, and chosen ones), 207 moved: 204 compared at every start offset, 999,732 cells, 292,000 matches, 0 differences; 3 refused by libpcre2.

The generated patterns add 118 movers in byte mode: 1.2 million cells, 0 differences, 0 growing.

**Growth, by row and by kind of scan** (r277 F1). A corpus census cannot clear a row of growth, and cells per row were not enough either: rev 2 had them and missed the attempt scan. `rowshape.py` takes each row on each kind of scan it can reach, 672 pattern-and-setting pairs on three crafted texts, loads at 2, 4 and 8 KiB:

| row | default, ordinary scan | default, attempt scan | no forward scan | hybrid |
|---|---|---|---|---|
| `one-run` | 12 | 1 | 6; forced VM 14 | ordinary 5, attempt 4 |
| `no-reentry` | not in the grid (`-fno-req-handoff`) | the same | forced VM 202 | cannot: it can re-enter |
| `landmark-free` | 28 | 37 | 34 | ordinary 26, attempt 26 |
| `denied`, `no-rate` | not in the grid: they give today's C | | | |
| `no-landmark` | 16 | **excluded by its condition** | 9 | ordinary 9 |
| `no-restart` | 14 | 72 | cannot: no scan to restart | ordinary 36, attempt 55 |
| `nothing-better` | 3 | 0 | 6 | 0 |
| `holds` | 28 | cannot: that machine is not primed, so `no-restart` comes first | 23 | cannot: the same |
| `landmark-out` | 0 | 0 | 3 | 0 |

(Counts are pattern-and-setting pairs, byte and utf8 together; four on the compound artifact are left out. A 0 is a cell this grid did not reach.)

**The final prototype adds no growth on any cell. Rev 2 grows newly on 26, all by row 6 on the attempt scan,** so the instrument sees the fault. `landmark-out` and `nothing-better` give today's C. Moves by `holds` cost up to x9 the loads on such texts (`(?<==)abcdefgh(\w)\1`) and stay linear. Some patterns are quadratic today and stay so, on the same C: K199's, a forced VM on r275's F1 shape, and VM patterns whose text holds the landmark throughout.

**Give-ups.** `(?<=therein)(?:[a-z ]|[a-z ][a-z ])*quux(\w)\1` on `quux#` and 40 `therein `: today 0 (no match, as libpcre2 with its limit raised); rev 1 -2, the step-limit error; rev 2 0. The same for
`(?<=token=)(?:[a-z= ]|[a-z= ][a-z= ])*path(\w)\1`. Both are named answer tests.

### Cost by regime

**The final prototype** (PAIR on both sides, the new rows 6 and 8, the kept test), against its own switch. Find-all, its movers and 15 everyday lookbehinds; the everyday list is not rev 2's, so these are a second sample and not a correction. This table was counted on 2026-12-22:

| text | byte: faster / slower, mean, worst | utf8 with (b): faster / slower, mean, worst |
|---|---|---|
| English | 47 / 0, x0.38, x1.00 | 46 / 0, x0.37, x1.00 |
| C source | 47 / 0, x0.42, x1.00 | 46 / 0, x0.41, x1.00 |
| web log | 44 / 3, x0.53, x2.34 `(?<=: )true` | 43 / 3, x0.52, x2.34 |
| synthetic log | 45 / 2, x0.26, x1.55 | 44 / 2, x0.24, x1.52 |
| JSON (a file of this repository) | 42 / 3, x0.50, x3.05 `(?<=price: )\d+` | 41 / 3, x0.50, x3.00 |
| key=value lines | 20 / 19, x0.55, x7.58 | 19 / 19, x0.55, x7.46 |
| random printable | 23 / 7, x0.70, x1.07 | 22 / 6, x0.71, x1.09 |
| random bytes | 25 / 3, x0.70, x1.08 | not valid UTF-8, not run |

These everyday patterns are not JSON lookbehinds. Of eight that are, seven run slower on such a file, x46 at worst (review r277 F2): `"` is 12.8% of it. `(?<="engine": ")vm` is a named timing cell for that reason (x46.9).

The tables below were counted on rev 2's prototype. The corpus movers added since are the two named above.

**Real files**, rev 2's count, find-all, the movers and 15 everyday lookbehinds fixed before the run:

| byte mode, first searched byte changes | movers (29): gain / even / lose | mean | everyday (11): gain / even / lose | mean | worst |
|---|---|---:|---|---:|---|
| English (this repo's guide) | 26 / 3 / 0 | x0.36 | 11 / 0 / 0 | x0.18 | x1.00 |
| C source | 26 / 3 / 0 | x0.35 | 11 / 0 / 0 | x0.32 | x1.00 |
| web log | 25 / 3 / 1 | x0.48 | 10 / 0 / 1 | x0.44 | x1.77 `(?<=item )done` |
| synthetic log | 26 / 3 / 0 | x0.18 | 10 / 0 / 1 | x0.15 | x1.55 `(?<=price: )\d+` |
| key=value lines | 11 / 4 / 14 | x0.45 | 3 / 0 / 8 | x0.87 | x7.58 `(?<=key=)[a-z]+` |
| random bytes | 11 / 16 / 2 | x0.63 | 6 / 5 / 0 | x0.79 | x1.08 |
| random printable | 9 / 13 / 7 | x0.67 | 6 / 4 / 1 | x0.74 | x1.07 |

Movers whose searched byte stays: none loses on any of these files; means x0.67 to x1.00.
The utf8 run under (b) reads the same on these files. On Russian and Japanese text, where Latin letters are rare, 15 of 25 movers lose a little (each under 0.1 instruction a byte), and `(?<=é)e` is x3.8 on Japanese.

**The losses where the byte changes have one cause:** the lookbehind's byte is commoner in that text than what follows it. `=` is 8.75% of the key=value file and 0.06% of the English one.

**Crafted texts**, a short unit repeated for 1 MiB, all five classes measured, byte mode / utf8 with (b):

| | text | patterns | gain | even | lose | median | worst |
|---|---|---:|---:|---:|---:|---:|---:|
| the byte changes | one 70-byte English sentence | 29 / 25 | 10 / 9 | 11 / 10 | 8 / 6 | 1.00 / 1.02 | 3.80 / 3.87 |
| | half of it the byte no longer searched | 28 / 24 | 27 / 23 | 1 / 1 | 0 / 0 | 0.01 / 0.01 | 1.00 / 1.00 |
| | half of it the byte newly searched (on nothing but that byte: about x400) | 29 / 25 | 0 / 0 | 1 / 1 | 28 / 24 | 193 / 198 | 204 / 209 |
| | the lookbehind, never what follows | 29 / 25 | 6 / 3 | 1 / 1 | 22 / 21 | 128 / 132 | 199 / 199 |
| | what follows, never the lookbehind | 28 / 24 | 23 / 22 | 4 / 1 | 1 / 1 | 0.01 / 0.01 | 5.02 / 5.02 |
| the byte stays | one 70-byte English sentence | 13 / 14 | 3 / 3 | 10 / 11 | 0 / 0 | 1.00 / 1.00 | 1.00 / 1.00 |
| | half of it the searched byte | 9 / 10 | 9 / 10 | 0 / 0 | 0 / 0 | 0.57 / 0.59 | 0.60 / 0.60 |
| | the lookbehind, never what follows | 9 / 10 | 8 / 9 | 0 / 0 | 1 / 1 | 0.57 / 0.59 | 1.14 / 1.27 |
| | what follows, never the lookbehind | 13 / 14 | 0 / 0 | 13 / 14 | 0 / 0 | 1.00 / 1.00 | 1.00 / 1.00 |

The sentence is rev 1's "English-like" text, and its x3.8 on `(?<=ab)(?i:cdef)` misled: it holds one `b` and no `f`. On real English that pattern is x0.45.

### Tests

A row's witness must get a different answer from the rows below it, or disabling the row shows nothing (F14).

| row | pattern | before | after |
|---|---|---|---|
| `denied` | `(?<=item )done -fno-lookbehind-scan` | today's stamps | the same |
| `no-rate` | `(?<=Content-Length: )\d` and `(?<=foobar)\d*x` under `-e utf8`; from TABLE on with `-fno-default-rate` | today's stamps | the same |
| | the same with a named analysis that serves byte only: needs no switch until TABLE lands | today's stamps | the same |
| `no-landmark` | `(?<=abc)\d --engine=vm -fprefilter` (a hybrid, so row 7 would refuse it) | no run | `616263[30-39]` |
| `no-landmark`, **the negative** | `(?<=key=).*d(?:$\|^)`: the attempt scan; row trace `no-restart`, and loads at 2, 4 and 8 KiB of `key=ab ` | today's | the same |
| `one-run` | any pattern without a lookbehind, by the row trace only: its answer is the same as every row's below it | | |
| `no-restart` | `(?<=z)ee*` (an unprimed DFA); `(?<=(zq))bar` (a hybrid) | today's run | the same |
| `nothing-better` | `(?<=foo)bar` | `626172` | the same |
| `nothing-better`, a pair no byte search finds | `(?<=[=:] )host` | `686f7374` | the same |
| `holds` | `(?<=item )done`, `((?<=qz)e)\1` | searches `d`, `e` | `m`, `z` |
| `holds`, by the price of a pair | `(?:(?<=xw)a\|(?<=yw)b)cd` | searches `c` | `w` |
| `holds`, the kept test | `(?<=key=)on[a-z ]*,` | tests `,` first | searches `=` and still tests `,`; loads on `key=on ` and `key=` as today |
| `holds`, the negative pair | `(?<=qx)a.{3}x` beside `(?<=qz)a.{3}x` | today's run | the same for both, by `landmark-out` |
| `landmark-out` | the four witnesses of row 10 | today's run | the same |

Named answer tests: the two give-ups. Named growth tests: `rowgrow.py`'s cells and `rowshape.py`'s grid, with `(?<=key=).*d(?:$|^)` first and then r275's four shapes.

**Reds, from running the suites on the prototype** (N passes each; the first five rows were run again on the final one):

| suite | what fails | cure |
|---|---|---|
| run_facts_checks `[facts-look]` | `(?<=foobar)\d*x` lists `666f6f626172`, expected none | new expectation; the old one moves to the switch. The comment above the table states the old rule |
| run_facts_checks `[facts-landctx]`: 3 rows of tests/lookaround/landctx_fixtures.tsv (`(?<=ab)c+`, `cd(?<=bcd)`, `(?:(?<=ab))+cd`), and through them its floor (19 of 22) and its planted copy | unit 4 states no context for a run that starts in the lookbehind (`not:k-neg`); its bytes are in the run now | the three rows take the switch, so the fixture keeps testing unit 4; three new rows state the default |
| run_prechecks `[5.12l]`, `(?<=ab)(?i:cdef)` | the check's own comment says no artifact restarts at K < 0 there | the arm it says is owed: at K < 0 the restart re-asks from the scan position less the size of K |
| test-memfn-deleg, 3 fails: `(?<=xy)abc+` in tests/memfn/c10_presence.tsv, and with it two of the check's own planted controls | the run starts at -2 | the row takes the switch, which gives the controls back; a new row states the default |
| test-lookaround, the blinded listings: 1 row of l1 (`(?<=nop)st`), 25 of l3 (24 on rev 2; the new one is A09, `(?<=foo)(?i)bar`) | the run now starts in the lookbehind | a re-judgement, below |
| not run, expected: the switch's own arm in test-axes | a new arm has no floor | a floor in `scripts/emit_sweep.py` (its pins of patterns that differ), read from the run |

Green on rev 2's prototype: test-rxtsource, test-encseam, test-findings, test-registry, run_startset_checks, run_vmhat_checks, run_dfahat_checks, run_decline_pins, run_product_emit, `l2_check`, run_offset_skip, run_encoding_checks, run_dfa_stamps (with RM's corrected guard; again on the final one); run_codegen_tests but for RM's `[SABAFTER]`; and r277's lists "Green on both" and "SPAN only, green".
**Not run on any SPAN prototype:** test-corpus, test-vm, test-prefilter, test-axes, mech, and every section neither list names. As for TABLE, a full `make test` and `make test-axes` on the prototype is the build's first step.

**The blinded listings** are re-judged, never re-pinned to suit: someone other than the builder checks each moved row against its specification column. In 22 of the 26 rows that column is empty or still true. In four it states
today's rule and SPAN breaks it: A06 `(?<=ab)cd` (`run:6364:0`), A09 `(?<=foo)(?i)bar`, A10 and A12 `(?<=é)x` (`nojoin`, all three). For those the contract changes first (facts_listing.md §4.1.2), and a blinded author derives the cells again from the new text.

| plant | must be caught by |
|---|---|
| each of rows 4 to 9 disabled, one at a time | its witness above |
| row 6 without its attempt-scan condition | its negative |
| row 8 looks at every position, not only those a byte search finds | `(?<=[=:] )host` |
| the kept test is not stated as required | `(?<=key=)on[a-z ]*,` on text without a comma, by loads |
| the kept test is stated on every member | the same pattern's presence row in c10_presence.tsv |
| row 5 moved below row 6 | `(?<=foobar)\d*x` without rates |
| `holds` looks in the whole wide run | the negative pair |
| the moved predicate returns true for an unprimed machine | `(?<=z)ee*`: `pf_emit_handoff`'s own test refuses the compile |
| the start is taken as hit instead of hit + the size of K | the answer check |

Re-aimed: S3455, S3480 and S3484 at rows 2 and 3 (S3484 shows again now that `no-scan` is gone); S3405 at the moved predicate. S1707 and S1712 are not at that predicate and need nothing unless their lines change.
S3481-S3483 stay on AHEAD, which still calls `rb_top_landmark_free`.
**Spec hunks:** facts_listing.md §4.1.2¶8 (which run is listed, and that it can depend on the machine) and ¶8e (new with unit 4: the contexts of such a run), tuning.md §2.41¶8a, §2.57 (its timed rows marked as older than SPAN), match_api.md §6.3.7¶6 and ¶10 (`REQ_RUN` and `REQ_HANDOFF` may begin in a lookbehind on a default compile), tuning.md §2.41¶1, and a new
axis section for the switch with its rows in §2 and §4 and the 32-byte limit.
**Abi:** none (D207): the stamps take values they already take under `--engine=vm`; the switch uses a never-used bit.
**Stop numbers:** 1 answer difference; 1 lost re-entry; 1 mover under the switch; 1 newly growing cell; fewer than 10 patterns whose first searched byte changes. Here: 0, 0, 0, 0; 29 on rev 2's prototype.

## Registering the two switches

A third is added if main rules one for PAIR. Each needs all of: the macro in lib/pcrec.h; a row in src/core/axes.def (else the CLI refuses the spelling); the bit in `PCREC_FLAGS_KNOWN`, src/core/internal.h (else it is masked off at intake and does nothing); its place in the strategy
mask of `rx_info.flags`, masked, since neither changes an answer; two rows in `emit_predicate_axes`, src/dump/axes_dump.c, on the model of `req-run-fold`; `AXES_PIN` in run_registry_tests.sh (317 on N; the new value is read from the run);
tests/ci/cloud_axes_shards.tsv, regenerated; lib/CLAUDE.md; a CHANGELOG line.

| axis | rows | the row that carries the bit |
|---|---|---|
| `default-rate` | `served`: the built-in default answers where no named analysis does; `none`: denied, or no block serves the encoding | `served` |
| `lookbehind-scan` | `wide`: the run may start in the lookbehind (rows 6 and 9); `consumed`: otherwise | `wide` |

## The note's twelve items

1. **Rows, order, "machine built".** RM's and SPAN's tables. "Built" means the forward machine has states, or the machines are final. The choice reads the engine verdict, the options, the two candidates, primed, the rates and the set facts. It runs once per attempt.
2. **Derived facts.** `req_byte`, `req_landmark_maxoff`, `run_pin` and `landmark_ctx` ask `req_whole_run` as today, so they follow. With SPAN, `req_whole_run` gains two edges in facts.def, `req_set` and `req_set_maxoff`, both from the same walk: no cycle.
3. **Refined census.** "What moves" and "Cost by regime". Lists: `cen_S4_*.tsv`, plus the two patterns named under row 8.
4. **Cost row.** `landmark-out`, to the consumed run. Comparing rates there is not built (D77); [L3-BYTE-LANDMARK-WIN] stays open and is its trigger.
5. **Class-led runs under utf8.** The run ends where the lookbehind ends, and a lookbehind ends on a character boundary, so for every true match hit + the size of K is a boundary. A false hit can land inside a character only if the position
   sets admit a byte mix no character has; `emit_req_landmark_move` then rounds up to the next boundary, which skips no start. Checked in the 156 patterns above.
6. **Against unit 4's filter.** Where the wide run is chosen its lookbehind positions are compared exactly. Unit 4 then states no context for the run, so what it would have checked **after** the run is no longer checked for the run; the set members keep theirs. Contexts filter and never prove
   (D198), so only speed can change; the counts above include it.
7. **Numbers, generator, switches.** TABLE's section and "Registering".
8. **Tests and NONE.** By TABLE's switch, or by a named analysis that does not serve the encoding.
9. **Regimes.** The verdict table. [L3-BYTE-LANDMARK-WIN]'s cell, `(?<=qz)(?:a.|.a)` on text full of `qz`, keeps today's C by row 10.
10. **Growth.** "Growth, by row and by kind of scan"; and every mover at n, 2n, 4n on four kinds of text.
11. **Spec hunks.** Per unit.
12. **The pre-scan's own guard** (`emit_unanchored`). A hybrid's machine is never primed, so row 7 keeps today's run on all 222 hybrids that reach it when the corpus is compiled with a forced prefilter. 23 take a run at K < 0: 17 by row 3, as today, and 6 by row 6 (none of the six is an attempt scan). All compile, because NEXT's row
    asks the same predicate and declines.

## Complexity

| walk or loop | bound in the pattern | bound in the subject |
|---|---|---|
| `rb_top`, twice | 2 x 2 rows x 32 positions | none |
| `holds` | 32 x 32 set comparisons | none |
| `no-landmark` | 256 bytes | none |
| `nothing-better`, and the kept test's compare | 32 positions x 256, twice | none |
| the generator | 155,000 code points, at development time | none |
| the emitted search | unchanged form; a hit costs at most 32 compared positions | linear, by the re-entry K192 fixed; checked by row and by kind of scan |

## Timing verdicts, fixed before the data

SPAN: before is the build with its switch set, after without. TABLE: the same with its own switch, so either way one binary and one difference, with PAIR on both sides. PAIR: with its switch if main rules one, else the build before it and the build with it. RM is not timed.
**A cell whose C differs in the findings stamp only is not timed.**

**Each cell's class is computed from its file before any timing.** O and N are the percent of the file's bytes in the set the first search looks for, before and after; where nothing is searched for, the set is all 256 bytes.

| class | condition, first match |
|---|---|
| same | the set is the same |
| pair | the set has more bytes after than before |
| new-dense / commoner | N above O, and N at least 5% / under 5% |
| old-dense / rarer | otherwise: O at least 5% and N at most a tenth of O / the rest |

| # | verdict | condition, first match |
|---|---|---|
| 1 | STOP | an answer differs |
| 2 | no verdict | the noise rule fails |
| 3 | no verdict | no old-dense, new-dense, real, random or population cell. A "real" cell is a **named** cell on a real file |
| 4 | STOP | a rarer or old-dense cell loses, or a same cell loses on a file that is not crafted: a loss the searched byte does not explain |
| 5 | STOP | fewer than half the old-dense cells gain x5 |
| 6 | STOP | the population's geometric mean is above x0.95 |
| 7 | to the owner, with every loss listed (O, N, ratio) | a cell loses by more than **1.5 times its counted ratio** |
| 8 | GO | otherwise |

- **Loses** means a ratio above 1.05. The counted ratio is the one from instruction counts, fixed in `cells3.txt` before the timing. A pair cell cannot give row 4; it can give row 7.
- **The drill** (`verdict3.py`): the design's own prediction ran first and gives row 8. Then 21 other constructed outcomes; together they reach all eight rows, and every one gave the row written beside it. One expectation was mine to correct: a single pair cell of x8.1 among two population cells moves the mean and gives row 6, so that outcome now has four more population cells.
- **Noise.** A cell is the median of 9 before/after pairs, the order alternating, at least 20 ms a run. Every file also gets three null cells, the same binary against itself. The run is good when at least **95% of the null cells lie within 0.97 to 1.03 and none outside 0.90 to 1.10**.
- **Re-reads.** A cell between 1.02 and 1.08, **and every cell that would give row 4**, is read once more with 27 pairs, and the second reading stands. No other cell is re-read.
- **Repeats.** A run without a verdict may be repeated twice. After the third the unit goes to main with the three null tables; no verdict is made from them. A run with a verdict is never repeated.
- **Not known:** the noise of this protocol on the quiet box. The two null limits are choices, not measurements. The first run's null cells are reported whichever way it goes.
- **Population** (row 6; never the named cells, or whoever picks them decides): TABLE, the 1,280 drawn words on their own language's file; SPAN, its movers and the 15 everyday patterns on the real files; PAIR, the 660 fresh caseless searches of `pairb.py`.

**Files.** `cells3.txt` lists all 47 with length, sha256 and address; a different hash voids the run. Nothing is taken from a working tree or from the box's own system files.

| files | address |
|---|---|
| English, C source, web log, synthetic log, JSON | `git show 98e1a5253:<path>`, cut as listed. The C source is a file SPAN edits, so only the named commit will do |
| 32 language texts | Common Voice, commit `bc5d2c4cc31f`, `server/data/<language>/sentence-collector.txt` (names tree `7a8ddd6eb`): the lines of `tables.py`, the even ones, 256 KiB. All 32 now have a hash. The text is not committed (D215 addendum 3) |
| key=value, random bytes, random printable | `spanreg.py`, seed 1221 |
| 7 crafted | the unit in quotes, repeated for 1 MiB |

**Named cells, SPAN.** The predicted ratios are counts on the final prototype. `/L` is one search per line.

| pattern | file | O to N, % | class | predicted |
|---|---|---|---|---:|
| `(?<=status=)failed` | English; web log | 1.52 to 0.06; 0.64 to 0.26 | rarer | 0.17; 0.49 |
| | key=value; key=value/L; `status=~` | 0.70 to 8.75, twice; 0 to 12.5 | new-dense | 3.41; 1.94; 50.7 |
| `(?<=key=)[a-z]+` | C source; key=value | 0.46 to 0.49; 0.36 to 8.75 | commoner; new-dense | 0.62; 7.58 |
| `(?<=item )done` | English; web log | 2.73 to 1.93; 0.75 to 1.62 | rarer; commoner | 0.80; 1.77 |
| `(?<=ab)c` | English; English/L; random printable | 3.35 to 0.95, twice; 1.05 to 1.05 | rarer; rarer; commoner | 0.43; 0.81; 1.06 |
| `(?<=\xc3\xa9a)bc` | random bytes | 0.37 to 0.40 | commoner | 1.08 |
| `(?<=abc)\d` | English; C source | 5.53 to 0.95; 4.20 to 0.88 | rarer | 0.16; 0.19 |
| **the same as a hybrid**, `--engine=vm -fprefilter` | English; C source | 100 to 0.95; 100 to 0.88 | old-dense | 0.08; 0.07 |
| `((?<=qz)e)\1` (VM) | English; `e~`; `z~` | 8.67 to 0.11; 50 to 0; 0 to 50 | old-dense; old-dense; new-dense | 0.02; under 0.01; 197 |
| `(?<=Content-Length: )\d` | C source; `Content-Length: ~` | 0.60; 5.88 | same | 0.73; 1.14 |
| `(?<="kind": ")compile`; `(?<="engine": ")vm` | JSON | 0.40 to 13.05; 0.02 to 13.05 | new-dense | 14.8; 46.9 |
| `(?<=: )true` | JSON; web log | 0.96 to 3.63; 0.54 to 1.77 | commoner | 2.62; 2.34 |
| `(?<=key=)on[a-z ]*,` (**the kept test**) | English; key=value; `key=on ` | 4.69 to 0.06; 1.57 to 8.75; 14.3 to 14.3 | rarer; new-dense; rarer | 0.07; 1.00; 1.00 |
| `(?<=foo)(?i)bar` | English | 1.01 to 1.52 | commoner | 0.86 |
| `(?<=(?i:ab))done` | web log; random printable | 0.75 to 0.92; 1.07 to 2.11 | pair | 1.92; 3.06 |
| utf8 with (b): `(?<=é)e` | French; Japanese; `é~` | 2.44 to 1.48; 0.00 to 0.44; 33.3 to 33.3 | rarer; commoner; rarer | 0.47; 3.63; 0.51 |
| utf8: `(?<=status=)failed` | key=value; German | 0.70 to 8.75; 1.21 to 0.00 | new-dense; rarer | 3.38; 0.14 |

**Named cells, TABLE** (b).

| pattern | file | O to N, % | class | predicted |
|---|---|---|---|---:|
| `(?<=é)e` | French; German; `e~`; `é~` | 11.3 to 2.44; 12.5 to 1.27; 50 to 0; 0 to 33.3 | rarer; rarer; old-dense; new-dense | 0.50; 0.23; 0.01; 277 |
| `café` | French; English | 1.48 to 0.67; 0.00 to 1.52 | rarer; commoner | 0.59; 8.41 |
| `Straße`; `porzuć` | German; Polish | 12.5 to 0.46; 0.47 to 4.49 | old-dense; commoner | 0.07; 5.26 |
| `Москва`; `ตลาด`; `日本語` | its own | unchanged | same | 1.00 each; timed only if the C differs beyond the stamp |
| `x86_64` | English; key=value | 0.02 to 0.51; 2.00 to 0.00 | commoner; rarer | 3.38; 0.10 |
| `second`; `foo[a-z]+bar`; the same /L | English | 2.73 to 3.35; 4.27 to 0.95 | commoner; rarer | 1.21; 0.33; 0.69 |
| `\b[a-z]{8}\b` (`HORS_MIN`) | English | 68.8, unchanged | same | 0.34 |
| `error` | key=value; random printable | unchanged | same | 1.00; 1.00 |
| `(?i)hallábamo`; `(?i)Beğendiği`; `(?i)pójdzie` (**one byte to a pair**) | Spanish; Turkish; Polish | 1.73 to 1.45; 4.30 to 3.66; 0.54 to 4.50 | pair | 1.61; 1.70; 8.11 |
| `(?i)panną`; `(?i)récupère` | Polish; French | unchanged | same | 1.00; 1.00 |

**Predicted verdicts, by running the table on the counts:** SPAN byte **row 8, GO** (318 population cells, 262 faster, 26 slower, mean x0.41); SPAN utf8 **row 8, GO** (400 cells, 264 and 27, x0.49). TABLE (b) **row 8, GO**, from its named cells above and rev 2's population (x0.74, 27 of 1,280 slower, each to a commoner byte); it was not run through the script as one set.
Closest to a STOP: row 4, on a rarer cell that a noisy reading puts above 1.05.

## Order of the build

Main holds unit 4 and the K192 fix first. Each unit is its own go.

1. **RM**, two commits. It can start now: it waits on nothing in this list below it.
2. **Recount gate** (r275 F19), before each later unit, on main's own tip: the census, `rowshape.py`, `giveup.py`, `ans.py` and `keep.py` on the prototypes. A mover count that differs from this text is explained before the build goes on.
3. **PAIR**, after main accepts the departure and files the kit request. The kit's change and pcrec's estimate land in one commit with their pins.
4. **SPAN.** First step: the full `make test` and `make test-axes` on the prototype. It reaches byte mode only until TABLE lands. Its `no-rate` tests use plain `-e utf8`.
5. **TABLE.** First step: the same, on the stand-in. It adds the switch to SPAN's `no-rate` tests, re-runs SPAN's census under utf8 (41 movers predicted), and times SPAN's utf8 cells.

4 and 5 can swap; SPAN's `no-rate` tests then use the switch from the start. PAIR goes before both, or one of them must be counted again. The go briefing lists RM's two commits and SPAN's move of `req_k_reentry_sound` as the answer-identical refactors (D191 addendum 2), and says
that TABLE's switch also changes `-e byte`, and that PAIR moves 15 byte-mode corpus patterns.

## Standing questions

- **Regime.** Counts, not times: throughput, mostly few matches, one box, one compiler. Dense texts flip the sign, as the tables show.
- **Independent control.** Answers: libpcre2. Growth: loads counted by a driver that shares nothing with the emitter, shown able to fail on r275's F1 and on r277's. The censuses share the compiler with what they count: they size a population and prove nothing about answers. The table's words and its texts are
  different lines of the same source, and neither enters the table.
- **What a check here cannot see.** The per-block check behind the ruled 30% called any continuation byte good, so it could not see the Thai loss. The property check cannot see a wrong share. The growth cells see the scan kinds in their table and no other. The corpus holds no pattern that reaches the kept test, so only named patterns guard it.
- **Regenerating the data.** The utf8 block moves on a new UCD version, a new constant, or an edit to the byte block's ASCII rows. Then the digest in every utf8 artifact's stamp moves, and the picks of about 900 corpus patterns. No abi event. SPAN's rows read the rates, so its utf8 movers move too.

## Questions for the owner

### Answered

- **`table-order`** (2026-12-21, D215 addendum 2): "lets go with b".
- **`dense-in-new-byte`** (2026-12-21, D186 addendum 4): "absolutely. We are only providing defaults. Users have the tools to analyze their subjects." It covers a loss explained by how common the new byte is in the text. It does not cover growth, another cause, or a moved answer.

What was asked was short in three places, and the record should have the right figures. On text of nothing but the new byte, either half is about **400 times** slower (rev 2 said 200 and 280, measured on text that was half that byte). On a real JSON file 7 of 8 everyday JSON lookbehinds run slower, the worst x46.
How often, for what rev 2 did not give: lookbehinds under `-e utf8`, 61 of 343 slower, mean x0.48; the table, 27 of 1,280 words slower, mean x0.74. The owner was told about the 400 and about JSON on 2026-12-21.

### Not yet asked: `pair-and-longer-compare`

*May a few searches get a little slower for reasons other than the one you accepted?*

You accepted that a search may lose on text full of the byte it newly looks for. Sorting the counted losses by cause left three kinds outside that answer. One is now cured. Two are left, and both are small.

1. **One letter traded for an upper and lower case pair.** `(?i)hallábamo` in Spanish text: today the search looks for the second byte of `á`, one byte. With the UTF-8 table it looks for `h` and `H`, which together are rarer (1.45% of the text against 1.73%). But looking for two bytes costs about twice as much as looking for one, so it runs 1.6 times slower.
   The compiler now counts a pair double, which removed most of these. Over 660 caseless words and phrases in 11 languages:

   | | slower | faster | average |
   |---|---:|---:|---:|
   | the table alone | 207 | 200 | x0.95 |
   | the table, pairs counted double | 80 | 146 | x0.87 |

   Of the 80, 37 are the kind you accepted. **43 are not:** in 36 the pair is no commoner in that text than the old byte, but is once it is counted double (x1.7 at worst); in 5 the new and the old are equally common (x1.7 at worst); in 2 the pair is rarer even counted double (x1.6 and x1.05), and I have no cause for those two.
2. **The same byte, a longer comparison.** `(?<=Content-Length: )\d` looks for the same byte before and after, but then compares the whole header name. On a text made of nothing but `Content-Length: ~` that costs x1.14, and x1.27 under `-e utf8`. No real file showed it: C source runs x0.73.

*Cured, nothing to decide.* `(?<=key=)on[a-z ]*,` needs a comma. The lookbehind change had dropped the early test for it, and a text without one took 211 times the work. The test now stays. It costs about 3% on English for the lookbehinds it applies to, and they still do a ninth of today's work there.

*For completeness.* Counting pairs double also moves 15 plain byte-mode patterns of our corpus. On three texts 32 of 57 runs are faster and 6 slower, `a[\18]b` x2.4 at worst, each because the new byte is commoner there. That is the kind you accepted, but you were not shown it for this change.

*Why not cure the 43 too.* The compiler works from general rates and does not see the text. In these the rates were a little wrong for that language. Counting a pair three or four times gains 2% on average and is a tuned number, not a count of anything.

*What a caller can do:* the same as before, a switch or their own rates.

*Leaning: yes to both.* For caseless searches the gains are about twice the losses in number, and the losses are under x1.8.

## Instruments

Paths inside the scripts point at each lane's scratch directory. Rev 3's, in `docs/dev/lanes/looklocdes3_evidence/`:

| file | does |
|---|---|
| `proto3.diff` | N to rev 3's prototype: RM, SPAN with row 6's condition, the price on both sides, row 8, the kept test (levers by environment) |
| `pair_rule.txt` | PAIR's two criteria, dated before their counts, with the results |
| `pair.py`, `pairb.py`, `psum.py`, `psumb.py`, `bymov.py`, `bymovb.py` | the pair counts on words, phrases and corpus movers |
| `keep.py`, `keepcost.py` | the kept test: who reaches it, loads, cost |
| `r8.py`, `r8b.py`, `fin.py` | row 8's forms; the final prototype on the texts |
| `ansgrow.py`, `growk.py`, `rowshape.py` | answers against libpcre2; growth by mover, by row and kind of scan |
| `tabmov.py` | TABLE's movers by stamp |
| `verdict3.py`, `cells3.py`, `cells3.txt` | the verdict table with its drill; the named cells, the files with sha256 and address, the predictions |
| `cpert_b.txt`, `suites3.txt` | §15 with its cure on (b); which suites ran on which stand-in |

Rev 2's, in `docs/dev/lanes/looklocdes2_evidence/`:

| file | does |
|---|---|
| `span2.diff`, `table2.diff` | the prototypes: N to SPAN rev 2 (RM inside; switch by environment), N to the stand-in table (a) |
| `mkflat.py` | both tables, from UCD, in integers |
| `tables_rule.txt` | the comparison rule, with its dated amendments |
| `tables.py`, `fa.c`, `tabsum.py`, `cvsum.py`, `tab_*.tsv` | the table counts and their summaries (`tables_result.txt`, `cvsum.txt`) |
| `regime.py`, `stamps.py`, `trans.py`, `dense10.py` | TABLE by regime; the stamps that move; the threshold flips |
| `corp.py`, `cen.py`, `cen_S4_*.tsv`, `sub.py`, `trap.py` | SPAN's movers by row; row 8's second half; the trap |
| `rmall.py`, `dead.py` | RM's identity over the whole corpus and over generated contradicting patterns (`ansdead.txt`: their answers) |
| `rowgrow.py`, `giveup.py`, `ans.py` | growth by row; the give-ups; answers and growth of the movers |
| `spanreg.py`, `reg.py`, `reg.c`, `regsum.py` | SPAN on real files; on crafted texts |
| `verdict2.py`, `cells.py`, `fl.c`, `cells.txt` | the verdict table and its drill; the named cells, their files and predictions |
| `sw.py`, `sw.txt`; `c_pert2.py`, `cpert2.txt` | TABLE's switch: today's C, identity, the note; §15 with its cure |
| `suites.txt` | which suites ran on which stand-in, and every red |

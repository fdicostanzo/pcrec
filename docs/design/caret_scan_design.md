# `^` on some branches, on the ordinary scan: design
STATUS: DRAFT rev 1 (lane caretdesign, 2026-12-24). No build before the owner has seen it (D228).
FROM: `caret_scan_arch.md` (ACCEPTED; "the note"), D228, D229. EVIDENCE: `docs/dev/lanes/caretdesign_evidence/` (`E4`; the note's `E2`, `E3` keep their names).
Numbers are instruction counts from this box on trial compilers, not times. Each names its probe `Q-n`; the commands are at the end.

## For the owner

**What changes.** A pattern with `^` on only some of its branches, such as `(?:^|\s)foo(?:\s|$)`, is searched today by trying a match at every position in turn.
It gets the search most other patterns have: one pass forward to where a match ends, then back to where it starts. The answers do not change.
Patterns with `^` in front of everything (`^abc`) and line starts (`(?m)^abc`) keep today's code to the byte.

**The gains.**

- On ordinary text the typical pattern of this kind does about 0.4 of today's work. A long ModSecurity rule does a third.
- Some searches whose time grows with the square of the text become linear. `(?:^|b)[a-c]+\d` on 16 KiB of `a`: from 1,074 million instructions to 131 thousand.
- A by-product for patterns you already have, with no `^` in them: `\bkey=[a-z]+[^#]*d\b` on 256 KiB with one match at the end goes from 4.5 million instructions to 25 thousand.
  Today the way back reads the whole text again, although the search had already jumped to `key=`.

**The losses.**

- Where most of the text lies inside matches, each match is read twice. `(?:^|,)[^,\n]*` on a CSV file does 1.8 times today's work; a text of nothing but blank lines, with `(?:^|\n)\s*(?:\n|$)`, 4.8 times.
- Where a pattern holds a fixed text and nearly every occurrence of it is a match, 1.5 to 2.5 times, however rare the matches are: today already jumps from one to the next.
- Over the 54 patterns of our lists that change, the worst text we found for each costs 1.27 times at the median and 3.0 times at most.
- The compiled code grows by about a tenth.

**The switch.** `-fno-one-pass-caret`, per pattern, brings today's search back exactly.

**Your exception is not needed any more.** You ruled that a pattern that today skips by a fixed text keeps today's search. The reason was one pattern that would have cost up to 288 times.
That cost came from the way back reading past the place the search had jumped to. We tried stopping it there: the 288 becomes 1.85, and none of 75 new patterns written to provoke the loss costs more than 2.7 times (24 of them cost more than 4 times without the stop, one 290).
So the design proposes no exception. If you want the ruling kept as written, it is one line, and 20 of the 54 patterns stay as they are.

**Before it lands** both searches are timed, a CSV text included, against limits written down in this document before any measurement.

**Question `jump-rule`, restated.** *With the way back stopped at the jump, may the patterns that skip by a fixed text move with the others?* Leaning: yes. The most they lose on the texts we tried is 2.7 times, inside what you were told (3.0, and 4.8 outside our lists), and the switch covers it.

## Goals

In order; the higher one wins a conflict.

1. **No answer moves.** For every caller: 0 differences against libpcre2, search and match-here, both encodings.
2. **No pattern outside the moved set gets slower.** For users who do not know this feature: the C of every pattern on the table's `no-anchor`, `gstart`, `pinned`, `one-byte-before` and `does-not-fit` rows is byte-identical in unit U-A; in unit U-F at most 1.05 times on ordinary text, timed.
3. **The moved patterns gain on ordinary text and are bounded elsewhere.** Median at most 0.70 of today's time on ordinary text; no cell over 4 times.
4. **`^` is one row, not a case.** For maintainers: no `if` about `^` outside the context row, the scan-choice table and the tree walk beside it.

**Not goals:** line starts (U-B, later); `\G`; start anchors on the character-stepped form; choosing the search from a sample of the user's text (D229's follow-up idea); faster find-all on dense matches.

## What this design changes in the note

The site map and the first units stand, with three exceptions, each forced by a trial.

| the note | here | why |
|---|---|---|
| units RM-1, RM-3, U-A | **U-F comes before them**: the nearer floor of the backward pass | it removes the reason for item 8's exception, and is right and useful without `^` |
| `line-start` asks for the NEWLINE; any other one-byte look-behind beside `^` goes to `ordinary` (r332 G6, "not run") | the row asks for ONE byte value, any; it is named `one-byte-before` | run now (Q-6): the newline-only test costs 53 to 297 times today at 8 KiB, on texts without that byte, in all four patterns tried |
| K199's pattern is the only one that loses by the jump | true of the corpus only: 24 of 75 new patterns lose over 4 times without U-F, `(?:^\|\s)foo[a-z]+[^#]*d` among them (195) | Q-4 |

## Unit U-F: the backward pass stops where the jump landed

### The rule

Today a search that jumps to a fixed text runs its forward pass from there (`handoff_position`, `pcrec_emit_req_byte_check`), and its backward pass down to where the caller asked (`search_from`).
**The backward pass's floor becomes `handoff_position`.** In `unanch_scan`, before `emit_reverse_block`, where the RECOVER row is `reverse-pass`, the body is the caller-facing one and `req_use` is the handoff with a bounded K:

    search_from = handoff_position;

The form is not new: `rev-end` and the landmark walk already write `search_from = revend_start;` and `search_from = lmwalk_start;`.

### Is it always right?

Yes, for the jump made at the ENTRY.

- The entry's claim (tuning.md §2.41¶1) is that no match begins in `[search_from, handoff_position)`. So a search from `handoff_position` gives the same answer as one from `search_from`: same end, same start.
- The backward pass, given an end and a floor, returns the leftmost start at or after that floor. It is right for every floor a caller may pass, and `handoff_position` is such a value: at or before the subject's end, and rounded to a character start under utf8 (§2.41¶8).
- What lies below the floor is still read where it must be: a look-behind's bytes through the RESOLVE phase, which goes to 0 from any floor. It does so today for every `startpos` above 0.
- Not touched: the VM hybrid's internal pre-filter. Its caller already starts it at the jump.

**The tempting next step is wrong.** The forward scan jumps AGAIN each time it is back in its start state (§2.41¶8a). Moving the floor to the last such landing would save more, and gives wrong starts:
`(?<=YZQW)(?:bYZQW)*[^b]`, a corpus pattern, on `b1bYZQWbYZQWYZQW`: libpcre2 (7,13), that trial (12,13). A match begun earlier can be in flight while the machine stands in its start state, because the start state's future already covers the rest of it.
The existing fact `s0-fresh` does not help: it says the STATE after a restart is right, not that no earlier start is alive. No fact we have says that, so the floor is the entry's jump and nothing nearer.
This leaves a cost: a text with an early false `key=` and the match far behind is read back to the false one. It is at most one read back per search, and Q-4's texts with a false hit in front or every 1 KiB stay under 1.4 times today.

### What it does to patterns without `^`

| | byte | utf8 | probe |
|---|---|---|---|
| corpus artifacts whose C changes (all: one added line) | 173 of 5,942 | 224 of 6,016 | Q-1 |
| answers against libpcre2 | 1,056,730 questions, 0 new differences | 1,371,718, 0 new | Q-2 |
| ordinary text, median (largest) | 1.00 (1.07) | 1.00 (1.03) | Q-3 |
| largest over all texts; patterns over 1.05 | 1.16; 5 | 1.11; 10 | Q-3 |
| object bytes, median (largest) | 1.00 (1.02) | 1.00 (1.05) | Q-3 |

- One pattern in each encoding differs from libpcre2 before and after: `a?(?:b){0,4}+a`, a recorded PCRE2 bug (upstream_issues.md).
- Two hostile families (Q-2). 237 patterns with an optional copy of the fixed text in front of the real one: 1,285,728 questions, 0 different. 288 patterns with the fixed text in a look-behind and again in a repeat: 1,534,444 questions, 0 different.
  The second is the one that can fail: on the last-landing floor 72 of its 288 patterns go red.
- The corpus suite on the trial with the `^` feature and the floor in: 122,606 cases pass, 0 fail (Q-9).
- The corpus census counts patterns the trial compiled with the `^` feature in, so it includes the moved patterns that hand off.
- The gain, 256 KiB with one match at the end (Q-5): `(?<=key=)[a-z]+[^#]*d(?:$|\b)` 6,775,384 to 25,189; `\s?foo[^#]*;` 1,860,081 to 25,060; `\d{4}-\d\d[^#]*z` 1,884,768 to 49,769. One of the ten cells, `[a-z]?error: [^#]*;` in utf8, only halves; not looked into.
- **The cost of up to 1.16:** its cause was not found. The first guess, one more value kept alive across the forward scan, is not it: with the assignment moved to the entry, where nothing extra stays alive in the source, the figures are the same (Q-3, `early`). So the place next to the backward pass is taken, and the timing judges the cost.

### The unit

- **Changes:** `unanch_scan`; one internal axis `rev-floor` (`PCREC_XAXIS`, the next key; `--harness=no-rev-floor`). A test lever and no public option: its risk is a wrong answer, not a slower one. A caller already has `-fno-req-handoff`, which removes the jump and the floor with it.
- **Gate:** a mover list: every corpus artifact whose C changes has `RX_DFA_START "reverse-pass"` and a number in `RX_REQ_HANDOFF`, and changes by that line. No `abi` step: program text (D207).
- **Spec:** tuning.md §2.41¶8 says today "the DFA's reverse pass keeps `startpos` as its lower bound". That sentence changes.
- **Checks:** (a) an `.rxt` file: `(?<=YZQW)(?:bYZQW)*[^b]`, `(?<=foobar)\d*x`, one row for each shape of the second hostile family, a match that begins exactly at the jump, one that begins K before the fixed text, utf8 with a multi-byte character in front, and a `startpos` above 0 on both sides of the jump. Expectations from libpcre2 (`tests/lib/p2gen.py`).
  (b) A growth check: `\bkey=[a-z]+[^#]*d\b`, one match at the end, 64 KiB against 256 KiB, reverse steps counted, must not grow. The lever's arm must grow, or the check is not looking.
- **Sabotage rows:** floor = last landing (red on `(?<=YZQW)...`); floor = `handoff_position + 1` (red on the match at the jump); assignment dropped (red on the growth check only: answers stay right, which is why (b) exists).
- **Size:** S.

If the timing refuses U-F, the feature goes back to D229 as written: see "The jump rule".

## Unit RM-1: two questions and a table

As in the note. Settled here:

- **Home:** `src/opt/scan_choice.c`, new: the table, its walk (the shared first-row walker) and the tree-level bound. The driver, the emitter, `compound.c` and selection ask downward.
- **The record:** the winning row, written once to `EngineFit` by the fork, read through `pcrec_scan_choice_of(cx)`.
- **Names:** `pcrec_bot_node`'s two askers become `pcrec_nfa_has_start_anchor` ("is there one?") and `pcrec_scan_choice_of` ("which scan?").
- Rows at this unit: `no-anchor`, `any-anchor`. **Gate:** byte identity, corpus and realistic list, both encodings.
- **Checks:** the binding ones the note lists (S1157, S3032, S306, S440), re-aimed where a line moves. New sabotage row: the first row answers for every pattern (the assertion on absent-before rows in a reverse machine goes red).
- **Size:** S-M.

## Unit RM-3: the split's admission asks the property

As in the note: the DFA was chosen; some but not every way to match passes a start anchor; the plain compile is not proven empty.

- **"Every way passes SOME start anchor"** is one new walk, `pcrec_start_anchor_all`, beside `pcrec_start_anchor`: the same recursion with one bit for `^`, `\A` and `\G` together. It is not the old walk's answer reread, because that keeps the two kinds apart and says "none" for `(?:^|\G)a+`.
- **Gate:** byte identity over the corpus, plus four hand patterns the corpus lacks, since its patterns never mix the two kinds: `(?:^|\G)a+` and `^a+|\Gb$` (the C of today; Q-7 shows the trial without the walk turns both into splits), `a\Gb`, `ab\A`.
- **Sabotage rows:** the new bit reads `pcrec_start_anchor` (red on `(?:^|\G)a+`); the proven-empty conjunct dropped (red on `ab\A`).
- **Size:** S.

## Unit U-A: the feature

### The table

First match. Rows two to six concern a pattern whose NFA holds a start anchor.

| row | asks | scan | deny |
|---|---|---|---|
| `no-anchor` | the NFA holds none | ordinary | - |
| `gstart` | the NFA holds a `\G` | attempt | - |
| `pinned` | every match begins at the start, or the caller asked for one attempt | one attempt | - |
| `one-byte-before` | every start after the first follows ONE byte value | attempt, with its jump to that byte | - |
| `does-not-fit` | the ladder says the ordinary scan's machines passed a limit | attempt | - |
| `ordinary` | the rest | ordinary | the switch |
| `denied` | always | attempt | cannot be denied |

`denied` is new against the note: the note wants the table to end in a row that cannot be denied, and `ordinary` is the row the switch denies. `does-not-fit` and the switch thus end in the same artifact, today's.

**Item 1, the test of `one-byte-before`.**

- *One byte value, any.* Today's attempt scan jumps from one such byte to the next (`mline_find_of`), whichever byte it is. A text without the byte costs today one `memchr`. The ordinary scan steps through it. Q-6, with the newline-only test:

  | pattern | largest at 8 KiB | at 256 KiB |
  |---|---|---|
  | `(?:^\|(?<=a))[a-c]+\d` | 238 | 306 |
  | `(?:^\|(?<=,))[^,\n]+;` | 60 | 74 |
  | `(?:^\|(?<= ))foo\w*` | 53 | 74 |
  | `(?:\A\|(?<=/))\.\.` | 297 | 411 |
- The price is that `(?:^|(?<=a))[a-c]+\d` stays quadratic, as it is today. It is the same trade as for `(?m)^a[^q]*q$`, and belongs to U-B with it. The corpus holds no such pattern: 0 of 5,942 artifacts move between the two tests.
- *An NFA question cannot replace the walk.* Selection asks before an NFA exists. If the table asked the NFA and selection the tree, a pattern on which the NFA saw more would be promised the ordinary scan and then sent to the attempt scan, with a look-behind only the ordinary scan can host: an internal error. One walk over the tree's leading factors serves both.

**Item 4, the tree-level bound.** `pcrec_scan_choice_bound(cx, root)` asks the same functions in the same order: `\G` in the tree, `pinned`, one attempt asked for, `one-byte-before`, the `does-not-fit` bit, the switch. It can differ from the table in one way only: an anchor that is in the tree and not in the NFA, such as `(?:\G){0}`.
There it says `attempt` where the table says `ordinary`. That is the allowed direction; today's answer is the same (six corpus patterns). A check compares the two on every compile: bound `ordinary` with a table row `attempt` is an internal error.

### Which machines take the row (item 5; S3, S4, S22)

- `ctx_rows[]` gains `present`: byte-stepped, every byte. On the character-stepped form the set is every character plus the two atoms of an undecodable byte; U-A keeps that form's refusal, so the row states its set there and no machine asks for it yet.
- **The bit is on the NFA:** `Nfa.lower.present`, set by the fork when the table answers `ordinary`. Not on `Ctx`: a machine's inputs are its NFA and its parameters, and the memo's key already compares a field of `Nfa.lower`. `entry_matches` compares this one too.
- Every machine built from such a pattern's NFA takes the row: forward, backward, match-here, the not-empty retry, a VM hybrid's pre-filter.
- `sides_of`: where the machine has the row, its atom answers "no character before"; otherwise the walk's own flag, as today. Backward, "absent on the upcoming side" stays false.

**The three readers of atom 0 (S5).** On these machines atom 0 means "no character". All three stay as they are:

| reader | answers | why it is right |
|---|---|---|
| `pcrec_dfa_needs_seed` | "varies" when the start of the text differs from any other place | the entry then reads the start table, which is right at every position |
| `pcrec_dfa_boundary_start` | "no": `s0` is atom 0's start | the entry uses `s0` at position 0 and the table elsewhere |
| `pcrec_dfa_interior_dead` | "not dead" as long as the start of the text can match | the safe side; the pair proof asks `s0` beside it, so a proven-empty pattern is still found |

`needs_seed` may say "varies" for a machine whose real characters all start alike. That costs one table load per call.

**The unneeded `#include <string.h>` (S7): it stays.** `need_string_h` says yes for every body on the ordinary route, the proven-empty ones included, and such bodies without `^` carry the line today.
Leaving it out for the new ones means a test about `^`; leaving it out for all moves artifacts this feature does not touch. The movers are named instead: 10 proven-empty in each encoding, and 21 splits in byte, 16 in utf8.

### When the machines do not fit (items 2, 3; S18)

Three rows in `fit_rungs[]`, on the model of `decline-product`: not degrading, so `--size-cap=refuse` does not skip them, and written as "retry with the scan-choice row denied". Each applies only to a pattern that moved.

| row | place | arrives on | artifact |
|---|---|---|---|
| `decline-one-pass` | directly after `size-term-trial`, before `decline-product` | a machine limit; a size limit too where `decline-product` would take it | any |
| `decline-one-pass-hybrid` | directly before `prefilter-collapse` | a size limit | a VM hybrid |
| `decline-one-pass-size` | directly before `decline-dfa-size` | a size limit | a DFA artifact |

- **Why three places.** At a machine limit every later row changes the engine, drops a pre-filter or refuses. At a size limit the two engines meet different rows.
  For a VM hybrid the first is `prefilter-collapse`, which swaps the exact pre-filter for a wider one and so can turn a search that answers into one that gives up. For a DFA artifact `drop-landmark-walk`, `drop-anchored` and `drop-premul` only shrink it, and come first.
- **Item 3, the smaller ordinary form or the attempt scan?** The smaller ordinary form. The one corpus pattern that gets there is the ModSecurity rule in utf8, which loses its separate match-here machine.
  Match-here in it still costs 213,113 instructions at 16 KiB against 606,286 today, and its search on ordinary text gains as in byte (the note, (d)).
- **What the trial did:** it asked from one spot in the driver, before `decline-product`, the two pre-filter rows for a machine limit, `decline-dfa-size`, `drop-prefilter` and `refuse`. It did not ask before `prefilter-collapse`. The build needs a witness for that row: a moved hybrid with a counted repeat and a lowered `--max-emit-bytes`.
- **The ladder starts again.** All three rows restore the options, internal keys and rung record of the first attempt, clear an armed late unroll, and add the switch's bit. A new `fresh` cell in `FitSets` says so; the restore is the one the late unroll already does. The next attempt is today's compile, byte for byte.
- **The stamp:** `<PREFIX>_ENGINE_SEL` keeps what today's compile says, because the artifact must be today's. The rung is in the trace and in `--list-axes` (axis `fallback`), and `<PREFIX>_DFA_SCAN "attempt"` shows the result.

### The switch (S20, item 6)

- **Name:** `-fno-one-pass-caret`, `PCREC_NO_ONE_PASS_CARET`. It names what the caller loses: `^` on some branches searched in one pass. "Attempt", "ordinary" and "scan choice" are our words.
- **A public bit, by [FLAG-DEMOTE]'s rule (D195):** the mechanism can be slower, so its deny is public. The bit is the first never-used position at landing (59 today). A freed position would need an `abi` step (D195 addendum 1). `pcrec_options.flags` already is the per-pattern option; nothing else is added.
- **No force twin.** The other rows of the table are there because the ordinary scan is wrong for them, too big or slower.
- **Class (tuning.md §1):** ENGINE-SELECTING, answers identical, masked out of `rx_info.flags` like the two others of its kind (§2.32, §2.57). Not give-up-preserving, in one direction: denied, `(?<=key=)[a-z]+[^#]*d(?:$|^)` runs on the VM and can give up where the default answers.
- **Beside `--engine=dfa`:** a pattern with `^` on some branches and a longer look-behind has a DFA only through the ordinary scan. By default `--engine=dfa` now ACCEPTS it (today it is refused: Q-7). With the switch it is refused as today, with today's message. The switch does not add a refusal to any pattern today's compiler takes.
  `tests/axes/run_axes.sh` runs one flag at a time, so its refusal list gains nothing; one CLI row pins the pair.
- **Beside `-fno-long-lookaround-dfa`:** both hold. That one removes the look-behind's DFA, so there is nothing left to move for such a pattern.
- **Dial:** no cell, not a rung (§5.4). The object grows by a median of 1.12 times (at most 1.62) in byte, 1.20 (2.05) in utf8, and the gain is speed; a size position may be asked for later with its own numbers.

### What the artifact says, and how a user learns of the switch

- **Nothing new is stamped.** `<PREFIX>_DFA_SCAN` and `rx_info.scan` already name the search: `"unanchored"` is the one-pass search, `"attempt"` tries positions. An added stamp would change every artifact and break U-A's own gate. `--list-axes` lists the table; the decision trace prints the row.
- **The guide,** `docs/guide/tuning-and-limits.md`, after "The `-f`/`-fno-` flag family". No compiler message ([COMPILE-HINTS] is not scheduled). Proposed text:

> ## A `^` on only some branches
>
> pcrec searches a pattern such as `(?:^|,)[^,\n]*` in one pass over the text: forward to the end of a match, then back to its start. That is much faster where matches are few. Where most of your text lies inside matches, each match is read twice, and trying one position after another can be faster.
>
> Rule of thumb: try `-fno-one-pass-caret` when
> - more than about a quarter of the text lies inside matches (every field of a CSV file, runs of blank lines), or
> - the pattern contains a fixed word and nearly every place that word occurs is a match.
>
> The generated file says which search it has: `<PREFIX>_DFA_SCAN "unanchored"` is the one-pass search, `"attempt"` the other; `rx_info.scan` says the same at run time. If the option does not change that line, it does not apply to your pattern. Measure both on your own text. The answers are the same.

**Where the rule of thumb comes from** (Q-8: instructions against today, by the share of the text inside matches):

| pattern, length of a match | 1 % | 10 % | 25 % | 50 % | 75 % | 100 % |
|---|---|---|---|---|---|---|
| `(?:^\|,)[^,\n.]*;`, 4 bytes | 0.35 | 0.62 | 0.90 | 1.26 | 1.59 | 1.89 |
| the same, 80 bytes | 0.31 | 0.41 | 0.58 | 0.94 | 1.41 | 2.27 |
| `(?:^\|\\\|)\d+`, 3 bytes | 0.33 | 0.59 | 0.96 | 1.46 | 1.86 | 2.19 |
| the same, 81 bytes | 0.31 | 0.40 | 0.57 | 0.94 | 1.45 | 2.22 |
| `(?:^\|\s)foo(?:\s\|$)`, 5 bytes | 2.04 | 2.42 | 2.52 | 2.52 | 2.52 | 2.52 |
| `(?:^\|\s)#\w+`, 5 bytes | 1.65 | 1.87 | 1.92 | 1.94 | 1.94 | 1.94 |

The even point is about 25 % for short matches and 50 % for long ones. For the last two there is none: today jumps from hit to hit, and in these texts every hit is a match. Where the word occurs without matching, the new search wins instead.
The timing below replaces these figures before the text is published.

### Gate, checks, sabotage

- **Gate, as the note states it:** byte identity on every row but `ordinary`; the exceptions are the `#include` movers named above. The movers: 54 patterns in each encoding, plus the splits that change inside (3 and 9). No `abi` step: no interface or scaffolding text changes (D207); a public bit is added, which is a line in CHANGELOG and lib/pcrec.h.
- **Near a limit:** the note's S18 witnesses, run on the trial with U-F in: each is today's artifact, except `(?:^|\s)\p{L}+\d` in utf8, which keeps the ordinary scan without its match-here machine and is refused by no option (Q-7).
- **Answers:** `E3/orc.py` becomes an opt-in check; a sample of its patterns lands as `.rxt` rows. It must stay able to fail: its control is the build without the one-attempt question, red on K199's pattern.
- **The corpus under the switch:** `make test-axes` picks the new flag up from `axes.def`.

| new sabotage row | what it breaks | caught by |
|---|---|---|
| `present` answers for atom 0 as well | `^` never holds | `.rxt`, `(?:^\|b)[a-c]+\d` at 0 |
| `sides_of` ignores the row | the backward pass misses the start of the text | the same, find-all |
| the memo's key without `present` | a denied retry gets the wrong machine | the S18 witness `^[ab]{14}a[ab]*c\|d` |
| the bound without the one-attempt question | match-here loses matches | `(?<=key=)[a-z]+[^#]*d(?:$\|^)` on `key=ad` at 4 |
| `one-byte-before` tests for the newline only | the jump is lost | stamp row: `(?:\A\|(?<=/))\.\.` must read `"attempt"` |
| each new ladder row removed | an engine, a pre-filter or a compile is lost | the S18 witnesses, one per effect |
| the ladder rows without `fresh` | the retry is not today's artifact | byte comparison with the switch's artifact |

- **Existing rows and pins that move:** the note's list (S1160 re-aimed; S3794, S4193, S341, S4022, S4428, S71; the 18 rows in `fit_rungs[]`, S238 first; `tests/core/start_readers.tsv`; the start-set manifests and the rxtsource counts).
- **Spec, same change:** a new tuning.md section for the switch and its row in §2¶4; §3's reading of `"attempt"`; limits.md §8.4's rung table; match_api.md and facts_listing.md where they say `^` is searched by attempts; cli.md's option list.
- **Size:** L. One lane for the row, table and ladder; the tests and spec in the same change.

## The jump rule (item 8, D229)

**With U-F in, no exception is needed.** The predicate the narrow answer asks for is "the jump's place is known and the backward pass would read below it". U-F makes that empty: where the place is known, it is the floor. What is measured, with U-F (Q-3, Q-4, Q-7):

| | without U-F | with U-F |
|---|---|---|
| K199's pattern, largest over all its texts, byte / utf8 | 288 / 119 | 1.85 / 2.18 |
| the 54 patterns, largest at 8 to 256 KiB, byte / utf8 | 288 / 119 | 3.00 / 3.00 |
| 75 new patterns on texts written for this loss, largest, byte / utf8 | 290 / 204 | 2.66 / 2.14 |
| of these, over 4 times | 24 / 24 | 0 / 0 |

The medians of the 54 do not move: 1.27 on the worst text and 0.38 on ordinary text in byte.
In utf8 K199's pattern still differs from today in one way: today gives up on a long text of near-matches, the new search answers.

**The rule, so that either answer is one line.** One table row above `ordinary`, `skips-to-text`, on the attempt scan. Its predicate is a fact: *today's search would hand a required text's place to its first attempt* (`req_use` for the attempt route is the handoff, K bounded). In the corpus that is 20 patterns in each encoding.

| the owner's answer to `jump-rule` | what is built |
|---|---|
| the others may move too (the leaning) | U-F; no row |
| the ruling as written | U-F, and the row `skips-to-text`: 34 patterns move and 20 stay |
| U-F is refused, by the timing or by him, and the answer is still "only where it reads everything back" | the row, for lack of a tested narrower fact: 20 stay |

The row costs something besides. The bound must ask the same fact, so K199's pattern stays on the VM and stays quadratic on near-matches, and `(?:^|\s)foo(?:\s|$)`, the example the owner was asked about, does not change.

## The timing that decides the landing

Written before any data. It runs in an owner-cleared window, through the box queue.

**Arms.** T0 main before U-F; T1 with U-F; T2 with U-F and U-A; T2n is T2 with the switch. Each twice over: the kit's vector forms off (the default) and on (`-fmemfn-simd`). The two sets are read and judged apart; landing needs the first.

**Cells.** Find-all over 256 KiB, except where a size is named.

| patterns | texts |
|---|---|
| the ModSecurity rule; `(?:^\|\s)foo(?:\s\|$)`; `(?:^\|\s)#\w+`; `(?:^\|[\s,;])(?:true\|false)(?:$\|[\s,;])`; `(?:^\|,)x`; `(^a\|b)c`; `(?:^\|/)\.\.(?:/\|$)`; `\x20*\|^x+` | ordinary: our own specification text, C source, a log file |
| the same eight | each one's worst text from `price54_byte.tsv` |
| `(?:^\|,)[^,\n]*`; `(?:^\|,)"[^"\n]*"` | a CSV file with short fields, one with quoted fields of about 80 bytes |
| `(?:^\|\n)\s*(?:\n\|$)` | blank lines; C source |
| `(?:^\|\\\|)\d+` | 5, 25, 50, 75 and 100 % of the text in matches, for the rule of thumb |
| `(?:^\|b)[a-c]+\d`; `(?<=key=)[a-z]+[^#]*d(?:$\|^)`; `(?:^\|\s)foo[a-z]+[^#]*d` | their quadratic text at 4 KiB; one match at the end |
| for U-F, T0 against T1: the five byte movers over 1.05 in Q-3, `\bkey=[a-z]+[^#]*d\b`, `\s?foo[^#]*;` | ordinary; dense hits; one match at the end |

**Method.** One pinned core; arms interleaved; 9 rounds; the median of the rounds' ratios. The C is built once per arm by the same gcc at `-O2`.

**Validity first.** The control shares nothing with the change: T0 built and linked a second time, in another place in the program. A cell counts if this pair lies within 0.97 to 1.03; otherwise it is run once more, then marked void. More than one void cell in ten voids the run.
Two known answers must come out: T2n has T0's search text and must lie within the same band (it also proves the switch reaches the code), and T0 over a text of twice the length must read 1.9 to 2.1.

**Verdict, first match.** A ratio is new time over T0's.

| # | if | then |
|---|---|---|
| 1 | the run is void | no verdict; run again |
| 2 | U-F: an ordinary cell over 1.05, or any cell over 1.10 | U-F does not land; back to this design. U-A does not land without it, unless with the row `skips-to-text` |
| 3 | U-F: a one-match-at-the-end cell over 0.20 | the same: it does not do what it is for |
| 4 | U-A: the blank-lines cell over 5.0, or any other cell over 4.0 | stop; to the owner with the numbers |
| 5 | U-A: the median over the ordinary cells above 0.70, or one of them over 1.25 | stop; to the owner: the gain he was told of is not there |
| 6 | U-A: the median of the patterns' worst cells over 1.5 | stop; to the owner: he was told 1.27 |
| 7 | a cell passes 4.0 only with the vector forms on | lands; that cell is reported and listed in the switch's spec section |
| 8 | otherwise | lands |

No limit is adjusted after the data. The guide's rule of thumb takes its two shares from the 5 to 100 % cells, wherever they fall.

## Order, and what is not in it

1. K242 and K243, their own fixes. K243 before U-A, because U-A adds splits.
2. **U-F** (S), then **RM-1** (S-M), **RM-3** (S), **U-A** (L). U-F is timed when it lands; U-A before it lands.
3. Later, each on its own event: the set of every character on the character-stepped form (six corpus patterns), after U-A; U-B with RM-4, on the owner's `line-start-go`. U-B's questions (the note's item 7) are handed on to its own design. U-B also takes the non-newline members of `one-byte-before`.

The note's "Corrected elsewhere at landing" list stands. With U-F, K199's entry adds that the pattern's cost on one match at the end is cured.

## The standing questions of docs/design

1. **Regime.** Relevant. Everything here is instructions, single calls and find-all on one box. A table walk and a jump to a computed label differ in time per instruction, so the ratios can shift either way; that is why the timing decides and not these figures. The cells most at risk are the 1.8 to 2.7 ones and U-F's 1.16.
2. **Independent control.** Relevant. Answers are held against libpcre2, which shares nothing with pcrec, and the check was seen to fail: the last-landing floor went red in both encodings. The first hostile family did not catch that floor and the corpus did; the second family was then written from the corpus witness, and does (72 of 288).
   Costs are held against today's compiler, which is what is being compared. The populations are counted by `census.population` (6,520 patterns); the 75 patterns of Q-4 were written by this lane to provoke the loss, and the review should write its own.
3. **What moves on regeneration.** Relevant. There is no calibrated number in the design: no threshold, no table of costs. `req_use` reads the byte-rate prior, so a new prior can change which patterns get U-F's line and, if it is built, the row `skips-to-text`. That moves program text and strategy pins; it is no `abi` event.

## Not run

- Any timing. `make test`. RM-3's new walk, the three ladder rows in the places given here (the trial asks from one spot in the driver), `Nfa.lower.present` (the trial keeps the bit on `Ctx`), the switch itself (the trial has a test variable), and the predicate of `skips-to-text` asked where the fork and selection stand (the count of 20 is read off today's stamps).
- `make test-axes`; the character-stepped form.

## Commands

`S` = the lane's scratch directory; OLD = the note's OLD; `cured` = the note's CURED; `entry` = `cured` + `E4/floor.patch` with `FLOOR_ENTRY=1`; `last` adds `FLOOR_LAST=1` (the refuted floor); `early` = `FLOOR_EARLY=1`; `nl` = `entry` with `LINE_NL=1` (the newline-only test). Outputs are in `E4/results/`.

| probe | command | output |
|---|---|---|
| Q-1 | `python3 E4/movers.py byte OUT cured entry last`, and `utf8` | `mov_byte.tsv`, `mov_utf8.tsv` |
| Q-2 | `python3 E3/orc.py cured entry ENC --file MOVERS ordinary`; `last` likewise; `python3 E4/fam.py` and `E4/fam2.py`, then the same on their patterns with `--n 200` | `orc_*.txt` |
| Q-3 | `python3 E3/price.py cured entry MOVERS ordinary OUT --enc ENC`; `OLD entry` on the note's drill with `--skip-split`; summed by `E3/psum.py` | `price_mov_*`, `price_early_*`, `price54_*`, `psum.txt` |
| Q-4 | `python3 E4/jump.py OUT OLD cured entry` (utf8: the same with `-e utf8`) | `jump.txt`, `jump_utf8.txt` |
| Q-5 | `python3 E4/probe.py cured entry` | `probe.txt` |
| Q-6 | `python3 E3/price.py OLD nl E4/nlpats.txt ordinary OUT`; `E3/orc.py` on the same (24,060 questions, 0 different); `E4/movers.py byte OUT entry nl` | `price_nl.tsv` |
| Q-7 | `python3 E3/witness.py OLD entry`; `OLD` and `entry` with `--engine=dfa` on K199's pattern | `witness_entry.txt` |
| Q-8 | `python3 E4/share.py OLD entry` | `share.txt` |
| Q-9 | in the trial tree: `FLOOR_ENTRY=1 PROCS=3 bash tests/harness/run.sh` | quoted above |

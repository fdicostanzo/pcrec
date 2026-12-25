# r356 capdesign2-design: one-critic re-check of fixcap_design.md at 85489f261 (build tree: main 0dbf6dbb9)

One critic, all lenses. TRIAL = main's src plus trial2.patch, rebuilt here (`src cli lib shared memfn` equal the design's base e9732fa00). `S` below = `CAPMODE=splitb trial/build/pcrec -p rx --features all`; today = the same without CAPMODE. Scratch: this directory, `run/`. Costs are instructions or bytes, never time.

**Verdict: no wrong answer found. U4a, U4b and U4c may be built after text fixes. U4d may NOT be built as written: F1 refuses ordinary patterns that compile today.**

## Findings
**F1 HIGH, CONFIRMED (4.1 condition 3, 4.2, 4.3). The split is decided before the fact it needs exists.** 4.2 writes the search's engine once in `pcrec_select_engine`; whether the prefilter is count-collapsed is decided later, by T3 (`pflw_walk`, compile.c), after the exact lowering is picked. T2 (`pf_admits[]`), which 4.1 names, does not hold it. So 4.3's assertion fires on user input.
- `S -e utf8 --pattern '(\p{L}{4})x'`: today exit 0; TRIAL exit 1 "internal error: the split's scan is not exact". Same: `^(\p{L}{3})$`, `(\p{L}{3}\p{N}{3})`, `(\w{30})\p{L}{10}` (utf8, default flags, the size-cap retry), and `x([a-z]{3})y -fprefilter-collapse`. No census pattern reaches it.
- A fix tried on a private tree (`fix/`): split only where `cx->collapse_reason == CR_NONE` and `-fprefilter-collapse` is not given. All five compile again, with today's search form; three are byte-equal to today's, two differ (F3).
Disposition: FIX-NOW (text of 4.1 and 4.2: name T3 and the retry state), plus these patterns as U4d witnesses.

**F2 MEDIUM, CONFIRMED (4.5). Three observable values are wrong or move, against "unchanged".** Census of every `#define` and every `rx_info` field on the 463 (`run/st.py`; the lane's classes.py reads 12 macros and no field):
- `rx_info.match_form`: NULL -> `"unwrapped"` or `"search-filter"` on **463 of 463**. It describes match-here, which is the VM's; match_api.md 6¶11 and tuning.md 3.1¶2 promise NULL. `emit_info_def` asks for the caller. `run_anchored_match.sh` section 5 would go red and is not in 4.7's list.
- `RX_VM_RESEED` moves on 22 and `RX_VM_PRUNE_CEILING` on 2 (`((?<=xa)b|(?<=b)[bc]){2}d`: "subject-end" -> "prefilter-window"). Both describe a VM search that no longer exists. The spec needs a value or a sentence.
- Also not listed: `RX_REQ_WHY` 57, `RX_REQ_HANDOFF` 49, `RX_END_WINDOW` 30, `RX_REQ_RUN` 20. These follow the search and are right.
Disposition: FIX-NOW (4.5 rows; the sabotage "the caller reads the search's engine" should be caught by `match_form`).

**F3 MEDIUM, CONFIRMED (G3). Artifacts that are NOT split move too.** The attempt is made with the product lowering; when that is declined, the retry gives today's code with other stamps. `S --pattern '(foo)(?=.{0,20}bar)'`: `RX_ENGINE_SEL` "selected" -> "declined-lookaround-dfa", `RX_ENGINE_WHY` -> "lookaround DFA: 16386 cells > budget 16384". Also `(a)(?=.{100}b)`, `(a)(?<!q.{0,12}a)c`, utf8 `(\w)(?=.{0,20}é)`. After F1's fix the size-cap retry also records the split attempt's byte count (`(\p{L}{3}\p{N}{3})`: 1374249 -> 1373236).
Disposition: FIX-NOW (text): either allow these movers by name in the manifest and in 3.2, or take the decline without recording it. 4.2 must also name the `Ctx.product.dfa` latch, which the trial changes and the design does not mention.

**F4 MEDIUM, CONFIRMED (question 1). Readers the design does not name.** Grep of main: 35 calls of `cand_finish_of` in 28 functions (the design says "about 35", unnamed) and the direct readers of `chosen`. "Which asker":
| asks about | readers |
|---|---|
| the caller at a position | `dfa_match_of`, `emit_info_def` (match_form), half of `cand_path_of`, `emit_iter.c`'s two retry rows (named) |
| BOTH | `pcrec_cand_finish_needs`: it decides whether the anchored machine is built. Read as "the caller" it would lose the window search and the landmark walk, which need that machine |
| neither: "is this body the public entry?" | `emit_search_head` (start-position guard), `emit_orientation_block` (comments). TRIAL writes the utf8 guard twice, and once inside the body `_next` runs, which [FINDALL-NEXT] keeps free of it (`x(é+)y`) |
| the search | the other `cand_finish_of` callers; `cc_finisher` (known.c), `lc_finisher` (lmwalk.c) |
| `chosen` read directly, NOT named | search, still answering "VM" in TRIAL: `req_route_one_attempt`, `req_handoff_applies`, `fit_premul_applies`, `fit_collapse_applies`, `pfc_wanted`; `cand_path_of`'s MVM bit (match-here, right as it is); memo keys `lm_key_holds`, `cover_key_holds` (key on `chosen` alone); `fit_prefilter_applies`, `fit_decline_dfa_applies`, `dfa_was_engine` (retry ladder, must state what a split falls back to); `PcrecPartFacts.dfa`, `a1_attempt_all` (right as they are) |
Disposition: FIX-NOW: put this table in 4.2, with the third question as its own reader.

**F5 MEDIUM, CONFIRMED (5.1 "no pattern grows"; page, size row "none"). True of the 471, not of the rule.** gcc -O2 object bytes, today -> split: `(a[bc]{6})(?=(?:x|yz){1,40}q)` 10,172 -> 49,561 (**x4.87**); `(foo)(?=.{0,10}bar)(?!.{0,10}baz)` 6,293 -> 15,567 (x2.47); `([ab]*a[ab]{9})c` 18,803 -> 30,812 (x1.64). The `--no-captures` twins are larger still (85,170 for the first). Causes: exact lookaround machine, landmark walk.
Disposition: FIX-NOW (one line on the page and in 5.2). A size rule is not asked for: no user pattern is known to need it.

**F6 MEDIUM, CONFIRMED (section 6, made-up results, `run/rule.py`, 12 patterns a cell).**
| result | rule says | right? |
|---|---|---|
| all equal | passes, 95 to 100 % of windows | yes |
| class 3 % slower | SLOWER at 0.5 % and 2 % noise per pattern; at 4 % noise 41 % of windows pass | only when quiet: say what loss a cell can see, and let a floor above 3 % decide nothing |
| a bad launch in TWIN2 / in SPLIT | row 0 / not confirmed by the re-run | yes |
| one pattern x3, the class at 0.79 | **passes** (also with two patterns at x3) | **no**: "every pattern above 1.2" is reported, "never a verdict", so a x3 loss lands unseen by the owner, whose rule is that no kind of use gets slower |
Disposition: FIX-NOW: a pattern above 1.2, confirmed in the re-run, goes to the owner by row 2. Also: the class counts include the bench's 10, so the table sums to 481 with the 11 untimed, not 471.

**F7 LOW. Units.** (a) U4a's gate is byte identity with both askers answering alike, so a reader given the wrong asker passes U4a and shows only in U4d; say so, and let F4's table be the review item. (b) U4a's re-run list omits S190 and S4538, anchored on the fill or its call. (c) `RX_VM_SEARCH` is a new decision stamp, the trigger of register row 7a; section 8 defers 7a to the later stage. (d) 4.3 "exactly as the twin has it": 3 of 463 differ (`(a+?c)`: twin landmark walk, split unanchored). DOC.
**F8 LOW. The page.** Question 2 calls all six "strings of wide character classes"; two are `(?<g>\b\w)(?&g)*` and `(\w+?(?:\b|))`, and the ordinary `(\w)\b` (x2.42) is only in 5.2. Say "and a single wide class at a word edge". "All five `--tune` positions give the same picture" hides search x1.29 at +1 and +2, against the table's 14 %. FIX-NOW (text).

## Readiness
- **U4a: GO** after F4's table and F7(a, b). Row 54 exists with this trigger; the gate fails on S1135's shape by design; separable.
- **U4b: GO.** The refusal it removes was run on `deliver_zerocall.rxtin`; witnesses exist in the tree; needs nothing from U4a or U4c.
- **U4c: GO.** The refusals of 3.3 (UCP boundary), `(a)b&(c|a)b` and `--engine=dfa '(a)b'` were run on main and are as described; witnesses can fail; no mover.
- **U4d: NO GO** until F1, F2, F3 and F6 are in the text.

## Probed and found sound
- **Answers** (`run/myfz.py`, `myfz2.py`, `mydrv.c`; my grammar, heavy in lookarounds, and a UCP mode, byte and utf8): 2,560 patterns, 2,423 of them split, 791 with a lookaround, 560 UCP; 3,039,034 texts, 83,069,696 calls, 3,923,341 matches against libpcre2: **0 wrong**. Calls: search at every start, `_search_in` with zero-size buffers, search with a NULL span array, match-here, find-all with and without zero-size buffers; 2,704,942 starts inside a character all refused. 1,290 patterns matched no text.
- **The test can fail**: the erased lowering planted gives 42,643 wrong calls, an end off by one in group 2 gives 2,732 (`plant/`). One run also reported errors on 27 UCP patterns: all 27 are unsplit VM artifacts giving up on the zero buffers, so I filtered to split ones and ran again.
- **Not-empty retry**: cannot arise on a split artifact (nullable patterns are not split). The library has no other match-time option.
- **51 flags x 19 patterns**, exit codes: the only new refusals are F1's.
- **Page numbers** recomputed from results/: all six table rows, 471/406/877, 4.9 -> 3.3 MB, the 44 patterns: equal. Machine time and the 1/3 false-alarm figure: arithmetic right. Questions 1 and 3 are fair to both answers.
- Not checked: section 7's table (r354 did), the 921's reasons, the `&` model, any time; no suite was run.

## Rulings (main, 2026-12-24)

- F1, F2, F4, F5, F6, F8 FIX-NOW as proposed (text); F7 with them. F1: the split is decided where the last fact it needs exists, not guarded by an assertion a user can reach. F2: `match_form` stays NULL on a split artifact; the two reseed stamps get a sentence.
- F3: goal G3 stands. An artifact that is not split carries today's stamps; a declined split is not recorded on it (`RX_VM_SEARCH "vm"` says enough). No mover by name.
- F6: a pattern above 1.2 that its re-run confirms goes to the owner.
- Units: U4a, U4b, U4c READY once the text is in; U4d after its text is checked again by main. The build waits for the owner's `captures-build-go`.

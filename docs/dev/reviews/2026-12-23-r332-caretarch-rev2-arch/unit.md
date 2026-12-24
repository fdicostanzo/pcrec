# unit, r332 caretarch-rev2

## Status of prior ids

- **F2 FIXED.** "On a character-stepped machine: every code point, and the two atoms of a byte that decodes to none"; "U-A does not lift the refusal". Checked: CARET_ISL=1, 10 (*UCP) patterns refused today, 33,274 questions with non-ASCII text, 0 different.
- **F5 PARTLY.** S18, the `does-not-fit` row and "asked before any rung that leaves the DFA" are there and work for the state and atom limits. Patterns still go DFA to VM at default options through another rung (UNIT-1), VM hybrids lose their prefilter (UNIT-2), and accepted patterns are refused under a public option (UNIT-3).
- **F6 PARTLY.** The wording is right ("some but not every way to match passes `^`, `\A` or `\G`"; witnesses 36 / 37 and `a\Gb`, `ab\A`), but no walk in the tree answers it for a mix of `^` and `\G`, and the trial gets it wrong (UNIT-4).
- **F14 FIXED.** "It is asked of the NFA"; "S13 is not in it". The two patterns of my population with an anchor in the pattern and a `{0}` are byte-identical with the remodels alone.
- **F15 FIXED.** "`pinned` reads the property ... not the fact"; "The walk may miss a pinned pattern; it never calls an unpinned one pinned" is the one-way implication asked for.
- **F24 PARTLY.** Binding checks are now listed per unit and all 14 named rows exist; none is listed for S18 (UNIT-6).
- **F25 FIXED** by the withdrawal of RM-2: no attempt machine takes the row, so no bound is re-derived.

## Findings

Commands: `R/unit/gen.py 620 7331 > p.txt` (odd lines byte, even lines utf8); `R/unit/run.py LIST ENC OUT MODES` compiles; `R/unit/sum.py` compares; `R/unit/orc2.py` asks libpcre2. Every number below is from R/unit/*.tsv or was printed by those scripts.

### UNIT-1. CONFIRMED. Speed. Patterns go from the DFA to the VM at default options, and become quadratic
- Note: rev2.md:20 "**No pattern goes from the DFA to the VM by this feature.**"; the gate at :202 says the same.
- Observed (R/unit/lk.tsv, byte, no options): `(?:^|a)(?=[ab]{10}\d)\w+z`, `(?:^|a)(?=[ab]{12}\d)\w+z`, `(?:^|a)(?![ab]{10}\d)\w+z`, `(?:^|a)(?=.{8}x)[ab]{8}\w+z`: OLD `dfa/attempt`, NEW `vm/unanchored`, trace `ordinary>ordinary`, no CARETRUNG line. 4 of 21 hand-made look-ahead patterns.
- Cost of the first, `x` + `aabbabaabbaq` repeated + `1z`, find-all (cmp2.sh, 0 different answers): 4 KB 197,400 to 108,700,776 instructions; 16 KB 789,524 to 1,730,804,131. 2,192 times today, and quadratic where today is linear.
- Cause: the ladder has a rung BEFORE the ones the trial intercepts. `decline-product` (`FIT_DECLINE_PRODUCT`, src/core/compile.c:1711) answers an overflow or a size failure of a DFA that hosts a lookaround by denying the lookaround DFA, and the retry is a VM compile. The trial lists only `FIT_SEL1_COLLAPSE`, `FIT_SEL1_DROP`, `FIT_DECLINE_DFA`. S18's words "before any rung that leaves the DFA" do cover it if a reader knows the retry leaves the DFA; its evidence ("None goes the other way", :114) is a corpus count with 0 look-ahead witnesses of this kind.
- Fix: "S18's rung is asked before `decline-product` too (its retry is a VM compile); witness `(?:^|a)(?=[ab]{10}\d)\w+z` stays on the DFA."

### UNIT-2. CONFIRMED. Answer (a give-up) and speed. VM hybrids in utf8 lose the attempt prefilter, and some now give up
- Observed (R/unit/lk8.tsv, `-e utf8`, no options): 7 of 10 hand patterns go from `vm/attempt` to a VM with NO prefilter, among them the plain `(?:^|\s)(\p{L}+)\d\p{L}+`. NEW stamps `RX_VM_PREFILTER_WHY "size cap retry, hybrid 1223016 > 1000000"`; OLD keeps its prefilter.
- Give-up: the same pattern on a run of `a`, `rx_search` from 0: OLD returns 0 (no match) at every length to 16,000; NEW returns -3 (`PCREC_ERR_FRAMES`) from 2,300 bytes up (R/unit/rc.py). Also `(?:^|\s)(?>\p{L}+x|\p{N}+)\p{Lu}` and `(?:^|\s)(\p{Ll}+)(\p{N}+|\p{Lu})\p{L}+`. Speed on plain words, 16 KB: 522,507 to 2,727,543 instructions (5.2 times).
- The gate cannot see it: the pattern is on the VM before and after, so "no pattern goes from the DFA to the VM" holds; the oracle texts are at most about 35 bytes, so no give-up is reached.
- Fix: "U-A's gate also says that no VM artifact loses its prefilter and no search that answers today gives up; S18's rung is asked before `drop-prefilter`; witness `(?:^|\s)(\p{L}+)\d\p{L}+` in utf8."

### UNIT-3. CONFIRMED. Answer (a refusal). Accepted today, refused by NEW, under the public `--size-cap=refuse`
- Observed (R/unit/ms2.tsv, `-e utf8 --size-cap=refuse`): `(?:^|\s)\p{L}+\d`, `(?:^|[^\p{L}])\p{Lu}\p{Ll}+x`, `^\p{L}+\d|\p{N}+x`, `(?i)(?:^|,)\p{L}+-\p{L}+` and the ModSecurity rule compile with OLD and are refused by NEW. The same five are refused with `--tune=max-speed` added.
- At default options four of those five hit the size ladder and do not get the match-here machine K238 needs (R/unit/ms1.tsv: `search-filter` before and after), the short `(?:^|\s)\p{L}+\d` among them. Item 3 (:249) calls it "one corpus pattern in utf8": it is any `\p{L}+` beside a `^` arm.
- The note names `--engine=dfa` (item 2, confirmed here on `(?:^|a)[ab]{13}\d\w+\W`) and not this option.
- Fix: "No pattern accepted today is refused under any public option: under `--size-cap=refuse`, as under `--engine=dfa`, the ordinary scan's size failure falls back to the attempt scan; witness `(?:^|\s)\p{L}+\d` in utf8."

### UNIT-4. CONFIRMED. Design, size. RM-3 as tried is not a no-mover: every mix of `^` and `\G` becomes a split
- Note: :190 "Each moves no emitted byte"; "0 of 6,520 patterns differ in either encoding".
- Observed, CARET_ROW=0 against OLD: 4 of my 620 patterns, and 10 of 36 written for RM-3 (R/unit/rm3.tsv), go from one attempt to a split: `^[^a]$|\Gx*`, `(?:^|\G)a+`, `\Ga+|\Ab+`, `(?:\A|\G)[a-c]+\d`, `^a+|\Gb$`, `(?i)^ab+|\Gcd+`. With the row on they are on `gstart`, so gate (2), byte identity of the kept rows, breaks as well. Answers stay right (16,732 questions, 0 different). Cost of the first: 17,401 to 19,579 bytes of C, 160,436 to 164,446 instructions at 2 KB: a split that buys nothing, since the pattern already ran one attempt.
- Cause: the note's words are right (every way DOES pass one of the three), but the walk it leans on, `pcrec_start_anchor`, intersects two separate bits, so `^x|\Gy` answers NONE, the same as "a free arm exists". The trial reads that NONE as "not every way". The corpus holds no such pattern: its only four with both anchors are `\A\Gx`, `(?m)^a|\Gb`, `\Ga|(?m)^b`, `(?m)^\Ga`.
- **This is the wrong build that passes every gate as written:** the trial itself. 0 of 6,520 differ, all 36 and 37 split witnesses keep, both controls hold, and it is wrong.
- Fix: "A1's walk answers 'every way passes SOME start anchor' as its own bit, which `pcrec_start_anchor`'s NONE does not give; controls `^a+|\Gb$` and `(?:^|\G)a+` stay one attempt."

### UNIT-5. CONFIRMED. Design. Nothing in U-A's gate fails if S18's fallback is left out
- The corpus column for `does-not-fit` is `0 / 0` (:107). The gate counts corpus patterns and "Witnesses for S19" (:205) names none for S18. So a second wrong build, U-A with no fallback rung at all, passes every gate as written. CARET_FIT=0 is that build: `^[ab]{14}a[ab]*c|d` and `^\w{16}\d\w*:|d$` both compile to `vm/unanchored` (R/unit/nf.tsv).
- Fix: "Witnesses for S18, each byte-identical to today: `^[ab]{14}a[ab]*c|d` (states), `^z|(?<=[bdfhjlnp])1|(?<=[cdghklop])2|(?<=[efghmnop])3|(?<=[i-p])4` (atoms), and one for each limit in UNIT-1 to UNIT-3."

### UNIT-6. CONFIRMED by reading (anchor_map.py). Maintenance. Binding checks missing for S18, and one named item is not a check
- S18 adds a row to `fit_rungs[]`. `anchor_map.py --tree R/T0 src/core/compile.c:1686-1760` lists 19 anchors of 18 rows there; the note's U-A list (:204) has none. S238 counts 7 copies of one cells line, so a new row that carries that line makes the count 8. UNIT-1's fix also touches the `decline-product` rows S4425 to S4442.
- S4's edit rewrites `sd.left_abs  = m->reverse ? false : bot_ok;`, which is S1160's SAB_BEFORE. The note says its verdict flips; its anchor also goes stale, so it needs a re-aim and not only a new EXPECT. Its REACH pattern `(?m)^a|b` is on `ordinary`.
- `a1_reads[]` (RM-3's list) is a source table in compound.c:239 that RM-3 edits. It is no check and cannot fail.
- Fix: "U-A's binding checks add the sabotage rows anchored in `fit_rungs[]` (S238's count, S4425 to S4442), S1160 is re-aimed, and `a1_reads[]` is struck from RM-3's list."

### UNIT-7. CONFIRMED by reading. Doc. RM-3's no-mover evidence is not evidence for RM-3's property form
- With CARET_ROW=0 the trial's `a1_attempt_all` still reads the route (`pcrec_cand_body_route(cx) == CAND_ROUTE_ATTEMPT`) and returns LOCATE's `pcrec_cand_plain_locate_asks_next`. The "plain compile is not proven empty" test runs only on the ordinary route, so never in the feature-off run. The note says the conjunct loses "all three of its engine reads" (register row 2) and that the 0-of-6,520 run shows it.
- Fix: "The P-9 run of RM-3 kept two of the three engine reads; the property form alone is still to be run against today."

## PROBED-AND-HELD

- **(1) Remodels alone:** 620 patterns (310 byte, 310 utf8): 616 byte-identical to OLD, C and header; the 4 others are UNIT-4. RM-1's part: no difference that is not UNIT-4's.
- **(2) Kept rows at default options:** `pinned` 20 patterns, `line-start` 27, `does-not-fit` 2, all byte-identical; `gstart` 68 of 72, the 4 others are UNIT-4. `no-anchor` 175, all identical.
- **(3) In the 620:** no DFA to VM, no accepted to refused; 3 utf8 patterns go VM to DFA. Options, OLD against NEW on patterns drawn from the 433 that hold an anchor: `--engine=vm` 40 identical; `--tune=min-size` 40, `--tune=max-speed` 40, `--no-captures` 50: none lost (one `gstart` pattern moved, UNIT-4); `--engine=dfa` 100: one lost, the case the note names. The losses in UNIT-1 to 3 come from hand-made patterns near a limit, not from the random set.
- **(4) Answers of the moved patterns** (all captures, a search from every start, a match-here at every position, nothing set apart): byte 156 patterns, 159,784 questions; utf8 155 patterns, 157,864 questions; 0 different. Subjects 0 to 33 and 0 to 36 bytes. Hand-made limit and look patterns: 49 more, 51,404 questions, 0 different; subjects 0 to 34 bytes.
- **(5) (*UCP):** 67 patterns in utf8. Without the lift 20 moved, 26,772 questions, 0 different; with it 10 patterns refused today are accepted (all `dfa/char-step`), 33,274 questions, 0 different. No own pattern refused today is accepted by NEW at default options. One is under `--engine=dfa` in utf8, `(?<![\s\S])\W(?m:$)|\Aa\W`; its forced artifact was not asked.
- **orc.py's comparison code** is sound, with three limits: it compares only the whole span, never captures; it sets apart any match-here difference on a split as K243, so it cannot fail a new split there (none was hidden: its result files show only `same`); its texts are at most 7 items, so no give-up can show.
- **The rung (S18)** holds for the state limit and for the atoms, also with captures and an atomic group: 9 of 9 fell back to today's bytes, and `^[ab]{14}a[ab]*c|d$` keeps its split.
- **Separability:** RM-1 stands alone. RM-3 stands alone once UNIT-4 is settled. U-A needs RM-3 first, as the note says.
- **Named checks:** the 14 S-rows named for RM-1, U-A and RM-4 exist; declines.tsv has 33 A1 lines, as stated. No suite was run, so whether they go red is by reading.
- **Not done:** no variant copy was built (UNIT-4 and UNIT-5 are wrong builds that already exist as the trial and its switch); no timing; growth only on the patterns quoted.
- Budget: about 2,950 compiles.

## End
CRITIC COMPLETE

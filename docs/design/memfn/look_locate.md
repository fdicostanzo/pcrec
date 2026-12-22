# [LOOK-LOCATE] + [UTF8-RATE]: search a lookbehind by its rarest byte, and a UTF-8 rate table: the design

STATUS: PROPOSED rev 2, 2026-12-21 (lane looklocdes2, opus), after review r275. No build go.
ARCHITECTURE: `look_locate_arch.md` rev 3 (ACCEPTED); site names S1-S14 and findings F-1 are its own.
UNITS: RM (the answer-identical remodel), TABLE (the rate table), SPAN (the lookbehind span).
WAITS ON: the owner's answers to `table-order` (TABLE only) and `dense-in-new-byte` (TABLE and SPAN). RM waits on neither.
TREE: **N** = main eeedb8a06 plus the `src`, `cli`, `lib`, `memfn` and test changes of lane/k192fix2 56e4670f8, which contains
lane/u4merge bdb3c77eb. **M** is rev 1's older tree (no 56e4670f8). A number is from N unless it says M.
Counts are `instructions:u`, gcc -O2, the dev box: signs, not verdicts. "x0.5" is after over before; under 1 is faster.
Evidence: `docs/dev/lanes/looklocdes2_evidence/` (section "Instruments"); rev 1's is `looklocdes_evidence/`.

## Goals

| # | goal | for whom | measured by |
|---|---|---|---|
| 1 | No answer moves, and no search newly gives up | every caller | 0 differences from libpcre2, every start offset, over every pattern each unit moves; the two give-up cells of SPAN's tests |
| 2 | No search turns quadratic | callers with large inputs | counted loads at n, 2n, 4n grow at most x2.2 and x4.4 on every moved pattern, and on every row's crafted text |
| 3 | A lookbehind's rare byte is searched for | callers whose lookbehind is rarer than what follows it | less work over the drawn population on real files (geometric mean under x0.95); a loss only where the new byte is commoner in that text than the old one |
| 4 | A `-e utf8` compile knows which bytes are common | every utf8 caller | the same two measures, for the table |
| 5 | Either half can be refused, exactly | a caller who loses; the test suites | SPAN: with its switch, the C is byte-identical to the C before it. TABLE: the same under `-e utf8` |

The order is the priority in a conflict. Two limits of these goals:

- Goal 4 does not promise that a script's shared byte is never searched. `(?<=é)e` searches 0xC3, a lead byte. `😀` still
  searches 0x80, and `é+`-like bounded repeats of one character still search a shared byte (the note's known misses).
- TABLE's switch removes the built-in rates under **both** encodings. So with `-e byte` it does not give today's C: `foo\d+bar`
  changes. That is on purpose (findings.md §2¶3 forbids testing the encoding next to a rate).

**Non-goals:** the pattern-driven raise of structural bytes (ruled out by the owner, 2026-12-15); lookbehinds on machines that
cannot restart early (unprimed, hybrids); picking from unit 4's context; any change to the kit's code; tables for one language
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
| the choice may read the verdict, primed, K's sign, the candidates and the options | rows 5 and 9 also read the byte rates | without rates the choice cannot know which byte is rare |
| the artifact states the widest span that still holds the consumed landmark | row 9 states the narrower run when the wide one would not change the search for the better | a longer comparison bought nothing on 73 patterns (M) |
| TABLE's switch gives back utf8's behaviour | the switch silences the built-in default for either encoding | findings.md §2¶3 |

## RM: the run is chosen where the machine is known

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
| `consumed` | otherwise | consumed |

**Guard.** If the attempt has a forward scan (chosen engine DFA, or a prefilter), its forward machine has no states **and
`Job.machines_final` is not set**, the choice stops the compile with an internal error of its own wording. The last condition is new in rev 2:
a finished machine can have no states, when the pattern can match nothing. Without it `^\B\b` and `^\B\bx`, which compile
today, were refused, and so were 154 of 2,799 generated patterns made of contradicting assertions. The suite run_dfa_stamps.sh found it;
no corpus sweep could, because the corpus holds no such pattern. "Has a forward scan" becomes one inline accessor beside
`Job.fit`, `pcrec_job_has_forward_scan`; `pcrec_artifact_has_dfa_scan` (src/gen) and `pcrec_never_matches`
(src/facts/kset.c) call it.

**Deletes:** `rb_top_back_displaces`, `ReqWalkParams.fwd_reentry`, `RbWalk.fwd_reentry`, and the comments that name them.

**Commits, each a no-mover:** (a) `req.c`'s `RB_ROW_SCAN` joins the shared first-row walker (register row 19); (b) the
choice, with its record started from `pf_req_run_none()` (register row 23).

**Tests.** The identity sweep, re-run on the build, over the corpus **and** `dead.py`'s generated patterns. `make test-codegen`, `test-prechecks`, `test-lookaround`. New: a harness-only
trace prints the row of each choice, and run_facts_checks.sh requires each row's name on one named pattern.

| plant | must be caught by |
|---|---|
| the choice takes the wide run when `req_keeps` | `[facts-look]` in run_facts_checks.sh |
| the guard is removed | tests/core: a check that asks for the run after `pcrec_facts_seal_e2` and before the forward machine is built, and requires the guard's own words. Asking earlier proves nothing: the epoch check already refuses |
| the guard asks for states only | run_dfa_stamps.sh's witness `^\B\b` |
| `req_restored` is dropped, so a restored arm is not listed | `[facts-look]`'s `h look` rows. The blinded listings cannot see it: they never pass `--harness=restore=` |

Sabotage rows to re-aim: S3455, S3480, S3484 and S3677 (test-codegen's `[SABAFTER]` goes red on S3677 until then: its text names the deleted `fwd_reentry`). To re-anchor: S474, whose anchor is the `RB_ROW_SCAN` line that commit (a)
replaces, and S494, whose anchor is the body of `pcrec_artifact_has_dfa_scan`. To check for reach: S3713, S3715. Run
`python3 -I scripts/anchor_map.py FILE:FUNCTION` for every function either commit touches.
**Spec:** none. **Abi:** none, the C is byte-identical. **Timing:** none: identical C has nothing to time.
**Stop number:** 1 moved artifact.

## TABLE: rates for `-e utf8`

### The two tables

Both are a second `freq` block of `src/findings/default.rxt`, `serves byte-rate when utf8 via unigram`. They share every lead-byte
row and every ASCII row. They differ in the 64 continuation bytes only. Which one ships is the owner's question `table-order`.

| | (a), the ruled table | (b), one rate for continuation bytes |
|---|---|---|
| continuation bytes 0x80-0xBF | each by its own count: 3,371 to 7,228 ppm | all 4,895 ppm |
| lead bytes | 7,228 (0xC3 and others) to 76,187 ppm (0xF0) | the same |
| ASCII letters rated commoner than every continuation byte | a d e h i l n o r s t | the same and c u |
| ASCII letters rated rarer than every continuation byte | b j k q v x z | the same and f g m p w y |
| share of the byte mass held by non-ASCII | 72.2% | 72.2% |

**How (a) is computed**, in integers:

1. Count: every code point from U+0080 up that `UnicodeData.txt` assigns, except surrogates and private use, weighs 1. The 32 C1
   controls are in. Each credits every byte of its UTF-8 form. That is 154,935 characters and 562,349 bytes, 407,414 of them
   continuation bytes.
2. Raise each lead byte's count to the largest count among the continuation bytes that can follow it.
3. Scale. ASCII bytes keep the byte block's ASCII rows, scaled to 70% of the **characters**; the counts are scaled so that the
   characters of step 1 are the other 30%. Scale 10^12, round half up.

The 30% is a share of characters, before step 2. Step 2 and the longer forms of non-ASCII characters are why the bytes come to
72.2%, and why 0xF0 is the commonest byte of all, at twice the space. This reproduces `u8g2s30`: 256 of 256 rows, digest
`dfd200e9f5675d8f`.

**How (b) is computed.** The same, then one more step: the total of the continuation bytes' counts, 407,414, is divided evenly over the
64 of them, and scaled as in step 3. The rate comes from the same data and the same 30%; no measured word or text enters it. Digest
`6811cc0157aee659`.

**Why the order of continuation bytes matters.** With no rates, the search takes the last byte of the word. For most scripts that is a good
choice, because the last byte says which letter it is. A tie also goes to the last byte. So (b) keeps today's choice
between continuation bytes, and changes only the choice between them, the ASCII bytes and the lead bytes. (a) ranks them by how many
characters are assigned to each, which says nothing about use. In Thai that picks 0xB8, the middle byte of every Thai letter.

### What each does to ordinary text

The rule was written before (b) was counted (`tables_rule.txt`): a cell loses above x1.05, gains under x0.95; a language is **harmed**
when more than a quarter of its words lose. Words come from the odd lines of the Common Voice sentences (CC0) and are searched for in
the even lines; 40 words a language, seed 1221, 32 languages, find-all.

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
- **No loss is unexplained:** in every losing cell of both tables the byte now searched is commoner in that text than the old one.

**A second, independent text** (translated messages, nine scripts, 180 words) agrees: (a) 86 lose, mean x1.23, worst x20.2; (b) 0
move. Review r275's 15 words: (a) 10 lose, worst x16.2; (b) 0 move.

**The bench's own patterns.** The bench timed (a) on 2026-12-17 (the run rev 1 did not know; it settles the note's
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

**ASCII patterns under `-e utf8`** (20 English words, 37 corpus patterns, three ASCII texts): the two tables do the same. 20 of 171 cells
lose. Mean x0.42 on words, x0.48 on corpus patterns. The worst are `(?<=(?:a{1,300}){0}x|b{1,2})y` x7.1, and among plain words `second`
x1.95 on a web log. `x86_64` is x3.4 on English, from very little to little. Today such a compile searches the last byte whatever it is.

**One observation, not offered as a third table.** With lead bytes raised further, above any two continuation bytes together, (b) keeps
everything above and also wins caseless Cyrillic: 20 of 20 Russian words, mean x0.20; 14 of 20 Greek, 2 lose, x1.8 at worst. Those words were chosen after
the `(?i)москва` cell was seen, so this illustrates and does not test.

### By regime

`(?<=é)e` stands for a non-ASCII lookbehind; `none` is instructions per byte of text without a table.

| pattern, `-e utf8` | text | none | (a) | (b) |
|---|---|---:|---:|---:|
| `(?<=é)e` | English; French; German | 3.08; 4.10; 4.39 | x0.03; x0.50; x0.23 | the same |
| | full of `e` | 17.5 | x0.01 | the same |
| | full of `é` | 0.09 | x277 | the same |
| | key=value lines; random printable; random characters | 3.00; 0.58; 0.09 | x0.03; x0.16; x1.10 | the same |
| `Москва` | Russian; random characters | 1.41; 0.80 | x1.36; x0.66 | x1.00 |
| `ตลาด` | Thai; random characters | 0.50; 0.65 | x19.8; x0.78 | x1.00 |
| `日本語` | Japanese; random characters | 0.19; 0.61 | x2.09; x0.96 | x1.00 |
| `café` | French; English; random printable | 0.77; 0.10; 0.09 | x0.59; x8.4; x6.6 | the same |

### Code, generator, switch

**Generator.** `third_party/ucd-16.0.0/generate.py` gains one product: `src/findings/default.rxt`, whole. It reads the file, keeps everything
up to the second line that reads `freq` at bundle depth, and writes the block after it to the end of the file. It refuses a file that does
not hold exactly two. There is no marker comment, because a comment inside a bundle is a parse error. Its other inputs are
`UnicodeData.txt` and the first block's ASCII rows. Two constants: `SHARE = 30`, and `ONE_CONTINUATION_RATE`, which picks (a) or (b). It computes in integers.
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

**Off switch, public by D195:** `-fno-default-rate`, `PCREC_NO_DEFAULT_RATE`: the built-in `default` answers no query. One test in
`find_derive_byte_rate_status` (src/core/findings.c), after the chain answers. "Built-in" is decided by identity, never by name alone: the link's stop is
`PCREC_FIND_STOP_DEFAULT`, or `PCREC_FIND_STOP_STORE` with the name `default` (`--analysis default` reaches it that way). A caller's own
file named `default.rxt` still answers. On both stand-ins: with the switch, 0 of 6,262 utf8 corpus patterns give other C than today's; `-I DIR` with a caller's own `default.rxt`, and `--analysis weblog`, keep their digests; `--analysis default` gives `none`.

**What moves**, of 5,756 utf8 corpus patterns that compile:

| what | (a) | (b) |
|---|---:|---:|
| C moves | 936 | 898 |
| the first `memchr` byte or another moves | 778 | 740 |
| `REQ_BYTE`; `REQ_RUN` (rarest member; tie-breaks) | 641; 536 | 607; 502 |
| `DFA_PREFILTER`, mostly from `offset-set` to `run-pinned` and from `memchr` to `handoff` | 244 | 236 |
| `MEMFN_LIBC` (the kit's picks and forms) | 59 | 59 |
| `DFA_SCAN` (landmark admission and the landmark walk) | 24 | 24 |
| `VM_RESEED`, all 10 from `adaptive` to `adaptive-dense` | 10 | 10 |

The two tables differ from each other on 41 patterns. No engine choice and no accept or refuse moves.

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
`((?:a+){0}b)(?<=(?1))x` and `-{2,}(?!\b)\b`, cost x1.12 at worst over six texts. No flip of `HORS_MIN` was looked for beyond the kit stamps above. Re-fitting
either is not in this unit (D77); the trigger is a timed utf8 loss on a pattern whose stamp shows one of them.

**Private-use characters.** 0xEE and 0xF4 get no row, so they read as the rarest bytes. An icon-font character still searches its shared lead byte. Accepted as a limit; raising
them would move the digest, so it is decided now or not at all.

**Bits.** This switch and SPAN's take the lowest positions never used (59 up). 24 stay free, above [IFACE-PUSH]'s trigger of 4.

### Tests

**Reds, from running the suites on both stand-ins** (N itself passes each):

| suite | what fails | cure |
|---|---|---|
| test-findings §4 (2) | the utf8 stamp is a digest | expect the digest; add the case with the switch, expecting `none` |
| §6 (1), "declares no query" | the note prints, the stamp is the default's | expect both; add the case with the switch |
| §14 (9) | `findings_ref.py` folds both blocks into one digest; row `prior-none` never fires | key blocks by encoding; one case takes the switch |
| §15 (1,554 lines, one cause) | `c_pert.py` reverses both blocks' rows as one pool and adds a utf8 block of its own, now the second for utf8, so every compile is refused | reverse each block separately and add nothing. Run that way (`c_pert2.py`): passes, all floors held; `default/utf8` moves 130 artifacts, floor 26. Re-measure the utf8 floors |
| test-prechecks 3.6, 3.6r, 3.7c, 5.3, 5.8, 5.11: 9 lines under (a), 8 under (b) | expect the last member under utf8 | keep each as is with the switch, and add its pair without |
| test-rxtsource `freq-two` | two `freq` blocks are accepted | the case becomes two blocks for one encoding, still refused |
| test-lookaround, the blinded listings: 1 row of l1, 20 of l3 | the `why` cell says `rate:builtin-prior` for `rate:none(utf8)->rightmost` | a re-judgement, below |

**The pair check** (run_encoding_checks.sh, DD12a(i)): 11 lines fail under (a). It compiles each pattern for byte and for utf8 and allows the C to differ only in named places; several of its buckets, floors and the [K50] manifest exist
because only byte has a prior. Cure: its utf8 side takes the switch, so its inputs are exactly today's and every floor keeps its meaning. What it then no longer sees is an encoding condition that shows only when utf8 has rates.
So the build adds a second pass over the strict-identity pairs, **both** sides with the switch, which differ in the encoding alone; its exceptions are read once and named. No such pass was prototyped.

Green on the stand-in for (a): run_offset_skip, test-registry, run_startset_checks, run_vmhat_checks, run_dfa_stamps, run_facts_checks, test-encseam, run_product_emit, run_decline_pins, and the blinded `l2_promise` table (review r275 expected its 32 lines
to go red; they do not).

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
| two blocks for one encoding are accepted | test-rxtsource |

**Property check**, independent of the generator's code: read the shipped rates back and assert, for each lead byte of an assigned character, a rate no lower than any continuation byte
that can follow it, with "can follow" recomputed by Python's own encoder; and under (b), 64 equal continuation rates. It cannot see a wrong share or a wrong
weight: only the digest pin and `--check` do.

**Spec hunks:** findings.md §2¶7, §2¶4 (two blocks of a kind), §4's table, §5¶1, §5¶3, §5¶9, §6¶1, §6¶3, §9's table row on the note, and one sentence in §8 that the listings ignore the
switch; rxt_format.md §1.10 (`freq` repeats); tuning.md §2.27¶3, §2.35, §2.41¶8a, §2.43¶3c, §2.54¶2, a new axis section for the switch with its rows in §2 and §4;
match_api.md §6.3.10¶10.
**Other texts that become false:** lib/pcrec.h's comment at `PCREC_NO_REQ_BYTE` ("`-e byte` only"); the `adaptive-dense` row's description in the axis listing; the header of
`src/findings/default.rxt` ("the one bundle with no generator", "answers NONE"); the header of `src/core/findings.c`; `src/findings/CLAUDE.md`; `src/opt/NOTES.md`; the products
column of `third_party/README.md`.
**Decision to record:** D160 is superseded in shape. It rated continuation bytes common and alike, and its addendum 1 asked for an order (two-byte lead, continuation, four-byte lead)
and an acceptance floor; the owner's choice of 2026-12-15 and the manager's ruling on r268 F9 replace both. (b) is closer to D160's text than (a).
**At the landing** main files the kit request the note asks for: re-read register rows 31 and 32. [SPAN-PICK-UTF8] is re-scoped, not closed: it now has rates, and what is left of it is the known misses.
**Abi:** none (D207): the findings stamp takes a value of a form it can already take.

**Answers.** (a), on M: 928 of its 936 movers compared with libpcre2 at every start offset, 7.4 million cells, 0 differences. (b), on N: 890 of its 898 movers, 7.2 million cells, 0 differences
(5 are refused by libpcre2, 2 need a callout or a variable the driver lacks, 1 timed out). One pattern reads above the growth bar in both, `(?<=\1)(a{300})x` on text of `a` and `x`: x5.1 from 2 to 8 KiB. Rev 1 read it again to 32 KiB at x4.2: linear, with a start-up cost bounded by the pattern's 300.
**Stop numbers:** 1 answer difference; 1 pattern that newly grows more than x4.4 from n to 4n, re-read at four times the size before it counts; fewer than 100 movers (the block is not being read).

## SPAN: the run may start inside the lookbehind

**The choice's table**, first match. SPAN only INSERTS rows into RM's table.

| # | row | condition | takes | from |
|---|---|---|---|---|
| 1 | `one-run` | the two candidates are equal | either | SPAN |
| 2 | `no-reentry` | the options rule a forward re-entry out | wide | RM |
| 3 | `landmark-free` | `!req_keeps` | wide | RM |
| 4 | `denied` | the off switch | consumed | SPAN |
| 5 | `no-rate` | no byte rate is served | consumed | SPAN |
| 6 | `no-landmark` | the consumed candidate states no run, and no necessary byte has a static bound | wide | SPAN (F-1) |
| 7 | `no-restart` | the artifact has a forward scan, and its machine cannot restart at the wide run's K (`req_k_reentry_sound`) | consumed | SPAN |
| 8 | `nothing-better` | the wide run's rarest position is not in the lookbehind, or it admits more bytes than the position searched today | consumed | SPAN |
| 9 | `holds` | the wide run still contains the consumed landmark, looked for **from its first consumed position on**: the consumed run as one stretch, or the picked necessary byte as an exact position. With no landmark at all: yes | wide | SPAN |
| 10 | `landmark-out` | otherwise | consumed | SPAN |

**What changed from rev 1, and why:**

- **Row `no-scan` is gone** (r275 F1, F2; ruling R-3). It gave every VM pattern the wide run without asking what today's search was doing. On
  `(?<=user=)(.*)host=\1` today's search ends when the last `host=` is behind it; the row threw that away. Loads at 2, 4 and 8 KiB: today
  3,691, 7,381, 14,752; rev 1 2.5, 10.1 and 40.2 million; rev 2 emits today's C. A VM pattern now goes on to rows 8 to 10. Of rev 1's 15 VM movers 4 are left, all by `holds`.
- **Row 6 lost its second half** ("or its run has none and the wide run keeps a consumed position"). By reading it could never hold; a trap in the prototype counted 0 in 8,666 compiles.
- **Row 8 gained its second half.** New in rev 2, found by the counts. A position that admits two bytes needs two searches. `(?:(?<=xw)a|(?<=yw)b)cd` would search for `x` or `y`
  instead of `c`: x1.30 on a web log and x2.6 to x2.9 on random text, although the pair is rarer there. With the clause its C is today's. It gives back that pattern and `(?<=ab|xyz)c` in the corpus, and among the chosen shapes class-led ones such as `(?<=[àé]z)e`. It moves nothing else
  (4,840 patterns under each of four settings: every one that differs without the clause equals N with it).
- **Row 9 looks only from the first consumed position on** (F10). Before, `(?<=qx)a.{3}x` took the wide run because its lookbehind has an `x`, and the match's own `x` was dropped.

**Rows 1-4 are exactly RM.** So with the switch nothing moves: measured, 0 movers in byte and in utf8 with a table.

**Row 5, `no-rate`.** Without rates the pick is the last position, so a wider run hands the search a byte nobody chose. Without this row (M), on English-like text and utf8 without a table, `(?<=Content-Length: )\d` was x71 and
`(?<=foobar)\d*x` x11. *Which compiles reach it:* `-e utf8` before TABLE lands; `-fno-default-rate`; an encoding no block serves; and a named analysis when no bundle on its chain serves the encoding and the default does not either
or is switched off.

**Row 8 is an estimate.** It asks pcrec's own pick, `pcrec_run_scan_index`; the byte searched is the kit's choice (D157). A check counts the movers by `holds` whose emitted search is for a byte outside the lookbehind: 0 of 33
with a search site, in byte mode; pinned at 0. (Rev 1 had one, `(?<=ab|xyz)c`; the new clause gives it back.) There is no margin on the rates and none was measured. Trigger to add one: a timed cell where the two rates are
within x1.5 and the wide run loses.

**Row 10** keeps today's search on the note's witnesses: `(?<=the )e[0-9]{1,3}xqz`, `(?<=te)(?:z.|.z)`, `(?<=foobarbaz)x.{0,3}quux`, `(?<=qz)(?:a.|.a)`.

**Limit: long lookbehinds.** A run holds 32 positions and the lookbehind fills them first. From 32 bytes on (11 Thai or Japanese characters) no consumed position is left, so row 10 keeps today's search. Stated in the switch's tuning.md
section; test `(?<=[a-z]{33}q)ab`.

**Moved below src/gen:** `req_k_reentry_sound` becomes a facts-layer predicate over (K, machine), called by row 7 and by NEXT's `handoff-reentry` row. `pf_emit_handoff` **keeps** its hand-written test: it is the independent check
on the predicate, and an unprimed DFA has no other.

**Off switch, public by D195:** `-fno-lookbehind-scan`, `PCREC_NO_LOOKBEHIND_SCAN`: row 4.

### What moves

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
3 patterns are refused by libpcre2. (Run on the build before row 8's second half, whose movers are a superset with the same C.)

The generated patterns add 118 movers in byte mode: 1.2 million cells, 0 differences, 0 growing.

**Growth, by row.** A corpus census cannot clear a row of growth: it held no pattern of F1's shape. So for each of the ten rows a text was crafted on which today's search ends early, and loads were counted at 2, 4 and 8 KiB on N, rev 1 and
rev 2 (`rowgrow.txt`). **Rev 2 adds no growth on any.** The instrument sees F1: four of its shapes read x16 on rev 1. Moves by `holds` cost up to x3 the loads there, and stay linear. Some patterns are quadratic today and stay so,
on the same C: a forced VM on F1's shape, and VM patterns whose text holds the landmark throughout.

**Give-ups.** `(?<=therein)(?:[a-z ]|[a-z ][a-z ])*quux(\w)\1` on `quux#` and 40 `therein `: today 0 (no match, as libpcre2 with its limit raised); rev 1 -2, the step-limit error; rev 2 0. The same for
`(?<=token=)(?:[a-z= ]|[a-z= ][a-z= ])*path(\w)\1`. Both are named answer tests.

### Cost by regime

**Real files**, find-all, the movers and 15 everyday lookbehinds fixed before the run:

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

**The losses all have one cause:** the lookbehind's byte is commoner in that text than what follows it. `=` is 8.75% of the key=value file and 0.06% of the English one.

**Crafted texts**, a short unit repeated for 1 MiB, all five classes measured, byte mode / utf8 with (b):

| | text | patterns | gain | even | lose | median | worst |
|---|---|---:|---:|---:|---:|---:|---:|
| the byte changes | one 70-byte English sentence | 29 / 25 | 10 / 9 | 11 / 10 | 8 / 6 | 1.00 / 1.02 | 3.80 / 3.87 |
| | full of the byte no longer searched | 28 / 24 | 27 / 23 | 1 / 1 | 0 / 0 | 0.01 / 0.01 | 1.00 / 1.00 |
| | full of the byte newly searched | 29 / 25 | 0 / 0 | 1 / 1 | 28 / 24 | 193 / 198 | 204 / 209 |
| | the lookbehind, never what follows | 29 / 25 | 6 / 3 | 1 / 1 | 22 / 21 | 128 / 132 | 199 / 199 |
| | what follows, never the lookbehind | 28 / 24 | 23 / 22 | 4 / 1 | 1 / 1 | 0.01 / 0.01 | 5.02 / 5.02 |
| the byte stays | one 70-byte English sentence | 13 / 14 | 3 / 3 | 10 / 11 | 0 / 0 | 1.00 / 1.00 | 1.00 / 1.00 |
| | full of the searched byte | 9 / 10 | 9 / 10 | 0 / 0 | 0 / 0 | 0.57 / 0.59 | 0.60 / 0.60 |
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
| `no-restart` | `(?<=z)ee*` (an unprimed DFA); `(?<=(zq))bar` (a hybrid) | today's run | the same |
| `nothing-better`, first half | `(?<=foo)bar` | `626172` | the same |
| `nothing-better`, second half | `(?:(?<=xw)a\|(?<=yw)b)cd` | searches `c` | the same |
| `holds` | `(?<=item )done`, `((?<=qz)e)\1` | searches `d`, `e` | `m`, `z` |
| `holds`, the negative pair | `(?<=qx)a.{3}x` beside `(?<=qz)a.{3}x` | today's run | the same for both, by `landmark-out` |
| `landmark-out` | the four witnesses of row 10 | today's run | the same |

Named answer tests: the two give-ups. Named growth tests: `rowgrow.py`'s cells, F1's four shapes first.

**Reds, from running the suites on the prototype** (N passes each):

| suite | what fails | cure |
|---|---|---|
| run_facts_checks `[facts-look]` | `(?<=foobar)\d*x` lists `666f6f626172`, expected none | new expectation; the old one moves to the switch. The comment above the table states the old rule |
| run_facts_checks `[facts-landctx]`: 3 rows of tests/lookaround/landctx_fixtures.tsv (`(?<=ab)c+`, `cd(?<=bcd)`, `(?:(?<=ab))+cd`), and through them its floor (19 of 22) and its planted copy | unit 4 states no context for a run that starts in the lookbehind (`not:k-neg`); its bytes are in the run now | the three rows take the switch, so the fixture keeps testing unit 4; three new rows state the default |
| run_prechecks `[5.12l]`, `(?<=ab)(?i:cdef)` | the check's own comment says no artifact restarts at K < 0 there | the arm it says is owed: at K < 0 the restart re-asks from the scan position less the size of K |
| test-lookaround, the blinded listings: 1 row of l1 (`(?<=nop)st`), 24 of l3 on 18 cases | the run now starts in the lookbehind | a re-judgement, below |
Green: test-rxtsource, test-encseam, test-findings, test-registry, run_startset_checks, run_vmhat_checks, run_dfahat_checks, run_decline_pins, run_product_emit, `l2_check`, run_offset_skip, run_encoding_checks, run_dfa_stamps (with RM's corrected guard); run_codegen_tests but for RM's `[SABAFTER]`.

**The blinded listings** are re-judged, never re-pinned to suit: someone other than the builder checks each moved row against its specification column. In 22 of the 25 rows that column is empty or still true. In three it states
today's rule and SPAN breaks it: A06 `(?<=ab)cd` (`run:6364:0`), A10 and A12 `(?<=é)x` (`nojoin`). For those the contract changes first (facts_listing.md §4.1.2), and a blinded author derives the three cells again from the new text.

| plant | must be caught by |
|---|---|
| each of rows 4 to 9 disabled, one at a time; each half of row 8 | its witness above |
| row 5 moved below row 6 | `(?<=foobar)\d*x` without rates |
| `holds` looks in the whole wide run | the negative pair |
| the moved predicate returns true for an unprimed machine | `(?<=z)ee*`: `pf_emit_handoff`'s own test refuses the compile |
| the start is taken as hit instead of hit + the size of K | the answer check |

Re-aimed: S3455, S3480 and S3484 at rows 2 and 3 (S3484 shows again now that `no-scan` is gone); S3405 at the moved predicate. S1707 and S1712 are not at that predicate and need nothing unless their lines change.
S3481-S3483 stay on AHEAD, which still calls `rb_top_landmark_free`.
**Spec hunks:** facts_listing.md §4.1.2¶8 (which run is listed, and that it can depend on the machine), match_api.md §6.3.7¶6 and ¶10 (`REQ_RUN` and `REQ_HANDOFF` may begin in a lookbehind on a default compile), tuning.md §2.41¶1, and a new
axis section for the switch with its rows in §2 and §4 and the 32-byte limit.
**Abi:** none (D207): the stamps take values they already take under `--engine=vm`; the switch uses a never-used bit.
**Stop numbers:** 1 answer difference; 1 lost re-entry; 1 mover under the switch; 1 newly growing cell; fewer than 10 patterns whose first searched byte changes. Here: 0, 0, 0, 0, 29.

## Registering the two switches

Each needs all of: the macro in lib/pcrec.h; a row in src/core/axes.def (else the CLI refuses the spelling); the bit in `PCREC_FLAGS_KNOWN`, src/core/internal.h (else it is masked off at intake and does nothing); its place in the strategy
mask of `rx_info.flags`, masked, since neither changes an answer; two rows in `emit_predicate_axes`, src/dump/axes_dump.c, on the model of `req-run-fold`; `AXES_PIN` in run_registry_tests.sh (317 on N; the new value is read from the run);
tests/ci/cloud_axes_shards.tsv, regenerated; lib/CLAUDE.md; a CHANGELOG line.

| axis | rows | the row that carries the bit |
|---|---|---|
| `default-rate` | `served`: the built-in default answers where no named analysis does; `none`: denied, or no block serves the encoding | `served` |
| `lookbehind-scan` | `wide`: the run may start in the lookbehind (rows 6 and 9); `consumed`: otherwise | `wide` |

## The note's twelve items

1. **Rows, order, "machine built".** RM's and SPAN's tables. "Built" means the forward machine has states, or the machines are final. The choice reads the engine verdict, the options, the two candidates, primed, the rates and the set facts. It runs once per attempt.
2. **Derived facts.** `req_byte`, `req_landmark_maxoff`, `run_pin` and `landmark_ctx` ask `req_whole_run` as today, so they follow. `req_whole_run` gains two edges in facts.def, `req_set` and `req_set_maxoff`, both from the same walk: no cycle.
3. **Refined census.** "What moves" and "Cost by regime". Lists: `cen_S4_*.tsv`.
4. **Cost row.** `landmark-out`, to the consumed run. Comparing rates there is not built (D77); [L3-BYTE-LANDMARK-WIN] stays open and is its trigger.
5. **Class-led runs under utf8.** The run ends where the lookbehind ends, and a lookbehind ends on a character boundary, so for every true match hit + the size of K is a boundary. A false hit can land inside a character only if the position
   sets admit a byte mix no character has; `emit_req_landmark_move` then rounds up to the next boundary, which skips no start. Checked in the 156 patterns above.
6. **Against unit 4's filter.** Where the wide run is chosen its lookbehind positions are compared exactly. Unit 4 then states no context for the run, so what it would have checked **after** the run is no longer checked for the run; the set members keep theirs. Contexts filter and never prove
   (D198), so only speed can change; the counts above include it.
7. **Numbers, generator, switches.** TABLE's section and "Registering".
8. **Tests and NONE.** By TABLE's switch, or by a named analysis that does not serve the encoding.
9. **Regimes.** The verdict table. [L3-BYTE-LANDMARK-WIN]'s cell, `(?<=qz)(?:a.|.a)` on text full of `qz`, keeps today's C by row 10.
10. **Growth.** "Growth, by row"; and every mover at n, 2n, 4n on four kinds of text.
11. **Spec hunks.** Per unit.
12. **The pre-scan's own guard** (`emit_unanchored`). A hybrid's machine is never primed, so row 7 keeps today's run on all 222 hybrids that reach it when the corpus is compiled with a forced prefilter. 23 take a run at K < 0: 17 by row 3, as today, and 6 by row 6. All compile, because NEXT's row
    asks the same predicate and declines.

## Complexity

| walk or loop | bound in the pattern | bound in the subject |
|---|---|---|
| `rb_top`, twice | 2 x 2 rows x 32 positions | none |
| `holds` | 32 x 32 set comparisons | none |
| `no-landmark` | 256 bytes | none |
| `nothing-better` | 32 positions x 256 | none |
| the generator | 155,000 code points, at development time | none |
| the emitted search | unchanged form; a hit costs at most 32 compared positions | linear, by the re-entry K192 fixed; checked by row |

## Timing verdicts, fixed before the data

SPAN: before is the build with its switch set, after without. TABLE: the same with its own switch, so either way one binary and one difference. RM is not timed.

**Each cell's class is computed from its file before any timing.** O and N are the percent of the file's bytes in the set the first search looks for, before and after.

| class | condition |
|---|---|
| same | the set is the same |
| new-dense / commoner | N above O, and N at least 5% / under 5% |
| old-dense / rarer | otherwise: O at least 5% and N at most a tenth of O / the rest |

| # | verdict | condition, first match |
|---|---|---|
| 1 | STOP | an answer differs |
| 2 | no verdict | the noise rule fails |
| 3 | no verdict | no old-dense, new-dense, real, random or population cell |
| 4 | STOP | a rarer or old-dense cell loses, or a same cell on a real or random file: a loss the searched byte does not explain |
| 5 | STOP | fewer than half the old-dense cells gain x5 |
| 6 | STOP | the population's geometric mean is above x0.95 |
| 7 | to the owner, with every loss listed (O, N, ratio) | any cell loses, and `dense-in-new-byte` is not answered yes |
| 8 | GO | otherwise |

- **Loses** means a ratio above 1.05. The rules were run on 13 constructed outcomes that reach all eight verdicts (`verdict2.py`). The same functions, applied to the counts, give the predictions below.
- **Noise and re-reads.** A cell is the median of 9 before/after pairs, the order alternating, at least 20 ms a run. Every file also gets three null cells, the same binary against itself. If a null cell is outside 0.97 to 1.03, the run has no verdict. A cell between 1.02 and 1.08 is read
  once more with 27 pairs, and the second reading stands. No other cell is re-read.
- **Population** (row 6; never the named cells, or whoever picks them decides): TABLE, the 1,280 drawn words on their own language's file; SPAN, its movers and the 15 everyday patterns on the real files.
- **Files:** `cells.py` builds them and prints each one's sha256 (`cells.txt`); a different hash voids the run. The language files are Common Voice text, tree 7a8ddd6eb; once [UTF8-LANG-TABLES] commits text, only the path changes.

**Named cells, SPAN.** Predicted ratios are the counts. `/L` is one search per line. The rest are in `cells.txt`.

| pattern | file | O to N, % | class | predicted |
|---|---|---|---|---:|
| `(?<=status=)failed` | English; web log | 1.52 to 0.06; 0.64 to 0.26 | rarer | 0.17; 0.49 |
| | key=value; key=value/L | 0.70 to 8.75 | new-dense | 3.41; 1.94 |
| `(?<=key=)[a-z]+` | key=value | 0.36 to 8.75 | new-dense | 7.58 |
| `(?<=item )done` | English; web log | 2.73 to 1.93; 0.75 to 1.62 | rarer; commoner | 0.80; 1.77 |
| `(?<=ab)c` | English; English/L | 3.35 to 0.95 | rarer | 0.43; 0.81 |
| | random printable | 1.05 to 1.05 | commoner | 1.06 |
| `(?<=\xc3\xa9a)bc` | random bytes | 0.37 to 0.40 | commoner | 1.08 |
| `(?<=abc)\d` (`no-landmark`) | English; C source | 5.53 to 0.95; 4.20 to 0.88 | rarer | 0.16; 0.19 |
| `((?<=qz)e)\1` (VM) | English; full of `e`; full of `z` | 8.67 to 0.11; 50 to 0; 0 to 50 | old-dense; old-dense; new-dense | 0.02; under 0.01; 197 |
| `(?<=Content-Length: )\d` | C source; full of `Content-Length: ` | 0.60; 5.88 | same | 0.73; 1.14 |
| utf8 with the table: `(?<=é)e` | French; Japanese | 2.44 to 1.48; 0.00 to 0.44 | rarer; commoner | 0.47; 3.64 |

**Named cells, TABLE.**

| pattern | file | predicted, (a) | predicted, (b) |
|---|---|---:|---:|
| `(?<=é)e` | French; German; full of `e`; full of `é` | 0.50; 0.23; 0.01; 277 | the same |
| `café`; `Straße`; `porzuć` | English; German; Polish | 8.4; 0.07; 5.3 | the same |
| `Москва`; `(?i)москва` | Russian | 1.36; 0.09 | 1.00; 1.00 |
| `ילדים`; `ตลาด`; `日本語`; `テレビ`; `🎉` | its own | 2.63; 19.8; 2.09; 1.35; 1.00 | 1.00 each |
| `x86_64`; `second`; `foo[a-z]+bar` | English | 3.38; 1.21; 0.33 | the same |
| `error` | key=value; random printable | 1.00; 1.00 | the same |

**Predicted verdicts:** all four (SPAN byte, SPAN utf8, TABLE (a), TABLE (b)) are row 7, to the owner. Row 4 finds no cell in the whole population of either unit. Closest to a STOP: row 6 for (a), at x0.88.

## Order of the build

Main holds unit 4 and the K192 fix first.

1. **Recount gate** (F19), on main's own tip: `cen.py`, `rowgrow.py`, `giveup.py` and `ans.py` on the prototypes. This revision's counts are already on both lanes' code; the gate catches what lands after them. A mover count that differs from this text is explained before the build goes on.
2. **RM**, two commits. Needs no owner answer.
3. **SPAN.** Needs `dense-in-new-byte`. It reaches byte mode only until TABLE lands. Its `no-rate` tests use plain `-e utf8`.
4. **TABLE.** Needs `table-order` and `dense-in-new-byte`. It adds the switch to SPAN's `no-rate` tests, re-runs SPAN's census under utf8 (39 or 40 movers predicted), and times SPAN's utf8 cells.

If TABLE is ruled first, 3 and 4 swap; SPAN's `no-rate` tests then use the switch from the start. The go briefing lists RM's two commits and SPAN's move of `req_k_reentry_sound` as the answer-identical refactors (D191 addendum 2), and says
that TABLE's switch also changes `-e byte`.

## Standing questions

- **Regime.** Counts, not times: throughput, mostly few matches, one box, one compiler. Dense texts flip the sign, as the tables show.
- **Independent control.** Answers: libpcre2. Growth: loads counted by a driver that shares nothing with the emitter, shown able to fail on F1. The censuses share the compiler with what they count: they size a population and prove nothing about answers. The table's words and its texts are
  different lines of the same source, and neither enters the table.
- **What a check here cannot see.** The per-block check behind the ruled 30% called any continuation byte good, so it could not see the Thai loss. The property check cannot see a wrong share.
- **Regenerating the data.** The utf8 block moves on a new UCD version, a new constant, or an edit to the byte block's ASCII rows. Then the digest in every utf8 artifact's stamp moves, and the picks of up to 936 corpus patterns. No abi event. SPAN's rows read the rates, so its utf8 movers move too.

## Questions for the owner

### `table-order`: should all continuation bytes get one rate?

Your ruling is one fixed table at 30%, based on all of Unicode. Both tables below are that. They differ in one thing: how the table ranks the bytes 0x80 to 0xBF, which end every non-English letter, against each other.

- **(a), as ruled:** a byte is common when many characters are assigned to it.
- **(b):** they all get the same rate, so the search keeps today's choice among them.

| search | in | (a) | (b) |
|---|---|---:|---:|
| `ตลาด` (market) | Thai sentences | 20 times slower | no change |
| `日本語` | Japanese sentences | 2.1 times slower | no change |
| `Москва` | Russian sentences | 1.4 times slower | no change |
| `(?i)москва` | Russian sentences | 11 times faster | no change |
| `Straße` | German sentences | 14 times faster | 14 times faster |
| `porzuć` | Polish sentences | 5 times slower | 5 times slower |

Over 40 ordinary words in each of 32 languages, (a) makes 445 of 1,280 searches slower and 596 faster; (b) makes 27 slower and 292 faster. (a)'s extra gains are real: Korean, Persian, Tamil, Japanese and Arabic words get faster on average. (a) hurts 17 languages, (b) one, Polish.
Your bench run shows (a)'s losses as well. A table for one language, which you have asked for, can later give either choice its missing gains.

### `dense-in-new-byte`: may a search get slower on text that is full of the byte it newly looks for?

- *Example.* `(?<=status=)failed`. Today the search looks for `f`. The change would look for `=`, which is rare in most text. In English it does a sixth of the work, in a web log half. In a file of `status=ok level=info` lines `=` is everywhere, and it does 3.4 times the work. For `(?<=key=)[a-z]+` there it is 7.6 times.
- *Outside English.* `café` under `-e utf8`: today the search looks for the last byte of `é`, the table makes it `f`. In French it does 0.6 of the work, in English text 8.4 times, though from very little to little.
- *How large can it get?* On text made of nothing but the new byte, about 200 times for the lookbehind change and about 280 for the table. It stays linear: double the text, double the time.
- *How often?* Lookbehind change: 255 pattern-and-file pairs on real files, 25 slower, mean x0.40. Of the 11 everyday lookbehinds that change, 8 are slower on the key=value file and at most 1 on any other real file.
- *Why it cannot be designed away.* The compiler picks one byte without seeing the text. Whichever it picks, some text is full of it. In every loss counted on real text, the new byte was commoner in that text than the old one.
- *What a caller can do.* Each half has an off switch, and `--analysis` lets them supply their own rates.
- *What you said before.* On `(?<=é)x` you accepted such a loss for good: "someone wanting to search something as degenerate as a subject full of x's has to provide some assistence like an analysis". That is a precedent, not a standing yes, and key=value lines are not degenerate.
- *Leaning: yes*, as an exception under D186, for both halves. The byte chosen is the rarer one by the rates, and the gains on real text are larger and more frequent than the losses.

## Instruments

In `docs/dev/lanes/looklocdes2_evidence/`. Paths inside point at the lane's scratch directory.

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

# Two repairs before the timing night of the DFA captures

Status: RULED, 2026-12-27: review r400 (`docs/dev/reviews/2026-12-27-r400-capture-repairs.md`), its findings F1 to F7 folded in here.
Go for the build: D241; repair 1 is built first (lane caprepb), repair 2 after it (D241 addendum 1). Causes: `docs/dev/lanes/capwhy_report.md` B and C.

## The owner's page

Some patterns get slower when the fast engine fills in their groups. Two of the reasons are ours to repair.

**1. Writing down the answer.** For `(dog|cat|bird|fish)` the C compiler packs the match's start and end together and stores them
in one go. The next search needs the end and waits until it is unpacked. We will write the end as an unsigned number and the
start as a signed one: the same bytes, but gcc only packs neighbours of one type. In all 542 patterns that change engine the
packing in the search is gone (254 had it). In a quick run, finding every match of that pattern takes half the time through
`rx_next_n` (15.0 to 7.7 microseconds), and about a tenth less through `rx_next` or a loop over `rx_search`.

**2. Looking behind twice.** For `((?<=foo)bar)` the search finds `foobar` in one go, then reads `foo` again to know where it
stands. The first look has settled that, so pcrec can write the answer into the program. Both repairs together: 10.2 to 6.0
microseconds in the same quick run. These runs are hints; the timing night decides.

**What you should know.** Repair 2 reaches 3 of the 12 capture patterns that read twice. In the others the first look does not
settle the question, as in `((?<!abc)z)`. It also reaches 117 patterns as they are compiled today, `(?<=foo)bar` among them.
Repair 1 changes the C text of every pattern the fast engine searches. The search itself then rarely compiles differently;
the find-all functions around it do, by a few instructions. So the night must time today's patterns too. One use gets slower: an
ordinary loop that copies each match's start and end into its own record, because gcc reads the two as ONE 16-byte vector,
which now waits for two stores. Timed (lane caprepc): `([a-z]+)` takes 1.28 times as long, `\b` 1.09, the other nine shapes
1.00 to 1.07; a loop that does not copy takes 0.77 to 1.00. Patterns without groups whose matches are not empty wait like
that today. One pattern is over the 1.10 line set for this (review r402), so whether we accept it is OPEN.

## 0. Goals, in order

1. **Same answers** (every user): each moved pattern equals libpcre2 on every group, from every start.
2. **No joined store in a search** (find-all users): 0 of the 542 splits at gcc -O2 and -O3; today 254.
3. **No second read of proved bytes** (lookbehind users): where the skip's text fixes the start state, no table is read for it.
4. **One rule each**: the spelling of a span's end has one home; what a skip proves is stated by its row.

Not goals: the VM's own writer (1.6), a cheaper read where the state is only partly known (2.6), any new flag, any timing.

## 1. R1: the joined store

### 1.1 The cause, in gcc's words

gcc's straight-line vectorizer collects neighbouring stores into a group and prices the group. `-fdump-tree-slp-details` on two
equal pairs says "Detected interleaving store of size 4", then vectorizes. With the repair it says "not vectorized: no grouped
stores in basic block". Stores of different types are never put in one group, so no price is asked. One pair alone is joined too
when both values are the same (an empty match, `\z`): that is how 88 of today's DFA artifacts have the join without any group.

### 1.2 The form

    capture_spans[0][0] = (ptrdiff_t)match_start_position;
    *(unsigned __PTRDIFF_TYPE__ *)&capture_spans[0][1] = (unsigned __PTRDIFF_TYPE__)((ptrdiff_t)match_end_position);

- **It is plain C.** An object may be accessed through the unsigned type that corresponds to its own (C11 6.5¶7), and the
  stored value reads back unchanged, `PCREC_UNSET` included. `__PTRDIFF_TYPE__` is predefined by gcc and clang and makes the type
  the corresponding one by construction; `size_t` would be right on most targets only.
- **That it helps is a property of gcc**, so section 3 checks it. The text names no compiler and asks for no flag.
- Every span end the writer writes takes this form, group 0's and each fixed group's. Neighbouring slots then never share a type.
- The value is cast to the unsigned type too, around the WHOLE of it (`end - 3` and `PCREC_UNSET` included). Without that cast gcc and
  clang warn under `-Wconversion` (r400 F1: 2 warnings where today's text has none), and a user with `-Werror` loses the build.

### 1.3 What was tried

Seven patterns, joins in the search function (`caprep_evidence/forms.txt`):

| form | gcc -O2, -O3 |
|---|---|
| all starts, then all ends; group 0 last; starts and ends in two `if`s; ends through a second pointer; equal groups copied from group 0 | joined, as today |
| an empty asm between the pairs | refuted by capwhy where the start is `end - width` |
| the end unsigned, group 0 only | the match's own end is free; 25 of the 542 still join later groups |
| **every end unsigned** | **none** |
| every start unsigned instead | none in the search; no better, and the start is read as often |

- **-O2 and -O3, all 542 splits:** 254 patterns with a join before, 0 after, at both levels. In 525 of the 542 the search function at -O2
  is the one `-fno-tree-slp-vectorize` gives; the other 17 were not looked at one by one.
- **gcc -O1, -Os; clang 21 -O2, -O3:** no join before or after (the seven patterns). `-march=x86-64-v3`: as -O2. With
  `-march=native` (AVX-512) the instruction count that finds joins misses some of today's, so it is no evidence there.
- **arm64, by reading only:** the grouping test is in gcc's target-independent part, so the form holds there too. The two stores can still
  become one `stp`, which takes two integer registers and joins nothing; clang writes exactly that, before and after.

### 1.4 The reader: `<p>__step`

The iterator reads the end back from `c[0][1]`. Two questions:

- **Keep it in a local?** No. The search is a separate function that returns 1, so a local needs a new return value on every
  search body. A hand-made version was no faster than the stores alone (7.8 against 7.7; 3.1 against 2.8; hints).
- **Read it with the same type? Yes.** Where gcc does inline the search into the iterator, a signed read after an unsigned store
  is not always forwarded: 51 default artifacts got a store followed by a reload of the same slot. With the read spelled as the write,
  none has it. The step does so where the DFA writer wrote the span; a step over the VM's search keeps today's text.

**A caller that reads the span as one vector** (r400 F3, r402 F2) waits for the two stores. It need not be written by hand:
gcc -O2 makes the one 16-byte load from the plain C `out[t].s = c[0][0]; out[t].e = c[0][1];` with the next start taken from
the span. Timed, new over old, that copying loop: `([a-z]+)` 1.28, `\b` 1.09, `((?<=foo)bar)` 1.07, `(dog|cat|bird|fish)`,
`(a(b(c)d)e)` and `(?m)$` 1.04, `(?m)^`, `x*`, `b|c`, `[a-z]+` and `^|$` 1.00; the loop that does not copy 0.77 to 1.00
(`docs/dev/lanes/caprepc_evidence/copytime.txt`). The same caller, instruction for instruction, on both sides: with the two
ends read one at a time `([a-z]+)` is 0.81 to 0.91. Default `[a-z]+`, never joined, costs the copying loop 76 cycles a match
against 48 for the plain one already. r402 ruled 1.10 on every pattern for the acceptance to stand: OPEN, main's.

### 1.5 The build

- One function in `src/gen/emit_dfa.c`, `pcrec_span_slot`, returns the text of span slot (group, side); one beside it, `span_store`, the whole
  statement that writes a value there. `emit_group0` and `emit_fixed_group_fill` write through `span_store`, `emit_step` reads through
  `pcrec_span_slot`, told by `PcrecIterText` who wrote the span. `emit_dead_group_fill` stays: it stores constants, and nothing waits.
- No condition on the number of groups: the empty-match case above shows that one pair joins too.
- Comment in the artifact: one line, "the end is stored as unsigned so that the compiler keeps the two stores apart".

### 1.6 What it does not touch

The VM's writer (`vm_emit_search_body`) copies slots into spans and joins them as well: 507 of 2,621 default VM artifacts have a
join in a search or iterator function. The same spelling there leaves 374, so it has causes of its own. It is not in this unit; see the report's Decisions.

## 2. R2: the start state after a proved landing

### 2.1 What happens today

The skip lands at `c - K`, `c` being where the needed run or byte was found and K its greatest distance from the match start. The
start state there is a function of the bytes before the landing: `<p>_prime_fwd` walks up to `before` of them, then
the start column is read at that row and the last byte's class. The kit's search may already have tested those very bytes.

### 2.2 The fact: `PcrecBehind`

*For a landing: the byte sets the search text has tested at offsets -1, -2, .. -m from it, with no gap, at every
landing it yields.* It is stated by the row whose skip lands, and read by the writer of the start. m = 0 means "nothing proved".

- Every NEXT and FIRST row answers it, as a new argument of `SAYS_NEXT` and `SAYS_FIRST`, so a row cannot forget. The handoff rows
  give the function below; every other row gives `BEHIND_NOTHING` (the offset rows test offsets of 0 and more only, `ofs_test_of`).
- It says what is TESTED, never what is true of every match. The landmark context says "each match has `foo` here"; the kit may leave
  that test out (its row PC2, or `--memfn=no-pres-ctx`), and a constant start would then report matches that are not there.

**Where the sets come from**, for offset d from the hit `c`:

| d | source | today |
|---|---|---|
| inside the run's verified stretch, `run.ver_lo` for `ver_len` | the run's position sets | in the kit's reply |
| 0, a one-byte landmark | that byte | known |
| -1 .. -w, the context | pcrec's own sets, only where the kit's row is PC1 | the sets known; **PC1 or not: in no reply** |

**The kit's part (a request, main files it when repair 2 starts): ONE yes/no field of `mf_result`**, "the landmark's stated context is tested", 0 when
undecided or PC2, filled where the kit decides `pc` (r400 F4). The context is pcrec's own statement (`kit_pres_ctx`), and the kit checks
all of it (PC1) or none (PC2). So pcrec has the sets, and `PcrecBehind` is derived from that statement and two replies (`run.ver_lo`/`ver_len`
and this field); a proof copied back would state the same sets twice. If the kit ever checks part of a context, the field becomes a width.
It belongs to the define's result, not to `mf_class`: PC1 is decided at the define only, and a trace build demands that an ask and a define
give equal classes. Of the 117 default patterns, 32 need only the run's stretch and can be built without the kit.

### 2.3 Each place a start is written

| place | rule |
|---|---|
| **the restart** (the move in `emit_req_landmark_move`) | the scan moved, so the landing is `c - K` exactly, for either sign of K: the fact holds |
| **the entry, K at or below 0** | the hit is never below `search_from + K`, because the run's least and greatest offsets are equal there (`pcrec_run_omin`). The landing is `c - K` even when that is the search's own start: the fact holds |
| **the entry, K above 0** | the landing may be the search's own start, whose bytes before nobody has tested: today's read. The rule asks "least offset equals K", not the sign |
| **no move at the restart** | the scan keeps its own state (K182); nothing is written, as today |
| **utf8 round-up** | the landing can slide forward past the proved bytes: the fact holds only where the byte AT the landing is proved to begin a character |
| **the anchored and the retry machine, the reverse pass** | no skip lands there: today's read |
| **the subject's start** | a tested byte at -1 exists, so the "is there a byte before" test goes with the read |

### 2.4 The constant

`landing_state(machine, fact)`, in `src/ir/dfa.c` beside the column's accessors:

1. If m reaches `before`, begin in row 0 and step the last `before` sets: that is the run-time walk itself. Otherwise begin in ALL rows
   (whatever lay further back) and step the m sets. On a one-byte (`seeded`) machine only the last set counts.
2. Step every row by every byte of a set, through the same priming table the artifact would carry.
3. At the last byte take the column's cell for (row, byte). **One value for all: the constant. Two values: none, today's read.**

So a constant is written only where today's read gives that value for every text the skip lets through. It is constant folding; no
argument about the language is needed, and `s0-fresh`, the accept replay and the dead-cell guard stay as they are. Cost: rows x 256 x m steps, once.

### 2.5 The writer, and what must no longer be written

- `seed_cell_at` (restart) and the entry's initializer ask `landing_state` first and write the number.
- **The unused tables must go**, or the harness's `-Werror` refuses the artifact (seen in the trial). The start column is written in
  the body, after the skip is defined: it is left out where no start reads it. 19 default patterns have only one of the two places constant and keep it.
- **The priming walks and their tables stand ABOVE the skip in the file**, before the kit has decided. `prime_pool_emit` runs once, before
  ALL entries, and its walks are called by the search, by match-here (`Job.adfa`) and by the find-all retry (`Job.nedfa`, written last). Build:
  buffer everything from today's `prime_pool_emit` call to the last entry (in a split: the prefilter's entry), then write the walks' tables for
  the sides `seed_prime_call` really asked for, then splice the buffer. `prime_machine_walked`, the prediction of that set, is then deleted;
  `dfa_walks` stays, the iterator and the retry ask it. Three things hang on the order (r400 F5):
  1. `prime_walk_emitted[]`, which `seed_prime_call` reads, is false while the body is written, so every primed compile would end in the
     internal error: the flag must come to mean "asked for";
  2. the first to ask the table pool for a content names it, so the walks' asks stay in `machines[]` order, for byte equality;
  3. the second `pcrec_tbl_emit` (the character-stepped tables) flushes whatever is pending into the buffer it is called on.

  This step lands first and alone; its artifacts must be byte-equal to main's.

### 2.6 Reach, and what stays

Corpus of 7,329 patterns; "patterns" are compiles whose text moves:

| compile | patterns | |
|---|---|---|
| default | 117 | 105 DFA artifacts, 12 prefilters of a VM artifact |
| `--no-captures` | 114 | 108 and 6 |
| the split (lever on) | 3 | `((?<=abc)z)`, `((?<*abc)z)`, `((?<=foo)bar)` |

The other splits with a primed start keep today's read: three negative lookbehinds (nothing tested), four partly proved (`((?<=a|bc)z)`: after
a `c` the state depends on the byte before), two with a set at each place (`((?<=ab|cd)z)`: the test lets `ad` through).
Default patterns that stay for the last two reasons: 37 and 17. They are listed, not designed.

**What users write** (r400 F6; the corpus holds odd lookbehinds). Ordinary ones get the constant at both places in a split: `(?<=foo)(bar)`,
`(?<=foo)(bar|baz)`, `(?<=foo)(ba[rz])`, `((?<=foo)bar)`. The likewise common `(?<=id=)(\d+)`, `(?<=@)([a-z]+)` and `(?<==)(\w+)` are out of reach for
another reason: their skip looks for the lookbehind's own first byte, so there is no hand-over; `(?<=id=)(\d+)` reads the primed start once per search.

## 3. Checks the build needs

Repair 1's sabotage rows are S5790 on (lane caprepb's report has the list); repair 2's are TBD.

| check | goes red when |
|---|---|
| **R1, the text:** `success_writer_scan.py` counts the `span_store` calls of each writer beside its literal writes. The value and slot of such a call are arguments, which the scan cannot read in a literal (`"%s = "`, r400 F2), so it refuses a slot text and a `"%s = "` in a writer that are not `span_store`'s | a new site or a new writer spells the end itself |
| **R1, warnings:** the witnesses' artifacts built with `-Wconversion` by gcc and clang: no more conversion warnings than the same text with signed ends, none in a DFA artifact | the cast on the value is lost, whole or in part |
| **R1, the machine code:** 16 witnesses (each finish that writes a span, the match-here delegate, an empty match, 1 to 4 groups, a compound artifact) at gcc -O2 and -O3: no two-register join in the search and iterator functions | gcc joins again, by a new site or a new gcc |
| its control: the same text with the unsigned type taken out must show the join in the 13 marked for it (under another gcc than 15: in one at least) | the detector or a witness has gone blind |
| **R1, the reader:** no store of a span slot followed by a load of it in those witnesses (`(?:a\|\|b)` has it with a signed read) | the step and the writer disagree on the type |
| **R2, at run time:** test-only `--harness=landing-state-check` keeps today's read and traps where it differs from the constant; run over every mover's subjects | the constant is wrong, or the kit names a byte it does not test |
| **R2, the answers:** every mover against libpcre2 from every start, with a search beginning inside the lookbehind's text | the same, by another road |
| **R2, no context test:** `(?<=foo)bar` under `--memfn=no-pres-ctx` must carry the walk and answer alike | the fact is read from the statement and not from what is tested |
| **R2, the population:** floors 100 (default) and 3 (split); a floor on movers whose RESTART runs | the fact silently answers "nothing" |

Plants: the constant one state off, at the entry and at the restart; "all rows" replaced by row 0 where m is short; the entry's rule dropped
for K above 0; the round-up rule dropped; the context's sets read where the row is PC2; the unsigned type dropped in group 0, in the fill, in the step; the cast on the value dropped.
In the trial, the restart's constant planted wrong was caught in 24 of 120 patterns only (98 of 509 in the review's generated ones, r400 F7): the
others never restart on their subjects. So the restart needs subjects made for it, a false start and then a real match, and its floor
counts restarts REACHED per pattern, not patterns that have a restart.

The R1 machine-code check runs on x86-64 with whatever gcc is there, CI's included, and says SKIP elsewhere: only gcc 15.2 and clang 21 were
tried, and gcc's test of the types is only believed to be older (r400, "Not run").

**The timing night's shapes** (r400 F3, F6), default: `(?m)$`, `\b`, `(?m)^`, `x*`, `(?:a||b)`, `b|c`, `foo`, `[a-z]+`, `\d+`, `dog|cat|bird`, and at least three
of the longer bodies of section 4; the splits, with `(?<=id=)(\d+)` and `(?<=foo)(bar|baz)` among them. Each through `rx_next_n`, `rx_next`, NULL spans and
a loop over `rx_search`, and the copying loop: `rx_search`, start and end copied into a struct array, the next start from the span (r402 F2). The texts are long enough that the branch predictor cannot learn them (4 MB, or many different ones), never a
short random text read over and over; every cell near its limit runs at several code placements, in steps of 16 bytes.

## 4. What moves

| | C text | machine code, gcc -O2 |
|---|---|---|
| R1, default, DFA artifacts | 4,170 of 4,170 | 3,170: 2,952 with the same number of lines, 177 shorter, 41 longer |
| R1, default, VM artifacts with a DFA prefilter | 1,638 of 2,621 | 13 |
| R1, the split (lever on) | 542 of 542 | 512 |
| R2, default | 117 | 117 |

- Where the 3,170 differ (every 9th artifact, 464, label names ignored: 344 differ): the iterator functions, `rx_next_n` 341, `rx_next` 263,
  `rx__one_local` 229. The search functions differ in 7 at most. In `b|c` it is two zeroing stores for one 16-byte store, and swapped comparisons.
- The step's read causes most of it: with the write alone 970 differ, but then the 51 reloads stay. Four other spellings of the read were no better (`step_diff.txt`).
- Joins in search and iterator functions, default DFA artifacts: 88 patterns before, 0 after.
- **The final text** (lane caprepb, corpus of 7,337 with four new shown patterns; `docs/dev/lanes/caprepb_evidence/sweep.txt`): 546 splits, joined 258 before
  and 0 after at -O2 and at -O3. The default counts are the table's. With the new spellings undone every artifact equals the base's, but for ten
  patterns whose WHY string states the size of an attempt over a size cap: it names 60 bytes more. No route moved.
- **The 41 longer bodies** are listed there by pattern, with the functions that grew. 15 are `a?` and its like, +11 lines in `rx_next_n`: in `a?`
  gcc writes one exit of the loop twice. 18 are +1 or +2; in the one read (`x.y` in utf8) only registers and the order of moves
  differ. The largest are `(*UCP)\b\w*` in utf8 and its two like (+26), `a|` in utf8 (+17) and
  `(?<=[éà])[éà](?=[éà])` in utf8 (+14). For the night: these three and `a?`.
- Both are program text only: `abi` stays 121 and (B) is re-pinned (D207). R1 moves nearly every pinned DFA artifact, so it lands alone.
- Spec: for R1 only the emitted lines quoted in `tuning.md` §2.19. For R2 one sentence in `match_api.md` §6.3.4 where the `handoff` row says that the state is re-seeded. No flag: neither form adds work to a search.

## 5. Units

R1 is built (lane caprepb, `docs/dev/lanes/caprepb_report.md`).

| unit | what | size | needs |
|---|---|---|---|
| R1 | the slot function, the step's read, the three checks | S | nothing |
| R2a | body first, then the priming tables: byte-equal | S | nothing |
| R2b | the fact, `landing_state`, the rows' answers, the run's stretch only (32 patterns) | M | R2a |
| R2c | the context's sets from the kit (the other 85, and the three splits) | S | the kit's `mf_result` field |

The timing night needs R1 and R2c; R2b alone repairs none of the three splits.

## 6. Standing questions

1. **Measurement regime.** RELEVANT only as a warning: every ns here is a hint (one text full of matches, warm, this Zen 4, gcc 15.2). Counts are read
   from compiler output. The verdict is the timing night's, default movers included (D241).
2. **Independent control.** RELEVANT. R1: `-fno-tree-slp-vectorize` and the text without the unsigned type. R2: the run-time read shares the priming table with the
   constant, so it checks the fact and the folding, not the table; libpcre2 checks the table. Populations are counted by compiling the corpus.
3. **What moves on regeneration.** NOT RELEVANT: no table, measured constant or data file is added.

## 7. Reproduce

`docs/dev/lanes/caprep_evidence/`: `r1.patch`, `r2.patch` (trials; R2 reads the kit's record directly and leaves the unused tables in), `forms.py`, `sweep.py`,
`rd5.py`, `rd9.py` (section 4), `ans.py`, `hint.py`, `vmw.py`; output in `forms.txt`, `sweep.txt`, `bodies.txt`, `step_diff.txt`. The trials ran in borrowed copies.

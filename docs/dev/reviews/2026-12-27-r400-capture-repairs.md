# r400: design of the two captures repairs (lane/caprep dd1a594e1), before the build

Subject: `docs/design/dfa_engine/capture_repairs.md`, its lane report and evidence. One critic (opus), read only.

**Verdicts. R1: READY WITH LISTED FIXES (F1, F2, F3). R2: READY WITH LISTED FIXES (F4, F5, F6).** No wrong answer was found in either.

Runs: trial patches `r1.patch` and `r2.patch` in borrowed copies; scripts in `/var/tmp/pcrec-pcrec/scratch/r400/w`. Every ns is a HINT
(one text full of matches, this Zen 4, gcc 15.2, min of 11, shuffled link orders), never a verdict.

## Findings

**F1 MEDIUM, CONFIRMED. The C text of 1.2 is not silent under `-Wconversion`, as 1.2 says it is.**
`*(unsigned __PTRDIFF_TYPE__ *)&capture_spans[0][1] = (ptrdiff_t)e;` converts signed to unsigned. `(dog|cat|bird|fish)`: today 0 warnings,
with R1 2 `-Wsign-conversion`, from gcc and from clang (gcc's `-Wconversion` includes it in C). A user with `-Wconversion -Werror` loses the build.
No check of section 3 sees it. The value cast to `(unsigned __PTRDIFF_TYPE__)` instead: 0 warnings with both, and still no join at -O2, -O3, v3, v4.
Disposition: FIX in 1.2. Dead groups (`PCREC_UNSET`) and `end - k` need the cast around the whole value. Add one check: a witness set compiled with
`-Wconversion -Werror`, by gcc and clang.

**F2 MEDIUM, CONFIRMED. The slot function blinds the writer scan that section 3 relies on.**
`success_writer_scan.py` reads `A[i][j] = ` inside a string literal. With the slot text an argument, the literal is `"%s = "`, a spelling the
scan's own header lists as unseen. On the r1 copy: 2 FAIL, `emit_group0` 1 write (row says 2), `emit_fixed_group_fill` "finds no write".
Lowering the counts would turn it green with the ends unread. Disposition: FIX in the design: say how the scan reads the new form (count calls of
the slot function per writer, and refuse a `"%s = "` whose argument is not one), with a plant for a writer that spells the end itself.

**F3 LOW, CONFIRMED as hints. Two sentences on the gain, and the shapes for the night.**
"15.0 to 7.7" is `rx_next_n` alone. One pattern, one change at a time, 24 link orders, mean ns:

| `(dog\|cat\|bird\|fish)`, find-all | next_n, 64 at a time | next_n, 1 at a time | rx_next | caller's loop on rx_search |
|---|---|---|---|---|
| today | 15179 | 15045 | 15146 | 15070 |
| R1 | 7804 | 8503 | 12932 | 13898 |
| R1, writer only (step reads signed) | 7783 | 8442 | 12971 | 13895 |
| today, `-fno-tree-slp-vectorize` | 7774 | 8529 | 12951 | 13902 |
| R1, group 0 joined again by hand | 15198 | 15207 | 15050 | 14933 |

So the join IS the cause, tested both ways, and the repair also helps outside our iterator. The owner's page should say "half through `rx_next_n`,
about a tenth through the other two". It also gains on patterns without groups where a match is empty: `(?m)$` 0.68 to 0.84, `\b` 0.65 to 0.83 (the 88 joined pairs).
One use gets slower: a caller that reads a span as ONE 16-byte vector and takes its next start from it now waits for two stores: `(a(b(c)d)e)` 1.24, `\b` 1.16,
`(?m)$` 1.15, `(dog|cat|bird|fish)` 1.08, `((?<=foo)bar)` 1.06. A plain `memcpy` of the span with the start read from the array does not lose (0.76 to 1.00).
Group-free patterns with non-empty matches already store in two, so they behave that way today.
Disposition: correct the page; ACCEPT the vector reader and name it in the design. Night shapes, default: `(?m)$`, `\b`, `(?m)^`, `x*`, `(?:a||b)`, `b|c`, `foo`,
`[a-z]+`, `\d+`, `dog|cat|bird`, each through `rx_next_n`, `rx_next`, NULL spans and a search loop. In hints none of these lost over 3 % (`b|c` through
`rx_next` 1.03). I did not isolate the 41 longer bodies; the build lane should list them, and the night take at least three.

**F4 MEDIUM, by reading. The kit request asks for more than is needed: one yes/no, not a per-offset proof.**
The context is pcrec's own statement: `kit_pres_ctx` reads it from the site, and `kit_pc_ask` (memfn/src/presence.c) checks all of it (row PC1, `checked` = all
w bits) or none (PC2). The kit has no third outcome. So the only fact that crosses is "the landmark's stated context is tested". pcrec has the sets.
A proof copied back through `mf_result` states the same sets twice, and the seam then needs a check that they agree.
Disposition: FIX 2.2: the request is one field of `mf_result` (0 when undecided or PC2), filled where `pc` is decided. `PcrecBehind` is then derived from pcrec's
statement and two replies (`run.ver_lo/ver_len`, this field), and is no second statement. If the kit ever checks part of a context, the field becomes a width.

**F5 MEDIUM, by reading. "Body first" (2.5, R2a) names too small a body.**
`prime_pool_emit` runs once before ALL entries. Its walks are called by the search, by match-here (`Job.adfa`) and by the find-all retry (`Job.nedfa`), which is written
last, in the iterator's block. Buffering the search body alone loses the walks of the other two. Three more things hang on the order:
`prime_walk_emitted[]`, which `seed_prime_call` reads and which is false while the body is written, so every primed compile would end in the internal error;
the pool's order, where the first to ask for a content names it, so the walk's asks must stay in `machines[]` order for byte equality;
the second `pcrec_tbl_emit` (the character-stepped tables), which flushes whatever is pending into the buffer it is called on.
`dfa_walks` itself stays: the iterator and the retry ask it. Disposition: FIX 2.5: buffer everything from today's `prime_pool_emit` call to the last entry
(in a split, the prefilter entry), turn the flag into "asked for", and list these three.

**F6 LOW, CONFIRMED. "3 of 12" understates the reach for users.** The corpus holds odd lookbehinds. Asked of the trial compiler, ordinary ones get the constant at both
places in a split: `(?<=foo)(bar)`, `(?<=foo)(bar|baz)`, `(?<=foo)(ba[rz])`, `((?<=foo)bar)`. The likewise common `(?<=id=)(\d+)`, `(?<=@)([a-z]+)`, `(?<==)(\w+)` are
out of reach for another reason: their skip looks for the lookbehind's own first byte, so there is no hand-over; `(?<=id=)(\d+)` reads the primed start once per search.
Disposition: add both sentences to 2.6; put `(?<=id=)(\d+)` and `(?<=foo)(bar|baz)` in the night's set. No design for the second kind now.

**F7 LOW, CONFIRMED. The restart is weakly exercised.** With the restart's constant planted one off, my generator caught 98 of 509 patterns, the lane 24 of 120.
Both mostly never restart. Section 3 already asks for made subjects and a floor on movers whose restart runs: keep both, and count REACHED restarts per pattern, not patterns with a restart.

## Is it worth its size (question 9)?

Yes, after F4. The two causes account for the whole loss of `((?<=foo)bar)`, a common shape, and R2b/R2c shrink: the kit part is one field. The repaired three are three
because all else in the corpus is negative, alternated or partly proved, where no constant exists. I found no smaller general form that reaches them:
R2b alone reaches none of the three, and a constant argued from the language instead of the text is refuted by the design's own `no-pres-ctx` case.

## Section 3: what passes every check

- F1 (warnings) and a scan with lowered counts (F2) pass all of them today.
- A wrong priming table passes the trap, as the design says; libpcre2 is the control there, on subjects that reach the place.
- A join in a pattern outside the 12 witnesses: accept, but the build should run the 542-split sweep once at -O2 and -O3 on the FINAL text (cast and step included).
- The other rows go red for their reason, by reading. Not planted one by one.

## Probed and held

- **R2's constant, 3,708 generated patterns** (alternated, negative, nested, variable and `(?<*` lookbehinds, `\b` and `\B` beside them, `\K`, `(?m)^`, caseless, utf8, loops),
  constant and run-time read both written, trap where they differ, 150 subjects each, every start, against libpcre2: 0 traps. 281 have it at a restart with K above 0,
  37 with K below 0, 11 under `--memfn=no-pres-ctx`. Another 776 with the constant alone: 0 wrong answers from it.
- **Nine differences, none from the subject.** Eight are the driver's `?` mark on match-here with `\K` inside a loop or an alternative; main's compiler gives it too for the one I
  re-ran, and for plain `(?:\Kxbc){1,3}`. One is `(?<=(?<!x)a\w)éaca` in utf8 on ` xaaéaca` searched from offset 4: libpcre2 reports a match, main and the trial none. By the
  pattern's meaning pcrec is right (an `x` stands before the `a`). It looks like PCRE2 not looking far enough back for a nested lookbehind. For main to file or drop.
- **Utf8 round-up, SYNC and length-fold walks, a start near the subject's beginning:** the folding steps all rows when the proof is short, so each is covered (reading and the runs above).
- **R1's legality:** the signed and unsigned types of one width may alias (C11 6.5p7); silent at `-Wall -Wextra -Wcast-qual -Wstrict-aliasing=1 -Wcast-align -Wpedantic`, gcc and clang;
  builds with UBSan and ASan. The spec promises no C++, and today's artifact does not compile as C++.
- **R1's answers with the step's read and F1's cast, at -O2 -Wall -Wextra -Werror** (the lane had not run the step): 19 artifacts, 9 of them splits, 12,212 matches, 0 wrong.
- **Other targets:** `-march=x86-64-v3`, `-v4`, `-mtune=intel`, `-mavx512vl`: no join in the search on two patterns; `(dog|cat|bird|fish)` has one today at v4 and native, none after at either.
- **Simpler forms:** none found. A `volatile` store would also part the two, but by reading it forces the iterator to reload the end every time.

## Not run

gcc 14 and 16 (only 15.2 and clang 21 are here): the type test in gcc's grouping is BELIEVED older than 14, unchecked. So the machine-code check must run on each gcc that CI has.
arm64. `make test`. A caller compiled in one unit with the artifact. A corpus-wide answer run of R1's final text: queued behind another lane and withdrawn; the build lane owes it.

## RULED (main, 2026-12-27)

F1: FIX, the value is cast to the unsigned type, with the `-Wconversion -Werror` check (gcc and clang). F2: FIX, the scan reads calls of the slot function and refuses an unread form; a plant for a writer that spells the end itself.
F3: FIX the owner's page (half through `rx_next_n`, about a tenth through `rx_next` and a search loop); the vector reader is accepted and named; the night's shapes are taken over as listed; the 41 longer bodies are listed by the build lane.
F4: FIX, the kit request becomes one field, filed when repair 2 starts. F5: FIX in 2.5, repair 2's. F6, F7: FIX the text of 2.6 and section 3; both patterns go into the night's set.
Not run: the build lane owes the corpus-wide answer run and the 542-split sweep on the final text. The PCRE2 difference is U29's mechanism (nested lookbehind, UTF mode, interpreter only); added there. R1 is built now; R2 after it (D241 addendum 1).

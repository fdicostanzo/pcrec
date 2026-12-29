# Searches that read the same text again

Status: STUDY, nothing built (lane reread, 2026-12-23, pcrec 0.2.0-beta at main 8da0ecf2a). It covers one bug class: K199, K201, K202,
and their relatives K192 and K195. Numbers are instruction or load counts, not times, unless a line says otherwise.
Scripts and outputs: `docs/dev/lanes/reread_evidence/`; how to run them: `docs/dev/lanes/reread_report.md`.

## 1. The answer in short

- **The class.** A search starts many scans over one text. Two scans that stand in the same state at the same place read the same
  rest and find the same thing, and nothing remembers that. All of K195, K199, K201 and K202 are this.
- **Reach.** 4 of 79 realistic patterns, 113 of 5,818 measured corpus patterns. Two of the four realistic ones are plain DFA
  patterns that repeat between the calls of a find-all, one is K195's kind, one is a backreference.
- **PCRE2.** Most of the class is quadratic there too. The cases where pcrec alone is quadratic are mainly K195's kind: a log
  pattern, `\b(?:ERROR|FATAL|CRIT)\b.{0,200}?\b(?:timeout|...)\b`, grows x15.3 for four times the text here and x4.3 in PCRE2.
- **Recommendation.** One mechanism, a **scan memory** (section 5): a scan leaves a few marks, "at this place, in this state, the
  scan went on to find this", and a later scan that meets a mark takes the answer. A hand-made prototype makes K195, K199, K201 and
  K202 grow with the text, with no different answer in any comparison. First step: K195 only, inside one call, no contract touched.
- **It is not free yet.** On ordinary text the prototype costs a carrying pattern 6 to 8 % more instructions in the median, and
  35 % on the attempt scan. The project's rule for a change of this kind is "no regime slower beyond noise" (D186), so the first
  step has to earn its price before it lands.
- **What it does not cure.** The backtracking VM's own repeated reading: backreferences, `a++a`, `foo(?=.*bar)`. That is half
  of the corpus rows and more; section 7 says what I would do about it, which is nothing now.

## 2. Goals

In this order when they conflict:

1. **No answer moves.** For everybody. Measure: 0 different spans or give-ups, on the text each pattern reads worst and on random ones.
2. **Ordinary text pays nothing.** For users with no problem. Measure: instructions within noise of today (D186).
3. **The class goes, not a pattern.** For users whose text an outsider controls. Measure: instructions per byte flat (x4 to x4.6 for
   x4 text, a slowly growing factor allowed) on all four K witnesses and the realistic rows.
4. **Little state.** For callers of the iterator. Measure: bytes added to `rx_iter`, which is 64 today.

Not goals: making the VM linear; beating PCRE2 on shapes where it is quadratic too; a flag per shape.

## 3. Which shapes, how many

### 3.1 Where a scan starts

Read from the emitted loops. "Again" says what makes the next scan cover the same text.

| Form | A scan starts | Again when | Inside a call | Across a find-all |
|---|---|---|---|---|
| Attempt scan (`^`, `\A` or `\G` on some branch) | at every position | an attempt reads far and fails | yes: K199 | yes |
| Attempt scan, line starts (`(?m)^`) | after every newline | the body crosses lines | yes: K202 | yes |
| Ordinary scan, forward | once a call | it reads far past the match to look for a longer one | no | yes: K201 |
| Ordinary scan, reverse pass | once a match | never: it stops at the call's start, which is past the last match | no | no |
| Pre-scan in front of the VM, forward and reverse | after every failed attempt | the candidate is long or the scan overshoots it | yes: K195 | yes |
| Walk back from the end (`$` patterns) | once a call | not seen for a plain DFA | no | no |
| Cover window, no machine (fixed width) | once a call | never: the window is bounded | no | no |
| VM attempt | at every candidate | the attempt itself reads far (repeats, lookaheads, backreferences) | yes | yes |
| Iterator step | at the last match's end | inherits the row of its engine | as above | as above |
| `<prefix>_match` answered by a search | at the asked position | the caller asks at many positions | one call can read everything | the caller's loop |

The last row is not in any K entry. An attempt-scan artifact answers "match here" by searching the whole text and then looking
whether the match began here (stamp `RX_DFA_MATCH "search-filter"`). RUN: `(?:^|b)[a-c]+\d`, one `rx_match` at position 1 of a text
of `x`: 16,383 loads in 16 KiB, 65,535 in 64 KiB; the same pattern without the `^` arm: 1. 83 corpus patterns and 1 realistic one.

### 3.2 The census

For each pattern, texts are made from its own machine (a way in, then a loop that records no match, repeated) and from its literals,
and loads of the text are counted at 1 and 4 KiB and confirmed at 4 and 16. A row is flagged when loads per byte grow with the text. The four K witnesses
and two more, put in as a control, were all flagged.

| Set | Measured | Flagged | In one call | Only across a find-all | Not measured |
|---|---|---|---|---|---|
| Realistic (bench capability, log and email sets) | 79 | 4 | 2 | 2 | 0 |
| Corpus (every `.rxt` pattern that compiles) | 5,818 | 113 | 107 | 6 | 40 |

Not measured: 33 patterns with callouts, which my driver does not build, and 7 whose cost runs away at 4 KiB (backreferences and
nested lookbehinds in the VM). 578 corpus patterns are refused by the compiler and are not in the table.

| Flagged corpus rows by form | Rows |
|---|---|
| VM with no scan (nearly all backreferences or a variable tail before `$`) | 61 |
| Pre-scan + VM | 49 |
| Ordinary scan, across a find-all | 3 |
| Attempt scan alone | 0 |

So K199's and K202's shapes are real, and no corpus pattern has them: they are known from reviews only. **Limit:** a pattern is
"clean" when no text I made shows the growth. That is evidence, not a proof.

The realistic four, at 64 KiB:

| Pattern | Grows | PCRE2 for x4 text |
|---|---|---|
| `(?i:sleep\s*?\(.*?\)\|benchmark\s*?\(.*?\,.*?\))` | across a find-all | x15.8 |
| the email pattern with a quoted local part | across a find-all | not obtained; a corpus pattern for the same language: x15.4 |
| the log pattern of section 1 | in one call | x4.3 |
| `<([a-zA-Z][\w:-]*)(?:\s[^>]*)?>.*?</\1\s*>` | in one call | x15.8 |

## 4. PCRE2, and what the answer itself forces

With its limits off, PCRE2's interpreter is quadratic on 85 of the 113 corpus rows and linear on 27 (1 not obtained). On the K
witnesses, interpreter / JIT:

| Witness | PCRE2 |
|---|---|
| K199 (lookbehind, some branch `^`) | quadratic / quadratic, unless its test for a needed byte ends the search first |
| K202 `(?m)^a[^q]*q$` | quadratic / linear |
| K201's pattern with an atomic group | linear / linear |
| `a(?:[^q]*q)?`, K201's shape without one | quadratic / quadratic |
| K195 `(?>a\|ab)*c` | linear / linear |
| `foo(?=.*bar)` | quadratic / quadratic |

**Nothing regular is forced.** For a pattern a DFA can match, all matches of a text can be found in time proportional to the text, so
every DFA row and every pre-scan row is pure repetition. For backreferences no such bound is known to me, and I claim none.

## 5. Cures against shapes

Earlier rulings that bind here, quoted:

- D8: "`^` (N_BOT) needs a position-dependent BOT variant in the REVERSE machine ... which the DFA does not build", and "Revisit-when:
  the reverse BOT variant is built". D66 then moved the work to the general form: "optimize the CORE lookbehind-anchor form, not ^'s
  special case". The open plan row is [ENG-ABS-CARET].
- D164, on `foo(?=.*bar)`: the success side of a find-all "stays quadratic until [FINDALL-NEXT]'s caller struct can carry "Z found at q"".
- D165: "`<prefix>_search` stays one-shot and stateless", and find-all state goes into `rx_iter`, whose growth is "an abi event".
- K195: "stop asking once the re-runs have read too much" was built three times and closed. Its note names the shape left over:
  "keeping the accept already in hand ..., which prices nothing". The scan memory is that shape, made general.

| Cure | Cures | Cost with no problem | Contract | Smallest first step |
|---|---|---|---|---|
| (a) one pass for all starts: `^` joins the ordinary scan | K199 | none, mostly a gain; a loss on line starts | none | [ENG-ABS-CARET] |
| (b) a bound on reading past the answer | nothing | none | none | use it as the admission test |
| (c) scan memory, kept in the iterator | K201, the two realistic DFA rows | 8 % median | `rx_iter` grows | after (d) |
| (d) scan memory, for one call | K195, K199, K202, the log pattern | 6 % median (VM), 35 % (attempt scan) | none | the VM's pre-scan |

### 5.1 The scan memory, (c) and (d)

For one unchanged text, a machine in state S at place P has one future. So:

- A scan leaves marks 64, 256, 1024, ... bytes from where it began: the place, the state, and, once the scan is over, the last match
  end it found past that place. Twelve marks reach 268 MB.
- A later scan that stands at a mark in the same state takes the recorded result and stops. In any other state it reads on and adds
  its own state to that mark.
- The reverse pass keeps marks for the end it started from, and the search for a first candidate keeps its last jump.

Example, `a(?:[^q]*q)?` over `aaaa...`: every match is one `a`, but each call reads to the end of the text for a `q`. With the memory
the second call reads to the first mark, meets the same state, and is told "nothing further".

It prices nothing and gives up nothing, which is what sank K195's three trials: no attempt is moved, no budget is charged
differently, and the pre-scan's answer is the same answer. The iterator can hold it: the text may not change while it is live, and
marks hold positions, not pointers, so copies stay independent (`match_api.md` §3.8¶8, §3.8¶10).

Instructions for a find-all at 64 KiB, prototype made by patching emitted C:

| Pattern | Today | With the memory | x4 text, today and with |
|---|---|---|---|
| K201's shape `a(?:[^q]*q)?` | 12,894 M | 38 M | x16.0, x4.2 |
| K195 `(?>a\|ab)*c` | 14,073 M | 41 M | x15.9, x4.2 |
| K195 `(?>a*?)b` | 176 M | 9 M | x14.2, x4.2 |
| K202 `(?m)^a[^q]*q$` | 8,593 M | 23 M | x16, x4.3 |
| K199's shape `(?:^\|x)[a-z]+\d` | 8,591 M | 23 M | x16, x4.3 |
| the `sleep` / `benchmark` pattern | 719 M | 8 M | x15.8, x4.3 |
| the email pattern | 1,697 M | 15 M | x16.0, x4.6 |
| the log pattern | 11,164 M | 196 M | x15.3, x4.1 |

Of the 51 flagged corpus rows with a table scan to patch, 17 are cured, 2 are improved and 32 are not, because there the VM itself
re-reads. No comparison gave a different answer: 113 corpus and 4 realistic rows on their worst text and 400 random texts each, 477
further patterns on two ordinary texts and 300 random ones each.

**With the memory emptied at every call**, K195, K199 and K202 stay cured and K201 does not (x15.9). So (d) needs nothing from the
caller, and only K201 needs the iterator. A caller's own loop over `<prefix>_search` keeps K201's cost for good; the advice is `<prefix>_next`.

**Where the idea breaks, found by trying.** One state per mark is not enough. In `a(?:(?:[^q]{2})*q)?` over `aaaa...` two neighbouring
scans are always in different states, so each missed the other's marks and the search stayed quadratic, a third dearer than today.
With eight states to a mark, periods 2 and 7 are cured and 31 is not. The compiler can tell from the tables whether two scans
can stay apart: of the 855 corpus patterns that would carry the memory they cannot in 707, can in 93, and 55 were not told; of 31
realistic ones they cannot in 16, can in 13, and 2 were not told. So the number of states is a fact to compute per pattern, and past
a cap the pattern stays as it is.

**Who carries it.** The test is made at compile time: a find-all scan carries it only if, past a match end, the machine can loop
without recording another; an attempt scan if it can loop so from its start; a pre-scan if its candidate can be of any length. It
admits all 22 cured rows and leaves out most plain DFA patterns:

| Form | Corpus | Realistic |
|---|---|---|
| Ordinary scan | 62 of 1,382 | 5 of 20 |
| Attempt scan | 41 of 244 | 4 of 6 |
| Attempt scan + VM | 19 of 196 | 11 of 13 |
| Pre-scan + VM | 652 of 1,037 | 11 of 11 |
| Other forms with a table, mostly walks back from the end | 81 of 416 | 0 of 8 |

**Price.** Whole find-all over 256 KiB of this repository's specification and of made log lines, instructions with / without:

| Patterns that would carry it | Realistic, median and worst | Corpus sample, median and worst |
|---|---|---|
| Ordinary scan | 1.08, 1.14 | 1.12, 1.41 |
| VM | 1.06, 1.31 | 1.22, 1.68 |
| Attempt scan | 1.35, 1.35 (one pattern) | 1.62, 1.62 |

The object grows by about 1.4 KB (median). The corpus figures are worse because its patterns are tiny and match every few bytes, so the
set-up per scan dominates. The prototype is a patch over finished code; the set-up is the part a real emitter can move out of the way.

### 5.2 `^` joins the ordinary scan, (a)

D8's missing piece exists today for lookbehinds, so the cure can be tried by writing `^` as `(?<![\s\S])`. RUN over the corpus
patterns that attempt every position: 77 compared, 0 different answers. 44 of them reach a plain DFA form; on ordinary text
31 of those are cheaper (most by x1.3 to x11), and the 4 that become more than x4 dearer all begin with `(?m)^`: they lose the jump
from newline to newline. Of the other 33, 18 were on the VM already and 15 plain DFA patterns fell to it, so an engine change is
needed, not a rewrite of the pattern.

K199's pattern: 220 M to 0.09 M instructions on ordinary text, object 6.1 to 7.9 KB. This is a speed gain that also cures K199,
not a cure for the class: it does nothing for K195, K201 or K202. (CORRECTED 2026-12-27, caret_scan_arch.md: true of K202 as built,
which keeps line starts on the attempt scan; the same search could cure K202's line-start case if that row were given up. BUILT and on
by default, docs/spec/tuning.md §2.64.) [ENG-ABS-CARET] waited for a population above about 2 % of DFA
artifacts: attempting every position is 83 of 3,587 corpus DFA artifacts (2.3 %) and 1 of 46 realistic ones.

### 5.3 A bound on reading past the answer, (b)

No bound exists for the patterns that have the problem: `a(?:[^q]*q)?` must look for a `q` anywhere before it can say "one `a`". Where a
bound does exist there is no problem. So (b) cures nothing, and is useful as the test for who carries the memory.

## 6. Recommendation

Build the scan memory, in this order, stopping wherever the price is not met:

1. **K195, in one call.** Memory on the stack, in the VM's pre-scan only, forward and reverse. No contract, no iterator. It has the one
   realistic pattern where PCRE2 is linear and pcrec is not. Gate: the carrying patterns within noise on ordinary text (frozen
   before the timing), K195's cells in the counted-loads growth check, and give-up codes compared as well as spans.
2. **K201, in the iterator.** The same marks in `rx_iter`: 24 bytes a mark, so 288 bytes at one state to a mark, against 64 bytes for
   the whole struct today. It is an abi event and a spec change, to be made together with the next one that grows the iterator.
3. **K202 and K199, on the attempt scan**, only if the 35 % goes. Until then K199's cure is [ENG-ABS-CARET], on its own merits.

If step 1 cannot meet its gate, stop there: K201 and K202 are quadratic in PCRE2 too in their general form, and living with them is
a fair answer.

## 7. What no cure reaches

- **The VM's own repeated reading.** `a++a`, `(\w+)\B\1`, `(?!(a+)b)a+b`: each attempt reads far by itself, and what an attempt does
  depends on captures and on the way it came, not on a state at a place. 32 of the 51 patched rows and nearly all of the 62 without a
  table scan. PCRE2's interpreter is quadratic on 80 of these 94 rows. Leave them: the step budget bounds the damage, and removing
  VM use altogether (patterns moved to a DFA) is the way that pays.
- **`foo(?=.*bar)` across a find-all.** One fact, "`bar` was seen at q", cures it; it is not a scan state. D164 already assigns it.
- **`<prefix>_match` through a search.** The cure is an anchored entry of its own for attempt-scan artifacts, not a memory.
- **Scans that never fall into step** (a counted loop of period above the cap). `a(?:(?:[^q]{31})*q)?` is the made-up example. They stay
  as they are today.

## 8. The standing questions

1. **Measurement regime.** Relevant. Instructions and loads on the Linux dev box, gcc -O2, default flags, `--features all`; worst texts for
   growth, two ordinary texts for price. Growth does not depend on the box. The price does: an added, well-predicted compare costs
   less time than its instruction count says, so step 1's gate must be a timing. No timing was made here.
2. **Independent control.** Relevant. Answers are compared with the unpatched artifact on the same text, and growth with PCRE2's. The census
   makes its texts from the machine it judges, so a machine it cannot read is only tried with literal texts: 26 of the 79
   realistic patterns. The six known witnesses check that it can flag; nothing checks that it flags everything.
3. **What moves on regeneration.** Not relevant to this study: it adds no table, pin or stamp. The build would: step 1 changes emitted
   text, step 2 the iterator's layout number and size.

## 9. Questions for the owner

1. **`price`: may a pattern that carries the memory be a little slower on ordinary text?** Example: the `sleep` pattern costs 6 % more
   instructions on the specification text, and 719 M becomes 8 M on a hostile 64 KiB. D186 says no loss beyond noise. I lean to keep that rule
   and make the build meet it, because most users never meet the hostile text.
2. **`iter-size`: may `rx_iter` grow from 64 to about 350 bytes for every artifact?** Example: a caller with 10,000 live iterators
   goes from 0.6 to 3.5 MB. The other way is caller-provided memory, as D165 chose for batches: callers who ask get the cure, the others keep
   today's cost. I lean to caller-provided memory. Nothing hangs on it before step 2.
3. **`plain-loop`: is "use `<prefix>_next`" enough for callers who loop over `<prefix>_search`?** Example: a hand-written loop with
   `a(?:[^q]*q)?` over 64 KiB of `a` stays at 12,894 M instructions whatever is built here. I lean to yes, with a sentence in the guide.

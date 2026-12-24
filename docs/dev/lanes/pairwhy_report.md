# pairwhy: why two patterns got slower in PAIR's timing

## Summary

1. **Both losses are real and neither is layout.** On the counters A is x1.10 and B x1.06, as timed. Moving the code or the text in memory does not remove them (B falls to x1.00 at one of ten text addresses).
2. **A (`tr-phrase-4`): the new search stops early at a false hit.** It then compares another stretch of the phrase. The first place where that stretch occurs without the phrase is byte 6,096 of 262,144; for the old stretch it is byte 109,917. From there both arms run the same, slower automaton to the end.
3. **B (`(?:(?<=b)|(?<=x))cd`): the new code makes the two tests after a hit in the other order,** and the processor then guesses wrong about 1,600 times more a pass. With the old order put back the loss is gone.
4. **These two are the only ones of their kind.** In the other 95 of the 97 slower cells the byte now searched is commoner in that text. The third fact, `(?i)ab(?-i:c)`, is one of these: three times the hits, and half of its extra time is wrong guesses.
5. **A better price needs the text's own byte shares.** With them, a cost in cycles keeps the old choice in 95 of the 97 slower cells and in 2 of the 131 faster ones. With the shipped rate table the same cost gains 1.5% at most. No price repairs A or B.

The verdict stands: 4, STOP. Nothing here is a timing verdict.

## The three cells

Commands are scripts in `pairwhy_evidence/`, run as `python3 -B <script>`; the output is the `.txt` of the same name. All readings: core 7, interleaved, medians, user mode, per pass over the text.

`ctr.py` (`ctr_first.txt`):

| cell | | cycles | instructions | branch misses | L1 data misses | null |
|---|---|---:|---:|---:|---:|---:|
| A | before | 209,812 | 526,337 | 51 | 4,110 | 1.000 |
| | after | 230,698 | 505,584 | 32 | 4,102 | |
| B | before | 913,821 | 1,297,394 | 10,560 | 16,390 | 1.007 |
| | after | 968,032 | 1,297,106 | 12,265 | 16,389 | |
| `(?i)ab(?-i:c)`, C source | before | 341,454 | 1,022,318 | 340 | 16,367 | 1.006 |
| | after | 928,332 | 1,389,409 | 10,501 | 16,388 | |

Instruction-cache misses are 0 to 4 a pass in every arm.

## The rival causes, one at a time

| cause | A | B |
|---|---|---|
| 1. layout: 12 places of the search function (`place.py`) | refuted: x1.100 to 1.105 | refuted: median x1.050, and x1.044 on a second read; at every place a reading with a good null is above 1.02 |
| 1. layout: 10 addresses of the text (`subj.py`) | refuted: x1.066 to 1.100 (one more, x1.108, has a null of 1.032) | above 1.02 at 9 of 10 (median x1.053); x1.004 at one |
| 2. wrong branch guesses | refuted: 51 before, 32 after | **the cause** |
| 3. more hits, or hits closer together | the hits are not the point: the search stops early | refuted: the same byte, the same 30,868 hits |

Five of B's 24 placement readings had a null outside 0.97 to 1.03. Each of those places has a good reading in the other run.

**A, the control** (`handoff.py`, `control_a.py`), cycles over before, three reads alike:

| code | ratio |
|---|---:|
| after | 1.101 |
| after, told to pass over every hit before byte 109,917 | **0.983** |
| before, stopped at byte 6,096 | 1.096 |
| the automaton alone, from byte 0 | 1.104 |

So the new search is the faster one while it runs, and it runs over 2% of the text where the old one ran over 42%. The hand-over is final: after one false hit the first search is not entered again. I first tested a chain of waiting loads and cache misses as causes; those tests touched only the 2% and prove nothing, so they are not in the evidence.

**B, the control** (`hits.py`, `variant.py`). After a hit on `c` the old code tests the text `cd` first, the new code the byte in front.

| code | cycles over before | misses |
|---|---:|---:|
| after | 1.049 to 1.055 | about +1,600 |
| after, with the old order | 0.994 to 1.008 | as before |
| before, with the new order | 1.145 to 1.162 | about +4,300 |

Both tests refuse nearly every hit (`cd` holds at 10 of 30,868, the byte in front at 57), so neither is hard to guess in itself. The byte in front takes two compares, for `b` and for `x`. My reading, not proven separately: more branches a hit fill the predictor's memory sooner.

**B needs a text of the right size** (`size.py`). On the first 64 to 512 KiB of the same file it is x0.999 to 1.001. It appears only at the full 1 MiB. Read once by a fresh process it is x0.997 (null 0.990).

## What the timing measures

It passes over one text 100 to 600 times in a run, and the processor learns the text. Over the 261 cells the median is 0.005 wrong guesses a hit, against 0.90 when a fresh process reads the text once (`klass.py`). Read once (`size.py`):

- A is x0.947, a gain (null 0.996).
- `(?i)ab(?-i:c)` is x1.41 and not x2.69. Its null was 0.954, outside the band, so take that figure as rough.
- Over the population 76 cells are slower and 163 faster, against 97 and 131. These single passes have no null of their own.

**Why timed over counted has the median 1.27** (`price.py`): a hit weighs about twice as much in cycles as in instructions. One hit costs as much as scanning 490 bytes in cycles (19.9 against 0.0407 a byte), and 258 bytes in instructions (41.2 against 0.160).

## The class, over the 261 cells (`pop.py`, `klass.py`)

| | slower, 97 | faster, 131 |
|---|---:|---:|
| the byte now searched is commoner in the text | 95 | 38 |
| A's cause: hands over earlier by more than 5% of the text | 1 (A) | 1 (`es-phrase-8`, x0.455) |
| extra wrong guesses are over a tenth of the extra cycles | 4 | 0 |

The four: B, two on C source with the same byte as `(?i)ab(?-i:c)` (about half each), and `pt-phrase-19`. Three of the 270 nulls stayed outside the band after three reads (1.041, 1.043, 1.080).

## A price that would have ranked them (`price.py`)

**cost = 0.041 x searches + (hits a byte) x h, with h = 19.9 for one byte and 24.8 for a pair,** in cycles a byte of text. Slower and faster are the timing's recorded ratios. The mean is over all 261; the timing's own is x0.938.

| rule | shares from | slower turned, of 97 | faster lost, of 131 | mean |
|---|---|---:|---:|---:|
| the formula | the text | 95 | 2 | x0.765 |
| the same, each language or file scored by a fit that never saw it | the text | 95 | 2 | x0.765 |
| a pair counts double (PAIR's rule) | the text | 67 | 5 | x0.800 |
| the summed share (the rule before PAIR) | the text | 95 | 38 | x0.808 |
| the formula | the shipped table | 55 | 57 | x0.935 |
| the same, fitted without the group | the shipped table | 48 | 44 | x0.924 |
| no mistake at all | | 97 | 0 | x0.762 |

- **A term for branch misses does not help:** 6 to 30 cycles more a hit turn the same 95 and lose 5 to 10.
- The two it does not turn are A and B. The two it loses are `(?:ab\b|ad\b)` and `ab|abc|ad` on C source.
- **Limits.** The shares are the timed text's own, so this is the best a subject analysis can do; one made from another sample will do worse. It ranks only the two choices the timing had. My table reading of PAIR's rule disagrees with the real choice in at least 9 of the 261 cells, so the table rows are close and not exact.

## Decisions

None taken. For main and the owner:

- **A and B are not the losses D221 accepts.** A subject analysis would not repair them: in A the new byte really is rarer, in B it is the same byte. By D221 a new kind of loss goes to the owner.
- **How much weight they have:** A is one phrase whose false hit falls early in this text, and the same accident gives another phrase x0.455. B is 5%, on one text size, and is gone when the text is read once.
- **Possible follow-ups, not proposed as work:** test the text before the byte in front (B's cure, shown above); let the first search resume after a false hit (it would cure A; 25 of the 261 cells leave more than 5% of the text to the automaton).
- The 95 other losses are the known kind: the table's rate is not the text's share.

## Checks run

`git diff` shows no change under `src/`, `memfn/src/`, `lib/` or `cli/`; the trial C is under the scratch. The compiler is the timing run's own (sha256 beaa211fd04a1068). Other work ran on the box throughout (load 5 to 26), so every ratio stands beside its null. Green: `make test-spec-history`, `test-plan-lint`, `test-doc-lint`, `test-claudemd-size`.

## State at handoff

Done, nothing owed, no job queued. The rulings file was empty at the end. Scratch: `/var/tmp/pcrec-pcrec/scratch/pairwhy/`.

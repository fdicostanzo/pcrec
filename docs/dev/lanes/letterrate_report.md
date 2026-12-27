# Lane letterrate: hunting a common letter while a rarer one stands unused

Branch `lane/letterrate`, off main a6be0a10f. 2026-12-27. Count and measurement only: no change under `src/`, `cli/`, `lib/`, `memfn/`. Row [RUN-LETTER-RATE].

## Summary

- The premise holds: `e(?i:t)(\d+)y` is refused by `next-landmark/handoff` of `lmwalk_conj[]`, under `--no-captures` (and under `--harness=vm-free-search`). With default captures it is a VM artifact and the walk is refused earlier, by `finisher-dfa`.
- The row refuses 611 pattern compiles (no captures, byte; 457 by default). With it standing aside the walk is emitted for 211 of them (146).
- Of those 211, only 46 hunt a byte the prior calls at least 1.2 times rarer; 36 hunt a commoner one, 129 about the same.
- Answers: 715 copy artifacts against today's and libpcre2, no difference.
- Timed: large gains (up to 25 times) and large losses (up to 14 times). The loss causes: the price test compares the walk with "every byte is a candidate", not with what is hunted today; and it prices a byte's rarity, not the speed of the loop that finds it.
- UTF-8 has no byte-rate table in the default compile, so no rate ratio there means anything.

## Count

Population: 7,236 distinct (pattern, flags) from `tests/**/*.rxt` and pcrec-bench `*.rx`, each at `--features all`, byte and utf8, default and `--no-captures` (28,944 compiles). The copy: a `-DPCREC_CAND_TRACE` build with `pass.patch`; `e(?i:t)(\d+)y` default output is byte-identical to main's `build/pcrec` (that one pattern checked).

### 1 and 2: refused, and what the later rows say

| mode, encoding | refused | offset-set | offset-set-bounded | run-pinned | run-pinned-bounded | handoff | later rows accept | refused by `rarity` | walk emitted |
|---|---|---|---|---|---|---|---|---|---|
| no captures, byte | 611 | 198 | 80 | 177 | 55 | 101 | 604 | 7 | 211 |
| no captures, utf8 | 614 | 394 | 129 | 11 | 1 | 79 | 614 | 0 | 211 |
| default, byte | 457 | 141 | 73 | 133 | 44 | 66 | 452 | 5 | 146 |
| default, utf8 | 460 | 293 | 112 | 4 | 0 | 51 | 460 | 0 | 147 |

"Accept" means `rarity`, `run-test` and `machine` all hold. Walk emitted is lower because another LOCATE row (`cover` for `\bfoo\b`) outranks the walk. Unique patterns with a walk in any mode: 241. No compile's exit status changed.

### 3: rate of the hunted byte, today / walk (byte encoding, walk emitted)

"Today" for `handoff` is the run search's scan position (the kit's `run.scan`), not the run's joint mass; for the other four it is the row's scan byte. "Walk" is the chosen landmark set's mass, both from the default byte-rate.

| mode | >=4 | 2 to 4 | 1.2 to 2 | 0.8 to 1.2 | <=0.8 |
|---|---|---|---|---|---|
| no captures | 31 | 11 | 4 | 129 | 36 |
| default | 23 | 7 | 3 | 92 | 21 |

By detail (no captures: better / same / worse): handoff 7/77/11, offset-set 24/22/5, offset-set-bounded 9/8/1, run-pinned 5/11/18, run-pinned-bounded 1/11/1. The largest: `(?:(?<=q)|(?<=v))[QXZ]on[dD]` 207, `(?:ab|cd|aqr|cst){8}z` 146, `\bat ...` (bench) 36, `\bXYZ(?:bXYZ)*c` 26, `[a-z]{0,3}foo[a-z]*;` 22, `(?i:select)\d+x` 20, then `(?i:id-)...` 15, `(?:alpha|alps|alp)x` 13, `e(?i:t)(\d+)y` 6.4, the `a{2,4}b` family 5.5. Bench patterns among the 210 movers: 26.

### 4: answers, and why the row exists

Answers: every compile with the walk emitted (715: both modes, both encodings) was built twice (today, copy) and searched from the start offsets of 3,000 generated subjects each (pattern's characters, literal runs and its corpus subjects), against `pcre2_match` (10.46). 39.5 million searches: no difference in match, span or group. 673 of the 715 had at least one match; 42 had none, so for those only "no match" is checked. 421,626 searches were skipped (PCRE2 limit or a give-up both sides). Random subjects are not a proof.

Why it exists: the code says only "NEXT without the walk does not start from a landmark" (non-goal N2, p1dsg3_report.md "Non-goals": "racing rows that already start from a landmark"). It protects two things, both about price, neither about answers as far as this test reaches:

1. `rarity` needs the set of bytes today's search stops on. For these five rows the counterfactual read records none (`cf_has_set` false), so `m` is 1,000,000 ppm, "every byte is a candidate", and the margin is positive for nearly anything (604 of 611 accepted). The row stands where the price test cannot price.
2. The design's lemma (p1dsg3 "The NEXT read cycle"): with `NEXT_cf` not `handoff`, the composite NEXT under an admitted walk equals the one priced. Standing the row aside voids it for the `handoff` cases; no answer differed.

So removing the row alone is not a fix. A fix would have to give `rarity` today's hunted mass. That would drop the 36 worse-rate cases, but not the other losses below.

### 5: timing

Box lock held for each timing run, load under 2 at the start, core 6, `gcc -O2`, 16 code layouts of the same objects, mean of per-layout medians, find-all over 4,000 bytes of README prose and of bench log text. Null arm (today's matcher twice): 0.996 to 1.006. Every pattern matched nothing in both texts (ordinary text does not hold them), so these are no-match times. A 20 ns line is both matchers rejecting at the presence gate: no information. The 20 largest ratios plus the 6 smallest (no captures, byte). Full table: `letterrate_evidence/times_table.md`.

Gains, ns today to walk (prose unless said):

| pattern | today | walk | walk/today |
|---|---|---|---|
| `(?:ab\|cd\|aqr\|cst){8}z` | 1814 | 72 | 0.04 |
| `e(?i:t)(\d+)y` (and `e[tT]`) | 1169 (log 1986) | 151 (log 85) | 0.13 (0.04) |
| `(?i:select)\d+x` | 844 (log 852) | 89 (138) | 0.11 (0.16) |
| `\bat (?:...)` (bench) | 964 | 111 | 0.12 |
| `[a-z]{0,3}foo[a-z]*;` | 186 | 33 | 0.18 |
| `(?:alpha\|alps\|alp)x` | 371 | 93 | 0.25 |
| `(?:aa\|a)+ab` | 852 | 224 | 0.26 |

Top 20: prose 8 faster, 5 level, 7 slower; log 3 faster, 10 level, 7 slower (slower = over 1.10).

Every loss:

| pattern | prose | log | cause |
|---|---|---|---|
| `(z)(?:ba+?a)+c` and four `(z)...d` shapes | 6.5 to 9.4 | 12.9 to 14.1 | A |
| `([Zz]){2,4}y` | 1.37 | 1.41 | A (walk hunts `y`, today `z`; not separately tested) |
| `(?:(?<=q)\|(?<=v))[QXZ]on[dD]` | 1.55 | 1.11 | B |
| `(?<=[gG])[jkq]t` | 1.07 | 1.30 | B |
| `(?:alpha\|alps\|alp)x` | gain | 1.85 | C |
| `a{2,4}b` family (7 patterns) | 1.11 to 1.14 | 1.09 to 1.11 | not established |
| `(?:aa\|a)+ab` | gain | 1.14 | not established |

Causes, each read from the emitted C and checked by changing one thing:

- **A. The walk hunts a commoner byte than today.** `(z)(?:ba+?a)+c`: today `memchr` for `z` (12 in the prose), the walk for `c` (155). With every `c` but one turned into `d`: 641 to 22 ns against today's 69. This is reason 1 above; an honest price refuses it.
- **B. A set landmark is found by a byte-at-a-time table loop.** `walk_landmark_bytes[subject[...]]` for `[QXZ]`, `[jkq]`; today it is one `memchr` (`n`, `t`). With the loop replaced by one `memchr` of a member (timing only, the answer set differs): 514 to 20 ns, 820 to 24 ns. The price reads the set's rarity, not the loop's speed. 4 of the 36 worse and 3 of the 46 better movers carry this loop.
- **C. The text is not the prior.** Today hunts `p` (14 in the log text), the walk `x` (28). With all `x` but five turned into `w`: 147 to 43 ns against today's 79.
- **Not established:** `a{2,4}b`: today hunts `a`, the walk `b` (rarer here too, 47 against 232) and is still 22 to 25 ns slower in 4,000 bytes. I did not find a single change that isolates it.

Do these losses exist elsewhere today: B and C are properties of the walk as shipped, on patterns it is admitted on now with a `memchr` NEXT; I did not measure any. A cannot happen today, since the row refuses exactly those cases.

### What styles gain

`(cat|car|cart)s` loses on rate (walk hunts a 4.2 % byte, today `c` at 1.8 %); `(?i)(cat)s?dog` is the same rate, no gain; `\bfoo[a-z]*\d` hunts a byte 3.4 times rarer; `\bfoo\b` alone does not move (another method wins). The winners are patterns whose needed letters end in something rarer than their start: `e...y`, `select...x`, `foo...;`, a long alternation ending in `z`.

## For the owner

- The count: the rule that says no covers about 610 of the no-capture compiles. Letting it go moves about 210 to the other method.
- Only about 46 of those 210 would hunt a clearly rarer letter. About 36 would hunt a more common one, and about 130 would be about the same.
- Answers stayed the same as PCRE2 in every case tried.
- Where it wins it wins big: your `e...y` example is 8 times faster on prose, 23 times on log text.
- Where it loses it loses big: up to 14 times, on patterns starting with `z` whose later letter is a common one.
- The rule is there because the price check behind it cannot compare with what we do today. It compares with "check every byte", so it says yes to nearly everything.
- Just removing the rule is wrong.
- A fix has two parts: compare against today's letter, and charge for the slower loop used when the letter is one of several. Neither helps a text whose letters are unusual.
- Measured only on the version with captures off. With captures on, today's default does not reach this rule at all.
- My leaning: worth doing as a bounded change when optimizations reopen, limited to the cases where today's letter is at least a few times more common and the new one is a single letter. Not worth it as "remove the rule".

## Decisions

- Proposed, not ruled: keep the row; if opened, give `rarity` today's hunted mass for these five rows, require a single-byte landmark (or price the loop), and measure the margin needed. The owner's call (D212 add. 1 holds new optimizations).
- Split captures: it is the route on which `e...y` reaches this row, so the row's effect grows when that ships.

## Checks run

- `census.py` over 28,944 compiles, `an.py` summary.
- `ans.py`: 715 of 715 OK.
- Timing: 26 patterns x 16 layouts x 2 texts (832 lines), then the one-change checks.
- No `make test`: nothing under the tree's build changed.

## State at handoff

- Commits on `lane/letterrate`: this report and `docs/dev/lanes/letterrate_evidence/`. Rulings file: none applied (empty or absent at report time).
- Borrowed tree copy returned; scratch under `/var/tmp/pcrec-pcrec/scratch/letterrate` can go with the lane.
- Owed: nothing. Plan row [RUN-LETTER-RATE] "nothing counted" is now out of date; not edited.

# ANSWER findings (r286, k195fix2-code)

## Read

COMMON.md; the whole src/ diff of emit_vm.c and emit_dfa.c; spec hunks.

## Findings

### ANSWER-1 CONFIRMED, severity: answer (a call that answered now gives up; default flags)
On an `adaptive` row the pass changes the step-block state, so the SUBJECT attempts, on the CALLER's budget, starts BASE never attempts. An answer becomes `PCREC_ERR_STEPS` (-2).

Repro: `kit.py ANSWER ask 'a(?=(x))[^b]*|g(?:[gah]*)*$' --prefix hhhhhh --unit gahhahhhhh --suffix ..ax --n 1000 --trees base,subject,nobound,reviewed`
- BASE, NOBOUND, REVIEWED: `rc=1 1008,1010 1009,1010`, 2,755,553 instructions (BASE).
- SUBJECT: `rc=-2`, 33,167,173,265 instructions (x12,000). Same at n = 300, 400, 600, 4000, 16000 (all -2); n = 200 holds (the bound has not acted). Same with `--no-captures`.
- Expected answer is by hand: the only `ax` is the last two bytes, and `g...$` cannot match over the `..`. libpcre2 hits its match limit on this text (-47), so it gives no verdict.
- Controls that hold: `-e utf8` (the row becomes `clamped`), and the same text with no short gap (`--unit gahhhhhhhh`). `-fno-hyb-reseed` gives -2 in both trees.

Mechanism, src/gen/emit_vm.c:13990-14005 (the adaptive `retry_seed`). `reread_pass` moves `attempt_position` BEFORE `window[0][0] - attempt_position >= gap` is computed. BASE's gaps here alternate 2 and 6 (gap threshold 4), so it never arms twice in a row and never steps. The pass stops at the dear start `g`, one byte before the next candidate, so a long gap reads as 1: a second short gap, `reseed_steps = 16`, and the loop then steps onto the next `g` with the call's own budget. The prefilter had skipped every `g` correctly.

Broken promises: tuning.md 2.35 para 3 ("a call that answered answers the same"; the attempts "spend none of the call's budgets", so only a give-up moves), 2.59 para 2, match_api.md 6.3.5 para 8 ("they too can only turn a give-up into an answer or into a later give-up"), and the comment on `vm_emit_pass_starts` ("none of its give-ups moves").
The gap arithmetic is new in SUBJECT relative to BASE; whether REVIEWED had it on other texts is not established, only that this text holds there.

Fix shape: do not let a pass feed the density state. Measuring the gap from the position before the pass stops this repro by reasoning (NOT built, not run), but the block's PHASE can still differ from BASE's afterwards, so the one-way promise would need either a rule that no block is entered after a pass, or a weaker spec sentence. Effort: small for the text, medium for the argument and a give-up test. Blast radius: rows `adaptive` and `adaptive-dense` with the bound; `clamped` has no block state and is not affected.

ANSWER-1, how common: in a generated family aimed at `adaptive` rows with a dear alternative (`R/ANSWER/fuzz/fuzz2.py 9 14 adapt`, `--step-budget=50000`, 14 patterns), the unmodified SUBJECT turned 71 BASE answers into -2, over 178 texts where a pass ran. Second specimen: `a(?=(x))[^b]*|g(?:[ga]*|[ha]*)*$` on a 901-byte text of `gahhahhhhh` units ending `.`: BASE no match, SUBJECT -2. The general budget batch (50 patterns, 43 of them `clamped`) had none, so a test that samples `clamped` rows cannot see this.

### ANSWER-2 CONFIRMED (measured frame), severity: doc, small
The stack sentence leaves out the slot array. match_api.md 5.3 para 7 says the `<prefix>_pass_starts` frame "holds arrays of the fast tier's size at most: about 3 KB, less where the pattern's own bound is lower", and 10.7 para 3 promises an embedder with static storage "up to 3 KB". The function also holds a whole `<prefix>_run_state`, whose slots grow with the captures.
Repro: `(?>a|ab)*c` followed by 400 copies of `(x)?`, `gcc -O2 -fstack-usage`: `rx_pass_starts` 10,480 bytes, on top of `rx_search_in`'s 9,712 (which already has slots of its own, in BASE too). `(?>a|ab)*c` alone: 3,280, and with 100 copies 3,280.
Fix: say "about 3 KB, or the slot array plus small arrays where the slots alone exceed it" in both places. Blast radius: two sentences. src/gen/emit_vm.c:11159-11165 is where the slots leave no room.

### ANSWER-3 CONFIRMED by reading, no reach today, severity: maintenance
src/gen/emit_dfa.c:16584 (`emit_island`, the `char-step` walk) states `read` as `pos`, but the reverse loop just above reuses `pos` and leaves it at or near the match start, so `pos - start` is about 0. The forward read, which is what `emit_search_success`'s header asks for, has been lost by then.
Not reachable: the text is written only under a VM finisher, and the four `(*UCP)` patterns I tried were refused ("which cannot read that word set yet"), as select_engine.c's `island` row intends. When the VM learns to decode ([UCP] U4) such a hybrid would be bounded in name only and stay quadratic, with no error. Fix: keep the forward end in a local, or make the site an internal error under a VM finisher. Effort small.

## PROBED-AND-HELD

Pools (scripts and logs in R/ANSWER/fuzz). Each text is asked from 3 starts, once with NULL spans, and as a find-all loop of at most 40 calls. "forced" is SUBJECT's emitted C edited so a pass runs at every re-ask with an allowance of 8 lengths + 64; it stresses the equivalence argument and is NOT the shipped behaviour. Every fourth pattern's SUBJECT binaries were built with address+undefined sanitizers.
- Default budgets, 92 bounded patterns (batches byte 2 and 8, utf8 4, icase 6, nocap 7): 31,740 comparisons SUBJECT with BASE and as many forced with BASE: 0 answers moved, 0 crashes. A pass ran on 278 texts native (lengths 41 to 12,001) and 1,684 forced (1 to 12,001). Batch byte 1 (12 patterns) reached nothing native and is not counted. Batch byte 3 died on an assertion, most likely because I ran the kit by hand at the same time and it overwrote the batch's input; it was replaced by byte 8.
- `--step-budget=3000 --work-budget=3000`, 50 patterns, 11,250 comparisons, a pass ran on 104 texts (65 to 6,007): 105 give-ups became answers, 0 answers became give-ups; 43 of 50 were `clamped` (see ANSWER-1 for the row this misses).
- The families hold atomic groups, possessive repeats, lookarounds, `\b`, `\B`, `\K`, `(?!\G)`, `(?<!^)`, captures, `$`, dear alternatives, multi-byte units. Starts inside a character: the utf8 batch only, on well-formed text.
- libpcre2 (25,468 comparisons where it gave a verdict): 980 differences, all the same in BASE (0 answers moved). I read the first four of each batch only: the utf8 ones look like my oracle's UCP `\b` against pcrec's ASCII `\b`; the no-captures ones are the missing capture slots.
Single runs:
- `(?!\Gab)(?>a|ab)*c` from 2, and `((?>a|ab)*)(?1)c`, both `--cc-san`, 4 KB: BASE, SUBJECT and libpcre2 agree, no sanitizer report. The second also agrees under `-e utf8` with the tail `ac`.
- Caller storage `in:1:1`, `in:2:3`, `in:0:0`: -3 in both trees; `in:8:8`: same answer. ANSWER-1 also occurs through `_in` (`in:4000:4000`). `--step-budget=1`, `--work-budget=1`, `--backtrack-frames=1`: same code in both; `--backtrack-frames=4`: same answer.
Out of reach, so no evidence either way was needed: callouts (select_engine.c gives a callout pattern no prefilter), `${v}` variables and backreferences (one pattern each: unbounded).
By reading:
- The inlined prefilter has three callers (search entry, clamped retry, adaptive retry), all with `window[2][2]` when bounded. The other direct users of `pcrec_emit_dfa_success` (two `__retry` bodies, `_match_caps`) are not the prefilter. No other success site's `read` name is out of scope; all but ANSWER-3's state the forward reach or `subject_length`.
- Lengths 0 to 15: allowance 0, the pass returns its own start and the prefilter is asked as before. `unread` is signed and at most 64 lengths, so no overflow below 2^57 bytes. Not run at huge lengths.
- The pass uses `subject_length` as its clamp, the widest window, so it can only fail to settle a start, not pass a matching one.
Exempt artifacts, .c and .h compared with BASE, same basename: `--fno-step-budget` 11 of 11 identical; uncounted scans 11 of 11 (a twelfth, `(?>x\d*z|x)*c`, is not in the class: it is bounded); 32 characters or fewer 9 of 9 (a tenth, `a(?!b)[^q]{0,20}c`, is count-collapsed, so not exempt).

## End
CRITIC COMPLETE

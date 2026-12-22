# EMITTED: critic round k195-code

## Findings

### EMITTED-1 CONFIRMED | doc/design (outcome moves -3 -> correct match) | small | NEW in SUBJECT | src/gen/emit_vm.c `vm_emit_search_bounded` (`own`) and the `fits` hand-over in `vm_emit_search_body`
A caller's `_in` / iterator buffer is no longer the working storage once the search hands over. Where the default pair is <= VM_FAST_TIER_BYTES (`pl->small`) and the caller's capacities are both <= the default, `rx_search_bounded` drops the caller's arrays and runs on its own stack copy at the DEFAULT capacity.
    python3 R/kit/kit.py cmp --p2 0 --pat '(?:a[ab]*+b|x(p)(q|qq)z)k' --mode in:3:1 "b'ab'*900+b'k'+b'xpqqzk'" "b'ab'*2+b'k'+b'xpqqzk'"
    n=1807: base -3; subject 1 1801,1807 1802,1803 1803,1805 (= pcre2).   n=11: both -3.   Same with allin:3:1 (base: 0 matches, then the give-up; subject: 1 match).
The answer is right (pcre2 agrees) and it is the allowed direction, but: (1) the same descriptor, same match, gives FRAMES on a short text and a match on a long one; (2) match_api.md 10.2p5 ("the working storage of every search the iterator runs, exactly as _search_in uses it") and 10.3p2 (FRAMES "is returned for a caller buffer exactly as for the stamped default") are no longer true, and the subject's spec hunks do not touch match_api.md (D80); tuning.md 2.35p2a/p3 do not say it either; (3) an `_in` call now takes up to about 3 KB of stack for frames that the caller supplied storage to avoid (10.7p3 "keeps its stack small"; here gcc -fstack-usage: search_bounded 464 bytes on top of search_in 288, at only 3 frames/5 trail entries). Fix: a spec sentence, or use `own` only when the storage is the artifact's own.

### EMITTED-2 CONFIRMED | doc | small | class already in BASE (adaptive rows), new for the clamped row | docs/spec/tuning.md 2.35p3
A give-up can also become a DIFFERENT give-up code; 2.35p3 names only "a call that gave up can therefore answer".
    python3 R/kit/kit.py cmp --flags '--features all --step-budget=600' --pat '(?>a|ab)+c|x(?:pq|p)*z' "b'ab'*1000+b'c'+b'x'+b'pq'*3000+b'z'"
    base -2 (STEPS), subject -3 (FRAMES). With b'pq'*30: base -2, subject the match 2001,2063 (allowed).
Legitimate: the paid attempts are not charged, so the search gets further and meets the next limit. It matters to a caller that branches on the code (D49: codes are answers of their own kind). The fuzz also saw -2 -> -4, -4 -> -3 and -4 -> -2. One clause in p3 settles it.

### EMITTED-3 CONFIRMED (read) | doc | trivial | NEW | src/gen/emit_vm.c, the emitted comment above `<prefix>_search_bounded`
The emitted text says "whose prefilter calls have read the subject once over"; the code hands over after 16 subject lengths (`reread / 16 > subject_length`). See any emitted artifact of '(?>a|ab)*c'.

## PROBED-AND-HELD
No case where SUBJECT loses or changes an answer BASE gives, and no out-of-bounds access.

FUZZ (EMITTED/gen.py, fz.py, fdrv.c): 150 generated hybrids that emit `rx_search_bounded`, BASE against SUBJECT, seeds 1-5. Rows: clamped and both adaptive rows (85 clamped, 65 on the two adaptive rows). Byte and utf8, -i, --no-captures, --tune=+-2, -fno-long-lookaround-dfa, -fno-tiered-entry; cuts, possessives, lookarounds, \K, \G, \b, $, collapsed counts, captures. 201,600 calls: search at 3 starts, NULL captures, 7 caller buffers (0:0 up to 20000:20000, exact-size mallocs), find-all on default, 7:9 and 20000:20000 buffers. Longest subject 1,603 bytes. About a third of seeds 1, 2, 3, 5 and all of seed 4 ran under -fsanitize=address,undefined: clean.
INSTRUMENTED, so read with care: the budgets were made run-time variables (3, 40, 700, 20000 steps; work = twice that) and the constant 16 a run-time ratio (16, 1, 0) to force reach. A counter in `rx_search_bounded` proves reach: 9,341 entries, 698,476 paid attempts, 87,397 of them stopped. Every difference had a BASE give-up. Every window had window[0][0] <= window[1][0] <= subject_length.
AT THE SHIPPED CONSTANT 16 (same binaries, ratio 16 only, budgets 60/3000/500000): 22 of the 150 patterns reached the bounded path, 854 reaching calls (match 41, single no-match 535, find-all to the end 224, give-ups 54); the only changes were -4 -> 0 (79) and -4 -> 1 (9). The generated evidence at 16 is therefore much thinner than at 1 and 0.
DEFAULT BUDGETS, UNEDITED ARTIFACTS, WITH libpcre2: 8 hand patterns, 17 subjects up to 1,503 bytes, 33 calls (captures set and unset, \K, \G alternative, lookbehind, collapsed count, utf8, nonzero starts): BASE = SUBJECT = pcre2 on all. Reach was not counted for these. Trail compaction with caller buffers 3000:60, 200:300, 70:100: same, = pcre2.
--fno-step-budget: emitted C identical to BASE but for the #include name; not bounded, as the spec says.
Not run: the untouched 500M/1G defaults on a search that exhausts them; callers on several threads.

PREMISES READ IN THE SOURCE:
- window_end: the bounded rows are reached only with `mrl_win` false (row `exact` is first), and there BASE's re-ask also sets subject_length. No narrower ceiling is lost.
- ctx/run state: variables, callouts, backreferences decline the prefilter (emitted and checked: VM_PREFILTER "none"), so var_value, ctx.vars and callee_gave_up never meet the bounded function. search_from is passed for \G.
- Going on after a stopped or matched paid attempt: the reset rewinds the trail, resume_depth and call_top; compaction keeps the oldest record per slot, so the rewind stays complete.
- Budgets: a call-budget attempt is always at a prefilter-named start, and BASE attempts all of those; paid attempts never touch steps_left/work_left. So SUBJECT cannot reach STEPS or WORK first.
- fast tier: FRAMES from the bounded function escalates to the deep tier as before.
- min width: BASE stops at attempt_max, the bounded loop at subject_length; the extra prefilter calls near the end were ASAN-clean.
- prefilter callers: in the emitted artifacts every bounded one declares window[2][2] at each call site; the 17 files with window[1][2] contain no writer of the second row. The Job is calloc'd per compile attempt, so `prefilter_read` does not leak between ladder rungs.

SUSPECTED, not pursued: internal.h/emit_vm.c's own trail-compaction comment says the capacities a pattern answers at "need not be one interval", so moving a small caller buffer to the larger default (EMITTED-1) is not proven monotone. A brute sweep of ntrail on a small-default artifact with a checkpoint would settle it.

## End

Compiles: about 340 of 400.
Nothing denied reached me.
CRITIC COMPLETE

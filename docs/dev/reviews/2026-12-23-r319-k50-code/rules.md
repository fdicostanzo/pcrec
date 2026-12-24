# k50 rules

## Read
COMMON.md, brief.md, enc_hot_loop.py whole, the DD12a(i) shell section (kit/judge_body.txt), S5221-S5230, guide/critics.md (first 150 lines), findings.md 2, 4 and 7, tuning.md 2.29, the emitters in src/gen/emit_dfa.c and emit_vm.c behind each region. guide/coding.md, style.md, D58, D136, K52 body and match_api.md 6.3.7 not read.

## Findings

(planned by reading, before any run; each is confirmed or withdrawn below)
RULES-0 (superseded by RULES-1 to RULES-8) SUSPECTED list: advance block dropped whole; ROUND/ZERO/ATTEMPT statements dropped anywhere, any number of times; no-handoff retry hides a decision keyed on utf8+NONE; gate judged by a SET of shapes, so missing, repeated or reordered lines and any form some byte artifact has pass; wide patterns not compared at all.

### How the plants were built and judged
One compiler, `rules/p1/build/pcrec` (edits: `rules/edit.py`, `edit2.py`, `edit3.py`, plus two `sed` narrowings), where env `K50P=n` turns plant n on; every build rc 0; with K50P unset it reproduces the unplanted verdict line exactly (PASS, 4957/4354/603/333/785/115). Each verdict is `kit/check.sh` over the whole corpus. The script used was `rules/v2/tests/codegen/enc_hot_loop.py` (made by `rules/mkv2.py`): the subject's script with its bars unchanged plus extra `X2` lines that no bar reads; they measure the closing rules below and also count the patterns each plant moved. "Old" = `kit/old.sh`, compared with its own unplanted run (new = FINDING or PAT rows it did not have).

| plant (K50P) | decision taken only by encoding | patterns moved | new check | old check, whole corpus | old, first 250 blocks |
|---|---|---|---|---|---|
| 1 | utf8 VM retry omits the start-set skip | 361 | PASS | no change (missed too) | not run |
| 2 | utf8 VM attempt loop runs a round-up on every attempt | 2151 | **PASS** | **caught** (strict findings, STRICTPAT rows 142 -> 1683) | caught (+13 findings) |
| 3 | extra utf8-only test in the handoff, where no rates and pattern not nullable | 583 | **PASS** | **caught** (+480 PAT rows, 18 changed findings) | caught (+13) |
| 6 | utf8 declines the DFA handoff where no rates and pattern not nullable | 467 | **PASS** | **caught** (SELECT_BAD 186 -> 811) | caught (+13) |
| 4 | utf8 nullable pattern loses its scan edge (narrowed: at most 2 states, 3 classes) | about 28 | PASS | manifest rows moved (+34, -2) | not run |
| 12 | byte alone gets an extra line in nullable patterns (narrowed: 1 state, pattern text holds `b`) | 187 | PASS | a WIDER version of it was caught (+3 findings, +187 rows); this one not run | wider version: missed |
| 5 | extra utf8-only test when the machine reads the lead byte C3 | 379 | PASS | missed too | not run |
| 7 | extra clause inside ENG_ATTEMPT's boundary skip | 50 | PASS | missed too | not run |
| 8 | whole-subject loop in the utf8 search wrapper | 2804 | PASS | missed too | not run |
| 10 | extra utf8-only test inside a compound's part | 34 | PASS | not run | not run |

No plant is meant to move an answer. Checked by running for 1 and 2 only: 3 patterns, 786,432 calls each (6-character subjects over 8 symbols, one of them two bytes; startpos 0..2), identical hit counts and answer hashes. For the others it is by reading: the added tests compare a position with (size_t)-2.

### RULES-1 CONFIRMED: the round-up statement is removed wherever it stands, any number of times (REGRESSION against the replaced check)
Severity: coverage (a speed decision passes). Effort: about 4 lines in the script. `enc_hot_loop.py:126` ROUND_RE and `:274-280`.
Plant 2 puts `while (!(attempt_position >= subject_length || (subject[attempt_position] & 0xC0) != 0x80)) attempt_position++;` at the head of the VM's `for (;;)`, so utf8 runs it on every attempt. 2151 patterns moved; new check PASS; the old check is red on it, at its default 250 blocks as well. This breaks the promise "nothing the old one caught is lost". S5225 only guards a neighbour line of a legal round-up, never an illegal round-up.
General form: "goes alone, wherever it is" also covers ZERO_RE and ATTEMPT_RE. The header's reason is "a start the search MOVED to", and the code never checks that a move precedes.
Closing rule: the code line before a round-up must assign the same variable (`v = ..;`, `v -= ..;`, `v += ..;`) or be the MOVE0 head. False reds on the unplanted corpus: 0. Plant 2: 2151 patterns red.

### RULES-2 CONFIRMED: the no-handoff retry excuses any decision about the handoff when there are no rates (REGRESSION)
Severity: coverage / speed. Effort: about 6 lines. `enc_hot_loop.py:580-588`.
Shipped utf8 always has no rates, so "utf8 and NONE" is every shipped utf8 artifact. Rated pairs compile utf8 WITH rates and cannot see it; the unrated pair sees it and is then asked again with the handoff off. The header's sentence "the handoff's own text is compared by the rated pairs" is therefore false for a decision that also reads NONE. Plants 3 and 6 PASS (NOHANDOFF settled pairs 115 -> 702 and 115 -> 467; there is a floor on that count and no ceiling); the old check is red on both, at 250 blocks too. Without the "not nullable" narrowing the new check does go red, on 14 and 11 start-gate patterns only.
A byte compile with true NONE is not available as a control: `findings.md` [7¶6] makes the built-in `default` the end of every chain, and I confirmed that an analysis serving utf8 only still answers from `default` under `-e byte`.
Closing rule, the documented direction (`tuning.md` 2.29¶7: NONE makes no density claim, so utf8 hands over where uniform rates do not): a retried pair is excused only if the first byte text stamps REQ_HANDOFF "none", the utf8 one does not, and every utf8 line shape of the first texts is one some byte artifact emits. Unplanted: 0 red of 115. Plant 3: 583 patterns red; plant 6: 467.

### RULES-3 CONFIRMED: the retry-advance region swallows the landmark re-entry, the start-set skip and the second end test
Severity: coverage / speed; the most expensive hole found. Effort: about 6 lines. `enc_hot_loop.py:130-132, 265-273`.
The region is "everything between the loop's end guard and the block's close". On `(\w+)foo\1` that is the encoding's advance (byte 1 line, utf8 3) PLUS `rx_reqrun` re-entry, the `rx_start_set` skip and `if (attempt_position >= subject_length) return 0;`. All of that is ordinary hot-loop text, emitted by `pcrec_emit_req_attempt_reentry` and `pcrec_emit_vm_start_seek` (`src/gen/emit_vm.c`, just after `retry_adv`). Plant 1 drops the skip under utf8: 361 patterns, PASS. Cost on `([a-c]|x)*?[fo]\1z?`, a 4 MB subject of dots, 9 searches: 243,967,058 -> 1,549,215,346 user instructions, 6.35 times; answers identical. The other two patterns tried did not change, a DFA prefilter answers them first. The old check misses it too, so this is an inherited hole, not a loss.
Closing rule: remove only the backend's own advance lines (`attempt_position++;`, the two-line continuation `while`) and round-ups, compare the rest. Unplanted: 0 red over all equal strict pairs. Plant 1: 361 patterns red.

### RULES-4 CONFIRMED: a removed statement's or function's CONTENT is not checked
Severity: coverage. Effort: small. `enc_hot_loop.py:119-122` (ATTEMPT_RE, ZERO_RE hold `!\(.*\)`), `:117` STARTPOS_RE (`.*`), `:242-246` (a wrapper is dropped whole if any line has `return rx__find(`), `:218-221` (rx__bind_checks dropped whole).
Plant 7 adds a clause inside the boundary skip, which runs per attempt: 50 patterns, PASS. Plant 8 puts a loop over the whole subject in the utf8 wrapper: 2804 patterns, PASS. The wrapper is a prologue and not the engine's loop, but the planted text is itself a loop and nothing reports it. The old check misses both.
Closing rule: the guard must be exactly `!([v == 0 ||] v >= len || (subj[v] & 0xC0) != 0x80)`; the wrapper may hold only the bounds test, the startpos guard and the call. Unplanted: 0 red for each. Plant 7: 50 patterns red; plant 8: 2804. rx__bind_checks has the same shape; I did not plant or measure it.

### RULES-5 CONFIRMED: the start gate looks only at utf8 lines that are new, so a missing accelerator or a byte-only line passes
Severity: coverage / speed. Effort: small. `enc_hot_loop.py:592-597, 659-668`.
`new` is a set difference one way. A line the utf8 side LOST, a line byte alone has, a repeated or reordered line, and any slower form some byte artifact uses are not judged. Plant 4 takes the scan edge away under utf8: PASS. Plant 12 gives byte an extra line: PASS. Wide versions of both were caught, but not by the gate rule itself: plant 4 on every nullable pattern failed on the GATE_DATA floor (115 < 150) and on 7 `RX_DFA_UNIFORM_FOLDS` stamps; plant 12 on every nullable pattern failed on that floor and on 8 `${v}` patterns where libpcre2 disagrees about MATCHEMPTY. A margin of 114 pairs is what a narrower decision hides in.
Closing rules: (a) a byte line shape absent from the utf8 side must be one some utf8 artifact emits: unplanted 0 red; plant 12: 187 patterns red. (b) apart from UTF_CHECK, STARTPOS_GUARD and FINDINGS a gated pair's stamps must be equal: unplanted 2 patterns red (`$|\n` and `$|a`: DFA_PREFILTER "memchr-bounded" vs "none", MEMFN_LIBC); plant 4: 30 patterns red, those 2 included. Someone should look at those 2: utf8 loses its memchr prefilter there. I did not find out whether that follows from the gate.

### RULES-6 CONFIRMED: a pattern with a wider alphabet gets no comparison of its text at all
Severity: coverage. Effort: medium. `enc_hot_loop.py:652-654`.
The stated reason (another automaton) explains tables and decode calls, not a conditional or a lost prefilter. Plant 5 hides on 379 patterns; the only trace is WIDENS_DIFFER 637 -> 639, which no bar reads. The old check misses it too.
Rule tried: apply the gate's vocabulary rule to these patterns. Too dear as it stands: 238 of 603 patterns red unplanted, over 155 distinct line shapes (decode calls, `rx_wclsN`, landing re-decode, computed-goto tables). Excising the decode and wide-class text first would shrink that; not measured. Smallest honest step now: say in the header and the PASS line that 603 patterns (12%) are uncompared. The PASS line says "every shipped artifact agrees .. over 4354 patterns" and leaves the reader to notice.

### RULES-7 CONFIRMED: a compound is dropped before anything is compared
Severity: coverage. Effort: small to medium. `enc_hot_loop.py:556-558`.
Plant 10: 34 of 34 compounds carry the utf8-only test, PASS. The code points at `tests/compound/` G2; I did not check whether G2 would see it.
Rule tried: excise, then the vocabulary rule. Unplanted 102 alien lines, of which 59 are the per-part `RX__F_`/`RX__Q_UTF_CHECK` stamps and nearly all the rest computed-goto target tables; plant 10 adds exactly 34. Dropping those two kinds should leave about 3 to look at.

### RULES-8 CONFIRMED: widens_under_utf8 is wrong both ways
Severity: maintenance (loud) and coverage (silent, small). Effort: small. `enc_hot_loop.py:360-420`.
Too narrow, a false red waiting for a corpus pattern: `(?i)[\x41-\x5a]`, `(?i)[A-\x5a]`, `(?i)[r-\x74]` hold S or K by a range with an escaped end, yet read as not widening; run through `check.sh` each gives a `FINDING strict`. (`:390` skips a range whose end starts with a backslash, and `:371-378` tests only the escaped character itself.)
Too wide, silently uncompared: `\Q.\Ea`, `a(?#.)b`, `\c.a`, a dot in an `(?x)` comment, and an `s` or `k` in a group name or verb under `(?i)` (`(?i)(?<sk>a)b`, `(?i)a(*SKIP)b`). In a run of 8 such patterns, 4 were exempt and only 2 of their pairs differed. I did not count how many corpus patterns are over-exempt.

## PROBED-AND-HELD
- Pooled vocabulary, start gate: a NEW utf8 line shape no byte artifact has is caught. Plants 3 and 6 before narrowing: red on 14 and 11 gated patterns.
- libpcre2 MATCHEMPTY: 0 unjudged on the unplanted corpus.
- The strict bar does see a decision outside the regions: plant 5's first form, keyed on a `.` in the pattern text, leaked onto 31 strict patterns and was red.
- Uniform rates for NONE, apart from the handoff: 670 of 785 unrated pairs agree with no retry. By reading, a utf8+NONE decision outside the handoff text meets the strict bar there; not planted.
- Byte-only bucket: no ceiling in this check, by reading; but the section's 8.5 differential fails a pattern that compiles under byte and not utf8 (K70 and K51 excused), on the blocks it runs (250 by default, all in the battery).
- A pattern byte refuses is counted nowhere here; only the PATTERNS floor (4500 of 4957) would notice. By reading.
- Advance symmetry, wrapper lines, guard text, round-up context, retry direction: 0 violations each on the unplanted corpus, so none of the proposed rules would hide a present defect.
- Not reached: plants in callee_boundary, var_valid, end_window, bind_checks, the VALUE_RES stamps, comments and seam entry bodies; plant timing in wall clock (box loaded, readings contradicted each other; instruction counts used instead).

## End
CRITIC COMPLETE

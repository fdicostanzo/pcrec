# Findings of critic checks

## Findings

### checks-1 CONFIRMED, compile-time (test strength): the two "worst of job 130" forms do not see K294 on the default gcc
tests/core/state_code_check.py, the FORMS row under "The two worst of job 130's 44,958 patterns (R-10)"; its comment says "with -1 the first did not end and the second took 5.7 s".
Input: the two patterns on plant:S6157 (`last` = -1 whatever the switches), then `kit gcc`. Seconds at -O2, limit of the check GENCPU = 10 s (tests/lib/gen_timeout.sh gen_cpu_secs):

| pattern | gcc-13 | gcc-14 | gcc 15.2 (default) | gcc-16 | subject, gcc 15.2 |
|---|---|---|---|---|---|
| `^[a-z]*(?i:refused\|timeout\|abort\|error\|jan)\b\|^(?:warning)` | 0.09 | 12.67 | 8.9 | 5.91 | 0.10 |
| `^[a-z]*(?i:jul\|eega\|refused\|bar\|POST)$\|^(?:POST\|failed)` -e utf8 | 0.10 | 6.54 | 4.6 | 3.03 | 0.12 |
| `^.*?(?:five Russian words)\z\|^(?:failed)` -e utf8 | 0.12 | 15.72 | 10.5 | 2.80 | 0.13 |

Observed: with the bug the first two stay green on the default gcc (rows.txt agrees: S6157 has 3 reds, the Russian words and two text rows). The Russian words are red by 5 % only: a box a little faster, or gcc-13 or gcc-16, makes all three green; gcc-14 reddens the first and the third. Expected: a row named as the worst case goes red with the bug.
What is left then is the text check of `last` (4 patterns), which holds on every compiler; so the row S6157 is safe, but nothing measures that the CURE still works: a later edit that lets gcc know `last` again (another constant, a clamp) keeps the text and costs 3 to 10 s unseen. Fix: small; a tighter bound for these rows (1 or 2 s of CPU: the good text takes 0.13 s), and the comment.

### checks-2 CONFIRMED, doc: S6140 says it is seen "by D45's limit on their compile"; it is not any more
tests/mech/sabotages/S6140_state_code_lists_back_to_switch.sh:1-2. The two HANGS patterns, both encodings, on plant:S6140: 23 to 41 switches, `last = subject_length + 1`, gcc 15.2 and gcc-14 take 0.06 to 0.13 s. The cure of K294 (R-4) took this reason away; the row is caught by the forms alone. So the HANGS comment in state_code_check.py ("do not end at -O2 on these where the steps are switches") is false for the subject too. Fix: two comments.

Note to checks-1: the 10.5 s are CPU seconds (`time`: user 11.57 s in a second run), and `ulimit -t 10` kills that one compile, so the margin is 5 to 16 % here.

### checks-3 CONFIRMED, speed (a survivor): no check sees WHICH staying state is the home
src/gen/state_code.c home_of: "of those where bytes stay the one that most steps lead back to, `into[s]`". Plant Kc2 takes the FIRST staying state instead (`into[..] > into[home] && 0`).
state_code_check.py on it: 149 PASS, 0 FAIL (the subject's own result). Its one witness with something in front of the run, `^\d{4}-\d\d-\d\d .*(?:..)`, has no staying state in front, so "first" and "most" are the same there.
Observed (`kit many`), subject against the plant:
- `^[a-z]*=.*(?:<the 8 words>)`: 39 steps by a table, 0 switches; plant 0 and 39
- the same for `^[^=]*=.*(?:..)`, `^\w+ .*(?:..)`, `^\s*\S+ .*(?:..)`: a log line with a field or a level in front, the usual shape
Every other suite: `goto *to` is asked by state_code_check.py alone; the 39 corpus patterns with `^` or `\G` and three `|` or more do not move a byte (so the identity gate is silent too); answers are the same by construction. S6151 (home = the start) does not cover it. Fix: one FORMS row, `^[a-z]*=.*(?:W8)` True, and a sabotage row.

### checks-4 CONFIRMED, speed (a survivor): the QUARTER without byte rates is pinned from one side only, and loosely
state_code.c word_list, last line, `choices * 4 > all`. Plant Kc3 writes 8 for 4 (an eighth): 149 PASS, 0 FAIL. The comment puts the gap at 11 % (two words) to 29 % (eight words); nothing between is asked.
Observed under -e utf8: `^.*(?:предупреждение|исключение|неисправность)` 0 tables and 63 switches, plant 47 and 16; `^.*(?:мир|да|нет|ещё)` 0 and 17, plant 13 and 4. The three `-e utf8` corpus lists do not move.
The same number in `w->wide` (with byte rates), plant Kc4: 149 PASS too, but none of my 18 patterns moved either, so there I show no defect, only that no check holds the number. The number is no row of limits.def (the 5, 90, 4, 20 and 12 are), so the registry does not see it. Fix: one FORMS row (the four short words, 0 by a table and 17 by a switch).

### checks-5 CONFIRMED, contract (a survivor): the unit in the declined lookaround DFA's stamp
src/core/compile.c fit_row_write, `look_why`: "cells" or "bytes". Plant Kc6 always writes "bytes".
Input: `^(?:a(?!bb)|b)*a[ab]{11}` with --max-lookaround-dfa-cells=90000000 --max-emit-code-bytes=900000000 --max-emit-bytes=900000000.
Subject: RX_ENGINE_WHY "lookaround DFA: emitted size 221157 > 107000 cells at pattern offset 0"; plant: ".. > 107000 bytes ..". No test holds either wording: grep for `emitted size` and `cells` in tests/ finds none; tests/checkers_d27/gen.py DECL_WHY_RE takes any text (`.+`). The same choice in ENGINE_WHY is held (fwhy seq-cellout), and the note's option is held (note-cells). A default compile reaches it too: `^(?:a(?!bb)|b)*a[ab]{10}` with no option stamps "lookaround DFA: emitted size 110565 > 107000 cells". Fix: one fwhy row.

### checks-6 CONFIRMED, maintenance: two of the three callers of size_same_dfa_can_help have no witness, and S6168 hides it
S6168 makes the function true for all callers; what reddens is `drop-premul` alone (trace build of S6168: seq-cellout and seq-cellucp read `drop-premul@size > decline-dfa-size@size`). Its header also promises the match-here machine: in 15 patterns past 107,000 cells `drop-anchored` never came back (`drop-anchored` in `(?:^|x).*(?:450 words)` is the byte limit's and stands in the subject too).
Plant Kc5 takes the guard out of unroll_could_fit alone: rows, stamps, notes and, where the output went to stdout, artifact md5 equal the subject's in 17 patterns, seq-cellout, -cellvm and -cellucp, counted loops behind 450 words and --size-cap=refuse among them. So run_fallback_table.sh's comment "nor the unroll ladder on the hybrid" is held by nothing.
SUSPECTED: both guards are dead (an attempt DFA has no anchored machine; the cells are refused before vm_plan sets `vm_unroll_helps`). A build with an abort behind each guard, run over the corpus, would settle it. Fix: drop the two, or a witness each; correct the header.

### checks-7 CONFIRMED, maintenance: walker-tables' `ends_one_pass` cell has no witness
compile.c fit_rungs[], row `walker-tables`, FIT_OP_GOES_ON. Plant Kc7 writes FIT_OP_ENDS. Under --harness=first-run-over the list of 200 capitals then gives FIRSTRUN "- ended walker-tables"; the subject gives none. Section `second` of run_fallback_table.sh, which asks 2-* rows for the other rungs, has no row for this one, and fseq prints the same sequence in both. Without the lever artifact and sequence were the same in 9 patterns, so for a caller I found no effect. Fix: one line, `second 2-wktab trplain '(none)' "$W_CAPS"`.

### checks-8 CONFIRMED, maintenance (small): three rows add no catch of their own
S6166 (limit off) and S6167 (classes left out) redden the same 8 checks: 450 words without their classes are far below 107,000, so S6167 is "limit off" again. S6159, S6160 and S6161 all show as the same line, 0 steps by a table and 74 by a switch in the eight Russian words. The exact figure in the stamp (107200) does hold the sum, so nothing is unseen; an S6167 that counts one class too few would test it where S6166 does not.

## PROBED-AND-HELD

- The rows not run here, by `tri` against libpcre2 with the plant. S6153: `(?s)^x.*?$` 78 diffs and `^(?s:.)*?$` 240 of 4,010 asked; the rxt holds `m "x\x0a" 0 1`, which the plant answers 0,2. S6152: `^[a-z]*(?:(?:W8)\n)*$`, 2 diffs of 8,820, both on the empty text, and the rxt holds `m "" 0 0`. S6158: `^(?:\d{1,14}[;,])*` 50 diffs of 11,324, the rxt holds "", "1;", "12,"; five Russian words under utf8 160 of 7,568. Subject: 0 diffs in each. Longest text 56 bytes.
- S6156: fixture `list-find-body` wants comp_a=P8; the subject's listing says P8 residual-shared, the plant's P2 not-copyable. It sees it. (Fixture read, its command run by hand; run_partlayout.py not run.)
- Header against the real red lines, by my own run of state_code_check.py: S6139, S6150, S6154, S6162, S6163 each have the witness the header names. S6137, S6138, S6140, S6151, S6155, S6157, S6159 to S6161 by rows.txt.
- Reach probes: all ask the clean tree for the emitted form the plant removes, and the ones that ask for an absence (S6150, S6162, S6163) ask for a presence beside it, so an empty output does not pass. Read, not run with the fake compilers.
- Kc1 (`none_likely` of the home dropped): red, `^.*(?:mon|sun|warning|panic|10)$`. Kc8 (the half without rates dropped): red, but by one row only, the `(?i:jul|eega|..)` one that checks-1 is about; keep that row's form if its compile bound goes.
- The 12: 12 against 11 switches are both asked (`\d{1,13}`, `\d{1,12}`). The 4: three and four first letters are both asked. 107,000 and the 24: 449 and 450 words, the text 107200, and --max-attempt-dfa-cells=107200 as the exact edge. Raise-only: built-in less 1 refused, built-in, 0 and 2^64-1 taken (run_n1_budget.sh). Read, not run.
- listing_drop: one call for both directions; alloc_check.c has a row for each (`ships` 1 and 2) with `lists` = 2 held exactly, and every allocation of a listing is a trial. Read, not run.
- Changed expectations in tests.diff: none weaker in effect but one, named here and not a finding: run_prefilter_collapse.sh's K41 witness 2 under --size-cap=refuse now takes either size limit (`bytes of emitted code` or `cells`). run_axes.sh and fuzz.py add the new refusal to a list of known ones. Counts 23 -> 24, 7 -> 8, 47 -> 48, 335 -> 341, 89 -> 92 go up with their rows.
- 8 plants built (Kc1 to Kc8, in plants/), 3 trace builds and one of S6168; 104 kit compiles and about 300 by hand, the checker's own on top. Largest list 450 words.

## End
CRITIC COMPLETE

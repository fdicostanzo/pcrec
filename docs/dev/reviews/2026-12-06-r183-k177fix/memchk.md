# r183 k177 — lens memchk

## Findings

### CHK-1 (CONFIRMED gap; severity answer-adjacent/doc; effort small; blast radius: the carried ENGINE_WHY text)
No test asserts the new row's ENGINE_WHY. `grep -rn "over the emitted-size cap:" tests` finds the string ONLY in
S4390's SAB_DESC/REACH (a plant precondition, not a detector). att-scdecl reads ENGINE_SEL (`-|size-cap-retry from=decline-dfa-size`),
note-decl reads the two stderr notes, size_decline_dfa.rxt reads answers. So a wrong implementation that drops
`FIT_CARRY_SIZEWHY` from the row's `.sets` (or breaks the snprintf at compile.c:2787) leaves ENGINE_WHY empty/stale
("dfa overflowed ..." copied from an earlier overflow_why, or an uninitialised zero) and EVERY test stays green; spec
match_api.md §6.3.3¶2 and limits.md 8.5 para 3b promise the text. Fix: one `grep -F 'RX_ENGINE_WHY "dfa over the emitted-size cap: '`
check on the witness's artifact (e.g. in run_fallback_table.sh beside note-decl).

### CHK-2 (CONFIRMED gap; severity answer/size; effort small)
The sequence decline-dfa-size > drop-handoff > drop-islands (the two new fit_seq_legal pairs, compile.c:1962-1963) has no
witness. Hand repro with kit (asan tree = subject build): 1500 random 8-letter words as `(?:w1|w2|...)`
(file memchk/alt1500.txt), flags none: rc=0, notes show drop-premul? no: decline (1,211,055 B DFA) then
"dropped the VM's required-run handoff" then "dropped the VM's alternation islands", ENGINE_SEL size-cap-retry, 495,770 B.
Existing seq-* rows reach drop-handoff/drop-islands only via the drop-prefilter path (seq-isl1000, seq-hodrop), never after a
decline. A wrong implementation that omits one of the two pairs, or lets decline be followed by something else, is caught
only if the trace self-check is armed in a non-trace build (it is not); no test pins this.

### CHK-3 (CONFIRMED gap; severity answer; effort small)
No test covers "decline fires AND the VM retry is also over a cap". Witness (rc=1, clean, no sanitizer report):
memchk/alt3000.txt (3000 random 8-letter words, alternation, default flags). BASE refuses quoting the DFA's figure
(`1601106 bytes of emitted C source` style at n=2000/2400/2700); SUBJECT refuses quoting the VM retry's figure
(n=2000: 638,999 B code, limit 500,000; n=3000: 953,342). So the user's refusal text silently changes from the artifact they
were selected to the one they never asked for, and no test pins which figure is quoted nor that the refusal stays rc=1.
A wrong implementation that returns the DFA's refused size, or that loops/doubles the VM attempt, passes everything.
Not a bug (answer is a clean refusal; D158 is about completing where possible), a doc/test gap: limits.md 8.4/8.5 should
say the refusal after a decline quotes the VM's figures (if it does, add the cell).

### CHK-4 (CONFIRMED; plant classification; informational)
Plant compares on the witness `[ab]*a[ab]{13}c?d?e?f?` (kit/stamps, subject vs plant):
- plant:S4390: REACH count subject=1, plant=0 (differs, REACH discriminates). Behaviour: LOUD: rc=1
  "pattern too large: 1071957 bytes ... (limit 1000000)" vs subject rc=0 VM artifact 25,086 B. Detectors would trip: seq-decl
  (`ok` expected, refused), att-scdecl (no artifact, trace record absent), note-decl (no decline note). The plant also fires
  seq-declref? no (refuse@size unchanged) and seq-decldfa unchanged: SAME on those two rows, correct (they are controls).
- plant:S238: REACH (the `\p{L}\p{N}\p{Lu}` probe) subject prints both lines, plant prints only `DFA_MATCH "search-filter"`
  (discriminates). On the new witness: SILENT-MOVE: rc=0, ENGINE_SEL "selected" instead of "size-cap-retry", artifact 25,080 vs
  25,086 B (WHY figure 1,071,951 vs 1,071,957), engine/answers identical. Caught by att-scdecl (expects size-cap-retry) in
  fallbacktable, but S238's own SAB_SUITES is `anchoredmatch` only: that detector sees S238 through the old \p{L} rows;
  the NEW row's share of the 6->7 count is detected only by fallbacktable, which the S238 row does not list. SAB_COUNT 7 matches
  `grep -c` of the cells line in compile.c (7 single-line occurrences, 1505's is multi-line and a different cell set).
  Also note the S4390 SAB_DOC_FIGURE points to lanes/k177fix_report.md, a lane file, not a durable doc.

### MEM-1 (held; recorded for the owner's setjmp ask, no defect)
Read compile.c 2479-2810 and job_cleanup (274+): the decline row is a RETRYING row (case list at 2769 breaks to the `sets`
routine), so it takes the identical path as drop-premul/sel1-drop: carries read from `cx` BEFORE `job_cleanup(&cx)`
(OVW/SIZECAP/SIZEWHY at 2780-2790 are plain memcpy/snprintf into the OUTER `overflow_why` array and the outer
size_cap_* scalars, never pointers into the freed Job/arena), then job_cleanup frees every machine/StrBuf/arena, `cx` is a
fresh stack Ctx per attempt (`memset 0`), and `dfa_size_declined` is a bool derived from `fit_fired`, not storage.
No read after free: `cx.dfa_overflow_why` is memcpy'd INTO the new cx from the outer array. `dfa_memo` is outer and freed
on every return path. The only newly reachable non-local exit is the same longjmp-to-attempt-frame landing the siblings use.

## PROBED-AND-HELD
ASan+LSan tree (kit asan), exit codes (99 = sanitizer report; none seen), 24 compiles:
- witness `[ab]*a[ab]{13}c?d?e?f?`: default rc=0 (decline, VM 25,086 B); `--engine=dfa` rc=1 (refusal 1,071,949); `--size-cap=refuse` rc=1;
  `-e utf8` rc=0 (29,408 B); `-i` rc=0 (26,963 B); `--no-captures` rc=0 (25,086 B). No sanitizer text, no leak report.
- variants: N=14 and `[a-z]{500}` / `(?:[a-z][0-9]){...}` suffixes overflow STATES (not size, decline not reached; rc=0);
  `(?:c?d?e?f?){3}` suffix declines rc=0 (32,529 B); `(?:\d{50}){100}` stays DFA 553 KB.
- VM-also-over-cap: exists cheaply, memchk/alt3000.txt (3000 words, no flags) rc=1 clean under ASan; also with `-e utf8` rc=1,
  `-i` rc=1 (4,477,416 B code), `--no-captures` rc=1; alt2000/2400/2700/3900 rc=1 (the VM figure quoted, see CHK-3).
  `--engine=dfa` on alt3000 under ASan hit the 120 s watchdog (DFA build of 3000 words; BASE-equivalent cost, not the row's); on alt1500
  rc=1 clean. `--size-cap=refuse` on alt1500 rc=1 (output cut, no SAN text). Minimum witness length: 22 chars (the N=13 one);
  minimum VM-also-over: ~2000 words (~18 KB pattern).
- alt1500 (decline then VM drops handoff and islands, compiles rc=0 at 495,770 B) clean under ASan.
- One unreproduced oddity: a first run of alt2000 printed `ENGINE_SEL "overflowed-dfa"` lines beside an rc=1 header; a rerun gave
  rc=1 with no artifact (stale-file impossible by kit's rm -f; probably the grep of a prior case printed after a timeout). Not chased.
Plant compares: 2 plants x REACH + witness = 6 runs, results in CHK-4. Predicate check: `fit_decline_dfa_applies` requires
`fit.chosen == ENGM_DFA`; the existing auto-VM size seq rows (seq-pfcd2, seq-pfclow, seq-isl1000, seq-hodrop, 17 in all) would
trip a variant that dropped that clause (an extra decline row/note), so that wrong implementation IS caught; the
`!dfa_disabled` and `fit_sel1_eligible` (-fprefilter / island_route) clauses have no dedicated auto witness beyond sharing the
sel1 predicates.

## End
CRITIC COMPLETE

# k50 coverage

## Read

COMMON, brief, both check scripts, enc_hot_loop.py whole, rows S5221-S5230 S477 S3450 S3485 S4535 S1978 S1988 S1989, critics.md, style.md (top), K51/K52, the diff outside the check.

## Findings

### coverage-1 CONFIRMED (coverage): an EXTRACT-FAIL, or a killed worker, hangs DD12a(i) for ever instead of turning it red
enc_hot_loop.py:41 `die()` is `sys.exit(2)`, but its excise() call sites (unbalanced braces; "no closing brace for the retry advance")
run inside a `multiprocessing.Pool` worker (main(), `pool.map`). CPython's pool worker catches `Exception` only (pool.py:126), so SystemExit
ends the worker, the pool starts another, the chunk is lost and `pool.map` never returns. A worker killed by a signal (OOM) does the same.
Command: enc_hot_loop.py with a wrapper compiler (coverage/t/wrap.py) that drops one closing brace from `foo(bar)`'s artifact, 4+3 patterns,
1 worker, `timeout 90`. Observed MODE=die: prints `EXTRACT-FAIL byte foo(bar): unbalanced braces for rx_valid_upto`, then rc 124 at 90 s.
MODE=kill (worker SIGKILLed): no output, rc 124 at 90 s. Control without MODE: finishes in seconds, rc 0. Expected: rc 2 and the section's
"the comparison itself failed to run". The caller in run_encoding_checks.sh puts no timeout on the python, so the section hangs with its
output in a file nobody prints. The old check ran serially in one process: die() printed and exited 2, and the shell's bad() fired. So the
guard "extraction FAILED" is LOST in practice (it is a hang, not a verdict).
Severity coverage; effort small (raise an Exception subclass in excise and catch it in check_pattern as a fault; use
concurrent.futures.ProcessPoolExecutor, which raises BrokenProcessPool on a dead worker; bound the call with the watchdog or $TIMEOUT_BIN).
Blast radius: this file and one shell line. Class: sys.exit in a pool worker.

### coverage-2 CONFIRMED on the clean corpus, plant below (coverage): the `advance` region is not the encoding's text; it hides the VM's whole retry block, and on hundreds of artifacts the whole attempt loop
enc_hot_loop.py ADVANCE_RE + the `while lines[i] != '    }'` scan in excise(). Two faults, both read from emitted text:
(a) after the encoding's own two statements (`attempt_position++;` and the continuation-byte loop) the emitter writes shared pcrec text in
the same block: the prefilter re-entry and window update, the reseed counter, the landmark move, the start-set seek
(src/gen/emit_vm.c:14273-14280). All of it is dropped from both sides unread. That is the VM's per-attempt hot path.
(b) the start-set seek before the loop ends in the same guard line, `if (attempt_position >= subject_length) return 0;`, so on those
artifacts the region opens there and runs through `for (;;) {`, the matcher call and every give-up test to the loop's close
(e.g. `(?<*((?:ab|ac)c?|a))d\1`, `(a|b\1)+`, `(?:(a|bb)x)+\1`): the entire attempt loop is unread.
Fix measured: excising exactly `attempt_position++;` plus the two-line continuation loop leaves the clean corpus GREEN (STRICT 4354, 0
strict, 0 gate, 0 fault; coverage/t/e1.py `narrow`), so the wide region buys nothing. The opposite edit (run to the function's `}`) is
also green, so nothing bounds the region (S477, the deleted row, bounded the old handoff region; no row bounds this one).
The old check had the same region (base run_encoding_checks.sh GUARD_RE), so this is carried over, not lost; but the promise "red when any
encoding decision reaches the hot loop" is false there. Severity coverage; effort small; blast radius excise() plus one row.

### coverage-3 CONFIRMED by plant (coverage; cost only, no answer changes): LOST: the start-gate class has no exact set and no form ceiling, so an encoding-keyed FORM choice on gated patterns is green
Rule 2 admits any gated pair whose utf8 lines each occur SOMEWHERE in a byte artifact of the run (`vocab`, 7,823 lines). Declining a table
form is always built from such lines. Plant (coverage/p1, K50P=F, build rc 0): src/gen/emit_dfa.c `edge_applies` returns false when the
encoding has `start_cls`, `pcrec_startgate_needed(cx)` and the pattern is longer than 9 bytes: the utf8 matcher loses every scan edge.
New check: PASS, "264 -> 156 differ in table data only, 69 -> 181 also in table form"; the numbers move in the log and nothing fails.
Old check, same plant against its own unplanted run: GATE 382 -> 263, GATEFORM 112 -> 245, unlisted gate rows 202 -> 217, stale 1 -> 2.
Its guards were the manifest's exact set in both directions and the ceiling of 16 forms. Applied to every gated pattern the new check does
go red, but only by `GATE_DATA is 115, floor 150 — the population it counts collapsed`, which names the wrong cause.
Fix: hold the FORM of a gated pair to a reason (the extra byte class may add an accept-by-class/end view and remove a stop row; it does not
remove a scan edge), i.e. also judge lines the utf8 side LACKS (`new` is computed one way only, sb minus sa), or at least a ceiling on
GATE_FORM. Severity coverage; effort small to medium; blast radius check_pattern/report and one row. Class: a one-way set difference.

### coverage-4 CONFIRMED by plant (coverage; cost only): LOST: an encoding-keyed selection on a wider-alphabet pattern is seen by nothing
Rule 3 exempts 603 patterns wholly; only the seam/END_WINDOW faults still read them. The old check held every pair, these included, to
SELECT_BAD: the pre-check's scanned byte is the stamped REQ_BYTE/REQ_RUN member, REQ_WHY agrees with the pre-check present, a utf8-only
`dominated` only as the identity elision, the handoff stamp with its gate. Plant (coverage/p1, K50P=W, rc 0): `req_dominated_applies` returns true
under an encoding with `start_cls` when the pattern holds an unescaped dot: utf8 drops its pre-check. New check: PASS, every count as on
the unplanted compiler. Old: SELECT_BAD 186 -> 238. The exempt set is where multi-byte code paths live, so it is the likelier place for such
a slip. The new header says "its answers are §8.5's", which is true of answers and not of this. (Same rule without the dot guard being
exact: a first version that also hit `\.` was red on 15 strict pairs, so the strict bar does work where it applies.)
Fix: for wide pairs keep the stamp-against-text half as a fault rule (it needs no byte twin). Severity coverage; effort medium.

### coverage-5 CONFIRMED (coverage): with no libpcre2 the start-gate class is not judged and the section says so only in a count
match_empty() answers None when the library does not load; report() then adds to NO_ORACLE and does not fail, and run_encoding_checks.sh
prints "N unjudged by libpcre2" with no SKIP line and no bar. Run: the subject's S5227 compiler (every pattern gets the start gate) with
the check's `PCRE2 = _pcre2()` set to None (coverage/m1): 3,619 pairs in the class, 3,619 unjudged, GATE_BAD 0. The run is red only through
`NOHANDOFF is 0, floor 50`, a side effect with an unrelated message; with libpcre2 it is GATE_BAD 3,267. Expected: a loud SKIP naming the
library, as the registry check does (CLAUDE.md, PC-3), or a bar on NO_ORACLE where the library loads. Same hole with the library present: a
pattern libpcre2 refuses in a gated class is unjudged and green. The old check needed no library. Severity coverage; effort small.
Blast radius: one shell line. Not reached: a real tree without the library.

### coverage-6 CONFIRMED (coverage): S5230 does not witness the rule its header names; four rows share one rule and several rules have no row
Deleting `off_machine` (coverage/m2: the call replaced by `[]`) leaves S5230 RED: `23 start-gate pair(s)`, through the vocabulary rule
(`a{0,4}$`: "no byte artifact emits: ..."), against 134 with the rule. The matrix scores a row DETECTED on any extra failure, so the rule
can be removed and every row stays detected. Aim the plant at the forward edge only (`a*`, where the finding is the number), or have the
row grep its finding text.
By rule: strict bar S5221 S5223 S5224 S5225; endwin_faults S5222; vocabulary S5226; libpcre2 S5227; STRICT floor S5228; FINDINGS digest S5229 (also
red by the strict bar, the gate bar and two floors, so it does not isolate the digest rule). No row at all: asymmetric entry, asymmetric
advance, the five exactly-1-per-side counts, "the byte artifact carries N region(s)", END_WINDOW under utf8, var_valid without a definition,
the vacant-region bar, the seam-row floor, every floor but STRICT, and EXTRACT-FAIL (coverage-1 shows that one does not work). House rule:
critics.md lens 4. Severity coverage; effort small (rows are check-side edits); blast radius tests/mech and the shard table.

### coverage-7 CONFIRMED (coverage; the hole is older than the branch): §8.5 counts a block whose artifact gcc refuses as an agreeing block
run_encoding_checks.sh enc_block: a failed gen_cc sets n_cc=1 and nothing else. A wrapper compiler that appends one line of non-C to the
utf8 artifact of `foo` (coverage/t/w85.sh MODE=bad, a 5-block tree): "ran 5 ASCII blocks (1 cc-skipped), 0 divergences" and "PASS: §8.5
byte and utf8 artifacts agree on every ASCII subject (5 blocks)". The base did the same (`ccfail`), and the branch's rewrite of this loop
kept it. Fix: bad() on n_cc, or a bar of 0. Severity coverage; effort trivial. Class: a skip count nobody bounds (K35).

### coverage-8 (doc / maintenance, all CONFIRMED by reading)
- docs/dev/known_issues.md K51 still says "All four patterns are manifest rows" and "HELD BY: ...k51_giveup_divergers.txt"; the branch
  removed all four rows because the patterns now agree. The entry was not updated, nor its status.
- With no K51 rows, the manifest file, both excuse branches in enc_block and the accounting loop (about 40 lines of run_encoding_checks.sh)
  serve an empty list. Delete them with the rows; a next give-up can bring its own.
- "CHK3/DD12a/S-U8 are compile-only and always run in full" (run_encoding_checks.sh header; Makefile test-encoding-checks comment): CHK3
  reads `$WORKDIR/b_*`, the §8.5 slice, so at the default it sees 250 blocks. Only DD12a(i), DD12a(ii) and S-U8 are independent of the slice.
- docs/dev/known_issues.md K52 "FIXED" text describes the replaced instrument (three regions, ENC_MAX_BLOCKS=250 figures); one pointer line
  to enc_hot_loop.py is owed.
- ENC_PROCS=0 loops for ever in §8.5 (`jobs -rp | wc -l` >= 0 is always true; observed rc 124 under a 20 s timeout). ENC_PROCS also ignores
  the PROCS that make and battery.sh pass, so three workers start beside a `make -j` battery whatever PROCS says.
- The floors' "Measured" line (4964 4361 .. 4964 789 .. 7831) is not what the frozen subject reads (4957 4354 .. 4957 785 .. 7823).

### coverage-2, plant results (CONFIRMED)
Plant (coverage/p1, K50P=A, rc 0; cost only): src/gen/emit_vm.c writes `if (attempt_position == (size_t)-2) return 0;` in the retry block, after
the start-set seek, under utf8 only. It is S5221's own line, one block further in. 2,151 shipped utf8 artifacts have that retry block (counted from the emitted
texts; compounds included). New check: PASS, all counts as unplanted. Old check: every counter as unplanted. With the narrow excision
(coverage/m3): red, 2,100 strict pairs and 239 gate pairs, and green on the clean compiler. Part (b), counted on emitted text: the same line put inside the
loop, before the matcher call, is invisible to excise() in 392 of 2,151 artifacts (coverage/t/syn.py).
Sibling sites: K49's extraction in the same script uses the same pair of anchors, on `a*` alone, where the block holds only the advance.

### coverage-9 CONFIRMED by plant (coverage; cost only): LOST: a handoff decision taken by encoding at uniform rates is excused, and nothing bounds how many pairs take that way out
Rule 1's second ask (`-fno-req-handoff` on both sides) forgives ANY unrated difference that goes away with the handoff. Plant (coverage/p1, K50P=N, rc 0):
`req_handoff_applies` returns false when the encoding has `start_cls`, the pattern has no start gate and the byte-rate answer is NONE, i.e. for shipped utf8 only
(787 shipped utf8 artifacts state a handoff today): utf8 loses the handoff, the rated pairs never see it. New check: PASS; NOHANDOFF 115 -> 467 is printed
and has a floor (50) and no ceiling. Old: SELECT_BAD 186 -> 811 (its "REQ_HANDOFF ... an unexplained presence asymmetry"). Without the
start-gate exception the new check was red on 11 gated pairs only. The header's cover, "the handoff's own text is compared by the rated
pairs", holds for the text and not for the decision under NONE, which is what every utf8 artifact ships with.
Fix: admit the second ask only where one side's REQ_HANDOFF/REQ_WHY differs in the direction COMPARE's NONE explains (utf8 keeps, byte
drops), or give NOHANDOFF a ceiling. Severity coverage; effort small. Class with coverage-3: an excuse counted with a floor only.

### Table: the old section's guards
| old guard | verdict | by what |
|---|---|---|
| libpcrec.a absent / seam reader does not compile / lists nothing | KEPT | same three bad() in the subject's shell |
| instrument failed to run | KEPT for a traceback or a timeout | shell "the comparison itself failed to run"; hung compile: rc 1 at 61 s, pattern named |
| EXTRACT-FAIL | LOST | a hang, coverage-1 |
| PAIRS floor 200, STRICT floor 150 | KEPT, stronger | PATTERNS 4500, STRICT 4000 (S5228) |
| WIDENS not empty | KEPT | WIDENS floor 400 |
| NEXTPOS_BAD | KEPT | compare(), exactly 1 per side, a fault (no row) |
| SELECT_BAD: END_WINDOW stamp vs clamp, utf8 declines | KEPT | endwin_faults, S5222 |
| SELECT_BAD: FINDINGS per side | KEPT | the digest rule in check_pattern, S5229 |
| SELECT_BAD: var_valid called, not defined | KEPT | compare() (no row) |
| SELECT_BAD: scanned byte / cube / REQ_WHY / handoff gate vs own stamp, strict patterns | KEPT where one encoding moves; for a slip common to both, only the named patterns of run_prechecks.sh sections 3.1b and 3.6b | strict bar, S5223 S5224 |
| the same on wider-alphabet patterns | LOST | coverage-4 |
| SELECT_BAD: handoff presence asymmetry | LOST at uniform rates | coverage-9 |
| SELECT_BAD: handoff block ceiling (S477) | MOOT for the handoff (its text is compared now); the same fault is open for `advance` | coverage-2 |
| presence members differ, one-sided run (S3450, S3485) | MOOT | no such normalization; equal rates give equal text |
| run-pick position and its negative control (S4535), prior-form bucket | MOOT | rates removed at the source, S5229 |
| floors HANDOFF_BOTH, PRESENCE_ORDER, LONE, RUN_ONE_SIDED, PRIORRUNPOS, PRIORFORM | MOOT | they counted the deleted normalizations |
| derived entry floor, ROWMISS, asymmetric entry | KEPT | ENTRYROWS/REACHED, compare() |
| asymmetric advance | KEPT, stronger | was a line without a bar, now a fault |
| region vacancy (hand list of 21) | KEPT, derived | EXCISED =0 over all regions |
| gate manifest exact set: a new member | LOST in part | libpcre2 (S5227) stops a non-nullable member; a nullable one is free |
| gate manifest exact set: a stale member | LOST | only floors 150/30 against 264/69 |
| gate class floor 10 | KEPT, stronger | GATE_DATA, GATE_FORM floors |
| form ceiling 16 | LOST | coverage-3 |
| undeclared-form exact list | LOST as a list | vocabulary rule instead, coverage-3 |
| DIVERGE_STRICT | KEPT, stronger | whole corpus, no FORM excuse; S5221-S5225, S1988, S1989 |

## PROBED-AND-HELD

- Rows: each S5221-S5230 plant applied, built rc 0 and its run is red. The finding is the one its header names for S5221-S5228; S5229 shows
  the digest and the strict bar as its header says; S5230 is coverage-6.
- S1988 (an older row of this section) planted: red, 5 strict pairs, `+RX_CHARGE_WORK(N);`. S1989 replayed by unlisting the symbol: red, 1 strict pair.
- Check-side mutations over the whole corpus that ARE seen: an entry's excision running into the next function (fault 4957, ROWMISS 2, strict 23); the
  search body dropped whole (advance and end_window vacant, 256 faults); the classifier exempting every pattern with `\1` (STRICT 3941,
  floor 4000). Seen as green: `advance` run to the function's end (coverage-2); vocabulary rule off on the clean compiler (S5226 covers it).
- Hung compile: 60 s timeout, the run ends at 61 s, rc 1, and the traceback's last line names the pattern.
- §8.5: a worker killed by SIGKILL gives "the worker for block 3 left no result", FAIL, no hang. The K70 excuse matches the
  refusal's exact text and expires loudly at the full sweep. The four retired K51 patterns compile under both encodings (8 of 8 rc 0).
- Text-level cases that excise() swallows, but another check owns: a startpos guard on a byte artifact (S233, suite startbnd), next_pos's body (K49).
- Unplanted run: PASS, 4957 / 4354 / 603, equal between my serial in-process replay (16,086 texts) and the shell run.
- Row cost: the comparison takes 80-100 s with one worker, once per `encoding` row; the shard table estimates 95.9 s for every new row.
- Budget: 8 plants (p1's variants A F F2 W W2 X N N2, one tree), 23 whole-corpus runs with the replays counted.
- NOT REACHED: output at PROCS 1 against 3 (read only: pool.map keeps order, new/diff lists are sorted, so equal by construction); a real tree
  without libpcre2 (simulated); the full §8.5 sweep's time; style.md/coding.md line by line.

## End

CRITIC COMPLETE

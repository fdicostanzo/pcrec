# CHECKS, critic round bool7c (r300)

Plants are `R/plants/CHECKS-<name>/tree`, defined in `R/CHECKS/mk.py`. "Slice" = pins, named and the slice's own programs through the
plant's span_check (`R/CHECKS/quick.sh`; answers from the subject's span_answers.py, stride 13). Logs: `R/CHECKS/q`, `R/CHECKS/log`.

## Findings

### CHECKS-1 CONFIRMED. No program has pending members on BOTH sides of a span's own; a START or a TEST that loses the upper ones there stays green
Severity: answer (coverage; the shipped code is right). Effort: small. Blast radius: `pay_add`, `pay_test`. Where: src/ir/dfa.c `pay_add` last loop, `pay_test` window; tests/bool_ops/span_answers.py `looks()` (`one`).
- Plant `add-both2`: START puts back the members above its own only when none is pending below. Plant `test-both`: TEST drops a member above its own when one is pending below.
- Both: pins 6/6, named 15/15, all 11 slice families `wrong=0`, and the FULL look family (975 programs) `wrong=0`.
- Only look can hold the case: it needs an earlier and a later lookahead, and a loop. S5010 drops the upper members always, so it does not cover this.
- Smallest witness found, answers from libpcre2 on the same pattern with `[ab]&[ab]` written `[ab]` (`R/CHECKS/wit/wit.ans`, subject tree: wrong=0):
  `(?=[ab]{1,3}c)(?:(?:[ab]&[ab])(?!ba))+c` on `abac`. Both plants print
  `match-here at 0 ends at 4, the search found (1,4)` and `got 1:1,4:1,4, want 0:1,4:1,4`; `wrong=4`.
- Fix shape: add that program (and an `&~` twin) to `one`, and a sabotage row for each of the two plants.

### CHECKS-2 CONFIRMED. The dead cell of the `&` line can be KEEP instead of DIE and nothing is red
Severity: size (a wrong cell means larger machines, nearer the state caps). Effort: one pin. Where: src/ir/dfa.c `chk_resolve[true][CHK_HOLDS_IN][CK_DEAD]`; tests/bool_ops/span_check.c `pins[]`.
- Plant `in-dead-keep` (RS_DIE -> RS_KEEP): pins, named, slice and full look all green. No answer can move: TEST rejects a dead member.
- States built/minimized, subject -> plant: `a+&a` 2/2 -> 3/3 in all three machines; `[ab]+&a{3}&~b{2}` search 4/4 -> 12/5.
- S4997 exchanges both dead cells, so it is no evidence for this one (CHECK-24). None of the three pins has an `&` whose checker dies while the left operand goes on.
- Smallest witness: the pin `{ "a+&a", {2,2,2}, {2,2,2} }`. The other five cells of the two span rows were planted or are covered: see PROBED.

### CHECKS-3 CONFIRMED. Without libpcre2 the suite passes with no program compared, and the mech arm then reads oracle-only rows as UNDETECTED
Severity: maintenance. Effort: small. Where: tests/bool_ops/run_span_check.sh (exit on 77), run_bool_ops_tests.sh section 6, tests/mech/run_sabotage_matrix.sh `boolops)` arm.
- `ANDSPIKE_PCRE2=/nonexistent.so bash run_bool_ops_tests.sh` ends: `SKIP: span_check answers: libpcre2-8-0 absent (not a pass)`, `checks passed: 18`, `checks failed: 0`, rc 0.
  The skip is visible in the log and is the house form, but the summary lines do not carry it.
- The `boolops` arm scores only `checks failed`. Other oracle arms of the same file (pc3, pc4, laexpand, findall) grep `^SKIP:` first; this one does not.
  S5006, S5010 and S5012 have no red outside the answers, so on such a box they would score 0 fails, UNDETECTED. (Read from the arm's code; mech was not run.)

### CHECKS-4 SUSPECTED. The library is not found the way the tree finds it, so a box WITH libpcre2 can skip for ever
Severity: maintenance. Effort: small. Where: run_span_check.sh sources no tests/lib/resolve_pcre2.sh; spanmodel.py `os.environ.setdefault('ANDSPIKE_PCRE2', 'libpcre2-8.so.0')`.
- That name is the Linux SONAME. On the Mac the library is `libpcre2-8.dylib`, so the load fails and the family run is a SKIP (CHECKS-3).
- On Linux the loader's copy is used, not the one `resolve_pcre2.sh` resolved and announced; CI is right only because it also sets LD_LIBRARY_PATH.
- Confirm: run the slice on the Mac. Fix shape: source resolve_pcre2.sh and pass `PCREC_PCRE2_PATH` as `ANDSPIKE_PCRE2` when it is set.

### CHECKS-5 CONFIRMED. Three SAB_REACH_POP probes do not prove reach
Severity: maintenance. Effort: small. Where: tests/mech/sabotages/S5006, S5010, S5001.
- S5006 names `x&~x`, which is only in span_check's `pins` entry case. The plant leaves pins at 6 of 6; its reds are ctx, utf8 and chain. The probe names a program that cannot see the plant.
- S5010 names `one letter a pass`, a COMMENT in span_answers.py. The programs under it can go and the probe still reads reached. In the slice ONE program is red
  (`(?:(?:[ab]&(?:[ab])+)(?!ba))+`, element 0 of the family, so stride 13 takes it); a program added in front of it moves it out of the slice.
- S5001 names the check's own message text, not a program.
- Fix shape: put the S5010 witness (and CHECKS-1's) where the stride cannot drop it, for instance in `named`, and point each probe at the program that goes red.

### CHECKS-6 CONFIRMED. A family dropped from the runner's list passes
Severity: maintenance. Effort: one line. Where: run_span_check.sh `FAMILIES`, span_counts.tsv, run_bool_ops_tests.sh section 6.
- Plant `r-fam`: `FAMILIES="chain"`. Output: pins, named, `slice chain` PASS, rc 0. Ten pinned rows of span_counts.tsv are read by nobody and nothing says so (CHECK-6, the invented line).
- The caller adds up PASS lines but pins no number. Fix shape: take the family list from span_counts.tsv, or compare the two lists.

### CHECKS-7 CONFIRMED. `pcrec_checker_bearing` has no caller, so its changed clause is untested and dead
Severity: maintenance. Where: src/core/internal.h:6641. A grep of src, tests, cli, lib, docs and scripts at the subject finds the definition only; BASE is the same.
Plant `bearing-base` (the clause removed) is green everywhere, necessarily. Either it lands with its first reader in U7d, or the design names that reader and U7d's gate plants it.

### CHECKS-8 CONFIRMED. The SET merge of `obl_insert` can be lost with every bool_ops check green
Severity: size. Effort: one pin. Where: src/ir/dfa.c `obl_insert`, the equality line, rewritten by this change.
- Plant `obl-dup` (that line removed): pins, named, slice, full look green. On 250 generated programs `(?:(?:[ab]{1,2}&~bb)(?=..|?!..))+` (`R/CHECKS/pats.txt`) 36 have more states built, for example search 130 -> 148.
- It concerns lookaheads beside a span, never a span's own member. tests/core was not run on the plant (outside this brief), so product_check may see it; no sabotage row plants the line.
- The backward search itself moved nothing in the same 250 programs when deleted (`obl-append`, `add-order`, `obl-qorder`): every insertion met was already in order. Not a fault.

### CHECKS-9 CONFIRMED. A family with one wrong answer reports no count, and the message says the count is missing
Severity: maintenance. Where: run_span_check.sh `sweep`: span_check's rc 1 writes `.bad`, so the COUNT line it did print is not read.
On S5006: `FAIL: span_check slice: a part has no count (above)` and `slice ctx: got ''`. The number of wrong answers is never shown. A red run is still red; it is harder to read.

### CHECKS-10 CONFIRMED. Small faults of row headers and scope
Severity: doc.
- S4999: "wrong answers in every family". Both pins and most programs die on a limit instead (`pattern too complex for the DFA engine (>32000 states`, the work budget). Its `a&a` claim is right: `got 0:-:-, want 1:0,1:0,1`.
- S5001: "every span-only program with a reverse machine". The split family is red too, and all its programs use the attempt machine.
- S3470: "the 10 marks" in prose; SAB_COUNT is 12 now (11 at BASE). The count itself is right.
- `chk_entry`'s `side` clause has no row (S4995 covers body, S5003 polarity). Plant `side-ask` (TEST asks for CHK_UPCOMING) is red by name on every program; with the clause also gone (`side-noask`) all is green, because the entry returned is still right.
- `make test-span-check` is named only by the Makefile and docs/testing.md: no battery stage and no cloud table runs the full families.

## PROBED-AND-HELD

- Rows: slice run on all 18 new plants and on S3873 S3897 S4004 S4925: all red. The reds match the headers except as in CHECKS-10. S5002, S5005 and S5008 are red on one pin only, S5007 on two, as they say.
  S4998 and S5011 share the ACCEPT assertion, S4995 and S5003 the chk_entry one, but they plant different code; I would keep them. S3470 was not run (its suite is compilestack); its edits apply by count.
- Own plants that went red (slice): `in` accepting -> discharge; `~` accepting -> die; `~` dead -> keep (pin 3 only); START without the end view (pin 3 only); `below` lost; TEST's window one too high (look only), one too low, k = 1,
  every span member taken; TEST dropping others; TEST's need assertion off with an early discharge; reverse pair swapped; filter body not reversed; admission clause dropped; the closure's memo without the payload.
- Green and equivalent by reading: `below` with <=, rest inserted first, a start member not resolved at START, distance 0 at START or TEST (an ACCEPT has no way out, so no thread with a distance meets a checker node),
  one assertion removed alone (need, ACCEPT, entry scan, entry order, chk_entry body or polarity).
- The retry machine is reached: S3873 turns `a*&~a` on `ab` red in find-all. The attempt machine: all 110 split and 34 outer programs of the slice.
- Runner: a worker killed with -9 -> `chain 1 FAILED rc 137 (answers)`, rc 1, 3 s; its `timeout` parent killed -> the same; a hang (bound cut to 5 s) -> `rc 124`, rc 1. The real bound is 900 s a part. S5012's short file -> the pinned count.
  PAR-1: parts run through `xargs -P $JOBS`; the serial control compares COUNT lines, not answers. The full run was not made.
- Listings: run_bool_ops_tests.sh is in san_scripts.txt and TEST_SECTIONS and passes SANFLAGS on; run_span_check.sh is called by it. `.PHONY` has test-span-check. all 18 new ids are in cloud_mech_shards.tsv. populations.tsv holds directory walks; none is new.
- The two oracle arms share: the program tree, the resolver for anchors in a LEFT operand, `txt`, and for byte families the find-all loop. They are apart on filters (Python `re` against libpcre2), on the match order and on utf8 stepping. The machines share none of it.
  Held constant: letters a b c and newline (utf8: two swapped); at most 2 filters a node in ctx, chain and look of the slice (3 only in the pins entry list, whose machines are never run); no case-insensitive part, no negated class; searches start at 0 or at the end of a match, never elsewhere; subjects of at most 8 bytes (utf8: 12).
- Volume: 45 own source plants (one, `add-both`, was mis-aimed and is replaced by `add-both2`) (about 2,065 programs each on the slice), look in full on 5 plants (4,875 programs), 6 witness programs on 126 subjects, 250 generated programs for state counts. No emitrun compile.

## End
CRITIC COMPLETE

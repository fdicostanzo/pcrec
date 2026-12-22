# CRITIC CHECKS: k192code

## Findings

### CHECKS-1 CONFIRMED: gates.rxt's only K<0 block cannot see the class the file exists for (S4766)
`(?<=te)\d*(?:z.|.z)` (gates.gen.py second BLOCK) is the one witness whose landmark sits BEFORE the scan (stamp K -2, the add/clamp re-entry shape, emitted condition `landmark_position < scan_position && scan_position - landmark_position > 2`). File header claims "a kept position BELIEVED past its hit answers no match there" for every subject. Input: that block's own 18 distinct subjects, every start, on the S4766 plant: `kit.py CHECKS ans plant:S4766 '(?<=te)\d*(?:z.|.z)' '["a"]' --sub <each>` -> cells=212 hits=128 diffs=0. The other 8 blocks each give diffs (5 to 8 failing subjects).
Cause: `bad` = "te " is not a rejected hit once the gate byte follows it ("te z" matches " z"), so the match is taken before the scan passes a z and re-enters.
Expected: red. Fix shape: bad = "tex " (subject `tex z tex tex te1z.`: S4766 says no match, libpcre2 [16,19); SUBJECT agrees with libpcre2). S4766 still scores DETECTED overall, through the other blocks, so the hole is silent.
The same shape is absent from gate_growth.py's CELLS: unit "tex ", suffix "te1z." reads 16405/32789/65557 on SUBJECT and 2115605/8425493/33628181 on plant S4765, so it would be a working `linear` cell.
Severity: answer (test gap on a wrong-answer route). Effort small. Blast radius: tests only. tests/litscan/gates.gen.py BLOCKS[1], gate_growth.py CELLS.

### CHECKS-2 CONFIRMED: S4769 is not separated from S4768 by any declared cell; the no-run arm and every multi-gate artifact have no standing cost cell
req_gates_kept (src/gen/emit_dfa.c:1709-1721) has two arms: `!nrun && nrest > 0` and the held loop. S4768 kills both, S4769 only the second (`i > nrest` is never true in that loop). Observed: evidence/growth_S4768.txt and growth_S4769.txt are the same 13 lines, same numbers, so S4769 adds no detection, and no cell sees the first arm: a plant `bool out = false;` there would leave all 13 cells green.
Separating witness (kit): `a.{0,3}q` with `--memfn=no-fd-pres-pick` keeps gate 97 on SUBJECT and on S4769, none on S4768; loads with unit "q ", suffix "aq": S4769 12298/24586/49162, S4768 4208650/16805898/67166218.
Multi-gate: `x.{0,3}ab.{0,3}q[0-9]*7` under the same deny keeps 3 gates (113,120,55), `x.{0,3}abcde.{0,3}yz?q` 3 (113,120,121). Every CELLS row expects 0 or 1, and gates.rxt's patterns keep exactly one each even under that deny (all 7 distinct patterns emitted in byte), so an emit_req_gates that re-asks only gate[0] is seen by no standing check (SUSPECTED: not planted). I reached the no-run arm and >1 gate only under that deny (default: one gate at most in the ~15 patterns I emitted), so today this is lever-only coverage. `P9` is defined in gate_growth.py beside CELLS and used only by the opt-in --fuzz.
Severity: speed / maintenance. Fix: two `linear` cells with P9 (one no-run, one with 3 gates), floor and the reach strings to match. Effort small.

### CHECKS-3 CONFIRMED (control's reason) / SUSPECTED (dead test): nothing shows `held` ever decides anything
CELLS' three 0-gate controls read 0 for other reasons: `ab[a-z]*q` has DFA_PREFILTER offset-set and REQ_WHY dominated (no pre-check, no re-entry), `(ab)c?userpass` is --engine=vm (no DFA scan), `(?i)cat[0-9]*` re-enters but has no other necessary byte. So `held` stuck at false (a gate kept for a byte the run holds) is seen by no declared cell.
I also failed to build a witness: five shapes whose extra necessary byte is in the run (`.{0,3}abcde.{0,3}b`, `.{0,3}abcde.{0,3}e[^x]a`, the 26-letter run, and others), default and under no-fd-pres-pick, show no gate and no separate byte test in the text at all; it looks as if the kit already drops a member the run holds before req_gates_kept sees it. Not planted, so SUSPECTED. To confirm: delete the held loop (keep every part) and run emit_sweep: zero movers means the loop is dead code and S4769 plants a line that never decides; movers give the missing control cell. Severity: maintenance. Effort small. src/gen/emit_dfa.c:1713-1719, gate_growth.py CELLS.

### CHECKS-4 CONFIRMED (doc/instrument): --fuzz's docstring and comments claim more than the code does
gate_growth.py ANSWERS: (a) `malloc(n + 1)` carries the comment "exact size: an overread is visible to a sanitizer": the size is one more than the subject, and the driver is built `-O1 -w` with no -fsanitize, so an overread of one byte or more is not visible. (b) "and as a find-all": the variable `global` is updated and never read by anything but its own update; no find-all call is made in the answer check (every start is compared, which covers the starts, but only span 0 is compared, never the captures, although `(%s)` forms are drawn). (c) patterns that do not compile and patterns with no kept gate both return None and are reported only as the drawn/kept difference, so a rise in refusals is not visible.
The clean fuzz result at landing is thus an answers-at-every-start result, with no memory check. Severity: doc/maintenance. Fix: malloc(n ? n : 1) plus -fsanitize=address,undefined, drop `global`, correct the docstring. Effort small.

### CHECKS-5 CONFIRMED: the re-aimed c10 handoff fixture drops a combination and the new sites get no fixture
c10_presence.tsv: old `x.{3}abcde` pinned members 6, run 5, head_max 4 WITH ctx_w 6. New `.{2,4}abcde` pins head_max 4 with ctx_w 0. Both hand off at K 4 (REQ_HANDOFF "4" on BASE old / SUBJECT new). After the change no row pins a run landmark handed off at positive K together with a stated context: the remaining nonzero-K rows are K 1 with no run (`(?<=ab)d|xd`, `b?(?<=ab)c`, `(?<=ab)c?d`), K -3 (`(?<=foo)bar`) and the unbounded `(a+)+zq`.
The file's rule is "exactly one PRE site", so the kept gates themselves (req_gate_add: need REQUIRED, one term, ctx_exact 0, head_max from the byte's own maxoff) are pinned by no C10 row; the fixture moved away from the new artifact shape. Severity: maintenance. Fix: a bounded gap whose bytes are all held or a fixture row form that reads several PRE records. Effort medium.

### CHECKS-6 CONFIRMED: S460 and S1108 are inert on the DFA route now; the lead's place there has a check but no plant
`(?:user|USER)[ \t]*=` emits byte-identical C on SUBJECT, plant S1108 and plant S460 (same md5). So [5.11]'s default-flag rows can no longer red for either row; each rests on the one `--engine=vm` row of that table. The re-aimed reach commands are right for what they claim (the VM text). S457 still moves the DFA route (its plant drops gate 61 entirely). What is left without a sabotage row: emit_req_gates being written before the landmark's use at the entry (pcrec_emit_req_byte_check). lead_of's `rx_reqrun(` exit would read "-" if swapped (by reading, not planted), so a row is cheap.
Severity: maintenance, low.

### CHECKS-7 SUSPECTED: lead_of's new arm accepts a declaration that asks nothing
run_prechecks.sh lead_of matches `size_t gate_[0-9]+_position = ` without looking at the right side. On the VM hybrid `(a|bc)[a-z]{8}.q` its first match is line 260 `size_t gate_113_position = search_from;`, the prefilter's initializer, not a search. No [5.11] row I tried is a hybrid with a kept gate, so nothing is wrong today; a hybrid row added later would read a lead even with the gate's search gone. Confirm by adding such a row and deleting the entry's use. Fix: require `memchr(` on the line. Severity: maintenance, low.

### CHECKS-8 CONFIRMED (maintenance): the reach command of all five new rows is the detector itself, with the cell count spelled in five files
SAB_REACH runs gate_growth.py on the clean tree and expects 'gate growth: 13 cells, 0 failed'. It does prove the kept-gate text exists (the ngate expectation), but adding one cell keeps the check green (CELL_FLOOR is `<`) and turns S4765 to S4769 UNREACHED together. For S4766 the detector is gates.rxt, which the reach never touches: `memfnreach` is declared for it and stays green in the growth part (growth_S4766.txt: 13 cells, 0 failed). The matrix ORs the arms (any_fail), so that second suite is a dead declaration nobody is told about. Fix: a short emit + grep for the site, as S457 does; drop memfnreach from S4766. Also run_handoff_reach.sh's comment says "S4765-S4768", S4769 is missing.

## PROBED-AND-HELD
- S4765: 7 `linear` cells red in evidence, quadratic at x4/x16, the defect it names; controls stay green. S4767: exactly the 3 `stop` cells red. S4768: 7 linear + 3 stop, the stop ones only through the gate count (the old code also stops there).
- S4766: gates.rxt subjects driven through the plant, every start, 9 blocks: 8 red, 1 green (CHECKS-1). A wrong answer, as its text says. The harness arm alone carries the row.
- Thresholds: linear 2.2/4.4 and stop 1.5 separate the plants by a wide margin (stop SUBJECT is 1.00 to 1.01 loads a byte, S4767 3.6 and up). By design a constant-factor regression under `linear` (each gate asked k times) passes; only `stop` bounds a cost per byte, at one gate. Ok as documented, not a claim of the file.
- S3074: the re-aim is one context line; the plant still acts on the attempt loop only (posvar 'a'), its reach greps that text, [5.12l] still checks both re-asks by the text.
- S457/S460/S1108: the emitted VM text and reach strings are the same route the [5.11] `--engine=vm` row reads (DFA side: CHECKS-6).
- [5.11] deny row (`--memfn=no-pres-set-lead`): 0 gates on SUBJECT, so lead "-" holds.
- manifest_s2_vm_forced.tsv: the removed spanarms.rxt:1365 row has the same options and pattern hex as the new gates.rxt:12 row: a re-key, nothing lost; 9 rows for 9 blocks.
- rxtsource: +1 file, +9 blocks, +745 lines; C3 pass +527 and skip +218 sum to 745, verifiable +527, pcre2-only +218. d3_floor: +2 compiles and +2 records in all four cells = the two patterns of gates.rxt no BASE .rxt held (`(?<=te)...`, `(?i:cat)[a-z]*7`); d3_census members did not move, only the provenance line.
- Lists: harness finds .rxt by walk; gate_growth.py runs from test-memfn-reach, which is in the Makefile's lists; the 5 rows are in cloud_mech_shards.tsv.
- Pool: longest answer subject 107 bytes, longest load subject 16389 bytes. Compiles charged: see kit count.

## End
CRITIC COMPLETE

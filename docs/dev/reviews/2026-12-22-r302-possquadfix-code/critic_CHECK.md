# CRITIC CHECK: possquadfix (r302)

## Findings

(Plants of mine: one-line edits of src/opt/possessify.c built in CHECK/mut by CHECK/mut.py, binaries in CHECK/bin/Mnn. None of these is a defect of the subject: the subject answers every witness right. The defect is that no standing check sees the plant.)

### CHECK-1 CONFIRMED (answer; check gap): nothing guards the P->marked reset on ps_or's wide exit
src/opt/possessify.c:1641 `d->g = P->marked = NULL;` -> `d->g = NULL;` (M07).
- Witness CHECK/wit/m07 (67,235 bytes): `(z)(?:a+(?:\Bac)?|x+(?:\B|<200 lookbehinds>|))(?:<4,000 lookbehinds>){0}b`, subject `zaacb`, --engine=vm. Subject: arms 0x0, match 0 5. M07: arms 0x2, NOMATCH. (Match is right by the subject and by hand: a, \B, ac, b; libpcre2 refuses the full pattern, error 135; without the {0} group, which matches nothing, it answers 0 5.)
- Why: the first join leaves on the wide exit after marking the short list's gates; the second join starts from the same 4,000-gate tail, trusts the marks and drops \B.
- Green on M07: section 1h (all four 4,097 cases do ONE join after the exit), k206.rxt, k210.rxt, possessify sections 9, 10, 12.
- Fix: a fifth posslimit_case with that shape wanting 0x0, and a sabotage row. Effort small. BASE and reviewed: no such code.

### CHECK-2 CONFIRMED (answer; check gap): gk_link's early return is untested at the last position (255)
src/opt/possessify.c:1111 `bs_next(lasts, 0) == 256` -> `>= 255` (M12). S5033 plants only the removal (cost).
- Witness CHECK/wit/m12_256: `(z)(?:b(?:[ac]|[ab]b|x{252 literal x}))+d`, a body of exactly 256 positions whose leftmost `b` is position 255; subject `zbabd`. libpcre2 and subject: 0 5 (strats 0x2). M12: strats 0x1 (possessive), NOMATCH. At 255 and 257 positions both agree.
- Green on M12: k206, k210, sections 9/10/12, the 895-pattern possessify pool.
- Fix: one k206.rxt block at 256 positions. Effort small.

### CHECK-3 CONFIRMED (answer; check gap): cls_polarity's new early return is guarded only on the opt-in engine axis
src/opt/possessify.c:1867 `if (j == n) return m;` -> `if (j >= n - 1) return m;` (M13; leaves one interval of C early).
- Witness `(z)[,a]+(?<=a),` on `za,`: libpcre2 0 3, subject 0 3 (arms 0x0); M13 arms 0x2, NOMATCH. Also `(z)[ab]+(?<=[b])a` on `zaba`: 0 4 against NOMATCH.
- Corpus sweep (6,631 distinct .rxt patterns, --engine=vm, emitted C): M13 moves 3, all in composition_d27.rxt (`\w{1,3}(?<=a)b`, `\w+(?<=a)`, `\w+(?<=a)b?`). Those three blocks: default engine 33/33 pass (they route to the DFA, which ignores the mark), --engine=vm 13 of 33 fail. So the harness in `make test` is green and only `make test-axes` can see it. Green too: 1h, k206, k210, possessify sections 9/10/12.
- Fix: k206.rxt block `(z)[,a]+(?<=a),` (the capture pins the VM). Effort small.

### CHECK-4 CONFIRMED (diagnostic; check gap): the wide-list exemption of the --emit-ir self-check is untested
src/opt/possessify.c:2215 `if (P->cx->want_ir && !ks->wide)` -> `if (P->cx->want_ir)` (M21).
- Witness CHECK/wit/m21, `(z)a+(?:<4,200 lookbehinds>){0}b` with --engine=vm --emit-ir: subject rc 0, M21 rc 1 "internal error: possessify: A1 continuation summary disagrees with its fold". A plain compile is the same on both.
- 1h never passes --emit-ir and section 11 holds no pattern past the limit. Fix: one --emit-ir compile of the 4,097 case in 1h. Effort small.

### CHECK-5 CONFIRMED (speed; check gap): the hash's quality is uncounted, so both maps can turn quadratic with 1h green
km_at (:257-262) and pg_intern (:1609) charge no step. The comment over 1h lists what is not counted and does not name these.
- M05, `h = key * ...` -> `h = 0` (km_at a linear list): `(z)a+(?:N gates){0}b` N=1,750/3,500/7,000: subject 69.9/119.4/217.6 M instructions, M05 90.0/199.6/538.5 M (excess 20/80/321 M: x4 per doubling), the steps equal (10,519/21,019/32,115).
- M04, the `iv[i].hi` hash line dropped: gates that differ only in `hi` (CHECK/wit/m04b_*), N=1,250/2,500/5,000: excess 28/112/449 M, x4 per doubling, steps equal.
- Both green in 1h (12/0), k206, k210, 9/10/12, the 294 possdiff patterns, the 6,631-pattern sweep (0 differ).
- Fix: `steps++` per probe in km_at and per link in pg_intern, or name both in "Not counted". Effort small.

### CHECK-6 CONFIRMED (speed; check gap): a removed step charge is silent, and then the row it serves is blind
The 1h cases have an upper cap and a floor of 1 step per node; only the 4,096-gate case has a real floor (32 x 4,096, held by the :2213 charge alone).
- Removed one at a time, all green in 1h: ps_fold (M17, :1717), ps_or's mark loop (M19, :1634), ps_or's join loop (M20, :1637), gk_link's read loop (M25, :1117), first_eval (M29, :818).
- With M25 the S5033 defect passes 1h, 12/0 (C25); with M19 the S5040 defect passes 1h, 12/0 (C19). With M20, S5040 is still red (C20, 3 fail). So these charges are held only by `make mech` (S5033 and S5040 would read undetected).
- Fix: a per-case floor near the measured figure (no-width 70, two lists 29). Effort small.

### CHECK-7 CONFIRMED (verdict lost; check gap): a gate added to a list need not be marked
src/opt/possessify.c:1648 `c->g->mark = P->mark;` removed (M30): a gate repeated behind the join is added again each time, so copies count against the 4,096 DIFFERENT gates.
- Witness CHECK/wit/m30d, `(z)a+(?:<3 different lookbehinds, 7,200 branches>){0}b`: subject arms 0x2 (possessive), M30 arms 0x0. No answer moves. No standing case repeats a gate past the limit. Fix: posslimit_case with 3 gates x 7,200 wanting 0x2.

### CHECK-8 CONFIRMED (verdict lost; check gap): a widened reference must not be kept
src/opt/possessify.c:926-928 (the `widen` exit) `q->sp--; goto up;` -> `goto done;` (M24): the value a reference takes while its own group is open is stored in its NodeRec and read later as its FIRST.
- Witness `(z)(ab*\2?)\2c`: subject arms 0x4 strats 0x3, M24 arms 0x0 strats 0x2; both match `zabbabbc` 0 8 (libpcre2: 0 8). Green in 1h, k206, k210, 9/10/12. Fix: a section 12 line. Effort small.

### CHECK-9 CONFIRMED (self-check; check gap): ps_gate's second compare
- M23, ps_gate :1675, the `s[2]` compare dropped: `(z)\d{1,2}(?:(?<!\w)|)\B` with --emit-ir is an internal error; the plain compile and its answers are unchanged. The two corpus patterns that show it are in composition_d27.rxt, which section 11 does not read. Fix: add composition_d27.rxt to section 11's list.

(Trees: the code of CHECK-1, 2, 3, 5 and 7 is new in the fix, absent from BASE and reviewed; the line of CHECK-4 is in reviewed, not in BASE. Whether the other lines existed before was not checked.)

## PROBED-AND-HELD
- H6. Plants of mine that a check in `make test` sees: M01 (text reading reads a kept position FIRST, A_CAT arm only): harness, composition_d27.rxt `(a*)(\b)\2\1` -i refuses to compile; M02 (text reading of a group dropped): harness, 24 fail over k206/k210/k93/possessify.rxt; M06 (marks trusted for any list): k206.rxt 4 fail; M08 (bound 4,097): 1h 2 fail; M09 (`len` never grows): 1h 3 fail; M11 (gk_link's `!any` return): section 9/12 2 fail, 1h 1 fail; M14 (pss_is_gate without ctx_valued): `(a*)\z` of revend/stage2_captures.rxt and 10 more corpus patterns stop with an internal error on the default route (sections 1-10 green); M15 (pss_is_gate without arm_a): 8 fail in sections 9/12; M16 (gate item kept flat): 10 fail, 1h 3; M22 (s->wide not handed on): 1h 1 fail; M26 (the empty-last return in ps_eval): section 12 1 fail; M27 (P->marked never set): 1h 3 fail.
- H7. Equivalent or near it: M18 (keep the sum of a node with no child): same value, more memory, 0 of 6,631 differ. M03 (pg_intern returns the first entry of an equal 64-bit key without the compare): harm needs a 64-bit hash collision; none built. M10 (no swap to the longer list): steps x1.9 on CHECK/wit/m10c_*, still linear in N, 1h green. M28 (load factor to 1): no difference seen.
- H8. scripts/m6read_check_sab_anchors.py in my git-initialised copy: rc 0, "sabotages checked: 1886 (1970 anchor sites), all anchors resolve", 117 runner plants apply.
- H9. The `possessify)` arm: pass and fail lines are the script's real last lines. A script that dies half-way (its own `exit 1` in has_possessive, or a timeout) prints no `checks failed:`, so f is empty and score_arm records it unmeasured, not green or red (read in the code, not planted). Zero checks run would read 0 fail and leave a DETECTED row undetected, which is loud. The script itself exits 0 on zero checks (no floor on its count).
- H5. S4972 2 fail / 45 pass and S4974 2 fail / 45 pass in run_possessify_tests.sh, both on their credited section 12 lines (subject 46/0). S1156 2 fail / 44 pass, as its header records (section 10 model check, plus `a{0,4}^`).
- H1. Section 1h on SUBJECT: 12 pass / 0 fail. Plants red by the assertion their header credits: S5033 1 fail (N zero-width items, 637,622 steps / 515 nodes), S5034 2 (gates in groups; two lists), S5035 7 (caseless references among them), S5039 2 (both 4097 stamps read 0x2), S5040 3, S4978 3. Harness: S5036 k206.rxt 4 fail (subject 67/0), S5037 k210.rxt 6 fail on the ENCLOSING LOOP block :135/:138, S5038 k210.rxt 6 fail (subject 119/0).
- H2. SAB_REACH_POP: all 11 rows that declare one meet it exactly (count == MIN); S1156 declares none.
- H3. Every one of the 12 rows is in tests/ci/cloud_mech_shards.tsv once (shards 2,6,9,10,11,12,14,15,16,17,19,20).
- H4. posslimit_case reads walkwork.c without checking the compile's rc, so a failed compile would read the PREVIOUS case's file; the four cases alternate 0x2/0x0 and the file before them stamps 0x0, so a stale read is red.

- NOT DONE: run_possdiff.sh on S1156 (its second suite; I ran only the possessify one). The whole run_possessify_tests.sh on my plants: they ran sections 9, 10 and 12 only (M14 sections 1-10, cut by its timeout in 11), 1h, k206 and k210; the pools cover the rest by comparing marks and stamps on 895 patterns, and the emitted C on the 6,631-pattern sweep for M01 and M03-M20 (M02 was not swept). The sweep of M22-M28 and M30 did not finish, so "undetected" for M23, M24 and M30 rests on 1h, k206, k210, sections 9/10/12, the 895 marks, and (those three) the 294 possdiff patterns. M21, M25 and M29 were not swept; they change only the listing or a counter. The whole make test and make test-axes were not run on any plant.

## End
CRITIC COMPLETE

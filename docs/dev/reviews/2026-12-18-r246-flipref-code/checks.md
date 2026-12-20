# CRITIC checks: flipref-code (r246)

## Findings

### CHECKS-1 (design/maintenance; CONFIRMED) -- S4610's plant exercises ONE failure mode; design direction (ii) "a table for the wrong state, wrong skips" is not what it makes
Plant (all three readers wrong together, `tr[cl]==(st+1)%n`) on `.*=.*`: -fno-scan-edge emits 0 `_stay` tables (subject 3), default emits 0 (subject 2). So (i) is a NO-TABLE defect and (ii) answers wrong ONLY as a consequence of no table / wrong exit set. No reader of the primitive ever builds a table for the wrong state. Effort small; blast: a stay_set-only regression (wrong table, tables still chosen) is not what this row proves.
Suggested extra plant (coordinator builds): SAB_BEFORE `        stay[b] = (uint8_t)dfa_edge_stays(d, idx, d->clsmap[b]);` AFTER `        stay[b] = (uint8_t)dfa_edge_stays(d, (idx + 1) % d->n, d->clsmap[b]);`. Expect: tables still emitted (presence fixture GREEN), skip loops wrong, answers red in eol_scan_avoidance.rxt and neighbours -- i.e. the harness arm alone detects it. If the harness is green here the (ii) direction is unbound.

### CHECKS-2 (speed; SUSPECTED) -- a count-only wrongness in pick_skip_states has no detector
The presence fixture (`rx_(forward|reverse)_stay[0-9]+[256]`, tests/codegen/run_codegen_tests.sh:102-107) only asks "any table". A plant on the count reader only: SAB_BEFORE `                if (dfa_edge_stays(d, i, cl)) stay += cls_size[cl];` AFTER `                if (d->st[i].tr[cl] == (i + 1) % d->n) stay += cls_size[cl];   /* SABOTAGE */`. Expect: a (worse) state is still picked, its stay table is sound, answers identical, a table is present -> codegen fixture green, harness green. Speed-only (D11: any eligible state's skip is sound), so unprovable by answers; only a pick-identity pin (which state `.*=.*` picks) would see it. The other two readers' single-reader wrongness is answer-visible: cand_from_escapes complement wrong excludes the advancing byte from the start scan (corpus red expected); stay_set-only see CHECKS-1.

### CHECKS-3 (maintenance/nit; CONFIRMED) -- the new .rxt row is largely redundant as a detector
On the plant, the harness fails 28 of 169 cases in eol_scan_avoidance.rxt (matches SAB_DOC_FIGURE), 25 of them in rows that pre-date the lane (lines 181-358: `.*=`, `x.*y`, `[^\n]*=`, `a.*|b`...). The three new `m` rows (366-368) are red too, the `n "noeq\n"` row passes on the plant (control only). Harmless; the row's header "(ii)... added with this row" overstates its necessity. No action required.

### CHECKS-4 (doc; CONFIRMED, minor) -- d3_floor.tsv repin dropped the U3-flip annotations
tests/memfn/d3_floor.tsv byte/c-default and utf8/c-default provenance cells lost "([CHECKERS] U3 flip: 101 -> 89, records 577 -> 550 ... r232 F6)" and "145 -> 132, records 731 -> 677": the pinregen tool rewrote the cell, so the history of why the floor moved is gone from the file. Numbers themselves are right (see PROBED).

## PROBED-AND-HELD
- S4610 (i): fixture `gen skip '.*=.*' -fno-scan-edge` (run_codegen_tests.sh:102) command run on subject vs plant: subject rc 0, 3 stay tables + forward skip loop; plant rc 0, 0 tables, 0 loops -> the `bad "...emitted NO skip table"` arm fires. Compare class: SILENT-MOVE (rc 0, bytes differ), detector red. 2 compiles + 2 default.
- S4610 (ii): kit/run + kit/oracle on the four new rows: subject == oracle (2 5; 0 3; 6 9; nomatch), plant gives nomatch on the three m rows (SILENT-MOVE answer), the `n` row SAME. Full harness on eol_scan_avoidance.rxt: subject 169/0, plant 141 pass / 28 fail.
- SAB_REACH: prints REACH-STAY-TABLE-PRESENT on the unplanted compiler (stay table count 3), plant has 0 tables so it does not print: matches the REACH contract. SAB_SUITES "codegen harness" is the vocabulary S72 uses; SAB_HARNESS_TARGET path is tree-relative like 30 other rows; SAB_COUNT 1, anchor occurs once; no SAB-id collision.
- S459: new SAB_BEFORE occurs exactly once; plant (kit plant:S459) on `(x?)([a-z]+)+Z.@#\1` is LOUD (rc 1, "memfn kit refused a site: ... not its presence links' layout"), which is exactly the header's described failure; REACH pattern still prints on subject. Old rest loop (b outer, i inner) vs new mark pass: ascending-unique equivalent for single-bit member terms (mf_term_byte takes first bit; members are one byte; empty sets guarded by >= 0).
- Removed src lines (20 distinct, >12 chars) grepped across tests/mech, memfn/tests, tests/codegen: only hit is S459's own re-anchored text. SAB_BEFORE anchors of S01 S78 S614 S72 S1101 S1102 S3048 S3412 S459 S4610 each occur exactly once at SUBJECT emit_dfa.c; none of S01/S78/S614/S72 (2a) or S1101/S1102/S3048/S3412 (2b) quotes a moved line, and their plants edit code that still sits where they reach (not re-run: pure anchor/reach reasoning, not plants).
- Re-pins: rxtsource CENSUS_BLOCKS +1, CENSUS_LINES +4, RUNSH_BLOCKS +1, RUNSH_LINES +4, C3_PASS +4, C3_VERIFIABLE +4 = one `pattern` block with 4 case lines (3 m + 1 n); d3_floor compiles +1 in all four cells, floors/records unchanged; manifest_s2_vm_forced +1 row `eol_scan_avoidance.rxt:365` hex 2e2a3d2e2a = `.*=.*` and line 365 is that pattern line. All consistent. Expectations oracle-verified with kit/oracle (4 of 4).
- Minimum witness: `.*=.*` on "a=b" (3 bytes).

## End
CRITIC COMPLETE

# r69zero: R-69's SECOND timing population, the w = d = 0 class (main's R-11 to R-14)

Lane r69zero (opus), branch `lane/memfn-r69zero`, worktree `worktrees/r69zero`, cut at c587adfb4, on the Mac. Nothing of R-69's
text was built by this lane (it is frozen at 2e68a0b40), nothing was timed, and no time, instruction count or jump count of R-69's
text was read. Disclosures:
- One Mac smoke of the new driver printed a figure of O's text on one smoke pattern that is in neither list.
- The branch-miss figures of main's pieces proof (three rows, arms O and N) were read as main quoted them in R-13 and R-14. They
  are counts of wrong guesses, not times.
- Main saw cycles for two rows in the first proof run (main's own disclosure, R-13). They are in no file of this lane, and the
  proof and the build job now drop every cycle field.

## STATE AT HANDOFF

- STATE: delivered. Rulings: `docs/dev/lanes/r69d_rulings.md`; the last one applied is R-15.
- Branch `lane/memfn-r69zero` at 378c2fff5 (pushed). Every pin below was checked with `git show HEAD:path`.
- **Jobs** (in `docs/dev/lanes/r69zero_evidence/`, written by `mkjobsz.py 4cf7165ee`):

  | job | what | --ready | declarations |
  |---|---|---|---|
  | `106-kit-r69zbuild.job` | NOT TIMED. Steps: inputs; 4 borrowed builds (O, O2, O's trace build, N) and the driver; bundle; census; 3 arms x 4 placements; the pieces listing (R-14); manifest | 0, no load check | J=12, cap 3600, est 600, `expect parts=7` |
  | `113-kit-r69ztime-gcc.job` | THE TIMING: verify the build, then measure only (ptime on core 6), then verdict69z | the box only: load under 1 and `loadshame --present` clean, else 75 | not-before 2027-01-02T01:45, idle-ok, cap 3600, est 354, `expect verdict=1 lines=^VERDICT ` |

  There is no job key in either `--ready`.
- **Queue them as:**
  - `git -C /home/pcrec/projects/pcrec fetch origin lane/memfn-r69zero`
  - `scripts/boxqueue add --name 106-kit-r69zbuild FILE`
  - `scripts/boxqueue add --name 113-kit-r69ztime-gcc FILE`
- **Paths (Linux):**
  - B=`/var/tmp/pcrec-pcrec/scratch/r69ztime/build-2e68a0b40`, holding the manifest `artifacts.sha256`, `build.done`,
    `pieces.tsv` and `pieces_learnt.txt`;
  - RUN=`/var/tmp/pcrec-pcrec/scratch/r69ztime/run-2e68a0b40`, holding `times.out` and `verdict.txt`.
- **Pins:**
  - ZSHA 4cf7165eecd0de4561d5a77d5bd33b94e04b88da: the rule, the list and the tools;
  - N_SHA 2e68a0b40c663c46a77ba02384b51b9dadfe6788 and O_SHA c51bc6c0a27ca7f7475dbbbbcab5635d9067b8d2: the first population's;
  - U2T_SHA 6ca3c31b9592bc85ed631db3aa9f740842a88394;
  - RULE_H 245aafdf31985faeb4ff7fef73762cf4f1aee2cb49c0d8a8d4031c53b6ff9958;
  - LIST_H cff0430e3d416857349dbfc558aa10432d5c75fb375e1cb47c0087ad52b3e3a3;
  - NROW 133; PTIME_BLOB da34d0b9bb36d1a182e53fd791a1dfb49930a327; NOT_BEFORE 2027-01-02T01:45.
  - The job files' sha256 at HEAD: 106 78ec2714..., 113 7400a3c6....
- **R-15:**
  - verdict69z.py prints O2/O beside N/O on mark 1's line (Z4 of its header). It is a print only; the selftest is still 13 of 13
    plus 7 of 7.
  - The print went in at 4cf7165ee, BEFORE the jobs. The rule names the reader by path, so the rule file's sha did not move
    (245aafdf...). The rule calls the reader "Z1 to Z3"; Z4 is a print and does not disagree with the page.
  - The only readers of the reader's bytes are the two jobs, through ZSHA; they were generated after it.
- **What each job prints when good:**
  - 106: seven `r69 ... COMPLETE` lines, the last `r69 manifest COMPLETE files F objects 1596 rows 133 artifacts.sha256 H`.
  - 113: `r69z verify COMPLETE ...`, `r69 time COMPLETE lines L`, then `verdict.txt`. That file holds the manifest line, the
    census findings, and the rows named "may be partly learnt" (R-14). Its last line is `VERDICT c=HOLDS|FAILS|VOID`.
- **Validation on the Mac** (compile only; no time read; stand-in binaries because borrowtree refuses on the Mac, as for r69job):
  - The committed steps ran on all 133 rows: bundle 133 rows, 0 refused, 535 made texts; census 0 findings; 1,596 objects;
    pieces 798 lines; manifest 2,949 files. Logs: `mac133/`.
  - On the Mac every row is named `no-figure` (no counters), as expected. On Linux the figures are real.
  - 113's `checks` and `verify`, taken from a copy of the committed job (`mac133/copy-*.diff`), passed. One byte appended to one
    `.so` gave `VERIFY FAILED: so/z0000.N.0.so: FAILED`, and restoring it gave `verify rc 0`.
  - `r67time_ptime.py --check`: 133 patterns, 0 missing.
  - The verdict step, fed MADE-UP constant figures (no time measured), read 120 c patterns and 1,084 cells and ended
    `VERDICT c=HOLDS`, with the O2/O print and the mark-2 line present.
  - No dry run was made in this worktree (the brief).
- **Lints:** `make -s test-plan-lint` is green before every commit.
OWED: none by this lane. Main runs 106 and 113 on Linux, and the Linux gcc 15.2 x86 listing of item 4 is main's to read if wanted (command in §5).

## What was done, step by step

### 1. The draw (R-11 item 2)

- `r69zero_evidence/fresh69z.py` (sha256 4df0a29e...) is a small DERIVED script. It imports the frozen `fresh69.py`, checks its
  sha256 fefa0eab... and exits 4 on any other. Its docstring lists the diff, DIFF 1 to 8:
  1. one-position shapes, of kind `one` (the window test is `(1)`) and kind `test` (a real test: `\b`, `$`, look-arounds);
  2. seed 6911 and the order key `R-69 draw Z 2027 R-11`;
  3. only rows that read d = w = 0 are kept;
  4. a 12th column `wt` (one or test);
  5. a half-and-half cap on `wt` in pick();
  6. the exclusions are fresh69.py's plus the first draw, matched by pattern, loop text and stop set (REFS r69job=c587adfb4);
  7. the output is `fresh69z.tsv`, ids z0000 and on;
  8. a Mac `smoke` mode.
- Main ran it on Linux with O's pcrec from job 104: 133 rows, `fresh69z.tsv` sha256 cff0430e..., CHECKZ PASS (`draw.out`,
  `check.out`). The check ran fresh69's whole check, then:
  - re-read each row's class;
  - planted the first draw's g0000 and caught it three ways.
- Strata:
  - c1 to c4: 30 each, 15 `one` and 15 `test` in each;
  - five: 10;
  - table: 3 of a quota of 60, all `test`. A table walk's loop text does not hold the table, so few of its loop texts are new.
    Table is a null and is never judged.
- The other splits:
  - args: 67 default, 66 `--no-captures`;
  - frequency: rare 47, mid 49, common 37;
  - the former bit-test class: 24;
  - all 133 rows are made; none comes from the corpus.

### 2. The texts (R-11 item 3, R-12 R2, R-13, R-14)

- `texts69z.py`: the natural texts are texts69.py's byte for byte (the first population's).
- `short` is 65,536 different pieces of 8 to 40 bytes in one shuffled order, with the order recorded in `short.order`.
  - The pieces are cut from each natural text's source file: from the natural text's first byte on, wrapping once, with no repeat.
  - The file is 1,652,830 bytes: over a 1 MB L2, read in order, the same for every arm.
  - The check `--check` tests that every piece is unique, the total length, that the order file re-derives the file, and that the
    natural hashes are unchanged. Output: `texts69z_check_out.txt`, PASS.
- The driver `r69z_drv.c` is u2time's plus one change (`u2time_drv_vs_r69z_drv.diff`):
  - `short` is a file of length-prefixed pieces, and the driver makes one call per piece, over the whole file;
  - its warm-up is ONE pass, and each counted repetition is k >= 1 whole passes (R-14).
- The pieces proof `pieces_proof.sh` was run by main.
  - 4,096 pieces were half learnt.
  - The R-13 search ended NONE, held up only by z0000 (`(?s)[\x00-`]|\n`: the text with the fewest branches a call is learnt
    the longest).
  - Main then ruled K = 65,536 with no floor (R-14).
  - Job 106 now LISTS the misses a call at 32,768 and at 65,536 for every row and arm (`pieces.tsv`, misses only). It names a row
    more than 5 % apart "may be partly learnt" beside the verdict (`pieces_learnt.txt`).
- **Do the first population's (111's) "short" cells decide anything under its frozen rule?** Their CYCLES decide nothing: no mark
  reads `short`. The cells still decide through two clauses:
  - "Different matches between arms fail it, whatever the times": verdict69.py hashes every text, short included, and gives
    `FAILS both`.
  - The VOID checks: a placement or round missing, a counter shared, the patterns not the listed ones.
  111 was not changed.

### 3. The rule

- `docs/dev/lanes/r69ztime_rule.md`, sha256 245aafdf..., committed at 77456e6af, before any cycle.
- It is generated by `rule69z_gen.py` from the frozen first rule plus `counts.txt` and `proof.txt`. The diff list is Z1 to Z13
  (`r69time_rule_vs_r69ztime_rule.diff`). As main ruled in R-12:
  - short is judged in mark 1, and in mark 3 with its own 2 % line;
  - mark 2 is printed, not judged, and the landing says "no gain on find-first sites" if the class is level;
  - the object check and listings are not rerun;
  - R-69 lands only when this verdict and 111's both hold.
- The reader `verdict69z.py` is verdict69.py plus the Z1 to Z3 changes in its header (`verdict69_vs_verdict69z.diff`). Selftest
  13 of 13 plus 7 of 7. One case FAILS on short's own line where pooling would have held it.

### 4. The jobs: see STATE AT HANDOFF.

### 5. R-11 item 4: what the w = d = 0 loop costs a byte, in each arm (DIRECTIONAL)

- The row is c0025 `[a-z]`: w = d = 0, `wt` one.
  - Main's Linux `stoppath_606-O2` reads it MERGED in all six functions (rx__one_local, rx_next, rx_next_n, rx_search,
    rx_search_in, main), and so does the Mac reading.
  - The bound after a stop is no separate branch here. gcc folds it, as R-11 item 4 says.
- The listings are in `r69zero_evidence/loop_c0025/`. The hot path is `rx_search`'s byte loop over non-stop bytes:

  | build | arm | instructions a byte | taken branches a byte | per stop / per call |
  |---|---|---|---|---|
  | gcc-16 16.2 -O2 arm64 (Mac) | O | 8: `ldrb [x0,x2]; sub; and; cmp; bhi` (taken) `add; cmp; beq` (not taken, falls into the head) | 1 | — |
  | gcc-16 16.2 -O2 arm64 (Mac) | N | 8: `ldrb [x2]; sub; and; cmp; bhi` (taken) `add; cmp; beq` | 1 | +1 `sub x2,x2,x0` a stop (pointer back to index); +2 `add` a call (p and end) |
  | clang -O2 x86-64 reading gcc's text (`-U__clang__`), NOT gcc 15.2 | O | 7: `movzbl; addb; cmpb; ja` (not taken) `incq; cmpq; jne` (taken) | 1 | — |
  | same | N | 9: `movzbl; addb; cmpb; ja; leaq; incq; incq; cmpq; jb` (taken) | 1 | +`cmpq; cmovbq; jae` a stop |

- The answer: on arm64 gcc, N's loop costs O's exactly, 8 instructions and 1 taken branch a byte. It pays one instruction a stop
  and two a call.
- On x86 the only reading here is clang's of gcc's text. It keeps both the pointer and the index live and costs 2 more
  instructions a byte, with the same one taken branch.
- gcc 15.2's own x86 listing decides and was not read by this lane. To read it on Linux:
  `$B/bO/pcrec -p rx --features all -o $T/O.c --pattern '[a-z]'`, the same with `$B/bN/pcrec` into `$T/N.c`, then
  `gcc -O2 -S` on each and `sed -n '/^rx_search:/,/\.size/p'` on the two `.s` files.
  `$B` is job 104's build dir (`/var/tmp/pcrec-pcrec/scratch/r69time/build-2e68a0b40`) and `$T` any scratch dir.
- The per-call cost matters most for `one` rows, where every stop is a match and a call.

### 6. R-11 item 6: the stop-path reader's x86 gap

- `r69zero_evidence/stoppath.py` is a mended COPY of `r69build_evidence/stoppath.py`; the original is untouched (it is 105's
  frozen input, and 111 never reads it). The diff is `stoppath_mend.diff`:
  - the x86 byte table counts `cmpb`/`testb $imm, (mem)` as the byte load;
  - a loop's signature starts at the load line. A plain load reduces to nothing, so every earlier signature is unchanged.
- Selftest 7 of 7 (`stoppath_selftest.txt`): the new `x86mem` kept and merged plants, and a CONTROL that the unmended table reads
  the kept plant UNREAD.
- On the Mac, the first draw's c1 and c2 rows (clang x86 reading gcc's text):
  - c1 goes from 0 to 27 of 30 read; the 3 left are `rx_next`, one copy each;
  - c2 is 30 of 30 KEPT both ways.
  - Files: `stoppath_draw_c12_clangx86_{un,}mended.txt`.
- Main's Linux run of the mended reader on 105's draw listing: KEPT 93, UNREAD 27 (was 65 and 55), MERGED 0 (R-14).
- It does not affect 111: it is a listing, no job reads the copy, and 111's verdict reads times only.

## Standing questions (docs/design/CLAUDE.md)

- **Measurement regime:** the timing is the rule's (gcc 15.2 -O2 on Linux). This lane ran compile-only Mac steps and listings,
  all DIRECTIONAL.
- **Independent control:**
  - the class comes from O's emitted text at draw time, not from a build timed;
  - the pieces count was proven by counters on Linux;
  - the reader mend has an unmended control.
- **What moves when data is regenerated:**
  - the draw moves with fresh69z.py's seed and shapes and the exclusion sources;
  - short moves only with texts69z.py's seed and K.

## Patterns for the suite

None. No pattern's answer was argued or differed between engines or arms.

# r70why: why R-70's rotated walk loses 32 gcc cells, and why it loses on clang's short subjects (reading lane, R-0)

Lane r70why (opus), branch `lane/memfn-r70why`. Rulings: `r70why_rulings.md`. Evidence: `r70why_evidence/` (cause.md is the
full reading; cells.py, cnt.py + cntdrv.c, fit.py, model.py, facts.py are the tools; data/ their outputs; linux_cmd.sh is the
compile-only command for main's box; tcheck.py + mktexts.py the one-change timing harness).

## Findings so far (MEASURED = the night's times; COUNTED = the walk's own counts, cnt.py; READ = machine code)

1. **The walk's own figures (question 3)**, gcc, night `none` (one entry, 4,096 bytes walked): N walks at 1.01 cycles a byte on
   every row; B at 1.0 (25 rows), 2.0 (210), 2.5 (45), 3.0 (187) or 4.0 (73). clang: B and N both 1.0 on all 540 rows.
   Walk share (COUNTED): 0.98-0.99 of the bytes on the natural texts and short subjects, 0.67 on dense/shdense; entries a byte
   0.010-0.018 on the natural texts, 0.054 on shfox/shmix, 0.25-0.29 on dense/shdense, where a walk is 1 to 4 bytes.
2. **gcc losses (question 1), so far MEASURED + COUNTED**: N saves (B_none - 1) cycles for each walked byte and pays on each entry.
   It loses only where walks are short: the dense texts of rows whose B walks at 2-3 cycles a byte, and any entry-heavy text of
   the 25 rows where B already walks at 1 cycle a byte. M84afe98c2a/M9d928b2e52 dense is `X x X x ..`: 2,048 one-byte walks.
   For each 2-byte period B spends 10.02 cycles and N 11.02: N saves 1.99 on the byte and pays +2.99 on the entry. The
   machine-code cause and the one-change check are OWED on main's x86 asm (linux_cmd.sh).
3. **clang (question 2), MEASURED + COUNTED**: B already walks at 1 cycle a byte, so N saves nothing. On shfox/shmix the residual
   is +2.6 to +2.9 cycles a CALL (median). On dense (as many entries, one call) it is -0.11 an entry. So the cost comes per call.
   The code reading is OWED.
4. **Compile-time facts (question 4)**, confusion over 556 rows (21 rows with a gcc LOSS cell), `data/facts.txt`:
   - lookbehind: TP 10, FN 11, FP 46, TN 489.
   - landmark set >= 4: TP 5, FP 51.
   - pattern max width <= 2: TP 4, FP 18.
   - -i: TP 15, FP 473.
   None of them separates. The separator is B's gcc walk cost together with the TEXT's walk length.

## STATE AT HANDOFF
STATE: in progress (waiting on main's compile-only run of linux_cmd.sh at 271acb399).
OWED: the x86 reading (cause.md section 2), the predictions (section 3), the one-change hand timing (tcheck.py variants).
Last ruling applied: R-0.

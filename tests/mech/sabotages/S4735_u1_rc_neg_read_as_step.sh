# S4735 (R-54 U1, lane spansu1, 2026-12-20; docs/design/memfn/spans_design.md rev 4.1, U1 PLANTS) -- a kit -1 read as a step
#
# rc -1 from mf_ask is an INTERNAL ERROR in pcrec (pcrec_ctx_fail), never a step. Two halves: the kit answers -1 for
# every site in slot STAY's scope (file 1), and pcrec reads it as not accepted (file 2): every stay table vanishes
# silently. (File 1 alone fails every compile with a stay-eligible state: loud.)
# NET: tests/codegen/run_codegen_tests.sh's R-54 U1 block (N2, `a[\x40-\xff]*\n`, `.*=.*` lose their tables).
SAB_ID="S4735-u1-rc-neg-read-as-step"
SAB_FILE="memfn/src/compose.c"
SAB_SUITES="codegen"
SAB_DESC='the kit answers -1 for a slot-STAY site and pcrec reads the -1 as a step: every stay table vanishes'
SAB_DOC_FIGURE='HAND-MEASURED by lane spansu1 2026-12-20 (Mac, gcc-16): the stay tables vanish on every witness; codegen R-54 U1 block red. The matrix'"'"'s own figure: read it from a run (bash tests/mech/run_sabotage_matrix.sh S4735).'
SAB_REACH='"$PCREC" -p rx -o - --pattern "a[^\n]*b[^\n]*c[^\n]*d[^\n]*e[^\n]*f" | grep -qF "rx_forward_stay4[256]" && echo REACH-U1-N2-STAY4'
SAB_REACH_EXPECT='REACH-U1-N2-STAY4'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='        if (fd_admit(art, s, def, FD_ADMIT_QUIET, &arow) == FA_STEP) {'
SAB_AFTER='        if (fd_admit(art, s, def, FD_ADMIT_QUIET, &arow) != FA_NONE) return -1;   /* SABOTAGE S4735 */
        if (fd_admit(art, s, def, FD_ADMIT_QUIET, &arow) == FA_STEP) {'
SAB_FILE2="src/gen/emit_dfa.c"
SAB_COUNT2=1
SAB_BEFORE2='        if (rc) {
            pcrec_ctx_fail(f->cx, 0, "internal error: the memfn kit refuses the stay "'
SAB_AFTER2='        if (rc) cls.exists = 0;   /* SABOTAGE S4735: -1 read as a step */
        if (0) {
            pcrec_ctx_fail(f->cx, 0, "internal error: the memfn kit refuses the stay "'

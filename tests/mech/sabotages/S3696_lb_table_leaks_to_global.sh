# S3696 — [VLOOKBEHIND] stage 2's sabotage SV4 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: (a|bc)(?<=\1)\1$ gains RX_END_WINDOW "5"; (a|bc)\1$ stays "none" (no deferred lookbehind, no table: the plant cannot reach it)
# Detector: gate 8's facts cells (run_lookaround_diff.sh §8(b))
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
SAB_ID="S3696-lb-table-leaks-to-global"
SAB_FILE="src/opt/mrl.c"
SAB_FILE2="src/opt/mrl.c"
SAB_SUITES="lookaround"
SAB_DESC='scoping leak: the group table, once read, leaks into the GLOBAL width walk (a file-static), so the global pcrec_cwmax reads a backreference'\''s row: (a|bc)(?<=\1)\1$ gains RX_END_WINDOW "5" (honest: "none")'
SAB_REACH='"$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx -o "$REACH_TMP/o.c" --pattern '\''(a|bc)(?<=\1)\1$'\'' 2>&1 | head -1 || true; grep -o "RX_END_WINDOW [^ ]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='RX_END_WINDOW "none"'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV4): (a|bc)(?<=\1)\1$ gains RX_END_WINDOW "5"; (a|bc)\1$ stays "none" (no deferred lookbehind, no table: the plant cannot reach it). Detector: gate 8'\''s facts cells (run_lookaround_diff.sh §8(b)). HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): RX_END_WINDOW "5" (clean: "none"). Canonical figure owed from run_sabotage_matrix.sh S3696.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='static long long wm_row(const WMode *m, int g)
{
    const PcrecGroupTab *t = m->tab;'
SAB_AFTER='static const PcrecGroupTab *s3696_leak;   /* SABOTAGE S3696 */
static long long wm_row(const WMode *m, int g)
{
    const PcrecGroupTab *t = m->tab;
    s3696_leak = t;'
SAB_COUNT2=1
SAB_BEFORE2='            return wm_add(m, acc, m->tab ? wm_bref(m, a) : row_cwmax(a, m->any));'
SAB_AFTER2='            if (!m->tab && s3696_leak) { WMode l = *m; l.tab = s3696_leak; return wm_add(m, acc, wm_bref(&l, a)); }   /* SABOTAGE S3696 */
            return wm_add(m, acc, m->tab ? wm_bref(m, a) : row_cwmax(a, m->any));'

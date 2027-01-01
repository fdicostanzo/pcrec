# S6037 (lane onewab, 2026-12-31; docs/design/dfa_engine/one_writer_design.md section 8, unit A) -- THE STAY TEST FORGETS THE LIST.
# `pcrec_dfa_stays_same` (src/core/internal.h) answers for a step that comes back to its state whatever it writes, so a loop
# of the walk that finds moving groups (`loop_of`, src/opt/mark_regs.c) also takes the bytes whose step writes another list, and
# runs one list for them all. Meant for `(?:(a)|b)*c`: the state stays on `a`, which writes the group, and on `b`, which does not.
SAB_ID="S6037-stay-ignores-what-the-step-writes"
SAB_FILE="src/core/internal.h"
SAB_SUITES="moving"
SAB_DESC='the question "does this state stay on this byte, by this list" is answered without the list'
SAB_DOC_FIGURE="docs/dev/lanes/onewab_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6037"
SAB_REACH='"$PCREC" --engine=dfa --features all -p rx -o - --pattern "(?:(a)|b)*c" | grep -F "while (at < match_end && subject[at] == 98) at++;" >/dev/null && echo REACH-LOOP-OF-ONE-LIST'
SAB_REACH_EXPECT="REACH-LOOP-OF-ONE-LIST"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    return pcrec_dfa_stays(d, s, cell) && pcrec_dfa_step_op(&d->st[s], cell) == list;'
SAB_AFTER='    (void)list;
    return pcrec_dfa_stays(d, s, cell);   /* SABOTAGE S6037 */'

# S5158 -- K99 (lane oldcrash, 2026-12-23): the built-status probe reads a raise for
# want of memory as the row's answer again, so --list-syntax prints `defect` or
# `unbuilt` in a listing that looks whole. Witness: alloc_check.c W10's
# pcrec_syntax_tsv and pcrec_syntax_families rows.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5158
SAB_ID="S5158-built-status-reads-nomem-as-answer"
SAB_FILE="src/dump/syntax_dump.c"
SAB_SUITES="resource"
SAB_DESC='the built-status probe out of memory answers defect/unbuilt, so a syntax listing is wrong and looks whole'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5158."
SAB_REACH='"$TREE/build/pcrec" --list-syntax | cut -f16 | sort -u'
SAB_REACH_EXPECT='built'
SAB_COUNT=1
SAB_BEFORE='        case PCREC_CAUSE_NOMEM:    return PCREC_BUILT_NOMEM;'
SAB_AFTER='        case PCREC_CAUSE_NOMEM:    break;   /* SABOTAGE S5158: out of memory is read as an answer */'

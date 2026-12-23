# S5191 -- K99 (review r312 F3, lane oldcrashfix, 2026-12-23): one of three places
# that carry a part's allocation failure to the listing. Witness:
# tests/core/alloc_check.c W10 row `pcrec_find_list_view decoded, included`.
# Read the current figure from a run:
#   bash tests/mech/run_sabotage_matrix.sh S5191
SAB_ID="S5191-included-bundle-name-failure-dropped"
SAB_FILE="src/parse/ks_analysis.c"
SAB_SUITES="resource"
SAB_DESC='the decoded view'\''s include row does not take its own buffer'\''s allocation failure, so the listing ships without the name as if whole'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5191."
SAB_REACH='printf "analysis incd\n    include <default>\n    freq\n        question q\n        reader byte-rate\n        analyzer authored\n        encoding bytes\n        serves byte-rate when utf8 via unigram\n        row 20 703\n        provenance\n            source authored\n            retrieved 2026-10-17\n" > "$REACH_TMP/incd.rxt"; "$TREE/build/pcrec" --list-analysis incd --view=decoded -I "$REACH_TMP" | grep -c "bundle.include"'
SAB_REACH_EXPECT='1'
SAB_COUNT=1
SAB_BEFORE='        pcrec_sb_carry_oom(&sb, &v);
        dec_row(&sb, "bundle", "include", v.p);'
SAB_AFTER='        /* SABOTAGE S5191 */
        dec_row(&sb, "bundle", "include", v.p);'

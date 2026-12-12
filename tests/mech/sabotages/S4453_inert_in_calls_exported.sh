# S4453 -- [CHECKERS] U3 step 3d-C (lane u3bc, 2026-12-09; docs/design/checkers/checkers.md
# step 3d-C S-NEW-1; docs/spec/match_api.md §1).
#
# Plant: a forward `_in` entry's INERT arm calls its un-suffixed sibling by the
# EXPORTED name `<prefix>_<entry>` rather than through the one accessor (the
# static twin `<prefix>__<entry>`), the pre-3d-C text: a -fPIC object reaches
# its own entry through the PLT again.
# Detector: tests/codegen/run_residual_twins.sh (a PLT32 relocation against an
# exported symbol that has a static twin; HAND-MEASURED 4 fail / 5 pass on a
# planted scratch copy, 2026-12-09). tests/codegen/card_plt_self.sh, opt-in,
# reads the same plant on its byte/utf8 witnesses.
SAB_ID="S4453-inert-in-calls-exported"
SAB_FILE="src/gen/emit_comb.c"
SAB_SUITES="twins"
SAB_DESC='a forward _in entry'"'"'s inert arm calls its un-suffixed sibling by the exported name, not its static twin'
SAB_DOC_FIGURE='HAND-MEASURED by lane u3bc 2026-12-09 (plant applied to a scratch copy, run_residual_twins.sh): twins 4fail/5pass. Owed: the matrix figure (300-main-u3bc-mech). Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S4453.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            "    return ");
        pcrec_entry_call_name(cx, c, s->entry);'
SAB_AFTER='            "    return ");
        pcrec_sb_printf(c, "%s_%s", cx->opt->prefix, pcrec_entry_name(s->entry));   /* SABOTAGE S4453 */'

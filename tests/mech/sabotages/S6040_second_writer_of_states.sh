# tests/core/label_printers_check.py: what prints a label is entered by file and function.
SAB_ID="S6040-second-writer-of-states"
SAB_FILE="src/gen/emit_finish.c"
SAB_SUITES="core"
SAB_DESC=$'a second function under src/gen prints states of its own, under another name'
SAB_DOC_FIGURE="docs/dev/lanes/onewab_report.md. Exact re-run: bash tests/mech/run_sabotage_matrix.sh S6040"
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE=$'/* Writes reading `v`: the value of each edge, then the return. */\n'
SAB_AFTER=$'/* SABOTAGE S6040 */\nstatic __attribute__((unused)) void write_state(const Fin *w, int q)\n{\n    pcrec_sb_printf(w->b, "q%d:\\n", q);\n}\n\n/* Writes reading `v`: the value of each edge, then the return. */\n'

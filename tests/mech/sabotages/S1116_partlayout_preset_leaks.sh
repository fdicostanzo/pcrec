#!/usr/bin/env bash
# S1116 ([ENTRY-TABLE] E1, lane e1; compound_entries.md §3.2.4, §3.6 "preset
# resolution") -- A DAGGER CELL LEAKS. Every part-layout preset cell is `†`
# (docs/spec/tuning.md §5.4), so every `--tune` position resolves to T0 and
# no artifact carries `_PART_LAYOUT` unless a caller set a control. Planted,
# `+2` presets residual `inline` in src/core/tune.c while the spec still says
# `†`. Seen by the evaluator's `--tune=max-speed` rows (expected read from
# the SPEC's §5.4, never from tune.c) and the `preset-empty` fixture.
SAB_ID="S1116-partlayout-preset-leaks"
SAB_FILE="src/core/tune.c"
SAB_SUITES="partlayout"
SAB_DESC='the max-speed row of TUNE_TABLE presets residual inline though tuning.md §5.4 keeps the cell a dagger, so --tune=max-speed lays parts out with no control set'
SAB_DOC_FIGURE="MEASURED by lane e1fix 2026-10-18 (one mech row, solo, Linux dev box, at c572e9570): partlayout:10fail/38pass, DETECTED, against a clean 0fail/48pass. Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S1116."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_REACH='"$PCREC" --features all --tune=max-speed --emit-facts --pattern "(a)b" | tr "\t" " "'
SAB_REACH_EXPECT='byte unset unset unset unset unset unset K,T0'
SAB_BEFORE='.token = "max-speed", .size_term_bar = 0,
      .size_term_threshold = 0, .vm_inline_chain_max = 8192, .deny = { 0, { 0 } },
      .part_residual = 0,'
SAB_AFTER='.token = "max-speed", .size_term_bar = 0,
      .size_term_threshold = 0, .vm_inline_chain_max = 8192, .deny = { 0, { 0 } },
      .part_residual = PCREC_PART_INLINE, /* SABOTAGE S1116 */'

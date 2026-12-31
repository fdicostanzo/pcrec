#!/usr/bin/env bash
# S4899 (lane altboundfix2, 2026-12-22, review r287) -- a width that met no two equal keys stays in the sweeps.
#
# WHAT IT BREAKS. F7b: long branches that can never fold are read again in every sweep a cascade beside them asks for, and spend the bound.
#
# WHERE IT IS SEEN. tests/resource/run_resource_tests.sh section 1g (nokey).
SAB_ID="S4899-altnf-width-never-leaves"
SAB_FILE="src/opt/altnf.c"
SAB_SUITES="resource"
SAB_GROUPS="resource:altnf"
SAB_DESC='a width that met no two equal keys stays in the sweeps'
SAB_DOC_FIGURE="Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S4899."
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='            m.met = false;'
SAB_AFTER='            m.met = true;   /* SABOTAGE S4899 */'

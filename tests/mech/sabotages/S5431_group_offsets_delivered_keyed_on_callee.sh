# S5431 — [ENG-TDFA] U4b (fixcap_design.md section 12): [ENG-TDFA]
# group_offsets: the delivered set is keyed on the CALLEE's own hidden groups
# (`from`) instead of the site's destination slots (`to`)
#
# No route moves (some group is still delivered, so live_capture stays set and
# the artifact stays a VM one), so only the listing shows it. THE DETECTOR is
# `run_facts_checks.sh` [facts-groups] (d), the composition listings (written
# by hand from design 2.3).
SAB_ID="S5431-group-offsets-delivered-keyed-on-callee"
SAB_FILE="src/facts/groups.c"
SAB_SUITES="facts"
SAB_DESC="[ENG-TDFA] group_offsets: the delivered set is keyed on the callee's groups instead of the site's destination slots, so the listing names the wrong slots read:delivered while no route moves"
SAB_DOC_FIGURE="facts:1fail+ expected -- [facts-groups] (d) listings (selfcall, sitecall: want g4,g5 read:delivered). Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S5431."
SAB_COUNT=1
SAB_BEFORE='        g->deliv[go_group(g, dl.to[i])] = 1;'
SAB_AFTER='        g->deliv[go_group(g, dl.from[i])] = 1;   /* SABOTAGE S5431 */'

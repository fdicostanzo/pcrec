#!/usr/bin/env bash
# S2996 -- [XARCH-DEV] unit U2 (request R-37; lane u2), THE FIND-ANY SELECTOR IS ONE CALL.
#
# Plant: memfn/src/vany.c's selector writes its rung call under a preprocessor conditional with the
# body as the `#else` (the pre-U2 shape; here on a macro every compile defines), which answers the same.
# Detector (arm memfntargets): tests/memfn/targets_check.c's admission rows (no CPU conditional in
# the kit's text; the selector's body is exactly the one call) at the two targets with a rung.
SAB_ID="S2996-vany-selector-if"
SAB_FILE="memfn/src/vany.c"
SAB_SUITES="memfntargets"
SAB_DESC='the find-any selector chooses its rung with an #if again instead of one call'
SAB_DOC_FIGURE='MEASURED by lane u2 by hand (u2_report.md, Sabotage rows); exact re-run: bash tests/mech/run_sabotage_matrix.sh S2996.'
SAB_EXPECT=DETECTED
SAB_COUNT=1
# Re-aimed at R-48 unit N1 (ARV-6; its design note §8.3): the selector writes through kit_selector, so the
# plant is vany's call-line writer handed to it (ctx: the body's name, the `#else` arm).
SAB_BEFORE='    kit_out(o, "    return %s(subject, n, pos);\n", callee);'
SAB_AFTER='    kit_out(o, "#if defined(__STDC__)\n    return %s(subject, n, pos);\n#else\n    return %s(subject, n, pos);\n#endif\n", callee, (const char *)ctx);   /* SABOTAGE S2996 */'

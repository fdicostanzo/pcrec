# S256 — [REVW.U L8-F6(c)] `sb_grow`'s `pcrec_ctx_nomem` ROUTE IS NEUTERED, SO
# EVERY StrBuf REALLOC FAILURE ABORTS THE CALLER'S PROCESS — K7's worst
# case, restored, in `src/core/sb.c` (zero sabotage rows before this one,
# lens 8's F6 finding, same shape as S255 one file over — arena.c and
# sb.c are the two allocators every compile touches).
#
# `pcrec_sb_nomem` is the one function every heap StrBuf failure goes
# through. Its `if (sb->cx) pcrec_ctx_nomem(..)` becomes `if (sb->cx) abort()`:
# every realloc failure of an ATTACHED buffer (csb, hsb, vmsb, irsb, scr_test,
# scr_desc: the whole `Job`, not only the two F1 missed) ends the process. A
# detached buffer keeps its sticky failure (K99; S5156 plants that half).
SAB_ID="S256-sb-ctx-nomem-neutered"
SAB_FILE="src/core/sb.c"
SAB_SUITES="resource"
SAB_GROUPS="resource:alloc"
SAB_DESC="pcrec_sb_nomem's pcrec_ctx_nomem route is neutered, so EVERY attached StrBuf realloc failure aborts, restoring K7's worst case on every compile's csb/hsb/vmsb/irsb/scr_test/scr_desc buffer, not only the two F1 missed"
SAB_DOC_FIGURE="tests/resource/run_resource_tests.sh Section 2 (ulimit -v, Linux) and Section 2b ([REVW.U L8-F6(b)] the allocation-failure injector, darwin-viable) are the two detectors; every witness writes emitted C through a StrBuf, so this plant is reachable from either. Exact re-run command: bash tests/mech/run_sabotage_matrix.sh S256."
SAB_COUNT=1
SAB_BEFORE='    if (sb->cx) pcrec_ctx_nomem(pcrec_err_chan(sb->cx));
    sb->oom = true;'
SAB_AFTER='    if (sb->cx) abort();   /* SABOTAGE S256: the error channel is never consulted */
    sb->oom = true;'

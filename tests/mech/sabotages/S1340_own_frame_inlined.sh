# S1340 ([DD-10], lane dd10) -- PCREC_OWN_FRAME stops forbidding inlining, so the helpers it marks may pour
# their large locals into the recursive caller's frame. Same answers; only the compile-stack arm sees it.
# Detector: tests/thread/run_compile_stack.sh.
# RE-ANCHORED 2026-12-20 (lane u4tri3): the plant was always_inline, which gcc rejects on a RECURSIVE marked
# function (src/facts/landctx.c's lb_walk/lc_pwalk, new in unit 4: "inlining failed ... recursive inlining" ->
# BUILD-FAILED ANOMALY, cloud mech run 50656322381). A plant must compile on every marked site, so it now
# drops the noinline and leaves inlining to the compiler (a bare "inline" hint): measured 25 compile-stack failures.
SAB_ID="S1340-own-frame-inlined"
SAB_FILE="src/core/internal.h"
SAB_SUITES="compilestack"
SAB_DESC='PCREC_OWN_FRAME expands to a bare inline hint (no noinline), letting gcc fold the marked helpers'"'"' scratch into recursive frames'
SAB_DOC_FIGURE='docs/spec/limits.md §3.10; MEASURED by the lane solo (docs/dev/lanes/dd10_report.md); exact re-run: bash tests/mech/run_sabotage_matrix.sh S1340.'
SAB_EXPECT='DETECTED'
SAB_COUNT='1'
SAB_BEFORE='#define PCREC_OWN_FRAME __attribute__((noinline))'
SAB_AFTER='#define PCREC_OWN_FRAME inline   /* SABOTAGE S1340 */'

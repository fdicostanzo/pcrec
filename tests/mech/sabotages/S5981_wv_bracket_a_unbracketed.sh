#!/usr/bin/env bash
# S5981 -- R-64 U3 (r424 CHECKS-2 (g)): bracket A (`<H>wv__body`, wv_body_text) is written with no bracket open and close around it, so its lines stand as SIMD-off text: the ON text minus its brackets is no longer the OFF text. Net: C18 (simdfloor: the exclusivity and guarded-bytes legs over every walk mover).
# MENDED (lane r64u3rb, 2026-12-31, R-18/R-19, [REACHSHAPE]): the miss line no longer holds the expect, so the probe can fail (tests/mech/lib/reach_shape.py; checked under the two fake compilers, tests/mech/reach_fake_all.sh).
# (Lane r64u3fix, 2026-12-30: review r424 CHECKS-2, one row per arm; the kit manager's R-7 and R-8 ids.)
SAB_ID='S5981-wv-bracket-a-unbracketed'
SAB_FILE='memfn/src/window_find.c'
SAB_SUITES='simdfloor'
SAB_DESC='the walk'"'"'s bracket A is written outside any bracket'
SAB_DOC_FIGURE='Read the current figure from a run: bash tests/mech/run_sabotage_matrix.sh S5981. docs/dev/lanes/r64u3fix_report.md carries the lane run.'
# REACH (r64u3fix2, 2026-12-30): a bracket is the sink's RECORD, not emitted bytes, so the plant's text is
# byte-identical but for RX_SIMD_GUARDED_BYTES; the probe reads that stamp. Against the q16 level's deny, the
# bytes the walk level adds minus the guarded bytes it adds (unguarded, 9 on the clean tree) must be fewer than
# bracket A's own bytes (211): the clean tree prints BRACKET-A, the plant (223 unguarded) a miss line.
SAB_REACH='P="--features all,bool-ops --no-captures -p rx -fmemfn-simd=armv8-a"; g() { printf "%d" "0x$(sed -n "s/^#define RX_SIMD_GUARDED_BYTES 0x\\([0-9a-f]*\\)ULL\$/\\1/p" "$1")"; }; if "$PCREC" $P -o a.c --pattern "\\d{8}" && "$PCREC" $P --memfn=no-walk-vector-q16 -o d.c --pattern "\\d{8}"; then a=$(sed -n "/^static inline __attribute__((always_inline, unused)) size_t rx_mf1_wv__body(/,/^}/p" a.c | wc -c); u=$(( $(wc -c < a.c) - $(wc -c < d.c) - $(g a.c) + $(g d.c) )); if [ "$a" -gt 0 ] && [ "$u" -lt "$a" ]; then echo BRACKET-A; else echo "miss: no bracket a, body=$a unguarded=$u"; fi; else echo NO-RENDER; fi'
SAB_REACH_EXPECT='BRACKET-A'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    out->simd_open(out->u, (int)lv[0]);
    int rcode = wv_body_text(rc, body, out);
    if (!rcode) out->puts(out->u, "\n");
    out->simd_close(out->u);'
SAB_AFTER='    int rcode = wv_body_text(rc, body, out);   /* SABOTAGE S5981 */
    if (!rcode) out->puts(out->u, "\n");'

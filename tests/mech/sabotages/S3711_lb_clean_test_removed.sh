# S3711 — [VLOOKBEHIND] stage 2's sabotage SV20 (docs/design/vlookbehind.md
# §6.2.7; ids from lane vlbbuild's range S3693-S3712, rulings R-1).
# Witness: the zero-width doubling chain at k = 2000 does not finish
# Detector: gate 10 (a) (run_lookaround_diff.sh §8(c)): its bound is the red.
# THE PLANT RUNAWAY-ALLOCATES (lane vlbfix5, measured with scripts/watchdog on
# the planted compiler: 3.2 GB RSS at 5 s, 6.4 GB at 10 s): under the gate's
# old bare 60 s timeout it starved cloud mech shard 66 (run 46986844589) until
# the runner was lost. The gate now compiles through `pcrec_run --hostile`
# (watchdog: RSS cap PCRECRUNMEM, 512m), so the red is the RSS kill.
# SAB_REACH runs each witness on the CLEAN tree and asserts its honest answer
# (the refusal and its offset, or the compile and its LB), so a witness that
# stops reaching its site is a REACH failure, not a silent UNDETECTED.
SAB_ID="S3711-lb-clean-test-removed"
SAB_FILE="src/parse/mod_lookaround.c"
SAB_SUITES="lookaround"
SAB_DESC='the CLEAN test removed: every group is entered at every reference (rev 5.2'\''s walk), exponential on a doubling chain'
SAB_DOC_FIGURE='PREDICTED (design §6.2.7 SV20): the zero-width doubling chain at k = 2000 does not finish. Detector: gate 10 (a) (run_lookaround_diff.sh §8(c)): its bound is the red (since lane vlbfix5: the hostile compile path of that gate, the 512m RSS cap; the plant reaches 3.2 GB RSS in 5 s). HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh, the SAB_REACH witnesses on the planted compiler): not hand-measured (the red is a timeout of gate 10 (a)); the matrix measures it. Canonical figure owed from run_sabotage_matrix.sh S3711.'
# [MECH-REACH] (review r146 SAB-8, lane vlbfix 2026-12-02): the probe builds
# gate 10 (a)'s own witness (the k = 2000 chain, 21,787 bytes, groups 1..1999
# then (?<=\2000)x) and compiles it on the CLEAN tree as gate 10 (a) does,
# raised emit caps: it compiles and reads rx_VALID_LB 0 (that gate's green).
SAB_REACH='p="()"; i=1; while [ $i -le 1999 ]; do p="$p(\\$i\\$i)"; i=$((i+1)); done; p="$p(?<=\\2000)x"; echo "len ${#p}"; "$PCREC" --features lookaround,backrefs,named-groups,recursion,modifiers,callouts,vars -p rx --max-emit-bytes=100000000 --max-emit-code-bytes=100000000 --warn-emit-bytes=0 -o "$REACH_TMP/o.c" --pattern "$p" 2>&1 | head -1 || true; grep -o "define rx_VALID_LB [0-9]*" "$REACH_TMP/o.c" 2>/dev/null; rm -f "$REACH_TMP/o.c"'
SAB_REACH_EXPECT='len 21787
define rx_VALID_LB 0'
SAB_EXPECT=DETECTED
SAB_COUNT=1
SAB_BEFORE='    if (j->clean[rid])
        return lj_check(j, &j->fr[j->nfr - 1], item) ? JS_FAULT : JS_NONE;'
SAB_AFTER='    /* SABOTAGE S3711: the CLEAN test removed */'

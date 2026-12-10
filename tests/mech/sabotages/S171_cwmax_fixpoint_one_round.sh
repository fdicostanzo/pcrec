# S171 ([DD-14.LB]; re-pointed at [M5.0] stage 2, when the maxw fixpoint
# became the CHARACTER-unit `cwmax` fixpoint — utf8_design.md §5.6.2) -- THE
# `cwmax` FIXPOINT RUNS EXACTLY ONE ROUND.
#
# THE CLAIM: `u.call.cwmax` is a FIXPOINT over the call graph and not a single
# pass. One round settles every callee whose own body contains no call; a
# callee that calls another needs the round after that, and a chain of length k
# needs k. src/opt/callgraph.c iterates to a fixed point and ASSERTS that round
# `n + 1` changes nothing, for the same Knuth superior-function argument the
# `minw` fixpoint one function up carries.
#
# WHY THIS ROW EXISTS SEPARATELY FROM S169/S170: those two defend the pass that
# ASKS the width question. This one defends the ANSWER. A single-pass `cwmax`
# looks completely correct on the cell the whole feature was built for --
# `^(?:(?<g>ab)){0}ab(?<=(?&g))$`, whose callee has no calls of its own and is
# settled in round 0 -- and is wrong the moment a callee calls a callee.
#
# WHAT THE ARTIFACT DOES, PREDICTED: the TWO-HOP ACYCLIC CHAIN block
# (`^(?:(?<h>cd)){0}(?:(?<g>(?&h)e)){0}cde(?<=(?&g))$`) is REFUSED, because
# `g`'s width is still the initial `PCREC_W_UNBOUNDED` when the fixpoint stops
# -- a pattern-compile failure, and a tier-2 OVER-rejection rather than a
# miscompile, which is the safe direction this analysis is built to fail in.
# Every other block in the file still passes: that is the point of the row and
# the reason the two-hop cell was written.
#
# `changed` GOES UNUSED UNDER THE EDIT and gcc says so (-Wunused-but-set-
# variable); `-Werror` is deliberately not the default (CLAUDE.md, R5-Q1), so
# the sabotaged tree still builds and the row scores on behaviour.
#
# [VLOOKBEHIND] stage 2 (lane vlbbuild, vlookbehind.md §6.2.7 "Existing rows that move", [r127 COST-1]): re-anchored to the one loop's IN-COMPONENT round loop (cg_loop):
# Gauss-Seidel stops after round 1. Under the SCC order a DAG needs no second
# round and the followed column saturates, so the plant now concerns the
# OPAQUE columns (minw, cwmax) of a nontrivial component only; its
# inlookaround.rxt witnesses read the table and no longer reach it. The
# witness is review r127's five-group cycle (tests/recursion/k69.rxt is not
# it): see SAB_DESC.
SAB_ID="S171-cwmax-fixpoint-one-round"
SAB_FILE="src/opt/callgraph.c"
SAB_SUITES="harness"
SAB_HARNESS_TARGET="tests/recursion/mrl.rxt"
SAB_DESC='the one loop iterates a nontrivial component of an opaque column (minw, cwmax) for ONE Gauss-Seidel round, so a call in a five-group cycle keeps its column'\''s top (minw = infinity) and the MRL prune refuses subjects that match'
SAB_DOC_FIGURE='HAND-MEASURED by lane vlbbuild 2026-12-01 (tools/review/plant.sh S171, harness on tests/recursion/mrl.rxt): 6 FAIL lines, the round-bound block (xxaxxa answers no match; its five g lines cannot verify). The matrix figure is owed at the slot.'
SAB_COUNT=1
SAB_BEFORE='            if (!changed) break;'
SAB_AFTER='            break;   /* SABOTAGE S171: one round only */'

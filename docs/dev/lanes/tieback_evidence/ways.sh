#!/bin/bash
# Builds the two reference compilers of ways.py in borrowed copies and runs it.
#   bash ways.sh ROOT OUTDIR BENCH [PATCH]     ROOT: a tree with build/pcrec; PATCH: a trial change to src/
set -eu
R=$1 O=$2 P=${4:-}
E=$R/docs/dev/lanes/tieback_evidence
for n in L0 L1; do
  auto=30000000; [ $n = L1 ] && auto=400
  "$R/scripts/borrowtree" -C "$R" --lane tieback --paths src --paths memfn --paths lib --paths cli --paths tests/lib --paths shared --paths Makefile ${P:+--patch "$P"} -- bash -c '
    sed -i -e "s/^\(PCREC_LIMIT(PCREC_MAX_AUTO_DFA_ELEMS, \)30000000/\1'$auto'/" -e "s/^\(PCREC_LIMIT(PCREC_MAX_VM_EMIT_CODE_BYTES, \)500000/\11000/" \
      -e "s/^\(PCREC_LIMIT(PCREC_MAX_EMIT_BYTES, \)1000000/\11000/" -e "s/^\(PCREC_LIMIT(PCREC_SIZE_TERM_THRESHOLD, \)120000/\1100000000/" src/core/limits.def
    . tests/lib/lib_srcs.sh
    gcc -O1 -std=gnu11 -Ilib -Isrc -DPCREC_HARNESS -DPCREC_CAND_TRACE -o '"$O/pcrec_$n"' cli/main.c $(pcrec_lib_srcs "$PWD")'
  LOW=$O/pcrec_$n BASE=$R/build/pcrec TRIAL=$R/build/pcrec TESTS=$R/tests BENCH=$3 J=2 python3 -B "$E/ways.py" > "$O/ways_$n.tsv"
done
echo DONE

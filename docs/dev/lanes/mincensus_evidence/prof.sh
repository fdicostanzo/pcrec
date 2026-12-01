#!/bin/bash
# usage: prof.sh label [pcrec args...]  -> top 12 self symbols (children excluded)
S=/var/tmp/pcrec-pcrec/scratch/mincensus; P=/home/pcrec/projects/pcrec/worktrees/mincensus/build/pcrec
L=$1; shift
perf record -q -F 2000 -g -o $S/perf.$L.data -- $P -p rx -o - "$@" >/dev/null 2>$S/perf.$L.err
echo "### $L"
perf report -i $S/perf.$L.data --no-children --stdio -g none 2>/dev/null | grep -v '^#' | grep -v '^$' | head -7

#!/bin/bash
# tailcomp: build one capability pattern the bench's way (pinned pcrec,
# `-p rx -fcomments --warn-emit-bytes=1 --features all [--no-captures]`),
# then the counter driver at -O2. Usage: build_cell.sh PIN_PCREC PATTERN_NAME ARM(caps|nocaps) OUTDIR [extra pcrec flags..]
set -eu
pc=$1; name=$2; arm=$3; out=$4; shift 4
pat=/home/pcrec/projects/pcrec-bench/bench/capability/patterns/$name.rx
drv=/home/pcrec/projects/pcrec/worktrees/tailcomp/docs/dev/lanes/tailcomp_evidence/drv.c
mkdir -p "$out"
flags=(--features all); [ "$arm" = nocaps ] && flags+=(--no-captures)
tag=$name.$arm${1:+.x}
"$pc" -p rx -fcomments --warn-emit-bytes=1 "${flags[@]}" "$@" -o "$out/$tag.c" --pattern "$(cat "$pat")" 2> "$out/$tag.emit.err" || { echo "REFUSED $tag: $(cat "$out/$tag.emit.err")"; exit 1; }
gcc -O2 -DART="\"$out/$tag.c\"" -o "$out/$tag.drv" "$drv"
grep -E '^#define RX_(ENGINE|ENGINE_WHY|DFA_SCAN|DFA_START|DFA_MATCH|DFA_PREFILTER|REQ_WHY|REQ_BYTE|VM_START_SCAN|SEARCH_FORM|MATCH_FORM|LOCATE|FINISH|REV|END)' "$out/$tag.c" | sed 's/#define //' | tr '\n' ' '; echo

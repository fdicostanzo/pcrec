#!/bin/bash
# r208 CONTRACT-2's gate: RX_DFA_SCAN_EDGE, RX_DFA_PREFILTER and the count of
# forward scan-edge heads (`forward_state == N && scan_position <` guards in
# the forward scan) per pattern (read from the .c), for BASE (edac5b629), SUBJECT (c935b3e90) and
# the fix, all under --harness=product. Usage: scan_edge_list.sh PATFILE BASE SUBJ FIX
pf=$1; shift
tmp=$(mktemp -d "${TMPDIR:-/var/tmp}/selist.XXXXXX")
printf 'pattern\tBASE\tSUBJECT\tFIX\n'
while IFS= read -r p; do
    [ -z "$p" ] && continue
    row="$p"
    for b in "$@"; do
        if timeout 60 "$b" --harness=product -p rx --features all -o "$tmp/a.c" --pattern "$p" 2>/dev/null; then
            e=$(sed -n 's/^#define RX_DFA_SCAN_EDGE "\(.*\)".*/\1/p' "$tmp/a.c" | head -1)
            n=$(sed -n 's/^#define RX_DFA_PREFILTER "\(.*\)".*/\1/p' "$tmp/a.c" | head -1)
            h=$(grep -c 'rx_forward_scan_edge:;' "$tmp/a.c")
            k=$(grep -cE '^ +if \(forward_state == [0-9]+ && scan_position < subject_length' "$tmp/a.c")
            row+=$'\t'"$e/$n/fwd=$h/heads=$k"
        else
            row+=$'\t'"REFUSED"
        fi
    done
    printf '%s\n' "$row"
done < "$pf"
rm -r "${tmp:?}"

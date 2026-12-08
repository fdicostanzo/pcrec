#!/usr/bin/env bash
# reachsim.sh W OUT -- for every sabotage row whose SAB_REACH compiles a
# lookaround, run the probe (a) on the clean tree W and (b) on a FAKE tree
# whose build/pcrec and build/pcrec-harness add `--harness=product` (the flip
# simulated: step 4a drops the lever term). Prints ROW<TAB>clean<TAB>flip.
set -u
W=$1 OUT=$2
F=$OUT/faketree; rm -rf "$F"; mkdir -p "$F/build"
for e in "$W"/* "$W"/.[a-z]*; do b=$(basename "$e"); [ "$b" = build ] && continue; ln -s "$e" "$F/$b"; done
for e in "$W"/build/*; do b=$(basename "$e"); case $b in pcrec|pcrec-harness) continue;; esac; ln -s "$e" "$F/build/$b"; done
printf '#!/bin/sh\nexec "%s/build/pcrec-harness" --harness=product "$@"\n' "$W" > "$F/build/pcrec"
printf '#!/bin/sh\nexec "%s/build/pcrec-harness" --harness=product "$@"\n' "$W" > "$F/build/pcrec-harness"
chmod +x "$F/build/pcrec" "$F/build/pcrec-harness"
probe() { # TREE ROWFILE -> ok|MISS
    local tree=$1 row=$2 d
    d=$(mktemp -d -p "$OUT")
    (
        SAB_REACH= SAB_REACH_EXPECT=
        . "$row"
        cd "$d" || exit 9
        TREE="$tree" PCREC="$tree/build/pcrec" REACH_TMP="$d" CC=gcc \
            timeout 120 bash -c "$SAB_REACH" > "$d/log" 2>&1
        miss=0
        while IFS= read -r w; do
            [ -n "${w//[[:space:]]/}" ] || continue
            grep -qF -- "$w" "$d/log" || miss=1
        done <<< "$SAB_REACH_EXPECT"
        [ $miss = 0 ] && echo ok || echo MISS
    )
    rm -rf "$d"
}
for row in $(grep -lE '^SAB_REACH=.*\(\?(<?[=!*])' "$W"/tests/mech/sabotages/*.sh); do
    printf '%s\t%s\t%s\n' "$(basename "$row" .sh)" "$(probe "$W" "$row")" "$(probe "$F" "$row")"
done

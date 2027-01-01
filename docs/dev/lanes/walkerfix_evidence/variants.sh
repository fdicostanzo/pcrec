#!/usr/bin/env bash
# variants.sh OUT : compilers that differ in the few-byte row's two numbers, from this tree's built library.  OUT/vBM/pcrec: at most B bytes stay, M ways or more; OUT/v0: no such row.
W=$(cd "$(dirname "$0")/../../../.." && pwd); O=$1; mkdir -p "$O"
for v in 0:3 1:2 1:3 1:5 2:2 2:3 2:4 2:5 2:6 4:2 4:3 4:5; do
    b=${v%:*} m=${v#*:}; n=v$b$m; [ $b = 0 ] && n=v0; mkdir -p "$O/$n"
    gcc -std=gnu11 -O1 -I"$W/lib" -I"$W/src" -DFEW_BYTES=$b -DMANY_WAYS=$m -c -o "$O/$n/state_code.o" "$W/src/gen/state_code.c" &&
    gcc -std=gnu11 -O1 -I"$W/lib" -I"$W/src" -o "$O/$n/pcrec" "$W/cli/main.c" "$O/$n/state_code.o" "$W/build/libpcrec.a" || exit 1
done

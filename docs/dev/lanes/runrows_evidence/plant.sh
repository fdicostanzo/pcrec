#!/bin/bash
set -e
W=/home/pcrec/projects/pcrec/worktrees/runrows
python3 -I $W/docs/dev/lanes/hunt4_evidence/mkplants.py "$BORROW_TREE"
printf '%s\n' '#include <stdlib.h>' '__attribute__((constructor)) static void hunt_env(void) { const char *e = getenv("PLANT"); hunt_plant = e ? atoi(e) : 0; }' >> "$BORROW_TREE/src/core/arena.c"
make -C "$BORROW_TREE" -j8 > "$BORROW_OUT/build.log" 2>&1

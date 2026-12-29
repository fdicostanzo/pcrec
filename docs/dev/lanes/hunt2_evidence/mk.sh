#!/bin/bash
# mk.sh : builds the generator against this worktree's library (hc) ; mk.sh TREE : against a planted copy (hcp, PLANT=n)
S=/var/tmp/pcrec-pcrec/scratch/hunt2; E=/home/pcrec/projects/pcrec/worktrees/hunt2/docs/dev/lanes/hunt2_evidence
T=${1:-/home/pcrec/projects/pcrec/worktrees/hunt2}; O=$S/hc; D=; [ -n "$1" ] && { O=$S/hcp; D=-DPLANTS; }
nice -n 19 gcc -O2 -g -w -rdynamic $D -I$T/src -I$T/lib -o $O $E/hunt_count.c $T/build/libpcrec.a -lpcre2-8 -ldl

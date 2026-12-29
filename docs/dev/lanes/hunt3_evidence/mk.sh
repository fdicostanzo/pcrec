#!/bin/bash
# mk.sh : builds the generator against this worktree's library (hs) ; mk.sh TREE : against a planted copy (hsp, PLANT=n)
S=/var/tmp/pcrec-pcrec/scratch/hunt3; R=/home/pcrec/projects/pcrec/worktrees/hunt3; E=$R/docs/dev/lanes/hunt3_evidence
T=${1:-$R}; O=$S/hs; D=; [ -n "$1" ] && { O=$S/hsp; D=-DPLANTS; }
nice -n 19 gcc -O2 -g -w -rdynamic $D -I$T/src -I$T/lib -o $O $E/hunt_skip.c $T/build/libpcrec.a -lpcre2-8 -ldl

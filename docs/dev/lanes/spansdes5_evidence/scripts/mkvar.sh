#!/bin/sh
# mkvar.sh TREE NAME "DEFINES": build pcrec + pcrec-harness of scratch tree TREE into $S/var/NAME/bld
set -eu
S=/var/tmp/pcrec-claude/scratch/spansdes5; export TMPDIR=$S/tmp
T=$1; NAME=$2; DEFS=${3:-}; V=$S/var/$NAME; mkdir -p "$V"
( cd "$S/$T" && timeout 1800 nice make -j2 CC=gcc-16 BUILD_DIR="$V/bld" CFLAGS="-O2 -g $DEFS" "$V/bld/pcrec" "$V/bld/pcrec-harness" ) > "$V/build.log" 2>&1 || { echo "mkvar $NAME: BUILD FAILED"; exit 1; }
ln -sf bld/pcrec "$V/pcrec"; ln -sf bld/pcrec-harness "$V/pcrec-harness"; printf '%s %s\n' "$T" "$DEFS" > "$V/DEFINES"
grep -c 'warning:' "$V/build.log" | sed "s/^/mkvar $NAME: OK warnings=/"

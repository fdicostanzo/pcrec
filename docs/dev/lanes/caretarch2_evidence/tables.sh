#!/bin/sh
# tables.sh WORKTREE COMMIT -- every declared table of the compiler (file-scope or static arrays with an initialiser), generated data files and
# plain name lists left in; one line each: file, name. Plus the .def row families and the kit's MF_H_* values.
W=$1; T=$2
git -C "$W" grep -nE '^ *(static |extern )?(static )?const [A-Za-z_][A-Za-z0-9_ ]*[ *]+(const )?[A-Za-z_][A-Za-z0-9_]*(\[[^]]*\])+ *= *(\{|$)' "$T" -- src cli memfn/src shared | sed -E "s/^$T://; s/^([^:]*):[0-9]+:[^[]*[ *]([A-Za-z_][A-Za-z0-9_]*)\[.*/\1 \2/" | sort -u
git -C "$W" grep -hoE '^(DELEG_SITE|KIND_ROW|CTXFN_ROW|PF_FACT|AXIS[A-Z_]*|LIMIT[A-Z_]*)\(' "$T" -- 'src/*.def' | sort | uniq -c
git -C "$W" grep -hoE '\bMF_H_[A-Z0-9_]+' "$T" -- src memfn/src | sort -u | tr '\n' ' '

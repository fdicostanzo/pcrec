#!/usr/bin/env bash
# r71fix reach.sh (review r451 FORM-1): a sabotage row's SAB_REACH run against one pcrec binary.
#   TMPDIR=... bash reach.sh ROWFILE PCREC      -> `ID clean REACH printed|silent`
# plants.sh runs it on each planted build (it relabels the line `plant`) and on the clean build.
set -u
ROW=$1; PCREC=$2; . "$ROW"
REACH_TMP=$(mktemp -d "${TMPDIR:?}/reach.XXXXXX")
out=$(eval "$SAB_REACH" 2>/dev/null)
case "$out" in *"$SAB_REACH_EXPECT"*) r=printed ;; *) r=silent ;; esac
echo "${SAB_ID%%-*} clean REACH $r"

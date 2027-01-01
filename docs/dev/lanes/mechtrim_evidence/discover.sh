#!/usr/bin/env bash
# discover.sh JOBFILE NWORKERS -- job lines: ID ARM [GROUP-or-TARGET ...]
# one planted tree per worker, restored between rows; logs in $S/disc/ID.ARM.log
W=/home/pcrec/projects/pcrec/worktrees/mechtrim; S=/var/tmp/pcrec-pcrec/scratch/mechtrim
mkdir -p $S/disc $S/trees
jobs=$1; n=$2
worker() {
    local k=$1 t=$S/trees/w$1 id arm rest sab t0
    mkdir -p $t; git -C $W archive HEAD | tar -xm -C $t   # -m: a killed batch leaves a plant; re-extract and rebuild
    make -C $t -j2 all > $S/trees/w$k.build.log 2>&1 || { echo "w$k: clean build failed"; return 1; }
    awk -v n=$n -v k=$k 'NF && (NR-1)%n==k' $jobs | while read -r id arm rest; do
        [ ! -s $S/disc/$id.$arm.done ] || continue
        sab=$(ls $W/tests/mech/sabotages/${id}_*.sh)
        t0=$SECONDS
        (
            SAB_COUNT=1; SAB_FILE2=""; SAB_COUNT2=1; source "$sab"
            printf '%s' "$SAB_BEFORE" > $t.before; printf '%s' "$SAB_AFTER" > $t.after
            python3 -I $W/tests/mech/lib/replace.py $t/$SAB_FILE $t.before $t.after $SAB_COUNT > /dev/null || exit 3
            if [ -n "$SAB_FILE2" ]; then
                printf '%s' "$SAB_BEFORE2" > $t.before; printf '%s' "$SAB_AFTER2" > $t.after
                python3 -I $W/tests/mech/lib/replace.py $t/$SAB_FILE2 $t.before $t.after $SAB_COUNT2 > /dev/null || exit 3
            fi
            echo "$SAB_FILE $SAB_FILE2" > $t.files
        ) || { echo "$id $arm APPLY-FAILED"; continue; }
        read -r f1 f2 < $t.files
        case "$f1 $f2" in *.h*) make -C $t clean >/dev/null 2>&1 ;; esac
        if make -C $t -j2 all > $t.make.log 2>&1; then
            case $arm in
            compound) PCREC=$t/build/pcrec PCREC_HARNESS=$t/build/pcrec-harness EVERY=8 JOBS=2 COMPOUND_ONLY="$rest" \
                          timeout 1500 bash $t/tests/compound/run_compound_unit.sh > $S/disc/$id.$arm.log 2>&1 ;;
            resource) PCREC=$t/build/pcrec RESOURCE_ONLY="$rest" timeout 1500 bash $t/tests/resource/run_resource_tests.sh > $S/disc/$id.$arm.log 2>&1 ;;
            harness)  targs=(); for x in $rest; do targs+=($t/$x); done
                      PCREC=$t/build/pcrec PROCS=2 timeout 1700 bash $t/tests/harness/run.sh "${targs[@]}" > $S/disc/$id.$arm.log 2>&1 ;;
            *)        PCREC=$t/build/pcrec CC=gcc PROCS=2 timeout 1500 bash $t/$rest > $S/disc/$id.$arm.log 2>&1 ;;
            esac
            echo "rc=$? s=$((SECONDS - t0)) fails=$(grep -cE '^[[:space:]]*FAIL' $S/disc/$id.$arm.log)" > $S/disc/$id.$arm.done
        else
            echo "BUILD-FAILED" > $S/disc/$id.$arm.done
        fi
        echo "$id $arm $(cat $S/disc/$id.$arm.done)"
        for f in $f1 $f2; do git -C $W show HEAD:$f > $t/$f; done
        case "$f1 $f2" in *.h*) make -C $t clean >/dev/null 2>&1 ;; esac
    done
}
for ((k = 0; k < n; k++)); do worker $k & done
wait
echo DISCOVER-DONE

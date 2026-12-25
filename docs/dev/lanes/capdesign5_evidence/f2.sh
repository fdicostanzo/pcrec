# F2: reverse pass runs back past the handoff position. columns: a today, b split, n --no-captures (instructions per search)
S=/var/tmp/pcrec-pcrec/scratch/crit-u4d; bash $S/one.sh '(?i)error: (.*)' $S/cost/dash $S/cost/engerr $S/cost/json; bash $S/one.sh '"code":(.+)' $S/cost/json

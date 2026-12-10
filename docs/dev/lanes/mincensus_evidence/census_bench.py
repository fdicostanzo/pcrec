import sys
sys.path.insert(0,"/home/pcrec/projects/pcrec/worktrees/mincensus/scripts")
import cls_identity as ci
ci.BENCH_ROOT="/home/pcrec/projects/pcrec-bench/bench"
import compile_time_census as c
sys.argv=["c","--bin","/home/pcrec/projects/pcrec/worktrees/mincensus/build/pcrec","--jobs","2","--timeout","120","--top","40","--out","/var/tmp/pcrec-pcrec/scratch/mincensus/census_b.tsv"]
sys.exit(c.main())

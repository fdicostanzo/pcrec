Times two spellings of one search loop. Needs a C compiler and bash; no network, installs nothing, writes only into the directory you name.
Unpack it where the path has no space.
  bash run.sh OUTDIR
About 15 to 20 minutes for two compilers, with nothing else running and the machine on mains power (on a Mac: caffeinate -s bash run.sh OUTDIR).
Then send back OUTDIR/result.tsv. The last line must read "run.sh COMPLETE programs N bad 0".

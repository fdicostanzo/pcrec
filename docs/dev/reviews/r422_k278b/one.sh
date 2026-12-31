# one.sh BIN args...  : rc, rows, messages, stamps
S=/var/tmp/pcrec-pcrec/scratch/r422; b=$1; shift
timeout 120 $S/bin/$b -p rx --features all "$@" -o - >$S/one.c 2>$S/one.err; echo "rc $?  rows: $(grep -P '^CANDTRACE\tfallback' $S/one.err | cut -f4 | cut -d' ' -f1 | tr '\n' ' ')"
grep '^pcrec: ' $S/one.err | cut -c1-330
grep -E '^#define RX_(TUNE|ENGINE_SEL|ENGINE_WHY|ENGINE|VM_PREFILTER[A-Z_]*|UNROLL_K[A-Z_]*|VM_FRAME_CAPACITY|VM_SUBJECT_CEILING|[A-Z_]*CEILING|[A-Z_]*FRAMES[A-Z_]*) ' $S/one.c

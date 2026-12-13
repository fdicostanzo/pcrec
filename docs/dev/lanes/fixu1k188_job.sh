#!/usr/bin/env bash
# 100-main-fixu1-k188: prove every U1 sweep mover (emit-ir-auto x3 streams) is the K188 text.
# Reruns emit_sweep (emit-ir-auto only) in worktrees/fixu1 with --keep and --movers-out, then
# fixu1k188_check.py recompiles every mover with the kept ref build and fixu1/build/pcrec.
set -u
MAIN=/home/pcrec/projects/pcrec
TREE=$MAIN/worktrees/fixu1
CHECK=$MAIN/worktrees/fixu1k188/docs/dev/lanes/fixu1k188_check.py
OUT=${PCREC_TMPDIR:-/var/tmp/pcrec-$(id -un)}/scratch/fixu1k188/out
EXPECT=3568
case "${1:-}" in
    --dry-run)
        [ -x "$TREE/build/pcrec" ] || { echo "no $TREE/build/pcrec" >&2; exit 1; }
        [ -f "$CHECK" ] || { echo "no $CHECK" >&2; exit 1; }
        python3 -I -c "import ast,sys;ast.parse(open(sys.argv[1]).read())" "$CHECK" || exit 1
        git -C "$TREE" rev-parse --verify -q c8ddd7fdf >/dev/null || { echo "no ref c8ddd7fdf" >&2; exit 1; }
        echo "would run in $TREE: python3 scripts/emit_sweep.py --ref c8ddd7fdf --streams emit-ir-auto --no-self-check --keep --out $OUT --movers-out $OUT/movers.tsv"
        echo "then: python3 -I $CHECK $OUT/movers.tsv $OUT/src_ref/build/pcrec $TREE/build/pcrec $TREE $EXPECT"
        echo "boxqueue: cap 3600"; echo "boxqueue: patience none"
        echo "boxqueue: expect other=0 last=^fixu1-k188: DONE rc=[0-9]+ movers=[0-9]+ k188_only=[0-9]+ other="
        echo "boxqueue: witness other=fixu1-k188: DONE rc=0 movers=10704 k188_only=10704 other=0"
        echo "boxqueue: expect k188_only=10704 last=^fixu1-k188: DONE rc=[0-9]+ movers=[0-9]+ k188_only="
        echo "boxqueue: witness k188_only=fixu1-k188: DONE rc=0 movers=10704 k188_only=10704 other=0"
        exit 0 ;;
    --ready) [ -x "$TREE/build/pcrec" ] && exit 0; echo "no fixu1 build"; exit 75 ;;
esac
mkdir -p "$OUT" || exit 1
find "$OUT" -mindepth 1 -delete
(cd "$TREE" && python3 scripts/emit_sweep.py --ref c8ddd7fdf --streams emit-ir-auto \
    --no-self-check --keep --out "$OUT" --movers-out "$OUT/movers.tsv")
echo "fixu1k188: emit_sweep rc=$? (informational; the check below decides)"
git -C "$TREE" log --oneline -1
exec python3 -I "$CHECK" "$OUT/movers.tsv" "$OUT/src_ref/build/pcrec" "$TREE/build/pcrec" "$TREE" "$EXPECT"

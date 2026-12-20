#!/bin/sh
# Build and run the oracle's self-test (gcc-16, strict, ASan+UBSan).
here=$(cd "$(dirname "$0")" && pwd)
: "${TMPDIR:=/var/tmp/pcrec-claude/scratch/lcg2/tmp}"
mkdir -p "$TMPDIR"
exe="$TMPDIR/pctx_selftest"
gcc-16 -std=c11 -O1 -g -Wall -Wextra -Werror -fsanitize=address,undefined -fno-sanitize-recover=all \
    -I"$here" "$here/selftest.c" "$here/g2_pctx_oracle.c" -o "$exe" || exit 1
exec "$exe"

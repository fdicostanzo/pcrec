#!/bin/sh
# Build and run the forms oracle's self-test (gcc-16, strict, ASan+UBSan), then
# round-trip the line stream (quick tier) through the stream-mode stand-in driver.
here=$(cd "$(dirname "$0")" && pwd)
: "${TMPDIR:=/var/tmp/pcrec-claude/scratch/fmg2/tmp}"
mkdir -p "$TMPDIR"
CF="-std=gnu11 -O1 -g -Wall -Wextra -Werror -fsanitize=address,undefined -fno-sanitize-recover=all"
gcc-16 $CF -I"$here" "$here/selftest.c" "$here/g2_forms_gen.c" "$here/g2_forms_oracle.c" -o "$TMPDIR/forms_selftest" || exit 1
gcc-16 $CF -I"$here" "$here/forms_gen_main.c" "$here/g2_forms_gen.c" "$here/g2_forms_oracle.c" -o "$TMPDIR/forms_gen" || exit 1
timeout 600 "$TMPDIR/forms_selftest" "$@" || exit 1
timeout 600 "$TMPDIR/forms_gen" --quick | timeout 600 "$TMPDIR/forms_selftest" --stream

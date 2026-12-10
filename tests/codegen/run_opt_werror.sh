#!/usr/bin/env bash
# tests/codegen/run_opt_werror.sh — K185's per-PR check: emitted artifacts
# compile clean under `-O2`/`-O3 -Wall -Wextra -Werror`, not only at the
# harness's own -O1.
#
# WHY. Every generated matcher the suite builds is compiled at GENCFLAGS
# (-O1), and gcc's -O2 value ranges and jump threading see paths -O1 does not.
# K185: the seeded scan-edge entry `if (is_stop(s) && !is_dead(s)) goto edge;`
# had a fall-through arm on which `s` IS the dead sentinel, so gcc -O2 followed
# it into the loop-top accept read and refused `accepting[65535]`
# (-Werror=array-bounds), on 15 of 225 `--harness=product` artifacts, while
# every -O1 compile was clean. A consumer builds at -O2.
#
# WHAT IT COMPILES. The witnesses in manifests/opt_werror_witnesses.txt (one
# pattern per line, `--list-source` escapes): the patterns the population
# sweep (`opt_werror_sweep.py` over the whole corpus, docs/dev/lanes/
# k185_report.md) found red on the unfixed tree, one per shape, plus default-
# route controls. Each under four arms (byte, utf8, and both under the
# test-only lever `--harness=product`), `-p rx --features all`, at -O2 and -O3.
#
# [MECH-REACH] Each witness must still REACH the site: its product-byte
# artifact carries a seed table and the seeded scan-edge entry
# (`... is_stop(...) ... goto <m>_scan_edge;   // seeded straight ...`, either
# spelling). A witness that stopped reaching it is a FAIL, never a quiet pass.
#
# Red on the unfixed tree: PCREC_HARNESS=<a pre-K185 pcrec-harness> fails
# every product witness (docs/dev/lanes/k185_report.md has the run).
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
. "$ROOT_DIR/tests/lib/cc_resolve.sh"
. "$ROOT_DIR/tests/lib/gen_timeout.sh"
HARNESS="${PCREC_HARNESS:-$ROOT_DIR/build/pcrec-harness}"
MANIFEST="$SCRIPT_DIR/manifests/opt_werror_witnesses.txt"
WORK="$(mktemp -d)"; trap 'rm -rf "$WORK"' EXIT

pass=0; fail=0
ok()  { printf 'PASS: %s\n' "$1"; pass=$((pass+1)); }
bad() { printf 'FAIL: %s\n' "$1"; fail=$((fail+1)); }

[ -x "$HARNESS" ] || { echo "run_opt_werror: no $HARNESS (make first)"; exit 1; }
n=$(grep -cvE '^(#|$)' "$MANIFEST")
[ "$n" -gt 0 ] || { echo "run_opt_werror: empty manifest $MANIFEST (K35)"; exit 1; }

# --- 1. reach: every witness still emits the seeded scan-edge entry -----------
i=0
while IFS= read -r line; do
    case "$line" in ''|'#'*) continue ;; esac
    i=$((i+1))
    pat=$(printf '%s' "$line" | python3 -I -c 'import sys; sys.path.insert(0, sys.argv[1]); import emit_sweep; sys.stdout.buffer.write(emit_sweep.decode_escape(sys.stdin.read()))' "$ROOT_DIR/scripts")
    if ! pcrec_run "$HARNESS" -p rx --features all --harness=product -o "$WORK/r$i.c" --pattern "$pat" 2>/dev/null; then
        bad "witness '$line' no longer compiles under --harness=product"
        continue
    fi
    if grep -q '_seed_state\[' "$WORK/r$i.c" &&
       grep -qE 'is_stop\([a-z_]+\)( && !rx_[a-z_]+_is_dead\([a-z_]+\))?\) goto rx_[a-z_]+_scan_edge;   // seeded straight' "$WORK/r$i.c"; then
        ok "witness '$line' reaches the seeded scan-edge entry"
    else
        bad "witness '$line' no longer reaches the seeded scan-edge entry (re-aim it from the population sweep)"
    fi
done < "$MANIFEST"
[ "$i" -eq "$n" ] || bad "read $i of $n manifest rows"

# --- 2. the compile: -O2/-O3 -Wall -Wextra -Werror over four arms ------------
out="$WORK/sweep.txt"
CC="$CC" python3 -I "$SCRIPT_DIR/opt_werror_sweep.py" --harness "$HARNESS" \
    --patterns-file "$MANIFEST" --levels=-O2,-O3 --jobs "${PROCS:-4}" --out "$WORK/sw" > "$out" 2>&1
rc=$?
sed 's/^/  /' "$out"
arms=$(grep -c '^# arm .*: emitted' "$out")
case "$rc" in
    0) [ "$arms" -eq 4 ] && ok "$n witnesses x 4 arms compile clean at -O2 and -O3 under -Wall -Wextra -Werror ($CC)" \
                         || bad "the sweep reported $arms of 4 arms" ;;
    1) bad "an artifact fails -O2/-O3 -Werror (FAIL lines above)" ;;
    *) bad "the sweep could not run its population (rc=$rc)" ;;
esac

echo "opt-werror: $pass passed, $fail failed"
[ "$fail" -eq 0 ]

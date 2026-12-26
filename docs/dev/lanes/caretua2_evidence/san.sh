#!/usr/bin/env bash
# san.sh [EVERY] -- run in a copy of the tree: builds pcrec-harness with ASan, LSan and UBSan and compiles every
# EVERY-th pattern of the corpus and the realistic lists, and all generated ones' EVERY-th, under
# --harness=first-run-over in both encodings. Any sanitizer report is a failure (exit code 99).
set -eu
K="${1:-6}"; . tests/lib/lib_srcs.sh
# shellcheck disable=SC2046
nice -n 19 gcc -O1 -g -w -std=gnu11 -Ilib -Isrc -DPCREC_HARNESS -fsanitize=address,undefined -fno-sanitize-recover=undefined \
    -o "$BORROW_OUT/pcrec-harness" cli/main.c $(pcrec_lib_srcs "$PWD")
exec nice -n 19 python3 - "$BORROW_OUT/pcrec-harness" "$K" <<'P'
import os, subprocess, sys
sys.path.insert(0, "docs/dev/lanes/reread_evidence"); import census
from concurrent.futures import ThreadPoolExecutor
exe, k = sys.argv[1], int(sys.argv[2]); bad = 0; over = 0; n = 0
env = dict(os.environ, ASAN_OPTIONS="exitcode=99:detect_leaks=1", UBSAN_OPTIONS="halt_on_error=1:exitcode=99")
pop = [p for p, _ in census.population(None)][::k] + census.WITNESS + [r"[ab]*a[ab]{12}c", r"\p{N}\p{L}\p{Lu}", r"(?:^|x)[ab]*a[ab]{12}c", r"^(?:(?:a|b)*a(?:a|b){20})?$", r"(?<=a{65535})x", r"(?:\p{L}{1,50} ){3}"]
def one(a):
    r = subprocess.run([exe, "--harness=first-run-over", "-p", "rx", "--features", "all", "-e", a[1], "-o", "/dev/null", "--pattern", a[0].encode("latin1")], capture_output=True, env=env)
    return a, r.returncode, r.stderr
with ThreadPoolExecutor(int(os.environ.get("JOBS", "1"))) as ex:
    for a, rc, err in ex.map(one, [(p, e) for e in ("byte", "utf8") for p in pop]):
        n += 1; over += b"FIRSTRUN" in err
        if rc not in (0, 1) or b"Sanitizer" in err or b"runtime error" in err: bad += 1; print("BAD", rc, a, err[-600:])
print("SAN COMPLETE: %d compiles, %d with a second run, %d reports" % (n, over, bad))
sys.exit(1 if bad or not over else 0)
P

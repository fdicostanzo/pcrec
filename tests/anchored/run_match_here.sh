#!/usr/bin/env bash
# tests/anchored/run_match_here.sh -- the match-here entries (`_match`,
# `_match_caps`, `_match_in`) asked at EVERY position of short texts, against
# libpcre2 anchored there: match_api.md 3.2¶1, "a match starting anywhere else
# is not reported".
#
# WHY (K243, 2026-12-23): a split compound's match-here reported a match that
# began further on, and nothing in the tree asked. No .rxt cell reaches
# `_match`; run_anchored_diff.sh compares the unwrapped form alone, against
# another build of pcrec; the split differential (tests/compound) asks at
# every position, but of a hand list with no split whose arms all end at the
# text's end at a bounded length. match_here.py has the populations,
# match_here_drv.c the questions.
#
# MEASURED on the unfixed compiler: 70 of the 1,800 artifacts the pool then
# had were wrong (1,601 cells), the corpus 0: only the generated splits have
# the shape. So `make test` runs the splits whole and every 10th corpus
# pattern. THE WHOLE CORPUS, by hand (about 2 minutes at 3 jobs):
#     EVERY=1 bash tests/anchored/run_match_here.sh
# Under a sanitizer (GENCFLAGS holds -fsanitize) the splits alone run, built
# with those flags: run_anchored_diff.sh carries the corpus there.
# Env: PCREC, CC, GENCFLAGS (read for a sanitizer only), JOBS (default PROCS,
# else procs_default.sh), EVERY (each K-th corpus pattern, default 10),
# ONLY=splits|corpus, KEEP=1.
set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
. "$ROOT_DIR/tests/lib/cc_resolve.sh"
. "$ROOT_DIR/tests/lib/resolve_pcre2.sh"
. "$ROOT_DIR/tests/lib/timeout_bin.sh"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
JOBS="${JOBS:-${PROCS:-$(bash "$ROOT_DIR/tests/lib/procs_default.sh")}}"
[ -x "$PCREC" ] || { echo "FAIL: match-here: no compiler at $PCREC, run \`make\` first" >&2; exit 1; }
[ "${PCRE2_AVAILABLE:-0}" = 1 ] ||
    echo "SKIP: match-here against libpcre2: libpcre2-8 is not available; the artifact's own search is asked instead"
WORKDIR="$(mktemp -d "${TMPDIR:-/tmp}/pcrec-matchhere.XXXXXX")"
[ "${KEEP:-0}" = 1 ] || trap 'rm -rf "$WORKDIR"' EXIT
case "${GENCFLAGS:-}" in *-fsanitize*) ONLY="${ONLY:-splits}" ;; esac
export CC GENCFLAGS PCRE2_AVAILABLE PCRE2_CFLAGS PCRE2_LIBS
# [K37] the wall bound; each compile and each run has its own inside.
"$TIMEOUT_BIN" 3600 python3 "$SCRIPT_DIR/match_here.py" "$PCREC" "$ROOT_DIR" "$WORKDIR" --jobs "$JOBS" \
    --every "${EVERY:-10}" ${ONLY:+--only "$ONLY"}

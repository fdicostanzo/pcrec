#!/usr/bin/env bash
# tests/harness/run.sh — .rxt test runner for pcrec.
#
# Usage: bash tests/harness/run.sh [file-or-dir ...]
#   With no arguments, runs every *.rxt under <repo-root>/tests/, EXCEPT
#   tests/known_fail/ (deferred-bug regressions that are expected to fail —
#   see docs/dev/known_issues.md) and tests/findings/adversarial/,
#   tests/findings/witness/ and tests/findings/golden/ ([FINDINGS] B2's
#   fire/witness analysis bundles and B6's golden analyzer-output fixtures
#   — head-only .rxt-format DATA with no `pattern` block at all, read by
#   `pcrec --analysis`/`-I`, by `run_analyzer_pinned.py`'s byte diff, or not
#   read by pcrec's own parser at all rather than run as test cases). Under
#   `--dump` ONLY (never an ordinary run — see head_only.rxtin's own
#   charter: "a file that runs nothing must not read as a clean pass"), a
#   head-only file whose head DOES parse and carries no `pattern` row is
#   recognised BY DECLARATION, not by this path list (the P-C2 floor below
#   exempts it structurally — [tri86 triage, 2026-09-28], the follow-up
#   findb2tri (8803ab8e) filed, scoped to `--dump` because that is the one
#   mode whose own reason for running does not care whether a file ran
#   zero cases); this path list additionally excludes tests/findings/golden/
#   because five of its eight files use an analyzer-output dialect ("bigram"
#   bundles, a relaxed provenance rule) `pcrec --list-source` does not parse
#   AT ALL today, so declaration alone cannot recognise them even under
#   `--dump` — the P-C2 floor never gets a chance to fire; something else
#   does. Pass such a file explicitly to run it.
#   Arguments may be individual .rxt files or directories (searched
#   recursively for *.rxt).
#
# Env vars:
#   PCREC      path to the pcrec binary   (default: <repo-root>/build/pcrec)
#   RXTFLAGS   EXTRA pcrec flags appended to every compile in this run, for
#              running one corpus over a COMPILER AXIS the .rxt format has no
#              directive for. Empty by default, so a plain run is byte-for-byte
#              unchanged. [DD-14 wave G] added it for `-fno-splice-calls`
#              (design §9.2's `A == B` control: the SPLICE-linked and the
#              LINKAGE-linked artifact must agree on every cell), and it is
#              deliberately a general knob rather than that one flag — the
#              deny family already has five members and each of them is a
#              corpus-wide axis somebody will want to sweep. It is appended
#              LAST so a directive-supplied flag on the same axis wins.
#   RXTVM=1    (K289) THE VM RE-RUN: a block whose search the DFA runs in a VM
#              artifact (`RX_VM_SEARCH "dfa"`), and a DFA artifact with groups,
#              is compiled again with `--engine=vm` and answers the same
#              cases, so a default that moves patterns to the DFA leaves the
#              VM tested on them. Every block run again runs a third time with
#              `-fprefilter` added, because `--engine=vm` alone drops the
#              prefilter and with it the hybrid's own code (a DFA artifact
#              with groups may have been a hybrid before it was a DFA one).
#              All of it is read from the artifact, never listed.
#              `unfiltered=` counts the blocks the VM answers with no prefilter
#              in front (`RX_VM_PREFILTER` not "hybrid"). Its failures join `cases
#              failed` and say `[--engine=vm re-run]`; its passes are counted
#              apart, so `cases passed` keeps its meaning. `make test-corpus`
#              sets it; docs/testing.md, "The VM re-run".
#   RXTROUTE   ([DD-14.FB]) the INITIAL entry route for every block in this
#              run, overridden per block by a `frames-buffer=` directive.
#              Same spelling as that directive: default | null | <n> |
#              <frames>,<trail>. Empty (the default) means `default`, so a
#              plain run is byte-for-byte unchanged. `RXTROUTE=null` is the
#              interesting one: spec §10.3 defines a NULL descriptor to be
#              EXACTLY the un-suffixed call, so re-running any corpus under it
#              must reproduce that corpus's results cell for cell across a
#              whole spread of patterns — [DD-14.FB]'s NULL-equivalence cell,
#              as a corpus-wide axis rather than a handful of hand-picked
#              blocks. A numeric RXTROUTE is a blunter instrument (a capacity
#              that suits one block will starve another) and is offered for
#              symmetry, not because a sweep wants it.
#   CC         C compiler                 (default: gcc)
#   GENCFLAGS  flags for compiling generated code
#              (default: -O1 -std=gnu11 -Wall -Wextra -Werror)
#   LINTGEN=1  (SAN-1) ride this compile pass with gcc -fanalyzer on every
#              generated matcher — the compilee-axis half of `make lint`,
#              opt-in so a plain `make test` is byte-for-byte unchanged.
#              Findings surface the same way any other GENCFLAGS warning
#              does: -Werror is already in the default GENCFLAGS, so an
#              analyzer finding fails the compile loudly. See docs/testing.md
#              "Sanitizer + lint battery" for the shape survey that found
#              zero analyzer findings/false positives before this was wired.
#   CLANGGEN=1 ([CC-CLANG]) ride this SAME compile pass with clang as the
#              COMPILEE axis instead of gcc — the SAN-1 LINTGEN shape one
#              compiler over: opt-in, writes nothing to build/ (pcrec itself
#              stays gcc-built, D2), and a plain `make test` is byte-for-byte
#              unchanged. Only takes effect when CC is not already set
#              explicitly (an explicit CC always wins). See docs/testing.md
#              "Sanitizer + lint battery" for the probe this rides.
#   HARNESS_BATCH=N  ([TT-4M] STEP 2c, docs/design/tt4m_harness_batching.md)
#              opt-in BATCHED compilation+dispatch: instead of one gcc
#              invocation per pattern block, fixed-N chunks of consecutive
#              ELIGIBLE `pattern` blocks (within one FILE's own parse — never
#              across files) are compiled together into ONE gcc invocation
#              (N pcrec-emitted `.c` sources plus a generated `dispatch.c`
#              selector, each its own translation unit) producing ONE
#              executable, dispatched by an integer index per case instead
#              of one executable per pattern. Unset or 0 (the default) is
#              today's per-pattern path, BYTE-FOR-BYTE UNCHANGED — a
#              stranger's `make test` must not change shape underneath them.
#              THREE kinds of block are batching-INELIGIBLE and compile/run
#              through the unchanged per-pattern path regardless of
#              HARNESS_BATCH: a `perr` block (never reaches gcc at all), an
#              H11 target block (`--source --target` is a different pcrec
#              invocation from the one that would join a batch), and any
#              block carrying a routed cell (a `frames-buffer=` directive, or
#              a non-`default` `RXTROUTE` floor — this landing's dispatch.c
#              only reproduces the DEFAULT route). Every case's printed
#              line, exit code, timeout wrapping and FAIL-line attribution
#              are IDENTICAL to the unbatched path; the only observable
#              difference is speed. Each batch member's own `-c` sub-compile
#              (and the batch's one link) runs under the SAME unscaled D45
#              per-pattern budget (`tests/lib/gen_timeout.sh`) every other
#              compile in the tree already uses — a batch is not diluted N-
#              fold — with an N-scaled WALL BACKSTOP around the whole
#              sequence as a rarely-firing outer bound. `SIZELOG` rows stay
#              EXACT per pattern under batching (the per-member `-c`
#              sub-compile is what is timed). A batch member whose own `-c`
#              compile fails is dropped from the batch's link and reported
#              exactly as an unbatched compile failure would be; the batch
#              relinks without it. See tests/harness/dispatch_gen.sh and
#              docs/testing.md's "HARNESS_BATCH" section for the full design.
#   KEEP=1     keep the temp working directory instead of deleting it
#   VERBOSE=1  print a line for every passing case, not just failures
#   PROCS=N    run N .rxt FILES concurrently (default 1 — serial, unchanged).
#              Each file runs in its own re-invocation of this script with its
#              own temp dir; the parent aggregates the per-file summaries and
#              HARD-FAILS if any worker vanished without one (a lost worker
#              must never read as a pass). Summary line format is identical in
#              both modes — tests/mech greps it. On this box prefer
#              TMPDIR=/var/tmp at higher PROCS: /tmp is a quota'd tmpfs.
#   RXTDUMP    ([CHK-2], tests/axes/run_axes.sh) path to a file that
#              receives ONE LINE PER CASE OUTCOME. Two producers: every case
#              whose test binary actually ran (every case that reaches the
#              `out=` assignment below — match/nomatch/gu/timeout/crash all
#              produce a line), AND — since the manager's 2026-08-26
#              finding — every case whose BLOCK failed to COMPILE (pcrec
#              itself refused the pattern), which now produces a line too,
#              with a sentinel `trc` field of `REFUSED` and `<out>` carrying
#              pcrec's own diagnostic text (flattened to one line). Without
#              this second producer, a consumer had NO way to tell "pcrec
#              refused this pattern, here is why" apart from "this case's
#              key is silently absent" — indistinguishable from any other
#              cause of absence, which is exactly what let a documented,
#              expected refusal population (e.g. --harness=no-counter's replication
#              cap) read as an undifferentiated, unexplained LOST count. A
#              THIRD producer ([PFFIX], `dump_ccfail`): a case whose block's
#              GENERATED C fails to compile or link under $CC writes a line
#              with the sentinel `trc` `CCFAIL` and `<out>` the compiler's
#              first error line, flattened the same way; before it such a
#              case wrote nothing and read as an unnamed LOST. Empty (the
#              default) means no dump, so a plain run
#              is byte-for-byte unchanged; this is the "ONE env var in the
#              house style" tests/axes/CLAUDE.md's brief asked for rather
#              than a new directive, the same shape RXTFLAGS/RXTROUTE took.
#              Format, tab-separated: `<file>\t<line>\t<kind>\t<route>\t
#              <trc>\t<out>` where <out> has its own embedded tabs/newlines
#              impossible by construction (subjects and driver output are
#              single .rxt lines with C-style backslash escapes, never raw
#              control bytes — tests/harness/driver.c's decode()). `<out>`
#              for a REFUSED line is the one exception (pcrec's own
#              diagnostic, not driver output) and is flattened for exactly
#              this reason. The KEY a
#              consumer diffs two dumps by is `<file>\t<line>`: it is unique
#              within one run because .rxt cases are one per source line, and
#              a case that compiled under one RXTFLAGS axis and NOT under
#              another shows up with the SAME key in both dumps but a
#              `trc=REFUSED` value on the axis side that failed to compile
#              (rather than a missing key — the whole point of the REFUSED
#              producer above), which is exactly the "this axis changed what
#              refuses to compile, and here is why" signal a pass/fail COUNT
#              comparison would hide (two
#              runs can have equal fail counts while disagreeing on which
#              cases passed). Under PROCS>1 each worker gets its own dump
#              path (`$RXTDUMP.$idx`, threaded through the same re-invocation
#              env block RXTFLAGS/RXTROUTE already ride) and the parent cats
#              them together, in `files[]` order, once every worker has
#              reported — so `RXTDUMP=x PROCS=4` and `RXTDUMP=x PROCS=1`
#              produce the same LINE SET (order may differ across files,
#              never across PROCS values within one file, since one file is
#              always one worker) — a consumer that diffs by key rather than
#              by line position is unaffected either way.
#
# See docs/spec/rxt_format.md for the .rxt format and driver protocol (the
# contract, [SPEC-1.6]); docs/testing.md for runtimes, batteries and history.

set -u

# [K35, ruled by Frank at the [DD-14] close, 2026-08-25] THE GENERAL FIX:
# NO SCRIPT BELOW THIS ONE INHERITS THE AMBIENT LOCALE. Under `en_US.UTF-8`
# `sort` collates at a level that treats punctuation as IGNORABLE, so for a
# corpus of REGEXES `a{0,0}b` and `(a){0,0}b` compare EQUAL and `sort -u`
# silently drops one — and the survivor is the spelling WITHOUT punctuation,
# i.e. the STRUCTURED half of every collision is what is lost. MEASURED on
# this tree 2026-08-25: the corpus pattern extraction yields 1,784 patterns
# in the ambient locale and 2,758 under LC_ALL=C, a 35% silent shrink.
# K35's own history is why this is here and not only at each site: the
# hazard was written down at tests/cli/run_cli_tests.sh:786 and then recurred
# five times, because a lesson recorded in one file does not reach the next
# author. Every site is ALSO guarded individually (belt and braces — a script
# run directly from a Makefile recipe never passes through here), and
# run_codegen_tests.sh carries a structural check that greps for an
# unguarded `sort` in any tests/**/run_*.sh and fails naming it.
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
export LC_ALL=C

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"

# D45: ONE shared generated-code compile budget for the whole tree.
. "$ROOT_DIR/tests/lib/gen_timeout.sh"
RUN_SECS="$(gen_run_secs)"   # per-cell matcher-run budget; see the run site

# [ART-SIZE.1b] the artifact-size log's comment-stripped byte counter —
# see that file's own header for why a flat scan agrees with the census's
# depth-aware classifier byte for byte.
. "$ROOT_DIR/tests/lib/size_count.sh"

# [MACPORT] a bash-3.2-safe declare -A shim (this box's own /bin/bash has
# no associative arrays at all) — see its own header. file_fail_count/
# features_seen/declared_names below are all string-keyed (filenames,
# feature-set text, block names), the one shape scripts/safekill's own
# fix (declare -a under a bash-version guard) cannot cover.
. "$ROOT_DIR/tests/lib/assoc.sh"

# [MACPORT] a real load1 reading on a box with no /proc (used by the
# SIZELOG timing line below) instead of a silent zero.
. "$ROOT_DIR/tests/lib/loadavg.sh"

# [TT-4M] STEP 2c HARNESS_BATCH's dispatch.c generator (gen_dispatch_c) —
# see that file's own header. Sourced unconditionally (cheap: one function
# definition) so a plain run with HARNESS_BATCH unset pays nothing beyond
# the source itself, same shape as every other tests/lib/*.sh source above.
. "$SCRIPT_DIR/dispatch_gen.sh"

PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
# [CC-CLANG] CLANGGEN=1 defaults the COMPILEE axis to clang, same shape as
# LINTGEN's -fanalyzer append: opt-in, and an explicit CC always wins.
CC="${CC:-}"
if [ -z "$CC" ]; then
    if [ "${CLANGGEN:-0}" = "1" ]; then
        CC="clang"
    else
        # [MACPORT] resolve a real GNU gcc — bare `gcc` on macOS is Apple
        # clang wearing gcc's name, which rejects emitted GNU/C23 shapes
        # (label-then-declaration) under this file's -Werror GENCFLAGS.
        # tests/lib/cc_resolve.sh is the ONE implementation (the
        # run_codegen_tests.sh shape); no-op on Linux and under explicit CC.
        . "$ROOT_DIR/tests/lib/cc_resolve.sh"
    fi
fi
GENCFLAGS="${GENCFLAGS:--O1 -std=gnu11 -Wall -Wextra -Werror}"
if [ "${LINTGEN:-0}" = "1" ]; then GENCFLAGS="$GENCFLAGS -fanalyzer"; fi
RXTFLAGS="${RXTFLAGS:-}"
RXTROUTE="${RXTROUTE:-}"
RXTVM="${RXTVM:-0}"
case "$RXTVM" in (0|1) ;; (*) echo "run.sh: RXTVM must be 0 or 1, got '$RXTVM'" >&2; exit 2;; esac
RXTDUMP="${RXTDUMP:-}"
# a stale dump from a previous run must never silently grow — this run's
# lines are the whole content, so start empty when a path is given (the
# PROCS>1 branch below writes to per-worker paths instead and cats them
# here fresh; the serial path below appends to this same truncated file).
[ -n "$RXTDUMP" ] && : > "$RXTDUMP"
# [ART-SIZE.1b] SIZELOG — same shape as RXTDUMP immediately above (per-
# worker path under PROCS>1, parent cats them back together in files[]
# order once every worker reports): when set, one TSV row is appended per
# SUCCESSFUL corpus compile at the existing gen_cc call site — riding that
# compile rather than adding one (docs/dev/plan.md [ART-SIZE.1b]'s "zero
# cost" charter). Empty (the default) means no rows are ever computed or
# written, so a plain run pays nothing and is byte-for-byte unchanged; see
# tests/size/CLAUDE.md for the row format and tests/size/run_size_log.sh
# for the wrapper that turns a run's rows into the stable, diffable log.
SIZELOG="${SIZELOG:-}"
[ -n "$SIZELOG" ] && : > "$SIZELOG"
KEEP="${KEEP:-0}"
VERBOSE="${VERBOSE:-0}"
PROCS="${PROCS:-1}"
case "$PROCS" in (''|*[!0-9]*) echo "run.sh: PROCS must be a positive integer, got '$PROCS'" >&2; exit 2;; esac
[ "$PROCS" -ge 1 ] || { echo "run.sh: PROCS must be >= 1, got '$PROCS'" >&2; exit 2; }
# [TT-4M] STEP 2c — HARNESS_BATCH=N (0/unset = today's per-pattern path,
# byte-for-byte unchanged; see the header comment above for the full design).
HARNESS_BATCH="${HARNESS_BATCH:-0}"
case "$HARNESS_BATCH" in (''|*[!0-9]*) echo "run.sh: HARNESS_BATCH must be a non-negative integer, got '$HARNESS_BATCH'" >&2; exit 2;; esac

WORKDIR="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"
cleanup() {
    if [ "$KEEP" = "1" ]; then
        echo "run.sh: KEEP=1, temp dir preserved: $WORKDIR" >&2
    else
        rm -rf "$WORKDIR"
    fi
}
trap cleanup EXIT

# ---- collect .rxt files -------------------------------------------------

# [DD-13b.W1.1] `--dump` — LEG B of the C1 parse differential (w1_impl
# §3.1). It PARSES the named files and prints one TSV row per pattern
# block and per expectation case, and COMPILES NOTHING: the point is to
# expose what THIS parser understood, so a third parser (pcrec's
# `--list-source`, leg A) and a fourth (verify_rxt.py `--dump`, leg C)
# can be compared against it byte for byte.
#
# IT IS FED BY flush_block AND NOT BY THE ARM CHAIN, deliberately. The
# arms are inside the hash-pinned region, and threading an emit call
# through each of them would move the pin on every arm at once — the
# protection would be spent on the change that installed the dump. Every
# fact a row carries is already in flush_block's own per-block state, so
# the dump reads what the parse produced rather than re-deriving it.
#
# It is invoked through the ARGUMENT branch below, never the no-argument
# one: the default branch excludes tests/known_fail/ and yields 178 files,
# while C1's population is all 179. The two run the same script over
# different populations on purpose (§3.0).
# a head-bearing file with NO `pattern` row: every line is head, so the
# body loop starts past the end. Larger than any .rxt file's line count
# (the corpus's longest is four figures) and it is compared with -le, so
# it is a skip-everything sentinel rather than a magic line number.
RXT_SKIP_WHOLE_FILE=1000000000

RXT_DUMP=0
if [ $# -gt 0 ] && [ "$1" = "--dump" ]; then
    RXT_DUMP=1
    shift
    # serial, so the row order is the file order the caller gave and a
    # differential can compare streams rather than sorted multisets
    PROCS=1
    if [ $# -eq 0 ]; then
        echo "run.sh: --dump needs at least one file or directory" >&2
        exit 2
    fi
fi

files=()
# [DD-13b.W23.3a] files reaching files[] via a BARE argv token rather than
# a `find` walk (a directory argument still walks — only the "else" branch
# below is a NAME). §2.11 rule 6's "named, absorbed into <entry>" report
# applies only to these; a file `find` turned up that also happens to be
# someone's include target is subtracted with no message at all, because
# nobody asked for it by name.
named_files=()
if [ $# -eq 0 ]; then
    while IFS= read -r f; do files+=("$f"); done \
        < <(find "$ROOT_DIR/tests" -name '*.rxt' \
                 -not -path "*/known_fail/*" \
                 -not -path "*/findings/adversarial/*" \
                 -not -path "*/findings/witness/*" \
                 -not -path "*/findings/golden/*" | LC_ALL=C sort)
else
    for arg in "$@"; do
        if [ -d "$arg" ]; then
            while IFS= read -r f; do files+=("$f"); done \
                < <(find "$arg" -name '*.rxt' | LC_ALL=C sort)
        else
            files+=("$arg")
            named_files+=("$arg")
        fi
    done
fi
# [CORPUS-PIN-REGEN] RXT_LIST_POPULATION=1: print the files this run discovered and stop. tests/rxtsource's measure
# mode reads run.sh's OWN population here (an independent source for the RUNSH_* pins), instead of deriving it.
if [ -n "${RXT_LIST_POPULATION:-}" ]; then
    printf '%s\n' "${files[@]}"
    exit 0
fi

# ---- [DD-13b.W23.3a] include DISCOVERY: entry-set subtraction -------------
#
# `docs/design/dd13_format/w23_impl.md` §1.10.2 rule 3: "an entry file is
# a discovered file that is not included by any [other] entry in the run."
# `include` is head-scoped — it can only appear before the first `pattern`
# line — so only a file whose own head differs from a bare `pattern`
# opener can possibly name one, which is the SAME cheap probe the per-file
# loop below runs (`rxt_head_probe`, factored out so the two cannot
# silently disagree about what "head-bearing" means).
#
# THIS MUST RUN ONCE, OVER THE WHOLE DISCOVERED SET, BEFORE EITHER
# DISPATCH BRANCH. A PROCS>1 worker is re-invoked with ONLY its own single
# file as "$@" (line ~347 below) and cannot rebuild this picture from
# inside its own re-invocation — which is also why running this pass a
# second time, inside a worker, over its own one-element files[] is
# harmless: with nothing else in scope to compare against, it subtracts
# nothing, which is the correct answer for a file the parent has already
# confirmed is an entry.
#
# MEASURED FREE for the corpus: 0 of the discovered files are head-bearing
# today, so this block calls pcrec zero times and the whole pass is one
# empty loop.
# rxt_is_opener TOKEN: true iff TOKEN opens a pattern block. THE ONE HOME of
# "which first tokens mean this file has NO head" (docs/spec/rxt_format.md:
# the head ends at the first BLOCK OPENER; `rxt_schema.def` gives
# `opens_group` to exactly `pattern` and `pattern-esc`). Every head test in
# this script goes through it [K76]: comparing against the literal `pattern`
# read a file whose first block is `pattern-esc` as head-bearing.
rxt_is_opener() {
    case $1 in (pattern|pattern-esc) return 0 ;; esac
    return 1
}
rxt_head_probe() {
    # rxt_head_probe FILE -> stdout: the first token of the first
    # non-comment, non-blank line, or empty for a file with no content.
    local f="$1" pl
    while IFS= read -r pl || [ -n "$pl" ]; do
        case $pl in ('#'*) continue ;; esac
        case $pl in (*[![:space:]]*) ;; (*) continue ;; esac
        printf '%s' "${pl%%[[:space:]]*}"
        return 0
    done < "$f"
    printf ''
}
assoc_new rxt_lsrc_cache
assoc_new rxt_lsrc_fail
# rxt_list_source_cached FILE -> sets RXT_LS_OUT (global) to pcrec
# --list-source's output, cached by resolved path so no file's head is
# parsed twice in one run.sh process (entry-set discovery below and
# closure expansion further down both want it). Nonzero return, RXT_LS_OUT
# carries pcrec's own diagnostic text on failure too — [tri86 triage,
# 2026-09-28]: a FAILURE is cached the same as a success (`rxt_lsrc_fail`
# is the failure half of the same key space), which used to be false ("...
# unset/stale on failure" was this comment's own prior claim) and cost a
# genuinely-unparseable head-bearing file FOUR real `pcrec --list-source`
# invocations per run.sh process instead of one — the three callers below
# each missing the cache in turn, plus the main per-file loop's own
# now-removed second call for the diagnostic text this cache carries
# just as well. MEASURED: tests/rxtsource's own C0a ("the two sources
# disagree") went 39-calls-for-24-head-bearing-files to 24-for-24 the
# moment a real failing-head population existed to expose it
# ([FINDINGS] B6's five `tests/findings/golden/*.rxt` fixtures, written
# ahead of the "bigram" bundle directive and a relaxed provenance rule
# neither of which has landed in `pcrec --list-source` yet).
#
# A GLOBAL OUT-VARIABLE, DELIBERATELY NOT A `$(...)` RETURN: command
# substitution forks a subshell, and `assoc_set`'s write into that
# subshell's copy of the cache array is invisible the instant the
# subshell exits — the cache would silently cache NOTHING and every
# caller would re-invoke pcrec, which is exactly what the first version
# of this function did (found live: `tests/rxtsource`'s own "--list-source
# called exactly once" checks went from 1 to 3, `head`/`sem10`).
# rxt_realpath FILE -> stdout: an absolute, symlink-resolved path,
# matching `realpath(3)` — which is what `src/parse/rxt_source.c`'s own
# `include`-resolution uses for the `name` column this file's keys must
# agree with (§1.10.2 rule 2). NOT `cd "$(dirname "$f")" && pwd`: plain
# `pwd` is LOGICAL (it does not resolve a symlinked ancestor directory —
# `/tmp` on this very box is `/private/tmp`), so that idiom's "resolved"
# path silently disagreed with pcrec's real one and every include-target
# lookup against it missed. `realpath` is present on both this box and
# Linux's coreutils; the `cd`+`pwd` form is the fallback for a box with
# neither, on the same "degrades, never hard-fails" precedent
# tests/lib/cc_resolve.sh and friends already use.
rxt_realpath() {
    if command -v realpath >/dev/null 2>&1; then
        realpath "$1"
    else
        printf '%s/%s\n' "$(cd "$(dirname "$1")" 2>/dev/null && pwd -P)" "$(basename "$1")"
    fi
}
RXT_LS_OUT=""
rxt_list_source_cached() {
    local f="$1" key
    key="$(rxt_realpath "$f")"
    if assoc_has rxt_lsrc_cache "$key"; then
        RXT_LS_OUT="$(assoc_get rxt_lsrc_cache "$key")"
        assoc_has rxt_lsrc_fail "$key" && return 1
        return 0
    fi
    if ! RXT_LS_OUT="$(pcrec_run "$PCREC" --list-source "$f" 2>&1)"; then
        assoc_set rxt_lsrc_cache "$key" "$RXT_LS_OUT"
        assoc_set rxt_lsrc_fail "$key" 1
        return 1
    fi
    assoc_set rxt_lsrc_cache "$key" "$RXT_LS_OUT"
    return 0
}
if [ "${#files[@]}" -gt 0 ]; then
    assoc_new rxt_include_target      # resolved include target -> includer
    for _rxt_f in "${files[@]}"; do
        _rxt_probe="$(rxt_head_probe "$_rxt_f")"
        [ -n "$_rxt_probe" ] && ! rxt_is_opener "$_rxt_probe" || continue
        rxt_list_source_cached "$_rxt_f" || continue
        _rxt_ls="$RXT_LS_OUT"
        while IFS=$'\t' read -r _rxt_k _rxt_l _rxt_n _rxt_v _rxt_rest; do
            [ "$_rxt_k" = "include" ] || continue
            [ -n "$_rxt_n" ] || continue    # unresolved: pcrec already refused
                                             # the CALL above; nothing to union
            assoc_has rxt_include_target "$_rxt_n" \
                || assoc_set rxt_include_target "$_rxt_n" "$_rxt_f"
        done < <(printf '%s\n' "$_rxt_ls" | LC_ALL=C grep -v '^#')
    done

    _rxt_kept=()
    for _rxt_f in "${files[@]}"; do
        _rxt_rp="$(rxt_realpath "$_rxt_f")"
        if assoc_has rxt_include_target "$_rxt_rp"; then
            _rxt_by="$(assoc_get rxt_include_target "$_rxt_rp")"
            for _rxt_nf in "${named_files[@]:-}"; do
                if [ "$_rxt_nf" = "$_rxt_f" ]; then
                    echo "$_rxt_f: named, absorbed into $_rxt_by" >&2
                    break
                fi
            done
            continue
        fi
        _rxt_kept+=("$_rxt_f")
    done
    files=("${_rxt_kept[@]}")
fi

# ---- parallel dispatch (PROCS > 1): one worker per FILE ---------------------
#
# Each worker is this same script, PROCS=1, one file, its own WORKDIR; stdout
# and stderr go to per-worker files replayed IN files[] ORDER after the wait,
# so the parallel output is deterministic and diffable. The parent judges a
# worker ONLY by its printed summary (never by exit code alone): a worker
# whose output lacks the "cases passed:" line is a HARD failure — the
# lost-worker-reads-as-pass shape is the one this block must never have.

if [ "$PROCS" -gt 1 ] && [ "${#files[@]}" -gt 1 ]; then
    pardir="$WORKDIR/par"
    mkdir -p "$pardir"

    running=0
    idx=0
    # [MACPORT] FIFO throttling, not a true "whichever finishes first" pool
    # (`wait -n` is bash 4.3+ and silently no-ops — invalid-option error
    # swallowed by `|| true`, `running` decremented anyway — on this box's
    # bash 3.2, which never actually caps concurrency). `pids[0]` is always
    # the OLDEST still-tracked worker, so waiting on it specifically is
    # portable back to bash 3.0 at the cost of occasionally waiting a
    # little past the first-to-finish when jobs complete out of order —
    # tests/lib/run_san_group.sh's own header note on the identical idiom.
    pids=()
    for f in "${files[@]}"; do
        idx=$((idx + 1))
        # RXTDUMP: each worker gets its OWN path ($RXTDUMP.$idx) — the
        # worker's own top-of-script "[ -n "$RXTDUMP" ] && : > "$RXTDUMP""
        # truncate would otherwise race every other worker on one shared
        # path. Empty when RXTDUMP itself is empty, so an ordinary parallel
        # run threads nothing new.
        w_rxtdump=""
        [ -n "$RXTDUMP" ] && w_rxtdump="$RXTDUMP.$idx"
        # [ART-SIZE.1b] SIZELOG: identical per-worker-path shape to RXTDUMP
        # just above, for the identical reason (a shared path would race
        # every worker's own truncate-then-append against its siblings).
        w_sizelog=""
        [ -n "$SIZELOG" ] && w_sizelog="$SIZELOG.$idx"
        PROCS=1 PCREC="$PCREC" CC="$CC" GENCFLAGS="$GENCFLAGS" \
            RXTFLAGS="$RXTFLAGS" RXTROUTE="$RXTROUTE" RXTDUMP="$w_rxtdump" \
            SIZELOG="$w_sizelog" HARNESS_BATCH="$HARNESS_BATCH" RXTVM="$RXTVM" \
            KEEP="$KEEP" VERBOSE="$VERBOSE" \
            bash "${BASH_SOURCE[0]}" "$f" \
            > "$pardir/$idx.out" 2> "$pardir/$idx.err" &
        pids+=("$!")
        running=$((running + 1))
        if [ "$running" -ge "$PROCS" ]; then
            wait "${pids[0]}" 2>/dev/null || true
            pids=("${pids[@]:1}")
            running=$((running - 1))
        fi
    done
    wait

    total_pass=0
    total_fail=0
    total_cfail=0
    total_pending=0
    total_sizelog=0
    total_under_skips=0
    total_oracle_skips=0
    total_fragments=0
    vm_blocks=0 vm_already=0 vm_plain=0 vm_hybrids=0 vm_unfiltered=0 vm_refused=0 vm_pass=0
    summaries=0
    fail_files=()

    idx=0
    for f in "${files[@]}"; do
        idx=$((idx + 1))
        # replay the worker's failure detail and any harness notes, in order
        cat "$pardir/$idx.err" >&2
        # RXTDUMP: append this worker's per-file dump into the merged path,
        # IN files[] ORDER (the same order the .err replay above uses) — so
        # two runs of the same file list produce the SAME LINE SET regardless
        # of which worker finished first; a consumer diffing by "file:line"
        # key is unaffected by any residual within-file order difference.
        if [ -n "$RXTDUMP" ] && [ -f "$RXTDUMP.$idx" ]; then
            cat "$RXTDUMP.$idx" >> "$RXTDUMP"
            rm -f "$RXTDUMP.$idx"
        fi
        # [ART-SIZE.1b] SIZELOG: same append-in-files[]-order shape.
        if [ -n "$SIZELOG" ] && [ -f "$SIZELOG.$idx" ]; then
            cat "$SIZELOG.$idx" >> "$SIZELOG"
            rm -f "$SIZELOG.$idx"
        fi
        p="$(grep -m1 '^cases passed:' "$pardir/$idx.out" | grep -oE '[0-9]+')"
        x="$(grep -m1 '^cases failed:' "$pardir/$idx.out" | grep -oE '[0-9]+')"
        c="$(grep -m1 '^pattern-compile failures (distinct):' "$pardir/$idx.out" | grep -oE '[0-9]+$')"
        gp="$(grep -m1 '^group cases pending-vm:' "$pardir/$idx.out" | grep -oE '[0-9]+$')"
        sl="$(grep -m1 '^size-log rows:' "$pardir/$idx.out" | grep -oE '[0-9]+$')"
        us="$(grep -m1 '^under expectations skipped:' "$pardir/$idx.out" | grep -oE '[0-9]+$')"
        os_="$(grep -m1 '^oracle declarations skipped:' "$pardir/$idx.out" | grep -oE '[0-9]+$')"
        # [DD-13b.W23.3a] one worker == one ENTRY by construction (the
        # subtraction pass ran before this dispatch loop, so files[] here
        # is entries-only) — its own fragment count is the only one of the
        # two new numbers a worker can answer; "entry files" is just
        # ${#files[@]} below, no summing needed.
        fr="$(grep -m1 '^fragments spliced:' "$pardir/$idx.out" | grep -oE '[0-9]+$')"
        if [ -z "$p" ] || [ -z "$x" ]; then
            echo "$f: HARNESS FAILURE: worker produced no summary (crashed or was killed) — counting as failed" >&2
            total_fail=$((total_fail + 1))
            fail_files+=("$f: worker lost")
            continue
        fi
        if [ "$RXTVM" = 1 ]; then
            vm_line="$(grep -m1 '^vm re-run: ' "$pardir/$idx.out")"
            if [[ "$vm_line" =~ ^vm\ re-run:\ blocks=([0-9]+)\ on-vm=([0-9]+)\ plain-dfa=([0-9]+)\ hybrid=([0-9]+)\ unfiltered=([0-9]+)\ no-vm=([0-9]+)\ cases\ passed=([0-9]+)$ ]]; then
                vm_blocks=$((vm_blocks + BASH_REMATCH[1])) vm_already=$((vm_already + BASH_REMATCH[2]))
                vm_plain=$((vm_plain + BASH_REMATCH[3])) vm_hybrids=$((vm_hybrids + BASH_REMATCH[4]))
                vm_unfiltered=$((vm_unfiltered + BASH_REMATCH[5])) vm_refused=$((vm_refused + BASH_REMATCH[6]))
                vm_pass=$((vm_pass + BASH_REMATCH[7]))
            else
                echo "$f: HARNESS FAILURE: worker printed no 'vm re-run:' line — counting as failed" >&2
                total_fail=$((total_fail + 1))
                fail_files+=("$f: no vm re-run line")
            fi
        fi
        summaries=$((summaries + 1))
        total_pass=$((total_pass + p))
        total_fail=$((total_fail + x))
        total_cfail=$((total_cfail + ${c:-0}))
        total_pending=$((total_pending + ${gp:-0}))
        total_sizelog=$((total_sizelog + ${sl:-0}))
        total_under_skips=$((total_under_skips + ${us:-0}))
        total_oracle_skips=$((total_oracle_skips + ${os_:-0}))
        total_fragments=$((total_fragments + ${fr:-0}))
        [ "$x" -gt 0 ] && fail_files+=("$f: $x")
    done

    echo
    echo "== Summary =="
    echo "cases passed: $total_pass"
    echo "cases failed: $total_fail"
    if [ ${#fail_files[@]} -gt 0 ]; then
        echo "failures by file:"
        for line in "${fail_files[@]}"; do echo "  $line"; done | LC_ALL=C sort
    fi
    echo "pattern-compile failures (distinct): $total_cfail"
    echo "group cases pending-vm: $total_pending"
    [ -n "$SIZELOG" ] && echo "size-log rows: $total_sizelog"
    echo "under expectations skipped: $total_under_skips"
    echo "oracle declarations skipped: $total_oracle_skips"
    # [DD-13b.W23.3a] §2.11 rule 2's two closure numbers. "entry files" is
    # ${#files[@]} directly — subtraction ran BEFORE this dispatch loop, so
    # one worker IS one entry, and no per-worker sum could say it better
    # than the count this parent already has.
    echo "entry files: ${#files[@]}"
    echo "fragments spliced: $total_fragments"
    [ "$RXTVM" = 1 ] && echo "vm re-run: blocks=$vm_blocks on-vm=$vm_already plain-dfa=$vm_plain hybrid=$vm_hybrids unfiltered=$vm_unfiltered no-vm=$vm_refused cases passed=$vm_pass"
    echo "parallel: $summaries of ${#files[@]} file workers reported (PROCS=$PROCS)"

    if [ "$summaries" -ne "${#files[@]}" ]; then
        echo "run.sh: HARD FAILURE: $((${#files[@]} - summaries)) worker(s) vanished without a summary" >&2
        exit 1
    fi
    if [ $((total_pass + total_fail)) -eq 0 ]; then
        echo "run.sh: NO CASES RUN — corpus missing or fully unparseable" >&2
        exit 1
    fi
    [ "$total_fail" -eq 0 ] && exit 0
    exit 1
fi

# ---- result tracking ------------------------------------------------------

total_pass=0
total_fail=0
total_pending=0        # [M4.5a] 'gp' (pending-VM) capture-group cases: out of
                        # the artifact's RX_NCAPS range, population-accounted
                        # separately from pass/fail — not skipped silently
# [DD-13b.W23.3] the two COUNTED, LABELLED SKIPS the W23 productions add.
# Both are printed unconditionally, which is the point of counting them: a
# population nobody counts is not a population (AR-3), and a file whose
# expectations are all convention-qualified must read as "0 cases, N
# under-skips" rather than as a file that quietly tested nothing.
total_under_skips=0
total_oracle_skips=0
total_sizelog=0         # [ART-SIZE.1b] SIZELOG rows actually written — read
                        # back by the PROCS>1 aggregation above and by
                        # tests/size/run_size_log.sh's own header stamp.
# (K289) the VM re-run (RXTVM=1, `vm_rerun`)
vm_blocks=0             # blocks it ran
vm_already=0            # blocks whose own search runs the VM: not run again
vm_plain=0              # DFA blocks without groups: not run again
vm_refused=0            # blocks with groups the VM cannot run, by the compiler's own refusal (`&`): not run again
vm_hybrids=0            # blocks run a third time, as a hybrid
vm_unfiltered=0         # blocks the VM answered with no prefilter in front
vm_pass=0               # checks passed
vm_tag=""               # non-empty exactly while vm_rerun runs cases
assoc_new file_fail_count
assoc_new features_seen
compile_fail_set=()   # distinct "file:line" pattern-compile failures
block_counter=0

# [TT-4M] STEP 2c HARNESS_BATCH state. batch_dir_seq names each batch's own
# directory under $WORKDIR. The bm_* arrays and batch_n/batch_bdir are reset
# per FILE (batches never cross files) at the top of the per-file loop below.
batch_dir_seq=0

# [AXBATCH FIX] 2026-09-10: batch member prefixes are EXACTLY 2 CHARACTERS,
# the same length as the harness's own unbatched `-p rx`. This landed
# because the ORIGINAL 8-character `hbNNNNNN` scheme (batch_seq, a RUN-WIDE
# counter, zero-padded to 6 digits) is not merely a cosmetic choice: the
# emitted-bytes REFUSAL CAP (`PCREC_MAX_EMIT_BYTES`) measures real source
# bytes, and the artifact's own identifiers repeat the `-p` prefix at every
# occurrence — a longer prefix genuinely inflates the byte count, exactly as
# it would for any user's own `-p` choice. Found live (lane axbatch,
# `docs/dev/lanes/axbatch_report.md`): `tests/utf8/axis12_scripts.rxt`'s
# `\P{Unknown}` sits within ~70 bytes of the 1,000,000-byte cap under `rx`
# (2 chars) and REFUSES under `hbNNNNNN` (8 chars) — a batching-caused
# compile-verdict change on the DEFAULT axis, no RXTFLAGS involved. The
# general fix restores BYTE-LENGTH PARITY with the unbatched path rather
# than special-casing this one pattern (K35/general-mechanisms convention):
# uniqueness is needed only WITHIN one batch's own link (each batch is a
# separate executable), so a 2-character prefix comfortably covers any
# HARNESS_BATCH size this design recommends (N=64). `batch_member_prefix`
# below is the one place that generates it, keyed on `batch_n`'s own
# PRE-INCREMENT value (already the member's 0-based position within the
# CURRENT batch — reset to 0 by `flush_batch` and by the per-file init,
# exactly the scope this needs), so no new counter is introduced.
#
# THE FIRST CHARACTER MUST BE A LETTER, NOT A DIGIT: the prefix becomes a C
# identifier prefix in the emitted source (`<prefix>_search`,
# `<PREFIX>_NCAPS`), and a leading digit is not a legal C identifier start —
# a base-36-both-positions encoding would silently emit invalid C on every
# index whose first digit is 0-9. So: 26 lowercase letters for the FIRST
# character, 36 lowercase-alnum for the second (936 codes, comfortably above
# any batch size this design recommends).
_hb_c1='abcdefghijklmnopqrstuvwxyz'
_hb_c2='0123456789abcdefghijklmnopqrstuvwxyz'
# value of "rx" in this encoding (r=17th of 26, x=33rd of 36) — skipped by a
# fixed +1 OFFSET rather than a runtime retry loop, which would shift every
# later index and could re-collide with an index that lands on the shifted
# value (verified live before choosing this shape).
_hb_skip_rx=$((17 * 36 + 33))
batch_member_prefix() {
    # batch_member_prefix <0-based index within THIS batch>
    local i="$1"
    [ "$i" -ge "$_hb_skip_rx" ] && i=$((i + 1))
    local d1=$((i / 36)) d2=$((i % 36))
    printf '%s%s' "${_hb_c1:d1:1}" "${_hb_c2:d2:1}"
}

contains_fail() {
    local needle="$1" x
    for x in "${compile_fail_set[@]}"; do
        [ "$x" = "$needle" ] && return 0
    done
    return 1
}

record_fail() {
    # record_fail <file> <line> <message...>
    local f="$1" ln="$2" _rf_cur
    shift 2
    echo "$f:$ln: $vm_tag$*" >&2
    _rf_cur="$(assoc_get file_fail_count "$f")"
    assoc_set file_fail_count "$f" "$(( ${_rf_cur:-0} + 1 ))"
    total_fail=$(( total_fail + 1 ))
}

record_pass() {
    total_pass=$(( total_pass + 1 ))
}

# [DD-13b.W23.2] record_fail_class <class> <file> <line> <message...> —
# record_fail's twin, carrying the DIAGNOSTIC CLASS TAG format_design.md
# §2.25.5 names: structure-attachment / unknown-token-in-scope /
# schema-constraint / value-shape. The tag LEADS, `[class] file:line: msg`,
# matching src/parse/rxt_source.c's `rxt_fail` byte for byte — the
# three-leg differential (tests/rxtsource/) reads the bracketed word off
# each leg's own output and compares it, never the sentence beside it
# (D26 governs wording, not the tag). A helper with no class parameter is
# what a hurried author reaches for; after this step every call site in
# this file goes through here, none through the older signature.
record_fail_class() {
    local cls="$1" f="$2" ln="$3"
    shift 3
    record_fail "$f" "$ln" "[$cls] $*"
}

# [DD-13b.W23.3] ONE literal TAB, resolved ONCE rather than by a
# `$(printf '\t')` subshell per line of every `.rxt` file in the corpus.
RXT_TAB="$(printf '\t')"

# [DD-13b.W23.3] S3's OPAQUE REGION, as STREAMING STATE rather than as a
# lookahead. Leg A reads the whole file into an array and can scan forward
# for the region's end; this loop reads one line at a time, so the same
# extent rule is expressed as "a region is open, and this line either
# belongs to it or ends it". The two are the same rule, which is the point:
# `read_prose_region`'s own boundary set (a CONTENT line at or left of the
# opener's indent, a BLANK, a COMMENT) is tested at the top of the line
# loop, and every other line in the region is bytes.
#
# THE DEDENT IS A BYTE COUNT TAKEN FROM THE FIRST REGION LINE (K57,
# docs/dev/known_issues.md, FIXED): a continuation line indented LESS than
# the first would silently lose content if stripped by that same count.
# The manager's standing ruling for this shape (a value the byte-count
# decode cannot represent) is REFUSAL BY NAME, class value-shape — matching
# src/parse/rxt_source.c's `read_prose_region` fix exactly, so
# `prose_dedent.rxtin`/`prose_dedent_body.rxtin` (`check_refusal`/
# `check_refusal_all3_kind`) see all three legs agree. A WHITESPACE-ONLY
# line (this function's OTHER caller, the paragraph break) is exempt: it
# decodes to an empty line whatever its own width.
#
# `prose_bad` LATCHES the region once refused, rather than clearing
# `prose_open` on the spot: this is a STREAMING reader, so the line after
# the refused one is still going to arrive here (or fall through to S1's
# top-level dispatch if the region were closed early) — and record_fail
# never aborts the file the way leg A's `return` does. Closing the region
# immediately would hand the region's REMAINING lines to the per-line
# dispatch as if they were ordinary top-level directives, producing a
# SECOND, unrelated failure (an indented line with nowhere to attach)
# whose class overwrites the real one in `extract_class`'s last-bracket
# read. Latching keeps swallowing lines under the SAME open region — no
# second record, no second class — until S3's own extent test ends it
# exactly where leg A's single-pass scan would have.
prose_take() {
    local ln="$1" ws body lw
    if [ "$prose_dedent" -lt 0 ]; then
        ws="${ln%%[! $RXT_TAB]*}"
        prose_dedent=${#ws}
    fi
    if [ "$prose_bad" = "1" ]; then
        return 0
    fi
    ws="${ln%%[! $RXT_TAB]*}"
    lw=${#ws}
    if [ "$lw" -lt "${#ln}" ] && [ "$lw" -lt "$prose_dedent" ]; then
        record_fail_class value-shape "$cur_file" "$lineno" \
            "block scalar '|' continuation is indented $lw, less than the block's own indent $prose_dedent -- dedenting would delete content"
        prose_bad=1
        return 0
    fi
    body="${ln:$prose_dedent}"
    if [ "$prose_nlines" -eq 0 ]; then
        prose_text="$body"
    else
        prose_text="$prose_text
$body"
    fi
    prose_nlines=$((prose_nlines + 1))
}

# [DD-13b.W23.3] A `tag` LIST's own grammar, restated here for the reason
# every grammar in this file is restated: leg B has no shared header with
# leg A to call into, and the three-leg differential is what makes the
# restatements agree. Each item is a bare LABEL or a `key=value` with no
# whitespace in either half (format_design §2.15; r58 R3 removed the quoted
# `tag-prose` alternative, so a value is one word and a sentence lives in
# `variant note`). An empty list is refused — `tag` with nothing on it says
# it tags something and does not.
rxt_tag_list_ok() {
    local v="$1" item key nitem=0
    local IFS=$' \t,'
    for item in $v; do
        [ -z "$item" ] && continue
        key="${item%%=*}"
        [[ "$key" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]] || return 1
        case "$item" in *=) return 1 ;; esac
        nitem=$((nitem + 1))
    done
    [ "$nitem" -gt 0 ]
}

# [DD-13b.W23.3] `@file:"path" [as <id>] [sha256 <hex64>]` — H15/H6.
#
# THE FOUR THINGS IT DOES, and the order matters only for the diagnostic a
# reader gets first: resolve the path against the `.rxt` file's OWN
# directory (a fragment's subjects travel with the fragment); check the
# digest if one is written, which is §2.18's "checked by whatever READS the
# subject"; enforce the `as` binding; and push the case with the RESOLVED
# PATH in `case_file`, which is what `run_case_loop` turns into driver.c's
# `@<path>` argument.
#
# THE BINDING IS A FUNCTIONAL DEPENDENCY AND NOT A UNIQUENESS KEY, and
# getting that backwards would refuse the production's own documented
# NORMAL spelling: every case line naming a subject carries `as <id>`
# again, so equal keys with EQUAL values is the common case and only equal
# keys with UNEQUAL values is an error. That is why the map stores the
# (path, sha256) pair and the line, and why the refusal names BOTH lines.
rxt_file_case() {
    local f="$1" ln="$2" kind="$3" pos="$4" path="$5" tail="$6"
    local id="" sha="" abs bound bpath bsha bline dgst

    tail="${tail#"${tail%%[! $RXT_TAB]*}"}"
    if [[ "$tail" =~ ^as[[:space:]]+([A-Za-z_][A-Za-z0-9_.-]*)(.*)$ ]]; then
        id="${BASH_REMATCH[1]}"
        tail="${BASH_REMATCH[2]}"
        tail="${tail#"${tail%%[! $RXT_TAB]*}"}"
    fi
    if [[ "$tail" =~ ^sha256[[:space:]]+([0-9a-fA-F]{64})(.*)$ ]]; then
        sha="${BASH_REMATCH[1]}"
        tail="${BASH_REMATCH[2]}"
        tail="${tail#"${tail%%[! $RXT_TAB]*}"}"
    elif [[ "$tail" =~ ^sha256([[:space:]]|$) ]]; then
        record_fail_class value-shape "$f" "$ln" \
            "'sha256' wants exactly 64 hex digits"
        return 0
    fi
    tail="${tail%"${tail##*[! $RXT_TAB]}"}"

    if [ "$have_block" != "1" ]; then
        record_fail_class unknown-token-in-scope "$f" "$ln" "'$kind' line before any pattern block"
        return 0
    fi

    # The STARTPOS half of the kind: `ms`/`ns` carry one and `m`/`n`/`mc`
    # carry none, exactly as their inline spellings do. The format DEFINES
    # `m` as `ms` with P fixed at 0, so the two forms must not disagree here
    # about which is which.
    case "$kind" in
        ms|ns)
            if [ -z "$pos" ]; then
                record_fail_class value-shape "$f" "$ln" "'$kind' wants a startpos before its subject"
                return 0
            fi ;;
        *)
            if [ -n "$pos" ]; then
                record_fail_class value-shape "$f" "$ln" "'$kind' takes no startpos (write '${kind}s' for that)"
                return 0
            fi
            pos=0 ;;
    esac

    case "$path" in
        /*) abs="$path" ;;
        *)  abs="$(dirname "$f")/$path" ;;
    esac
    if [ ! -f "$abs" ] || [ ! -r "$abs" ]; then
        record_fail_class value-shape "$f" "$ln" \
            "'@file:' names no readable file: '$path' (resolved to '$abs')"
        return 0
    fi

    if [ -n "$sha" ]; then
        dgst="$(rxt_sha256 "$abs")"
        if [ -z "$dgst" ]; then
            record_fail_class value-shape "$f" "$ln" \
                "'sha256' was written but no sha256 tool is available to check it"
            return 0
        fi
        if [ "$dgst" != "$(printf '%s' "$sha" | tr 'A-F' 'a-f')" ]; then
            record_fail_class value-shape "$f" "$ln" \
                "'@file:\"$path\"' sha256 MISMATCH: the line says $sha, the file is $dgst"
            return 0
        fi
    fi

    if [ -n "$id" ]; then
        if assoc_has subject_ids "$id"; then
            bound="$(assoc_get subject_ids "$id")"
            bpath="${bound%%$'\x01'*}"
            bound="${bound#*$'\x01'}"
            bsha="${bound%%$'\x01'*}"
            bline="${bound#*$'\x01'}"
            if [ "$bpath" != "$abs" ] || [ "$bsha" != "$sha" ]; then
                record_fail_class schema-constraint "$f" "$ln" \
                    "subject id '$id' is re-bound to a different (path, sha256) than on line $bline — a subject id is a FUNCTIONAL binding, so restating the SAME binding is normal and a conflicting one is not"
                return 0
            fi
        else
            assoc_set subject_ids "$id" "$abs"$'\x01'"$sha"$'\x01'"$ln"
        fi
    fi

    case "$kind" in
        m|ms)
            if [[ ! "$tail" =~ ^([0-9]+)[[:space:]]+([0-9]+)$ ]]; then
                record_fail_class value-shape "$f" "$ln" "bad '$kind' line tail '$tail' (want <start> <end>)"
                return 0
            fi
            case_kind+=("m"); case_start+=("${BASH_REMATCH[1]}"); case_end+=("${BASH_REMATCH[2]}") ;;
        n|ns)
            if [ -n "$tail" ]; then
                record_fail_class value-shape "$f" "$ln" "unexpected trailing content on '$kind' line: '$tail'"
                return 0
            fi
            case_kind+=("n"); case_start+=(""); case_end+=("") ;;
        mc|mg)
            if [[ ! "$tail" =~ ^([0-9]+)$ ]]; then
                record_fail_class value-shape "$f" "$ln" "bad '$kind' line tail '$tail' (want a match count)"
                return 0
            fi
            case_kind+=("$kind"); case_start+=("${BASH_REMATCH[1]}"); case_end+=("") ;;
    esac
    case_line+=("$ln")
    case_subject+=("@file:$path")
    case_startpos+=("$pos")
    case_gspec+=("")
    case_gucode+=("")
    case_route+=("$cur_route")
    case_file+=("$abs")
}

# ONE sha256 spelling, resolved once: `shasum -a 256` on darwin, GNU
# `sha256sum` on Linux. Empty output means neither exists, which the caller
# reports rather than treating as a pass — a digest nobody computed must
# not read as a digest that matched.
rxt_sha256() {
    if [ -z "${RXT_SHA_TOOL+x}" ]; then
        if command -v sha256sum >/dev/null 2>&1; then RXT_SHA_TOOL=sha256sum
        elif command -v shasum >/dev/null 2>&1; then RXT_SHA_TOOL=shasum
        else RXT_SHA_TOOL=""; fi
    fi
    case "$RXT_SHA_TOOL" in
        sha256sum) sha256sum "$1" 2>/dev/null | cut -d' ' -f1 ;;
        shasum)    shasum -a 256 "$1" 2>/dev/null | cut -d' ' -f1 ;;
        *)         printf '' ;;
    esac
}

# Close the open region. A `|` with NO continuation line under it is a
# structure error in leg A (`read_prose_region`'s own refusal) and is one
# here — the value of a `|` IS the indented lines below it, so an opener
# with none is a line that says it has a value and does not.
prose_finish() {
    prose_open=0
    if [ "$prose_nlines" -eq 0 ]; then
        record_fail_class structure-attachment "$cur_file" "$prose_owner_line" \
            "block scalar '|' has no indented continuation lines (a '|' value is the indented lines below it)"
        return
    fi
    if [ "$prose_owner" = "description" ]; then
        cur_description="$prose_text"
    fi
}

# [DD-14.FB] valid_route <spec> — the ONE definition of the route grammar,
# shared by the `frames-buffer=` directive and the RXTROUTE env var so the two
# cannot drift into accepting different spellings. driver.c parses the same
# four shapes and is the thing that would reject a fifth; this check is here so
# a typo'd directive is a LOUD parse-time harness failure rather than a driver
# exit 2 that some other arm reads as a crash.
valid_route() {
    case "$1" in
        ""|default|null) return 0 ;;
        *[!0-9,]*) return 1 ;;
        *,*,*) return 1 ;;
        *,) return 1 ;;
        ,*) return 1 ;;
        *) return 0 ;;
    esac
}

# [M4.5a] record_case_group_fail <file> <case-index> <reason> — fails every
# 'g'/'gp' capture-group expectation attached to case <case-index> (via
# case_gspec[<case-index>], "slot,start,end,pending;..."), for use when the
# WHOLE block never got far enough to check anything (pattern-compile
# failure, driver-build failure, missing gen.h, ...). A block-level failure
# must fail its attached group checks too, not leave them silently
# unaccounted — the same "no vacuous pass" discipline as the base m/n cases
# right next to them.
record_case_group_fail() {
    local f="$1" i="$2" reason="$3"
    [ -z "${case_gspec[$i]:-}" ] && return 0
    local gentries gentry gslot gstart gend gpend
    IFS=';' read -ra gentries <<< "${case_gspec[$i]}"
    for gentry in "${gentries[@]}"; do
        [ -z "$gentry" ] && continue
        IFS=',' read -r gslot gstart gend gpend <<< "$gentry"
        record_fail "$f" "${case_line[$i]}" "group slot $gslot: $reason"
    done
}

# [PFFIX] dump_ccfail <case-index> <compiler-log> — RXTDUMP's THIRD producer
# (the header's RXTDUMP paragraph): a case whose block's GENERATED C failed to
# compile or link under $CC writes a `trc=CCFAIL` line whose `<out>` is the
# first `error` line of the log (else its first line), directories stripped so
# two runs' rows compare. Until this the case wrote nothing and an axes run
# filed it as an unnamed `lost-other` (pflost_report.md: three `-fprefilter`
# rows whose gen.c failed `-Werror`). No-op when RXTDUMP is empty.
dump_ccfail() {
    [ -n "$RXTDUMP" ] || return 0
    local ci="$1" log="$2" msg
    msg="$(printf '%s\n' "$log" | grep -m1 'error' || true)"
    [ -n "$msg" ] || msg="$(printf '%s\n' "$log" | sed -n '1p')"
    msg="$(printf '%s' "$msg" | sed 's|^[^ :]*/||' | tr '\n\t' '  ')"
    [ -n "$msg" ] || msg="(no compiler output)"
    printf '%s\t%s\t%s\t%s\t%s\t%s\n' \
        "$cur_file" "${case_line[$ci]}" "${case_kind[$ci]}" "ccfail" "CCFAIL" "$msg" \
        >> "$RXTDUMP"
}

# Compile and run the current pattern block (globals cur_file, cur_pattern,
# cur_pattern_line, cur_is_perr) against its accumulated cases (parallel
# arrays case_kind/case_line/case_subject/case_start/case_end/case_gspec/
# case_gucode -- the last holding a "gu" case's expected give-up word).
# [DD-13b.W1.1] THE RXT-ESCAPE, leg B's half. Same vocabulary as
# `pcrec_sb_field` (src/core/sb.c, where rxt_source.c's `put_escaped` moved
# verbatim at [REVW.1] wave 1) and as the .rxt format's own
# subject escape (`\t \n \r \\ \xNN`, docs/spec/rxt_format.md) — one
# vocabulary, three implementations, which is what a differential over
# three parsers requires and is why no second decoder is invented.
#
# It is NOT `RXTDUMP`'s lossy `tr '\n\t' '  '` squash (run.sh:~56). That
# squash is correct THERE — that dump is diffed against ITSELF across
# optimization axes, so an identical squash on both sides loses nothing —
# and would be WRONG here, where the whole job is to find a
# cross-implementation disagreement a squash could hide.
#
# THE FAST PATH IS PURE BASH, because this runs ~13,000 times over the
# corpus and a fork per field would dominate C1's runtime. MEASURED: 3
# corpus patterns carry a literal TAB (the thing under test in all three),
# 963 pattern lines carry a backslash, and 0 carry any other control byte
# — so the three substitutions below cover the corpus exactly. The
# fallback exists anyway: a byte the fast path cannot spell must not
# silently emit raw and shift every later column.
rxt_escape() {
    local s=$1
    s=${s//\\/\\\\}
    s=${s//$'\t'/\\t}
    s=${s//$'\n'/\\n}
    s=${s//$'\r'/\\r}
    case $s in
        *[$'\x01'-$'\x08\x0b\x0c\x0e'-$'\x1f\x7f']*)
            # [DD-13b.W1.1 r46sem finding 1, BLOCKER, fixed] a control byte
            # the fast path does not spell: fall back to a per-BYTE encode
            # that derives the `\xNN` rendering FROM THE BYTE'S OWN VALUE —
            # never from its position in a side table. The bug this
            # replaces read the INDEX of a lookup table as if it were the
            # byte's value (coinciding only for 0x01..0x08, and never
            # spelling 0x7f at all, since CTRL did not carry it): 0x0b
            # rendered as `\x09`, which DECODES TO A TAB — the exact
            # framing hazard this escape exists to prevent. An arithmetic
            # test on the byte's own numeric value has no second source to
            # disagree with `src/core/sb.c`'s `pcrec_sb_field`
            # (`*q < 0x20 || *q == 0x7f`), which this mirrors byte for
            # byte; there is no CTRL table left to drift out of step with
            # it. Rare path by construction (0 corpus patterns reach it
            # today; the fixture at tests/rxtsource/fixtures/ctrl_bytes.rxtin
            # is what does), so a bash loop's cost is immaterial.
            local out="" i c n
            for (( i = 0; i < ${#s}; i++ )); do
                c=${s:i:1}
                printf -v n '%d' "'$c"
                if (( n < 32 || n == 127 )); then
                    out+=$(printf '\\x%02x' "$n")
                else
                    out+="$c"
                fi
            done
            s=$out
            ;;
    esac
    REPLY=$s
}

# ONE `block` row and one `case` row per expectation, in the schema
# tests/rxtsource/run_rxtsource_tests.sh projects all three legs onto.
# `perr` is a BLOCK field rather than a case row because that is how this
# parser models it (a perr block has no m/n lines and the pattern text is
# the whole test) and because the directive's own line number is not
# retained — recording one would be an edit inside the pinned region.
rxt_dump_block() {
    # no command substitution anywhere in here: this runs once per block
    # (3,265 times over the corpus) and a fork per boolean field would be
    # most of C1's runtime.
    local desc pat only perr
    rxt_escape "$cur_description"; desc=$REPLY
    rxt_escape "$cur_pattern";     pat=$REPLY
    only=""; [ "$cur_features_only" = "1" ] && only=1
    perr=""; [ "$cur_is_perr" = "1" ] && perr="1${cur_perr_at:+@$cur_perr_at}"
    # [DD-13b.W1.3] `export` is APPENDED after `perr`, not inserted before
    # it: the A-vs-B projection selects fields explicitly (it always dropped
    # `perr`, which leg A cannot know), so appending keeps every existing
    # field at the index its reader already uses.
    printf 'block\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\t%s\n' \
        "$cur_file" "$cur_pattern_line" "$cur_name" "$desc" "$pat" \
        "$cur_flags" "$cur_features" "$only" \
        "$cur_encoding" "$cur_engine" "$cur_stepbudget" "$cur_framebudget" \
        "$perr" "$cur_exports"
    local i
    for i in "${!case_kind[@]}"; do
        printf 'case\t%s\t%s\t%s\t%s\t%s\n' \
            "$cur_file" "${case_line[$i]}" "${case_kind[$i]}" \
            "${case_startpos[$i]}" "${case_gspec[$i]}"
    done
}

# [TT-4M] STEP 2c — run_case_loop <exe> <mode> [idx]
#
# The per-case verification loop, EXTRACTED verbatim (no logic changed) out
# of flush_block's body so the SAME loop serves both the unbatched
# (standalone) path and the HARNESS_BATCH=N (batched) path — the design's own
# bar ("the harness's readers must not be able to tell, except faster") is
# met by construction when both paths run the identical code, not by keeping
# two copies in step by hand. Reads the caller's own dynamically-scoped
# state exactly as this loop always did (extracting it out of flush_block
# does not change bash's dynamic scoping): cur_file/cur_pattern/
# artifact_ncaps (set by the caller before this runs), case_kind/case_line/
# case_subject/case_start/case_end/case_startpos/case_gspec/case_gucode/
# case_route (this block's — or, in batched mode, this batch MEMBER's own —
# case arrays), RUN_SECS/TIMEOUT_BIN, RXTDUMP, and — standalone mode only —
# tgt_bin/tgt_px (H11's per-target cross-check binaries).
#
# mode=standalone: identical call shape to the path that always existed here
# — "$exe" "$subj" "$pos" "$route" — and the H11 cross-check loop runs
# exactly as before (tgt_bin/tgt_px are non-empty only for a head-bearing
# file's targeted block).
# mode=batched: "$exe" "$idx" "$subj" "$pos" (dispatch.c's own argv shape —
# tests/harness/dispatch_gen.sh) with NO route argument and NO H11
# cross-check: a block carrying a routed cell or an H11 target is excluded
# from batching entirely (docs/design/tt4m_harness_batching.md item 1's
# three exclusions), so every batched case's own route is "default" by
# construction and tgt_bin is never populated for a batch member.
run_case_loop() {
    local exe="$1" mode="$2" bidx="${3:-}"
    local i
    for i in "${!case_kind[@]}"; do
        local kind="${case_kind[$i]}" line="${case_line[$i]}" subj="${case_subject[$i]}"
        local pos="${case_startpos[$i]}"
        local out expect trc rtag=""
        [ -n "${case_route[$i]:-}" ] && [ "${case_route[$i]}" != "default" ] \
            && rtag=" via <prefix>_search_in route ${case_route[$i]}"
        # The run budget comes from tests/lib/gen_timeout.sh (gen_run_secs),
        # not a number here — the old hardcoded 10 was the R23-V1 shape
        # again: axis-blind, so sanitizer cells shared the plain budget.
        # Coreutils `timeout` rather than the full gen_run/watchdog wrapper,
        # deliberately: this loop runs thousands of sub-millisecond cells,
        # and watchdog's fixed per-invocation cost belongs on per-pattern
        # and long-run sites, not here. $RUN_SECS is computed once above.
        local route="${case_route[$i]:-}"
        # [DD-13b.W23.3] THE DRIVER'S SUBJECT ARGUMENT AND ITS MODE.
        #
        # A `@file:` case is handed `@<path>` and driver.c reads the file's
        # bytes BYTE-EXACT — the only way a subject carrying a NUL and
        # ill-formed UTF-8 can reach the matcher at all, since argv cannot
        # carry a NUL.
        #
        # THE PREFIX IS A MARKER, SO AN ORDINARY SUBJECT WHOSE FIRST BYTE IS
        # `@` HAS TO SAY SO, and this is where it does: its leading byte is
        # rewritten `\x40`, an escape driver.c's own decoder already turns
        # back into `@`. MEASURED: three corpus subjects begin with `@`, so
        # the collision is live rather than theoretical. The BATCHED path
        # does NOT rewrite and must not — `dispatch.c` implements no `@`
        # rule, so `@foo` there already decodes to `@foo`, and a `@file:`
        # case never joins a batch (its block is ineligible).
        local darg="$subj" dmode="one"
        [ "${case_kind[$i]}" = "mc" ] && dmode="count"
        [ "${case_kind[$i]}" = "mg" ] && dmode="global"   # [FINDALL-NEXT] §1.7.1
        if [ "$mode" = "batched" ]; then
            out="$("$TIMEOUT_BIN" "$RUN_SECS" "$exe" "$bidx" "$subj" "$pos")"
        else
            if [ -n "${case_file[$i]:-}" ]; then
                darg="@${case_file[$i]}"
            else
                case "$darg" in '@'*) darg='\x40'"${darg:1}" ;; esac
            fi
            # [VAR] M10 THE BLOCK'S BINDINGS, appended as trailing arguments,
            # one per `var`/`var-unset` line, IN SOURCE ORDER. `${cur_vars[@]+...}`
            # rather than a bare expansion because `set -u` is on and an
            # empty array is unset under bash 3.2 — the same guard every
            # other optional array expansion in this file carries. A block
            # with no bindings produces NO extra argument at all, which is
            # what keeps every existing case's argv byte-identical.
            out="$("$TIMEOUT_BIN" "$RUN_SECS" "$exe" "$darg" "$pos" "$route" "$dmode" ${cur_vars[@]+"${cur_vars[@]}"})"
        fi
        trc=$?
        if [ "$mode" = "standalone" ]; then
            # [DD-13b.W1.2] H11's AGREEMENT CONTROL. Each target built from
            # this block must answer this case exactly as the block's own
            # compile did — same line, same exit status. That is §6.3's
            # "identity between them is a free control", and it is free in
            # the literal sense: it introduces no expectation, so a corpus
            # author writes nothing and a target cannot be scored right by
            # an expectation someone wrote to match it.
            #
            # THERE ARE TWO WAYS A CORRECT TARGET COULD LEGITIMATELY DIFFER,
            # and the second is the one a later author will meet first:
            #
            #   (i)  a `config` that changes an ANSWER-AFFECTING axis
            #        (`flags i`, `encoding`), which the block's own compile
            #        does not carry.
            #   (ii) a `config` that changes the printed line's ARITY
            #        without changing any answer — `pcrec --no-captures` on
            #        a GROUP-BEARING pattern takes RX_NCAPS to 1, and
            #        driver.c prints one span pair per slot, so the
            #        target's line is a PREFIX of the block's rather than
            #        equal to it.
            #
            # Neither exists in the corpus (no corpus file declares a
            # target at all) and the fixtures avoid both ON PURPOSE — a
            # real file needing either wants a directive saying which
            # targets a case applies to, not a comparison loosened until it
            # stops discriminating.
            local _ti
            for _ti in ${tgt_bin[@]+"${!tgt_bin[@]}"}; do
                local tout trc2
                tout="$("$TIMEOUT_BIN" "$RUN_SECS" "${tgt_bin[$_ti]}" "$darg" "$pos" "$route" "$dmode")"
                trc2=$?
                if [ "$tout" != "$out" ] || [ "$trc2" -ne "$trc" ]; then
                    record_fail "$cur_file" "$line" \
                        "target '${tgt_px[$_ti]}' DISAGREES with the block's own compile: got '$tout' (exit $trc2), block got '$out' (exit $trc) for pattern '$cur_pattern' subject \"$subj\" startpos $pos$rtag"
                fi
            done
        fi
        # RXTDUMP (see the header comment): the RAW case identity, dumped
        # BEFORE any pass/fail interpretation below so it captures every
        # evaluated case in one uniform shape regardless of which branch
        # eventually scores it — a diff between two dumps compares ANSWERS,
        # not the PASS/FAIL verdict the harness derives from them.
        if [ -n "$RXTDUMP" ]; then
            printf '%s\t%s\t%s\t%s\t%s\t%s\n' \
                "$cur_file" "$line" "$kind" "${route:-default}" "$trc" "$out" \
                >> "$RXTDUMP"
        fi
        if [ $trc -eq 124 ]; then
            record_fail "$cur_file" "$line" \
                "test binary TIMED OUT (>${RUN_SECS}s, gen_run_secs; raise GENRUNTIMEOUT only with the measurement recorded) for pattern '$cur_pattern' subject \"$subj\" startpos $pos$rtag"
            record_case_group_fail "$cur_file" "$i" "test binary timed out"
            continue
        elif [ $trc -ge 126 ]; then
            record_fail "$cur_file" "$line" \
                "test binary crashed (exit $trc) for pattern '$cur_pattern' subject \"$subj\" startpos $pos$rtag"
            record_case_group_fail "$cur_file" "$i" "test binary crashed"
            continue
        elif [ $trc -eq 4 ]; then
            # [DD-14.FB] driver.c's ANCHORED-ENTRY CROSS-CHECK failed. Never
            # reached in batched mode (a routed block never joins a batch).
            record_fail "$cur_file" "$line" \
                "<prefix>_match_in / <prefix>_match_caps_in DISAGREE with their un-suffixed siblings (driver exit 4; re-run the case by hand to see the two values) for pattern '$cur_pattern' subject \"$subj\" startpos $pos$rtag"
            record_case_group_fail "$cur_file" "$i" "anchored _in entries disagree with their siblings"
            continue
        elif [ "$kind" = "gu" ]; then
            # [DD-14 wave A commit 3, §10.3] the ONE case kind that WANTS
            # exit 3: this directive asserts the search GAVE UP with a
            # specific typed code, so — unlike every other kind, which
            # treats exit 3 as an unconditional HARD failure two arms below
            # — a "gu" case scores exit 3 against its expected word instead
            # of failing on sight.
            local want="${case_gucode[$i]}"
            if [ $trc -eq 3 ] && [ "$out" = "$want" ]; then
                [ "$VERBOSE" = "1" ] && echo "PASS $cur_file:$line: gu $want '$cur_pattern' subject=\"$subj\" startpos=$pos"
                record_pass
            elif [ $trc -eq 3 ]; then
                record_fail "$cur_file" "$line" \
                    "expected 'gu $want' but the search gave up with '$out' for pattern '$cur_pattern' subject \"$subj\" startpos $pos$rtag"
            else
                record_fail "$cur_file" "$line" \
                    "expected 'gu $want' (a give-up) but the search did not give up — got '$out' (exit $trc) for pattern '$cur_pattern' subject \"$subj\" startpos $pos$rtag"
            fi
            continue
        elif [ $trc -eq 3 ]; then
            # [K21-class fix, 2026-08-15] driver.c's own give-up exit. A HARD
            # harness-level failure, same shape as the timeout/crash
            # branches above and for the same reason.
            record_fail "$cur_file" "$line" \
                "test binary GAVE UP ($out — VM budget exhausted) for pattern '$cur_pattern' subject \"$subj\" startpos $pos$rtag"
            record_case_group_fail "$cur_file" "$i" "test binary gave up ($out)"
            continue
        fi
        # [DD-13b.W23.3] `mc` — THE FIND-ALL COUNT (format_design §2.21).
        # Its own branch rather than a variant of `m`, because the question
        # is different: `m` asks where the FIRST match is and `mc` asks how
        # many the §3.1 protocol reports. driver.c ran the loop; this
        # compares its one number. It carries no `g`/`gp` expectations (a
        # capture expectation over a find-all has no meaning — WHICH match's
        # captures?) and cannot, since the `g` arm attaches to `m` alone.
        # [FINDALL-NEXT] `mg` is the same comparison: driver.c counted
        # through `<prefix>_next` (mode `global`, rxt_format.md §1.7.1).
        if [ "$kind" = "mc" ] || [ "$kind" = "mg" ]; then
            expect="count ${case_start[$i]}"
            if [ "$out" = "$expect" ]; then
                [ "$VERBOSE" = "1" ] && echo "PASS $cur_file:$line: $kind '$cur_pattern' subject=\"$subj\" expect=${case_start[$i]}"
                record_pass
            else
                record_fail "$cur_file" "$line" \
                    "expected '$expect' got '$out' for pattern '$cur_pattern' subject \"$subj\"$rtag"
            fi
            continue
        fi
        local base_ok=0
        if [ "$kind" = "m" ]; then
            expect="match ${case_start[$i]} ${case_end[$i]}"
            # [M4.5a fix, R-post-merge] compare only the WHOLE-MATCH pair
            # (the first two numbers after 'match'), not the whole line —
            # extra TRAILING group pairs are ignored here (the g/gp checks
            # below verify those).
            local outfields0
            read -ra outfields0 <<< "$out"
            if [ "${outfields0[0]:-}" = "match" ] && [ "${#outfields0[@]}" -ge 3 ] \
                && [ "${outfields0[1]}" = "${case_start[$i]}" ] \
                && [ "${outfields0[2]}" = "${case_end[$i]}" ]; then
                [ "$VERBOSE" = "1" ] && echo "PASS $cur_file:$line: '$cur_pattern' subject=\"$subj\" startpos=$pos"
                record_pass
                base_ok=1
            else
                record_fail "$cur_file" "$line" \
                    "expected '$expect' got '$out' for pattern '$cur_pattern' subject \"$subj\" startpos $pos$rtag"
            fi
        else
            expect="nomatch"
            if [ "$out" = "$expect" ]; then
                [ "$VERBOSE" = "1" ] && echo "PASS $cur_file:$line: '$cur_pattern' subject=\"$subj\" startpos=$pos"
                record_pass
                base_ok=1
            else
                record_fail "$cur_file" "$line" \
                    "expected '$expect' got '$out' for pattern '$cur_pattern' subject \"$subj\" startpos $pos$rtag"
            fi
        fi

        # [M4.5a] capture-group expectations ('g'/'gp' lines) attached to
        # this case. Only 'm'/'ms' cases can carry them (enforced at parse
        # time — an n/ns case's case_gspec is always empty).
        if [ -n "${case_gspec[$i]:-}" ]; then
            local gentries gentry gslot gstart gend gpend
            IFS=';' read -ra gentries <<< "${case_gspec[$i]}"
            for gentry in "${gentries[@]}"; do
                [ -z "$gentry" ] && continue
                IFS=',' read -r gslot gstart gend gpend <<< "$gentry"
                if [ "$gslot" -ge "$artifact_ncaps" ]; then
                    if [ "$gpend" = "1" ]; then
                        total_pending=$((total_pending + 1))
                        [ "$VERBOSE" = "1" ] && echo "PENDING-VM $cur_file:$line: group slot $gslot (artifact RX_NCAPS=$artifact_ncaps) for pattern '$cur_pattern' subject \"$subj\""
                    else
                        record_fail "$cur_file" "$line" \
                            "group slot $gslot claimed with 'g' (LIVE) but artifact's RX_NCAPS=$artifact_ncaps does not deliver it — use 'gp' (pending-VM) for a slot beyond today's DFA-only artifacts"
                    fi
                    continue
                fi
                if [ "$base_ok" != "1" ]; then
                    record_fail "$cur_file" "$line" \
                        "group slot $gslot: cannot verify, base match assertion failed for pattern '$cur_pattern' subject \"$subj\""
                    continue
                fi
                local outfields fi0 fi1 got_s got_e
                read -ra outfields <<< "$out"
                fi0=$((1 + 2 * gslot))
                fi1=$((2 + 2 * gslot))
                got_s="${outfields[$fi0]:-}"
                got_e="${outfields[$fi1]:-}"
                if [ "$got_s" = "$gstart" ] && [ "$got_e" = "$gend" ]; then
                    [ "$VERBOSE" = "1" ] && echo "PASS $cur_file:$line: group slot $gslot ($gstart,$gend) for pattern '$cur_pattern' subject \"$subj\""
                    record_pass
                else
                    record_fail "$cur_file" "$line" \
                        "group slot $gslot: expected ($gstart,$gend) got (${got_s:-?},${got_e:-?}) for pattern '$cur_pattern' subject \"$subj\""
                fi
            done
        fi
    done
}

# (K289) vm_rerun GEN_C PREFIX — the VM re-run of the current block (RXTVM,
# header). GEN_C is the default artifact; reads flush_block's own state
# (pflags, PSRC, cur_*, case_*, bdir) as run_case_loop does.
vm_search_words() {   # UPPERCASE_PREFIX GEN_C -> `ENGINE [VM_SEARCH]` (match_api.md §6.3.5¶9)
    sed -n "s/^#define $1_ENGINE \"\(.*\)\"\$/\1/p; s/^#define $1_VM_SEARCH *\"\(.*\)\"\$/ \1/p" "$2" | tr -d '\n'
}
vm_count_unfiltered() {   # GEN_C UPPERCASE_PREFIX -- a block the VM just answers; count it if no prefilter is in front
    grep -q "^#define $2_VM_PREFILTER *\"hybrid\"\$" "$1" || vm_unfiltered=$((vm_unfiltered + 1))
}
vm_rerun() {
    [ "$RXTVM" = 1 ] || return 0
    local upx; upx="$(printf '%s' "$2" | LC_ALL=C tr '[:lower:]' '[:upper:]')"
    local vm_tag="[--engine=vm re-run] " eng
    eng="$(vm_search_words "$upx" "$1")"
    case "$eng" in
        ("vm vm")       vm_already=$((vm_already + 1)); vm_count_unfiltered "$1" "$upx"; return 0 ;;
        ("vm dfa") ;;                       # below: run again
        ("dfa")         # with groups: again too; without, the VM was never its engine
            if ! grep -qE '^#define [A-Z0-9_]*_NCAPS ([2-9]|[1-9][0-9])' "${1%.c}.h"; then
                vm_plain=$((vm_plain + 1)); return 0
            fi ;;
        (*) record_fail "$cur_file" "$cur_pattern_line" "HARNESS FAILURE: the artifact's engine and VM search words read '$eng'"
            return 0 ;;
    esac
    vm_answer "vm vm" --engine=vm
    case $? in
        (0) vm_blocks=$((vm_blocks + 1)); vm_count_unfiltered "$bdir/vm/gen.c" RX ;;
        (2) vm_refused=$((vm_refused + 1)); return 0 ;;     # the DFA is this pattern's only engine
    esac
    vm_tag="[--engine=vm -fprefilter re-run] "
    vm_answer "vm hybrid vm" --engine=vm -fprefilter && vm_hybrids=$((vm_hybrids + 1))
}
# vm_answer WORDS FLAG... — compile the block with FLAGs, require its artifact's WORDS, answer its cases. 0: it ran;
# 2: the compiler says the VM has no `&` (the one construct it names so; any other refusal is a failure).
vm_answer() {
    local want="$1" vdir="$bdir/vm" err rc eng; shift
    mkdir -p "$vdir"
    local vflags=("${pflags[@]+"${pflags[@]}"}" "$@")
    err="$("$TIMEOUT_BIN" "$(pcrec_timeout_secs)" "$(pcrec_lever_bin "$PCREC" "${vflags[@]}")" -p rx "${vflags[@]}" -o "$vdir/gen.c" "${PSRC[@]}" 2>&1 >/dev/null)"
    rc=$?
    if [ "$rc" -ne 0 ]; then
        case "$rc $err" in ("1 pcrec: --engine=vm needs the VM engine, which cannot run '&' (pattern offset "*) return 2 ;; esac
        record_fail "$cur_file" "$cur_pattern_line" "pcrec exit $rc for pattern '$cur_pattern': $err"
        return 1
    fi
    eng="$(vm_search_words RX "$vdir/gen.c")"
    [ "$want" = "vm vm" ] || eng="${eng/#vm/vm $(sed -n 's/^#define RX_VM_PREFILTER *"\(.*\)"$/\1/p' "$vdir/gen.c")}"
    if [ "$eng" != "$want" ]; then
        record_fail "$cur_file" "$cur_pattern_line" "HARNESS FAILURE: the artifact's engine, prefilter and VM search words read '$eng', not '$want', for pattern '$cur_pattern'"
        return 1
    fi
    local var_def=""
    grep -q '^#define RX_NVARS ' "$vdir/gen.h" && var_def="-DRXT_HAS_VARS"
    if ! { manifest_load "$cur_file" "$vdir/gen.h" "$vdir" &&
           gen_cc "$cur_pattern" "$CC" $GENCFLAGS $var_def -I"$vdir" "${code_inc[@]+"${code_inc[@]}"}" \
               -o "$vdir/t" "$SCRIPT_DIR/driver.c" "$vdir/gen.c" "${MANIFEST_OBJS[@]+"${MANIFEST_OBJS[@]}"}"; }; then
        record_fail "$cur_file" "$cur_pattern_line" "HARNESS FAILURE: $CC failed to compile generated code for pattern '$cur_pattern': $GEN_CC_LOG"
        return 1
    fi
    local artifact_ncaps tgt_bin=() tgt_px=() RXTDUMP="" VERBOSE=0
    local pass0=$total_pass pend0=$total_pending
    artifact_ncaps="$(sed -n 's/^#define RX_NCAPS \([0-9]*\).*/\1/p' "$vdir/gen.h")"
    run_case_loop "$vdir/t" standalone
    vm_pass=$((vm_pass + total_pass - pass0))
    total_pass=$pass0 total_pending=$pend0
    return 0
}

# [TT-4M] STEP 2c HARNESS_BATCH — unpack_batch_member <mi>
#
# Populates cur_pattern, artifact_ncaps and the case_* arrays (case_kind/
# case_line/case_subject/case_start/case_end/case_startpos/case_gspec/
# case_gucode/case_route) from batch member <mi>'s own staged data
# (bm_pattern/bm_ncaps/bm_cases) — the SAME variables run_case_loop,
# record_fail and record_case_group_fail already read for the unbatched
# path, populated here from a batch member's packed state instead of
# directly from the .rxt parse. Relies on bash's dynamic scoping: this is
# called only from within flush_batch, whose own `local` declarations of
# these exact names are what the unqualified assignments below reach.
# case_route is always "" (default) for every batch member by construction
# — a block carrying a routed cell never joins a batch (item 1's third
# exclusion) — so no route data needs packing at all.
#
# bm_cases[mi] is one line per case, \x01-separated (SOH, not TAB —
# MEASURED: bash's `read` treats TAB/SPACE/NEWLINE as "IFS whitespace" and
# COLLAPSES consecutive delimiters and strips them at field boundaries even
# when IFS is set to nothing but a single tab character, silently shifting
# every field after the first empty one — an "n"/"ns" case's case_start/
# case_end are ALWAYS empty, so this bit on the very first case tried
# during construction, landing case_startpos into case_subject's slot one
# field over. \x01 is not classified as IFS whitespace, so it delimits
# exactly like a comma would — this project's own tests/lib/CLAUDE.md
# macport entry independently records the mirror-image bug (`IFS=$'\x01'`
# not splitting AT ALL under a stale bash), which is the reason this
# comment states the fact measured on THIS shell rather than assuming it):
# (kind,line,subject,start,end,startpos,gspec,gucode) — safe with \x01/
# NEWLINE delimiters because none of those eight fields can themselves
# contain a raw \x01 byte or a newline (case_subject is a single .rxt
# line's C-escaped text, the same guarantee RXTDUMP's own format comment
# already relies on for TAB; the rest are digits/kind-words/gspec's own
# comma+semicolon grammar). The trailing empty line `<<<` itself appends is
# skipped by the `-n "${_l:-}"` guard (a real case's line number is never
# empty).
unpack_batch_member() {
    local mi="$1"
    cur_pattern="${bm_pattern[$mi]}"
    artifact_ncaps="${bm_ncaps[$mi]}"
    case_kind=(); case_line=(); case_subject=(); case_start=(); case_end=()
    case_startpos=(); case_gspec=(); case_gucode=(); case_route=(); case_file=()
    local _k _l _s _st _e _p _g _u
    while IFS=$'\x01' read -r _k _l _s _st _e _p _g _u; do
        [ -n "${_l:-}" ] || continue
        case_kind+=("$_k"); case_line+=("$_l"); case_subject+=("$_s")
        case_start+=("$_st"); case_end+=("$_e"); case_startpos+=("$_p")
        case_gspec+=("$_g"); case_gucode+=("$_u"); case_route+=("")
    done <<< "${bm_cases[$mi]}"
}

# [TT-4M] STEP 2c HARNESS_BATCH — batch_member_compile <mi>
#
# Compiles batch member <mi>'s own gen.c to gen.o via a `-c` sub-compile at
# gen_cc's ordinary UNSCALED per-pattern D45 budget (item 3's option (a) /
# item 6 step 1: the split that keeps SIZELOG's per-pattern gcc CPU/wall
# EXACT even under batching, and keeps the compile budget from being
# diluted N-fold). Returns gen_cc's own exit status; $GEN_CC_LOG carries
# its diagnostic on failure, exactly as every other gen_cc call site.
batch_member_compile() {
    local mi="$1"
    local px="${bm_prefix[$mi]}"
    local mc="$batch_bdir/$px.c" mh="$batch_bdir/$px.h" mo="$batch_bdir/$px.o"
    local _sz_tf="$WORKDIR/.sz_time.$$.$mi"
    local rc
    {
        TIMEFORMAT='ARTSIZE_TIME %3R %3U %3S'
        time gen_cc "${bm_pattern[$mi]}" "$CC" $GENCFLAGS -I"$batch_bdir" "${code_inc[@]+"${code_inc[@]}"}" -c -o "$mo" "$mc"
    } 2> "$_sz_tf"
    rc=$?
    # [ART-SIZE.1b] option (a): this per-member `-c` compile IS "the
    # existing gen_cc call site" SIZELOG already rides, just at member
    # granularity instead of whole-file granularity — same shape, same
    # single `time` wrapper, same size_count_row call.
    if [ -n "$SIZELOG" ] && [ "$rc" -eq 0 ]; then
        local _sz_tag _sz_wall _sz_user _sz_sys _sz_cpu _sz_cpu_ms _sz_load1 _sz_row
        read -r _sz_tag _sz_wall _sz_user _sz_sys < "$_sz_tf"
        local _sz_ums _sz_sms
        _sz_ums="${_sz_user//./}"; _sz_sms="${_sz_sys//./}"
        _sz_cpu_ms=$(( 10#${_sz_ums:-0} + 10#${_sz_sms:-0} ))
        printf -v _sz_cpu '%d.%03d' "$((_sz_cpu_ms / 1000))" "$((_sz_cpu_ms % 1000))"
        _sz_load1="$(load1)"
        _sz_row="$(size_count_row "$mc" "$mh" "$px")"
        printf '%s\t%s\t%s\t%s\t%s\n' \
            "${cur_file#$ROOT_DIR/}:${bm_line[$mi]}" "$_sz_row" "$_sz_cpu" "${_sz_wall:-}" "${_sz_load1:-0}" \
            >> "$SIZELOG"
        total_sizelog=$((total_sizelog + 1))
    fi
    rm -f "$_sz_tf"
    return "$rc"
}

# [TT-4M] STEP 2c HARNESS_BATCH — flush_batch
#
# Compiles and runs the pending batch (up to HARNESS_BATCH members, or the
# file's own trailing remainder — a smaller final chunk is a clean,
# unremarkable degenerate case of the same mechanism). Shape per
# docs/design/tt4m_harness_batching.md items 2/3/6: N independent `-c`
# sub-compiles (each at the UNSCALED per-pattern D45 budget), a generated
# dispatch.c sub-compiled the same way, then ONE link — with an N-scaled
# WALL BACKSTOP around the whole sequence (item 6 step 3, rarely expected to
# fire) and TWO-TIER degradation (item 6): a member whose own `-c` compile
# fails is dropped and reported EXACTLY as an unbatched compile failure
# would be, and the batch relinks without it (free per-member attribution —
# no stderr-parsing heuristic needed, because option (a)'s own per-member
# split already isolates a compile failure to its one source file before
# the link is ever attempted). The RARE case where the LINK itself fails
# despite every surviving member's own `-c` succeeding (a dispatch.c bug, a
# cross-TU symbol collision — gcc's diagnostic there does not, in general,
# name one file) falls back to relinking each survivor SOLO (reusing its
# already-compiled .o, a fresh 1-member dispatch.c) to isolate the cause,
# exactly as an unbatched recompile would.
flush_batch() {
    # Snapshot the pending batch, then IMMEDIATELY clear the GLOBAL pending-
    # batch state (batch_n/bm_*/batch_bdir) before doing any compile/link
    # work below — this function has several early `return`s (no
    # survivors, dispatch.c's own failure), and every one of them must
    # leave the global state clean for the NEXT stage_block_for_batch call
    # to start a fresh batch, not merely the code path that falls off the
    # end. The re-declared LOCAL bm_prefix/bm_line/bm_pattern/bm_ncaps/
    # bm_cases/batch_bdir below shadow the (now-empty) globals of the same
    # name for the rest of THIS call — batch_member_compile, called from
    # within this function, sees these locals via bash's ordinary dynamic
    # scoping, exactly as it would see the globals if nothing were reset.
    local _fb_prefix=("${bm_prefix[@]}") _fb_line=("${bm_line[@]}") \
          _fb_pattern=("${bm_pattern[@]}") _fb_ncaps=("${bm_ncaps[@]}") \
          _fb_cases=("${bm_cases[@]}") _fb_bdir="$batch_bdir"
    batch_n=0; bm_prefix=(); bm_line=(); bm_pattern=(); bm_ncaps=(); bm_cases=(); batch_bdir=""
    local -a bm_prefix=("${_fb_prefix[@]}") bm_line=("${_fb_line[@]}") \
             bm_pattern=("${_fb_pattern[@]}") bm_ncaps=("${_fb_ncaps[@]}") \
             bm_cases=("${_fb_cases[@]}")
    local batch_bdir="$_fb_bdir"

    local cur_pattern artifact_ncaps
    local -a case_kind case_line case_subject case_start case_end \
             case_startpos case_gspec case_gucode case_route case_file

    local n_members=${#bm_prefix[@]}
    local -a member_ok=()
    local mi
    # item 6 step 3: sized off THIS batch's real member count (a trailing
    # partial chunk is smaller than HARNESS_BATCH) plus one extra unit of
    # slack for the link step, wall-only — each step's OWN unscaled budget
    # (gen_cc, below) is what actually catches a pathological single
    # compile; this is the rarely-firing aggregate-only backstop.
    local _bwall=$(( (n_members + 1) * $(gen_timeout_secs) ))
    local _bt0=$SECONDS
    local _backstop=0

    for mi in "${!bm_prefix[@]}"; do
        member_ok[$mi]=0
        if [ "$_backstop" = "0" ] && [ $((SECONDS - _bt0)) -gt "$_bwall" ]; then
            _backstop=1
        fi
        if [ "$_backstop" = "1" ]; then
            unpack_batch_member "$mi"
            local ci
            for ci in "${!case_kind[@]}"; do
                record_fail "$cur_file" "${case_line[$ci]}" \
                    "D45 BATCH WALL BACKSTOP: this batch (N=$n_members, $cur_file) exceeded ${_bwall}s of aggregate wall time across its own sub-compiles — see docs/dev/decisions.md D45; this is the OUTER backstop, not a per-pattern budget breach (each member's own -c compile stays under its own unscaled budget on its own)"
                record_case_group_fail "$cur_file" "$ci" "batch wall backstop"
            done
            continue
        fi
        if batch_member_compile "$mi"; then
            member_ok[$mi]=1
        else
            echo "$cur_file:${bm_line[$mi]}: HARNESS FAILURE: $CC failed to compile generated code for pattern '${bm_pattern[$mi]}'" >&2
            echo "$GEN_CC_LOG" >&2
            unpack_batch_member "$mi"
            local ci
            for ci in "${!case_kind[@]}"; do
                record_fail "$cur_file" "${case_line[$ci]}" "compile failure (see above)"
                record_case_group_fail "$cur_file" "$ci" "compile failure (see above)"
                dump_ccfail "$ci" "$GEN_CC_LOG"
            done
        fi
    done

    local -a survivors=()
    for mi in "${!bm_prefix[@]}"; do
        [ "${member_ok[$mi]}" = "1" ] && survivors+=("$mi")
    done
    [ "${#survivors[@]}" -eq 0 ] && return 0

    local -a surv_px=() surv_objs=()
    for mi in "${survivors[@]}"; do
        surv_px+=("${bm_prefix[$mi]}")
        surv_objs+=("$batch_bdir/${bm_prefix[$mi]}.o")
    done
    local dc="$batch_bdir/dispatch.c" dobj="$batch_bdir/dispatch.o" exe="$batch_bdir/t"
    gen_dispatch_c "${surv_px[@]}" > "$dc"
    if ! gen_cc "batch dispatch ($cur_file)" "$CC" $GENCFLAGS -I"$batch_bdir" -I"$SCRIPT_DIR" -c -o "$dobj" "$dc"; then
        # Our OWN generated glue failed to compile — a HARD HARNESS
        # FAILURE attributable to no single pattern, same shape as H11's
        # "$CC failed to build the driver for target" message one section
        # up. Should never happen on a healthy tree; not a member's fault.
        echo "$cur_file: HARNESS FAILURE: $CC failed to compile the batch's own dispatch.c: $GEN_CC_LOG" >&2
        for mi in "${survivors[@]}"; do
            unpack_batch_member "$mi"
            local ci
            for ci in "${!case_kind[@]}"; do
                record_fail "$cur_file" "${case_line[$ci]}" "HARNESS FAILURE: batch dispatch.c failed to compile (see above)"
                record_case_group_fail "$cur_file" "$ci" "batch dispatch.c failed to compile"
                dump_ccfail "$ci" "batch dispatch.c: $GEN_CC_LOG"
            done
        done
        return 0
    fi
    if ! manifest_load "$cur_file" "$batch_bdir/${surv_px[0]}.h" "$batch_bdir"; then
        echo "$cur_file: $GEN_CC_LOG" >&2
        for mi in "${survivors[@]}"; do
            unpack_batch_member "$mi"
            local ci
            for ci in "${!case_kind[@]}"; do
                record_fail "$cur_file" "${case_line[$ci]}" "$GEN_CC_LOG"
                record_case_group_fail "$cur_file" "$ci" "harness.manifest unreadable"
            done
        done
        return 0
    fi
    local -a man_objs=("${MANIFEST_OBJS[@]+"${MANIFEST_OBJS[@]}"}")
    if gen_cc "batch link ($cur_file)" "$CC" $GENCFLAGS -o "$exe" "$dobj" "${surv_objs[@]}" "${man_objs[@]+"${man_objs[@]}"}"; then
        local newidx=0
        for mi in "${survivors[@]}"; do
            unpack_batch_member "$mi"
            run_case_loop "$exe" batched "$newidx"
            newidx=$((newidx + 1))
        done
        return 0
    fi

    # RARE slow fallback (item 6's link-only-failure path): every member
    # compiled on its own but the SHARED link failed for a reason gcc did
    # not attribute to one file. Relink each survivor SOLO — its own
    # already-compiled .o, a fresh 1-member dispatch.c — never a second
    # -c recompile (that step already succeeded and its object is still on
    # disk).
    echo "$cur_file: HARNESS FAILURE: $CC failed to link the batch (N=${#survivors[@]} surviving members, dispatch.c: $dc); falling back to per-pattern relink to isolate the cause: $GEN_CC_LOG" >&2
    for mi in "${survivors[@]}"; do
        local px="${bm_prefix[$mi]}"
        local sdc="$batch_bdir/${px}_solo.c" sdobj="$batch_bdir/${px}_solo.o" sexe="$batch_bdir/${px}_t"
        gen_dispatch_c "$px" > "$sdc"
        unpack_batch_member "$mi"
        if gen_cc "solo dispatch ($px)" "$CC" $GENCFLAGS -I"$batch_bdir" -I"$SCRIPT_DIR" -c -o "$sdobj" "$sdc" \
            && gen_cc "solo link ($px)" "$CC" $GENCFLAGS -o "$sexe" "$sdobj" "$batch_bdir/$px.o" "${man_objs[@]+"${man_objs[@]}"}"; then
            run_case_loop "$sexe" batched 0
        else
            local ci
            for ci in "${!case_kind[@]}"; do
                record_fail "$cur_file" "${case_line[$ci]}" "compile failure (see above; batch link failed, isolated to this member on a solo relink)"
                record_case_group_fail "$cur_file" "$ci" "compile failure (see above)"
                dump_ccfail "$ci" "$GEN_CC_LOG"
            done
        fi
    done
}

# [TT-4M] STEP 2c HARNESS_BATCH — stage_block_for_batch
#
# Called from flush_block in place of the unbatched compile+build+run path,
# for a block this run's HARNESS_BATCH eligibility check has already
# cleared (see flush_block, right before this function is invoked). Reads
# the caller's own dynamically-scoped state (pflags/cur_file/cur_pattern/
# cur_pattern_line/case_kind and siblings) exactly as the unbatched path
# does. Compiles THIS block's own pcrec artifact under a fresh, RUN-WIDE
# unique prefix and appends it to the pending batch; a pcrec-level compile
# failure (the compiler's OWN refusal) is reported HERE, immediately, in
# the identical shape the unbatched path reports it — it never reaches gcc
# either way, so it never becomes (or costs) a batch member at all.
# [INLINE-C] 1b THE SECTION'S HARNESS MANIFEST (docs/design/inline_c/inline_c.md
# §3.6). A directory that needs the user's C linked into its drivers (a
# callout artifact declares `extern const rx_callout_ref rx_callout_<name>`,
# which only a definition satisfies) carries `harness.manifest`, read ONLY
# from the directory of the `.rxt` file being run: no `.rxt` text can name a
# C file, and a directory without one links nothing extra. Its lines:
#   link FILE    compile FILE (beside the manifest) and link it into every
#                driver of the section
# `#` comments and blank lines are skipped; any other line is a hard
# harness failure. A source is compiled with `-include` of an artifact header
# in scope, which is how it reaches the shared ABI block (`rx_ctx`,
# `rx_callout_ref`) without a copy of it. Prints the object paths, one per
# line; on a bad line or a failed compile prints the reason as its LAST line
# and returns nonzero. It runs in a command substitution, so it cannot set
# the caller's $GEN_CC_LOG: callers go through `manifest_load`, which does.
manifest_objs() {
    local rxt="$1" hdr="$2" outd="$3"
    local mdir; mdir="$(cd "$(dirname "$rxt")" && pwd)"
    local mf="$mdir/harness.manifest"
    [ -f "$mf" ] || return 0
    local kw arg rest src obj nallow=0
    while read -r kw arg rest; do
        case "$kw" in
            ''|'#'*) continue ;;
            link)
                # rxt_format.md §6¶3-4: FILE is a name BESIDE the manifest
                # (no `/`, so neither `../` nor a subdirectory, and two
                # sources cannot share one object name), and the line has
                # nothing after it.
                if [ -z "$arg" ] || [ -n "$rest" ] || [[ "$arg" == */* ]]; then
                    printf '%s\n' "$mf: 'link' wants one file name beside the manifest (got 'link $arg $rest')"
                    return 1
                fi
                src="$mdir/$arg"
                obj="$outd/manifest_$(basename "$arg" .c).o"
                if [ ! -f "$obj" ]; then
                    if ! gen_cc "manifest $arg" "$CC" $GENCFLAGS -include "$hdr" -I"$mdir" \
                            -c -o "$obj" "$src"; then
                        printf '%s\n' "$mf: 'link $arg' did not compile: $GEN_CC_LOG" | tr '\n' ' '
                        echo
                        return 1
                    fi
                fi
                printf '%s\n' "$obj"
                ;;
            allow-code)
                # [INLINE-C] stage 2: read by manifest_allow_code, which is
                # the one place it means anything; here only its SHAPE.
                if [ -z "$arg" ] || [ -n "$rest" ]; then
                    printf '%s\n' "$mf: 'allow-code' wants one language list (got 'allow-code $arg $rest')"
                    return 1
                fi
                # At most one (rxt_format.md §6¶3): a second line is not
                # silently shadowed by the first (review 2026-10-27-r1-ic2 F6).
                nallow=$((nallow + 1))
                if [ "$nallow" -gt 1 ]; then
                    printf '%s\n' "$mf: a second 'allow-code' line (at most one per manifest)"
                    return 1
                fi
                ;;
            *)
                printf '%s\n' "$mf: unknown manifest line '$kw $arg $rest'"
                return 1
                ;;
        esac
    done < "$mf"
}

# [INLINE-C] stage 2 THE SECTION'S CODE GRANT (inline_c.md §5.2, rxt_format.md
# §6¶3): echoes the LANGS of the manifest's `allow-code LANGS` line for FILE
# when FILE is one of the run's ENTRY files, and nothing otherwise. A block of
# a fragment an entry `include`s never gets the grant as a LOCAL compile: it
# is compiled through `--include-block` (block_pattern_source), so pcrec
# judges its code against the include lines that reach it. The harness never
# decides where code came from; it only declines to launder a fragment's
# code into a local compile.
manifest_allow_code() {
    local rxt="$1"
    rxt_is_entry "$rxt" || return 0
    local mf; mf="$(cd "$(dirname "$rxt")" && pwd)/harness.manifest"
    [ -f "$mf" ] || return 0
    local kw arg rest
    while read -r kw arg rest; do
        [ "$kw" = "allow-code" ] && { printf '%s\n' "$arg"; return 0; }
    done < "$mf"
    return 0
}

# [INLINE-C] stage 3 (inline_c.md §5.2, cli.md §1.23) WHERE A BLOCK'S
# PATTERN COMES FROM: PSRC=(the pcrec arguments naming it). An entry's block
# is `--pattern` with the entry's grant. A fragment's block, when its entry's
# manifest grants code, is `--include-block FRAG:LINE ENTRY` with that
# grant: pcrec reads the block from its own read of the closure and judges
# its code against the include lines that reach it (pinned: allowed;
# unpinned: refused), so the harness still decides nothing about trust.
# Without such a grant a fragment's block is `--pattern` with no grant.
# PSRC_ALLOW is the grant to pass, or empty.
block_pattern_source() {
    PSRC=(--pattern "$cur_pattern")
    PSRC_ALLOW="$(manifest_allow_code "$cur_file")"
    [ -n "$PSRC_ALLOW" ] && return 0
    assoc_has rxt_frag_entry "$cur_file" || return 0
    local ent; ent="$(assoc_get rxt_frag_entry "$cur_file")"
    PSRC_ALLOW="$(manifest_allow_code "$ent")"
    [ -n "$PSRC_ALLOW" ] && PSRC=(--include-block "$cur_file:$cur_pattern_line" "$ent")
    return 0
}

# Is FILE one of the files named to this run (not a fragment spliced in by
# the include closure)? `rxt_entries` is filled where the closure is expanded.
rxt_entries=$'\n'
rxt_is_entry() {
    case "$rxt_entries" in *$'\n'"$1"$'\n'*) return 0 ;; esac
    return 1
}

# MANIFEST_OBJS=(the section's manifest objects), or return 1 with
# $GEN_CC_LOG naming the bad line or the failed compile. A manifest that
# cannot be read FAILS the section's cases (a HARNESS FAILURE), never links
# nothing silently: a block that happens not to need the link would pass.
manifest_load() {
    MANIFEST_OBJS=()
    local out line
    if ! out="$(manifest_objs "$@")"; then
        GEN_CC_LOG="HARNESS FAILURE: harness.manifest: ${out##*$'\n'}"
        return 1
    fi
    while IFS= read -r line; do
        [ -n "$line" ] && MANIFEST_OBJS+=("$line")
    done <<< "$out"
    return 0
}

stage_block_for_batch() {
    if [ "$batch_n" -eq 0 ]; then
        batch_dir_seq=$((batch_dir_seq + 1))
        batch_bdir="$WORKDIR/hb$(printf '%04d' "$batch_dir_seq")"
        mkdir -p "$batch_bdir"
    fi
    local px; px="$(batch_member_prefix "$batch_n")"
    local upx; upx="$(printf '%s' "$px" | LC_ALL=C tr '[:lower:]' '[:upper:]')"
    local mc="$batch_bdir/$px.c"
    local pcrec_err pcrec_rc
    pcrec_err="$("$TIMEOUT_BIN" "$(pcrec_timeout_secs)" "$(pcrec_lever_bin "$PCREC" "${pflags[@]+"${pflags[@]}"}")" -p "$px" "${pflags[@]+"${pflags[@]}"}" -o "$mc" "${PSRC[@]}" 2>&1 >/dev/null)"
    pcrec_rc=$?

    if [ $pcrec_rc -ne 0 ]; then
        if [ $pcrec_rc -ge 124 ]; then
            echo "$cur_file:$cur_pattern_line: HARNESS FAILURE: pcrec crashed or timed out (exit $pcrec_rc) on pattern '$cur_pattern'" >&2
        fi
        local key="$cur_file:$cur_pattern_line"
        contains_fail "$key" || compile_fail_set+=("$key")
        local ci
        for ci in "${!case_kind[@]}"; do
            record_fail "$cur_file" "${case_line[$ci]}" \
                "pattern '$cur_pattern' failed to compile: $pcrec_err"
            record_case_group_fail "$cur_file" "$ci" "pattern failed to compile"
            if [ -n "$RXTDUMP" ]; then
                local flat_err
                flat_err="$(printf '%s' "$pcrec_err" | tr '\n\t' '  ')"
                printf '%s\t%s\t%s\t%s\t%s\t%s\n' \
                    "$cur_file" "${case_line[$ci]}" "${case_kind[$ci]}" "refused" \
                    "REFUSED" "$flat_err" \
                    >> "$RXTDUMP"
            fi
        done
        return 0
    fi

    if [ ! -f "$mc" ] || [ ! -f "$batch_bdir/$px.h" ]; then
        local ci
        for ci in "${!case_kind[@]}"; do
            record_fail "$cur_file" "${case_line[$ci]}" \
                "pcrec exited 0 but did not produce gen.c/gen.h for pattern '$cur_pattern'"
            record_case_group_fail "$cur_file" "$ci" "gen.c/gen.h not produced"
        done
        return 0
    fi

    local ncaps
    ncaps="$(grep -oE "^#define ${upx}_NCAPS [0-9]+" "$batch_bdir/$px.h" | awk '{print $3}')"
    if [ -z "$ncaps" ]; then
        echo "$cur_file:$cur_pattern_line: HARNESS FAILURE: ${upx}_NCAPS not found in generated $px.h for pattern '$cur_pattern'" >&2
        local ci
        for ci in "${!case_kind[@]}"; do
            record_fail "$cur_file" "${case_line[$ci]}" "HARNESS FAILURE: ${upx}_NCAPS not found in $px.h"
            record_case_group_fail "$cur_file" "$ci" "${upx}_NCAPS not found in $px.h"
        done
        return 0
    fi

    vm_rerun "$mc" "$px"
    bm_prefix+=("$px")
    bm_line+=("$cur_pattern_line")
    bm_pattern+=("$cur_pattern")
    bm_ncaps+=("$ncaps")
    local packed="" ci
    for ci in "${!case_kind[@]}"; do
        packed+="${case_kind[$ci]}"$'\x01'"${case_line[$ci]}"$'\x01'"${case_subject[$ci]}"$'\x01'"${case_start[$ci]}"$'\x01'"${case_end[$ci]}"$'\x01'"${case_startpos[$ci]}"$'\x01'"${case_gspec[$ci]}"$'\x01'"${case_gucode[$ci]}"$'\n'
    done
    bm_cases+=("$packed")
    batch_n=$((batch_n + 1))

    if [ "$batch_n" -ge "$HARNESS_BATCH" ]; then
        flush_batch
    fi
}

flush_block() {
    # [DD-13b.W23.3] WHICH SPELLING OPENED THIS BLOCK, taken and CLEARED at
    # the top. The clear is what lets `pattern-esc` be a second opener
    # without editing the hash-pinned `pattern` arm: that arm calls this
    # function to close the PREVIOUS block before it sets its own state, so
    # clearing here leaves the flag at 0 for a plain `pattern` and the
    # `pattern-esc` arm re-raises it after its own flush.
    local blk_esc="$cur_pattern_esc"
    cur_pattern_esc=0
    # [DD-13b.W1.1] leg B: report what the parse understood and compile
    # NOTHING. Placed at the top of the one function every block already
    # passes through, so the dump cannot see a different set of blocks
    # than the runner does.
    if [ "$RXT_DUMP" = "1" ]; then
        rxt_dump_block
        return 0
    fi
    block_counter=$((block_counter + 1))
    local bdir="$WORKDIR/b$block_counter"
    mkdir -p "$bdir"

    # per-block compile options (the `flags` directive); an unsupported letter
    # is rejected at parse time, so this can only hold letters we map here
    local pflags=()
    [[ "$cur_flags" == *i* ]] && pflags+=(-i)
    [[ "$cur_flags" == *u* ]] && pflags+=(--ucp)
    # [DD-13b.W23.3] `pattern-esc`: THE STILL-ENCODED TEXT GOES THROUGH,
    # and NOTHING IN THIS FILE DECODES IT (format_design §2.19). A
    # `printf %b` approximation would be a SECOND escape vocabulary — a
    # different set from `\" \\ \n \t \r \f \v \xHH`, with its own opinion
    # about `\0` and `\e` — drifting from pcrec's by construction, with no
    # differential able to see it, because bash would be the only thing
    # that had ever read the bytes. pcrec decodes, once, and the `\x00`
    # refusal (K9) comes back as an ordinary compile diagnostic.
    block_pattern_source
    [ "$blk_esc" = "1" ] && [ "${PSRC[0]}" = "--pattern" ] && pflags+=(--pattern-esc)

    # per-block enabled modules (the `features` directive, MOD-0.3c). The
    # SPEC is validated once per distinct list against a trivially-valid
    # pattern, because pcrec refuses an unknown module name with exit 1 and
    # a perr block would read that as its expected rejection — a typo'd
    # features line must be a loud harness failure, never a quiet pass.
    if [ -n "$cur_features" ]; then
        if ! assoc_has features_seen "$cur_features"; then
            if pcrec_run "$PCREC" --features "$cur_features" -p rxfc -o "$bdir/featprobe.c" --pattern 'a' >/dev/null 2>&1; then
                assoc_set features_seen "$cur_features" ok
            else
                assoc_set features_seen "$cur_features" bad
            fi
        fi
        if [ "$(assoc_get features_seen "$cur_features")" = "bad" ]; then
            local i
            for i in "${!case_kind[@]}"; do
                record_fail "$cur_file" "${case_line[$i]}" \
                    "HARNESS FAILURE: --features '$cur_features' is not a valid enabled-set spec"
            done
            # [DD-13b.W1.1] A BLOCK WITH NO CASES STILL HAS TO FAIL, and
            # until this line it did not. The failure was recorded once
            # PER CASE, so a `perr` block — which by definition has no
            # m/n/... lines — recorded NOTHING and returned quietly, which
            # is precisely the "quiet pass" the comment above forbids. It
            # is also the worst block kind to lose it on: pcrec refuses an
            # unknown module name with exit 1, and exit 1 is exactly what
            # `perr` asserts, so the typo'd block would have gone on to
            # certify the typo rather than the pattern.
            #
            # Found by building a WITNESS for sabotage row S199, which
            # scored UNDETECTED because the corpus contains no invalid
            # features list to expose it. The fix is the general form of
            # what the loop above was reaching for: the failure belongs to
            # the BLOCK, so when there are no cases to hang it on it is
            # attributed to the block's own `pattern` line.
            if [ "${#case_kind[@]}" -eq 0 ]; then
                record_fail "$cur_file" "$cur_pattern_line" \
                    "HARNESS FAILURE: --features '$cur_features' is not a valid enabled-set spec (block has no cases; a perr block would otherwise have read pcrec's refusal of this typo as its own expected rejection)"
            fi
            return 0
        fi
        pflags+=(--features "$cur_features")
    fi
    # [INLINE-C] 1b the block's numbered-callout declarations.
    local co_d
    for co_d in "${cur_callouts[@]+"${cur_callouts[@]}"}"; do
        pflags+=(--callout "$co_d")
    done
    # [INLINE-C] stage 2 the file's code headers, and the section's code
    # grant (block_pattern_source: an entry's blocks, or a fragment's
    # through --include-block).
    for co_d in "${head_code_headers[@]+"${head_code_headers[@]}"}"; do
        pflags+=(--code-header "$co_d")
    done
    [ -n "$PSRC_ALLOW" ] && pflags+=(--allow-code="$PSRC_ALLOW")

    # [DD-14 wave A commit 3] the `engine`/`budget` directives -- the
    # minimal route to a corpus case that can reach `--engine=vm` with a
    # tiny budget, so `gu` has something to assert against without
    # inventing a new construct. Same "per-block, validated at parse time"
    # shape as flags/features above.
    # [DD-13b.W1.1] `encoding` (D58's per-pattern axis, format_design's W1
    # row). Per-COMPILE like every other directive here, never global: two
    # blocks in one file may use different encodings. MEASURED free — no
    # corpus block carries one today, so this appends nothing to any
    # existing invocation.
    [ -n "$cur_encoding" ] && pflags+=(--encoding="$cur_encoding")
    [ -n "$cur_engine" ] && pflags+=(--engine="$cur_engine")
    [ -n "$cur_stepbudget" ] && pflags+=(--step-budget="$cur_stepbudget")
    [ -n "$cur_framebudget" ] && pflags+=(--backtrack-frames="$cur_framebudget")
    # LAST, so a directive on the same axis wins — see the env-var block above.
    # shellcheck disable=SC2206
    [ -n "$RXTFLAGS" ] && pflags+=($RXTFLAGS)

    # [TT-4M] STEP 2c — HARNESS_BATCH's batching-eligibility decision,
    # computed HERE (before this block's own compile-time decision is made,
    # exactly where run.sh already computes cur_route per case), per
    # docs/design/tt4m_harness_batching.md item 1's three exclusions, now
    # FIVE (the fourth is [DD-13b.W23.3]'s `@file:`/`mc` exclusion below,
    # the fifth is [VAR] M10's var-bearing-pattern exclusion just below
    # this comment). A `perr` block never reaches gcc at all (checked by
    # pcrec's own exit code); an H11 target block gets a SEPARATE `pcrec
    # --source --target` artifact from a different pcrec invocation than
    # the one that would join a batch; a block carrying a routed cell (a
    # `frames-buffer=` directive, or a non-`default`/non-empty `RXTROUTE`
    # floor) cannot be served by this landing's dispatch.c, which only
    # reproduces the DEFAULT route. All five stay OUT of the batching unit
    # entirely, compiling/running exactly as today.
    if [ "$HARNESS_BATCH" -ge 1 ] && [ "$cur_is_perr" != "1" ] && [ "$blk_esc" != "1" ] &&
       [ "${PSRC[0]}" = "--pattern" ]; then
        local _batch_excluded=0
        # [VAR] M10 A FIFTH EXCLUSION, found live 2026-09-26 (test-axes'
        # first-ever HARNESS_BATCH run, [MECH-REACH]: dispatch_gen.sh
        # predates module `vars`, landed 2026-09-23): a var-bearing
        # artifact's `<prefix>_search` grows a trailing `vars, nvars`
        # pair (src/gen/emit_dfa.c's pcrec_vars_param_text, gated on
        # `cx->n_var_exps`, the SAME artifact-not-block discriminator
        # this file's own [VAR] M10 comment already established a few
        # hundred lines down for gen_cc's `-DRXT_HAS_VARS`) — a signature
        # `dispatch_gen.sh`'s hand-rolled `gen_dispatch_c` does not know
        # to model, and never has: it was ported from the STEP 1/2a
        # prototype ([TT-4M], 2026-09-08) with a fixed 4-argument call,
        # over a year before `${name}` existed. `pcrec_vars_is_doorway`
        # (src/parse/mod_vars.c) is purely lexical: a `$` immediately
        # followed by `{` in the UNESCAPED pattern text, outside a class,
        # is what makes `n_var_exps` nonzero — checked here at the BLOCK
        # level (same altitude as the `perr`/H11/routed-cell exclusions
        # above, decided before any compile, never per-case) via a plain
        # substring test on `cur_pattern`. Deliberately conservative in
        # the safe direction: `\$\{` or `[${]` would also match this
        # substring test without actually reaching the doorway, and the
        # cost of excluding a block that did not need it is nothing more
        # than one standalone compile instead of a batched one — the same
        # trade the `mc`/`@file:` exclusion already makes.
        case "$cur_pattern" in
            (*'${'*) _batch_excluded=1 ;;
        esac
        if [ "$_batch_excluded" = "0" ] && [ "${#head_target_def[@]}" -gt 0 ] && [ -n "$cur_name" ]; then
            local _hti
            for _hti in "${!head_target_def[@]}"; do
                if [ "${head_target_def[$_hti]}" = "$cur_name" ]; then
                    _batch_excluded=1
                    break
                fi
            done
        fi
        if [ "$_batch_excluded" = "0" ]; then
            local _bri
            for _bri in "${!case_kind[@]}"; do
                local _brt="${case_route[$_bri]:-}"
                if [ -n "$_brt" ] && [ "$_brt" != "default" ]; then
                    _batch_excluded=1
                    break
                fi
                # [DD-13b.W23.3] A FOURTH EXCLUSION, on the same ground as
                # the routed cell: `dispatch.c` reproduces the DEFAULT
                # driver invocation only — it has no `@`-prefixed subject
                # rule and no find-all mode — so a block carrying a
                # `@file:` subject or an `mc` count stays out of the
                # batching unit and compiles/runs exactly as today. It is
                # an exclusion rather than a dispatch.c change because
                # `tests/harness/dispatch_gen.sh` is the batching landing's
                # own generator and a second escape/counting vocabulary
                # inside it is the drift this format keeps declining.
                if [ -n "${case_file[$_bri]:-}" ] || [ "${case_kind[$_bri]}" = "mc" ] ||
                   [ "${case_kind[$_bri]}" = "mg" ]; then
                    _batch_excluded=1
                    break
                fi
            done
        fi
        if [ "$_batch_excluded" = "0" ]; then
            stage_block_for_batch
            return 0
        fi
    fi

    local pcrec_err
    # The budget is AXIS-AWARE (R23 V1): pcrec's own invocation used to carry a
    # bare hardcoded `timeout 60` that did not scale with the sanitizer axes,
    # which is the one compile a change to the compiler can actually slow down.
    # gen_timeout.sh derives it from the same flags everything else does, and
    # carries the measurement the numbers come from.
    pcrec_err="$("$TIMEOUT_BIN" "$(pcrec_timeout_secs)" "$(pcrec_lever_bin "$PCREC" "${pflags[@]+"${pflags[@]}"}")" -p rx "${pflags[@]+"${pflags[@]}"}" -o "$bdir/gen.c" "${PSRC[@]}" 2>&1 >/dev/null)"
    local pcrec_rc=$?

    if [ "$cur_is_perr" = "1" ]; then
        # exit 1 = clean rejection with a diagnostic; anything else (0 =
        # accepted, >=124 = timeout, 139 = crash, ...) is a failure — a crash
        # must never satisfy a perr expectation (R1 review P-C1)
        if [ $pcrec_rc -eq 1 ]; then
            # `perr N` also pins WHERE (rxt_format.md §1.5¶6). A glob, not
            # `=~`: this runs between the parser's match of the NEXT opener
            # line and its read of BASH_REMATCH, which `=~` would overwrite.
            if [ -n "$cur_perr_at" ] && [ -z "$RXTFLAGS" ] &&
               [[ "$pcrec_err" != *"(pattern offset $cur_perr_at)"* ]]; then
                record_fail "$cur_file" "$cur_pattern_line" \
                    "refused elsewhere than pattern offset $cur_perr_at (perr): '$cur_pattern': $pcrec_err"
                return 0
            fi
            [ "$VERBOSE" = "1" ] && echo "PASS $cur_file:$cur_pattern_line: perr '$cur_pattern'"
            record_pass
        elif [ $pcrec_rc -eq 0 ]; then
            record_fail "$cur_file" "$cur_pattern_line" \
                "expected pattern to fail to compile (perr) but pcrec succeeded: '$cur_pattern'"
        else
            record_fail "$cur_file" "$cur_pattern_line" \
                "pcrec CRASHED or timed out (exit $pcrec_rc) instead of cleanly rejecting: '$cur_pattern'"
        fi
        return 0
    fi

    if [ $pcrec_rc -ne 0 ]; then
        if [ $pcrec_rc -ge 124 ]; then
            echo "$cur_file:$cur_pattern_line: HARNESS FAILURE: pcrec crashed or timed out (exit $pcrec_rc) on pattern '$cur_pattern'" >&2
        fi
        local key="$cur_file:$cur_pattern_line"
        contains_fail "$key" || compile_fail_set+=("$key")
        local i
        for i in "${!case_kind[@]}"; do
            record_fail "$cur_file" "${case_line[$i]}" \
                "pattern '$cur_pattern' failed to compile: $pcrec_err"
            record_case_group_fail "$cur_file" "$i" "pattern failed to compile"
            # RXTDUMP ([CHK-2] extension, manager finding 2026-08-26): a
            # case whose BLOCK failed to compile never reaches the `out=`
            # line below, so a RXTDUMP consumer used to see nothing at all
            # for it — no record of WHY the case is missing, only that it
            # is (an axis-vs-default diff reads this as an undifferentiated
            # "LOST"). Dump the pcrec diagnostic itself, flattened to one
            # line (a TSV row, and a multi-line pcrec_ctx_fail message would
            # otherwise corrupt the format), with a sentinel `trc` field
            # (REFUSED, never a real exit code) so a consumer can tell "the
            # pattern was refused, here is why" apart from "the case ran
            # and gave up" (trc=3) or "the case ran and disagreed" (trc=0/1
            # with a different `out`).
            if [ -n "$RXTDUMP" ]; then
                local flat_err
                flat_err="$(printf '%s' "$pcrec_err" | tr '\n\t' '  ')"
                printf '%s\t%s\t%s\t%s\t%s\t%s\n' \
                    "$cur_file" "${case_line[$i]}" "${case_kind[$i]}" "refused" \
                    "REFUSED" "$flat_err" \
                    >> "$RXTDUMP"
            fi
        done
        return 0
    fi

    if [ ! -f "$bdir/gen.c" ] || [ ! -f "$bdir/gen.h" ]; then
        local i
        for i in "${!case_kind[@]}"; do
            record_fail "$cur_file" "${case_line[$i]}" \
                "pcrec exited 0 but did not produce gen.c/gen.h for pattern '$cur_pattern'"
            record_case_group_fail "$cur_file" "$i" "gen.c/gen.h not produced"
        done
        return 0
    fi

    local build_log build_rc
    # D45: the budget comes from tests/lib/gen_timeout.sh, not a number here.
    # It was a hardcoded 120 -- generous enough that the bounded-repeat
    # pathology (100+ minutes) would have tripped it, but only after two
    # minutes per case, and nothing else in the tree shared the number.
    #
    # [ART-SIZE.1b] gcc CPU/wall time for THIS EXACT compile, at
    # (measured, see tests/lib/size_count.sh's size_count_row header)
    # near-zero extra cost: bash's own `time` reserved word wraps the call
    # rather than re-running it, with TIMEFORMAT set to a fixed, parseable
    # one-line shape and its output redirected to a private file so it
    # cannot collide with gen_cc's own stderr (gen_cc captures the
    # compiler's stdout+stderr itself, into $GEN_CC_LOG, via an internal
    # command substitution — nothing escapes to this shell's real fd 2 for
    # `time` to mix with; verified empirically before wiring this in).
    # EVERYTHING below `time gen_cc` that computes a row is gated on
    # SIZELOG being set AND zero subprocesses beyond ONE (`size_count_row`,
    # which folds the size scan and stamp grep into a single awk call —
    # see its own header for the 8-spawns-to-1 measurement that made this
    # gate necessary): the CPU-time sum and the load reading are pure bash
    # builtins (`read` sourcing a file directly, `printf -v`, and stripping
    # decimal points to sum two fixed-3-decimal numbers as integer
    # milliseconds), so a plain run (SIZELOG unset) pays for exactly one
    # `time` builtin per compile and nothing else this block adds.
    # [VAR] M10 `-DRXT_HAS_VARS` EXACTLY WHEN THE ARTIFACT IS VAR-BEARING, and
    # THE ARTIFACT IS THE DISCRIMINATOR RATHER THAN THE BLOCK — a correction
    # the corpus made on its first run rather than a preference. The first
    # version asked whether the BLOCK carried `var` lines, which is a
    # different question and wrong in exactly the cell written to test it:
    # `^${prefix}-…$` with NO binding at all is the "an omitted name reads
    # UNSET" case, and its artifact HAS the trailing pair while its block has
    # no `var` line. It failed to compile, naming `too few arguments to
    # rx_search`.
    #
    # `<PREFIX>_NVARS` is the artifact's own stamp and is read the same way
    # `artifact_ncaps` reads `RX_NCAPS` one screen down. The header exists by
    # here: `pcrec` has already run and its gen.c/gen.h have already been
    # checked for above.
    local _var_def=""
    grep -q '^#define RX_NVARS ' "$bdir/gen.h" && _var_def="-DRXT_HAS_VARS"
    local _sz_tf
    _sz_tf="$WORKDIR/.sz_time.$$"
    {
        TIMEFORMAT='ARTSIZE_TIME %3R %3U %3S'
        # [VAR] M10 `-DRXT_HAS_VARS` EXACTLY WHEN THE BLOCK HAS BINDINGS, and
        # it gates only the CALL SHAPE: `<prefix>_search` gains a trailing
        # `vars, nvars` pair on a var-bearing artifact and not otherwise, so
        # one static driver has to be compiled against two signatures. The
        # BLOCK's own bindings are the right discriminator rather than a grep
        # of the artifact, because a block that binds a variable the pattern
        # never mentions is exactly the "unknown name is ignored" cell, and it
        # must still compile against the un-paired signature.
        manifest_load "$cur_file" "$bdir/gen.h" "$bdir" &&
        time gen_cc "$cur_pattern" "$CC" $GENCFLAGS $_var_def -I"$bdir" "${code_inc[@]+"${code_inc[@]}"}" -o "$bdir/t" "$SCRIPT_DIR/driver.c" "$bdir/gen.c" "${MANIFEST_OBJS[@]+"${MANIFEST_OBJS[@]}"}"
    } 2> "$_sz_tf"
    build_rc=$?
    build_log="$GEN_CC_LOG"
    if [ -n "$SIZELOG" ] && [ "$build_rc" -eq 0 ]; then
        local _sz_tag _sz_wall _sz_user _sz_sys _sz_cpu _sz_cpu_ms _sz_load1 _sz_row
        read -r _sz_tag _sz_wall _sz_user _sz_sys < "$_sz_tf"
        # Sum user+sys as integer milliseconds (both are fixed 3-decimal
        # strings from TIMEFORMAT's %3U/%3S — stripping the '.' turns
        # "6.995" into "6995" exactly): `10#` forces base-10 so a value
        # with a leading zero ("0.089" -> "0089") is never misread as
        # octal (bash's default for a leading-0 numeral, which would
        # error on an 8 or 9 digit). Falls back to 0 on a missing/short
        # read (a timed-out or crashed compile never reaches this branch,
        # since build_rc must be 0, but a malformed TIMEFORMAT line is
        # cheap to guard against explicitly).
        local _sz_ums _sz_sms
        _sz_ums="${_sz_user//./}"; _sz_sms="${_sz_sys//./}"
        _sz_cpu_ms=$(( 10#${_sz_ums:-0} + 10#${_sz_sms:-0} ))
        printf -v _sz_cpu '%d.%03d' "$((_sz_cpu_ms / 1000))" "$((_sz_cpu_ms % 1000))"
        _sz_load1="$(load1)"
        _sz_row="$(size_count_row "$bdir/gen.c" "$bdir/gen.h" rx)"
        # Pattern id is ROOT-RELATIVE, never absolute: a no-args (full
        # corpus) run discovers files via `find "$ROOT_DIR/tests" ...`
        # (absolute paths), while a targeted run's own argv is whatever
        # the caller typed (often already relative) — without stripping
        # $ROOT_DIR/ here, the SAME pattern would log under a DIFFERENT
        # id depending on which invocation shape produced the row, which
        # breaks scripts/size_diff's whole "compare the same pattern
        # across two logs" premise the moment a log is regenerated from a
        # different checkout path (a merge to main, a different worktree
        # name). `${cur_file#$ROOT_DIR/}` no-ops (leaves cur_file
        # unchanged) when it does not already start with `$ROOT_DIR/`, so
        # this is safe for every existing call shape.
        # $_sz_row already carries FOUR tab-separated fields of its own
        # (engine, rungs, prefilter, bytes — size_count_row's own header)
        # as ONE argument here, so this format string has 5 %s for 5
        # arguments, not 8 — the logical row is 8 TSV columns wide.
        printf '%s\t%s\t%s\t%s\t%s\n' \
            "${cur_file#$ROOT_DIR/}:$cur_pattern_line" "$_sz_row" "$_sz_cpu" "${_sz_wall:-}" "${_sz_load1:-0}" \
            >> "$SIZELOG"
        total_sizelog=$((total_sizelog + 1))
    fi
    rm -f "$_sz_tf"
    if [ "$build_rc" -ne 0 ]; then
        echo "$cur_file:$cur_pattern_line: HARNESS FAILURE: $CC failed to compile generated code for pattern '$cur_pattern'" >&2
        echo "$build_log" >&2
        local i
        for i in "${!case_kind[@]}"; do
            record_fail "$cur_file" "${case_line[$i]}" "compile failure (see above)"
            record_case_group_fail "$cur_file" "$i" "compile failure (see above)"
            dump_ccfail "$i" "$build_log"
        done
        return 0
    fi

    # [M4.5a] the artifact's DELIVERED capture-slot count, read straight from
    # the generated header — this is what makes a 'g' (LIVE) expectation on a
    # slot beyond it a HARD failure (population accounting) rather than a
    # silent skip, and what makes a 'gp' (pending-VM) expectation on such a
    # slot self-activate into a real check the moment RX_NCAPS grows to cover
    # it, with no corpus edit required.
    local artifact_ncaps
    artifact_ncaps="$(grep -oE '^#define RX_NCAPS [0-9]+' "$bdir/gen.h" | awk '{print $3}')"
    if [ -z "$artifact_ncaps" ]; then
        echo "$cur_file:$cur_pattern_line: HARNESS FAILURE: RX_NCAPS not found in generated gen.h for pattern '$cur_pattern'" >&2
        local i
        for i in "${!case_kind[@]}"; do
            record_fail "$cur_file" "${case_line[$i]}" "HARNESS FAILURE: RX_NCAPS not found in gen.h"
            record_case_group_fail "$cur_file" "$i" "RX_NCAPS not found in gen.h"
        done
        return 0
    fi

    # ---- [DD-13b.W1.2] H11: BUILD EVERY TARGET THAT NAMES THIS BLOCK ----
    #
    # One artifact per target, each through `pcrec --source --target`, each
    # in its OWN directory named `gen.c`/`gen.h` — so driver.c's
    # `#include "gen.h"` resolves per target off `-I` alone and needs no
    # header macro of its own. The PREFIX is passed as the two `-D`s
    # driver.c's own header block documents, both derived from one value
    # here, which is where their agreement lives.
    #
    # MEASURED FREE FOR THE CORPUS: 0 of the 179 files are head-bearing, so
    # `head_target_def` is empty in every one of them and this whole block
    # is one array-length test.
    local tgt_bin=() tgt_px=()
    if [ "${#head_target_def[@]}" -gt 0 ] && [ -n "$cur_name" ]; then
        local ti px upx tdir
        for ti in "${!head_target_def[@]}"; do
            [ "${head_target_def[$ti]}" = "$cur_name" ] || continue
            px="${head_target_prefix[$ti]}"
            upx="$(printf '%s' "$px" | LC_ALL=C tr '[:lower:]' '[:upper:]')"
            tdir="$bdir/tgt_$px"
            mkdir -p "$tdir"
            local tsrc_err tsrc_rc
            tsrc_err="$("$TIMEOUT_BIN" "$(pcrec_timeout_secs)" "$PCREC" "$cur_file" --target "$px" -o "$tdir/gen.c" 2>&1 >/dev/null)"
            tsrc_rc=$?
            if [ $tsrc_rc -ne 0 ] || [ ! -f "$tdir/gen.h" ]; then
                record_fail "$cur_file" "$cur_pattern_line" \
                    "HARNESS FAILURE: pcrec $cur_file --target $px failed (exit $tsrc_rc): $tsrc_err"
                continue
            fi
            if ! { manifest_load "$cur_file" "$tdir/gen.h" "$tdir" &&
                   gen_cc "$cur_pattern" "$CC" $GENCFLAGS -I"$tdir" \
                    -DRXT_PREFIX="$px" -DRXT_UPREFIX="$upx" \
                    -o "$tdir/t" "$SCRIPT_DIR/driver.c" "$tdir/gen.c" "${MANIFEST_OBJS[@]+"${MANIFEST_OBJS[@]}"}"; }; then
                record_fail "$cur_file" "$cur_pattern_line" \
                    "HARNESS FAILURE: $CC failed to build the driver for target '$px': $GEN_CC_LOG"
                continue
            fi
            # THE NAME IS ASSERTED HERE, on the artifact, not inferred: this
            # is the one place in the tree that has a target's declared
            # definition and that target's emitted `rx_info.name` side by
            # side. F9's corpus-wide sweep lives in tests/rxtsource/; this
            # is its per-target twin, and it is what makes "N targets -> N
            # artifacts, N prefixes, ONE name" checkable at all.
            local emitted_name
            emitted_name="$(LC_ALL=C grep -m1 '^    \.name = ' "$tdir/gen.c" | sed 's/.*= "\(.*\)",$/\1/')"
            if [ "$emitted_name" != "$cur_name" ]; then
                record_fail "$cur_file" "$cur_pattern_line" \
                    "target '$px' emits rx_info.name '$emitted_name' where the block it is built from is named '$cur_name'"
                continue
            fi
            tgt_bin+=("$tdir/t")
            tgt_px+=("$px")
            head_targets_built=$((head_targets_built + 1))
        done
    fi

    # [TT-4M] STEP 2c: the per-case loop is now run_case_loop (extracted
    # verbatim above this function so HARNESS_BATCH's batched path can share
    # it) — the unbatched call shape is unchanged, "$bdir/t" standalone.
    run_case_loop "$bdir/t" standalone
    vm_rerun "$bdir/gen.c" rx
}

# ---- [DD-13b.W23.3a] include SPLICE: expand each entry's own closure ------
#
# §1.10.2 rule 4: "after the entry's own body is parsed, each fragment's
# blocks are parsed and appended in include order, depth first" — and
# rule 5: a failure still prints the FRAGMENT's own file:line, which is
# why this does NOT concatenate text into one combined stream (that would
# need every diagnostic site in the per-file loop below to be told which
# physical file a given line came from). Instead it EXTENDS files[] in
# place: an entry keeps its own array slot, and each of its fragments
# (recursively, in include order, depth first) is inserted right after
# it — so the loop below, unmodified, processes each physical file with
# `$file` genuinely equal to that file's own path, and every diagnostic in
# it is correctly attributed for free. This also settles rule 1 for
# PROCS>1: a fragment reached only through an entry is never independently
# discovered (§1.10.2 rule 3 already dropped it from files[] above if it
# somehow was), so injecting it here is the ONLY way it is ever dispatched
# — as its own worker if PROCS>1, or its own turn of this same serial loop
# otherwise; either way it runs, and it runs under its own name.
#
# THE FOURTH FAILURE CLASS (§2.11): an unresolved include, a duplicate
# include, or a cycle anywhere in an entry's closure is a RESOLUTION
# failure, "scored as a pattern-compile failure for the block" — recorded
# against the ENTRY (rule 1: "the tally is the entry's") at line 1, added
# to compile_fail_set exactly as an ordinary whole-pattern compile failure
# is, and tagged `[resolution]` so it is visibly a fourth kind and not a
# fifth spelling of the four diagnostic CLASS tags (those are a property
# of ONE parse-time refusal; this is a property of a CLOSURE). An entry
# whose closure fails to complete still runs its OWN body — a broken
# fragment must not silently delete the entry's own cases too.
rxt_entry_count=0
rxt_fragment_count=0
rxt_expand_closure() {
    # rxt_expand_closure FILE SEEN_ASSOC_NAME -> appends FILE's own
    # direct-and-transitive include targets to the global rxt_expansion
    # array, in include order, depth first (`src/parse/rxt_source.c`'s
    # `closure_walk` is the sibling walk one leg over — same DFS order).
    # A resolved path already present in SEEN_ASSOC_NAME is a DUPLICATE or
    # a CYCLE (a DFS that never revisits a node cannot tell the two apart,
    # and §2.5 refuses both identically: "a second include of the same
    # resolved real path in one closure is REFUSED").
    local src="$1" seen="$2" probe
    probe="$(rxt_head_probe "$src")"
    [ -n "$probe" ] && ! rxt_is_opener "$probe" || return 0
    if ! rxt_list_source_cached "$src"; then
        rxt_expand_failed=1
        echo "$src: [resolution] this file's own head does not parse — its includer's closure cannot complete" >&2
        return 1
    fi
    while IFS=$'\t' read -r _k _l _n _v _rest; do
        [ "$_k" = "include" ] || continue
        if [ -z "$_n" ]; then
            rxt_expand_failed=1
            echo "$src:$_l: [resolution] 'include $_v' did not resolve" >&2
            return 1
        fi
        if assoc_has "$seen" "$_n"; then
            rxt_expand_failed=1
            echo "$src:$_l: [resolution] 'include $_v' repeats a file already in this closure ($_n) — a duplicate include or a cycle" >&2
            return 1
        fi
        assoc_set "$seen" "$_n" 1
        rxt_expansion+=("$_n")
        rxt_expand_closure "$_n" "$seen" || return 1
    done < <(printf '%s\n' "$RXT_LS_OUT" | LC_ALL=C grep -v '^#')
    return 0
}
# [INLINE-C] stage 3: each fragment's ENTRY (the file whose closure read
# it), for `--include-block` (block_pattern_source below).
assoc_new rxt_frag_entry
if [ "${#files[@]}" -gt 0 ]; then
    rxt_entry_count=${#files[@]}
    _rxt_new_files=()
    for _rxt_f in "${files[@]}"; do
        _rxt_new_files+=("$_rxt_f")
        rxt_entries+="$_rxt_f"$'\n'
        rxt_expansion=()
        rxt_expand_failed=0
        assoc_new rxt_closure_seen
        rxt_expand_closure "$_rxt_f" rxt_closure_seen
        if [ "$rxt_expand_failed" -eq 1 ]; then
            _rxt_key="$_rxt_f:1"
            contains_fail "$_rxt_key" || compile_fail_set+=("$_rxt_key")
            record_fail "$_rxt_f" 1 \
                "[resolution] this entry's include closure did not resolve — see the [resolution] line(s) above"
            continue
        fi
        for _rxt_frag in "${rxt_expansion[@]:-}"; do
            [ -n "$_rxt_frag" ] && _rxt_new_files+=("$_rxt_frag")
            [ -n "$_rxt_frag" ] && ! assoc_has rxt_frag_entry "$_rxt_frag" &&
                assoc_set rxt_frag_entry "$_rxt_frag" "$_rxt_f"
        done
        rxt_fragment_count=$((rxt_fragment_count + ${#rxt_expansion[@]}))
    done
    files=("${_rxt_new_files[@]}")
fi

# ---- parse and run each file ----------------------------------------------

for file in "${files[@]}"; do
    if [ ! -f "$file" ]; then
        echo "run.sh: file not found: $file" >&2
        continue
    fi
    cur_file="$file"
    cur_pattern=""
    cur_pattern_line=0
    cur_perr_at=""
    cur_is_perr=0
    cur_flags=""
    cur_features=""
    cur_engine=""
    cur_stepbudget=""
    cur_framebudget=""
    cur_name=""
    cur_exports=""
    cur_description=""
    cur_encoding=""
    cur_features_only=0
    cur_pattern_esc=0
    cur_route="$RXTROUTE"
    # [VAR] M10 declared at FILE scope as well as reset at every block, for
    # `set -u`'s sake: under bash 3.2 an array that has never been assigned is
    # unset, and `${#cur_vars[@]}` on one is a hard error — the same reason
    # every other array here is initialised at both places.
    cur_vars=()
    cur_callouts=()
    # [INLINE-C] stage 2 the file's `code-header` lines (from its
    # `--list-source` head rows, below) and the -I that finds a header
    # beside the file, set only when the file has such a line.
    head_code_headers=()
    code_inc=()
    case_kind=(); case_line=(); case_subject=(); case_start=(); case_end=(); case_startpos=()
    case_route=(); case_file=()
    have_block=0
    blocks_in_file=0
    # [DD-13b.W23.2] THE ATTACHMENT ARM's own state: the immediately
    # preceding NON-INDENTED content line's first token and its own line
    # number, which is the PARENT an indented line under it would attach
    # to (S1, format_design §1.2.1). Reset per file like every other
    # per-file state above -- a stale parent from the previous file would
    # misname the line an indented one continues.
    last_kind=""
    last_kind_line=0
    # [DD-13b.W23.3] THE ATTACHMENT STACK and the two CHILD-CONSUMPTION
    # devices the W23 productions are the first customers of.
    #
    # `att_ind[]` is one entry per OPEN ATTACHMENT LEVEL (leg A's `RxtFrame`
    # stack, `src/parse/rxt_source.c`'s S1), `att_tree[]` its OPEN-SUBTREE
    # bit. Level 0 is the file itself at indent 0. The stack is what makes a
    # DEDENT checkable at all: a line that pops back has to land EXACTLY on
    # an open level, which is what turns `aux_malformed_body.rxtin`'s
    # mis-indented aux line into a LOCAL error naming its own line rather
    # than into bytes nobody accounted for.
    #
    # `last_opens_scope`/`last_opens_tree` are the parent's own answer to
    # "may a deeper line attach to me": a `provenance`/`variant` line opens
    # a SCOPED body (leg A schema-checks it; legs B and C consume it —
    # format_design §2.14's own sentence, and `validated_by: pcrec` on every
    # one of those rows is where that split is published), and an `ext` line
    # opens an OPEN SUBTREE, inside which nothing is dispatched by anybody.
    #
    # `prose_open` is S3's opaque region, which is NOT the stack's business
    # and must not be: a region's lines may be RAGGED (`prose_ragged.rxtin`
    # asserts all three legs accept them), so the exact-indent rule the
    # stack enforces would refuse a shape all three legs accept. The extent
    # is leg A's `read_prose_region`: up to, and not including, the first
    # CONTENT line whose indent is <= the opener's, a BLANK line, or a
    # COMMENT line — a whitespace-only line ends nothing and is bytes.
    att_ind=(0)
    att_tree=(0)
    att_depth=1
    last_indent=0
    last_was_content=0
    last_opens_scope=0
    last_opens_tree=0
    prose_open=0
    prose_ind=0
    prose_nlines=0
    prose_dedent=-1
    prose_bad=0
    prose_text=""
    prose_owner=""
    prose_owner_line=0
    # [TT-4M] STEP 2c — the pending HARNESS_BATCH batch, reset PER FILE: a
    # batch never spans two files (docs/design/tt4m_harness_batching.md
    # item 1). By the time this loop reaches a new file, the previous
    # file's own end-of-file flush (below, alongside its own
    # `flush_block` call) has already emptied it — this reset is the
    # defensive floor, not the only place it happens.
    batch_n=0
    batch_bdir=""
    bm_prefix=(); bm_line=(); bm_pattern=(); bm_ncaps=(); bm_cases=()
    # [DD-13b.W1.1 r46sem finding 20] `name` IS IN THE FILE NAMESPACE
    # (docs/spec/rxt_format.md) and must be unique within the file. Reset
    # PER FILE, never per block -- the whole point is to catch a SECOND
    # block naming itself the same thing.
    assoc_new declared_names
    # [DD-13b.W23.3] the SUBJECT-ID namespace is PER FILE (format_design
    # §2.18: "the physical file that writes the line"), so a fragment's ids
    # are the fragment's and two files may name the same id for different
    # bytes without either being wrong.
    assoc_new subject_ids

    # ---- [DD-13b.W1.1] THE SEAM (w1_impl §1.1, the manager's ruling) ----
    #
    # This script gains NO HEAD ARMS and no head recogniser. For a file
    # whose first non-comment line is not `pattern`, it calls pcrec
    # `--list-source` ONCE, reads the `line` column of the FIRST `pattern`
    # row, and starts the loop below AT that line. The head is an
    # UNTOUCHED BYTE RANGE whose boundary comes from the one head parser.
    #
    # That is the whole point: the head grammar has exactly one
    # implementation, so the two cannot drift. What this script decides
    # for itself is only "is there a head at all" — one token compare
    # against `pattern`, which is not head syntax and cannot go stale as
    # the head grammar grows. Everything past that boundary is this
    # script's own business, unchanged.
    #
    # MEASURED: 0 of the corpus's 179 files are head-bearing, so the call
    # is never made and all 179 take a byte-identical code path. That zero
    # is asserted TWICE and from two sources in
    # tests/rxtsource/run_rxtsource_tests.sh — an external count of what
    # pcrec was actually invoked with, and an independent census of the
    # corpus — because a counter that shares a source with the thing it
    # counts cannot see machinery that is simply absent.
    #
    # THE `line` COLUMN IS LOAD-BEARING, which is why it has its own
    # sabotage row: reported too early, the loop starts on a head line and
    # the catch-all hard-errors; too late with one block, the P-C2 floor
    # fires; too late with several, the `have_block` guard above catches
    # what used to be silent.
    head_skip=0
    head_probe=""
    # [DD-13b.W1.2] reset PER FILE, like every other per-file state above:
    # a stale inventory would make one file's targets fire on the next.
    head_target_prefix=()
    head_target_def=()
    head_targets_built=0
    while IFS= read -r probe_line || [ -n "$probe_line" ]; do
        case $probe_line in
            '#'*) continue ;;
        esac
        case $probe_line in
            *[![:space:]]*) ;;
            *) continue ;;
        esac
        head_probe=${probe_line%%[[:space:]]*}
        break
    done < "$file"

    if [ -n "$head_probe" ] && ! rxt_is_opener "$head_probe"; then
        # [K37/D45] `pcrec_run`, on ONE line. The bound was there before
        # (an explicit $TIMEOUT_BIN) but split across a continuation, and
        # the structural check reads a LINE — so it correctly reported an
        # unbounded-looking invocation. Routing through the house wrapper
        # is the fix the check names, and it is better anyway: one place
        # decides what a pcrec invocation's budget is.
        #
        # [DD-13b.W23.3a] THROUGH THE CACHE, not a second bare call: the
        # entry-set subtraction pass and the closure-expansion walk above
        # both already called `--list-source` on every head-bearing file
        # they touched, and a head-bearing file with no `include` at all
        # is the common case this cache must not tax — `rxt_list_source_
        # cached` is the one function every reader of a file's head goes
        # through, so "one call per file" (`sem10`/`head`'s own count) is
        # a PROPERTY of that function rather than a count three call sites
        # each had to remember to keep.
        ls_out=""
        if ! rxt_list_source_cached "$file"; then
            # THE CALL FAILED. A distinct observable from "the file has no
            # pattern rows" (below): different exit status, and pcrec's own
            # diagnostic — which names the file, the line and the construct
            # — is carried through verbatim rather than replaced. [tri86
            # triage, 2026-09-28]: no second bare call here any more —
            # `rxt_list_source_cached` now caches a FAILURE (and its
            # diagnostic text) the same as a success, so $RXT_LS_OUT
            # already carries it; a second real invocation just to fetch
            # the same text pcrec already printed once was this file's own
            # documented "one call per file" property failing to hold for
            # exactly the population (a genuinely unparseable head) it
            # existed to serve.
            ls_out="$RXT_LS_OUT"
            record_fail "$file" 1 \
                "HARNESS FAILURE: pcrec --list-source failed on this head-bearing file: $ls_out"
            continue
        else
            ls_out="$RXT_LS_OUT"
        fi
        head_body_line="$(printf '%s\n' "$ls_out" \
            | LC_ALL=C awk -F'\t' '$1 == "pattern" { print $2; exit }')"
        # ---- [DD-13b.W1.2] H11: THE TARGET INVENTORY ----
        #
        # A head-bearing file may declare `target <prefix> = <definition>`
        # lines. This script does not parse them — it reads them off the
        # SAME `--list-source` call it already made for the body boundary,
        # so the seam ruling is unchanged: pcrec owns the head grammar and
        # this script owns nothing but the columns' names.
        #
        # WHAT IT DOES WITH THEM IS A CROSS-CHECK, NOT A SECOND SET OF
        # EXPECTATIONS. The ordinary per-block compile is untouched; every
        # target naming a block is additionally built, through
        # `pcrec --source --target`, and required to ANSWER IDENTICALLY on
        # that block's own cases. §6.3's three-config file is exactly that
        # shape, and its "identity between them is a free control" is this
        # loop. A second expectation vocabulary would have had to say which
        # target an `m` line meant; agreement needs no vocabulary at all.
        head_target_prefix=()
        head_target_def=()
        while IFS=$'\t' read -r _k _l _n _v _rest; do
            if [ "$_k" = "code-header" ]; then
                head_code_headers+=("$_n:$_v")
                code_inc=(-I"$(cd "$(dirname "$file")" && pwd)")
            fi
            [ "$_k" = "target" ] || continue
            head_target_prefix+=("$_n")
            head_target_def+=("$_v")
        done < <(printf '%s\n' "$ls_out" | LC_ALL=C grep -v '^#')
        if [ -z "$head_body_line" ]; then
            # A HEAD AND NO PATTERN BLOCKS. The grammar permits it (a pure
            # library file, or an `analysis` bundle, is exactly that
            # shape), so it is not an error HERE — the whole file is head,
            # nothing is parsed below, and blocks_in_file stays 0. [tri86
            # triage, 2026-09-28]: the P-C2 floor at the end of this loop
            # reads this exact sentinel (RXT_SKIP_WHOLE_FILE) to tell
            # "declared head-only" apart from "a corpus file that forgot
            # its cases", the DECLARATION-based recognition findb2tri
            # (8803ab8e) filed as a follow-up rather than built — but ONLY
            # UNDER `--dump` (RXT_DUMP=1), whose own reason for running at
            # all ("does the corpus PARSE") does not care whether a file
            # ran zero cases; an ordinary run still fails a head-only file
            # on this floor, by design (tests/rxtsource/fixtures/
            # head_only.rxtin: "a file that runs nothing must not read as
            # a clean pass"). Two observables, never confused, and never
            # confused with a third question ("was this file asked to
            # RUN anything at all").
            head_skip=$RXT_SKIP_WHOLE_FILE
        else
            head_skip=$((head_body_line - 1))
        fi
    fi

    # [DD-13b.W23.2, §1.8 FOLD-IN 1] A NUL BYTE ANYWHERE IN THE FILE IS
    # DETECTED HERE, ONCE, BEFORE ANY LINE IS READ — matching leg A
    # (`src/parse/rxt_source.c`'s `slurp_lines`, a whole-file scan ahead
    # of the line split) rather than a per-line or decoder-scoped test.
    # §1.8 item 3's rule: the NUL rule has ONE SCOPE IN ALL THREE LEGS,
    # the whole file, before any line is interpreted — a decoder-scoped
    # test would see a NUL inside a quoted subject and never one in a `#`
    # comment line, which is exactly `nul_in_comment.rxtin`'s own point.
    # Bash's `read` silently DROPS a NUL from whatever it reads, so
    # without this scan `pattern ab<NUL>cd` parses as `ab`, exit 0 — the
    # defect `docs/design/dd13_format/rxtnul_report.md:140-155` named and
    # left to this step. `tr -d` is the cheapest whole-file NUL probe
    # available in this loop's own vocabulary (the fixture twin below
    # already uses the identical idiom to build the NUL-free control).
    if [ "$(LC_ALL=C tr -d '\000' < "$file" | wc -c)" != "$(wc -c < "$file")" ]; then
        record_fail_class value-shape "$file" 0 "embedded NUL byte in .rxt source file"
        continue
    fi

    # [DD-13b.W23.2] THE ATTACHMENT ARM — S1, ahead of first-token
    # dispatch (format_design §1.2.1). A line with leading whitespace is
    # CONTENT ATTACHING TO SOMETHING, never a directive in its own right,
    # and nothing this build's BLOCK scope declares admits a child (every
    # BLOCK-scope kind at this pin is `children: none`) — so an indented
    # line is ALWAYS a structural error and the only question is WHICH
    # one: before the first `pattern` there is no PARENT at all
    # (structure-attachment); once a block is open the parent is the
    # immediately preceding CONTENT line, which the schema says takes no
    # continuation (schema-constraint), named by ITS OWN kind and line.
    # A leading TAB never opens an indent at all (S0): refused the same
    # way, naming the tab, before either of those two questions is asked.
    lineno=0
    while IFS= read -r line || [ -n "$line" ]; do
        lineno=$((lineno + 1))
        [ "$lineno" -le "$head_skip" ] && continue

        # [DD-13b.W23.3] S3 — AN OPEN PROSE REGION SWALLOWS THE LINE BEFORE
        # ANYTHING ELSE LOOKS AT IT, which is what "opaque" means: S0 does
        # not classify it, S1 does not attach it, no arm tokenises it. The
        # extent is leg A's `read_prose_region` — the region ends at the
        # FIRST of a CONTENT line whose indent is <= the opener's, a BLANK
        # line, or a COMMENT line; a whitespace-only line ends nothing and
        # is bytes. The ending line is NOT consumed: it falls through and is
        # read as whatever it is.
        if [ "$prose_open" = "1" ]; then
            if [ -z "$line" ] || [ "${line:0:1}" = "#" ]; then
                prose_finish
            elif [[ "$line" =~ ^[[:space:]]+$ ]]; then
                prose_take "$line"
                continue
            else
                _pr_ws="${line%%[! ]*}"
                if [ "${#_pr_ws}" -gt "$prose_ind" ]; then
                    prose_take "$line"
                    continue
                fi
                prose_finish
            fi
        fi

        # S0: a BLANK line and a COMMENT each CLOSE every open attachment and
        # return to indent 0 (leg A's `ndepth = 1`); a WHITESPACE-ONLY line
        # is INERT and disturbs nothing.
        if [ -z "$line" ] || [ "${line:0:1}" = "#" ]; then
            att_ind=(0); att_tree=(0); att_depth=1
            last_was_content=0; last_indent=0; last_kind=""
            last_opens_scope=0; last_opens_tree=0
            continue
        fi
        [[ "$line" =~ ^[[:space:]]+$ ]] && continue

        indent_run="${line%%[! ]*}"
        cur_ind=${#indent_run}
        if [ "${line:$cur_ind:1}" = "$RXT_TAB" ]; then
            record_fail_class structure-attachment "$file" "$lineno" \
                "indentation is spaces; this line is indented with a TAB (a tab inside a value is still data, but a tab in the indentation has no agreed depth)"
            continue
        fi

        # [DD-13b.W23.3] S1 — ATTACHMENT, over the stack rather than over one
        # remembered indent. A deeper line is a CHILD of the line above and
        # is admitted only when that line's kind says so; a shallower one
        # POPS back and must land EXACTLY on an open level, which is the half
        # a single `last_indent` could not express and the half that makes a
        # mis-indented line inside an aux body a LOCAL error.
        if [ "$last_was_content" = "1" ] && [ "$cur_ind" -gt "$last_indent" ]; then
            if [ "${att_tree[$((att_depth - 1))]}" = "1" ] || [ "$last_opens_tree" = "1" ]; then
                # inside an OPEN SUBTREE (or at its root): every depth below
                # is more subtree, and nothing in it is ever dispatched.
                att_ind+=("$cur_ind"); att_tree+=(1); att_depth=$((att_depth + 1))
            elif [ "$last_opens_scope" = "1" ]; then
                att_ind+=("$cur_ind"); att_tree+=(0); att_depth=$((att_depth + 1))
            elif [ "$have_block" != "1" ] && [ "$att_depth" -eq 1 ]; then
                record_fail_class structure-attachment "$file" "$lineno" \
                    "this line is indented and nothing above it is open to attach it to (a blank line, a comment or the start of the file closes every attachment)"
                continue
            elif [ -n "$last_kind" ]; then
                # [DD-13b.W23.2 FINDING] leg A's OWN `rxt_source.c:1169`
                # files this under RXTD_STRUCTURE, not RXTD_SCHEMA_CONSTRAINT
                # -- the fixture table in `w23_impl.md` §3.2 says
                # `indent_under_m.rxtin` should be schema-constraint, and the
                # DELIVERED W23.1 code disagrees with its own design note.
                # Legs B and C match leg A (the schema table is leg A's,
                # deliberately -- §2.25.5), which we must not re-edit here;
                # the discrepancy is reported rather than improvised past.
                record_fail_class structure-attachment "$file" "$lineno" \
                    "indented line continues nothing ('$last_kind' takes no continuation, declared on line $last_kind_line)"
                continue
            else
                record_fail_class structure-attachment "$file" "$lineno" \
                    "indented line continues nothing (the declaration above it takes no continuation)"
                continue
            fi
        else
            while [ "$att_depth" -gt 1 ] && [ "$cur_ind" -lt "${att_ind[$((att_depth - 1))]}" ]; do
                att_depth=$((att_depth - 1))
                unset 'att_ind[att_depth]'
                unset 'att_tree[att_depth]'
            done
            if [ "$cur_ind" -ne "${att_ind[$((att_depth - 1))]}" ]; then
                if [ "$have_block" != "1" ] && [ "$att_depth" -eq 1 ]; then
                    record_fail_class structure-attachment "$file" "$lineno" \
                        "this line is indented and nothing above it is open to attach it to (a blank line, a comment or the start of the file closes every attachment)"
                else
                    # [DD-13b.W23.3] A RAGGED DEDENT IS ITS OWN SENTENCE, in
                    # all three legs. This arm is a line closing back to a
                    # depth NOBODY OPENED, which is a different mistake from
                    # "the line above takes no continuation" and has a
                    # different repair — and inside an OPEN SUBTREE, where no
                    # kind takes or refuses continuation, the shared sentence
                    # named a rule the subtree does not have.
                    record_fail_class structure-attachment "$file" "$lineno" \
                        "this line is indented $cur_ind, which closes back to a depth nothing opened (the enclosing level is indented ${att_ind[$((att_depth - 1))]}); indentation must return to a depth already open"
                fi
                continue
            fi
        fi
        last_indent=$cur_ind
        last_was_content=1
        last_opens_scope=0
        last_opens_tree=0
        cur_tok="${line:$cur_ind}"
        cur_tok="${cur_tok%%[ $RXT_TAB]*}"
        last_kind="$cur_tok"
        last_kind_line=$lineno

        # [DD-13b.W23.3] INSIDE A CONSUMED BODY NOTHING IS DISPATCHED.
        # `provenance` and `variant` are schema-checked by leg A alone
        # (`validated_by: pcrec` on every row in those scopes — the
        # RECOGNISE-vs-VALIDATE split format_design §2.14 states and §2.24's
        # D4 table publishes), and an `ext` body is interpreted by nobody at
        # all. What legs B and C owe is the EXTENT, so the body's lines do
        # not reach the arm chain as orphans — and a body line whose value is
        # a bare `|` still opens a prose region, because a `variant`'s
        # `note |` sits at indent 2 and its continuation must not escape.
        # NEVER inside an OPEN SUBTREE: there a bare `|` is the literal byte
        # (`aux_literal_pipe.rxtin`).
        if [ "$att_depth" -gt 1 ]; then
            if [ "${att_tree[$((att_depth - 1))]}" != "1" ]; then
                case " description license-note adaptation attribution note " in
                    *" $cur_tok "*)
                        _pv="${line:$((cur_ind + ${#cur_tok}))}"
                        _pv="${_pv#"${_pv%%[! $RXT_TAB]*}"}"
                        _pv="${_pv%"${_pv##*[! $RXT_TAB]}"}"
                        if [ "$_pv" = "|" ]; then
                            prose_open=1; prose_ind=$cur_ind; prose_nlines=0
                            prose_dedent=-1; prose_bad=0
                            prose_text=""; prose_owner=""
                            prose_owner_line=$lineno
                        fi
                        ;;
                esac
            fi
            continue
        fi

        # [DD-13b.W1.1 / R-COMPAT-1] Everything between these two markers is
        # the arm chain 3,265 existing blocks and 26,691 existing expectation
        # lines are parsed by. MEASURED: 17 `[[ =~ ]]` elif arms plus the
        # catch-all `else` — the design note says "13", which was never the
        # count; the marker is deliberately named without a number so it
        # cannot go stale again as arms are appended. It is HASH-PINNED by
        # tests/rxtsource/run_rxtsource_tests.sh, so a change here cannot
        # land unnoticed. The pin is over the TEXT BETWEEN THE MARKERS and
        # not over a line range, deliberately: this very step edits inside
        # the region (the `have_block` guard, `features only`), and a
        # line-range hash would be broken by the change it exists to protect.
        # New arms are appended AFTER the END marker; edits INSIDE the region
        # are changes to the arms R-COMPAT-1 protects and are meant to move
        # the hash, which is what forces a deliberate re-pin. The update rule
        # lives in the check's own failure message, where a person looking at
        # the failure will actually read it. This explanation sits ABOVE the
        # marker on purpose: the pin covers the ARMS, and prose about the pin
        # should not be able to move the pin.
        # --- BEGIN PINNED ARM REGION (w1 N3) ---
        if [[ "$line" =~ ^pattern\ (.*)$ ]]; then
            [ "$have_block" = "1" ] && flush_block
            blocks_in_file=$((blocks_in_file + 1))
            cur_pattern="${BASH_REMATCH[1]}"
            cur_pattern_line=$lineno
            cur_perr_at=""
            cur_is_perr=0
            cur_flags=""
            cur_features=""
            cur_engine=""
            cur_stepbudget=""
            cur_framebudget=""
            # [DD-13b.W1.1] the three new block-scoped directives reset with
            # the block exactly as the five above do — block-scoped means
            # block-scoped, and a directive that carried to the next block
            # would compile the following pattern under something nobody
            # wrote (S-C3's shape, one directive over).
            cur_name=""
            cur_exports=""
            cur_description=""
            # [DD-13b.W23.2, §1.8 FOLD-IN 1] A SECOND `description` LINE
            # IN ONE BLOCK IS NOW REFUSED, naming both lines -- the M5
            # gap this step closes for legs B and C (leg A closed it at
            # [RXTDUP], `docs/design/dd13_format/rxtnul_report.md`).
            # Before this fix the second silently WON, `cur_description`
            # being a single field unconditionally overwritten; this line
            # is what a duplicate check needs and a bare string cannot
            # give it, the FIRST line's own number.
            cur_description_line=0
            cur_encoding=""
            cur_features_only=0
            # [DD-14.FB] the route resets with the block, like every other
            # directive here — and resets to RXTROUTE, not to "default", so
            # the env axis is a floor a block can raise rather than a setting
            # the first `pattern` line silently discards.
            cur_route="$RXTROUTE"
            cur_vars=()
            cur_callouts=()
            case_kind=(); case_line=(); case_subject=(); case_start=(); case_end=(); case_startpos=(); case_gspec=(); case_gucode=(); case_route=()
            have_block=1
        elif [[ "$line" =~ ^flags[[:space:]]+([a-zA-Z]+)[[:space:]]*$ ]]; then
            # per-block compile options. Only `i` (case-insensitive, OS-1) is
            # defined; an unknown letter is a HARD error rather than a silent
            # no-op, because a silently-dropped flag would compile the wrong
            # automaton and the block's expectations would then be verified
            # against something nobody asked for.
            # capture BEFORE any further [[ =~ ]] — that would clobber
            # BASH_REMATCH out from under us
            flag_letters="${BASH_REMATCH[1]}"
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'flags' line before any pattern block"
            elif ! [[ "$flag_letters" =~ ^(i|u|iu|ui)$ ]]; then
                # [UCP] `u` is `--ucp` (PCRE2_UCP, module `ucp`); each
                # letter at most once, in either order.
                record_fail_class value-shape "$file" "$lineno" \
                    "unknown flag letter(s) '$flag_letters' (only 'i' and 'u' are defined)"
            else
                cur_flags="$flag_letters"
            fi
        elif [[ "$line" =~ ^features[[:space:]]+([a-zA-Z0-9,_-]+)[[:space:]]*$ ]]; then
            # captured BEFORE any further [[ =~ ]] clobbers BASH_REMATCH
            feat_list="${BASH_REMATCH[1]}"
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'features' line before any pattern block"
            else
                cur_features="$feat_list"
            fi
        elif [[ "$line" =~ ^engine[[:space:]]+vm[[:space:]]*$ ]]; then
            # [DD-14 wave A commit 3] the minimal ROUTE §10.3 asks for: a
            # block-scoped directive letting a case reach --engine=vm, the
            # same shape as `flags`/`features` (per-block, does not carry to
            # the next block, unknown value is a hard error). Only "vm" is
            # defined -- there is no `--engine=dfa` cell this wave needs.
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'engine' line before any pattern block"
            else
                cur_engine="vm"
            fi
        elif [[ "$line" =~ ^engine[[:space:]] ]]; then
            record_fail_class value-shape "$file" "$lineno" \
                "unknown 'engine' value (only 'vm' is defined)"
        elif [[ "$line" =~ ^budget[[:space:]]+steps=([0-9]+)[[:space:]]*$ ]]; then
            # [DD-14 wave A commit 3] the minimal BUDGET knob §10.3 asks
            # for, mirroring tests/vm/run_vm_tests.sh's own `--step-budget=N`
            # / `--backtrack-frames=N` cells (that file's `build()` calls the
            # SAME two pcrec flags this line and the next route into pflags)
            # -- this is the .rxt corpus's first way to reach either one.
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'budget' line before any pattern block"
            else
                cur_stepbudget="${BASH_REMATCH[1]}"
            fi
        elif [[ "$line" =~ ^budget[[:space:]]+frames=([0-9]+)[[:space:]]*$ ]]; then
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'budget' line before any pattern block"
            else
                cur_framebudget="${BASH_REMATCH[1]}"
            fi
        elif [[ "$line" =~ ^budget[[:space:]] ]]; then
            record_fail_class value-shape "$file" "$lineno" \
                "unknown 'budget' spec (only 'steps=<n>' and 'frames=<n>' are defined)"
        elif [[ "$line" =~ ^frames-buffer=(.*)$ ]]; then
            # [DD-14.FB] (D71 item 2, spec §10) THE ENTRY ROUTE, and it is
            # POSITIONAL WITHIN THE BLOCK rather than block-wide: it applies to
            # the cases BELOW it until another one changes it. That is what
            # lets one block hold the pair the design asks for -- the same
            # pattern and the same subject giving `gu frames` through
            # `<prefix>_search` and `m` through `<prefix>_search_in` with a
            # bigger buffer -- with ONE compile of ONE artifact, so the two
            # cells differ in the entry called and in nothing else. A
            # block-scoped directive could not express that pair at all, and a
            # per-case-kind spelling (`mb`, `nb`, `gub`, ...) would multiply
            # the corpus's case kinds by the number of routes, which is the
            # parallel-mechanism shape the house rule forbids.
            #
            # `budget frames=N` is NOT this and does not overlap it: that flag
            # sizes the ARTIFACT (it is `--backtrack-frames=N`, a compile-time
            # capacity), where this sizes the CALL. A block can carry both.
            route_spec="${BASH_REMATCH[1]}"
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'frames-buffer=' line before any pattern block"
            elif ! valid_route "$route_spec"; then
                record_fail_class value-shape "$file" "$lineno" \
                    "unknown 'frames-buffer=' route '$route_spec' (want default, null, <n>, or <frames>,<trail>)"
            else
                cur_route="$route_spec"
            fi
        elif [[ "$line" =~ ^perr[[:space:]]*$ ]]; then
            # [DD-13b.W1.1] THE `have_block` GUARD, generalised. Six of the
            # directive arms above already carried it and the CASE arms did
            # not, so a case line with no open block was silently DROPPED
            # rather than refused — the EOF flush is gated on have_block too,
            # so those cases simply never ran and nothing counted them. This
            # is the GENERAL form of a guard seven arms already had, not a
            # new special case. MEASURED FREE: 0 of the corpus's 26,691 case
            # lines precede a `pattern` line, so no existing file can reach
            # any of these new branches. It is what makes S-C10's "line
            # reported too late, several blocks" case LOUD instead of silent.
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'perr' line before any pattern block"
            elif [ "$cur_is_perr" = "1" ]; then
                record_fail_class schema-constraint "$file" "$lineno" "a pattern block has one 'perr'"
            else
                cur_is_perr=1
            fi
        elif [[ "$line" =~ ^m[[:space:]]+\"(.*)\"[[:space:]]+([0-9]+)[[:space:]]+([0-9]+)[[:space:]]*$ ]]; then
            # [DD-13b.W1.1] the `have_block` guard (see the `perr` arm
            # above for why the case arms lacked it and what it makes loud).
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'m' line before any pattern block"
            else
                case_kind+=("m")
                case_line+=("$lineno")
                case_subject+=("${BASH_REMATCH[1]}")
                case_start+=("${BASH_REMATCH[2]}")
                case_end+=("${BASH_REMATCH[3]}")
                case_startpos+=("0")
                case_gspec+=("")
                case_gucode+=("")
                case_route+=("$cur_route")
            fi
        elif [[ "$line" =~ ^n[[:space:]]+\"(.*)\"[[:space:]]*$ ]]; then
            # [DD-13b.W1.1] the `have_block` guard (see the `perr` arm
            # above for why the case arms lacked it and what it makes loud).
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'n' line before any pattern block"
            else
                case_kind+=("n")
                case_line+=("$lineno")
                case_subject+=("${BASH_REMATCH[1]}")
                case_start+=("")
                case_end+=("")
                case_startpos+=("0")
                case_gspec+=("")
                case_gucode+=("")
                case_route+=("$cur_route")
            fi
        elif [[ "$line" =~ ^ms[[:space:]]+([0-9]+)[[:space:]]+\"(.*)\"[[:space:]]+([0-9]+)[[:space:]]+([0-9]+)[[:space:]]*$ ]]; then
            # [DD-13b.W1.1] the `have_block` guard (see the `perr` arm
            # above for why the case arms lacked it and what it makes loud).
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'ms' line before any pattern block"
            else
                case_kind+=("m")
                case_line+=("$lineno")
                case_startpos+=("${BASH_REMATCH[1]}")
                case_subject+=("${BASH_REMATCH[2]}")
                case_start+=("${BASH_REMATCH[3]}")
                case_end+=("${BASH_REMATCH[4]}")
                case_gspec+=("")
                case_gucode+=("")
                case_route+=("$cur_route")
            fi
        elif [[ "$line" =~ ^ns[[:space:]]+([0-9]+)[[:space:]]+\"(.*)\"[[:space:]]*$ ]]; then
            # [DD-13b.W1.1] the `have_block` guard (see the `perr` arm
            # above for why the case arms lacked it and what it makes loud).
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'ns' line before any pattern block"
            else
                case_kind+=("n")
                case_line+=("$lineno")
                case_startpos+=("${BASH_REMATCH[1]}")
                case_subject+=("${BASH_REMATCH[2]}")
                case_start+=("")
                case_end+=("")
                case_gspec+=("")
                case_gucode+=("")
                case_route+=("$cur_route")
            fi
        elif [[ "$line" =~ ^gu[[:space:]]+internal([[:space:]]|$) ]]; then
            # [DD-14 wave A commit 3] refused BY NAME, not by falling through
            # to the unparseable-line catch-all below: nothing may EXPECT an
            # internal error. PCREC_ERR_INTERNAL is the artifact catching its
            # OWN analysis/emission bug, never a planned outcome a corpus
            # block gets to rely on -- that is what tests/mech's sabotage
            # rows are for (S136 exercises this exact code today). A clear,
            # named refusal here is the same discipline `flags`'s unknown-
            # letter check already applies two elif arms up.
            record_fail_class value-shape "$file" "$lineno" \
                "'gu internal' is refused: PCREC_ERR_INTERNAL is the artifact catching its own inconsistency, never a planned outcome a .rxt block may EXPECT (docs/testing.md's 'gu' directive; see tests/mech/sabotages/S136 for how this code IS exercised)"
        elif [[ "$line" =~ ^gu[[:space:]]+(steps|frames|work|recurse|unset-var)[[:space:]]+\"(.*)\"[[:space:]]*$ ]]; then
            # [DD-14 wave A commit 3, §10.3] asserts the search GAVE UP with
            # this TYPED code, scored against driver.c's exit 3 + printed
            # word instead of the default HARD failure that branch below
            # gives every other case kind. Same shape as m/n: one directive
            # line naming a subject, startpos fixed at 0 (no `gus` variant --
            # nothing in this wave's landing bar needs one, and D42.3's own
            # "getting the partition wrong costs a renumber, not more" spirit
            # says add the knob when a real cell needs it, not speculatively).
            # [VAR] `unset-var` JOINS THE CODE SET, and it is the first
            # member that is NOT a give-up: `PCREC_ERR_UNSET_VAR` sits BELOW
            # `PCREC_ERR_FLOOR` and means the call was REFUSED before
            # anything was attempted. A corpus block MAY expect it — unlike
            # `internal` one arm up — because it is the CALLER's own doing
            # and is exactly what a `var-unset` line is written to produce.
            # `gu` is the right directive for it rather than a new one: this
            # line kind already means "the search returned a typed negative
            # code and here is which", and adding a second directive for a
            # second class of negative code would be two spellings of one
            # question.
            # [DD-13b.W1.1] the `have_block` guard (see the `perr` arm
            # above for why the case arms lacked it and what it makes loud).
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'gu' line before any pattern block"
            else
                case_kind+=("gu")
                case_line+=("$lineno")
                case_subject+=("${BASH_REMATCH[2]}")
                case_start+=("")
                case_end+=("")
                case_startpos+=("0")
                case_gspec+=("")
                case_gucode+=("${BASH_REMATCH[1]}")
                case_route+=("$cur_route")
            fi
        elif [[ "$line" =~ ^(gp|g)[[:space:]]+([0-9]+)[[:space:]]+(-1|[0-9]+)[[:space:]]+(-1|[0-9]+)[[:space:]]*$ ]]; then
            # [M4.5a] capture-group expectation attached to the MOST RECENT
            # m/ms case in this block. 'g' = LIVE (must be checkable now: a
            # slot beyond the artifact's RX_NCAPS is a hard failure, never a
            # silent skip — population accounting). 'gp' = PENDING-VM (a slot
            # beyond RX_NCAPS is counted separately, not pass/fail; once
            # RX_NCAPS grows to cover it the line self-activates into a real
            # check with no corpus edit). RX_UNSET is spelled '-1 -1' (both
            # slots), matching the ABI's own convention exactly.
            gkind="${BASH_REMATCH[1]}"
            gslot="${BASH_REMATCH[2]}"
            gstart="${BASH_REMATCH[3]}"
            gend="${BASH_REMATCH[4]}"
            if { [ "$gstart" = "-1" ] && [ "$gend" != "-1" ]; } || { [ "$gstart" != "-1" ] && [ "$gend" = "-1" ]; }; then
                record_fail_class value-shape "$file" "$lineno" \
                    "'$gkind' line: RX_UNSET must be '-1 -1' in BOTH slots, not one (got '$gstart $gend')"
            elif [ "$have_block" != "1" ] || [ "${#case_kind[@]}" -eq 0 ] || [ "${case_kind[$((${#case_kind[@]} - 1))]}" != "m" ]; then
                record_fail_class schema-constraint "$file" "$lineno" \
                    "'$gkind' line must immediately follow (or otherwise attach to) an 'm'/'ms' case in the same block — no such case precedes it"
            else
                last_idx=$((${#case_kind[@]} - 1))
                gpend=0
                [ "$gkind" = "gp" ] && gpend=1
                case_gspec[$last_idx]="${case_gspec[$last_idx]}${gslot},${gstart},${gend},${gpend};"
            fi
        # --- END PINNED ARM REGION ---
        #
        # [DD-13b.W1.1] W1's THREE NEW BLOCK ARMS plus `features only`,
        # APPENDED here rather than inserted above, for two reasons. The
        # region above is hash-pinned (see the BEGIN marker), and an
        # `if/elif` chain is ORDER-SENSITIVE: `[[ =~ ]]` clobbers
        # BASH_REMATCH, so every arm must capture before the next one runs,
        # and appending is the only edit that cannot change which arm an
        # EXISTING line reaches.
        #
        # WHY APPENDING IS SAFE, and it is a census rather than an argument:
        # a line these arms newly parse is a line that previously hit the
        # catch-all and was a HARD ERROR, so the only files whose meaning can
        # change are files that do not parse today. The corpus's first-token
        # census (asserted as a check in tests/rxtsource/) is what keeps that
        # true — `name`, `description` and `encoding` appear as a first token
        # in 0 of the corpus's lines.
        elif [[ "$line" =~ ^features[[:space:]]+only[[:space:]]+([a-zA-Z0-9,_-]+)[[:space:]]*$ ]]; then
            # [M14] `features only <list>`: the list REPLACES what a config
            # would otherwise union in, rather than adding to it. W1.1 has no
            # `config` in the body and therefore nothing to override — the
            # flag is PARSED and RECORDED here so the dump can carry it and
            # the two parsers agree about the line, and it becomes operative
            # when W1.2 lands config composition. Its own arm rather than an
            # optional group in the arm above: that one is inside the pinned
            # region, and `only` is a real word a module could be called.
            feat_list="${BASH_REMATCH[1]}"
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'features' line before any pattern block"
            else
                cur_features="$feat_list"
                cur_features_only=1
            fi
        elif [[ "$line" =~ ^export[[:space:]]+([A-Za-z_][A-Za-z0-9_]*([[:space:]]*,[[:space:]]*[A-Za-z_][A-Za-z0-9_]*)*)[[:space:]]*$ ]]; then
            # [DD-13b.W1.3] THE DEFINITION'S DECLARED INTERFACE (D89 addendum
            # point 2), recorded so the C1 dump carries it and the three
            # parsers are compared on a line all three see. A `config-list` of
            # GROUP names — plain identifiers, because a group name is PCRE2's
            # grammar and not the file-namespace one a block `name` uses.
            #
            # RECORDED, NOT USED, here: what a block exports changes what a
            # COMPOSED artifact delivers, and this script compiles a block
            # from its own text. Leg A (pcrec) is where it becomes operative.
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'export' line before any pattern block"
            else
                cur_exports="${BASH_REMATCH[1]}"
            fi
        elif [[ "$line" =~ ^name[[:space:]]+(.*)$ ]]; then
            # [DD-13b.W1] the block's NAME. It is in the FILE namespace, not
            # the pattern's (w1_impl DECIDED (7)).
            #
            # [DD-13b.W1.3] LEG B OF A THREE-LEG GRAMMAR, WIDENED IN THE SAME
            # CHANGE as legs A and C or the three parsers disagree — leg A is
            # `src/parse/rxt_source.c`'s `defname_ok`, leg C is
            # `verify_rxt.py`'s `NAME_RE`, and C1's differential is what makes
            # them agree. A definition name admits `-` and `.` after the first
            # byte (the manager's ruling on the bench's O-13 §4(a): all but a
            # handful of bench pattern ids carry a `-`). The old comment here
            # said a name is "a PCRE2 group name AND a C identifier, one rule"
            # — that stopped being true with this change and the two halves
            # part company in a way worth stating: the name is NOT a PCRE2
            # group name any more (`(?&some-id)` is still refused), and it is
            # not a C identifier either until the `-`/`.` -> `_` mapping runs.
            # `-` and `.` are admitted only AFTER the first byte, because no
            # mapping can repair a leading one.
            #
            # RECORDED, NOT USED, in W1.1: `rx_info.name` is W1.2's and the
            # abi does not move in this step. The harness records it so the
            # C1 dump carries it and so the two parsers are compared on a
            # line one of them would otherwise never see.
            #
            # [DD-13b.W1.1 r46sem finding 20, FIXED] A DUPLICATE NAME IS NOW
            # CAUGHT HERE TOO. It used to be "pcrec's refusal to make, not
            # this loop's" — true, but pcrec (`--list-source`) is called
            # for a HEAD-BEARING file only, and every file in the corpus
            # today is headless, so nothing in the tree enforced the
            # spec's own uniqueness rule for the population that actually
            # reaches this parser. `declared_names` is reset PER FILE
            # (above), matching `name`'s FILE-namespace scope.
            # [DD-13b.W23.2] THE MATCH IS NOW ANY VALUE, VALIDATED INSIDE
            # THE ARM, not baked into the regex. A regex that only matches
            # a WELL-FORMED name sends a malformed one to the catch-all
            # below, which cannot tell "not a name" from "not a directive"
            # — exactly the class confusion `bad_name_ident.rxtin` exists
            # to catch (the value's shape is wrong, the KIND is not
            # unknown). `defname_ok` is `src/parse/rxt_source.c`'s own
            # grammar, restated here since leg B has no shared header with
            # leg A to call into.
            blk_name="${BASH_REMATCH[1]}"
            blk_name="${blk_name%"${blk_name##*[![:space:]]}"}"
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'name' line before any pattern block"
            elif [[ ! "$blk_name" =~ ^[A-Za-z_][A-Za-z0-9_.-]*$ ]]; then
                record_fail_class value-shape "$file" "$lineno" \
                    "'name' wants a definition name (got '$blk_name')"
            elif assoc_has declared_names "$blk_name"; then
                record_fail_class schema-constraint "$file" "$lineno" \
                    "duplicate block name '$blk_name' (already named on line $(assoc_get declared_names "$blk_name"))"
            else
                cur_name="$blk_name"
                assoc_set declared_names "$blk_name" "$lineno"
            fi
        elif [[ "$line" =~ ^description[[:space:]]+(.*)$ ]]; then
            # [DD-13b.W1] `description` is a FIELD, not a comment (Frank,
            # r44): machine-readable, so a script can summarize what a file
            # holds, which is why it is not spelled `#`.
            #
            # THE ONE-LINE FORM ONLY. format_design §1.3 gives a block-line
            # `description` the same `prose-value` the head's takes, which
            # includes the `|` block scalar — but §1.2 says a pattern block's
            # lines are NOT indented, and a block scalar IS indented
            # continuation. Both cannot hold in the body, and the body's rule
            # is the one 3,265 blocks depend on. So `|` is a head form, and
            # this loop needs no continuation mechanism — which is also what
            # keeps head-shaped parsing out of the harness, the thing the
            # seam ruling removed. src/parse/rxt_source.c refuses `|` here
            # with that reason named, so the two parsers agree.
            blk_desc="${BASH_REMATCH[1]}"
            # [DD-13b.W1.1 r46sem finding 14, FIXED] COMPARE THE TRIMMED
            # VALUE, not the exact one -- ruled: a `|` with trailing
            # whitespace is nobody's intended literal, so `description | `
            # (one trailing space) is refused exactly like bare
            # `description |`, matching src/parse/rxt_source.c's twin fix
            # and tests/harness/verify_rxt.py's pre-existing
            # `v.strip() == '|'`. The exact `[ = "|" ]` compare used to let
            # the trailing-space form fall through and be accepted as the
            # literal text "| " -- the one place THIS leg was looser than
            # its siblings rather than in step with them.
            blk_desc_trimmed="${blk_desc%"${blk_desc##*[![:space:]]}"}"
            # [DD-13b.W23.3] THE `|` FORM IS ACCEPTED NOW, and the reversal is
            # W23.1's rather than this step's: `format_design.md` §1.2.5
            # widened a block `description` to the full `prose-value`
            # production the day the grammar became two layers, because the
            # rule that used to forbid it here ("a pattern block's lines are
            # not indented") was a LEXICAL rule and there is no lexical layer
            # left for it to live in — S1 attaches a deeper line to the line
            # above it everywhere, and S3 owns the region's extent. Leg A
            # accepts it since W23.1 (`block_scalar_in_body.rxtin` is the
            # fixture, and it was leg-A-only at that pin precisely because
            # legs B and C had no attachment arm yet); this is legs B and C
            # catching up, not a second decision.
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'description' line before any pattern block"
            elif [ "$cur_description_line" -ne 0 ]; then
                record_fail_class schema-constraint "$file" "$lineno" \
                    "a pattern block has one 'description' (already given on line $cur_description_line)"
            elif [ "$blk_desc_trimmed" = "|" ]; then
                cur_description=""
                cur_description_line=$lineno
                prose_open=1
                prose_ind=0
                prose_nlines=0
                prose_dedent=-1
                prose_bad=0
                prose_text=""
                prose_owner="description"
                prose_owner_line=$lineno
            else
                cur_description="$blk_desc"
                cur_description_line=$lineno
            fi
        elif [[ "$line" =~ ^encoding[[:space:]]+(.*)$ ]]; then
            # [DD-13b.W1] D58's PER-PATTERN encoding axis reaching the corpus.
            # Block-scoped like `flags`/`features`/`engine`/`budget`, and it
            # routes to `--encoding=` in flush_block. WHETHER the named
            # encoding is implemented is pcrec's refusal to make, not this
            # loop's — `utf8` is refused until M5 and a block asking for it
            # should hear that from the compiler, in the compiler's words.
            # [DD-13b.W23.2] widened and validated inside the arm, the
            # `name` arm's own reason: a regex that only matches a
            # well-formed value sends a malformed one to the catch-all,
            # which cannot tell "not an identifier" from "not a
            # directive" (`bad_encoding_ident.rxtin`).
            blk_enc="${BASH_REMATCH[1]}"
            blk_enc="${blk_enc%"${blk_enc##*[![:space:]]}"}"
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'encoding' line before any pattern block"
            elif [[ ! "$blk_enc" =~ ^[A-Za-z_][A-Za-z0-9_]*$ ]]; then
                record_fail_class value-shape "$file" "$lineno" \
                    "'encoding' wants an encoding name (got '$blk_enc')"
            else
                cur_encoding="$blk_enc"
            fi
        # ---- [DD-13b.W23.3] THE BLOCK-SCOPED W23 ARMS ----
        #
        # Appended, like every arm since W1.1, after the pinned region and
        # in an order that cannot change which arm an EXISTING line reaches:
        # none of the tokens below is a prefix of a token any arm above
        # matches (`pattern-esc` carries a `-` where `pattern`'s arm demands
        # a space; `mc` carries a `c` where `m`'s arm demands whitespace).
        elif [[ "$line" =~ ^pattern-esc[[:space:]](.*)$ ]]; then
            # THE SECOND BLOCK OPENER (format_design §2.19). It resets the
            # same block state the `pattern` arm does, for the same reason —
            # block-scoped means block-scoped — and raises the ESC flag
            # `flush_block` reads to add `--pattern-esc`. The value is the
            # QUOTED text INCLUDING its quotes, because that is the operand
            # form the CLI flag takes and this arm's whole contract is to
            # pass the bytes through undecoded.
            [ "$have_block" = "1" ] && flush_block
            blocks_in_file=$((blocks_in_file + 1))
            cur_pattern="${BASH_REMATCH[1]}"
            cur_pattern_line=$lineno
            cur_pattern_esc=1
            cur_perr_at=""
            cur_is_perr=0
            cur_flags=""
            cur_features=""
            cur_engine=""
            cur_stepbudget=""
            cur_framebudget=""
            cur_name=""
            cur_exports=""
            cur_description=""
            cur_description_line=0
            cur_encoding=""
            cur_features_only=0
            cur_route="$RXTROUTE"
            cur_vars=()
            cur_callouts=()
            case_kind=(); case_line=(); case_subject=(); case_start=(); case_end=(); case_startpos=(); case_gspec=(); case_gucode=(); case_route=(); case_file=()
            have_block=1
        elif [[ "$line" =~ ^var[[:space:]]+([A-Za-z_][A-Za-z0-9_]*)[[:space:]]+\"(.*)\"[[:space:]]*$ ]]; then
            # [VAR] M10 A SET VARIABLE. Block-scoped and repeatable, one line
            # per variable, carried VERBATIM: the name as written and the
            # value in the EXISTING quoted-subject escape vocabulary, which
            # driver.c decodes with the same `decode()` a subject goes
            # through. No second escape set (variables_common.md §3.5).
            #
            # `var n ""` IS THE EMPTY STATE and is deliberately reachable:
            # EMPTY and UNSET are two different things and the `:` operators
            # are what distinguish them, so a format that could not spell both
            # could not test the distinction.
            #
            # NOTHING IS LOOKED UP HERE. Under the 2026-09-23 by-name ruling
            # the ARTIFACT resolves its own mentioned names against whatever
            # array it is handed, so this arm's whole job is to carry the pair
            # to the driver's argv unchanged — a name the artifact does not
            # mention is simply ignored by the matcher, which is itself a cell
            # a `.rxt` file may want to assert.
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'var' line before any pattern block"
            else
                cur_vars+=("${BASH_REMATCH[1]}=${BASH_REMATCH[2]}")
            fi
        elif [[ "$line" =~ ^var-unset[[:space:]]+([A-Za-z_][A-Za-z0-9_]*)[[:space:]]*$ ]]; then
            # [VAR] M10 AN UNSET SLOT: `rx_var.p == NULL`. An argv element
            # with NO `=` is what driver.c reads as unset, and a name cannot
            # contain one, so the two spellings cannot collide.
            #
            # IT IS A DECLARATION AND NOT AN OMISSION, and the difference is
            # testable: omitting the name entirely also reads UNSET at the
            # artifact, so a block can assert BOTH routes to the same state
            # and a regression that confused them would move one cell.
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'var-unset' line before any pattern block"
            else
                cur_vars+=("${BASH_REMATCH[1]}")
            fi
        elif [[ "$line" =~ ^var(-unset)?([[:space:]]|$) ]]; then
            # [RXT-READERS] A `var`/`var-unset` line the two arms above did
            # not take is a malformed VALUE of a known kind (leg A's and
            # leg C's class), not an unknown token.
            record_fail_class value-shape "$file" "$lineno" \
                "'var' wants a name then a double-quoted value, 'var-unset' a bare name (got '$line')"
        elif [[ "$line" =~ ^(mc|mg)[[:space:]]+\"(.*)\"[[:space:]]+([0-9]+)[[:space:]]*$ ]]; then
            # `mc "<subject>" <n>` — the FIND-ALL COUNT (format_design
            # §2.21). The rule is `docs/spec/match_api.md` §3.1's shipped
            # protocol BY REFERENCE and the loop lives in driver.c; this arm
            # only carries the question. It is emphatically NOT the bench's
            # `pos = max(end, pos+1)`, which double-counts an empty match
            # found beyond the scan position.
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'${BASH_REMATCH[1]}' line before any pattern block"
            else
                # [FINDALL-NEXT] `mg`, the GLOBAL count (rxt_format.md §1.7.1),
                # rides this arm: same shape, counted by `<prefix>_next`.
                case_kind+=("${BASH_REMATCH[1]}")
                case_line+=("$lineno")
                case_subject+=("${BASH_REMATCH[2]}")
                case_start+=("${BASH_REMATCH[3]}")
                case_end+=("")
                case_startpos+=("0")
                case_gspec+=("")
                case_gucode+=("")
                case_route+=("$cur_route")
                case_file+=("")
            fi
        elif [[ "$line" =~ ^(m|n|ms|ns|mc|mg)[[:space:]]+(([0-9]+)[[:space:]]+)?@file:\"([^\"]*)\"(.*)$ ]]; then
            # [DD-13b.W23.3, H15/H6] A `@file:` SUBJECT, with `as <id>` and
            # `sha256 <hex64>` as INDEPENDENTLY OPTIONAL suffixes
            # (format_design §2.18). The bytes are the file's, byte-exact —
            # `rxt_file_case` resolves the path against the `.rxt` file's own
            # directory, validates the two suffixes, enforces the FUNCTIONAL
            # BINDING (`as` is a dependency, not a uniqueness key: restating
            # the same id on many case lines is the NORMAL spelling and only
            # a CONFLICTING re-binding is refused) and pushes the case.
            rxt_file_case "$file" "$lineno" "${BASH_REMATCH[1]}" \
                "${BASH_REMATCH[3]}" "${BASH_REMATCH[4]}" "${BASH_REMATCH[5]}"
        elif [[ "$line" =~ ^under[[:space:]]+([A-Za-z_][A-Za-z0-9_.-]*)[[:space:]]+(.*)$ ]]; then
            # [DD-13b.W23.3] `under <convention> <case-line>` — A COUNTED,
            # LABELLED SKIP AND NEVER A SILENT ONE (format_design §2.17).
            #
            # SCORING ONE IS THE CONSUMER'S ACT, not this harness's: an
            # `under posix-leftmost-longest` line states the answer a testee
            # under THAT convention is scored against, and scoring it here
            # would require run.sh to know pcrec's own convention BY NAME —
            # engine knowledge the harness must not hold. So the expectation
            # is read, recognised and set aside.
            #
            # COUNTED is the load-bearing half, and AR-3 is why: a skip
            # nobody counts is indistinguishable from a line nobody parsed.
            # The summary prints the total, so a file whose expectations are
            # all qualified reads as "0 cases, N under-skips" rather than as
            # a file that quietly tested nothing.
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'under' line before any pattern block"
            elif [[ ! "${BASH_REMATCH[2]}" =~ ^(m|n|ms|ns|mc|mg)[[:space:]] ]]; then
                record_fail_class value-shape "$file" "$lineno" \
                    "'under <convention>' wraps an m/n/ms/ns/mc/mg case line (got '${BASH_REMATCH[2]}')"
            else
                total_under_skips=$((total_under_skips + 1))
            fi
        elif [[ "$line" =~ ^tag[[:space:]]+(.*)$ ]]; then
            # [DD-13b.W23.3] `tag` — a LIST whose items are a bare label or
            # `key=value`, neither half carrying whitespace (format_design
            # §2.15, and r58 R3 which removed the quoted `tag-prose`
            # alternative: a tag value is one word and a sentence lives in
            # `variant note`). RECOGNISED AND VALUE-CHECKED; the VOCABULARY
            # half (`closed per-key`, a `vocabulary` line's declared set) is
            # leg A's — every W23 row reads `validated_by: pcrec`.
            tag_val="${BASH_REMATCH[1]}"
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'tag' line before any pattern block"
            elif ! rxt_tag_list_ok "$tag_val"; then
                record_fail_class value-shape "$file" "$lineno" \
                    "'tag' wants labels or key=value items (got '$tag_val')"
            fi
        elif [[ "$line" =~ ^oracle[[:space:]]+(.*)$ ]]; then
            # [DD-13b.W23.3] `oracle <engine-ref>[/<version>]` (§2.9,
            # widened at W23). RECOGNISED and SHAPE-CHECKED; NAMING AN
            # ORACLE THIS HARNESS CANNOT REACH IS A LABELLED SKIP AND NEVER
            # A REFUSAL — run.sh drives pcrec's own artifacts and has no
            # second engine to consult, so the honest answer is to count the
            # declaration and say so in the summary rather than to fail a
            # block for naming something true.
            oracle_ref="${BASH_REMATCH[1]}"
            oracle_ref="${oracle_ref%"${oracle_ref##*[![:space:]]}"}"
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'oracle' line before any pattern block"
            elif [[ "$oracle_ref" =~ ^none[[:space:]]+[^[:space:]] ]]; then
                # [RXT-READERS] `oracle none <reason>` (§2.9): a counted,
                # printed skip, in a block as at file level. The reason is
                # required (a bare `none` falls through to the refusal).
                total_oracle_skips=$((total_oracle_skips + 1))
            elif [[ "$oracle_ref" == none ]]; then
                record_fail_class value-shape "$file" "$lineno" \
                    "'oracle none' needs a reason after it"
            elif [[ ! "$oracle_ref" =~ ^[A-Za-z_][A-Za-z0-9_.-]*(/[A-Za-z0-9._-]+)?$ ]]; then
                record_fail_class value-shape "$file" "$lineno" \
                    "'oracle' wants an engine reference, optionally '/<version>' (got '$oracle_ref')"
            else
                total_oracle_skips=$((total_oracle_skips + 1))
            fi
        elif [[ "$line" =~ ^provenance[[:space:]]*$ ]]; then
            # [DD-13b.W23.3] A SUB-BLOCK OPENER. Legs B and C RECOGNISE the
            # record and CONSUME its body without reading it; pcrec
            # VALIDATES it (format_design §2.14's own last paragraph, and
            # `validated_by: pcrec` on all eleven PROVENANCE rows, which is
            # where that split is published rather than remembered). What
            # this arm owes is the EXTENT — `last_opens_scope` is what tells
            # S1 the indented lines below have somewhere to attach.
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'provenance' line before any pattern block"
            else
                last_opens_scope=1
            fi
        elif [[ "$line" =~ ^variant[[:space:]]+([A-Za-z_][A-Za-z0-9_.-]*)[[:space:]]*$ ]]; then
            # [DD-13b.W23.3] `variant <testee>` — the same sub-block shape
            # (§2.23). The testee name is a FREE IDENTIFIER validated as a
            # name and against nothing else: with `config … testee`
            # withdrawn (D99) there is no roster in the format to resolve
            # against, which the ABSENCE of a `closed` clause on the schema
            # row states where a reader can fetch it.
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'variant' line before any pattern block"
            else
                last_opens_scope=1
            fi
        elif [[ "$line" =~ ^variant([[:space:]]|$) ]]; then
            record_fail_class value-shape "$file" "$lineno" \
                "'variant' wants a testee name — a letter or '_' then letters, digits, '_', '-' or '.'"
        elif [[ "$line" =~ ^ext[[:space:]]+([A-Za-z_][A-Za-z0-9_.-]*)[[:space:]]*$ ]]; then
            # [DD-13b.W23.3] `ext <consumer>` — THE AUX PRODUCTION, and the
            # CHEAPEST of the three: it opens an OPEN SUBTREE, inside which
            # nothing is dispatched by any leg. No key is validated, no
            # value is normalised, no row is counted, and a body key
            # colliding with a format keyword (`pattern`, `m`,
            # `provenance`) produces NO extra block, NO extra case and NO
            # provenance record — which is `aux_deep_tree.rxtin`'s whole
            # assertion and the property §2.27.3's graduation rule exists to
            # protect. The reviewable question is not "does this read an aux
            # body" but "does any output change when an aux body changes".
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'ext' line before any pattern block"
            else
                last_opens_tree=1
            fi
        elif [[ "$line" =~ ^ext([[:space:]]|$) ]]; then
            record_fail_class value-shape "$file" "$lineno" \
                "'ext' wants a consumer name — a letter or '_' then letters, digits, '_', '-' or '.'"
        elif [[ "$line" =~ ^perr[[:space:]]+([0-9]+)[[:space:]]*$ ]]; then
            # `perr N` (rxt_format.md §1.5¶6): a bare `perr` that also pins
            # the refusal's pattern offset.
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'perr' line before any pattern block"
            elif [ "$cur_is_perr" = "1" ]; then
                record_fail_class schema-constraint "$file" "$lineno" "a pattern block has one 'perr'"
            else
                cur_is_perr=1
                cur_perr_at="${BASH_REMATCH[1]}"
            fi
        elif [[ "$line" =~ ^perr[[:space:]] ]]; then
            record_fail_class value-shape "$file" "$lineno" "'perr' wants nothing or a non-negative integer: $line"
        elif [[ "$line" =~ ^callout[[:space:]]+([0-9]+)[[:space:]]+([a-z]+(,[a-z]+)*)[[:space:]]*$ ]]; then
            # [INLINE-C] 1b `callout N ATTRS`: numbered callout N's
            # attributes, passed to pcrec as `--callout N:ATTRS`. The value's
            # GRAMMAR is pcrec's (a bad attribute is its refusal); this arm
            # reads the shape only, like `features`, and it is the SAME shape
            # pcrec's own reader accepts (`pcrec_callout_decl_read`: N,
            # whitespace, a non-empty lower-case comma list), so the two
            # readers of the line agree on what is a `callout` line.
            # APPENDED after the pinned region, W1.1's rule above (lane
            # ic1bfix moved both arms out of the region, where they had been
            # inserted): a `callout` line hit the catch-all before, so no
            # existing line changes arm.
            co_decl="${BASH_REMATCH[1]}:${BASH_REMATCH[2]}"
            if [ "$have_block" != "1" ]; then
                record_fail_class unknown-token-in-scope "$file" "$lineno" "'callout' line before any pattern block"
            else
                cur_callouts+=("$co_decl")
            fi
        elif [[ "$line" =~ ^callout([[:space:]]|$) ]]; then
            record_fail_class value-shape "$file" "$lineno" \
                "'callout' wants a callout number and its attributes, e.g. 'callout 1 consume,once'"
        else
            # unparseable non-blank/non-comment lines are hard errors: a
            # corrupted corpus must not silently degrade to zero coverage
            # (R1 review P-C2). [DD-13b.W23.2] class unknown-token-in-scope:
            # the first token has no schema row in this scope at all, the
            # same fact `unknown_token()` states in leg A.
            record_fail_class unknown-token-in-scope "$file" "$lineno" "unparseable .rxt line (hard error): $line"
        fi

        # [DD-13b.W23.3] KEEP THE CASE ARRAYS DENSE. The hash-pinned arms
        # push nine arrays and know nothing about the tenth (`case_file`),
        # so it is backfilled HERE — outside the pinned region, after
        # whichever arm ran — rather than by editing ten arm bodies inside a
        # region whose whole purpose is that it does not move. A sparse
        # parallel array is the `tt4m3` TAB-collapse defect one level up:
        # every index after the first gap reads the wrong case's value.
        # The `pattern` arm sits INSIDE the pinned region and resets the
        # nine arrays it knows about, so `case_file` can also be LONGER
        # than `case_kind` here — that is what a block boundary looks like
        # from outside the pin, and clearing it is the whole repair.
        # Re-pinning the arm hash to add one `case_file=()` inside the
        # region would have been a change to the chain 3,936 blocks are
        # parsed by, bought for a variable those arms never read.
        if [ "${#case_file[@]}" -gt "${#case_kind[@]}" ]; then case_file=(); fi
        while [ "${#case_file[@]}" -lt "${#case_kind[@]}" ]; do case_file+=(""); done
    done < "$file"

    # [DD-13b.W23.3] END OF FILE CLOSES AN OPEN PROSE REGION, which is leg
    # A's third `read_prose_region` boundary (its scan stops at `L->n`).
    # Without it a `description |` whose region runs to the last line of the
    # file would never have its value assigned, and an EMPTY one would never
    # be refused — the failure mode is silent in both directions.
    [ "$prose_open" = "1" ] && prose_finish

    [ "$have_block" = "1" ] && flush_block
    # [TT-4M] STEP 2c: a batch never spans two files, so whatever this
    # file's own parse staged (possibly a partial, less-than-N final chunk
    # — "the file's own trailing remainder forming a smaller final chunk",
    # docs/design/tt4m_harness_batching.md item 1) is flushed HERE, before
    # the outer loop moves to the next file.
    [ "$batch_n" -gt 0 ] && flush_batch
    # [tri86 triage, 2026-09-28] The P-C2 floor's REASON ("a file that
    # runs nothing must not read as a clean pass", tests/rxtsource/
    # fixtures/head_only.rxtin's own charter) is about RUNNING cases, and
    # `--dump` never runs one, for any file (findb2tri's own comment two
    # screens up: "`--dump` never RUNS a case at all ... so the floor's
    # own reason does not apply to it"). So in `--dump` mode ONLY, a
    # head-bearing file whose OWN head declared it — pcrec's
    # `--list-source` told us, above, that it carries no `pattern` row at
    # all (`head_skip == $RXT_SKIP_WHOLE_FILE`) — is not scored as a
    # corpus file that forgot its cases; it is a pure
    # `analysis`/`lib`/`config` DATA file, exactly the "pure library
    # file" shape the head-boundary comment above already anticipated
    # ("the grammar permits it ... not an error"). This is the
    # DECLARATION-based recognition [FINDINGS] B2's triage (8803ab8e)
    # filed as a follow-up in place of a path exclusion — scoped to
    # `--dump`, where head_only.rxtin's own ordinary-run assertion ("the
    # P-C2 floor must fire — otherwise a file that runs nothing reads as
    # a clean pass") is unaffected and still holds: RUNNING run.sh on a
    # head-only file (no `--dump`) still fails P-C2, by design, on
    # EVERY head-only file including tests/findings/golden/'s — declared
    # or not, `--dump` or its absence is what the reason turns on, not
    # the file's own content.
    if [ "$blocks_in_file" -eq 0 ] && \
       { [ "$RXT_DUMP" -ne 1 ] || [ "$head_skip" -ne "$RXT_SKIP_WHOLE_FILE" ]; }; then
        record_fail "$file" 0 "no pattern blocks parsed from file (P-C2 floor)"
    fi
    # [DD-13b.W1.2] THE TARGET FLOOR, and it is the P-C2 floor's own shape
    # one level up. A `target` whose definition names no block in this file
    # would simply never be reached by the loop above and would cost
    # NOTHING — a population nobody counts. pcrec's own resolver refuses
    # that file outright, so this is a check that the two agree; it fires
    # if a target is declared and never exercised for any reason.
    if [ "${#head_target_prefix[@]}" -gt 0 ] && \
       [ "$head_targets_built" -lt "${#head_target_prefix[@]}" ]; then
        record_fail "$file" 0 \
            "declared ${#head_target_prefix[@]} target(s) but only built $head_targets_built — a target whose definition names no block in this file is exercised by nothing"
    fi
done

# ---- summary ----------------------------------------------------------

# [DD-13b.W1.1] in --dump mode STDOUT is the TSV and nothing else: a
# differential compares streams, and a summary appended to one of them
# would be a disagreement about the corpus that is really a disagreement
# about this script's chattiness. Parse failures still reach STDERR —
# `record_fail` writes there — so nothing is hidden, it is merely kept out
# of the data.
#
# THE EXIT STATUS STILL MEANS SOMETHING. `--dump` is a parse, so a file it
# cannot parse must not exit 0: a caller that checks the status (the
# block-scalar refusal in tests/rxtsource/ is one) would otherwise read
# "this file was rejected" as "this file was fine and produced no rows",
# which is the same absence-reads-as-success shape the short-list hard
# fail exists to refuse one directory over.
if [ "$RXT_DUMP" = "1" ]; then
    # [DD-13b.W23.3a] TO STDERR, NEVER STDOUT: `--dump`'s stdout is what
    # the C1 three-way differential compares byte for byte against legs
    # A and C, so these two lines ride the same channel the "named,
    # absorbed" message above already uses rather than joining the rows
    # C1 diffs. `--dump` still runs the whole per-file loop (parsing,
    # never compiling — `flush_block`'s own branch), so it is the CHEAP
    # way to ask the closure-subtraction question over the WHOLE corpus
    # without paying test-corpus's own compile cost.
    echo "entry files: $rxt_entry_count" >&2
    echo "fragments spliced: $rxt_fragment_count" >&2
    [ "$total_fail" -eq 0 ] || exit 1
    exit 0
fi

echo
echo "== Summary =="
echo "cases passed: $total_pass"
echo "cases failed: $total_fail"
if [ "$(assoc_count file_fail_count)" -gt 0 ]; then
    echo "failures by file:"
    while IFS= read -r f; do
        [ -n "$f" ] || continue
        echo "  $f: $(assoc_get file_fail_count "$f")"
    done < <(assoc_keys file_fail_count) | LC_ALL=C sort
fi
echo "pattern-compile failures (distinct): ${#compile_fail_set[@]}"
echo "group cases pending-vm: $total_pending"
[ -n "$SIZELOG" ] && echo "size-log rows: $total_sizelog"
# [DD-13b.W23.3] the two labelled skips, printed unconditionally (0 is a
# real answer and an absent line is not).
echo "under expectations skipped: $total_under_skips"
echo "oracle declarations skipped: $total_oracle_skips"
# [DD-13b.W23.3a] §2.11 rule 2's two closure numbers, unconditionally —
# 0 fragments spliced over a whole corpus with no `include` line is the
# CORPUS CONTROL on the subtraction+splice mechanism itself
# (w23_impl.md §1.10.3/§6.3a: if this ever moves on a corpus run with no
# fixture involved, a fixture leaked into the corpus, or the mechanism
# itself is wrong).
echo "entry files: $rxt_entry_count"
echo "fragments spliced: $rxt_fragment_count"
[ "$RXTVM" = 1 ] && echo "vm re-run: blocks=$vm_blocks on-vm=$vm_already plain-dfa=$vm_plain hybrid=$vm_hybrids unfiltered=$vm_unfiltered no-vm=$vm_refused cases passed=$vm_pass"

if [ $((total_pass + total_fail)) -eq 0 ]; then
    echo "run.sh: NO CASES RUN — corpus missing or fully unparseable" >&2
    exit 1
fi
[ "$total_fail" -eq 0 ] && exit 0
exit 1

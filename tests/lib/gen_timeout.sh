# tests/lib/gen_timeout.sh — D45's ONE implementation of the generated-code
# compile budget. Sourced by every suite that compiles emitted C.
#
# GEN_LIB_ROOT — the repo root, computed once here (was previously computed
# again, identically, further down near gen_run; ONE implementation).
GEN_LIB_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/../.." && pwd)"

# [TT-6] TIMEOUT_BIN — the coreutils `timeout` this file's own gen_cc wall
# wrapper (below) invokes, resolved once by tests/lib/timeout_bin.sh (see
# that file for the finding and the detection order).
. "$GEN_LIB_ROOT/tests/lib/timeout_bin.sh"

# [TT-3] ccache config, exported ONCE here rather than left to whichever
# caller happens to set CCACHE=1 first. Both fixes below were found NEEDED
# TOGETHER by a micro-probe (2026-08-21) after a full cold+warm `make test`
# cycle under the compile+link split alone (see _gen_cc_run) raised
# cacheability from ~10% to 65% but left HITS at 0.02% (2/11,765,
# build/battery_union2.log's successor measurement): ccache always hashes
# the full compiler argument list, and nearly every gen_cc call site passes
# an ABSOLUTE, per-case tmp-dir path in an `-I` flag — so even byte-identical
# content (tests/harness/driver.c never changes) never matched its own prior
# compile (probed 0/2 hits). `-g` (the sanitizer axes' flag) compounds it:
# ccache's `hash_dir` option additionally folds the CWD into the hash for
# correct debug-info paths, so a `-g` compile from two different case
# directories still missed even after canonicalizing `-I` (probed 0/2 hits
# at hash_dir's default, 1/2 — a HIT — with CCACHE_NOHASHDIR=1).
if [ "${CCACHE:-0}" = "1" ]; then
    export CCACHE_NOHASHDIR=1
    export CCACHE_BASEDIR="$GEN_LIB_ROOT"
fi
#
# D45 (docs/dev/decisions.md, Frank, 2026-08-15): "every compile of GENERATED
# code in the test infrastructure ... is wrapped in a timeout; exceeding it is
# a loud test FAILURE naming the case, never a hang and never a silent skip."
#
# WHY A BUDGET AT ALL. The ruling came out of a battery in which two cc1
# processes ground for 1h40m and 55m on one generated file, and the reason
# nobody noticed for that long is the point: an unbounded compile reads as
# "still running", never as "failed". A test suite with no compile bound
# cannot tell a slow machine from a hung one, so it reports neither.
#
# THE BUDGET IS CPU-PRIMARY WITH A WALL BACKSTOP (Frank, 2026-08-16,
# twenty-fifth session; D45 third addendum). The original wall-only budget
# measured the wrong clock: tests/base/k18_cost_gates.rxt's 6,433-line
# artifact needs a MEASURED 2.53 s of CPU whether the box is quiet or not,
# but under `make -j12` contention its WALL time crossed the then-5 s budget
# and flaked a battery — the work didn't change, the scheduling did. So:
#
#   - gen_cpu_secs: CPU-time budget, 10 s plain / 200 s sanitizer
#     ([DD-14] wave A battery, 2026-08-24: the sanitizer default was 60 s
#     and the worst artifact in the corpus — tests/base/k18_cost_gates.rxt
#     :91, 351 KB of emitted C — MEASURED 51.9 s user CPU QUIET under
#     -O1 -fsanitize=address,undefined,leak (2.2 s plain), i.e. 1.15x the
#     budget where the plain budget sits at ~4x quiet; one concurrent
#     -j12 build pushed it over. 200 s restores the plain rule's margin:
#     ~4x quiet, ~2x the worst real-contended inflation.)
#     (GENCPU/GENCPU_SAN) — the PRIMARY bound. CPU is load-RESILIENT, not
#     perfectly load-independent: contention inflates cycles-per-
#     instruction, MEASURED on the k18_cost_gates artifact at 2.53 s CPU
#     quiet -> 3.52 s under 11 register-spinners -> >5 s under a real
#     `make -j12` gcc mix (memory-subsystem thrash; that >2x inflation
#     failed the first 5 s CPU default in battery). 10 s is ~4x the quiet
#     cost and ~2x the worst real-contended measurement — far tighter than
#     any wall bound can safely sit, because wall stretches WITHOUT BOUND
#     under load while CPU inflation tops out near 2x. A pathological
#     compile still dies after 10 s of actual work no matter the load.
#     Frank's original calibration ("maybe 5s") was right — it was
#     attached to the wrong clock. INTEGER seconds (RLIMIT_CPU is).
#     One shared pair for compiles AND matcher runs; if the two ever need
#     different CPU budgets, split the knob WITH the measurement.
#   - gen_timeout_secs: wall-clock BACKSTOP, 60 s plain / 180 s sanitizer
#     (GENTIMEOUT/GENTIMEOUT_SAN). CPU cannot see a process that is stuck
#     WITHOUT working (blocked on I/O, deadlocked — burns no CPU), so wall
#     stays, loose. It must sit ABOVE the CPU budget times the worst
#     plausible contention factor, or a working-but-contended process hits
#     the wall first and the verdict lies about which failure happened
#     (hence 180 on the sanitizer axis, 3x its 60 s CPU budget).
#
# Two bounds, two failure classes, two diagnoses — the step-budget /
# frame-capacity precedent (engine_m4.md par.4.5) applied to the harness
# itself. Sanitizer instrumentation is legitimately several times slower
# (MEASURED: UBSan 4.5x plain on the bounded-repeat shape — docs/testing.md
# has the curve). All env-overridable; D45's revisit-when is explicit: if a
# LEGITIMATE artifact is measured needing more, raise the default WITH the
# measurement recorded, never silently. (History: plain wall was 5 s from
# the ruling, 10 s briefly on 2026-08-16 when the k18_cost_gates flake
# first fired the revisit-when — superseded the same day by CPU-primary.)
#
# WHY THE AXIS IS DETECTED RATHER THAN PASSED. Every call site already carries
# the axis in its flags — `-fsanitize=` is in GENCFLAGS (or CFLAGS, or
# TSANFLAGS) exactly when the compile is instrumented — so deriving the budget
# from the flags means no site has to remember to say which axis it is on, and
# a site added later gets the right budget for free. A second parameter would
# be a second thing to keep in sync with the first.

# gen_timeout_secs — the budget for the CURRENT axis, in seconds.
gen_timeout_secs() {
    case " ${GENCFLAGS:-} ${CFLAGS:-} ${TSANFLAGS:-} ${SANFLAGS:-} " in
        *-fsanitize=*) printf '%s\n' "${GENTIMEOUT_SAN:-180}" ;;
        *)             printf '%s\n' "${GENTIMEOUT:-60}" ;;
    esac
}

# gen_cpu_secs — the CPU-time budget (the PRIMARY bound; see the header) for
# one generated-code compile or one matcher execution, on the current axis.
gen_cpu_secs() {
    case " ${GENCFLAGS:-} ${CFLAGS:-} ${TSANFLAGS:-} ${SANFLAGS:-} " in
        *-fsanitize=*) printf '%s\n' "${GENCPU_SAN:-200}" ;;
        *)             printf '%s\n' "${GENCPU:-10}" ;;
    esac
}

# pcrec_timeout_secs — the budget for ONE pcrec INVOCATION on the current axis.
#
# WHY THIS EXISTS SEPARATELY (R23 V1, the K18 design note's §5 item 12).
# tests/harness/run.sh wrapped pcrec's own invocation in a bare, hardcoded
# `timeout 60`. That predates D45 and sat OUTSIDE its mechanism: the budget
# above is derived from `-fsanitize=` in the flags of a GENERATED-CODE compile,
# and pcrec's own invocation passes no such flags — so the one compile a change
# to the compiler can actually slow down had the one budget that did not scale
# with the axis, and blowing it is scored HARNESS FAILURE rather than a graceful
# skip. K18's path-sensitive closure is exactly such a change, so it folds that
# timeout in here rather than leaving the gap documented as acceptable.
#
# WHY THESE NUMBERS, and they are NOT the generated-code ones. pcrec's own
# compiles are a different quantity: sub-millisecond for ordinary patterns, and
# MEASURED 2026-08-15 at 0.38 s plain / 0.84 s asan / 0.85 s ubsan for the
# worst case in the corpus — `tests/base/k18_deep_nesting.rxt`'s 250 nested
# nullable stars, which is the deepest nesting the parser will accept at all
# (PCREC_MAX_GROUP_DEPTH). STALE as a worst case (2026-09-30): the corpus's
# worst is now ~3 s CPU (`((a)|ab){4000}c`, lane k73tri), which hit the 20 s
# wall at load 13.8 — K77: if that recurs, move to a CPU-primary budget. The
# 20 s and 60 s were chosen as ~50x and ~70x the original figure, which is
# headroom for a slow box without being the "still running, not failed" hole
# D45 exists to close. Same revisit-when as above: if a LEGITIMATE pattern is
# measured needing more, raise the default WITH the measurement recorded.
pcrec_timeout_secs() {
    case " ${GENCFLAGS:-} ${CFLAGS:-} ${TSANFLAGS:-} ${SANFLAGS:-} " in
        *-fsanitize=*) printf '%s\n' "${PCRECTIMEOUT_SAN:-60}" ;;
        *)             printf '%s\n' "${PCRECTIMEOUT:-20}" ;;
    esac
}

# pcrec_run [--hostile] <pcrec-argv...>
#
# NO REQUIRED LABEL, unlike gen_run/gen_cc: those instrument a per-CASE
# generated-code compile/run, where a caller already has a case label in
# hand. A `pcrec_run` call site is the COMPILER invocation itself, and the
# sweep this helper exists for (K37) is 300+ MECHANICAL call-site edits
# across 40+ scripts — inventing a distinct label at each would be exactly
# the kind of busywork this project's own D24/D45 precedent says a shared
# helper should absorb, not push onto every caller. The label watchdog logs
# is derived instead: the calling script's basename plus its own line
# number (`${BASH_LINENO[0]}`), which is already enough to find the site.
#
# K37 (docs/dev/known_issues.md): ONE place every harness script routes a
# `pcrec` COMPILER invocation through, so a bare, unbounded call to the
# compiler under test cannot recur (S159: the sabotaged emitter looped
# forever on `((?1)*a)`, and `run_recursion_diff.sh` called `build/pcrec`
# with no timeout at all — a hang, not a verdict, until a human killed it
# by PID).
#
# TWO PATHS, MEASURED, not one blanket mechanism. [CHK-1] ruling note (a)
# said "route through scripts/watchdog, the same mechanism gen_run already
# uses" — CHECKED here rather than assumed, because gen_run's own header
# already records that watchdog has a real per-call startup cost high-count
# inner loops must not pay. MEASURED 2026-08-25 (srRun, this change): 50
# calls each of `scripts/watchdog -s 20 -L .../wd_bench.log -- true` vs
# `"$TIMEOUT_BIN" 20 true` — 8.55s vs 0.127s, i.e. ~171ms/call for watchdog
# against ~2.5ms/call for $TIMEOUT_BIN, a ~68x multiplier and far past the
# 10%-is-material bar the brief set. Routing every one of the ~361 bare
# compiler call sites this fix sweeps through watchdog unconditionally would
# multiply the harness's own wall time rather than merely bound it — the
# identical tradeoff gen_run's own header already documents for its
# high-count inner loops, applied here to the OTHER half of the harness's
# process invocations.
#
# So: cheap by default, watchdog only where K37's actual hazard can occur.
# The hazard is a COMPILER that does not terminate (loops, or — worse for a
# plain timeout — runaway-allocates instead of looping) on a CALL-BEARING
# pattern (`(?R)`, `(?0)`, `(?N)`, `(?+N)`, `(?-N)`, `(?&name)`, `(?P>name)`,
# `\g<...>`, `\g'...'` — the recursion/subroutine-call constructs S159 sits
# in). Every call site in this tree passes its pattern as the LAST argument
# (pcrec's own `--` operand convention), so pcrec_run inspects it:
#
#   - default: "$TIMEOUT_BIN" "$(pcrec_timeout_secs)" "$@" — a bare
#     coreutils wall timeout, at $TIMEOUT_BIN's ~2.5ms/call cost. This alone
#     discharges K37's headline harm: a hanging compiler is now a bounded,
#     loud non-zero exit instead of an unbounded hang, on every call site.
#   - when the last argument matches a call-bearing construct, OR the
#     caller passes `--hostile` explicitly (a loop that cannot express its
#     pattern as the last argument, or a caller that already knows its
#     input is adversarial — a mech row, a sabotage-adjacent script): route
#     through scripts/watchdog instead, the SAME mechanism gen_run already
#     uses for generated code — wall + tree-RSS (a runaway-ALLOCATING
#     compiler slips past a plain timeout; watchdog's -m does not) + CPU +
#     one section-tagged line in build/watchdog.log.
#
# This choice is a MEASURED one, not a guess: if the population of
# call-bearing sites turns out to need watchdog's overhead paid more often
# than this heuristic predicts, that is a number to re-measure and record,
# not a reason to widen the default silently (D45's own revisit-when rule).
pcrec_run() {
    local hostile=0
    if [ "${1:-}" = "--hostile" ]; then hostile=1; shift; fi
    local what
    what="$(basename -- "${BASH_SOURCE[1]:-${0:-pcrec_run}}"):${BASH_LINENO[0]:-0}"
    if [ "$hostile" -eq 0 ] && [ "$#" -gt 0 ]; then
        local pat="${@: -1}"
        case "$pat" in
            *'(?R'*|*'(?&'*|*'(?P>'*|*'\g<'*|*"\\g'"*| \
            *'(?'[0-9]*|*'(?+'[0-9]*|*'(?-'[0-9]*)
                hostile=1 ;;
        esac
    fi
    # THE BOUND'S SHAPE (2026-08-25, the [CHK-1] battery at c448437): the
    # budget `pcrec_timeout_secs` (20 s plain / 60 s san, R23 V1, D45) is a
    # per-CASE wall the harness applies to ~23k calls; pcrec_run's job is to
    # turn a HANG into a verdict at script level, and a 20 s WALL on a 4 s
    # compile fails under `make -j12 test` (measured >2x CPU-time inflation,
    # 3-5x wall: counterk's K32-family cells died at 20 s, and four identity
    # sweeps scored two timed-out compiles as "changed emitted bytes"). So:
    # wall = 3x the budget (a hang is still a verdict at 60 s), and on the
    # watchdog path CPU = the budget itself (load-independent, D45's own
    # CPU-primary shape: GENCPU 10 s under GENTIMEOUT 60 s). The harness's
    # per-case budget is NOT changed here -- that is [TT-10]'s open residue.
    # [FLAG-DEMOTE] (D195) A LEVER NAMES ITS BINARY: a `--harness=` spelling
    # is accepted only by pcrec-harness (the same libpcrec, a superset CLI),
    # so a call that passes one to a `pcrec` binary runs its sibling
    # pcrec-harness instead ($PCREC_HARNESS overrides its path). One rule for
    # every pcrec_run site; a call site spells the lever and nothing else. A
    # check that the SHIPPED binary refuses a lever calls it without pcrec_run.
    if [ "$#" -gt 1 ] && [ "$(basename -- "$1")" = pcrec ]; then
        local _a
        for _a in "${@:2}"; do
            case "$_a" in --harness=*)
                set -- "${PCREC_HARNESS:-$(dirname -- "$1")/pcrec-harness}" "${@:2}"; break ;;
            esac
        done
    fi
    local _secs; _secs="$(pcrec_timeout_secs)"
    if [ "$hostile" -eq 1 ]; then
        "$GEN_LIB_ROOT/scripts/watchdog" -l "$what" -S "${WATCHDOG_SECTION:-pcrec_run}" \
            -s "$((_secs * 3))" -c "$_secs" -m "${PCRECRUNMEM:-512m}" \
            -L "${WATCHDOG_LOG:-$GEN_LIB_ROOT/build/watchdog.log}" -- "$@"
    else
        "$TIMEOUT_BIN" "$((_secs * 3))" "$@"
    fi
}

# _gen_cc_run <compiler> <argv...> — [TT-3] the ccache-cacheability shape fix.
#
# WHY THIS EXISTS. ccache cannot cache a combined compile-AND-link invocation
# (a .c source with -o and no -c): it only recognizes the single
# preprocess-and-compile-to-one-object shape. Nearly every gen_cc call site in
# this tree passes one or more .c sources straight to `-o <binary>` in ONE
# gcc invocation (compile driver.c/gen.c and link in the same command), which
# is exactly the shape ccache passes through uncached — MEASURED 2026-08-21:
# only 540/5466 compile calls were cacheable under a naive PATH-masquerade
# wiring (build/battery_union2.log). This function is the SINGLE place that
# reshapes the call: split each .c source into its own `-c` compile (the
# shape ccache caches), then link the resulting objects — same inputs, same
# compiler, same flags, same final artifact, different invocation SHAPE.
#
# GATED on CCACHE=1 (house style, same shape as LINTGEN above): when unset
# (the default), this is byte-for-byte the original one-shot call — no shape
# change, no ccache dependency, nothing about a plain `make test` differs.
# A call that already passes `-c` (pc4's split-by-hand, the D45 controls, the
# codegen multi-engine fixture) is already the cacheable shape and is left
# untouched either way.
# SPLIT ALONE MEASURED INSUFFICIENT (2026-08-21 follow-up): a full cold+warm
# `make test` cycle with only the split above raised cacheable calls to 65%
# but HITS stayed at 0.02% (2/11,765). Cause, isolated by micro-probe: ccache
# always hashes the full compiler argument list, and every one of these calls
# carries an `-I<per-case-tmp-dir>` flag whose VALUE is a fresh `mktemp`
# directory every single case — so even a source that never changes
# (tests/harness/driver.c, compiled ~20,000 times with identical content)
# never matched its own prior compile (probed 0/2 hits). The fix:
# CANONICALIZE the invocation before compiling. Every one of this file's
# call sites shares one shape — `-I <dir> ... -o <dir>/<name> src1.c
# [src2.c ...]`, the SAME <dir> in both places — so `cd`-ing into that
# directory and rewriting its `-I<dir>` to the textually-stable `-I.` makes
# the argument list identical across cases whenever the CONTENT is (probed:
# HIT). Sources that already live in <dir> (the varying per-case gen.c/pa.c)
# are referenced by their bare basename post-`cd` for the same reason;
# sources that live elsewhere (a fixed shared driver, e.g. tests/harness/
# driver.c or possdiff_driver.c) keep their own absolute path, which was
# already invocation-stable on its own.
gen_cc_relativize() {
    local outdir="$1"
    shift
    local out_flags=() f i n=$# args=("$@")
    i=0
    while [ "$i" -lt "$n" ]; do
        f="${args[$i]}"
        if [ "$f" = "-I" ] && [ "$((i + 1))" -lt "$n" ] && [ "${args[$((i + 1))]}" = "$outdir" ]; then
            out_flags+=("-I.")
            i=$((i + 2))
            continue
        fi
        case "$f" in
            "-I$outdir") out_flags+=("-I.") ;;
            *) out_flags+=("$f") ;;
        esac
        i=$((i + 1))
    done
    printf '%s\n' "${out_flags[@]}"
}
export -f gen_cc_relativize

_gen_cc_run() {
    local cc="$1"
    shift
    if [ "${CCACHE:-0}" != "1" ]; then
        "$cc" "$@"
        return $?
    fi
    local a has_c=0
    for a in "$@"; do
        if [ "$a" = "-c" ]; then has_c=1; break; fi
    done
    if [ "$has_c" -eq 1 ]; then
        "$cc" "$@"
        return $?
    fi
    local out="" flags=() csrcs=()
    local args=("$@") n i
    n=${#args[@]}
    i=0
    while [ "$i" -lt "$n" ]; do
        a="${args[$i]}"
        if [ "$a" = "-o" ] && [ -z "$out" ]; then
            out="${args[$((i + 1))]}"
            i=$((i + 2))
            continue
        fi
        case "$a" in
            *.c) csrcs+=("$a") ;;
            *) flags+=("$a") ;;
        esac
        i=$((i + 1))
    done
    # Safety net: not the compile+link shape this split understands (no -o,
    # or no .c sources at all — e.g. linking pre-built .o's) — run the
    # original call rather than guess at a reshaping.
    if [ -z "$out" ] || [ "${#csrcs[@]}" -eq 0 ]; then
        "$cc" "$@"
        return $?
    fi
    local outdir outbase cflags=() rc=0 src ob objs=() used=" "
    outdir="$(dirname "$out")"
    outbase="$(basename "$out")"
    while IFS= read -r a; do cflags+=("$a"); done < <(gen_cc_relativize "$outdir" "${flags[@]}")
    ( cd "$outdir" || exit 1
      for src in "${csrcs[@]}"; do
          if [ "$(dirname "$src")" = "$outdir" ]; then
              relsrc="$(basename "$src")"
          else
              relsrc="$src"
          fi
          ob="$(basename "$src" .c).o"
          # Collision guard: two sources reducing to the same object
          # basename (never observed across today's call sites, but
          # a silent link-time clobber would be a worse bug than a
          # slightly uglier name) get an index suffix instead.
          case "$used" in
              *" $ob "*) ob="$(basename "$src" .c)_$(echo -n "$src" | cksum | cut -d' ' -f1).o" ;;
          esac
          used="$used$ob "
          "$cc" "${cflags[@]}" -c -o "$ob" "$relsrc" || exit $?
          objs+=("$ob")
      done
      "$cc" "${cflags[@]}" -o "$outbase" "${objs[@]}"
    )
    rc=$?
    return "$rc"
}
export -f _gen_cc_run

# gen_cc <case-label> <compiler-argv...>
#
# Runs one compile of GENERATED C under the budget. Always leaves the
# compiler's combined output (or the timeout diagnostic) in $GEN_CC_LOG, so a
# caller reports the same way whichever happened.
#
#   0    compiled
#   124  TIMED OUT — $GEN_CC_LOG carries the D45 diagnostic, naming the case
#   n    the compiler's own status ($GEN_CC_LOG carries its output)
#
# 124 is `timeout`'s own exit status and is checked EXACTLY, not as ">= 124":
# a compiler that segfaults exits 139 and a compiler that is OOM-killed exits
# 137, and calling either of those a timeout would send the reader looking for
# a slow machine instead of a crash.
gen_cc() {
    local what="$1"
    shift
    local cpu wall rc
    cpu="$(gen_cpu_secs)"
    wall="$(gen_timeout_secs)"
    # RLIMIT_CPU soft-only (hard raised as an escalation backstop, failure
    # ignored): at the soft limit the kernel delivers SIGXCPU, which gcc's
    # driver reports as "CPU time limit exceeded signal terminated program
    # cc1" (MEASURED) — textually distinct from an OOM-kill's "Killed
    # signal", so a CPU breach never masquerades as a crash or vice versa.
    # Soft=hard would escalate straight to SIGKILL and destroy exactly that
    # distinction. The rlimit is per-process, not per-tree; the pathology
    # class is one cc1 grinding, and cc1 gets its own bounded counter.
    # The whole split sequence (compile, compile, ..., link when CCACHE=1)
    # runs under the SAME budget as the original one-shot call — ccache
    # makes a hit near-instant, so the sum comfortably fits, and a real
    # miss on every source is still bounded by the same numbers a plain
    # compile was bounded by.
    #
    # [INFRASTRUCTURE, 2026-09-10] darwin's SIGXCPU wording is SPELLED
    # DIFFERENTLY, and on Homebrew GCC 16.2.0/ARM64 the driver additionally
    # SEGFAULTS while reporting it: "internal compiler error: Cputime limit
    # exceeded: 24 signal terminated program cc1", exit 139 (SIGSEGV) rather
    # than the clean rc=152 Linux reports — reproduced standalone with no
    # pcrec involved: `(ulimit -S -t 1; gcc-16 -O2 -c -o /dev/null
    # <a slow-to-compile .c file>)`. Darwin libc's strsignal(SIGXCPU) is
    # "Cputime limit exceeded" (no space) where Linux's is "CPU time limit
    # exceeded" (with one) — the SAME underlying SIGXCPU delivery, a
    # platform libc string table difference that gcc's own crash-while-
    # reporting-it turns into a different exit code too. Both spellings are
    # accepted below; this WIDENS what counts as a CPU-budget kill, it does
    # not loosen rc=152's own strict check, and a genuine crash unrelated to
    # the CPU limit (neither wording present, rc anything) still falls
    # through unclaimed on every platform, Linux included.
    GEN_CC_LOG="$("$TIMEOUT_BIN" "$wall" bash -c \
        'ulimit -S -t "$1" 2>/dev/null; ulimit -H -t $(($1 + 30)) 2>/dev/null; shift; _gen_cc_run "$@"' \
        _ "$cpu" "$@" 2>&1)"
    rc=$?
    if [ "$rc" -eq 152 ] \
       || printf '%s' "$GEN_CC_LOG" | grep -q -e 'CPU time limit exceeded' -e 'Cputime limit exceeded'; then
        GEN_CC_LOG="D45 CPU BUDGET: compiling generated C for [$what] exceeded ${cpu}s of CPU time.
  This is a FAILURE, not a slow box (docs/dev/decisions.md D45): CPU time is
  load-independent, so this compile genuinely NEEDS more than ${cpu}s of work —
  a compile-time regression in the emitter or a pathological emitted shape.
  Reproduce:  $*
  If the artifact legitimately needs more, raise the budget with the
  measurement recorded in docs/testing.md -- GENCPU (plain, now ${GENCPU:-10}s)
  or GENCPU_SAN (sanitizer axes, now ${GENCPU_SAN:-200}s).
  Compiler output was:
$GEN_CC_LOG"
        [ "$rc" -ne 0 ] || rc=1
    elif [ "$rc" -eq 124 ]; then
        GEN_CC_LOG="D45 WALL BACKSTOP: compiling generated C for [$what] exceeded ${wall}s of
  wall time WITHOUT exceeding ${cpu}s of CPU — it was STUCK, not working
  (blocked, deadlocked, or swapping; a compile doing too much work is killed
  by the CPU budget first). Investigate what it was waiting on, not how big
  the artifact is.
  Reproduce:  $*
  Overrides: GENTIMEOUT (plain, now ${GENTIMEOUT:-60}s) / GENTIMEOUT_SAN
  (sanitizer axes, now ${GENTIMEOUT_SAN:-180}s)."
    fi
    return $rc
}

# gen_run_secs — the budget for ONE EXECUTION of a generated matcher (or a
# driver binary built around one) on the current axis, in seconds.
#
# WHY THIS EXISTS (2026-08-16, twenty-fifth session; the gap is flagged in
# tests/vm/CLAUDE.md). D45 bounds every COMPILE of emitted C and nothing
# bounded its EXECUTION, so a matcher that is merely slow read as a hang for
# as long as it took — the [ENG-BREP] battery leg spent nine minutes that way
# on a run that was quadratic-and-correct. Same rule as D45: exceeding the
# budget is a loud FAILURE naming the case, never a hang, never a silent skip.
#
# WHY THE NUMBERS. A normal generated-matcher run is sub-millisecond;
# tests/harness/run.sh has bounded its per-cell runs at a flat 10 s since
# before D45 and nothing legitimate has ever approached it. 10 s plain keeps
# that calibration; 60 s on the sanitizer axes matches the D45 ratio
# (instrumentation is legitimately several times slower). Env-overridable,
# same revisit-when: a LEGITIMATE run measured needing more raises the
# default WITH the measurement recorded, never silently.
#
# SINCE THE CPU-PRIMARY ruling (see the header), this wall number plays two
# roles: (a) gen_run's wall BACKSTOP behind the gen_cpu_secs primary — kept
# TIGHT (not 60/180 like the compile backstop) because legitimate runs are
# three orders of magnitude below it, and a tight backstop bounds the waste
# from a stuck run; the cost is that a SPINNER under >2x contention can hit
# wall before CPU and draw verdict=timeout instead of cpukill, which the log
# line's own cpu= field disambiguates at a glance; (b) the SOLE bound at
# cheap-shape inner-loop sites (harness cells, vm_oracle/fuzz run loops),
# which have no CPU limit — fine, because their legit costs never approach
# it, so the contention-flake geometry that bit the compile budget cannot
# arise there.
gen_run_secs() {
    case " ${GENCFLAGS:-} ${CFLAGS:-} ${TSANFLAGS:-} ${SANFLAGS:-} " in
        *-fsanitize=*) printf '%s\n' "${GENRUNTIMEOUT_SAN:-60}" ;;
        *)             printf '%s\n' "${GENRUNTIMEOUT:-10}" ;;
    esac
}

# gen_run <case-label> <argv...>
#
# Runs one generated-matcher execution under the budget above PLUS a memory
# ceiling, via scripts/watchdog (which see): wall timeout, peak-tree-RSS
# limit, and one log line per execution in build/watchdog.log (override:
# WATCHDOG_LOG). Suites set WATCHDOG_SECTION once so the label is findable
# among every other suite's lines. stdout/stderr pass through untouched —
# callers capture stdout exactly as they would running the binary bare.
#
#   0    ran to completion with status 0
#   124  TIMED OUT — a FAILURE (this file's rule), watchdog logged it
#   122  KILLED ON MEMORY — a FAILURE; generated matchers are allocation-free
#        by construction, so tree RSS beyond subject + driver overhead is a
#        runaway, not a big workload (default ceiling 512m: GENRUNMEM)
#   n    the binary's own status
#
# 124/122 are checked EXACTLY by callers, same reasoning as gen_cc: 139 is a
# crash and 137 an external OOM-kill, and either called "timeout" sends the
# reader hunting a slow box instead of a bug.
gen_run() {
    local what="$1"
    shift
    # GEN_LIB_ROOT: computed once, see the file header.
    "$GEN_LIB_ROOT/scripts/watchdog" \
        -l "$what" -c "$(gen_cpu_secs)" -s "$(gen_run_secs)" -m "${GENRUNMEM:-512m}" \
        -L "${WATCHDOG_LOG:-$GEN_LIB_ROOT/build/watchdog.log}" -- "$@"
}

# gen_cell <argv...>
#
# The PER-CELL form of gen_run, for the inner loops that capture a matcher's
# answer: got="$(gen_cell "$d/t" "$subj" 2>/dev/null)". Same budget as gen_run
# (wall only, $TIMEOUT_BIN: no per-call watchdog, whose ~170 ms is too dear
# for thousands of cells; the CPU/RSS caps stay gen_run's, for batches).
#
# WHY NOT A BARE `got="$("$TIMEOUT_BIN" N bin ...)"`: the $(...) drops the
# rc, so a hang (rc 124) reads as an EMPTY answer, which PASSES wherever the
# expected answer is empty (a find-all with no match; r176 GB-2). On a
# timeout this prints, instead of an answer, the one line
#     TIMED OUT after Ns: <argv>
# and returns 124, so a caller comparing against ANY expected value fails,
# loudly and naming the cell (the model is tests/harness/run.sh's TIMED OUT).
# Any other rc passes through with the output untouched. 124 is checked
# exactly (139 is a crash, 137 an external kill).
gen_cell() {
    local out rc secs
    secs="$(gen_run_secs)"
    out="$("$TIMEOUT_BIN" "$secs" "$@")"
    rc=$?
    if [ "$rc" -eq 124 ]; then
        printf 'TIMED OUT after %ss: %s\n' "$secs" "$*"
        return 124
    fi
    # re-terminate the capture's lines: a `while read` consumer (the iterator
    # cells) drops a last line with no newline; a $(...) caller never sees it
    [ -z "$out" ] || printf '%s\n' "$out"
    return "$rc"
}

# Runnable as a command so NON-SHELL suites get the same number from the same
# file rather than re-deriving the rule:  bash tests/lib/gen_timeout.sh secs
if [ "${1:-}" = "secs" ]; then gen_timeout_secs; fi
if [ "${1:-}" = "runsecs" ]; then gen_run_secs; fi
if [ "${1:-}" = "cpusecs" ]; then gen_cpu_secs; fi

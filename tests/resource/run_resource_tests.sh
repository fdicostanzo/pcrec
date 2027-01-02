#!/usr/bin/env bash
# tests/resource/run_resource_tests.sh — [M4.7b] the K7 pin.
#
# WHY THIS FILE EXISTS AND IS NOT A .rxt. K7's own entry said so before the fix
# did: "a SIGKILL is not a `perr` (the harness correctly treats rc >= 124 as a
# crash, not a rejection), so pinning it needs a purpose-built check." Every
# other suite here asserts something about what a pattern MATCHES or what
# diagnostic it draws. This one asserts something about what compiling it
# COSTS, which no .rxt block can express: the `perr` expectation a repro shape
# needs is indistinguishable, to the harness, from the crash it used to
# produce. So the assertions below are on the process, not on the language.
#
# WHAT K7 WAS. A large bounded repeat (`a{0,65535}`, `a{0,40000}`) exhausted
# memory and the process was SIGKILLed, instead of reaching the DFA state cap
# that exists to prevent exactly this — and under a caller-set address-space
# limit, pcrec_compile ABORTED THE CALLER'S PROCESS with no diagnostic at all,
# which for a library is the worst outcome on the list. Measured before the
# fix, on this box: `a{0,16000}` cost 2.7 GB, `a{0,20000}` cost 4.7 GB, and
# `a{0,25000}` upward died one way or the other.
#
# WHAT THE FIX WAS, in one line each, because these assertions are only
# meaningful against it:
#   1. PCREC_MAX_SUBSET_ELEMS (src/core/limits.h) bounds the subset
#      construction's own dominant memory term — the total number of NFA-state
#      list ELEMENTS interned — which the pre-existing state-COUNT cap does
#      not, because `a{0,N}` builds Theta(N) states whose lists are each
#      Theta(N) long. Charged in src/ir/dfa.c's intern(), so the refusal
#      happens DURING construction rather than after it.
#   2. Every allocation on the compile path reports through pcrec_ctx_nomem()
#      instead of abort(), so a malloc that fails under a caller's limit is a
#      diagnosed refusal and not a dead caller process. [REVW.U L8-F6(a)]
#      THE FILE LIST USED TO BE HAND-WRITTEN HERE AND WENT STALE (the
#      code review's own finding, six files named where the tree carries
#      raw allocations in ten) — Section 0 below is the DERIVED replacement,
#      a census over the tree itself rather than a sentence someone typed
#      once.
#
# THE TWO SECTIONS BELOW TEST THOSE TWO THINGS SEPARATELY, and they have to be
# separate: with the budget in place, section 1's shapes are refused by the
# BUDGET long before any malloc fails, so section 1 cannot exercise the
# allocator paths at all. Section 2 forces a real allocation failure with an
# address-space limit far below what a legitimate pattern needs, which is the
# only way to reach that code — and is a positive control for it, not just a
# repro: if pcrec_ctx_nomem were reverted to abort(), section 2 fails and section 1
# does not notice.
#
# Usage: bash tests/resource/run_resource_tests.sh
# Env:   PCREC (default <root>/build/pcrec)
#        K7_MEM   peak-tree-RSS ceiling per compile (default 512m)
#        K7_SECS  wall budget per compile (default 120)
#        K7_CPU   CPU budget per compile, Section 1's own bound (default 10)
#        MINFAST_CPU  CPU budget per compile of Section 1d's minimization
#                  witnesses (default 1)
#        ALTNF_CPU, ALTNF_MEM  CPU budget and memory ceiling per compile of
#                  Section 1g's alternation witnesses (default 8, 320m)
#        LOAD_GUARD_RATIO  [TT-10] 1-min-load/nproc threshold above which a
#                  123/124 kill is reported INCONCLUSIVE instead of FAIL
#                  (default 2.0; tests/lib/load_guard.sh has the measurement)

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
CC="${CC:-cc}"   # [CC-DIFF] STEP 1 -- the [OPT-4.1] lowered-cap reference build below

# [TT-10] tests/lib/load_guard.sh — see its own header for the measurement
# and threshold. Section 1's watchdog CPU/wall kills (123/124) are the two
# outcomes a contended box can produce for a reason unrelated to the
# compiler; every other outcome (0, 1, 122, 134, 137) is unaffected by load
# and stays a real PASS/FAIL exactly as before.
. "$ROOT_DIR/tests/lib/timeout_bin.sh"   # [TT-6]/[K37] $TIMEOUT_BIN for the exec'd bound below
. "$ROOT_DIR/tests/lib/lib_srcs.sh"   # [MEMFN] R4a: the library's source list (src/ + memfn/src/)
. "$ROOT_DIR/tests/lib/load_guard.sh"

# The ceiling. 512m matches tests/lib/gen_timeout.sh's GENRUNMEM default, and
# is chosen the same way: three-and-change times the worst LEGITIMATE cost, so
# a breach is a runaway rather than a busy box. Post-fix, the most expensive
# case below peaks at roughly 150 MB (the budget's own ceiling — see
# PCREC_MAX_SUBSET_ELEMS for the measured bytes-per-element that sets it), and
# every case that COMPILES peaks far under that. Pre-fix, four of these cases
# exceeded 2 GB and three could not finish at all.
#
# Same revisit-when as D45's budgets: if a legitimate case is MEASURED needing
# more, raise the default with the measurement recorded, never silently.
K7_MEM="${K7_MEM:-512m}"
K7_SECS="${K7_SECS:-120}"
# THE CPU BUDGET IS A RUNAWAY CEILING, and the number says which cost it
# prices. It was 45 s while Moore's minimization made `a{0,25000}` cost 15.4 s
# (K25: O(n) rounds on an n-state chain); [DFA-MIN-FAST] B2 moved minimization
# onto the n log n partition primitive (src/ir/partition.c) and the budget came
# back down to the ~10 s this comment always named as "what the construction
# side alone would need" (for every cell this budget bounds). MEASURED (docs/design/dfa_engine/min_fast/retime_r1.tsv, every
# cell this budget bounds, dev box 7700X, on the B1+B2 prototype; re-run on the
# built tree in docs/dev/lanes/minbuild_report.md): the slowest cell is
# 0.43 s (`a{65535} --engine=dfa`, the wording cell, not minimization), then
# 0.28 s (the auto fallback); every minimization cell is 0.02-0.12 s. RE-MEASURED
# at load 8-16 on 16 cores (review r139 COMPLEXITY-3): the slowest cell reads
# 0.60 s (BASE 0.59, the subject does not move it), so 10 s is ~17x that on the
# dev box (~23x on a quiet one), ~6x on ubuntubudu (2.3-2.6x slower single
# core) and still ~3x under the >2x `make -j12` CPU inflation D45's
# calibration note records. The load guard excuses only load/nproc > 2.0, so a
# `make -j<nproc>` beside the suite is NOT excused. The performance assertion is NOT this budget: Section 1d's
# witnesses carry it at 1 s.
K7_CPU="${K7_CPU:-10}"

WORKDIR="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"
trap 'rm -rf "$WORKDIR"' EXIT
export WATCHDOG_SECTION="resource"

pass=0; fail=0; inconc=0; skip=0
ok()   { echo "PASS: $*"; pass=$((pass + 1)); }
bad()  { echo "FAIL: $*"; fail=$((fail + 1)); }
# [MACPORT] a FOURTH outcome, distinct from INCONCLUSIVE: a whole SECTION
# this box cannot run at all (Section 2 needs a BINDING `ulimit -v`, which
# darwin does not have), never a per-cell load-contention reclassification.
skip() { echo "SKIP: $*"; skip=$((skip + 1)); }
# [TT-10] a THIRD outcome, counted and printed separately — never folded
# into pass (that would misreport an unreliable reading as validated) or
# into fail (that would misreport box contention as a regression).
inc()  { echo "INCONCLUSIVE: $*"; inconc=$((inconc + 1)); }

# RESOURCE_ONLY="clskit walk" runs those groups alone (the mech rows' selector,
# SAB_GROUPS); unset or empty runs every group. A name that is no group, or a
# selection under which no check ran, is a FAILURE. A helper one group takes
# from another is defined outside both guards.
ONLY="${RESOURCE_ONLY:-}"
GROUPS_ALL="census k7 k67 minfast walk possess vlookbehind altnf subset onepass clskit alloc pfdrop identity"
for g in $ONLY; do
    case " $GROUPS_ALL " in
        *" $g "*) ;;
        *) echo "FAIL: [GROUPS] RESOURCE_ONLY names no group '$g' (groups: $GROUPS_ALL)"
           echo "checks passed: 0"; echo "checks failed: 1"; exit 1 ;;
    esac
done
group() { # NAME HEADER: is the group selected? prints its header
    # a block whose name is not declared would run under no selection, `make test` included (r446 F4)
    case " $GROUPS_ALL " in *" $1 "*) ;; *) bad "[GROUPS] group '$1' is not in GROUPS_ALL"; return 1 ;; esac
    case " ${ONLY:-$GROUPS_ALL} " in *" $1 "*) ;; *) return 1 ;; esac
    echo "== $2 =="
}

# ---------------------------------------------------------------------------
# Section 0 — [REVW.U L8-F6(a)] THE ALLOCATION-SITE CENSUS: the population
# this whole file's claim is ABOUT, derived by grep rather than asserted by
# a hand-written list.
#
# Lens 8's own finding (`docs/dev/reviews/lens_reports/lens8_error_cleanup.md`
# F6): the header above used to name six files
# (`src/core/{arena,sb,compile}.c, src/ir/{nfa,dfa}.c, src/opt/minimize.c`)
# as the whole population of raw allocation call sites on the compile path —
# a claim that went stale silently: `src/opt/scanedge.c` and
# `src/gen/emit_dfa.c` both gained raw allocations since, and nothing here
# noticed. "The file list is stale" is `learnings.md` §3's own recurring
# class, third instance in that section's own words (`dialimpl`'s §5.3a
# manifest, `w23implfix`'s five-token withdrawal check).
#
# THE CENSUS IS A FILE-SET MANIFEST, NOT A BARE COUNT (K35: an exact count
# disarms itself through its own failure message — "expected 38, got 40"
# says nothing about WHICH file moved). Every raw `malloc`/`calloc`/
# `realloc`/`strdup` call in `src/` + `cli/` is swept by file, comment lines
# excluded (a `//`- or `*`-prefixed line naming one of the four words is not
# a call site), and the resulting FILE SET is compared against a pinned
# manifest naming exactly which files the discipline's claim covers today.
# A file gaining or losing its first/last raw allocation site is the event
# this section exists to make loud.
census_allocsites() {
    local files
    files="$(grep -rlE '\b(malloc|calloc|realloc|strdup)[[:space:]]*\(' \
                 "$ROOT_DIR/src" "$ROOT_DIR/cli" --include='*.c' \
             | LC_ALL=C sort \
             | sed "s|^$ROOT_DIR/||")"

    # THE PINNED MANIFEST. Re-derive by running this section's own grep
    # (above) when a file's raw-allocation population changes — never edit
    # this list to make a red run pass without re-reading why it moved.
    local expected='cli/main.c
src/core/arena.c
src/core/compile.c
src/core/sb.c
src/ir/dfa.c
src/ir/nfa.c
src/opt/dfamemo.c
src/opt/scanedge.c
src/parse/rxt_source.c'
    # [ARENA-SCOPES] (lane arenatri, 2026-11-25) src/opt/minimize.c LEFT: its
    # local tables moved to pcrec_scope_malloc (scope-owned, freed on the one
    # return and by the arena's teardown on a refusal), so it holds no raw
    # malloc/calloc/realloc/strdup call any more; the discipline covers it
    # through the arena, not through a raw-site pin.
    # [K99] (lane oldcrash, 2026-12-23) src/dump/callouts_dump.c LEFT: its one
    # raw call, a malloc(1) for the empty listing, is `pcrec_sb_take_err`'s now
    # (src/core/sb.c), which every listing takes its text through.
    # [OPT-RETRY-REUSE] (lane k67, 2026-09-29) src/opt/dfamemo.c joined:
    # a restored machine's `st` must be heap, because job_cleanup free()s
    # every machine's `st`; the one malloc routes through pcrec_ctx_nomem.

    if [ "$files" = "$expected" ]; then
        local n
        n="$(printf '%s\n' "$files" | wc -l | tr -d ' ')"
        ok "[census] raw allocation sites live in exactly the $n pinned files: $(printf '%s' "$files" | tr '\n' ' ')"
    else
        bad "[census] the raw-allocation FILE SET moved — the discipline's own population changed and nothing named it. Expected:
$expected
Got:
$files"
    fi

    # THE SITE COUNT PER FILE IS PRINTED, NEVER PINNED (K35's floor rule:
    # a per-line count is the shape a refactor legitimately moves — an
    # `if (!p) { ... }` restructured into a helper changes the line count
    # with zero change to the population's SHAPE, which is what the file
    # set above actually guards).
    local f n
    while IFS= read -r f; do
        [ -n "$f" ] || continue
        n="$(grep -cE '\b(malloc|calloc|realloc|strdup)[[:space:]]*\(' "$ROOT_DIR/$f")"
        echo "  $f: $n site(s)"
    done <<< "$files"
}
if group census "[REVW.U L8-F6(a)] Section 0 — the allocation-site census"; then
census_allocsites
fi   # group census
echo

if group k7 "[K7] COMPILE-SIDE RESOURCE BOUNDS"; then
echo "   ceiling: peak tree RSS $K7_MEM, wall ${K7_SECS}s, CPU ${K7_CPU}s per compile"
echo

# ---------------------------------------------------------------------------
# Section 1 — the K7 repro shapes reach a bounded outcome.
#
# Each shape must end in one of exactly two states: compiled (rc 0), or
# REFUSED with a diagnostic (rc 1). Everything else is the bug: 134 is the
# abort K7's entry calls the worst failure mode, 122 is the memory runaway it
# was filed for, 124/123 the unbounded grind that preceded it, and 137 an
# external OOM kill.
#
# WHICH SHAPES COMPILE AND WHICH REFUSE IS DELIBERATELY NOT ASSERTED HERE.
# That boundary is a function of PCREC_MAX_SUBSET_ELEMS, and pinning it in
# this file would mean re-tuning the budget and this test together — a control
# sharing a source with what it controls, which is the failure mode this
# project has hit most often. What is asserted is the property the budget
# EXISTS to provide and that no tuning may cost: bounded time, bounded memory,
# and a diagnosis either way. Section 3 pins the refusal's WORDING against the
# one shape whose verdict cannot turn on any plausible retuning; where the
# boundary sits for everything else is limits.h's business.
# ---------------------------------------------------------------------------
shapes=(
    'a{0,65535}'      # K7's headline repro — SIGKILL before the fix
    'a{,65535}'       # the `{,m}` spelling of the same (PCRE2 10.43+)
    'a{1,65535}'      # non-zero lower bound, same optional tail
    'a{0,40000}'      # K7's second recorded SIGKILL
    'a{0,25000}'      # the narrowed threshold: SIGABRT under a 6 GB limit
    'a{0,20000}'      # the last form that "worked", at 4.7 GB
    'a{65535}'        # exact count: reached its diagnostic at 2.1 GB / 23.9 s
    'a{20000}'        # exact count, mid-range — compiled, at 845 MB
    '(ab){0,30000}'   # multi-byte body, so the blowup is not a single-atom quirk
    '[a-z]{0,30000}'  # class body
    '(a|b){0,30000}'  # a choice point in the body (the VM's own replication axis)
)

for pat in "${shapes[@]}"; do
    out="$WORKDIR/o.c"
    rm -f "$out"
    log="$("$ROOT_DIR/scripts/watchdog" -l "compile $pat" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -p rx -o "$out" --pattern "$pat" 2>&1)"   # [K37]: the wrapper (watchdog) IS the bound and execs a BINARY -- the compiler itself, never a bash function -- on ONE line so the check sees both
    rc=$?
    case $rc in
        0) ok "'$pat' compiles within the ceiling" ;;
        1) if printf '%s' "$log" | grep -q 'too complex\|too large\|out of memory'; then
               ok "'$pat' refused cleanly: $(printf '%s' "$log" | head -1)"
           else
               bad "'$pat' exited 1 with an unrecognised diagnostic: $log"
           fi ;;
        122) bad "'$pat' EXCEEDED $K7_MEM of tree RSS — this is K7 itself" ;;
        # [TT-10] 123/124 are the two outcomes docs/testing.md's own
        # measurement (and the K31 addendum) says a contended box can
        # produce for a reason that has nothing to do with the compiler:
        # CPU-TIME ACCOUNTING itself inflates under real contention, not
        # merely wall stretching around fixed work. Check the load AFTER
        # the kill, not before running the shape — a box that was fine at
        # the START of the loop and got contended by the END must not be
        # read as quiet, and checking only on the two outcomes that could
        # plausibly BE a load artifact means every other outcome (0, 1,
        # 122, 134, 137) keeps its full meaning regardless of load.
        123) if load_guard_tripped; then
                 inc "'$pat' EXCEEDED ${K7_CPU}s of CPU, but the box is too contended for that to mean anything (ratio $(load_guard_ratio) > $LOAD_GUARD_RATIO) — solo re-run owed"
             else
                 bad "'$pat' EXCEEDED ${K7_CPU}s of CPU — the cap is not firing early enough"
             fi ;;
        124) if load_guard_tripped; then
                 inc "'$pat' EXCEEDED ${K7_SECS}s of wall time, but the box is too contended for that to mean anything (ratio $(load_guard_ratio) > $LOAD_GUARD_RATIO) — solo re-run owed"
             else
                 bad "'$pat' EXCEEDED ${K7_SECS}s of wall time (stuck, not working)"
             fi ;;
        134) bad "'$pat' ABORTED (rc 134) — a library must not abort its caller" ;;
        137) bad "'$pat' was SIGKILLed (rc 137) — K7's original signature" ;;
        *)   bad "'$pat' exited $rc, which is neither a compile nor a refusal: $log" ;;
    esac
done

echo

# ---------------------------------------------------------------------------
# Section 1b — [ART-SIZE]/D84: the three shapes above whose ACCEPTANCE MOVED.
#
# These COMPILED before the emitted-size caps landed and REFUSE now. That is
# the intended reading of D84 ruling 2 ("a large byte count makes the artifact
# unusable"; Frank: "I'd rather it FAIL and document how to handle oversized
# results") — but an acceptance change has to be RECORDED, not discovered, so
# each shape is pinned here with the size it used to produce. Section 1's loop
# above already accepts a clean 'too large' refusal as a pass; this section is
# what makes these three shapes' refusal EXPECTED rather than merely tolerated,
# and what would fail loudly if a future change silently re-accepted them at a
# megabyte-plus.
#
# All three are TABLE-dominated (their code is tens of KB), so it is the TOTAL
# cap that refuses them and `--unroll` would not shrink them — which is exactly
# what docs/spec/limits.md's "Handling an oversized artifact" tells a user, and
# these are the shapes it is written about.
#
# THE SECOND CELL PER SHAPE IS THE OVERRIDE'S OWN TEST: raising the cap past
# the measured size must re-accept the pattern. That is the only place the
# raise-only override is exercised end to end, and it is the answer to "how do
# I still get this artifact" being a real answer rather than a sentence.
# ---------------------------------------------------------------------------
# [OPT-4] 2026-08-29 — THE THIRD SHAPE KEEPS `-fno-prefilter-collapse`, AND
# UNDER FRANK'S RULING B THE REASON IS BETTER THAN IT WAS. `(a|b){0,30000}`'s
# 1.33 MB is almost entirely its hybrid PREFILTER's tables. Ruling B builds the
# EXACT prefilter at the default, so the total cap REFUSES that artifact as it
# always did — and then the SIZE RUNG retries with the collapsed prefilter and
# ships 32,298 bytes instead. The cap therefore still fires on this shape; what
# changed is that firing is no longer the end of the story.
#
# So this row denies the axis to observe the REFUSAL (the rung is what
# `-fno-prefilter-collapse` turns off, and observing a refusal is the only
# thing that flag still buys a caller), and the row below pins the DEFAULT
# outcome — the rescue — from a run. Together they assert both halves of
# ruling B on one shape: the cap catches the exact artifact, the rung ships a
# smaller one. The other two shapes, whose bulk is the VM body rather than a
# prefilter, have nothing to collapse and refuse at the default untouched,
# which is why they carry no flag.
# [K177] 2026-12-06 (lane k177fix) ROW 1 GAINED `--engine=dfa`: the size-cap
# ladder's `decline-dfa-size` row now takes an auto-selected DFA artifact
# still over the cap after the DFA's own rungs to the VM, so under auto this
# shape compiles (VM, `size-cap-retry`, MEASURED). Under `--engine=dfa` the
# DFA was the caller's demand and the cap still refuses (1,037,298 B,
# MEASURED): the CAP still works, the WITNESS needs the engine named.
# Row 2 carries `--size-cap=refuse`: `min-size` builds this shape under the cap
# (937,168 B), and a compile refused for its size is run once more there
# (docs/spec/tuning.md §5.5), so without the switch it compiles.
size_moved=(
    '(?:[a-z][0-9]){1,13000}:1034779:--engine=dfa'
    '(a|b){5,30000}:1335297:-fno-scan-edge -fno-prefilter-collapse -fprefilter --harness=no-start-pinned --size-cap=refuse'
)
# [K59RUNG] 2026-09-17 (lane btriage, triage of the dial+K59 train's own
# merge battery, cf0962e3) — ROW 1 MOVED AGAIN, and ROW 2 IS GONE FROM THIS
# LOOP ENTIRELY. `[K59-PREMUL]`'s drop ladder (docs/dev/known_issues.md K59,
# `src/core/compile.c`'s `SDR_NO_PREMUL` rung) is a SECOND automatic retry on
# ANY emitted-size-cap refusal whose artifact is DFA-engine and still carries
# a premultiplied transition table — unconditionally, at every `--tune`
# position, not only `min-size` — so it fires here exactly as it fires on
# K59's own witness. `(?:[a-z][0-9]){1,8000}` (no flags) now compiles at
# 634,778 bytes (`the emitted-size cap forced a smaller artifact: dropped
# the premultiplied DFA transition table`, MEASURED); `{1,13000}` still
# reaches both rungs and refuses at 1,034,779 — the CAP still works, the
# WITNESS stopped reaching it, the same sentence every prior event in this
# file has needed.
#
# `a{5,25000}` (row 2, `-fno-scan-edge --harness=no-start-pinned`) has NO larger
# witness in this loop's shape: the rung is scoped to `fit.chosen ==
# ENGM_DFA` alone (row 3 keeps its old 1,335,297-byte refusal untouched
# because `-fprefilter` forces the VM engine, which the rung structurally
# cannot reach), and `a{5,N}`'s single-byte-class CHAIN is exactly K25's
# pathological minimization shape — MEASURED: raising N past ~31,500 under
# these same deny flags moves from "refuses at ~955-971 KB, still under the
# rescued size" straight into 20+ second single-compile stalls with no
# refusal reached (K25, not this row's own defect), and two substitute
# shapes tried under the identical flags (a two-position alternating chain
# at the same order of N; two independent `{5,16000}` chains concatenated)
# either hit the SAME slow zone or fell out of the DFA engine before ever
# reaching the byte cap (`auto route's DFA attempt exceeded the work
# budget`). No safe default-reaching witness was found in this budget, so
# row 2 is retired from the refusal loop and re-pinned as an ACCEPTANCE
# below instead, following the exact precedent this file already used for
# [OPT-4.1]'s nullable twin and [OPT-4.2]'s tripwire flip: a mechanism that
# generally rescues a shape does not leave that shape asserting nothing,
# it flips what the shape asserts.
# [CC-DIFF] STEP 1, 2026-09-03 — ROWS 2-3 MOVED AGAIN, and the mechanism is a
# THIRD one: the UNIFORM-TABLE FOLD. `a{0,25000}` and `(a|b){0,30000}` both
# have MIN 0, so EVERY reachable state of their automaton accepts (a prefix
# of any length up to the bound is itself a valid match), which makes the
# whole accept table one constant cell — `RX_DFA_UNIFORM_FOLDS 2` on both,
# MEASURED — and the fold has no deny flag (docs/dev/decisions.md, and this
# file's own [OPT-5] paragraph above already explains why: "there is no fold
# mode anywhere upstream, no pass decides it"). `a{0,25000}` shrank to
# 754,605 bytes, `(a|b){0,30000}` to 921,143 — both under the 1,000,000-byte
# cap that used to refuse them, MEASURED with every flag the OLD rows already
# carried.
#
# THE FIX IS THE SAME SHAPE THE FIRST TWO EVENTS USED: change the MINIMUM,
# not the flags. `X{5,N}` has the identical bounded-repeat structure and the
# identical reach for every flag above, but its accept bit is FALSE on states
# 0..4, so the accept table cannot fold and the artifact reaches its old size
# again (`a{5,25000}` 1,104,674 B / `(a|b){5,30000}` 1,335,297 B, MEASURED
# with the flags unchanged, `RX_DFA_UNIFORM_FOLDS 0` on both) — the cap still
# refuses, which is the property this row exists to defend. The CAP still
# works; the WITNESSES stopped reaching it, same sentence as before.
# [OPT-5] STEP 2, 2026-09-02 — THE ROWS MOVED AGAIN, and the note two
# paragraphs down PREDICTED this class of event while naming a different
# mechanism for it. What landed as STEP 2 is not the period-k edge that note
# expected; it is the START-PINNED SEARCH ELISION, which deletes the whole
# REVERSE MACHINE from any artifact whose forward start state accepts
# unconditionally. MEASURED at this tree, each of the three witnesses lost
# very close to HALF its bytes — 1,063,395 -> 537,224; 1,103,670 -> 557,311;
# 1,333,410 -> 683,524 — because on these shapes the reverse machine WAS half
# the artifact. The CAP still works; the WITNESSES stopped reaching it, which
# is the same sentence STEP 1 wrote here and is the tripwire working.
#
# ROW 1 IS A NEW NATURAL WITNESS AND IT IS THE OLD ONE MINUS ONE CHARACTER.
# `(?:[a-z][0-9]){1,8000}` is NOT NULLABLE, so its forward start state does
# not accept, so axis J DECLINES it (`RX_DFA_START "reverse-pass"`, VERIFIED)
# and it keeps both machines and still refuses at the DEFAULT — 1,065,432
# bytes, no flag. Its `{0,8000}` twin is the same pattern one character over,
# is nullable, IS pinned, and now compiles at 537,224. **The pair is a
# control in this file's own idiom** (`(a|b){0,30000}` vs `{1,30000}` below
# is the same shape): a compiler that stopped eliding would make the twin
# refuse too, and a compiler that elided a NON-nullable start state would
# make this row compile.
#
# ROWS 2-3 KEEP THE CLASSIC WITNESSES ALIVE UNDER THE NEW DENY FLAG, exactly
# as STEP 1 kept them alive under `-fno-scan-edge`. `--harness=no-start-pinned`
# restores the reverse machine and the byte figures come back to within a
# thousand bytes of their pre-STEP-2 values (the residue is this abi bump's
# own new stamp and initializer lines). Re-MEASURED 2026-09-02, not carried
# forward.
#
# WHAT NO LONGER HAS A NATURAL DEFAULT WITNESS, said out loud rather than
# left for the next reader to discover: for the `(?:[a-z][0-9]){0,n}` family
# specifically, SCALING THE COUNT NO LONGER REACHES THE BYTE CAP AT ALL.
# MEASURED: n=10,000 -> 669,228 (premultiplied side), n=12,000 -> 481,228
# (the table crosses the 65,535-entry bound and the accept table stops being
# class-replicated), n=14,000 -> 561,228, and by n=22,000 the DFA-as-engine
# STATE cap fires first and [SEL-1] retries onto the VM at 20,229 bytes. So
# the byte cap's reachable band for that family now tops out around 670 KB.
# That is why row 1 changes SHAPE rather than COUNT.
# [OPT-5] 2026-08-31, the rows above REWRITTEN the day the scan edge landed:
# the old natural witnesses (a{0,25000}, [a-z]{0,30000}, (a|b){0,30000}) all
# collapsed to ~18-35 KB artifacts — the CAP still works, the WITNESSES
# stopped reaching it. Row 1 is the new NATURAL witness: (?:[a-z][0-9]) is a
# PERIOD-2 chain the period-1 criterion refuses (scanedge.c precondition 1 —
# advance class alternates), so its tables still emit big; when [OPT-5]
# STEP 2's period-k edge lands, THIS row goes red and moves again — that is
# the tripwire working, not breaking. Rows 2-3 keep the ORIGINAL witnesses
# alive under the deny flag (refusals re-MEASURED 2026-08-31 with the new
# byte figures), so the cap's behavior on the classic shapes stays pinned.
#
# [SIZECAP-CPU] (2026-09-18) gave this loop its own, wider CPU budget
# (SIZECAP_CPU 180 s, SIZECAP_SECS 300 s) because row 1's refusal path does two
# minimizations, which cost Moore's O(n^2) twice. [DFA-MIN-FAST] B2 removed
# that cost (the slowest of the loop's four cells measures 0.11 s, 90x under
# K7_CPU), so the special budget was DELETED and the loop uses K7_CPU/K7_SECS
# like every other cell. The deleted comment is kept verbatim in
# tests/resource/NOTES.md as the record of why it existed.

# [OPT-4.2] (2026-08-31, lane o42) ROW 3 GAINED `-fprefilter`, AND WITHOUT IT
# THE ROW GOES VACUOUS RATHER THAN WRONG. `(a|b){0,30000}`'s own EXACT
# language is nullable, so [OPT-4.2]'s decline (src/opt/select_engine.c's
# `prefilter_declined_nullable_default`) now fires on the FIRST compile
# attempt, BEFORE the exact prefilter machine is ever built and therefore
# BEFORE `-fno-scan-edge`/`-fno-prefilter-collapse` have anything to act on
# — MEASURED: without `-fprefilter` this row compiles successfully at 20,628
# bytes, no refusal at all, which is CORRECT per [OPT-4.2] and not a defect,
# but leaves this row asserting nothing about the size cap. `-fprefilter`
# is the one flag [OPT-4.1]/[OPT-4.2] both let override the decline (a
# caller who explicitly demands a prefilter gets the exact one, nullable or
# not), which restores the huge exact build this row exists to refuse:
# MEASURED, with all three flags, exit 1 / "pattern too large: 1333410
# bytes" — matching the pinned `1333406` within the caller-args/pattern-text
# rounding this section's own byte figures already carry elsewhere. The
# raise-cap re-accept check below (line ~259) was re-verified with the same
# three flags plus `--max-emit-bytes=9000000`: exit 0 / 1,341,343 bytes.
for entry in "${size_moved[@]}"; do
    # [OPT-5] 2026-08-31: split from the RIGHT — the PATTERN may contain
    # `:` ((?:...) does), the last two fields never do. A left split read
    # '(?:[a-z][0-9]){0,8000}' as pattern '(?' (measured, fix-wave rerun).
    extra="${entry##*:}"; rest="${entry%:*}"
    was="${rest##*:}"; pat="${rest%:*}"
    out="$WORKDIR/o.c"; rm -f "$out"
    # shellcheck disable=SC2086
    log="$("$ROOT_DIR/scripts/watchdog" -l "sizecap $pat" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -p rx $extra -o "$out" --pattern "$pat" 2>&1)"
    rc=$?
    if [ "$rc" -eq 1 ] && printf '%s' "$log" | grep -q 'bytes of emitted C source'; then
        ok "'$pat' refused by the total emitted-size cap (was $was bytes before [ART-SIZE]): $(printf '%s' "$log" | head -1 | cut -c1-90)"
    elif [ "$rc" -eq 0 ]; then
        bad "'$pat' was ACCEPTED — it emitted $was bytes before [ART-SIZE] and the total cap is meant to refuse it; if that is intended the pin here moves in the same commit"
    else
        bad "'$pat' exited $rc, expected the size-cap refusal: $log"
    fi

    # the override re-accepts it
    rm -f "$out"
    # shellcheck disable=SC2086
    log="$("$ROOT_DIR/scripts/watchdog" -l "sizecap-raise $pat" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -p rx $extra --max-emit-bytes=9000000 -o "$out" --pattern "$pat" 2>&1)"
    rc=$?
    if [ "$rc" -eq 0 ]; then
        ok "'$pat' is re-accepted with --max-emit-bytes raised (the override works end to end)"
    else
        bad "'$pat' still refused with --max-emit-bytes=9000000 (rc $rc): $log"
    fi
done

# [K59RUNG] `a{5,25000} -fno-scan-edge --harness=no-start-pinned`'s OWN NEW DEFAULT,
# PINNED FROM A RUN — the comment above the loop names why this row left
# it. MEASURED: 769,836 bytes (was 1,104,674), rung 2's own diagnostic note
# naming the dropped premultiplied table, and RX_ENGINE_SEL still names an
# ordinary DFA route (the rung is a size-term retry, not an engine change —
# unlike [OPT-4.1]/[OPT-4.2]'s VM-side rungs, there is no distinct
# RX_ENGINE_SEL value for this one to check, exactly [K59-PREMUL]'s own "no
# force flag, no new gate" design). A compiler that stopped taking this rung
# would make this cell refuse again — its own inverse of the loop above.
out="$WORKDIR/o.c"; rm -f "$out"
log="$("$ROOT_DIR/scripts/watchdog" -l "k59premul a{5,25000}" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -p rx -fno-scan-edge --harness=no-start-pinned -o "$out" --pattern 'a{5,25000}' 2>&1)"
rc=$?
if { [ "$rc" -eq 123 ] || [ "$rc" -eq 124 ]; } && load_guard_tripped; then
    # [TT-10] as in size_rung_cell: a watchdog kill under load is no verdict.
    inc "[K59-PREMUL] 'a{5,25000}' -fno-scan-edge --harness=no-start-pinned hit the watchdog (rc $rc) but the box is too contended for that to mean anything (ratio $(load_guard_ratio) > $LOAD_GUARD_RATIO) — solo re-run owed"
elif [ "$rc" -eq 0 ] && printf '%s' "$log" | grep -q 'dropped the premultiplied DFA transition table'; then
    # [EMIT-VERB]/D112, 2026-09-19: RE-PINNED 769835 -> 762105, and the move is
    # the FLIP, not the rung. This number is a raw `wc -c` of the emitted `.c`,
    # so it is COMMENT-INCLUSIVE, while the cap the row is about
    # (PCREC_MAX_EMIT_BYTES, limits.def) is comment-EXCLUDED -- D112 item 3's
    # own guarantee that no comment setting can rescue or refuse a pattern is
    # intact and is what makes this a pin move rather than a finding. Verified
    # directly at this tree: the same compile with `-fcomments` is 769,838 and
    # the cap's own code-byte figure in the note is unchanged. This is
    # battriage_report.md's SECOND READER CLASS -- a pin that cites no abi
    # digit, no comment and no axis, whose VALUE moves anyway -- so the D76/D94
    # grep sweep over the old abi number structurally could not reach it;
    # third recorded instance. Measured with THIS cell's own `-o` basename: the
    # emitted `#include "<basename>.h"` line makes the byte count
    # basename-sensitive, and a re-measurement into a differently-named file
    # reads 762,107 (dd8_report.md 3.1's recorded trap, fourth instance).
    #
    # RE-PINNED AGAIN 762105 -> 762114, 2026-09-19 (lane evtriage3), and it is
    # THE SAME READER CLASS ONE MERGE LATER -- FOURTH recorded instance. The
    # [EMIT-VERB] RIDER (`74c2192c`, emitverb2) put the abi into the ESSENTIAL
    # generated-by line, which every artifact carries whether or not comments
    # are on, and its own sweep measured the delta as "movers by exactly 9
    # bytes each". This cell is one of them and was not re-pinned with the
    # rest, because its text cites a BYTE COUNT and no abi digit, so the
    # D76/D94 grep over the abi number cannot reach it.
    #
    # RE-PINNED AGAIN 762114 -> 762125, 2026-09-21 (lane rel1b, [REL-1.4]),
    # and it is the SAME READER CLASS a third time -- FIFTH recorded
    # instance. D115's version stamp rides the abi 27 -> 28 bump and put
    # `PCREC_VERSION` (" 0.1.0-beta") into the SAME essential generated-by
    # line the abi digit already lives on, which every artifact carries
    # whether or not comments are on -- so this cell moves again for the
    # identical structural reason, one line, no abi-number grep can reach.
    #
    # The arithmetic reconciles exactly, measured on scratch builds of each
    # commit with THIS cell's own `-o` basename:
    #   762104  event 1 (`385f3cab`) under -fno-comments
    #   +1      event 2's own added blank line  -> 762105, the previous pin
    #   +9      the rider's ` (abi 27)` insertion -> 762114, the previous pin
    #   +11     [REL-1.4]'s ` 0.1.0-beta` insertion -> 762125, today
    # Confirmed by diffing the two artifacts, not inferred from the size: the
    # only differing lines are the generated-by header (now "Generated by
    # pcrec 0.1.0-beta (abi 29).").
    #
    # RE-PINNED AGAIN 762125 -> 762312, 2026-09-22 ([OPTLOOP.1] batch 1,
    # D119), and this time the abi grep WOULD have found it (the abi digit
    # moves 28 -> 29 in the same line) -- but the BYTES do not come from that
    # digit, which is a same-length substitution. They come from the batch's
    # own emitted text, and this cell is a reader of it for the SECOND READER
    # CLASS's reason a sixth time. The arithmetic, measured by diffing two
    # artifacts written to the SAME `-o` basename (the house's recorded
    # basename trap, fifth instance at lane evtriage3):
    #   762125  the previous pin
    #   +29     `#define RX_END_WINDOW "none"`   ([OPT-ENDWIN], declines here)
    #   +26     `#define RX_REQ_BYTE "97"`       ([OPT-REQBYTE], the `a`)
    #   +132    the three-line memchr pre-check in `<prefix>_search`
    #   = 762312
    # Those four lines are the ONLY differences besides the abi digit itself
    # and `.abi = 29` -- verified by reading the diff, not by subtracting the
    # sizes. The `-fcomments` figure quoted above moves by the same 187.
    #
    # RE-PINNED AGAIN 762312 -> 762338, 2026-09-22 ([OPTLOOP.2] batch 2,
    # D119), the SECOND READER CLASS's seventh instance and the abi digit's
    # own second: the digit moves 29 -> 30 in this same line and in
    # `.abi = 30`, both same-length substitutions, so the +26 comes from the
    # batch's one new stamp line and nothing else. VERIFIED BY DIFFING the two
    # artifacts written to the SAME `-o` basename (the house's recorded
    # basename trap), which prints exactly four changed lines -- the two abi
    # digits and one INSERTED `#define RX_REQ_RUN "none"`:
    #   762312  the previous pin
    #   +26     `#define RX_REQ_RUN "none"`   ([OPT-REQPOS], declines here:
    #           `a{5,25000}` is a repeat over a ONE-byte body, and nothing is
    #           joined across a repeat's iterations, so its run is one byte and
    #           one byte is [OPT-REQBYTE]'s own L = 1 case)
    #   = 762338
    #
    # RE-PINNED AGAIN 762338 -> 762367, 2026-09-23 ([OPT-PRECHECK-ADMIT],
    # abi 30 -> 31), the SECOND READER CLASS's eighth instance and the abi
    # digit's own third: the digit moves 30 -> 31 in this same line and in
    # `.abi = 31`, both same-length substitutions, so the +29 comes from the
    # change's one new stamp line and nothing else. VERIFIED BY DIFFING the two
    # artifacts written to the SAME `-o` basename (the house's recorded
    # basename trap), which prints exactly three changed lines -- the two abi
    # digits and one INSERTED `#define RX_REQ_WHY "emitted"`:
    #   762338  the previous pin
    #   +29     `#define RX_REQ_WHY "emitted"`   ([OPT-PRECHECK-ADMIT]: this
    #           artifact's pre-check is ADMITTED, so the value is the
    #           four-token set's `emitted` and no emitted `memchr` moved)
    #   = 762367
    #
    # RE-PINNED AGAIN 762367 -> 762401, 2026-09-23 ([VAR] M7, abi 31 -> 32),
    # the SECOND READER CLASS's ninth instance and the abi digit's own fourth:
    # the digit moves 31 -> 32 in this same line and in `.abi = 32`, both
    # same-length substitutions, so the +34 comes from the change's two
    # APPENDED `rx_info` initializer lines and nothing else. VERIFIED BY
    # DIFFING the two artifacts written to the SAME `-o` basename (the house's
    # recorded basename trap), which prints exactly six changed lines -- the
    # two abi digits and two INSERTED initializer lines:
    #   762367  the previous pin
    #   +18     `    .vars = NULL,`
    #   +16     `    .nvars = 0,`
    #   = 762401
    #
    # +34 IS THE WHOLE CHANGE FOR EVERY VAR-FREE ARTIFACT, measured on four
    # witnesses spanning 13 KB to 762 KB at the same `-o` basename: the same
    # six changed lines and the same delta on every one. That is [VAR]'s own
    # MECH-M1 claim, and it is STRONGER than the design's wording ("unchanged
    # except for the abi digit") -- two initializer lines land too, because
    # `rx_info` gains members on every artifact while `PCREC_ERR_UNSET_VAR`'s
    # EMISSION is gated on the var-bearing bit.
    #
    # RE-PINNED AGAIN 762401 -> 762270, 2026-09-25 ([OPT-LITSCAN] S1, abi
    # 35 -> 36): this witness's own G1 conjunct now fires. `a{5,25000}` is a
    # repeat over the ONE-byte body `a`, so the DFA candidate-start scan
    # (unaffected by `-fno-scan-edge --harness=no-start-pinned`, which deny the
    # SCAN-EDGE and START-PINNED axes, not the candidate scan itself) already
    # implies byte 'a' is present at the match start — S1's widened G1 reads
    # that off the selected row's `OfsTest` and elides the redundant
    # `memchr`-guarded require-byte pre-check, flipping `RX_REQ_WHY`
    # "emitted" -> "dominated". VERIFIED BY DIFFING the two artifacts written
    # to the SAME `-o` basename (the house's recorded basename trap), which
    # prints exactly five changed lines -- the two abi digits, the REQ_WHY
    # value, and the three-line pre-check block DELETED (no line inserted):
    #   762401  the previous pin
    #   +2      "emitted" (7 bytes) -> "dominated" (9 bytes) in RX_REQ_WHY
    #   -133    the three deleted lines (`if (subject_length <=
    #           search_from || !memchr(subject + search_from, 97,
    #           subject_length - search_from)) return 0;`)
    #   = 762270
    sz=$(wc -c <"$out" | tr -d ' ')
    #
    # RE-PINNED AGAIN 762270 -> 762381, 2026-09-27 ([FINDINGS] B1, abi 39 ->
    # 40): every artifact gains the `<PREFIX>_FINDINGS` stamp line and its
    # APPENDED `rx_info.findings` initializer line, and this cell is a byte
    # reader of both. VERIFIED BY DIFFING the two artifacts at the SAME `-o`
    # basename: four changed lines -- the two abi digits (same length) and
    #   +55     `#define RX_FINDINGS "byte-rate=default:1822fb973b95a4da"`
    #   +56     `    .findings = "byte-rate=default:1822fb973b95a4da",`
    #   = 762381
    #
    # RE-PINNED AGAIN 762381 -> 762551, 2026-09-30 ([UTF-VALID], abi 49 ->
    # 50, lane uvbuild): every artifact gains the subject validator. VERIFIED
    # BY DIFFING the two artifacts at the SAME `-o` basename: the two abi
    # digits (same length) and three INSERTED pieces in this `.c` (the ABI
    # block's `PCREC_ERR_UTF` line and the entry's declaration land in the
    # split `.h`, which this cell does not count):
    #   +29     `#define RX_UTF_CHECK "inert"`
    #   +21     `#define rx_VALID_LB 0`
    #   +120    the byte backend's five-line `rx_valid_upto` definition
    #   = 762551
    #
    # RE-PINNED AGAIN 762551 -> 762574, 2026-10-03 (r1tri, the round-1 stack
    # lane/r1land: rsform A1 abi 56, [OPT-VEDGE] abi 57, [OPT-LITSCAN] S4
    # C0+C1 abi 58): every artifact gains S4 C1's `<PREFIX>_RUN_WORDS` stamp.
    # VERIFIED BY DIFFING the artifacts of the merge-base af615d01 (abi 55)
    # and r1land d832fc2a at the SAME `-o` basename: three changed lines --
    # the two abi digits (same length) and one INSERTED line:
    #   +23     `#define RX_RUN_WORDS 0`
    #   = 762574
    #
    # RE-MEASURED, UNCHANGED, 2026-10-03 (c3land, [OPT-LITSCAN] S4 C3, abi
    # 58 -> 59): main a588c668 vs lane/c3build at the SAME `-o` basename
    # differ in the two abi digits only (same length); C3 adds no stamp this
    # witness carries. Still 762574.
    #
    # RE-PINNED 762574 -> 762604, 2026-10-05 (lane k82hbuild, [K82] (B), abi
    # 60 -> 61): every artifact gains `<PREFIX>_REQ_HANDOFF` (Frank's Q3
    # ruling: on every artifact, "none" where the handoff does not apply).
    # This witness has no run (REQ_RUN "none", REQ_WHY "dominated"), so it is
    # not a program mover. VERIFIED BY DIFFING against the abi-60 compiler at
    # the SAME `-o` basename: the two abi digits (same length) and one
    # INSERTED line:
    #   +30     `#define RX_REQ_HANDOFF "none"`
    #   = 762604
    #
    # RE-PINNED 762604 -> 762636, 2026-10-05 (lane ssbuild2, [START-SET]
    # stage 2, abi 61 -> 62): every artifact gains `<PREFIX>_VM_START_SCAN`
    # (D148 Q-R6: on every artifact, "none" where the VM hat does not apply).
    # This witness is a DFA artifact, not a mover. VERIFIED BY DIFFING against
    # the abi-61 compiler at the SAME `-o` basename: the two abi digits (same
    # length) and one INSERTED line:
    #   +32     `#define RX_VM_START_SCAN "none"`
    #   = 762636
    #
    # RE-PINNED 762636 -> 762697, 2026-10-06 (lane memfnbump, [MEMFN] R4a′
    # on the merged tree: lane/memfn-r4a2 after its merge of main 57db5152,
    # so ON TOP OF stage 2's line above): every artifact gains the kit's two
    # stamps directly after `RX_RUN_WORDS`. This witness has no program
    # mover. MEASURED (this tree's build, the same `-o` basename `o.c`) and
    # VERIFIED BY DIFFING against main 57db5152's compiler: two INSERTED
    # lines, nothing else:
    #   +30     `#define RX_MEMFN_FORMS "none"`
    #   +31     `#define RX_MEMFN_LIBC "memchr"`
    #   = 762697
    # The abi bump that follows (62 -> 63) changes the digit at the same width.
    #
    # RE-PINNED 762697 -> 762691, 2026-10-06 (lane flagbits, [FLAGBITS] / K92,
    # abi 64 -> 65): `.flags` no longer carries bit 21 under `-fno-scan-edge`
    # (it joined the derived mask), so this witness's `.flags` literal reads
    # `0ULL` where it read `2097152ULL`: seven digits become one, -6 bytes.
    # MEASURED (this tree's build, the same `-o` basename) and the only moving
    # line is `.flags`; the abi digits are the same width.
    #
    # RE-PINNED 762691 -> 762832, 2026-10-09 (lane r4e0b, [MEMFN] R4e'.0b,
    # the routing, abi 69 -> 70): this witness's offset-skip function
    # `rx_ofsskip` keeps its loop under `rx_ofsskip__body` and becomes one
    # call to it. VERIFIED BY DIFFING against the abi-68 compiler (main
    # 131c173a) at the SAME `-o` basename: the abi digits (same width), the
    # helper's renamed head (+6) and the five-line selector inserted after it
    # (+135: 121 + 2 x len("rx_ofsskip") - 6), nothing else: +141.
    #
    # RE-PINNED 762832 -> 762884, 2026-10-09 (lane rq3land, [MEMFN] RQ-3
    # landed on R4e'.0b, abi 70 -> 71): one inserted line, `#define
    # RX_SIMD_GUARDED_BYTES 0x0000000000000000ULL` (+52, fixed width).
    # MEASURED (this tree's build, the same `-o` basename `o.c`) and VERIFIED
    # BY DIFFING against main 82ff9432's compiler: the abi digits (same width)
    # and that one line, nothing else. (On its own branch, built on abi 69,
    # rq3 had pinned 762691 -> 762743, the same +52.)
    #
    # RE-PINNED 762884 -> 762911, 2026-10-13 (lane restri, [COMPOUND] B4,
    # abi 76 -> 77): every artifact gains `#define RX_COMPOUND "none"` (+27).
    # MEASURED (this tree's build, the same `-o` basename `o.c`) and VERIFIED
    # BY DIFFING against main be9b255e5's compiler (pre-B4): the abi digits
    # (same width), that one line, nothing else.
    # RE-PINNED 762911 -> 762954, 2026-10-21 (lane m0tri, [MEASURE-SET] M0,
    # abi 81 -> 82): every artifact gains `#define RX_MEASURES ""` (+22) and
    # the `.measures = "",` initializer line (+21), +43 in all. MEASURED (this
    # tree's build, the same `-o` basename `o.c`) and VERIFIED BY DIFFING
    # against the branch point f2dae53f9's compiler: the abi digits (same
    # width), those two lines, nothing else.
    # RE-PINNED 762954 -> 765616, 2026-10-21 (lane i1build, [FINDALL-NEXT] I1,
    # abi 82 -> 83): the iterator's scaffold (rx_iter and its setters in the
    # shared block, rx_nextfn, rx_info.next, the ITER_RETRY stamp,
    # <prefix>_search's body split into <prefix>__find, the residual twins'
    # forwarders, <prefix>_next) +2,662 raw bytes. The cap reads none of it
    # (the scaffold bracket): the rescue note and the code bytes it reports
    # (15,143) are unchanged. MEASURED (this tree's build, `-o` basename o.c)
    # against the I0 commit's compiler.
    # RE-PINNED 765616 -> 766307, 2026-10-21 (lane i2build, [FINDALL-NEXT] I4,
    # abi 83 -> 84): in this .c, `.next_n =` in rx_info, <prefix>__one with
    # <prefix>_next and <prefix>_next_n over it, and the STEP's past-the-end
    # line, +691 raw bytes (the RX_FOREACH block is in the .h). Scaffold: the
    # rescue note and its code bytes (15,143) are unchanged. MEASURED (this
    # tree's build, `-o` basename o.c) against the I1 compiler (e0139d8c6).
    # RE-PINNED 766307 -> 766980, 2026-10-22 (lane itertri, on lane iteropt2's
    # iterator text, no abi bump): +673 raw bytes, all in the iterator entry
    # (rx__enter hoists its field setup, rx__step/rx__one take s/n/&lo, rx__one_call,
    # rx__one_local, the cursor locals in rx_next_n). MEASURED (this tree's
    # build, `-o` basename o.c) and VERIFIED BY DIFFING against the i2build
    # compiler (bed4bef84): 13 hunks, every one inside rx__enter..rx_next_n.
    # RE-PINNED 766980 -> 766184, 2026-10-23 (lane iterfix2, the r2 review's
    # fixes, abi 84 amended): -796 raw bytes, the iterator's own text (its
    # emitted comments dropped, `__one_local` calls `_next`, `_next_n` its own
    # entry); the byte artifact's `_search` is BASE's text again. MEASURED
    # from this check's own output.
    # RE-PINNED 766184 -> 766218, 2026-11-09 (lane u3mt, joint U2+U3 landing, abi 98):
    # +34 raw bytes, the artifact's new `#define RX_TARGETS "none:generic"` line
    # (the same +34 on every artifact; verified by diff against an abi 97 build).
    # RE-PINNED 766218 -> 767073, 2026-11-09 (lane sar1mt, span arms R1, T2 rows 2-3):
    # +855 raw bytes, the necessary run now holds the repeat's copies (`aaaaa`,
    # span_arms.md §3) and the run pre-check's text grows with it; measured by
    # the restore arm of the test-only lever on the same pattern (-855 against the default).
    # RE-PINNED 767195 -> 768067, 2026-12-10 (lane u3bctri, U3 3d-C, abi 114 -> 115): +872, the one private body
    # and its public forwarders.
    # RE-PINNED 767075 -> 767195, 2026-11-12 (lane minw, [FIND-MINW] abi 100 -> 103): +120, the
    # minimum-width stop's entry check and the skip landing's check (width 5).
    # RE-PINNED 767073 -> 767075, 2026-11-11 (lane pffix2, abi 99 -> 100): +2 raw bytes, the abi number
    # gained a digit in the artifact's two abi texts; nothing else in this artifact moved.
    # RE-PINNED 768067 -> 768103, 2026-12-25 (lane backfloor, r371 F5): +36, the one line
    # `    search_from = handoff_position;` (the reverse walk's floor); the artifact's diff against 49bf07b9f
    # is that line alone.
    # RE-PINNED 768103 -> 768247, 2026-12-27 (lane caprepb): +144, the span store's two spellings (a match's end
    # is stored as unsigned, and the find-all step reads it so); the artifact's diff is those two lines alone.
    if [ "$sz" -eq 768247 ]; then
        ok "'a{5,25000}' -fno-scan-edge --harness=no-start-pinned is rescued by [K59-PREMUL]'s drop ladder at 768247 bytes (768103 before the span store; 768067 before the reverse floor's line; 767195 before U3 3d-C's private body + forwarders, abi 114 -> 115; 767075 before [FIND-MINW]'s width stop; 767073 before the abi 99 -> 100 digit; 766218 before span arms R1; 766184 before the joint U2+U3 landing's RX_TARGETS line; 766980 before the iterfix2 review fixes; 766307 before [FINDALL-NEXT] iteropt2's cursor entry; 765616 before [FINDALL-NEXT] I4's next_n; 762954 before [FINDALL-NEXT] I1's iterator scaffold; 762911 before [MEASURE-SET] M0's RX_MEASURES stamp and rx_info.measures; 762884 before [COMPOUND] B4's RX_COMPOUND stamp; 762832 before [MEMFN] RQ-3's SIMD_GUARDED_BYTES stamp; 762691 before [MEMFN] R4e'.0b's routing; was 1104674 before the rung existed; 769835 before emitted comments went off by default; 762105 before the abi joined the generated-by line; 762114 before the version joined it; 762125 before [OPTLOOP.1] batch 1's two stamps and its memchr pre-check; 762312 before [OPTLOOP.2] batch 2's REQ_RUN stamp; 762338 before [OPT-PRECHECK-ADMIT]'s REQ_WHY stamp; 762367 before [VAR]'s two rx_info members; 762401 before [OPT-LITSCAN] S1's G1 conjunct elided this witness's own require-byte pre-check; 762270 before [FINDINGS] B1's stamp and rx_info mirror; 762381 before [UTF-VALID]'s subject validator; 762551 before [OPT-LITSCAN] S4 C1's RUN_WORDS stamp; 762574 before [K82] (B)'s REQ_HANDOFF stamp; 762604 before [START-SET] stage 2's VM_START_SCAN stamp; 762636 before [MEMFN] R4a′'s two kit stamps) — the cap still works, this witness no longer reaches it"
    else
        bad "'a{5,25000}' -fno-scan-edge --harness=no-start-pinned rescued at $sz bytes, pinned 768247 — the rung's own byte count moved; re-measure and re-pin in the same commit if intended"
    fi
else
    bad "'a{5,25000}' -fno-scan-edge --harness=no-start-pinned expected the [K59-PREMUL] rescue (rc 0, dropped-premultiplied-table note); got rc=$rc: $log"
fi

# [OPT-4] THE THIRD SHAPE'S NEW DEFAULT, PINNED FROM A RUN. Without this the
# only record that `(a|b){0,30000}` stopped being oversize would be the
# `-fno-prefilter-collapse` in its row above, which reads like a detail. It is
# the largest single artifact this row shrinks outside the corpus, and if it
# ever grows back past the cap the loop above would still pass (its own row
# denies the axis) while a user's default build started refusing again.
# ONE LINE, like every other watchdog invocation in this file: [K37]'s check
# is line-based (it looks for the bound on the SAME line as the compiler call),
# so a continuation line carrying `"$PCREC"` alone reads as unbounded. Split
# across lines this cell failed make test-codegen while being perfectly bounded.
#
# [OPT-4.1] THE ROW BECAME A PAIR, AND THE PAIR IS THE POINT. `(a|b){0,30000}`
# is NULLABLE — its collapsed language `(a|b)*` matches the empty string at
# every position, so the collapsed prefilter could never dismiss one — and
# [OPT-4.1] declines it, shipping an artifact with NO prefilter, which is
# SMALLER still and therefore rescues the compile just as the collapse did.
# `(a|b){1,30000}` is the same pattern one character over, is NOT nullable, and
# must still take the size rung and its stamp.
#
# EACH IS THE OTHER'S CONTROL, and neither direction is safe alone. Without the
# non-nullable twin, a compiler that had stopped taking the size rung at all
# would leave the nullable row green (no prefilter is exactly what it asserts)
# while every oversize collapsible pattern started refusing. Without the
# nullable row, a compiler that had stopped declining would leave the twin
# green while shipping the scan pcrec-bench measured at 1.2-9.9x slower than
# none. The `size cap retry` bucket ALSO has no other witness in this tree —
# the corpus reaches neither rung — so the twin is what keeps that stamp value
# reachable at all (K35).
size_rung_cell() {  # size_rung_cell PATTERN want_prefilter(none|hybrid) LABEL [EXTRA-FLAGS]
    local pat="$1" want="$2" label="$3" extra="${4-}"
    rm -f "$WORKDIR/o.c"
    local dflog rc
    # shellcheck disable=SC2086
    dflog="$("$ROOT_DIR/scripts/watchdog" -l "sizecap-default $label" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -p rx $extra -o "$WORKDIR/o.c" --pattern "$pat" 2>&1)"
    rc=$?
    # [TT-10] a 123/124 watchdog kill on a contended box is a load artifact,
    # not a verdict (s1tri, 2026-09-29: this cell FAILed at load ratio 3.13
    # inside the full-suite -j12 run, green solo) -- same rule as section 1.
    if { [ "$rc" -eq 123 ] || [ "$rc" -eq 124 ]; } && load_guard_tripped; then
        inc "[OPT-4] '$pat' hit the watchdog (rc $rc) but the box is too contended for that to mean anything (ratio $(load_guard_ratio) > $LOAD_GUARD_RATIO) — solo re-run owed"
        return
    fi
    if [ "$rc" -ne 0 ]; then
        bad "[OPT-4] '$pat' no longer compiles at the DEFAULT — the size rung has stopped rescuing this shape, or a cap moved: $(printf '%s' "$dflog" | head -1)"
        return
    fi
    local sz pf szwhy sel
    sz=$(wc -c < "$WORKDIR/o.c")
    pf=$(grep -oE '^#define RX_VM_PREFILTER .*' "$WORKDIR/o.c" | head -1 | sed 's/.*PREFILTER //;s/"//g')
    szwhy=$(grep -oE '^#define RX_VM_PREFILTER_LANG_WHY .*' "$WORKDIR/o.c" | sed 's/.*WHY //;s/"//g')
    sel=$(grep -oE '^#define RX_ENGINE_SEL .*' "$WORKDIR/o.c" | sed 's/.*SEL //;s/"//g')
    if [ "$sz" -ge 200000 ]; then
        bad "[OPT-4] '$pat' compiled at the default but emitted $sz bytes, expected well under 200,000 — the size rung is not reaching this shape"
        return
    fi
    if [ "$want" = hybrid ]; then
        # [LIM-1] (D90, 2026-08-30): the expectation moved from reading the
        # _LANG_WHY prefix to reading RX_ENGINE_SEL directly — before this
        # fold-in a successful size-rung rescue stamped ENGINE_SEL "selected",
        # indistinguishable from an ordinary compile that never touched a
        # cap; it now stamps "size-cap-retry", ITS OWN closed-value-set
        # member (match_api.md §6.3), which is what this cell is this
        # constant's ONLY witness in the tree for (see this file's own
        # [LIM-1] note below). LANG_WHY is still read and still reported for
        # its own information (which cap, and the byte comparison), but the
        # PASS/FAIL verdict no longer depends on parsing its prefix.
        if [ "$pf" = hybrid ] && [ "$sel" = size-cap-retry ]; then
            ok "[OPT-4] '$pat' compiles at the DEFAULT in $sz bytes via the SIZE RUNG (RX_ENGINE_SEL '$sel', LANG_WHY '$szwhy') — the cap refused the exact artifact and ruling B's retry shipped a smaller one"
        elif [ "$pf" != hybrid ]; then
            bad "[OPT-4] '$pat' compiled small at the default with RX_VM_PREFILTER '$pf' — its collapsed language is NOT nullable, so the rung must KEEP the prefilter; the [OPT-4.1] decline is over-firing"
        else
            bad "[OPT-4] '$pat' compiled small at the default with RX_VM_PREFILTER hybrid but RX_ENGINE_SEL '$sel' (LANG_WHY '$szwhy'), expected 'size-cap-retry' — something OTHER than the size rung made it small, which under ruling B means a knee has come back, or [LIM-1]'s fold-in regressed"
        fi
    else
        # [OPT-4.2] (2026-08-31, lane o42) THE EXPECTED VALUE MOVED FROM
        # 'declined-nullable' TO 'declined-nullable-default', AND THIS IS NOT
        # A RELABELING -- IT IS A REACHABILITY FACT. [OPT-4.2] generalizes
        # the nullability decline to fire at the FIT SITE, on the FIRST
        # compile attempt, for ANY VM-chosen pattern whose EXACT language is
        # nullable -- which this witness always is, since `(a|b)` is a
        # capturing group and captures force `fit.chosen == ENGM_VM` from
        # attempt 1 (src/opt/select_engine.c's forces_captures rule). So
        # `-fno-scan-edge` alone can no longer force this witness through
        # the SIZE rung AT ALL: the decline fires before the exact machine
        # is even attempted, before scan-edge or the size cap ever matter,
        # so `collapse_reason` never leaves `CR_NONE` and the rung-scoped
        # `ESEL_DECLINED_NULLABLE` is unreachable BY THIS WITNESS regardless
        # of flags short of `-fprefilter` (which overrides the decline
        # entirely rather than reaching it — see the size_moved row below
        # and its own [OPT-4.2] note). MEASURED directly (lane o42,
        # 2026-08-31): under `-fno-scan-edge` alone this pattern now emits
        # 20,628 bytes with RX_VM_PREFILTER "none" / RX_ENGINE_SEL
        # "declined-nullable-default" — the SAME rungless value the
        # tripwire-turned-fixed cell below asserts at the plain DEFAULT,
        # confirming the decline does not depend on scan-edge either.
        #
        # WHETHER `ESEL_DECLINED_NULLABLE` STAYS REACHABLE AT ALL, RESOLVED BY
        # CODE TRACE AND MEASUREMENT (lane o42, 2026-09-01), not left open.
        # `prefilter_declined_nullable_default`'s OWN guard requires
        # `collapse_reason == CR_NONE`, which is true ONLY on a compile's
        # FIRST attempt — so it can NEVER fire during a RETRY, and the
        # rung-scoped `prefilter_declined_nullable` (which requires the
        # opposite, `collapse_reason != CR_NONE`) is therefore never
        # shadowed by it. The SIZE-cap rung specifically IS foreclosed for
        # any nullable pattern, but for a DIFFERENT, MEASURED reason: the
        # collapse-and-retry rescue is a VM-HYBRID-PREFILTER mechanism (there
        # is no "prefilter" to collapse on a plain DFA artifact), and a
        # nullable pattern that is VM-chosen on attempt 1 is exactly the
        # population this row's own decline preempts before any build is
        # attempted (MEASURED: `--no-captures [a-z]{0,30000} -fno-scan-edge`
        # — DFA-chosen throughout — hits the SIZE cap and REFUSES outright,
        # no retry at all; a DFA-chosen oversized artifact has never had a
        # rescue rung to offer). But the [SEL-1] STATE-cap rung's own path
        # stays open in principle: a pattern that is DFA-CHOSEN on attempt 1
        # (no VM-forcing construct) whose DFA-as-ENGINE build overflows
        # `PCREC_MAX_DFA_STATES_TABLE` retries with `dfa_disabled=true` AND
        # `collapse_reason=CR_SEL1` set TOGETHER on the SAME retry pass, so
        # `prefilter_declined_nullable_default`'s CR_NONE guard is false
        # there and cannot block the rung-scoped decline from firing on a
        # nullable, collapsible-repeat pattern. No CORPUS WITNESS for that
        # specific combination exists today — two attempts to build one from
        # `tests/prefilter`'s own SEL-1 witness (`\b(?:ERROR|...)`) wrapped
        # nullable either stayed under the DFA state cap or moved to the
        # SIZE cap instead of the STATE cap, changing which cap fires first
        # — so this is a WITNESS GAP, not a dead value: the mechanism is
        # provably still live, only unexercised by anything in this corpus.
        # Left for the manager to decide whether a dedicated witness is
        # worth constructing, rather than invented under this lane's own
        # time pressure.
        if [ "$pf" = none ] && [ -z "$szwhy" ] && [ "$sel" = declined-nullable-default ]; then
            ok "[OPT-4.2] '$pat' compiles at the DEFAULT in $sz bytes with RX_VM_PREFILTER \"none\" / RX_ENGINE_SEL \"declined-nullable-default\" — the pattern's own EXACT language is nullable, the decline fires before any rung is ever offered, and dropping the prefilter still gets the artifact under the cap"
        elif [ "$pf" = hybrid ]; then
            bad "[OPT-4.2] '$pat' kept a prefilter (RX_VM_PREFILTER 'hybrid', LANG_WHY '$szwhy') — its own language matches the empty string, so this artifact pays a scan that can never dismiss a position (pcrec-bench O-10: 1.2-9.9x)"
        elif [ "$sel" != declined-nullable-default ]; then
            bad "[OPT-4.2] '$pat' has RX_VM_PREFILTER '$pf' but RX_ENGINE_SEL '$sel', expected 'declined-nullable-default' (the rungless decline fires on attempt 1 for this witness; see this function's own [OPT-4.2] comment for why 'declined-nullable' is no longer reachable here)"
        else
            bad "[OPT-4.2] '$pat' has RX_VM_PREFILTER '$pf' and LANG_WHY '$szwhy' — no prefilter, yet a language macro beside it; the two lines disagree about one artifact"
        fi
    fi
}
# [OPT-5] 2026-08-31: `-fno-scan-edge` on both rows — at the default the scan
# edge collapses the (a|b) class chain inside the hybrid's DFA, the exact
# artifact never trips the cap, and neither rung runs (the patterns compile
# small via a route these cells were never about). The deny flag reproduces
# the SIZE-rung path deterministically for the NON-nullable row
# (MEASURED: size-cap-retry, as it expects). [OPT-4.2] (2026-08-31) NARROWED
# THIS CLAIM FOR THE NULLABLE ROW: the deny flag no longer reproduces a rung
# at all for it — see size_rung_cell's own [OPT-4.2] comment above.
size_rung_cell '(a|b){0,30000}' none   'alternation nullable'     '-fno-scan-edge'
# [START-LANDING] (lane slbuild, 2026-10-10): the twin takes the `landing`
# start by default, which drops the reverse machine, so its exact hybrid
# (672,758 B) FITS and no rung fires (a FIT mover, start_landing.md §7). The
# cell measures the size rung, so it denies the landing row and compiles the
# reverse-pass artifact it was written against.
size_rung_cell '(a|b){1,30000}' hybrid 'alternation non-nullable' '-fno-scan-edge --harness=no-start-landing'

# [OPT-4.2] LANDED, 2026-08-31 (lane o42) — this cell used to be a TRIPWIRE
# pinning a KNOWN gap (see the pcrec_reflog for the retired comment): at the
# DEFAULT, '(a|b){0,30000}' compiles (it was size-refused before [OPT-5]) as
# a VM hybrid whose EXACT prefilter language is NULLABLE, and until [OPT-4.2]
# the [OPT-4.1] gate covered only the COLLAPSE rungs
# (`collapse_reason != CR_NONE`), so the ordinary hybrid still built and
# shipped that useless filter (bench O-10: 1.2-9.9x loss on exactly this
# shape). The general decline now covers this path too
# (`src/opt/select_engine.c`'s `prefilter_declined_nullable_default`), so
# the artifact now ships with NO prefilter and stamps
# `RX_ENGINE_SEL "declined-nullable-default"` — the SIZE rung's own nullable
# twin ([LIM-1]) reads the rung-scoped `"declined-nullable"` instead, and the
# two are kept as two values for the reason `docs/spec/match_api.md` §6.3
# gives: a rung OFFERED and REFUSED a rescue is a different population from
# an ordinary compile that never had a rung to begin with.
rm -f "$WORKDIR/o.c"
o42log="$("$ROOT_DIR/scripts/watchdog" -l "opt42-tripwire" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -p rx -o "$WORKDIR/o.c" --pattern '(a|b){0,30000}' 2>&1)"
if [ $? -eq 0 ]; then
    o42pf=$(grep -oE '^#define RX_VM_PREFILTER .*' "$WORKDIR/o.c" | head -1 | sed 's/.*PREFILTER //;s/"//g')
    o42sel=$(grep -oE '^#define RX_ENGINE_SEL .*' "$WORKDIR/o.c" | head -1 | sed 's/.*SEL //;s/"//g')
    o42why=$(grep -oE '^#define RX_VM_PREFILTER_LANG_WHY .*' "$WORKDIR/o.c" | sed 's/.*WHY //;s/"//g')
    if [ "$o42pf" = none ] && [ "$o42sel" = declined-nullable-default ] && [ -z "$o42why" ]; then
        ok "[OPT-4.2] '(a|b){0,30000}' at the DEFAULT ships with NO prefilter (RX_ENGINE_SEL declined-nullable-default) — the ordinary hybrid's own nullable EXACT language is declined off the rung"
    elif [ "$o42pf" = hybrid ] && [ "$o42why" = exact ]; then
        bad "[OPT-4.2] '(a|b){0,30000}' at the DEFAULT REGRESSED to hybrid/exact with a nullable prefilter language — the [OPT-4.2] decline stopped firing"
    else
        bad "[OPT-4.2] '(a|b){0,30000}' at the DEFAULT stamps PREFILTER '$o42pf' / RX_ENGINE_SEL '$o42sel' / LANG_WHY '$o42why' — neither the fixed behavior nor the pre-fix gap; investigate"
    fi
else
    bad "[OPT-4.2] '(a|b){0,30000}' no longer compiles at the DEFAULT: $(printf '%s' "$o42log" | head -1)"
fi

# [OPT-4.1] `-fprefilter` OVERRIDES THE DECLINE, AND THIS IS THE ONLY PLACE IN
# THE TREE WHERE THAT IS REACHABLE. On the [SEL-1] rung `-fprefilter` makes
# T1's [SEL-1] rows' `fit_sel1_eligible` false (src/core/compile.c), so that rung is never OFFERED and
# the decline is never reached (tests/codegen/run_prefilter_collapse.sh §6b(3)
# says so at its own site). On the SIZE rung it IS reached — and without the
# override this pattern would REFUSE, because declining the collapse keeps the
# exact prefilter that the cap already refused and `size_eligible`'s
# `collapse_reason != CR_SIZECAP` makes a third attempt unreachable.
#
# SO THIS CELL IS `docs/spec/limits.md` §3.3's "no pattern that compiles today
# stops compiling" MADE FALSIFIABLE. It was a review finding rather than a red
# run — nothing covered `-fprefilter` on an oversize nullable pattern — which
# is exactly why it gets a cell now.
#
# MEASURED 2026-08-30: the same pattern is 32,076 B / `PREFILTER "none"` at the
# default and 43,773 B / `"hybrid"` / `count-collapsed` / `size cap retry,
# exact 1333437 > 1000000` under `-fprefilter`. The default being SMALLER is
# the same fact limits.md leans on, on ONE pattern rather than across two.
rm -f "$WORKDIR/o.c"
# [OPT-5] 2026-08-31: `-fno-scan-edge` added here too — same reason as the
# cells above; MEASURED: FNSE -fprefilter stamps hybrid / "size cap retry,
# exact 1333406 > 1000000".
#
# [OPT-5] STEP 2, 2026-09-02: `--harness=no-start-pinned` JOINS IT, and without it
# this cell goes VACUOUS rather than wrong. The START-PINNED SEARCH ELISION
# halves the EXACT prefilter's own artifact (the hybrid's inlined scan is
# this emitter's search body, and this pattern is nullable, so it is pinned),
# so the exact build stops tripping the total byte cap, the SIZE RUNG never
# runs, and `-fprefilter` simply ships the exact prefilter stamping
# `LANG_WHY "exact"`. That is CORRECT behaviour and not a defect — the
# pattern compiles, which is what limits.md §3.3 promises — but it leaves
# this cell asserting nothing about the rung it exists for. MEASURED with the
# flag: hybrid / "size cap retry, exact 1333236 > 1000000", 32,325 bytes,
# which is the same shape the 2026-08-31 figure records one abi apart.
#
# [CC-DIFF] STEP 1(b), 2026-09-03 — A FOURTH TIME, AND NO DENY FLAG EXISTS
# FOR THIS ONE. The uniform-table fold shrank the SAME artifact again
# (913,278 B, was 1,333,236 before the fold — the accept tables the
# pattern's own nullability guarantees are uniform, per `[CC-DIFF]`'s own
# design), and this time the established fix (add the new optimization's
# `-fno-` flag alongside the two already here) is not available:
# `docs/spec/tuning.md`'s own `RX_DFA_UNIFORM_FOLDS` entry states the fold
# is "not a generation-time CHOICE ... no `-fno-` flag denies it" — it is
# what the machine turned out to contain, discovered after the emitter
# already held the table. Scaling the pattern's count up to re-cross
# `PCREC_MAX_EMIT_BYTES` (1,000,000) instead hits an ORTHOGONAL cap first:
# the automaton needed for this shape already exceeds
# PCREC_MAX_DFA_STATES_TABLE at exactly the count where the fold's ~412 KB
# saving would otherwise be recovered (measured: n=30000 compiles at
# 913,278 B / fold; n=32000 refuses outright, "too complex for the DFA
# engine (>32000 states)" — no room between the two). Widening the
# alternation's own alphabet (more classes per state, same state count)
# was measured too, and barely moves the total: this shape's per-state
# cost does not scale with branch count, only with `{0,N}`'s N.
#
# So this cell now uses `run_size_term.sh` §5's OWN established technique
# for exactly this situation ("cap-rescue has a natural population of
# ZERO ... the check builds a REFERENCE COMPILER with the limits lowered
# at pcrec's own compile time") rather than inventing a new one: a LOCAL
# reference `pcrec` built with `PCREC_MAX_EMIT_BYTES` lowered at COMPILE
# TIME (raise-only via the CLI flag per limits.def; `-D` is the only way
# to lower it), so the ladder actually RUNS and is actually OVERRULED,
# `run_size_term.sh`'s own phrase for the shape this cell needs.
#
# [NLTRIAGE] 2026-09-20 — THE WITNESS IS CHEAP NOW, AND THAT IS THE FIX
# FOR A BUDGET MISS THAT WAS NEVER ABOUT THE COMPILER. The Linux battery
# at 05499cba killed this cell on `K7_CPU` (45s of CPU) and the check
# reported it as limits.md §3.3 going false. It was not: the same compile
# measured 11.29s of CPU on the Mac dev box across three trees spanning
# the whole suspect merge (25b1984f / 55321f28 / 05499cba — 11.28-11.32s,
# spread under 0.4%, byte-identical 18,160-byte artifacts), so nothing in
# that merge moved this cost and the margin was simply 3.99x on the box
# that set the budget and thinner than that on ubuntubudu — inside the
# ">2x CPU inflation under a real -j12 mix" K7_CPU's own calibration
# comment above already prices in. btriage2 hit the same wall one section
# up and paid for it with a wider budget (`SIZECAP_CPU`).
#
# THIS CELL DOES NOT NEED TO PAY. The reference cap is an artificial
# number this check chooses for itself, so the witness can be scaled DOWN
# to meet it instead of the budget scaled up to meet the witness. The cost
# is `{0,N}`'s DFA minimization (K25), not anything this cell asserts.
# MEASURED at the reference build, all figures from this box:
#
#   N       cap      exact prefilter     margin    rescue artifact   CPU
#   30000   500000   913,599 B           1.83x     18,160 B          11.29s
#   12000   100000   373,590 B           3.74x     18,151 B           1.83s
#
# so the pair (N=12000, cap=100000) is STRICTLY BETTER on every margin
# this cell depends on: the exact artifact clears the cap by 3.74x rather
# than 1.83x (the margin whose erosion made this cell vacuous FOUR times
# above), the declined-nullable default is 12,114 B and the collapsed
# rescue 18,151 B, both 5-8x UNDER the cap (so the decline is still
# unaffected by the lowering and this is still testing an OVERRIDE, not a
# compiler that always takes the size rung), and the CPU margin against
# K7_CPU went from 3.99x to 24.6x at the 45 s budget — wide enough that no
# box's contention reached it. [DFA-MIN-FAST] B2 (n log n minimization) then
# took this cell to 0.02 s of CPU (docs/design/dfa_engine/min_fast/retime_r1.tsv, REFCAP
# row), 500x under the lowered 10 s K7_CPU. VERIFIED at N=12000/cap=100000: default axis (no
# -fprefilter) stamps RX_ENGINE_SEL "declined-nullable-default" /
# RX_VM_PREFILTER "none" at 12,114 B; under -fprefilter it stamps
# "size cap retry, exact 373590 > 100000" at 18,151 B. The rescue artifact
# is the SAME artifact the 30000 witness produced — diffed, and the only
# lines that move are the pattern text, the `-o` basename, the cap value
# and the count digits.
#
# The pattern is still `(a|b){0,N}`, still nullable, still the shape
# [OPT-4.2]'s cell above uses; only N differs, and that cell keeps its own
# 30000 at the REAL cap. Nothing here depends on the state-cap headroom
# the count-scaling attempt above ran out of — N=12000 is further from it.
#
# AND THE rc ARM IS NOW A `case`, WHICH IS THE SECOND HALF OF THE SAME
# FINDING. The old `if [ $? -eq 0 ] ... else` folded every non-zero
# outcome into one message claiming limits.md §3.3 had gone false, so a
# watchdog CPU kill — this check's OWN budget expiring — was reported as a
# compiler regression. Section 1's `compile_case` has distinguished 122 /
# 123 / 124 since [TT-10] and reclassifies the two that CPU-time inflation
# can produce through `load_guard_tripped`; this cell now does the same.
# Only rc 1, a real refusal, still carries the §3.3 sentence.
FPPAT='(a|b){0,12000}'
REFCAP="$WORKDIR/pcrec_lowcap"
REFCAP_CAP=100000
REFCAP_SRCS="$(pcrec_lib_srcs "$ROOT_DIR")"
# shellcheck disable=SC2086
if [ -z "$REFCAP_SRCS" ]; then
    bad "[OPT-4.1] found no compiler sources under $ROOT_DIR/src for the lowered-cap reference build"
elif ! $CC -O1 -std=gnu11 -I"$ROOT_DIR/lib" -I"$ROOT_DIR/src" \
        -DPCREC_MAX_EMIT_BYTES=$REFCAP_CAP -DPCREC_HARNESS \
        -o "$REFCAP" "$ROOT_DIR/cli/main.c" $REFCAP_SRCS 2>"$WORKDIR/refcap.err"; then
    bad "[OPT-4.1] could not build the lowered-cap (PCREC_MAX_EMIT_BYTES=$REFCAP_CAP) reference compiler: $(head -3 "$WORKDIR/refcap.err")"
else
fplog="$("$ROOT_DIR/scripts/watchdog" -l "sizecap-fprefilter alternation" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$REFCAP" -p rx -fno-scan-edge --harness=no-start-pinned -fprefilter -o "$WORKDIR/o.c" --pattern "$FPPAT" 2>&1)"
fprc=$?
case $fprc in
    0)
        fpsz=$(wc -c < "$WORKDIR/o.c")
        fppf=$(grep -oE '^#define RX_VM_PREFILTER .*' "$WORKDIR/o.c" | head -1 | sed 's/.*PREFILTER //;s/"//g')
        fpwhy=$(grep -oE '^#define RX_VM_PREFILTER_LANG_WHY .*' "$WORKDIR/o.c" | sed 's/.*WHY //;s/"//g')
        if [ "$fppf" = hybrid ] && [ "${fpwhy#size cap retry}" != "$fpwhy" ]; then
            ok "[OPT-4.1] '$FPPAT' under -fprefilter KEEPS the collapsed prefilter ($fpsz bytes, '$fpwhy') — the do-or-die request overrides the nullability decline, and the pattern still compiles"
        elif [ "$fppf" = none ]; then
            bad "[OPT-4.1] '$FPPAT' under -fprefilter stamps RX_VM_PREFILTER \"none\" — an explicit do-or-die request was silently answered with its opposite"
        else
            bad "[OPT-4.1] '$FPPAT' under -fprefilter stamps PREFILTER '$fppf' / LANG_WHY '$fpwhy', expected the size rung's collapsed prefilter"
        fi ;;
    1)
        bad "[OPT-4.1] '$FPPAT' under -fprefilter no longer COMPILES — this is limits.md §3.3's 'no pattern that compiles today stops compiling' going false: declining the collapse keeps the exact prefilter the cap refused, and the size rung has no third attempt: $(printf '%s' "$fplog" | head -1)" ;;
    122)
        bad "[OPT-4.1] '$FPPAT' under -fprefilter EXCEEDED $K7_MEM of tree RSS — a resource failure in the reference build, not a §3.3 event: $(printf '%s' "$fplog" | head -1)" ;;
    123)
        if load_guard_tripped; then
            inc "[OPT-4.1] '$FPPAT' under -fprefilter EXCEEDED ${K7_CPU}s of CPU, but the box is too contended for that to mean anything (ratio $(load_guard_ratio) > $LOAD_GUARD_RATIO) — solo re-run owed"
        else
            bad "[OPT-4.1] '$FPPAT' under -fprefilter EXCEEDED ${K7_CPU}s of CPU on a quiet box — THIS CELL'S OWN BUDGET, not a compile failure and not a §3.3 event. The witness is calibrated at ~1.8s of CPU on the dev box (see the measurement above); a 24x overrun is a real compile-cost regression or a budget that no longer fits this box: $(printf '%s' "$fplog" | head -1)"
        fi ;;
    124)
        if load_guard_tripped; then
            inc "[OPT-4.1] '$FPPAT' under -fprefilter EXCEEDED ${K7_SECS}s of wall time, but the box is too contended for that to mean anything (ratio $(load_guard_ratio) > $LOAD_GUARD_RATIO) — solo re-run owed"
        else
            bad "[OPT-4.1] '$FPPAT' under -fprefilter EXCEEDED ${K7_SECS}s of wall time (stuck, not working): $(printf '%s' "$fplog" | head -1)"
        fi ;;
    *)
        bad "[OPT-4.1] '$FPPAT' under -fprefilter exited $fprc, which is neither a compile nor a refusal: $(printf '%s' "$fplog" | head -1)" ;;
esac
fi
fi   # group k7

echo

# ---------------------------------------------------------------------------
# Section 1c — K67: compile TIME on the two witnesses of [OPT-CLOSURE-CTX]
# and [OPT-RETRY-REUSE] (lane k67, 2026-09-29; docs/dev/lanes/k67_report.md).
#
#   '\p{L}+'       -e utf8   K67 itself. 78.4 s of CPU before (a loop context
#                  split every closure's memo onto a clustered hash, and the
#                  size-cap drop ladder rebuilt both machines three times);
#                  0.37 s after, on the Mac dev box. It must still take the
#                  drop ladder (`_ENGINE_SEL "size-cap-retry"`), or it has
#                  stopped measuring [OPT-RETRY-REUSE] at all ([MECH-REACH]).
#   '(?:\p{L}?)+'  -e utf8   a NULLABLE loop body, so the context is genuinely
#                  needed and every visit takes the hash memo: 26.6 s before
#                  the memo's hash was fixed, 0.49 s after.
#
# K67_CPU (default 20 s) is ~40x the Mac figure and still under a third of the
# smaller defect, so the failing direction is a CPU kill on either box
# (measured: the pre-fix binary is killed on both). The 123/124 arms route
# through the load guard exactly as Section 1's do.
# ---------------------------------------------------------------------------
K67_CPU="${K67_CPU:-20}"
if group k67 "[K67] COMPILE-TIME WITNESSES (CPU budget ${K67_CPU}s per compile)"; then
k67_case() {   # $1 pattern, $2 required ENGINE_SEL value or empty, $3 extra flags
    local pat="$1" want="$2" extra="${3-}" out="$WORKDIR/k67.c" log rc
    rm -f "$out"
    # shellcheck disable=SC2086
    log="$("$ROOT_DIR/scripts/watchdog" -l "k67 $pat" -s "$K7_SECS" -c "$K67_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -p rx --features all -e utf8 $extra -o "$out" --pattern "$pat" 2>&1)"   # [K37]: the wrapper IS the bound, on ONE line with the binary
    rc=$?
    case $rc in
        0) if [ -n "$want" ] && ! grep -q "_ENGINE_SEL \"$want\"" "$out"; then
               bad "[K67] '$pat' compiled but no longer stamps _ENGINE_SEL \"$want\" — the witness stopped reaching the ladder it times"
           else
               ok "[K67] '$pat' -e utf8 compiles within ${K67_CPU}s of CPU${want:+ (via $want)}"
           fi ;;
        123) if load_guard_tripped; then
                 inc "[K67] '$pat' EXCEEDED ${K67_CPU}s of CPU, but the box is too contended for that to mean anything (ratio $(load_guard_ratio) > $LOAD_GUARD_RATIO) — solo re-run owed"
             else
                 bad "[K67] '$pat' EXCEEDED ${K67_CPU}s of CPU — the closure memo or the machine memo has regressed (K67)"
             fi ;;
        124) if load_guard_tripped; then
                 inc "[K67] '$pat' EXCEEDED ${K7_SECS}s of wall time, but the box is too contended for that to mean anything (ratio $(load_guard_ratio) > $LOAD_GUARD_RATIO) — solo re-run owed"
             else
                 bad "[K67] '$pat' EXCEEDED ${K7_SECS}s of wall time (stuck, not working)"
             fi ;;
        *)   bad "[K67] '$pat' exited $rc, which is not a compile: $(printf '%s' "$log" | head -1)" ;;
    esac
}
# [START-LANDING]: `\p{L}+` takes the `landing` start by default and, with
# no reverse machine, fits WITH its anchored machine (894,606 B), so the
# ladder never runs. The witness times the ladder, so it denies the row.
k67_case '\p{L}+' size-cap-retry --harness=no-start-landing
k67_case '(?:\p{L}?)+' ''
fi   # group k67

echo

# ---------------------------------------------------------------------------
# Section 1d — [DFA-MIN-FAST] B2: DFA MINIMIZATION IS NOT QUADRATIC
# (docs/design/dfa_engine/min_fast.md §"Witnesses"; closes K25).
#
# Moore's partition refinement needed O(n) rounds on an n-state chain that is
# already minimal; the shared primitive (src/ir/partition.c, [VL08]/[Val12])
# is O(n·ncls + m log m). Two chain witnesses at 30000, near the DFA state cap,
# under `--engine=dfa` so they cannot drift to the VM (auto abandons the DFA
# past --max-auto-dfa-elems). MEASURED, user+sys CPU, dev box 7700X, medians
# of 3 (docs/dev/lanes/minbuild_evidence/wit_b2.tsv, its header has the
# command):
#
#   witness              Moore    after    larger-half plant (S3664)
#   [a-z]{0,30000}       20.26 s  0.06 s   17.53 s
#   (?:a|b){1,31000}     14.34 s  0.04 s   17.80 s
#
# THE BOUND IS 1 s OF CPU, the owner's "at least under a second" (Frank
# 2026-11-13): 16x over the fixed code on a quiet box (re-measured at load
# 8-16: 0.09-0.11 s and 0.07 s, so ~9x and ~14x; ~3.5x and ~5.5x projected on
# ubuntubudu's 2.6x slower core; the constructed worst, 2.6x times D45's 2x
# inflation, is ~0.57 s, still under 1 s; review r139 COMPLEXITY-3),
# 14-20x under Moore, and 17.5x under the S3664 plant that processes
# the LARGER half of every split (correct answers, quadratic cost). WHAT THE
# BOUND CATCHES (r139 COMPLEXITY-2): an ALGORITHMIC quadratic of the
# smaller-half class S3664 models, not a cheap (~1-2 ns/pair) quadratic
# housekeeping pass such as canon scanning all n per block, which measured
# 0.9-1.5 s and may pass. The general form is a doubling-ratio witness
# (n=15000 vs 30000, ratio < ~3, with repeats); build it only if a change
# touching canon/group_by_key/split ever proposes such a pass (D77):
# S3664 is this section's reach proof ([MECH-REACH]); a witness that stopped
# reaching minimization would pass forever without it.
#
# THE REACH PROBE is the artifact's `RX_ENGINE_SEL "forced"`: the DFA route was
# taken, and every DFA built is minimized. `rx_forward_next_state` is NOT a
# probe here: [OPT-5] scan edge collapses `[a-z]{0,N}`'s single-class chain,
# so no transition table is emitted for it (review r128 READINESS-11).
# The 123/124 arms route through the load guard exactly as Section 1's do.
# ---------------------------------------------------------------------------
MINFAST_CPU="${MINFAST_CPU:-1}"
if group minfast "[DFA-MIN-FAST] MINIMIZATION WITNESSES (CPU budget ${MINFAST_CPU}s per compile)"; then
minfast_case() {   # $1 pattern
    local pat="$1" out="$WORKDIR/minfast.c" log rc
    rm -f "$out"
    log="$("$ROOT_DIR/scripts/watchdog" -l "minfast $pat" -s "$K7_SECS" -c "$MINFAST_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -p rx --engine=dfa -o "$out" --pattern "$pat" 2>&1)"   # [K37]: the wrapper IS the bound, on ONE line with the binary
    rc=$?
    case $rc in
        0) if ! grep -q '_ENGINE_SEL "forced"' "$out"; then
               bad "[DFA-MIN-FAST] '$pat' compiled but no longer stamps _ENGINE_SEL \"forced\" — the witness stopped reaching the DFA route it times"
           else
               ok "[DFA-MIN-FAST] '$pat' --engine=dfa compiles within ${MINFAST_CPU}s of CPU"
           fi ;;
        123) if load_guard_tripped; then
                 inc "[DFA-MIN-FAST] '$pat' EXCEEDED ${MINFAST_CPU}s of CPU, but the box is too contended for that to mean anything (ratio $(load_guard_ratio) > $LOAD_GUARD_RATIO) — solo re-run owed"
             else
                 bad "[DFA-MIN-FAST] '$pat' EXCEEDED ${MINFAST_CPU}s of CPU — DFA minimization (or another phase on this chain) has gone super-linear again (K25)"
             fi ;;
        124) if load_guard_tripped; then
                 inc "[DFA-MIN-FAST] '$pat' EXCEEDED ${K7_SECS}s of wall time, but the box is too contended for that to mean anything (ratio $(load_guard_ratio) > $LOAD_GUARD_RATIO) — solo re-run owed"
             else
                 bad "[DFA-MIN-FAST] '$pat' EXCEEDED ${K7_SECS}s of wall time (stuck, not working)"
             fi ;;
        *)   bad "[DFA-MIN-FAST] '$pat' exited $rc, which is not a compile: $(printf '%s' "$log" | head -1)" ;;
    esac
}
minfast_case '[a-z]{0,30000}'
minfast_case '(?:a|b){1,31000}'
fi   # group minfast

# ---------------------------------------------------------------------------
# Section 1f — [COVER-WALK-QUAD]/[KSET-QUAD]/[FACTS-POSMASS]: FOUR WALKS, EACH ITEM ONCE
# (the cover walk only on loops ONE byte long, see [COVER-WALK-DEPTHS])
#
# The cover walk (src/gen/known.c kn_walk) re-expanded every row it held at
# every depth, and the byte-width walk (src/facts/kset.c pcrec_width_walk) its
# whole frontier: 71-78% of the whole compile on these shapes (dev box 7700X,
# 2026-12-22). This section counts WORK, not time: under PCREC_WALK_TRACE the
# compiler prints one `WALKWORK <walk> n=<states> steps=<states expanded>`
# line per finished walk, so no clock, budget or load guard is involved.
#
# Each case compiles at N and 2N copies and asserts (a) the walk ran on a
# machine of at least N states and expanded at least as many states as that
# (the reach half: a witness that stopped reaching its walk prints no line, and
# one whose walk stops at once expands next to none; both are failures), (b) at
# most 3 expansions per state, (c) at most 2.5 times the steps at twice the
# size. It counts hand-placed `steps++`, so it cannot see the step-by-class
# half of the change, or a rescan that does not count. MEASURED: 1 (cover) and 2 (width) expansions per state, x2.00.
# [FACTS-POSMASS] adds two: `runpos` (src/facts/req.c), n = positions the
# necessary-run walk put into runs, steps = position sets its run comparison
# scanned (once per distinct set; the witnesses give every position its own
# set, so the floor holds), and `live` (src/gen/known.c kn_liveness), n = DFA
# states, steps = states plus edges followed backward. MEASURED: 1 and 2 per
# item. Restored rescans: S4889 (every ask scans), S4890 (equal positions
# scanned by the content row), S4891 (every edge read for every state).
# Restored rescans: S4821 (`.*a` x 1024: 524,800 rows for 1,025 states) and
# S3505 (the width walk).
#
# THE `cpset` CASES ([CPSET-ADD-QUAD]) count the code-point sets' builders
# (src/core/cpset.c): n = builder operations, steps = intervals compared plus
# one per operation, under `-e utf8`. Every add compared the whole list from
# its start, so a one-letter alternation (which copies its set at each fold)
# was cubic: 2,000 CJK letters 10.9 G instructions of compile, 0.07 G after.
# Members in order cost at most 3 steps each (the last interval is asked
# first); reversed and shuffled members a binary search, so their ceiling is
# 16. Only the shuffled cases go red when the search is a scan (S4881): on
# reversed members a scan stops at the first interval. Copied and moved
# intervals are NOT counted. The Unicode fold walk adds one step per fold link
# it looks at: the caseless word holds it under 8 per operation (probing the
# whole table per character was thousands). Reach proofs S4881, S4882, S4922. (S4883, the whole-copy
# arm of add_set removed, was retired: after K211 no set is copied more than
# once, so it costs only a constant.)
# ---------------------------------------------------------------------------
echo "== [COVER-WALK-QUAD]/[KSET-QUAD] WALK WORK WITNESSES (states expanded, no clock) =="
# THE `comin`/`cohas` CASES (K205) are on a REFUSAL: the callout pass's
# witness search (src/opt/callout.c). n = interval-list lookups, steps =
# intervals compared; `comin` is the smallest-member search over two
# interleaved classes of N, `cohas` the membership test (a handful of lookups,
# each into a class of N). Scanning the list from its start was quadratic.
# `cotry`: n = the alternation's ways after the first, steps = the subjects judged; each is
# judged against every way, so judging one per PAIR of ways was cubic. Ways of
# literals give one subject each (reach proof S5055).
walkwork_steps() {   # $1 walk, $2 pattern, $3 encoding (default byte) -> "n steps" of its first record
    # WALK_ARGS: more options. WALK_RC: the exit status the compile must have (a refusal is 1).
    # WALK_IR=1: print the --emit-ir listing, which takes no -o. WALK_SAYS: text the compile must print
    # (a refusal by an internal error is a refusal too).
    local wlog="$WORKDIR/walkwork.log" rc=0 out=(-o "$WORKDIR/walkwork.c")
    [ -z "${WALK_IR:-}" ] || out=(--emit-ir)
    PCREC_WALK_TRACE=1 "$ROOT_DIR/scripts/watchdog" -l "walkwork $1" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -p rx -e "${3:-byte}" ${WALK_ARGS:-} "${out[@]}" --pattern "$2" > "$wlog" 2>&1 || rc=$?   # [K37]: the wrapper IS the bound, on ONE line with the binary
    [ "$rc" = "${WALK_RC:-0}" ] || { echo "rc$rc 0"; return; }
    [ -z "${WALK_SAYS:-}" ] || grep -qF -- "$WALK_SAYS" "$wlog" || { echo "no-'${WALK_SAYS// /-}' 0"; return; }
    awk -F'\t' -v w="$1" '$1 == "WALKWORK" && $2 == w { sub(/^n=/, "", $3); sub(/^steps=/, "", $4); print $3, $4; f = 1; exit } END { if (!f) print "none 0" }' "$wlog"
}
walkwork_case() {   # $1 walk, $2 label, $3 N, $4 pattern at N, $5 pattern at 2N, $6 steps allowed per state (default WALK_CAP, 3), $7 encoding
    local n1 s1 n2 s2 per="${6:-${WALK_CAP:-3}}"
    read -r n1 s1 <<< "$(walkwork_steps "$1" "$4" "${7:-byte}")"
    read -r n2 s2 <<< "$(walkwork_steps "$1" "$5" "${7:-byte}")"
    case "$n1$n2" in
        *[!0-9]*) bad "[WALKWORK] $1 '$2': no $1 record at N=$3 or 2N (got '$n1', '$n2') — the witness stopped reaching the walk it counts"; return ;;
    esac
    if [ "$n1" -lt "$3" ] || [ "$n2" -lt $((2 * $3)) ]; then
        bad "[WALKWORK] $1 '$2': the walk ran on $n1/$n2 states, under N=$3/2N — the witness shrank"
    elif [ "$s1" -lt "$n1" ] || [ "$s2" -lt "$n2" ]; then
        bad "[WALKWORK] $1 '$2': $s1 steps for $n1 states, $s2 for $n2 (under 1 per state) — the walk stopped early, so the witness counts nothing"
    elif [ "$s1" -gt $((per * n1)) ] || [ "$s2" -gt $((per * n2)) ]; then
        bad "[WALKWORK] $1 '$2': $s1 steps for $n1 states, $s2 for $n2 (over $per per state) — the walk expands states again at every depth"
    elif [ $((2 * s2)) -gt $((5 * s1)) ]; then
        bad "[WALKWORK] $1 '$2': steps grew $s1 -> $s2 at twice the size (over x2.5) — the walk is super-linear again"
    else
        ok "[WALKWORK] $1 '$2' at N=$3 and 2N: $s1 -> $s2 steps over $n1 -> $n2 states"
    fi
}
walkwork_rep() { local i o=""; for ((i = 0; i < $2; i++)); do o="$o$1"; done; printf '%s' "$o"; }
if group walk "walk: the cases"; then
walkwork_case cover '.*a x N' 512 "$(walkwork_rep '.*a' 512)" "$(walkwork_rep '.*a' 1024)"
walkwork_case cover 'a*b x N' 512 "$(walkwork_rep 'a*b' 512)" "$(walkwork_rep 'a*b' 1024)"
walkwork_case cover '[0-9]*[a-z] x N' 512 "$(walkwork_rep '[0-9]*[a-z]' 512)" "$(walkwork_rep '[0-9]*[a-z]' 1024)"
walkwork_case runpos '[ab] x N' 512 "$(walkwork_rep '[ab]' 512)" "$(walkwork_rep '[ab]' 1024)"
walkwork_case runpos '(?i) literal of N' 500 "(?i)$(walkwork_rep 'qwertyuiop' 50)" "(?i)$(walkwork_rep 'qwertyuiop' 100)"
walkwork_case live 'literal of N' 500 "$(walkwork_rep 'qwertyuiop' 50)" "$(walkwork_rep 'qwertyuiop' 100)"
walkwork_case width '(?:get|post|put|delete|patch){1,N}' 250 '(?:get|post|put|delete|patch){1,250}' '(?:get|post|put|delete|patch){1,500}'
walkwork_case width '(?:[^"]|\\"){1,N}' 1000 '(?:[^"]|\\"){1,1000}' '(?:[^"]|\\"){1,2000}'
# N CJK letters two code points apart, so no two of them join into one range.
cpset_letters() {   # $1 N, $2 order (up, down, mixed), $3 separator
    python3 -I -c '
import sys
n, order, sep = int(sys.argv[1]), sys.argv[2], sys.argv[3]
at = {"up": lambda i: i, "down": lambda i: n - 1 - i, "mixed": lambda i: i * 617 % n}[order]
sys.stdout.buffer.write(sep.join(chr(0x4e00 + 2 * at(i)) for i in range(n)).encode())' "$1" "$2" "$3"
}
cpset_case() {   # $1 label, $2 order, $3 separator, $4 opener, $5 closer, $6 steps allowed per operation
    walkwork_case cpset "$1" 1000 "$4$(cpset_letters 1000 "$2" "$3")$5" "$4$(cpset_letters 2000 "$2" "$3")$5" "$6" utf8
}
cpset_case 'N letters alternated, in order' up    '|' '(?:' ')' 3
cpset_case 'N letters alternated, reversed' down  '|' '(?:' ')' 16
cpset_case 'N letters alternated, shuffled' mixed '|' '(?:' ')' 16
cpset_case 'N letters in one class, in order' up    '' '[' ']' 3
cpset_case 'N letters in one class, shuffled' mixed '' '[' ']' 16
walkwork_case cpset 'N caseless letters in a word' 1000 "(?i)$(walkwork_rep k 1000)" "(?i)$(walkwork_rep k 2000)" 8 utf8
callout_pair() {   # $1 N: (?:[S]|[T]x)(?C"x,once")c, S and T N letters each, interleaved and disjoint
    python3 -I -c '
import sys
n = int(sys.argv[1])
s, t = ("".join(chr(0x4e00 + 4 * i + d) for i in range(n)) for d in (0, 2))
sys.stdout.buffer.write(("(?:[%s]|[%s]x)(?C\"x,once\")c" % (s, t)).encode())' "$1"
}
WALK_RC=1 WALK_ARGS='--features all' walkwork_case comin 'callout witness, smallest member' 1000 "$(callout_pair 1000)" "$(callout_pair 2000)" 16 utf8
WALK_RC=1 WALK_ARGS='--features all' walkwork_case cohas 'callout witness, membership' 1 "$(callout_pair 1000)" "$(callout_pair 2000)" 16 utf8
callout_words() {   # $1 N: (?:<c1>q|<c2>q|...)(?C"x,once")c, N ways of two literals
    python3 -I -c '
import sys
sys.stdout.buffer.write(("(?:%s)(?C\"x,once\")c" % "|".join(chr(0x4e00 + 7 * i) + "q" for i in range(int(sys.argv[1])))).encode())' "$1"
}
WALK_RC=1 WALK_ARGS='--features all' walkwork_case cotry 'callout witness, subjects judged' 199 "$(callout_words 200)" "$(callout_words 400)" 2 utf8
fi   # group walk

# Section 1i — K206, K210: THE POSSESSIFY PASS READS THE PATTERN ONCE
#
# The same counter and the same assertions, over src/opt/possessify.c: n is the
# nodes the marking walk visits. A step is a node visited (by the context walk
# too), a node or a group member the FIRST fold reads (`first_eval`), a node
# built into a position automaton, a position a link reads, a node summarized,
# a gate read off a list, or an edge `cc_solve` reads. Not counted: the code
# points of a class or of a caseless fold; the probes of the two hash maps
# (`pcrec_keymap_at`, `pg_intern`: a hash that puts everything in one chain is quadratic
# with equal steps); the end positions of the body each gate is read against;
# and the shadow walks (`pss_shadow`), which print no record.
#
# Each case is one way to do a node's work again for every loop or call around
# it. A cap is the steps a node costs, MEASURED in the second column, rounded
# up; the third is the same cell at N with the first named row planted (for `two
# lists`, on 7de1957d7, before the fix).
#
#   nest       3.2    2,300  a body is built once per loop around it (S4971)
#   atomic     3.6      600  the same through `(?>...)`, whose arm hands the
#                            answer on (S4971)
#   chain      6.4       33  one context walk per link of a chain of calls
#                            (S4977), or every edge read once per component
#   gates      4.8       92  a gate list is summed once per loop around it
#                            (S5034)
#   two lists  29-38  2,480  two lists are JOINED at every level: levels x
#                            gates, never gates x gates (S5034, S5040)
#   refs       4.0      127  FIRST is folded once per loop around it (S5035)
#   no-width   70-73  1,238  an item with no position pays for the 240 behind
#                            it (S5033); 50 levels of building it are 50 of
#                            the 70
#   survey     5.8      103  the walk that only asks (the free discharge's and
#                            the callouts') prints its own record, `survey`;
#                            each cut is asked about twice (S5062)
#
# THE LIMIT, PCREC_MAX_POSS_GATES (4,096): every quantifier reads every gate
# after it, up to the limit. 32 quantifiers before N gates read them all at N =
# 4,096 and none past it (S4978 removes the limit). Past it a loop must KEEP
# its backtracking, and libpcre2 cannot be the oracle there (it refuses the
# pattern, error 135), so the stamp is read: possessive at 4,096, not at 4,097
# (S5039). The gates stand in a `{0}` group, which emits nothing, so this is
# reached at the DEFAULT size limits.
if group possess "[K206]/[K210] POSSESSIFY WORK WITNESSES (steps, no clock)"; then
WALK_ARGS='--features all --engine=vm'
possnest() { printf '(z)%sb%s\\1' "$(walkwork_rep '(?:a*' "$1")" "$(walkwork_rep 'c?)*' "$1")"; }
possatom() { printf '(z)%sb%s\\1' "$(walkwork_rep '(?>(?:a*' "$1")" "$(walkwork_rep 'c?)*)' "$1")"; }
posschain() { local i o="(?(DEFINE)"; for ((i = 2; i <= $1; i++)); do o="$o(b(?$i))"; done; printf '%s(zz|y))(?1)' "$o"; }
possgates() {   # N lookbehinds of N different sets of two bytes of 0x80-0xFF and 0x01-0x5F (223 bytes: 24,753 pairs), so none holds a letter
    local i d=1 a=0 b o="" c
    for ((i = 0; i < $1; i++)); do
        [ $((a + d)) -lt 223 ] || { d=$((d + 1)); a=0; }
        b=$((a + d)); printf -v c '(?<=[\\x%02x\\x%02x])|' $((a < 95 ? a + 1 : a + 33)) $((b < 95 ? b + 1 : b + 33)); o="$o$c"; a=$((a + 1))
    done
    printf '%s' "${o%|}"
}
possgnest() { printf '(z)%s(?:%s)%s\\1' "$(walkwork_rep '(?:b+' "$1")" "$(possgates "$1")" "$(walkwork_rep "${2:-)?}" "$1")"; }
possglists() {   # 50 levels between two lists of N different gates
    local g; g="$(possgates $((2 * $1)))"
    printf '(z)%s(?:%s)?%s(?:%s)?' "$(walkwork_rep '(?:c*' 50)" "$(cut -d'|' -f1-"$1" <<< "$g")" "$(walkwork_rep ')?' 50)" "$(cut -d'|' -f$(($1 + 1))- <<< "$g")"
}
possrefs() { printf '(?i)(k)%s%s%s' "$(walkwork_rep '(?:' "$1")" "$(walkwork_rep '\1' "$1")" "$(walkwork_rep ')?' "$1")"; }
possflat() {   # 50 levels around N `\b` and 120 two-byte branches
    local i c o=""; for ((i = 1; i <= 120; i++)); do printf -v c '\\x%02x\\x%02x|' "$i" "$i"; o="$o$c"; done
    printf '(z)%s%s(?:%s)%s' "$(walkwork_rep '(?:' 50)" "$(walkwork_rep '\b' "$1")" "${o%|}" "$(walkwork_rep ')?' 50)"
}
WALK_CAP=5
walkwork_case possess 'nested (?:a*..c?)* x N' 100 "$(possnest 100)" "$(possnest 200)"
walkwork_case possess 'nested (?:a*..c?)* x N, atomic' 50 "$(possatom 50)" "$(possatom 100)"
walkwork_case possess 'N caseless references in N groups' 100 "$(possrefs 100)" "$(possrefs 200)"
WALK_CAP=8
walkwork_case possess 'chain of N calls' 16 "$(posschain 16)" "$(posschain 32)"
walkwork_case possess 'N gates in N groups' 100 "$(possgnest 100)" "$(possgnest 200)"
WALK_CAP=12
walkwork_case survey 'N gates in N possessive groups' 100 "$(possgnest 100 ')?+')" "$(possgnest 200 ')?+')"
WALK_CAP=60
walkwork_case possess 'two lists of N gates, 50 levels between' 100 "$(possglists 100)" "$(possglists 200)"
WALK_CAP=90
walkwork_case possess 'N zero-width items in 50 groups' 100 "$(possflat 100)" "$(possflat 200)"
WALK_CAP=3
read -r pgn1 pgs1 <<< "$(walkwork_steps possess "(z)(?:$(walkwork_rep '(a+)|' 32)y)(?:$(possgates 4096)){0}b")"
read -r pgn2 pgs2 <<< "$(walkwork_steps possess "(z)(?:$(walkwork_rep '(a+)|' 32)y)(?:$(possgates 4200)){0}b")"
case "${pgn1:-none}${pgn2:-none}${pgs1:-none}${pgs2:-none}" in
    *[!0-9]*) bad "[WALKWORK] possess '32 x a+ before N gates': no possess record at N=4096 or 4200 (got '$pgn1', '$pgn2')" ;;
    *) if [ "$pgn1" -lt 4096 ] || [ "$pgn2" -lt 4200 ] || [ "$pgs1" -lt $((32 * 4096)) ]; then
           bad "[WALKWORK] possess '32 x a+ before N gates': $pgn1/$pgn2 nodes, $pgs1 steps: under N nodes or 32 x 4,096 steps, so the gates are not all different or not all read — the witness shrank"
       elif [ "$pgs2" -gt $((8 * pgn2)) ]; then
           bad "[WALKWORK] possess '32 x a+ before N gates': $pgs2 steps for $pgn2 nodes at 4,200 gates (over 8 per node) — PCREC_MAX_POSS_GATES does not bound the list"
       elif [ "$pgs1" -gt $((50 * pgn1)) ]; then
           bad "[WALKWORK] possess '32 x a+ before N gates': $pgs1 steps for $pgn1 nodes at 4,096 gates (over 50 per node) — a list is read more than once per quantifier"
       else
           ok "[WALKWORK] possess '32 x a+ before N gates': $pgs1 steps at 4,096 gates, $pgs2 at 4,200"
       fi ;;
esac
posslimit_is() {   # $1 label, $2 pattern, $3 the RX_VM_POSS_ARMS value wanted
    local got rec
    rec="$(walkwork_steps possess "$2")"
    got="$(sed -n 's/^#define RX_VM_POSS_ARMS \(0x[0-9a-f]*\)u$/\1/p' "$WORKDIR/walkwork.c")"
    if [ "$got" = "$3" ] && [[ "$rec" =~ ^[0-9]+\ [0-9]+$ ]]; then
        ok "[K206] $1: RX_VM_POSS_ARMS $got"
    else
        bad "[K206] $1: RX_VM_POSS_ARMS '${got:-none}' (record '$rec'), wanted $3 — past PCREC_MAX_POSS_GATES (4,096) a loop keeps its backtracking, and up to it A1 values every gate"
    fi
}
posslimit_case() {   # $1 what stands before the gates, $2 how many, $3 the value wanted
    posslimit_is "'a+$1' before $2 gates" "(z)a+$1(?:$(possgates "$2")){0}b" "$3"
}
posslimit_case '' 4096 0x2
posslimit_case '' 4097 0x0
posslimit_case 'x?' 4096 0x2
posslimit_case 'x?' 4097 0x0
# Two joins with the same 4,000 gates behind them (r302 F2a). The first passes
# the limit after it marked those gates; the second starts from the same list,
# and must not take the marks for its own: `\B` would be missing, and `a+`
# possessive before `\Bac` (NOMATCH on `zaacb`; 4,201 gates, so no oracle).
possg="$(possgates 4200)"
posslimit_is "two joins before 4,000 gates, the first past the limit" "(z)(?:a+(?:\\Bac)?|x+(?:\\B|$(cut -d'|' -f1-200 <<< "$possg")|))(?:$(cut -d'|' -f201- <<< "$possg")){0}b" 0x0
# The limit counts DIFFERENT gates: three, written 2,400 times each.
posslimit_is "3 different gates in 7,200 branches" "(z)a+(?:$(walkwork_rep "$(possgates 3)|" 2400)x){0}b" 0x2
# --emit-ir folds each continuation again and compares; a list past the limit
# is the one it cannot compare, and must not (an internal error).
possir="$(WALK_IR=1 walkwork_steps possess "(z)a+(?:$(possgates 4097)){0}b")"
if [[ "$possir" =~ ^[0-9]+\ [0-9]+$ ]]; then
    ok "[K206] --emit-ir compiles 4097 gates"
else
    bad "[K206] --emit-ir on 4097 gates: '$possir' (rcN = the compile's exit status) — the self-check compares a list that was given up"
fi
WALK_ARGS=
# THE `compose` CASES (K213) read a .rxt SOURCE: n = definitions the composer
# bound, steps = references it read (passes 1 and 2), name-index slots and
# recorded calls it inspected. Each lookup derived every definition's
# identifier and the fixpoint rescanned every bound list: cubic. `chain` names
# the one before, `wide` names all from one pattern, `inner` names all from one
# DEFINITION (whose calls are each looked up among its recorded ones). Restored
# rescans: S5056 (every list at every round), S5057 (the index degraded to a
# scan), S5080 (pass 2 finds each reference from the list's head), S5081 (the
# recorded calls scanned).
compose_source() {   # $1 shape (chain|wide|inner), $2 n, $3 file
    python3 -I -c '
import sys
shape, n, path = sys.argv[1], int(sys.argv[2]), sys.argv[3]
out = ["target t = d0\n\n"]
for i in range(n):
    if shape == "chain": body = "a(?&d%d)" % (i + 1) if i + 1 < n else "a"
    elif shape == "wide": body = "".join("(?&d%d)" % k for k in range(1, n)) if i == 0 else "a"
    else: body = "(?&d1)" if i == 0 else "".join("(?&d%d)" % k for k in range(2, n)) if i == 1 else "a"
    out.append("pattern %s\nname d%d\n\n" % (body, i))
open(path, "w").write("".join(out))' "$1" "$2" "$3"
}
compose_build() {   # $1 source; writes $WORKDIR/compose.log and compose.d/; returns pcrec's status
    mkdir -p "$WORKDIR/compose.d"
    PCREC_WALK_TRACE=1 "$ROOT_DIR/scripts/watchdog" -l "compose" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" --features all -o "$WORKDIR/compose.d" "$1" > "$WORKDIR/compose.log" 2>&1
}
compose_steps() {   # $1 shape, $2 n -> "n steps" (the chain is refused as too large, after composing)
    compose_source "$1" "$2" "$WORKDIR/compose.rxt"
    compose_build "$WORKDIR/compose.rxt" || :
    awk -F'\t' '$1 == "WALKWORK" && $2 == "compose" { sub(/^n=/, "", $3); sub(/^steps=/, "", $4); print $3, $4; f = 1; exit } END { if (!f) print "none 0" }' "$WORKDIR/compose.log"
}
compose_case() {   # $1 shape, $2 N, $3 steps allowed per definition
    local n1 s1 n2 s2
    read -r n1 s1 <<< "$(compose_steps "$1" "$2")"
    read -r n2 s2 <<< "$(compose_steps "$1" $((2 * $2)))"
    case "$n1$n2" in
        *[!0-9]*) bad "[WALKWORK] compose '$1': no record at N=$2 or 2N (got '$n1', '$n2') — the witness stopped reaching the composer"; return ;;
    esac
    if [ "$n1" -ne $(($2 - 1)) ] || [ "$n2" -ne $((2 * $2 - 1)) ] || [ "$s1" -lt "$n1" ]; then
        bad "[WALKWORK] compose '$1': bound $n1/$n2 definitions in $s1 steps, expected $(($2 - 1))/$((2 * $2 - 1)) bound — the witness shrank"
    elif [ "$s1" -gt $(($3 * n1)) ] || [ $((2 * s2)) -gt $((5 * s1)) ]; then
        bad "[WALKWORK] compose '$1': steps $s1 -> $s2 for $n1 -> $n2 definitions (over $3 per definition or x2.5) — the resolution is super-linear again"
    else
        ok "[WALKWORK] compose '$1' at N=$2 and 2N: $s1 -> $s2 steps over $n1 -> $n2 definitions"
    fi
}
compose_case chain 500 16
compose_case wide 500 16
compose_case inner 500 28
# `config ... from` naming its predecessor TWICE at each of 40 levels: 2^40
# walks without the memo, so the unmemoised binary is killed and prints no
# record. n = configs, steps = configs walked (at most 64 a `from` edge).
python3 -I -c '
import sys
out = ["config c0\n  flags i\n\n"]
out += ["config c%d from c%d, c%d\n  flags i\n\n" % (i, i - 1, i - 1) for i in range(1, 41)]
out.append("target t = d with c40\n\npattern a\nname d\n")
open(sys.argv[1], "w").write("".join(out))' "$WORKDIR/compose.rxt"
mkdir -p "$WORKDIR/compose.d"
compose_build "$WORKDIR/compose.rxt" || :
read -r cfgn cfgs <<< "$(awk -F'\t' '$1 == "WALKWORK" && $2 == "cfgfrom" { sub(/^n=/, "", $3); sub(/^steps=/, "", $4); print $3, $4; f = 1; exit } END { if (!f) print "0 0" }' "$WORKDIR/compose.log")"
if [ "$cfgn" = 41 ] && [ "$cfgs" -ge 41 ] && [ "$cfgs" -le 2000 ]; then
    ok "[WALKWORK] cfgfrom: $cfgs walks over 41 configs, two 'from' names a level"
else
    bad "[WALKWORK] cfgfrom: n=$cfgn steps=$cfgs, expected 41 configs in at most 2000 walks"
fi
# A FRAGMENT IS READ ONCE (K217). 12 levels of two fragments, each including
# both of the next level's, under the entry and under each of 5 `lib` files:
# 24 fragments; one read per chain was 8,190 per entry (100 MB, and x4 per two
# levels). `fragread` counts files read (one record per file with `include`
# lines), `reach` the graph's edges: 2 lines in each of the 6 entries and of 22
# fragments, and the 5 `lib` lines. Restored: S5082 (read per chain), S5083
# (edges added per chain).
FRAGD="$WORKDIR/frag"; mkdir -p "$FRAGD"
python3 -I -c '
import sys
d, L, K = sys.argv[1], 12, 5
def w(name, text): open(d + "/" + name, "w").write(text)
two = "include \"a%d.rxt\"\ninclude \"b%d.rxt\"\n"
for i in range(L):
    for x in "ab": w("%s%d.rxt" % (x, i), (two % (i + 1, i + 1) if i + 1 < L else "") + "\npattern a\n")
for k in range(K): w("l%d.rxt" % k, two % (0, 0) + "\npattern a\nname l%d\n" % k)
w("e.rxt", two % (0, 0) + "".join("lib \"l%d.rxt\"\n" % k for k in range(K)) + "target t = d\n\npattern a\nname d\n")' "$FRAGD"
compose_build "$FRAGD/e.rxt" || :
frag_got="$(awk -F'\t' '$1 == "WALKWORK" && ($2 == "fragread" || $2 == "reach") { sub(/^n=/, "", $3); r[$2]++; n[$2] += $3 } END { printf "%d files in %d reads, %d edges", n["fragread"], r["fragread"], n["reach"] }' "$WORKDIR/compose.log")"
if [ "$frag_got" = "24 files in 6 reads, 61 edges" ]; then
    ok "[WALKWORK] fragments: $frag_got, for 24 fragments under 6 entries"
else
    bad "[WALKWORK] fragments: $frag_got, expected 24 files in 6 reads, 61 edges"
fi
# A LONG CHAIN OF FILES IS NOT A C STACK DEPTH (K218): 4,000 files, each naming
# the next, under a 1 MB stack. `lib` and `include` build; the third asks the
# reach graph for the chain to the last fragment's code, which is unpinned. Each
# was one C frame per file: SIGSEGV from 1,000 to 2,000 files at 1 MB, 12,000 to
# 16,000 at 8 MB. Restored: S5084 (the `lib` walk).
chain_case() {   # $1 label, $2 expected text, $3... pcrec arguments
    local label="$1" want="$2" rc=0; shift 2
    (ulimit -s 1024; exec "$ROOT_DIR/scripts/watchdog" -l "filechain" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$PCREC" --features all "$@") > "$WORKDIR/chain.log" 2>&1 || rc=$?
    if [ "$rc" -le 1 ] && grep -qF -- "$want" "$WORKDIR/chain.log"; then
        ok "[K218] $label: 4,000 files under a 1 MB stack"
    else
        bad "[K218] $label: exit $rc, no '$want' (first line: $(head -c 200 "$WORKDIR/chain.log" | head -1))"
    fi
}
for kind in lib include; do
    mkdir -p "$WORKDIR/chain_$kind"
    python3 -I -c '
import sys
d, kind, n = sys.argv[1], sys.argv[2], 4000
for i in range(n):
    link = "%s \"f%d.rxt\"\n" % (kind, i + 1) if i + 1 < n else ""
    block = "pattern a\nname d%d\n" % i if kind == "lib" else "pattern a(?C`c: return RX_PASS;`)\n"
    open("%s/f%d.rxt" % (d, i), "w").write(link + "\n" + block)
body = "(?&d%d)" % (n - 1) if kind == "lib" else "a"
open(d + "/e.rxt", "w").write("%s \"f0.rxt\"\ntarget t = d\n\npattern %s\nname d\n" % (kind, body))' "$WORKDIR/chain_$kind" "$kind"
    chain_case "a chain of $kind lines" 't_search(' -o - "$WORKDIR/chain_$kind/e.rxt"
done
chain_case "the trust search along a chain of include lines" 'carries no sha256 pin' --allow-code=c -p rx -o - \
    --include-block "$WORKDIR/chain_include/f3999.rxt:2" "$WORKDIR/chain_include/e.rxt"
# NAMES AND FILES LOOKED UP, NOT SEARCHED FOR (K220), and what the references to
# one name share (K216, K215). Each counts what one walk inspects at N and 2N:
#   names      index slots per declared name and reference (a scan: S5111)
#   cfgset     rows looked at per config a target lists (S5112)
#   reachwalk  lines looked at per line of a chain of N `lib` files (every line
#              at every file: S5113), and for N files with code that one pattern
#              calls ONE walk, not one per site (S5114)
#   clash      index slots per target of the invocation (S5115)
#   possess    N references to a name N groups share: its members are read once
#              (S5116), also when each group refers to the name itself and no
#              reference can read the list to its end (S5136), which needs the
#              references to hold ONE list, from the resolver (S5117) and from
#              the composer's re-basing (S5119)
#   kept       the same members in the composer's marking of a definition's
#              referenced groups (S5142)
#   refread    the same members in the group facts' walk (S5118)
#   lbedges    the same members in the lookbehind width table's edges (S5121)
#   discharge  key-map cells per atomic group whose cut is deleted (S5120)
WALK_ARGS='--features all'
names_refs() { python3 -I -c 'import sys; n = int(sys.argv[1]); print("(?:q" + "".join("(?<n%d>x)" % i for i in range(n)) + "".join("\\k<n%d>" % i for i in range(n)) + "){0}b", end="")' "$1"; }
name_shared() { printf '(?J)(z)(?:q%s%s){0}b' "$(walkwork_rep '(?<a>x)' "$1")" "$(walkwork_rep '(?:\k<a>c)' "$1")"; }
walkwork_case names 'N names, a reference to each' 500 "$(names_refs 500)" "$(names_refs 1000)" 4
walkwork_case possess 'N references to a name of N groups' 500 "$(name_shared 500)" "$(name_shared 1000)" 6
name_inside() { printf '(?J)(z)(?:q%s){0}b' "$(walkwork_rep '(?<a>x\k<a>)' "$1")"; }
walkwork_case possess 'N groups of one name, each refers to it' 500 "$(name_inside 500)" "$(name_inside 1000)" 6
walkwork_case refread 'N references to a name of N groups' 500 "$(name_shared 500)" "$(name_shared 1000)" 2
walkwork_case discharge 'N possessive repeats' 500 "(z)(?:q$(walkwork_rep '(a++c)' 500)){0}b" "(z)(?:q$(walkwork_rep '(a++c)' 1000)){0}b" 8
# What a called group reaches (K219; src/gen/emit_vm.c, `vm_reach`): n = the
# targets, steps = targets, groups and calls looked at, 5 to 13 a target. Each
# target goes on from a callee's walk; the shapes are refused as too large to
# emit, after the walk, and must be refused for that. `down`: walked from
# nothing at each target (S5126), or its sums taken over the whole walk again
# (S5128). `cycles`: a chain of
# cycles of two, whose next one is called by the member that is not asked
# (S5127). `linked and inlined`: the two kinds in turn, for the save lists
# (S5129) and for the inlined calls' blocks (S5132). `one head`: N/2 groups
# that all call the head of a chain, the walk taken back at each (S5171: only
# the whole last walk is gone on from). THE ORDER THEY ARE ASKED IN is the call
# graph's (`cg_order`, src/opt/callgraph.c). `helper of a helper`: each link of a
# chain calls the next and then a helper of its own, written after the chain,
# which calls another; a target's largest callee comes last (S5172), and it is
# met from its callers (S5173). `own helper` is the same with a helper that
# calls nothing, the shape review r310 found; either rule of the order holds it.
# `callers with a helper`: callers of one chain, a helper each, so what calls
# nothing comes first (S5174). `one shared helper`: the longer of two callees'
# walks is gone on from (S5175). `one large cycle`, called by an inlined group:
# a cycle is asked once, for the inlined calls' blocks (S5176) and for the save
# lists (S5177). `an inlined group apart`: linked groups no inlined one reaches
# are walked for the save lists only, 6 a target (S5178).
reach_shape() { python3 -I -c '
import sys
shape, n = sys.argv[1], int(sys.argv[2])
m = n // 2
b, use = {
  "down":   lambda: ("".join("(?<g%d>a(?&g%d))" % (i, i + 1) for i in range(n)) + "(?<g%d>b)" % n, "(?&g0)"),
  "cycles": lambda: ("".join("(?<a%d>x(?&b%d)?(?&a%d)?)(?<b%d>y(?&a%d)?)" % (i, i, i + 1, i, i) for i in range(m)) + "(?<a%d>z)" % m, "(?&a0)"),
  "turns":  lambda: ("".join("(?<x%d>(?&c%d))(?<c%d>a(?&c%d)?b(?&x%d)?)" % (i, i, i, i, i + 1) for i in range(m)) + "(?<x%d>z)" % m, "(?&x0)"),
  "head":   lambda: ("".join("(?<g%d>a(?&g%d))" % (i, i + 1) for i in range(m)) + "(?<g%d>b)" % m + "".join("(?<x%d>c+d+(?&g0)d*)" % i for i in range(m)), "".join("(?&x%d)" % i for i in range(m))),
  "own":    lambda: ("".join("(?<g%d>a(?&g%d)(?&h%d))" % (i, i + 1, i) for i in range(m)) + "(?<g%d>b)" % m + "".join("(?<h%d>c)" % i for i in range(m)), "(?&g0)"),
  "own2":   lambda: ("".join("(?<g%d>a(?&g%d)(?&h%d))" % (i, i + 1, i) for i in range(m)) + "(?<g%d>b)" % m + "".join("(?<h%d>c(?&k%d))" % (i, i) for i in range(m)) + "".join("(?<k%d>d)" % i for i in range(m)), "(?&g0)"),
  "callers": lambda: ("".join("(?<g%d>a(?&g%d))" % (i, i + 1) for i in range(m)) + "(?<g%d>b)" % m + "".join("(?<x%d>c(?&g0)(?&h%d))" % (i, i) for i in range(m)) + "".join("(?<h%d>d)" % i for i in range(m)), "".join("(?&x%d)" % i for i in range(m))),
  "shared": lambda: ("".join("(?<g%d>a(?&g%d)(?&h))" % (i, i + 1) for i in range(n)) + "(?<g%d>b)(?<h>c)" % n, "(?&g0)"),
  "ring":   lambda: ("".join("(?<g%d>a(?&g%d)?)" % (i, (i + 1) % n) for i in range(n)) + "(?<x>c(?&g0))", "(?&x)"),
  "apart":  lambda: ("".join("(?<g%d>a(?&g%d)?(?&g%d))" % (i, i, i + 1) for i in range(n)) + "(?<g%d>b(?&g%d)?)(?<z>c)" % (n, n), "(?&g0)(?&z)"),
}[shape]()
print("(?(DEFINE)" + b + ")" + use, end="")' "$1" "$2"; }
WALK_RC=1 WALK_SAYS='pattern too large'
walkwork_case regions 'a chain down' 400 "$(reach_shape down 400)" "$(reach_shape down 800)" 12
walkwork_case regions 'a chain of cycles' 400 "$(reach_shape cycles 400)" "$(reach_shape cycles 800)" 12
walkwork_case regions 'linked and inlined in turn' 400 "$(reach_shape turns 400)" "$(reach_shape turns 800)" 12
walkwork_case regions 'many callers of one head' 400 "$(reach_shape head 400)" "$(reach_shape head 800)" 12
walkwork_case regions 'a chain, each with its own helper' 400 "$(reach_shape own 400)" "$(reach_shape own 800)" 12
walkwork_case regions 'a chain, each with a helper of a helper' 400 "$(reach_shape own2 400)" "$(reach_shape own2 800)" 14
walkwork_case regions 'callers of one head, a helper each' 400 "$(reach_shape callers 400)" "$(reach_shape callers 800)" 12
walkwork_case regions 'a chain with one shared helper' 400 "$(reach_shape shared 400)" "$(reach_shape shared 800)" 14
walkwork_case regions 'one large cycle' 400 "$(reach_shape ring 400)" "$(reach_shape ring 800)" 12
walkwork_case regions 'linked groups, an inlined group apart' 400 "$(reach_shape apart 400)" "$(reach_shape apart 800)" 8
WALK_RC= WALK_SAYS=
# The listing's group rows: n = groups, steps = events of the program read to
# say which are written (all of them for each group: S5133).
WALK_ARGS='--features all --engine=vm' WALK_IR=1
walkwork_case listset 'N groups, --emit-ir' 200 "$(walkwork_rep '(a|bc)' 200)" "$(walkwork_rep '(a|bc)' 400)" 40
WALK_ARGS= WALK_IR=
WALK_ARGS=
work_source() {   # $1 shape, $2 n, $3 directory: writes the files, prints the operands, one a line
    python3 -I -c '
import hashlib, sys
shape, n, d = sys.argv[1], int(sys.argv[2]), sys.argv[3]
def w(name, text): open(d + "/" + name, "w").write(text)
def lib(name, text): return "lib \"%s\" sha256 %s\n" % (name, hashlib.sha256(text.encode()).hexdigest())
CODE = "pattern c(?C`c: return RX_PASS;`)d\nname %s\n"
ops, uses = ["e.rxt"], "target t = u\n\npattern %s\nname u\nfeatures recursion,named-groups\n"
if shape == "configs":
    w("e.rxt", "".join("config c%d\n  flags i\n\n" % i for i in range(n))
      + "target t = d with " + ", ".join("c%d" % i for i in range(n)) + "\n\npattern a\nname d\n")
elif shape == "targets":
    ops = ["f%d.rxt" % i for i in range(n)]
    for i in range(n): w(ops[i], "target t%d = d\n\npattern a\nname d\n" % i)
elif shape == "chain":
    text = CODE % "dc"
    for i in reversed(range(n)):
        w("l%d.rxt" % i, text)
        text = lib("l%d.rxt" % i, text) + "\npattern a\nname x%d\n" % i
    w("e.rxt", text.split("\n")[0] + "\n" + uses % "(?&dc)")
elif shape == "sites":
    top = ""
    for i in range(n):
        w("l%d.rxt" % i, CODE % ("d%d" % i))
        top += lib("l%d.rxt" % i, CODE % ("d%d" % i))
    w("e.rxt", top + uses % "".join("(?&d%d)" % i for i in range(n)))
elif shape == "lookbehind":   # refused, after the table is built
    w("e.rxt", "target t = u\n\npattern (?J)" + "(?<a>x)" * n + "(?<w>" + "(?:\\k<a>c)" * n + ")(?<=(?&w)y)b\nname u\n")
elif shape == "shared":
    w("e.rxt", "target t = u\n\npattern (?&d)b\nname u\n\npattern (?J)(?:q" + "(?<a>x)" * n + "(?:\\k<a>c)" * n + "){0}z\nname d\n")
print("\n".join(d + "/" + o for o in ops))' "$1" "$2" "$3"
}
work_steps() {   # $1 walk, $2 shape, $3 n -> "records n steps": how many records, and their sums; "rcN 0 0" on another exit status than the shape's
    local d ops rc=0 want=0; d="$(mktemp -d "$WORKDIR/work.XXXXXX")"
    mapfile -t ops <<< "$(work_source "$2" "$3" "$d")"
    PCREC_WALK_TRACE=1 "$ROOT_DIR/scripts/watchdog" -l "work $2" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" --features all --allow-code=c -o "$d" "${ops[@]}" > "$WORKDIR/work.log" 2>&1 || rc=$?
    [ "$2" = lookbehind ] && want=1
    [ "$rc" -eq "$want" ] || { echo "rc$rc 0 0"; return; }
    awk -F'\t' -v w="$1" '$1 == "WALKWORK" && $2 == w { sub(/^n=/, "", $3); sub(/^steps=/, "", $4); r++; n += $3; s += $4 } END { print r + 0, n + 0, s + 0 }' "$WORKDIR/work.log"
}
work_case() {   # $1 walk, $2 shape, $3 N, $4 steps allowed per item
    local r1 n1 s1 r2 n2 s2
    read -r r1 n1 s1 <<< "$(work_steps "$1" "$2" "$3")"
    read -r r2 n2 s2 <<< "$(work_steps "$1" "$2" $((2 * $3)))"
    if [ "$r1" != 1 ] || [ "$r2" != 1 ]; then
        bad "[WALKWORK] $1 '$2': $r1 and $r2 records at N=$3 and 2N, expected one each: none is a witness that stopped reaching the walk, more is a walk done again, rcN a compile that ended another way"
    elif [ "$n1" -lt "$3" ] || [ "$n2" -lt $((2 * $3)) ] || [ "$s1" -lt "$3" ]; then
        bad "[WALKWORK] $1 '$2': $s1 steps over $n1/$n2 items at N=$3/2N — the witness shrank"
    elif [ "$s1" -gt $(($4 * n1)) ] || [ $((2 * s2)) -gt $((5 * s1)) ]; then
        bad "[WALKWORK] $1 '$2': steps $s1 -> $s2 for $n1 -> $n2 items (over $4 each or x2.5) — a list is searched again for each item"
    else
        ok "[WALKWORK] $1 '$2' at N=$3 and 2N: $s1 -> $s2 steps over $n1 -> $n2 items"
    fi
}
work_case cfgset configs 1000 4
work_case clash targets 60 4
# The clash reported is the earliest target that has one, with the earliest
# target of another file, wherever a later name clashes: `y` clashes first and last
# here (S5139), and `x` in two files (S5140).
CLASHD="$WORKDIR/clash"; mkdir -p "$CLASHD"
printf 'target x = d\ntarget y = d\n\npattern a\nname d\n' > "$CLASHD/a.rxt"
printf 'target y = d\n\npattern a\nname d\n' > "$CLASHD/b.rxt"
printf 'target x = d\n\npattern a\nname d\n' > "$CLASHD/c.rxt"
cp "$CLASHD/c.rxt" "$CLASHD/c2.rxt"
clash_got="$("$ROOT_DIR/scripts/watchdog" -l clash -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$PCREC" -o "$CLASHD" "$CLASHD/a.rxt" "$CLASHD/a.rxt" "$CLASHD/b.rxt" "$CLASHD/c.rxt" "$CLASHD/b.rxt" "$CLASHD/c2.rxt" 2>&1)" || :
if [ "$clash_got" = "pcrec: target prefix 'x' is declared in both $CLASHD/a.rxt and $CLASHD/c.rxt" ]; then
    ok "[K220] the prefix clash named is the earliest target's, and one file given twice is none"
else
    bad "[K220] the prefix clash named: '$clash_got', expected 'x' in a.rxt and c.rxt"
fi
work_case reachwalk chain 200 2
work_case reachwalk sites 60 2
work_case possess shared 300 8
work_case kept shared 300 4
work_case lbedges lookbehind 300 2
# K223 — THE REST OF THE LISTS READ ONCE PER ITEM. Same shape as above: what
# one walk or index inspects at N and 2N. `brmark`: two names of N groups,
# referenced in turn, each member list is read once (S5300). `lbreads`: N
# groups that each refer to one name of N groups, reached from a lookbehind:
# the members are read once per column (S5299), and `lbedges` takes the list as
# one node (S5121). `vmcls`, `vmwcls`, `vmtabrd`: the emitter's pools of narrow
# classes, wide classes and table reads, one record each, so that no pool's
# collisions cover another's lapse. `varsel`, `macros`: the variable a `${...}`
# names, the macros a code block undefines. `substnames`,
# `substnums`, `substvars`: a template's names (S5301), numbers and variables. A lookup that goes back to reading its list
# records no step here, which reads as a witness that shrank.
two_names() { printf '(?J)(z)(?:q%s%s%s){0}b' "$(walkwork_rep '(?<a>x)' "$1")" "$(walkwork_rep '(?<b>x)' "$1")" "$(walkwork_rep '(?:\k<a>\k<b>)' "$1")"; }
lb_width() { python3 -I -c 'import sys; n = int(sys.argv[1]); print("(?J)" + "(?<a>x)" * n + "(\\k<a>\\k<a>)" * n + "(?<=" + "".join("(?%d)" % (n + i + 1) for i in range(n)) + "y)b", end="")' "$1"; }
K223_BIG='--features all --max-emit-code-bytes=400000000 --max-emit-bytes=400000000'
WALK_ARGS="$K223_BIG"
walkwork_case brmark 'two names of N groups, referenced in turn' 500 "$(two_names 500)" "$(two_names 1000)" 2
# possessify asks who reads a group (K266) of this same walk, so each `possess`
# record has its own `brmark` before it, n = the references and as many steps.
# A list the pass reads by itself records nothing: 4 times the time at twice the
# length, and no count that grows (r404 F1). So the missing record is the red (S5836).
brmark_before_possess() {   # $1 n -> "possess-records of-them-with-a-brmark steps-of-the-brmarks"
    local log="$WORKDIR/brposs.log"
    PCREC_WALK_TRACE=1 "$ROOT_DIR/scripts/watchdog" -l "brposs $1" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$PCREC" -p rx --engine=vm $K223_BIG -o "$WORKDIR/brposs.c" --pattern "(?J)(?:$(walkwork_rep '(?<n>a)' "$1")$(walkwork_rep '\k<n>' "$1")){0}b+c" > "$log" 2>&1 || { echo "rc$? 0 0"; return; }
    awk -F'\t' '$1 != "WALKWORK" { next }
        $2 == "brmark" { sub(/^steps=/, "", $4); b++; s = $4 }
        $2 == "possess" || $2 == "survey" { p++; if (b) { w++; t += s } b = 0 }
        END { print p + 0, w + 0, t + 0 }' "$log"
}
read -r bp1 bw1 bs1 <<< "$(brmark_before_possess 500)"
read -r bp2 bw2 bs2 <<< "$(brmark_before_possess 1000)"
if [ "$bp1" -ge 1 ] 2>/dev/null && [ "$bw1" = "$bp1" ] && [ "$bw2" = "$bp2" ] && [ "$bs1" = $((500 * bp1)) ] && [ "$bs2" = $((1000 * bp2)) ]; then
    ok "[K266] possessify asks the one marked set who reads a group: $bp1 and $bp2 runs at 500 and 1000 references to a name of as many groups, $bs1 -> $bs2 members read"
else
    bad "[K266] possessify at 500 and 1000 references to a name of as many groups: $bp1 and $bp2 runs, $bw1 and $bw2 after the marked set's walk, $bs1 and $bs2 members read (expected every run, and one read a member) — the pass reads the name's list in a walk of its own, or for each reference"
fi
narrow_cls() { python3 -I -c 'import sys; print("(x)\\1" + "".join("[\\x%02x\\x%02x\\xb5]" % (1 + i % 80, 90 + i // 80) for i in range(int(sys.argv[1]))), end="")' "$1"; }
wide_cls() { python3 -I -c 'import sys; sys.stdout.buffer.write(("(x)\\1" + "".join("[%s%s]" % (chr(0x4e00 + 4 * i), chr(0x4e02 + 4 * i)) for i in range(int(sys.argv[1])))).encode())' "$1"; }
walkwork_case vmcls 'N distinct classes' 500 "$(narrow_cls 500)" "$(narrow_cls 1000)" 4
walkwork_case vmtabrd 'N distinct classes, each read from a table' 500 "$(narrow_cls 500)" "$(narrow_cls 1000)" 4
walkwork_case vmwcls 'N distinct wide classes' 500 "$(wide_cls 500)" "$(wide_cls 1000)" 4 utf8
# K158, K164 — READ FROM WHERE THE LAST ANSWER ENDED. `vmrespell`: the pass
# that gives the class reads their final spelling finds each read's entry
# through an index (S5385; a search of the entries records no step). `cgwidth`:
# a cycle of N groups whose widths settle from the last one evaluated to the
# first: a group is evaluated again only when a value it reads fell (S5386:
# every group in every round, N times each).
atom_cls() { python3 -I -c 'import sys; print("(x)\\1" + "".join("[" + "".join(c for b, c in enumerate("acegikmoqsuw") if (i + 9) >> b & 1) + "0]" for i in range(int(sys.argv[1]))), end="")' "$1"; }   # subsets of 12 letters: one shared table of atoms serves them all
walkwork_case vmrespell 'N distinct classes over one table' 500 "$(atom_cls 500)" "$(atom_cls 1000)" 4
width_ring() { python3 -I -c 'import sys; n = int(sys.argv[1]); print("(?(DEFINE)(?<g%d>b|aaa(?&g%d))" % (n, n - 1) + "".join("(?<g%d>aaa(?&g%d)|a(?&g%d))" % (i, i - 1, i + 1) for i in range(n - 1, 1, -1)) + "(?<g1>a(?&g2)))(?&g%d)" % n, end="")' "$1"; }
WALK_ARGS='--features all' WALK_RC=1 WALK_SAYS='pattern too large'   # refused by size, long after the widths; past the limits its text is quadratic
walkwork_case cgwidth 'a cycle of N groups, the last one settles first' 500 "$(width_ring 500)" "$(width_ring 1000)" 3
# Group i calls i - 1 cheaply and i - 2 dearly, and the one low value arrives at
# the foot after the first round (S5397: groups taken against the component's
# order, about N times each; in the order they were reached, about N / 4).
width_ladder() { python3 -I -c 'import sys; n = int(sys.argv[1]); print("(?(DEFINE)(?<e>z|(?&g%d))" % n + "".join("(?<g%d>a(?&g%d)|a{5}(?&g%d))" % (i, i - 1, i - 2) for i in range(n, 2, -1)) + "(?<g2>a(?&g1))(?<g1>b{60000}|(?&t))(?<t>(?&e)))(?&e)", end="")' "$1"; }
walkwork_case cgwidth 'a ladder of N groups, the low value arrives late' 500 "$(width_ladder 500)" "$(width_ladder 1000)" 3
WALK_ARGS="$K223_BIG" WALK_RC= WALK_SAYS=
# The passes that look for every class read in the finished program (the count
# of each class's reads S5383, the re-spelling S5384) start again from the last
# hit. What a strstr per hit costs is not in our code: a checking C library
# reads the whole rest of the text on each call, so a compile of 131,069
# classes that takes 3 s took over 300 s under AddressSanitizer.
# strstr_work.c counts the text handed to strstr, for the whole compile.
. "$ROOT_DIR/tests/lib/unit_cc.sh"
strstr_bytes() {   # $1 pattern -> "bytes len out" of one compile on the VM, or "rcN 0"
    printf '%s' "$1" > "$WORKDIR/strstr.pat"
    "$ROOT_DIR/scripts/watchdog" -l strstr -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$WORKDIR/strstr_work" vm "$WORKDIR/strstr.pat" > "$WORKDIR/strstr.log" 2>/dev/null || { echo "rc$? 0 0"; return; }
    sed -n 's/^STRSTR rc=0 calls=[0-9]* bytes=\([0-9]*\) len=\([0-9]*\) out=\([0-9]*\)$/\1 \2 \3/p' "$WORKDIR/strstr.log"
}
strstr_case() {   # $1 label, $2 pattern at N, $3 pattern at 2N
    local b1 n1 o1 b2 n2 o2
    read -r b1 n1 o1 <<< "$(strstr_bytes "$2")"
    read -r b2 n2 o2 <<< "$(strstr_bytes "$3")"
    case "$b1$n1$o1$b2$n2$o2" in
        ''|*[!0-9]*) bad "[K158] '$1': no count (got '$b1 $o1', '$b2 $o2'): $(head -c 120 "$WORKDIR/strstr.log")"; return ;;
    esac
    if [ "$b1" -lt "$o1" ] || [ "$b2" -lt "$o2" ]; then
        bad "[K158] '$1': $b1 and $b2 bytes given to strstr for $o1 and $o2 of C text — the passes that search the whole text stopped using strstr, so this counts nothing"
    elif [ "$b1" -gt $((20 * o1)) ] || [ "$b2" -gt $((20 * o2)) ]; then
        bad "[K158] '$1': $b1 and $b2 bytes given to strstr for $o1 and $o2 of C text (over 20 a byte) — a pass hands it the rest of the text once per hit"
    elif [ "$n1" -gt $((60 * o1)) ] || [ "$n2" -gt $((60 * o2)) ]; then
        bad "[K158] '$1': strlen walked $n1 and $n2 bytes for $o1 and $o2 of C text (over 60 a byte) — a pass looks for the end of the text once per hit"
    else
        ok "[K158] '$1': $b1 -> $b2 bytes given to strstr, $n1 -> $n2 to strlen, for $o1 -> $o2 of C text"
    fi
}
if unit_build "$WORKDIR/strstr_work" "$SCRIPT_DIR/strstr_work.c" 2> "$WORKDIR/strstr.build"; then
    strstr_case 'N distinct classes, re-spelled' "$(atom_cls 500)" "$(atom_cls 1000)"
    strstr_case 'one class read N times' "$(walkwork_rep '[a-cx-z]' 500)" "$(walkwork_rep '[a-cx-z]' 1000)"
else
    bad "[K158] strstr_work.c does not build: $(head -c 300 "$WORKDIR/strstr.build")"
fi
# K223 / R-61: the kit's mf_art_begin asks each measured row's key once, not
# against every earlier row. mf_begin_work.c hands it N distinct keys and counts
# the strcmp calls it makes (a scan is N(N-1)/2: 31,996,005 at N = 8,000,
# x4.0 a doubling; a sorted index is about 14 a row, x2.1). The control: a twin
# of the first row's key at the far end is still refused. Three small sets hold
# WHICH refusal comes first (r392 F9): `a` twice in a set of two; `a` twice, then
# a value over the bound (`B`); and that value between the two `a`s.
mfbegin_calls() {   # $1 N [dup] -> "calls err" of one mf_art_begin
    "$ROOT_DIR/scripts/watchdog" -l mfbegin -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$WORKDIR/mf_begin_work" "$@" > "$WORKDIR/mfbegin.log" 2>/dev/null || { echo "rc$? x"; return; }
    sed -n 's/^MFBEGIN rows=[0-9]* strcmp=\([0-9]*\) err=\(.*\)$/\1 \2/p' "$WORKDIR/mfbegin.log"
}
if unit_build "$WORKDIR/mf_begin_work" "$SCRIPT_DIR/mf_begin_work.c" -I"$ROOT_DIR/memfn/include" 2> "$WORKDIR/mfbegin.build"; then
    read -r mb1 mbe1 <<< "$(mfbegin_calls 2000)"
    read -r mb2 mbe2 <<< "$(mfbegin_calls 4000)"
    read -r mbd mbde <<< "$(mfbegin_calls 2000 dup)"
    case "$mb1$mb2" in
        ''|*[!0-9]*) bad "[K223] mf_art_begin: no count (got '$mb1', '$mb2')" ;;
        *)
            if [ "$mbe1" != "-" ] || [ "$mbe2" != "-" ]; then
                bad "[K223] mf_art_begin refused a set of distinct keys: '$mbe1' / '$mbe2'"
            elif [ "$mb1" -lt 2000 ] || [ "$mb2" -lt 4000 ]; then
                bad "[K223] mf_art_begin made $mb1 / $mb2 strcmp calls for 2,000 / 4,000 rows (under 1 a row) — it stopped comparing keys, so this counts nothing"
            elif [ "$mb1" -gt $((40 * 2000)) ] || [ "$mb2" -gt $((40 * 4000)) ]; then
                bad "[K223] mf_art_begin made $mb1 / $mb2 strcmp calls for 2,000 / 4,000 rows (over 40 a row) — each row is read against the earlier ones again"
            elif [ $((2 * mb2)) -gt $((5 * mb1)) ]; then
                bad "[K223] mf_art_begin: strcmp calls grew $mb1 -> $mb2 at twice the rows (over x2.5) — super-linear again"
            elif [ "${mbde#*a key twice}" = "$mbde" ]; then
                bad "[K223] mf_art_begin accepted a key twice at the far end of 2,000 rows (got '$mbde')"
            else
                ok "[K223] mf_art_begin at 2,000 and 4,000 measured rows: $mb1 -> $mb2 strcmp calls; a twin key at the far end refused"
            fi ;;
    esac
    mbs="$("$ROOT_DIR/scripts/watchdog" -l mfbegin -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$WORKDIR/mf_begin_work" small 2>/dev/null | sed -nE 's/^MFSMALL ([a-zB]*) err=.*(a key twice|a value past).*/\1:\2/p' | tr '\n' ',')"
    if [ "$mbs" = "aa:a key twice,aaB:a key twice,aBa:a value past," ]; then
        ok "[K223] mf_art_begin on two equal keys, and with a bad value after or between them: the first refusal in row order each time"
    else
        bad "[K223] mf_art_begin on the small sets aa, aaB, aBa answered '$mbs' (expected 'a key twice', 'a key twice', 'a value past')"
    fi
else
    bad "[K223] mf_begin_work.c does not build: $(head -c 300 "$WORKDIR/mfbegin.build")"
fi
# K260: the heap of a wide class written N times, in bytes (heap_peak.c). Equal
# classes share one lowered tree, and the necessary-run walk folds it once.
# MEASURED, bytes a copy between N = 500 and 1000: 56 KB and 40 KB; 240 and
# 244 KB with the tree folded per copy (S5452), 1,027 and 1,374 KB with a
# tree per copy (S5450). The ceiling is twice what stands today.
# Its own memory cap: a tree per copy needs about 1 GB at 1,000 copies, past
# K7_MEM, and a killed run would give no byte count to judge.
HEAP_MEM=2g
heap_case() {   # $1 label, $2 pattern at 500 copies, $3 at 1000
    local r p1 o1 p2 o2 got=()
    for r in "$2" "$3"; do
        printf '%s' "$r" > "$WORKDIR/heap.pat"
        "$ROOT_DIR/scripts/watchdog" -l heap -s "$K7_SECS" -c "$K7_CPU" -m "$HEAP_MEM" -L "$WORKDIR/watchdog.log" -- "$WORKDIR/heap_peak" "$WORKDIR/heap.pat" > "$WORKDIR/heap.log" 2>/dev/null || :
        got+=("$(sed -n 's/^HEAP rc=0 peak=\([0-9]*\) out=\([0-9]*\)$/\1 \2/p' "$WORKDIR/heap.log")")
    done
    read -r p1 o1 <<< "${got[0]}"
    read -r p2 o2 <<< "${got[1]}"
    if [ -z "$o1" ] || [ -z "$o2" ]; then
        bad "[K260] '$1': no count at 500 or 1000 copies (got '${got[0]}', '${got[1]}'): $(head -c 120 "$WORKDIR/heap.log")"
    elif [ $((2 * (o2 - o1))) -lt "$o1" ] || [ "$p2" -le "$p1" ]; then
        bad "[K260] '$1': $p1 -> $p2 bytes of heap for $o1 -> $o2 of C text: the second 500 copies cost nothing, so this counts nothing"
    elif [ $((p2 - p1)) -gt $((500 * 120000)) ]; then
        bad "[K260] '$1': $p1 -> $p2 bytes of heap from 500 to 1000 copies, $(((p2 - p1) / 500)) a copy (over 120000): each copy builds or keeps its own"
    else
        ok "[K260] '$1': $p1 -> $p2 bytes of heap from 500 to 1000 copies, $(((p2 - p1) / 500)) a copy"
    fi
}
if unit_build "$WORKDIR/heap_peak" "$SCRIPT_DIR/heap_peak.c" -Wl,--wrap=malloc,--wrap=calloc,--wrap=realloc,--wrap=free 2> "$WORKDIR/heap.build"; then
    heap_case '[\p{L}] N times' "$(walkwork_rep '[\p{L}]' 500)" "$(walkwork_rep '[\p{L}]' 1000)"
    heap_case '(*UCP) \w N times' "(*UCP)$(walkwork_rep '\w' 500)" "(*UCP)$(walkwork_rep '\w' 1000)"
else
    bad "[K260] heap_peak.c does not build: $(head -c 300 "$WORKDIR/heap.build")"
fi
walkwork_case varsel 'N variables' 500 "$(python3 -I -c 'print("".join("${v%d}" % i for i in range(500)), end="")')" "$(python3 -I -c 'print("".join("${v%d}" % i for i in range(1000)), end="")')" 3
WALK_ARGS="$K223_BIG --allow-code=c"
walkwork_case macros 'N named groups and a code block' 500 "$(python3 -I -c 'print("".join("(?<g%d>a)" % i for i in range(500)) + "(?C`c: return RX_PASS;`)", end="")')" "$(python3 -I -c 'print("".join("(?<g%d>a)" % i for i in range(1000)) + "(?C`c: return RX_PASS;`)", end="")')" 3
# K248: the emitted C of N code blocks on one line. steps = the pattern bytes read
# to place them (codepos) and the spaces written before them (codepad); the size
# check holds the file itself, whose blocks are otherwise all alike.
code_blocks() { walkwork_rep 'a(?C`c: return RX_PASS;`)' "$1"; }
walkwork_case codepos 'N code blocks on one line' 500 "$(code_blocks 500)" "$(code_blocks 1000)" 60
walkwork_case codepad 'N code blocks on one line' 500 "$(code_blocks 500)" "$(code_blocks 1000)" 60
k248=()
for n in 500 1000; do
    rm -f "$WORKDIR/k248.c"
    "$ROOT_DIR/scripts/watchdog" -l "k248 $n" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$PCREC" -p rx $WALK_ARGS -o "$WORKDIR/k248.c" --pattern "$(code_blocks "$n")" > /dev/null 2>&1 || :
    k248+=("$(grep -c '^static ptrdiff_t rx__code[0-9]*(const rx_ctx \*ctx)$' "$WORKDIR/k248.c")" "$(wc -c < "$WORKDIR/k248.c")")
done
if [ "${k248[0]}" = 500 ] && [ "${k248[2]}" = 1000 ] && [ $((10 * k248[3])) -le $((22 * k248[1])) ]; then
    ok "[K248] the emitted C of 500 and 1000 code blocks on one line: ${k248[1]} and ${k248[3]} bytes"
else
    bad "[K248] 500 and 1000 code blocks on one line: ${k248[0]:-0} and ${k248[2]:-0} functions, ${k248[1]:-0} and ${k248[3]:-0} bytes (over x2.2) — the padding adds up again"
fi
WALK_ARGS="$K223_BIG" WALK_RC=1 WALK_SAYS='lookbehind'
walkwork_case lbreads 'N groups referring to a name of N groups' 500 "$(lb_width 500)" "$(lb_width 1000)" 6
walkwork_case lbedges 'N groups referring to a name of N groups' 500 "$(lb_width 500)" "$(lb_width 1000)" 2
WALK_ARGS='--features all' WALK_RC= WALK_SAYS=
# n names, n numbered groups and n variables, each asked for 8 times, one record
# for each kind: an index is looked at once or more per ask, and a lookup that
# searches its list instead loses those looks (filling the index still counts
# one or two per entry, so the floor is 4).
subst_trace() {   # $1 n -> "KIND n steps" per record of that template
    local f="$WORKDIR/subst.$1" rc=0
    python3 -I -c 'import sys; print("".join(("${n%d}${!v%d}${%d}" % (i, i, i + 1)) * 8 for i in range(int(sys.argv[1]))), end="")' "$1" > "$f"
    PCREC_WALK_TRACE=1 "$ROOT_DIR/scripts/watchdog" -l "subst $1" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -p rx --features subst-extended --subst-file "$f" -o "$WORKDIR/subst.c" > "$f.log" 2>&1 || rc=$?   # [K37]
    [ "$rc" = 0 ] || { echo "rc$rc"; return; }
    awk -F'\t' '$1 == "WALKWORK" && $2 ~ /^subst/ { sub(/^n=/, "", $3); sub(/^steps=/, "", $4); print $2, $3, $4 }' "$f.log"
}
sbt1=$(subst_trace 500)
sbt2=$(subst_trace 1000)
for kind in substnames substnums substvars; do
    read -r sbn1 sbs1 <<< "$(awk -v k="$kind" '$1 == k { print $2, $3 }' <<< "$sbt1")"
    read -r sbn2 sbs2 <<< "$(awk -v k="$kind" '$1 == k { print $2, $3 }' <<< "$sbt2")"
    if [ "$sbn1" = 500 ] && [ "$sbn2" = 1000 ] && [ "$sbs1" -ge $((4 * sbn1)) ] && [ "$sbs2" -ge $((4 * sbn2)) ] && [ $((2 * sbs2)) -le $((5 * sbs1)) ]; then
        ok "[K223] $kind: a template's N entries, 8 asks each: $sbs1 -> $sbs2 steps over $sbn1 -> $sbn2"
    else
        bad "[K223] $kind: '$sbs1' -> '$sbs2' steps over '$sbn1' -> '$sbn2' (under 4 each, over x2.5, or no record: $(head -c 80 <<< "$sbt1")) — a list is read for each reference"
    fi
done
# `--list-callouts` finds every file's chain in one search beside the reach
# graph's own check, however many sites ask (S5302).
lc_records() {   # $1 n: n files with code that one pattern calls -> the reachwalk records of the listing
    local d rc=0; d="$(mktemp -d "$WORKDIR/lc.XXXXXX")"
    work_source sites "$1" "$d" > /dev/null
    PCREC_WALK_TRACE=1 "$ROOT_DIR/scripts/watchdog" -l "lc $1" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" --features all $K223_BIG --list-callouts "$d/e.rxt" > "$d/log" 2>&1 || rc=$?   # [K37]
    [ "$rc" = 0 ] || { echo "rc$rc"; return; }
    awk -F'\t' '$1 == "WALKWORK" && $2 == "reachwalk" { r++ } END { print r + 0 }' "$d/log"
}
# Blocks of the pattern alternating with calls of definitions that hold one: the
# listing goes by site, so its source changes at each, and it places them all in
# one read of each source, as the compile does. The listing compiles too, so it
# leaves two records; one says that it placed its blocks uncounted.
lc_alternate() {   # $1 n, $2 the output's arguments: "blocks steps records" of codepos, the steps of all records
    local f="$WORKDIR/lcalt.rxt" rc=0
    python3 -I -c 'import sys
n = int(sys.argv[1]); c = "(?C`c: return RX_PASS;`)"
print("target t = one\n\npattern %s\nname one\nfeatures all" % "".join("a%s(?&d%d)" % (c, i) for i in range(n)))
for i in range(n): print("\npattern b%s\nname d%d\nfeatures all" % (c, i))' "$1" > "$f"
    PCREC_WALK_TRACE=1 "$ROOT_DIR/scripts/watchdog" -l "lcalt $1" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" --features all --allow-code=c $K223_BIG "${@:2}" "$f" > "$f.log" 2>&1 || rc=$?   # [K37]
    [ "$rc" = 0 ] || { echo "rc$rc 0 0"; return; }
    awk -F'\t' '$1 == "WALKWORK" && $2 == "codepos" { sub(/^n=/, "", $3); sub(/^steps=/, "", $4); n = $3; s += $4; r++ } END { print n + 0, s + 0, r + 0 }' "$f.log"
}
for lca in "-o $WORKDIR/lcalt.c" --list-callouts; do
    lcr=1; [ "$lca" != --list-callouts ] || lcr=2
    read -r lcn1 lcs1 lcr1 <<< "$(lc_alternate 250 $lca)"
    read -r lcn2 lcs2 lcr2 <<< "$(lc_alternate 500 $lca)"
    if [ "$lcn1" = 500 ] && [ "$lcn2" = 1000 ] && [ "$lcr1$lcr2" = "$lcr$lcr" ] && [ "$lcs1" -ge 500 ] && [ $((2 * lcs2)) -le $((5 * lcs1)) ]; then
        ok "[K248] ${lca%% *}: blocks alternating with calls, 500 and 1000 of them placed in $lcs1 and $lcs2 bytes read"
    else
        bad "[K248] ${lca%% *}: blocks alternating with calls: $lcs1 and $lcs2 bytes read for $lcn1 and $lcn2 blocks in $lcr1 and $lcr2 records of $lcr (over x2.5, or the witness shrank) — a source is read again at each change"
    fi
done
lcr1="$(lc_records 20)"; lcr2="$(lc_records 40)"
if [ "$lcr1" = 2 ] && [ "$lcr2" = 2 ]; then
    ok "[K223] --list-callouts over 20 and 40 files with code: two searches each"
else
    bad "[K223] --list-callouts over 20 and 40 files with code: $lcr1 and $lcr2 searches, expected 2 — a search per site"
fi
# THE MEASUREMENT READER links without the trace, so its time is bounded from
# outside: one `--list-measurements` of a set with N cards, N cells and N rows
# derived from a cell (S5298). 0.1 s of CPU as it is, 14 s with a lookup that
# reads its table from the start. One form on every box: a hosted runner has no
# `perf`, and a second form for it had an input too small to fail.
meas_set() {   # $1 n $2 file
    python3 -I - "$1" "$2" "$ROOT_DIR/tests/knowledge" <<'PY'
import sys
n, p = int(sys.argv[1]), sys.argv[2]
sys.path.insert(0, sys.argv[3])
import ks_ref
cards = ["kit\tbeta\t1\tform\tratio\tx\t-\t5\t5\tr\t30000\t-\t-", "kit\tg\t1\tform\tratio\tx\t-\t5\t5\tr\t30000\t-\t-"]
rows = ["kit.beta.WALK\tratio\t1000000\t1\t1\t25\tmeasured\t-\t-\t-\t-\tunit"]
for i in range(n):
    cards.append("kit\tq%d\t1\tform\tratio\tx\t-\t5\t5\tr\t30000\t-\t-" % i)
    rows.append("kit.q%d.WALK\tratio\t1\t1\t1\t25\tmeasured\t-\t-\t-\t-\tr" % i)
    rows.append("kit.g.f%d\tratio\t1\t1\t1\t25\tderived\tinterp-log2\tc%07d\t-\t-\tr" % (i, n - 1))
head = dict(format="1", id="fx", rev="1", isa="fx", tier="scratch", composite="0", members="",
            unit_key="kit.beta.WALK", method="m", run="r", box="b", compiler="c", libc="",
            code_commit="1", counters="x", partial="0", rows=str(len(rows)), values_digest="0" * 16)
head["class"] = "fx/x"
text = "#section header\n#key\tvalue\n" + "".join("%s\t%s\n" % kv for kv in head.items())
text += "#section cards\n#owner\tquantity\tver\tdims\tunit\tsubject\tlengths\tlaunches\trounds\taa_rule\tgate_e6\tenv\tdeps\n" + "\n".join(cards) + "\n"
text += "#section rows\n#key\tunit\tvalue_e6\tabs_ns_e6\tnoise_e6\tn\tstatus\tderivation\tinputs\tdeps\ttags\tsource\n" + "\n".join(rows) + "\n"
text += "#section cells\n#cell\tgroup\tarm\tlength\tlaunch\tround\tns_e6\n" + "".join("c%07d\tg%d\ta\t64\t1\t25\t1\n" % (i, i) for i in range(n))
open(p, "w").write(text)
d = ks_ref.digest(ks_ref.load(p))   # read before the file is reopened
open(p, "w").write(text.replace("0" * 16, d))
PY
}
meas_set 48000 "$WORKDIR/meas.48000"
rc=0
"$ROOT_DIR/scripts/watchdog" -l "meas 48000" -s "$K7_SECS" -c 2 -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$PCREC" "--list-measurements=$WORKDIR/meas.48000" > "$WORKDIR/meas.log" 2>&1 || rc=$?
if [ "$rc" = 0 ]; then ok "[K223] a measurement set of 48000 cards, cells and derived rows loads within 2 s of CPU"
else bad "[K223] a measurement set of 48000 cards, cells and derived rows: rc=$rc within 2 s of CPU — a lookup reads its table for each row"; fi
# The rules the resolution keeps, each against what it gave before the index:
# the nesting limit of `config ... from`,
# binding order and delivered slots, and the three refusals of a name.
compose_answer() {   # $1 label, $2 source text, $3 a line the output (diagnostics, or the .c) must hold
    printf '%b' "$2" > "$WORKDIR/compose.rxt"
    mkdir -p "$WORKDIR/compose.d"; : > "$WORKDIR/compose.d/t.c"
    compose_build "$WORKDIR/compose.rxt" || :
    if cat "$WORKDIR/compose.log" "$WORKDIR/compose.d/t.c" 2>/dev/null | grep -qF -- "$3"; then
        ok "[K213] $1"
    else
        bad "[K213] $1: no '$3' (first line: $(head -1 "$WORKDIR/compose.log"))"
    fi
}
cfg_chain() {   # $1 n: n configs, each from the one before, the base declared first
    local i
    printf 'config c0\\n  flags i\\n\\n'
    for ((i = 1; i < $1; i++)); do printf 'config c%d from c%d\\n  flags i\\n\\n' "$i" $((i - 1)); done
    printf 'target t = d\\n\\npattern a\\nname d\\n'
}
# Base first, each config is walked before the ones above it, so the depth is
# only seen through the memo's own record of it (S5077).
compose_answer 'configs nested 65 deep, base first, are refused' "$(cfg_chain 65)" "from' nests more than 64 deep"
compose_answer 'configs nested 64 deep build' "$(cfg_chain 64)" 't_search('
ORD='target t = m\n\npattern (?&s=b_one)(?&u=a)\nname m\n\npattern (?<y>p)(z)\\2(?&a)\nname b-one\nexport y\n\npattern (?<x>q)(?&c)\nname a\nexport x\n\npattern (r)\\1\nname c\n'
# b-one is bound first (wrapper 1), so its unnamed `(z)` is hidden group 3; bound
# after `a` it would be 5. The two rows below follow the SITES, not the binding.
compose_answer 'binding order: the leftmost name first' "$ORD" 'if (slot_values[T_SLOT_GROUP3_START] != PCREC_UNSET) {'
compose_answer 'delivered slots, first site' "$ORD" '{ "s.y", 8, 8, "b-one" },'
compose_answer 'delivered slots, second site' "$ORD" '{ "u.x", 9, 9, "a" },'
compose_answer 'one identifier, two definitions: the first two, in file order' \
    'target t = m\n\npattern (?&x_y)\nname m\n\npattern a\nname x-y\n\npattern b\nname x_y\n\npattern c\nname x.y\n' \
    "(?&x_y) names 'x_y', which two definitions derive: 'x-y'"
compose_answer 'a duplicate block name names the first' \
    'target t = d\n\npattern a\nname d\n\npattern b\nname d\n' "duplicate block name 'd' (already named on line 3)"
compose_answer 'an unknown name, the leftmost' \
    'target t = m\n\npattern (?&d)(?&no1)(?&no2)\nname m\n\npattern a\nname d\n' "named 'no1'"
fi   # group possess

# ---------------------------------------------------------------------------
# Section 1e — [VLOOKBEHIND] stage 2's two compile-time growth witnesses
# (review r146 COMPLEXITY-6 and COMPLEXITY-4, lane vlbfix 2026-12-02; the
# owner's standard, 2026-11-13: "It should be microseconds or at least under a
# second"). Each is timed under ONE budget, VLBGROW_CPU (default 1 s):
#
#   lb N     `(a)` + `(?<=\1)y` x N + `(?<=\1+)z`: N deferred lookbehinds and a
#            refusing tail, so the compile stops at `pcrec_postresolve` and
#            the time is the front half alone. The pending lookbehinds were
#            insertion-sorted (quadratic: the visit meets them right to left);
#            one driver now sorts once. N = 32000 is the ruled cell; 64000 is
#            the one the pre-fix binary fails on this box (measured on the
#            dev box: pre-fix 0.41 s / 1.83 s, fixed 0.05 s / 0.34 s).
#   cg N     `--count-groups` on `(a)((?1))((?2))...((?N))x`, NO lookbehind:
#            the describe route built the call graph's n x n arrays (K164)
#            for every pattern. It now stops before the graph when no
#            lookbehind is deferred (compile_driver's header has the proof).
#            Pre-fix 0.30 s / 1.6 s (723 MB) at 6000 / 12000; fixed 0.00 s.
#
# Both must also still REFUSE / COUNT as before (the answer is checked, so a
# witness that stopped reaching its site is red, [MECH-REACH]). The pattern
# goes through a file: lb 64000 is 512 KB, past one argv string's limit.
# It is past the emitted-code limit too, which refuses it unparsed (limits.md
# 8.1p5), so the lb arm lifts the size limits to reach the site it times.
# ---------------------------------------------------------------------------
VLBGROW_CPU="${VLBGROW_CPU:-1}"
if group vlookbehind "[VLOOKBEHIND] r146 COMPILE-TIME GROWTH WITNESSES (CPU budget ${VLBGROW_CPU}s per compile)"; then
vlbgrow_case() {   # $1 lb|cg, $2 N
    local kind="$1" n="$2" f="$WORKDIR/vlbgrow.$1.$2" log rc want
    if [ "$kind" = lb ]; then
        python3 -I -c 'import sys; n=int(sys.argv[1]); sys.stdout.write("pattern (a)" + "(?<=\\1)y" * n + "(?<=\\1+)z\nfeatures all\n")' "$n" > "$f.rxt"
        want="every alternative of a lookbehind must have a bounded length (this one is unbounded) (pattern offset $((3 + 8 * n)))"
        log="$("$ROOT_DIR/scripts/watchdog" -l "vlbgrow lb $n" -s "$K7_SECS" -c "$VLBGROW_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -p rx --max-emit-code-bytes=4000000 --max-emit-bytes=4000000 -o "$WORKDIR/vlbgrow.c" "$f.rxt" 2>&1)"   # [K37]: the wrapper IS the bound, on ONE line with the binary
        rc=$?
        [ "$rc" -eq 1 ] && case "$log" in *"$want"*) rc=0 ;; esac
    else
        python3 -I -c 'import sys; n=int(sys.argv[1]); sys.stdout.write("(a)" + "".join("((?%d))" % (i + 1) for i in range(n)) + "x")' "$n" > "$f.txt"
        want="$((n + 1))"
        log="$("$ROOT_DIR/scripts/watchdog" -l "vlbgrow cg $n" -s "$K7_SECS" -c "$VLBGROW_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" --features all --count-groups --pattern "$(cat "$f.txt")" 2>&1)"   # [K37]
        rc=$?
        [ "$rc" -eq 0 ] && [ "$log" != "$want" ] && rc=1
    fi
    case $rc in
        0)   ok "[VLBGROW] $kind $n answers as before within ${VLBGROW_CPU}s of CPU" ;;
        123) if load_guard_tripped; then
                 inc "[VLBGROW] $kind $n EXCEEDED ${VLBGROW_CPU}s of CPU, but the box is too contended for that to mean anything (ratio $(load_guard_ratio) > $LOAD_GUARD_RATIO) — solo re-run owed"
             else
                 bad "[VLBGROW] $kind $n EXCEEDED ${VLBGROW_CPU}s of CPU — the pending-lookbehind sort (lb) or the describe route's early stop (cg) has regressed (review r146)"
             fi ;;
        124) if load_guard_tripped; then
                 inc "[VLBGROW] $kind $n EXCEEDED ${K7_SECS}s of wall time, but the box is too contended for that to mean anything (ratio $(load_guard_ratio) > $LOAD_GUARD_RATIO) — solo re-run owed"
             else
                 bad "[VLBGROW] $kind $n EXCEEDED ${K7_SECS}s of wall time (stuck, not working)"
             fi ;;
        122) bad "[VLBGROW] $kind $n EXCEEDED $K7_MEM of memory — the describe route is building the call graph's n x n arrays again (cg), or the front half grew (lb)" ;;
        *)   bad "[VLBGROW] $kind $n no longer answers as before (want: $want): $(printf '%s' "$log" | head -1 | cut -c1-300)" ;;
    esac
}
vlbgrow_case lb 32000
vlbgrow_case lb 64000
vlbgrow_case cg 6000
vlbgrow_case cg 12000
fi   # group vlookbehind

echo

# ---------------------------------------------------------------------------
# Section 1g — K197, K198: THE ALTERNATION OWNER'S OWN COST (src/opt/altnf.c;
# review r274 GROWTH-2 and GROWTH-3, lane altbound 2026-12-22; review r283,
# lane altboundfix the same day). Dev box figures.
#
# COST, one memory ceiling each and a CPU stop against a runaway; `stair` and
# `mstair` are judged by a COUNT besides (COUNTS OF WORK, below):
#   stair   `a`*i `xy` `b`*(600-i-2), i = 0..598 (359,998 bytes): prefix
#           factoring goes one letter deeper per level. 2,506 MB and 27 s when
#           every level built each branch's rest as a tree; with the rests as
#           windows on one array 222 MB and 1.1 s for the whole compile.
#   mstair  its mirror behind alternating first letters, which only the SUFFIX
#           rule splits: 2,677 MB and 27 s, then 222 MB and 0.5 s.
#   widths  60,000 four-letter words beside 600 longer widths of TWO branches
#           each (a width with one branch gets no pass, so it would hide the
#           defect): 2.6 G instructions with a pass that reads its own width,
#           117 G with one that reads the whole list.
#   rounds  200 forced rounds of the procedure beside one branch of 200,000
#           letters: 724 MB when every merge took new tables by width, 97 MB
#           with one pair kept.
# They must still be REFUSED BY THE VM'S NODE LIMIT: they stop right after the
# pass under test, and a witness another limit answers first no longer reaches
# it ([MECH-REACH]). The ceiling is this section's own: at K7_MEM's 512 MB a
# build that copies the arrays at every split (464 MB) passed (r283 F6).
#
# These four lines bound COST only: a merge that gives up at once passes them,
# and so does one that compiles. The fold lines below must stay beside them.
#
# COUNT, no clock: the branches the merge LEFT, read off the frame stamp. The
# first five are patterns main compiled before the merge's reads were charged;
# they vary each constant of the cascade, because a price fitted to one of them
# refused the next (review r287 F1). Units spent, of 1,000,000:
#   cascade  N rectangles `[a-b][c-d]`, each folding only after the one before
#            it did: a sweep per two folds. 82,000.
#   front    the same with two fixed letters in front. 142,000.
#   front60  the same with 60: the dearest of them, 667,000. It is what holds
#            the price; at 256 reads a unit it is given up.
#   wcascade 450 rectangles at each of 30 widths; one branch per width is left.
#            96,000.
#   dead     5,000 rectangles beside 100,000 duplicates and a pair of another
#            width that cannot fold: the whole list is counted twice a sweep.
#            197,000; over the bound if that count is priced as reads.
#   samekey  256 words with ONE 64-bit key, found by search: 32,000 false
#            matches, which differ early.
#   lowkey   4,096 words whose key hashes agree in their low 32 bits: a 32-bit
#            key, or a bucket that is the key's low bits, spends the bound on
#            them.
#   clskey   2,048 words over two code points whose class hashes agree in their
#            low 32 bits: the same, one level down.
#   nokey    a cascade of 8,000 beside 150 long branches of one width, no two of
#            them with one key: read again in every sweep they spend the bound.
#   drag     a cascade of 12,000 beside two branches of N letters that share a
#            key and can never fold, so every sweep reads them at every
#            position: 550 million reads, over what PCREC_MAX_ALTNF_WORK buys.
#            It must give up. The one slow line here, about 6 s of CPU: half a
#            billion reads take 2.5 s whatever the witness.
#   bucket   8,190 classes that share one bucket of a hash table with the class
#            `a`, then `|a` 62,000 times (altnf_bucket.c). It compiles; when the
#            classes stood in such a table the walks spent the limit before one
#            branch was compared (review r297 F1).
#
# THE CPU STOP (ALTNF_CPU) IS NOT THE MEASURE OF K197. At 4 s it went red on a
# slow cloud machine with nothing wrong (stair 600, 9.6 G instructions on the
# dev box either way, 2026-12-29). It stays at 8 s because two faults have no
# counter and only a runaway shows them: a branch key hashed position by
# position in every pass (S4815: 29 s on stair against 1.0, dev box), and a
# pass that reads branches of other widths (S4816: 11 s on widths against 0.4).
#
# COUNTS OF WORK, no clock. Under PCREC_WALK_TRACE each merge call prints
# `WALKWORK <what> n=.. steps=..` lines (altnf.c anf_trace). EVERY BOUND BELOW IS
# COMPUTED FROM THE PATTERN'S PARAMETERS, never from another count of the same
# run: two counts of the code under test rise together (review r297 F4). Each
# line has a floor, which shows that the witness reached the merge call. On stair
# and mstair it does not show that a factoring rule ran, for letters are counted as
# they enter; the STAMP line below does, at 200 branches (review r417 A1).
#   stair,   K197. `classeq`: the intervals hashed or compared as classes enter
#   mstair   the call, about 2 for each letter of the text, once. A split that
#            builds its rests or heads again as trees reads every letter at
#            every level: 59 times as many at the depth bound (S4813, S4814),
#            as does a split that only looks its classes up again (S5900). Over
#            3 a letter is red. A rebuild that asks for no class record is not
#            counted; the memory ceiling is what sees one that copies.
#   cube     K203. 32 branches of N classes of 38 intervals but for the last five
#            letters, all combinations of `a` and `c`, with a blocker between
#            every two, beside a cascade of 300 that keeps the sweeps coming (two
#            folds a sweep, so 150). In each sweep the 80 pairs that differ in
#            one position are compared and none folds. `classeq`: 2 steps an
#            interval (hashed, then confirmed against the class's record),
#            thousands when branches are compared interval by interval (S4934) or
#            ask for the record at each comparison (S4984). `branchcmp`: the
#            positions stepped over, 80 x 150 x (N + 5). It counts what goes
#            through anf_cls_eq, anf_cls_of and anf_key_confirm, so not a
#            comparison written another way.
#   dup      F2 of r297. A fold makes the last of four branches of N letters equal
#            to the first and a blocker keeps the two apart. Dropped where they
#            meet: about 2 N positions in all. Kept, they meet at every position
#            of every sweep, over 50 N^2 beside this cascade (S4983).
#   bucket   again: the records a lookup walks past, about 7 (S4981: a chain).
#   letters  K211. N one-letter branches two code points apart fold into one class
#            of N intervals. `classeq`: each letter hashed as it enters and
#            the class once as the pass ends, 2 N (a new record is not
#            confirmed); N^2 when every fold hashes it (S5023).
#            `classfold`: the intervals the folds copied, N, which counts what
#            anf_grow and anf_fold say they copy and nothing else. So the class
#            is compiled at 16,000 under a memory ceiling too: 30 MB, and 1,443
#            when a fold copies the list (S5022).
#   heads    an alternation of N branches that cannot fold stands between two that
#            can, so its head is asked for: `headjoin`, the intervals of the
#            unions, N log2 N; N^2 / 2 when the branches are united one by one
#            (S5028).
#   clash    two classes with one 64-bit hash, the second N times over: each
#            lookup of it reads the first one's list in vain and is charged for
#            that. The work of two sizes is compared, which leaves out what does
#            not depend on N (S4982).
#
# lowkey, clskey and samekey are built on a copy of altnf.c's hash; with another
# hash they just fold, so altnf_hash_copy checks the copy first. So are bucket,
# clash, and the two K203 blocks of tests/altcls/altnf_rules.rxt, whose collision
# is also counted below, in the compiler itself.
#
# STAMP: 200 branches of the stair, 40 KB, factored to the depth bound. A read
# priced at a whole unit gives this one up (FACTORED 9 for 65, r283 F7).
# ---------------------------------------------------------------------------
ALTNF_CPU="${ALTNF_CPU:-8}"
ALTNF_MEM="${ALTNF_MEM:-320m}"
ALTNF_LETTERS_MEM="${ALTNF_LETTERS_MEM:-128m}"
if group altnf "[K197]/[K198] THE ALTERNATION OWNER'S COST (memory $ALTNF_MEM and a ${ALTNF_CPU}s CPU stop per compile; counts of work)"; then
altnf_pat() {   # $1 kind, $2 N: the pattern on stdout
    if [ "$1" = bucket ]; then "$TIMEOUT_BIN" 60 "$WORKDIR/altnf_bucket" "$2" 62000; return; fi
    python3 -I - "$1" "$2" <<'PY'
import itertools, sys
kind, n = sys.argv[1], int(sys.argv[2])
az = "abcdefghijklmnopqrstuvwxyz"
Q = (1 << 64) - 1
def cls(c):        # anf_cls_hash of one code point
    h = 0xcbf29ce484222325
    for _ in range(2): h = (h ^ c) * 0x100000001b3 & Q
    return h ^ 1
def mix(h, i):     # anf_mix
    x = h + (i + 1) * 0x9e3779b97f4a7c15 & Q
    x = (x ^ x >> 30) * 0xbf58476d1ce4e5b9 & Q
    x = (x ^ x >> 27) * 0x94d049bb133111eb & Q
    return x ^ x >> 31
def cascade(n):
    r = lambda lo, hi: "[%c-%c]" % (0x20000 + lo, 0x20000 + hi) if hi > lo else chr(0x20000 + lo)
    b, x, y = [r(0, 0) * 2], 1, 1
    for i in range(n - 1):
        if i % 2 == 0: b.append(r(x, x) + r(0, y - 1)); x += 1
        else: b.append(r(0, x - 1) + r(y, y)); y += 1
    return b
def product(blocks):
    return ["".join(w) for w in itertools.product(*blocks)]
if kind == "stair":
    b = ["a" * i + "xy" + "b" * (n - i - 2) for i in range(n - 1)]
elif kind == "mstair":
    b = ["cd"[i % 2] + "b" * (n - i - 2) + "xy" + "a" * i for i in range(n - 1)]
elif kind == "widths":
    b = [az[i % 26] + az[i // 26 % 26] + az[i // 676 % 26] + az[i // 17576 % 26] for i in range(n)]
    b += [c * (5 + j) for j in range(600) for c in "yz"]
elif kind == "rounds":   # each round's suffix run enables the next round's prefix run
    c = lambda i: chr(0x20000 + i)
    t, b = ["p+"], [c(0) + "p+", c(1) + "p+"]
    for k in range(1, n):
        u = "pqrs"[k % 4] + "+"
        t.append(u)
        b += ["[%s-%s]%s" % (c(0), c(k), u), c(k + 1) + "(?:" + "|".join(t) + ")"]
    b.append("z" * 200000)
elif kind == "drag":
    b = cascade(12000) + ["Q" * n + "y", "Q*", "Q" * n + "x"]
elif kind == "clskey":   # n = 2^k
    b = ["q" * 300 + w for w in product(["\U00020124\U000202da"] * (n.bit_length() - 1))]
elif kind == "lowkey":   # n = 2^k: per block of four letters, two spellings of one low half
    H, blocks = [cls(ord(c)) for c in az], []
    for q in range(n.bit_length() - 1):
        t, seen = [[mix(h, 4 * q + i) & 0xffffffff for h in H] for i in range(4)], {}
        for w in itertools.product(range(26), repeat=4):
            s = sum(t[i][w[i]] for i in range(4)) & 0xffffffff
            o = seen.setdefault(s, w)
            if sum(x != y for x, y in zip(o, w)) > 1: break
        else: sys.exit("no pair")
        blocks.append(["".join(az[x] for x in v) for v in (o, w)])
    b = product(blocks)
elif kind == "samekey":   # n = 2^k: per block of four characters, two spellings with ONE 64-bit sum
    pairs = [   # found by a birthday search over 0x20000..0x3ffff, about 0.3 s a block
        ((0x223ad, 0x3caec, 0x3ed5b, 0x36da0), (0x274dd, 0x37137, 0x3b0cc, 0x2e91f)),
        ((0x212b3, 0x2ef6b, 0x36e51, 0x36992), (0x2d85c, 0x38472, 0x326fd, 0x35c34)),
        ((0x20e33, 0x31ef2, 0x2e655, 0x327c1), (0x22fef, 0x3086a, 0x3fc63, 0x33d03)),
        ((0x20233, 0x3b310, 0x2dc24, 0x220e6), (0x34f66, 0x2c92d, 0x2ba34, 0x2f44d)),
        ((0x21ecf, 0x3197a, 0x2a0cd, 0x31977), (0x3e96a, 0x2fd39, 0x3a937, 0x207b4)),
        ((0x28db9, 0x3dfd6, 0x232c0, 0x32ee6), (0x3dd5b, 0x26609, 0x2d244, 0x38e81)),
        ((0x212f6, 0x3ab12, 0x25d38, 0x3ae64), (0x3c6b3, 0x3ecd3, 0x36bcc, 0x283d2)),
        ((0x202a0, 0x28104, 0x32faa, 0x21d88), (0x37085, 0x27525, 0x38866, 0x3ff46)),
    ]
    b = product([["".join(map(chr, v)) for v in p] for p in pairs[:n.bit_length() - 1]])
elif kind == "cube":
    b = cascade(300) + [x for w in itertools.product("ac", repeat=5) for x in ("[02468:<>@BDFHJLNPRTVXZ`bdfhjlnprtvxz|~]" * n + "".join(w), "[a-z]*")]
elif kind == "dup":
    b = cascade(100) + ["Q" * n + "x", "Q" * n + "y", "Q*", "Q" * n + "[xy]"]
elif kind == "letters":
    b = [chr(0x20000 + 2 * i) for i in range(n)]
elif kind == "heads":
    b = ["az", "(?:" + "|".join(chr(0x20000 + 2 * i) + "x*" + chr(0x30000 + i) for i in range(n)) + ")y", "bz"]
elif kind == "clash":
    b = ["[\u4e6b-\u4e6d\u5fd4]" + "[\u4e6b-\u4e6c\u5fd6-\U00057abb]" * n, "z"]
elif kind == "front":
    b = ["qq" + x for x in cascade(n)]
elif kind == "front60":
    b = ["q" * 60 + x for x in cascade(n)]
elif kind == "dead":
    b = cascade(5000) + ["abcy", "acby"] + ["ZZ"] * n + ["[a-w]*", "abcz", "acbz"]
elif kind == "wcascade":
    b = ["q" * w + x for w in range(30) for x in cascade(n)]
elif kind == "nokey":
    b = cascade(n) + ["Q" * 1000 + chr(0x30000 + i) + chr(0x31000 + i) for i in range(150)]
else:
    b = cascade(n)
sys.stdout.buffer.write("|".join(b).encode())
PY
}
altnf_rxt() { printf 'pattern '; altnf_pat "$1" "$2"; printf '\n'; }   # the same as a .rxt source
altnf_cost() {   # $1 kind, $2 N, $3 what a red means
    local f="$WORKDIR/altnf.$1.$2" log rc
    altnf_rxt "$1" "$2" > "$f.rxt"
    PCREC_WALK_TRACE=1 "$ROOT_DIR/scripts/watchdog" -l "altnf $1 $2" -s "$K7_SECS" -c "$ALTNF_CPU" -m "$ALTNF_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -e utf8 --engine=vm --max-emit-code-bytes=4000000 -p rx -o "$f.c" "$f.rxt" > "$f.log" 2>&1   # [K37]: the wrapper IS the bound, on ONE line with the binary
    rc=$?
    log="$(grep -v '^WALKWORK' "$f.log")"
    [ "$rc" -eq 1 ] && case "$log" in *"pattern too large (VM exceeds "*" emitted nodes)"*) rc=0 ;; esac
    case $rc in
        0)   ok "[ALTNF] $1 $2 is refused by the VM's node limit within ${ALTNF_CPU}s of CPU and $ALTNF_MEM" ;;
        123) if load_guard_tripped; then
                 inc "[ALTNF] $1 $2 EXCEEDED ${ALTNF_CPU}s of CPU, but the box is too contended for that to mean anything (ratio $(load_guard_ratio) > $LOAD_GUARD_RATIO) — solo re-run owed"
             else
                 bad "[ALTNF] $1 $2 EXCEEDED ${ALTNF_CPU}s of CPU — $3"
             fi ;;
        124) if load_guard_tripped; then
                 inc "[ALTNF] $1 $2 EXCEEDED ${K7_SECS}s of wall time, but the box is too contended for that to mean anything (ratio $(load_guard_ratio) > $LOAD_GUARD_RATIO) — solo re-run owed"
             else
                 bad "[ALTNF] $1 $2 EXCEEDED ${K7_SECS}s of wall time (stuck, not working)"
             fi ;;
        122) bad "[ALTNF] $1 $2 EXCEEDED $ALTNF_MEM of memory — $3" ;;
        *)   bad "[ALTNF] $1 $2 is no longer refused by the VM's node limit (rc $rc): $(printf '%s' "$log" | head -1 | cut -c1-300)" ;;
    esac
}
altnf_left() {   # $1 kind, $2 N, $3 the CPU budget (default K7_CPU): the branches the merge left, read off the frame stamp (one frame a branch, capped at 2,048; 0 = no alternation), or "?" when it did not compile; the emitted-size limits are lifted, so what is left is counted however much it is
    local f="$WORKDIR/altnf.$1.$2"
    altnf_rxt "$1" "$2" > "$f.rxt"
    "$ROOT_DIR/scripts/watchdog" -l "altnf $1 $2" -s "$K7_SECS" -c "${3:-$K7_CPU}" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -e utf8 --engine=vm --max-emit-code-bytes=4000000 --max-emit-bytes=8000000 -p rx -o "$f.c" "$f.rxt" >/dev/null 2>&1 || { echo "?"; return; }   # [K37]
    sed -n 's/^#define RX_FAST_FRAMES \([0-9]*\)$/\1/p' "$f.c" | grep . || echo "?"
}
altnf_folds() {   # $1 kind, $2 N, $3 the branches a finished merge leaves (1: the list is one branch), $4 what a red means, $5 the CPU stop (default K7_CPU)
    local left; left="$(altnf_left "$1" "$2" "${5:-}")"
    if [ "$left" = "$3" ]; then ok "[ALTNF] $1 $2 folds to $3, inside the work limit"
    else bad "[ALTNF] $1 $2 leaves '$left' branches, expected $3 ('?' = it did not compile) — $4"; fi
}
# These witnesses are built for altnf.c's hash; with another hash they fold, or
# share nothing, and say nothing.
altnf_hash_copy() {
    local e
    for e in 'AnfKey h = 0xcbf29ce484222325u;' 'iv[i].lo) * 0x100000001b3u;' 'iv[i].hi) * 0x100000001b3u;' \
             'h + ((AnfKey)i + 1) * 0x9e3779b97f4a7c15u;' '(x ^ (x >> 30)) * 0xbf58476d1ce4e5b9u;' '(x ^ (x >> 27)) * 0x94d049bb133111ebu;' \
             '(k ^ (k >> 32)) * 0x9e3779b97f4a7c15u;' '(unsigned)(anf_spread(k) >> 32) & mask;'; do
        grep -qF -- "$e" "$ROOT_DIR/src/opt/altnf.c" || { bad "[ALTNF] src/opt/altnf.c no longer hashes with '$e': these witnesses are stale, rebuild them for the new hash: lowkey, clskey, samekey and clash in altnf_pat, altnf_bucket.c, and the two K203 blocks of tests/altcls/altnf_rules.rxt (altnf_rules_gen.py) (reviews r287 F7a, r297 F7)"; return; }
    done
    ok "[ALTNF] the generator's copy of the branch hash is altnf.c's"
}
altnf_hash_copy
$CC -O2 -Wall -Wextra -o "$WORKDIR/altnf_bucket" "$SCRIPT_DIR/altnf_bucket.c" || bad "[ALTNF] altnf_bucket.c does not build"
altnf_cost stair 600 "each level of the factoring builds, copies or hashes every branch again (K197)"
altnf_cost mstair 600 "each level of the suffix rule builds, copies or hashes every branch again (K197)"
altnf_cost widths 60000 "a merge pass reads branches of other widths (K198)"
altnf_cost rounds 200 "each round's merge takes new tables by width (review r283 F4)"
altnf_folds cascade 8000 1 "the price of a read (ANF_READS_PER_UNIT) gives up a pattern that compiles in 0.5 s (review r283 F1)"
altnf_folds front 7600 1 "the price of a read gives up a cascade with two letters in front that compiles in 0.8 s (review r287 F1)"
altnf_folds wcascade 450 30 "the price of a read gives up a cascade spread over 30 widths (review r287 F1)"
altnf_folds front60 4288 1 "the price of a read gives up a cascade with 60 letters in front that compiles in 3 s (review r287 F1)" 30   # 22.7 G instructions, over twice stair's: 10 s is too near on a slow cloud machine (review r417 C1)
altnf_folds dead 100000 5 "the count of the whole list per width is priced as hashed reads (review r287 F1)"
altnf_folds samekey 256 1 "a false match is charged more than its comparison read (review r287 F2)"
altnf_folds lowkey 4096 1 "the key, or the bucket it picks, is decided by half its bits (review r283 F3)"
altnf_folds clskey 2048 1 "two code points share a class hash and the merge spends its bound on them (review r283 F3)"
altnf_folds nokey 8000 2 "a width that met no two equal keys stays in the sweeps (review r287 F7b)"
altnf_folds bucket 8190 1 "classes that share a bucket spend the work limit before a branch is read (review r297 F1)"
altnf_walk() {   # $1 kind, $2 N (or $3, a .rxt file): compiles it and keeps the WALKWORK lines in altnf.$1.$2.log; the size limits stand, so most are refused after the merge
    local f="$WORKDIR/altnf.$1.$2"
    if [ -n "${3:-}" ]; then cp "$3" "$f.rxt"; else altnf_rxt "$1" "$2" > "$f.rxt"; fi
    PCREC_WALK_TRACE=1 "$ROOT_DIR/scripts/watchdog" -l "altnf $1 $2" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -e utf8 --engine=vm -p rx -o "$f.c" "$f.rxt" > "$f.log" 2>&1   # [K37]
}
altnf_steps() {   # $1 kind, $2 N, $3 walk: the steps of the first record, which is the outermost alternation's, or with PICK=max the most a record shows (an alternation in a branch prints first); -1 when there is none
    awk -F'\t' -v w="$3" -v pick="${PICK:-first}" '$1 == "WALKWORK" && $2 == w { sub(/^steps=/, "", $4); if (!f || (pick == "max" && $4 + 0 > m)) m = $4 + 0; f = 1 } END { if (f) printf "%d\n", m; else print -1 }' "$WORKDIR/altnf.$1.$2.log"
}
altnf_within() {   # $1 kind, $2 N, $3 walk, $4 floor, $5 ceiling (both from the pattern), $6 what over the ceiling means
    local s; s="$(altnf_steps "$1" "$2" "$3")"
    if [ "$s" -lt "$4" ]; then bad "[ALTNF] $1 $2: $s steps of $3, expected at least $4 - the witness stopped reaching the merge"
    elif [ "$s" -gt "$5" ]; then bad "[ALTNF] $1 $2: $s steps of $3, over $5 - $6"
    else ok "[ALTNF] $1 $2: $s steps of $3, inside $4 to $5"; fi
}
# K197, from the logs the cost lines above kept. 599 branches: of 600 letters in
# stair, of 601 in mstair, one class of one interval for each letter.
for k in "stair 600" "mstair 601"; do
    set -- $k
    letters=$((599 * $2))
    altnf_within "$1" 600 classeq $letters $((3 * letters)) "the factoring builds or hashes every branch again at each level (K197)"
done
for n in 30 60; do
    altnf_walk cube $n
    ivs=$((32 * (38 * n + 5) + 32 + 2 * 300))   # the intervals the text holds
    altnf_within cube $n classeq $((2 * 32 * 38 * n)) $((3 * ivs)) "equal classes are compared interval by interval again (K203)"
    altnf_within cube $n branchcmp $((80 * 150 * (n + 5))) $((2 * 80 * 150 * (n + 5))) "branches that cannot fold are compared more than once a sweep"
done
for n in 2000 4000; do
    altnf_walk dup $n
    altnf_within dup $n branchcmp $((2 * n)) $((4 * n)) "a branch that a fold made equal to an earlier one is kept, and compared whole at every position (review r297 F2)"
done
altnf_walk letters 4000
altnf_within letters 4000 classeq 4000 $((4 * 4000)) "a class is hashed at every fold that widens it, not once a pass (K211)"
altnf_within letters 4000 classfold $((4000 - 1)) $((2 * 4000)) "a fold copies the list of the class it widens (K211)"
altnf_walk heads 2000
PICK=max altnf_within heads 2000 headjoin 2000 $((2 * 11 * 2000)) "an alternation's head keeps a copy of the growing class for each branch (K211)"
altnf_rxt letters 16000 > "$WORKDIR/altnf.letters.rxt"
"$ROOT_DIR/scripts/watchdog" -l "altnf letters 16000" -s "$K7_SECS" -c "$K7_CPU" -m "$ALTNF_LETTERS_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -e utf8 -p rx -o "$WORKDIR/altnf.letters.c" "$WORKDIR/altnf.letters.rxt" >/dev/null 2>&1   # [K37]
rc=$?
case $rc in
    0)   ok "[ALTNF] letters 16000 compiles in $ALTNF_LETTERS_MEM" ;;
    122) bad "[ALTNF] letters 16000 EXCEEDED $ALTNF_LETTERS_MEM of memory: every fold keeps a copy of the class it widens (K211)" ;;
    *)   bad "[ALTNF] letters 16000 does not compile (rc $rc)" ;;
esac
altnf_walk bucket 8190
altnf_within bucket 8190 classfind $((8190 + 62000)) $((16 * (8190 + 62000))) "a lookup walks past the records of other hashes (review r297 F5)"
altnf_walk clash 1024; altnf_walk clash 4096
lo="$(altnf_steps clash 1024 altnfwork)"; hi="$(altnf_steps clash 4096 altnfwork)"
if [ "$lo" -lt 0 ] || [ "$hi" -lt 0 ]; then bad "[ALTNF] clash: no altnfwork record ('$lo', '$hi') - the witness stopped reaching the merge"
elif [ $((hi - lo)) -ge $(((4096 - 1024) / 512)) ]; then ok "[ALTNF] clash: 3,072 more false matches of a class hash cost $((hi - lo)) more units"
else bad "[ALTNF] clash: 3,072 more false matches of a class hash cost $((hi - lo)) more units, expected at least $(((4096 - 1024) / 512)) - they are not charged to PCREC_MAX_ALTNF_WORK (review r297 F5), or the two classes no longer share a hash"; fi
awk '/^# K203:/ { k = 1 } k && /^pattern / { print; k = 0 }' "$ROOT_DIR/tests/altcls/altnf_rules.rxt" > "$WORKDIR/altnf.k203"
n=0
while IFS= read -r line; do
    n=$((n + 1)); printf '%s\n' "$line" > "$WORKDIR/altnf.k203.one"
    altnf_walk k203 $n "$WORKDIR/altnf.k203.one"
    s="$(altnf_steps k203 $n classclash)"
    if [ "$s" -ge 1 ]; then ok "[ALTNF] K203 block $n of altnf_rules.rxt: its two classes share a hash"
    else bad "[ALTNF] K203 block $n of tests/altcls/altnf_rules.rxt: $s false matches of a class hash, expected at least 1 - its two classes no longer share a hash and the block tests nothing: rebuild it in altnf_rules_gen.py (review r297 F7)"; fi
done < "$WORKDIR/altnf.k203"
[ "$n" = 2 ] || bad "[ALTNF] tests/altcls/altnf_rules.rxt holds $n K203 blocks, expected 2"
left="$(altnf_left drag 16000 30)"
case "$left" in
    '?'|[0-9]) bad "[ALTNF] drag 16000 leaves '$left' branches, expected many: the merge's reads are not charged to PCREC_MAX_ALTNF_WORK (K198)" ;;
    *)       ok "[ALTNF] drag 16000 stops at the work limit with $left branches left" ;;
esac
altnf_rxt stair 200 > "$WORKDIR/altnf.stair200.rxt"
"$ROOT_DIR/scripts/watchdog" -l "altnf stair 200" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" --engine=vm -p rx -o "$WORKDIR/altnf.stair200.c" "$WORKDIR/altnf.stair200.rxt" >/dev/null 2>&1   # [K37]
left="$(sed -n 's/^#define RX_ALTCLS_FACTORED \([0-9]*\)$/\1/p' "$WORKDIR/altnf.stair200.c" 2>/dev/null)"
if [ "$left" = 65 ]; then ok "[ALTNF] stair 200 is factored to the depth bound (FACTORED 65)"
else bad "[ALTNF] stair 200 stamps FACTORED '${left:-none}', expected 65: a read costs so much that an ordinary list gives up its merge (review r283 F7)"; fi
fi   # group altnf

# ---------------------------------------------------------------------------
# Section 1h — K193 / [SUBSET-WIDE]: THE WORK OF THE SUBSET CONSTRUCTION
#
# COUNTS, NOT A CLOCK: `PCREC_DFA_BUILD_TRACE` prints, per machine, the states
# it interned, the elements it was charged and the NFA states its closures
# walked. Nothing here depends on the box or its load.
#
#   walk   The closures of the search machine may walk at most so many NFA
#          states per element charged. A wide alternation's machine steps to
#          the same few pre-sets from almost every state, and closing each one
#          again walked about 85 per element (K193: 15 s at 4,000
#          alternatives); asked once per pre-set (`step_target`,
#          src/ir/dfa.c) it walks 2.0 to 2.2. `rep`, n copies of `a{1,2}`,
#          never repeats a pre-set: it walks 2.5, and 5.0 when a `$` view is
#          closed on a machine with no `$`. `nest` (50 loops inside 25 nested
#          ones) has 51 states and long closures: 200, and over 5,000 when the
#          step memo may only be as large as so small a machine's own lists.
#   links  The closures may read at most 3 cells of the open-loop chain per
#          NFA state walked (K204): only the stack top is asked, so `nest`
#          reads 1.1; searching the chain at each loop state reads 8.3 there
#          and more with every level of nesting.
#   charge What the search machine is charged is PINNED at what it was before
#          the memo (3a55181cf): the budgets count what is stored, so a cheaper
#          or dearer walk may not move which patterns are refused.
#   keep   Patterns that compile in 2 to 4 s and must keep their DFA. `bits`
#          has 128 or 256 byte classes and states of thousands of threads,
#          `chain` 256 classes; a charge on work, at 32 and at 64 units an
#          element, took the DFA from them or refused them (review r289 F1).
#   memory `rep 5500` meets the element budget inside K7's memory ceiling: no
#          pre-set of it recurs and each is as long as its state, so a step
#          memo with no size of its own doubles the compile (944 MB).
#
# FLOORS ([MECH-REACH]): each witness interns at least the states named on its
# row, and walks at least one NFA state per state interned (and per two
# elements stored), so a trace that lost its counts, or a pattern that stopped
# reaching the construction, is red.
# ---------------------------------------------------------------------------
if group subset "[K193] THE WORK OF THE SUBSET CONSTRUCTION (counts)"; then
subset_pat() {   # $1 cls|words|rep|fan|nest|chain|bits7|bits8, $2 n
    python3 -I -c '
import sys, random
kind, n = sys.argv[1], int(sys.argv[2])
h = lambda b: "\\x%02x" % b
if kind == "cls":      # distinct overlapping opening classes: K193
    alts = ["[q%s]%d" % ("".join(c for k, c in enumerate("abcdefghijkl") if (i % 4095 + 1) >> k & 1), i) for i in range(n)]
    out = "(?:" + "|".join(alts) + "){2}z"
elif kind == "words":  # [SUBSET-WIDE]
    r, s = random.Random(1), []
    while len(s) < n:
        w = "".join(r.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(4 + len(s) % 7))
        if w not in s: s.append(w)
    out = "(?:" + "|".join(s) + ")"
elif kind == "rep":
    out = "a{1,2}" * n
elif kind == "nest":   # 50 nullable loops in a row inside n nested ones
    out = "(?:" * n + "".join("(?:%c?)*" % (97 + i % 26) for i in range(50)) + ")*" * n + "X"
elif kind == "chain":
    r = random.Random(1)
    cl = lambda lo, hi: "[%s]" % "".join(map(h, r.sample(range(lo, hi), 5)))
    out = "(?:" + "|".join(cl(1, 256) + cl(128, 178) + "[%s-z]" % r.choice("abcde") for i in range(n)) + ")"
elif kind[:4] == "bits":  # k classes, class j the bytes with bit j set: 2^k byte classes
    out = "a{0,%d}b" % n + "".join("|[%s]%s" % ("".join(h(c) for c in range(1, 256) if c >> j & 1), "!#%&:;,="[j]) for j in range(int(kind[4:])))
else:                  # fan
    r = random.Random(3)
    out = "(?:" + "|".join("[%s%s]%s%s" % (h(1 + i % 255), h(1 + (i * 37 + i // 255) % 255), h(r.randint(1, 255)), h(r.randint(1, 255))) for i in range(n)) + "){2}z"
sys.stdout.write(out)' "$1" "$2"
}
subset_run() {   # $1 kind, $2 n, $3.. flags: the build trace and the diagnostics, on stdout
    local kind="$1" n="$2"; shift 2
    PCREC_DFA_BUILD_TRACE=1 "$ROOT_DIR/scripts/watchdog" -l "subset $kind $n" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -p rx --features all "$@" -o "$WORKDIR/subset.c" --pattern "$(subset_pat "$kind" "$n")" 2>&1   # [K37]: the wrapper IS the bound, on ONE line with the binary
}
subset_case() {   # $1 kind, $2 n, $3 least states interned, $4 most NFA states walked per element, $5 the charge, $6 least chain cells read (0)
    local got
    got="$(subset_run "$1" "$2" --engine=dfa | awk -F'\t' -v least="$3" -v most="$4" -v pin="$5" -v chain="${6:-0}" '
        /^DFABUILD\tsite=search\t/ && /\tbuilt$/ && !seen {
            seen = 1
            for (i = 3; i < NF; i++) { split($i, a, "="); v[a[1]] = a[2] }
            c = v["charged"]; w = v["walked"]
            l = v["links"]
            known = w + 9 * v["interned"] * v["ncell"]   # `work` less the threads stepped (K271)
            r = sprintf("%d states, %d charged, %d walked, %d links, %d work", v["interned"], c, w, l, v["work"])
            if (v["interned"] < least) print "BAD under the floor of " least " states: " r
            else if (w > most * c)     print "BAD the closures walk more than " most " NFA states per element: " r
            else if (w < v["interned"] || 2 * w < c) print "BAD too few states walked, the counter is not counting: " r
            else if (l > 3 * w)        print "BAD the closures read more than 3 open-loop chain cells per NFA state walked: " r
            else if (v["work"] < known) print "BAD the work is under the " known " that the states walked and the transitions make: " r
            else if (l < chain)        print "BAD under " chain " chain cells read, the counter is not counting: " r
            else if (c != pin)         print "BAD the charge was " pin ": " r
            else print "OK " r }
        END { if (!seen) print "BAD no built search machine in the trace" }')"
    case $got in
        OK*) ok "[K193] $1 $2: ${got#OK }" ;;
        *)   bad "[K193] $1 $2: ${got#BAD }" ;;
    esac
}
subset_case cls   1000 1400   3 2156916
subset_case words  512 2300   3 950491
subset_case rep   1000 2000   3 1501500
subset_case fan    300 1700   3 652598
subset_case nest    25   50 250 2600 500000
SUBSET_LOG="$(subset_run rep 5500 --engine=dfa)"
case $SUBSET_LOG in
    *"subset construction exceeds "*" state-set elements"*) ok "[K193] rep 5500 --engine=dfa is refused by the element budget, under $K7_MEM" ;;
    *) bad "[K193] rep 5500 --engine=dfa is not refused by the element budget: $(printf '%s' "$SUBSET_LOG" | grep -v '^DFABUILD' | tail -1 | cut -c1-200)" ;;
esac
subset_keeps() {   # $1 kind, $2 n, $3.. flags: a DFA artifact
    local log
    : > "$WORKDIR/subset.c"
    log="$(subset_run "$@")"
    if grep -q '^#define RX_ENGINE "dfa"' "$WORKDIR/subset.c"; then ok "[K200] $* keeps its DFA"
    else bad "[K200] $* has no DFA artifact: $(printf '%s' "$log" | grep -v '^DFABUILD' | tail -1 | cut -c1-200)"; fi
}
subset_keeps chain 640
subset_keeps bits8 3900
subset_keeps bits7 5600
subset_keeps bits8 5600 --engine=dfa
fi   # group subset

echo

# ---------------------------------------------------------------------------
# Section 1k — K271: A ONE-PASS SEARCH THAT GIVES UP COSTS ABOUT WHAT SHIPS
#
# A pattern with a start anchor on some branches is searched in one pass, and
# where its machines pass a limit the compile runs again as under
# `-fno-one-pass-caret`. The first run could cost 23 to 42 times the second: its
# machines ended at the caps on what is STORED after closures over 0.4 to 1.4
# G NFA states. One such machine may now cost PCREC_MAX_ONE_PASS_WORK closure
# steps (`work_cap`, src/ir/dfa.c).
#
# COUNTS, NOT A CLOCK: the `work` of every machine built or given up, memo hits
# left out, summed over the compile with and without the search. At most three
# times (measured 1.77, 1.76, 1.32; without the bound 23 to 42 in instructions,
# so the room is for a change of the ordinary compile, not of the bound). FLOORS: the first run gave up on a machine that
# had cost 4 M steps, and the switch's compile makes no `search` machine. That
# `work` counts what it says is `subset_case`'s own test above (nest 25, where
# the states walked are most of it). S5774 (no bound), S5776 (walk not counted).
# ---------------------------------------------------------------------------
if group onepass "[K271] A ONE-PASS SEARCH THAT GIVES UP (counts)"; then
onepass_work() {   # $1 pattern, $2.. flags: "<work of the search machine given up, 0 for none> <all work>", or "0 0"
    local pat="$1"; shift
    PCREC_DFA_BUILD_TRACE=1 "$ROOT_DIR/scripts/watchdog" -l "onepass $pat" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -p rx -e utf8 "$@" -o "$WORKDIR/onepass.c" --pattern "$pat" 2>&1 | awk -F'\t' '   # [K37]
        /^DFABUILD\tsite=/ && !/memo=hit/ {
            w = 0; for (i = 3; i <= NF; i++) if (sub(/^work=/, "", $i)) w = $i
            all += w
            if ($2 == "site=search") { made++; if ($3 == "refused") gave = w }
            if ($2 == "site=reverse" && $3 == "refused") gave = w }
        END { printf "%d %d %d\n", gave, all, made }'
}
onepass_case() {   # $1 pattern
    local gave all made ogave oall omade
    read -r gave all made <<< "$(onepass_work "$1")"
    read -r ogave oall omade <<< "$(onepass_work "$1" -fno-one-pass-caret)"
    if [ "$made" -lt 1 ] || [ "$gave" -lt 4000000 ] || [ "$omade" -ne 0 ] || [ "$oall" -lt 4000000 ]; then
        bad "[K271] '$1': the one-pass run no longer gives up on a dear machine (gave up at $gave steps, $all in all; the switch's compile $oall, $omade search machines)"
    elif [ "$all" -gt $((3 * oall)) ]; then
        bad "[K271] '$1': $all closure steps, over three times the $oall of the compile that ships"
    else ok "[K271] '$1': $all closure steps, the compile that ships $oall"; fi
}
onepass_case '^(?:\p{L}{1,17} ){2}|(?:\p{L}{1,8} ){2}'
onepass_case '(?:^|\s)\p{L}+.*x.{0,33}'
onepass_case '(?:\p{L}+|^a)(?:\p{L}{1,26} ){2}'
fi   # group onepass

echo

# ---------------------------------------------------------------------------
# Section 1j — K212: THE CLASS KIT PRICES A SECTION BY A STEP FROM THE LAST ONE
# (src/gen/clskit.c pcrec_clskit_partition).
#
# The kit tries every section of at most 64 consecutive intervals of a class. To
# price one as a page table it read all the section's intervals and compared
# every pair of its page masks; it now adds one interval to the section before
# it. The `clskit` record counts intervals and hash slots read. The witness is
# one class of N intervals, two a page, every page's mask another. Computed from
# N: 64 sections an interval, so at least 64 (N - 64) steps, and at most 6 a
# section (one interval, two masks made final, the first page's looked up, some
# slots walked past). Measured 2.6. S5026 (a section read whole again), S5027
# (every mask in one slot).
# ---------------------------------------------------------------------------
if group clskit "[K212] THE CLASS KIT'S OWN WORK (intervals and slots read, no clock)"; then
for n in 1000 2000; do
    f="$WORKDIR/clskit.$n"
    python3 -I -c 'import sys
n = int(sys.argv[1]); o = []
for q in range(n // 2):
    i, j = 2 * (q % 31), 2 * (q // 31)
    o += [0x20000 + 64 * q + x for x in (sorted((i, j)) if i != j else (i, 62))]
sys.stdout.buffer.write(("pattern [" + "".join(map(chr, o)) + "]\n").encode())' "$n" > "$f.rxt"
    PCREC_WALK_TRACE=1 "$ROOT_DIR/scripts/watchdog" -l "clskit $n" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -e utf8 --engine=vm -p rx -o "$f.c" "$f.rxt" > "$f.log" 2>&1   # [K37]
    s="$(awk -F'\t' -v n="n=$n" '$1 == "WALKWORK" && $2 == "clskit" && $3 == n { sub(/^steps=/, "", $4); print $4; f = 1; exit } END { if (!f) print -1 }' "$f.log")"
    if [ "$s" -lt $((64 * (n - 64))) ]; then bad "[CLSKIT] a class of $n intervals: $s steps, expected at least $((64 * (n - 64))) - the witness stopped reaching the page price"
    elif [ "$s" -gt $((6 * 64 * n)) ]; then bad "[CLSKIT] a class of $n intervals: $s steps, over $((6 * 64 * n)) - each section reads all its intervals again (K212)"
    else ok "[CLSKIT] a class of $n intervals is sectioned in $s steps, inside $((64 * (n - 64))) to $((6 * 64 * n))"; fi
done

echo

fi   # group clskit

# ---------------------------------------------------------------------------
# Section 2 — a real allocation failure is DIAGNOSED, not aborted.
#
# This is K7's third and worst measured consequence: "under a 2 GB
# address-space limit `pcrec_compile` ABORTS THE CALLER'S PROCESS with no
# diagnostic at all. pcrec is a library; killing the caller is a worse failure
# than the SIGKILL recorded below, because a caller that set a limit did so
# precisely to avoid this."
#
# `ulimit -v` is the right instrument here and RSS-polling is not: this
# section needs malloc to actually RETURN NULL inside the process, which only
# an address-space rlimit causes. (scripts/watchdog's own header explains why
# it polls RSS instead — it is solving the opposite problem, bounding a tree
# that is not cooperating.)
#
# THE LIMIT IS SET BELOW WHAT THE PATTERN NEEDS, NOT BELOW WHAT K7 NEEDED.
# A limit tuned to sit just under the budget's own ceiling would be a control
# calibrated against the thing it controls; a limit of a few tens of MB is
# under any plausible future budget, so this stays a positive control for the
# allocator paths no matter how PCREC_MAX_SUBSET_ELEMS is retuned.
# ---------------------------------------------------------------------------
if group alloc "[K7] Sections 2 and 2b: allocation failure is diagnosed"; then
enomem_case() {   # enomem_case <vlimKB> <pattern> [pcrec flags...]
    local vlim="$1" pat="$2"; shift 2
    local out="$WORKDIR/e.c"
    rm -f "$out"
    local log rc
    log="$( (ulimit -v "$vlim"; exec "$TIMEOUT_BIN" -s KILL "$K7_SECS" "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -p rx "$@" -o "$out" --pattern "$pat") 2>&1 )"   # [K37]/[TT-6]: exec'd GNU-timeout bound, one line
    rc=$?
    case $rc in
        0)   bad "under ${vlim}KB, '$pat' compiled — the limit did not bind, so this cell proved nothing. Lower it or pick a hungrier pattern" ;;
        1)   if printf '%s' "$log" | grep -q 'out of memory\|too complex\|too large'; then
                 ok "under ${vlim}KB, '$pat' DIAGNOSED: $(printf '%s' "$log" | head -1)"
             else
                 bad "under ${vlim}KB, '$pat' exited 1 with no recognisable diagnostic: $log"
             fi ;;
        134) bad "under ${vlim}KB, '$pat' ABORTED the process (rc 134) — K7's worst case, unfixed" ;;
        139) bad "under ${vlim}KB, '$pat' SEGFAULTED (rc 139) — an allocation failure went unchecked" ;;
        *)   bad "under ${vlim}KB, '$pat' exited $rc: $log" ;;
    esac
}

# EACH LIMIT IS WELL ABOVE THE LOADER'S FLOOR AND WELL BELOW WHAT ITS PATTERN
# NEEDS, and both halves matter. Below about 15000 KB this box cannot even map
# libc, so the cell would test the dynamic loader and report a pcrec pass;
# above what the pattern needs the cell compiles and proves nothing (which the
# `0)` arm above now scores as a FAILURE rather than a shrug — an unbinding
# limit is a silently vacuous control, the exact shape of check this project
# has been bitten by most).
#
# The patterns are chosen to need 110-215 MB, measured, so the limits sit at
# roughly half their need and nothing here is sensitive to the precise value of
# PCREC_MAX_SUBSET_ELEMS. Four shapes so the failure lands in different
# allocators — the DFA state array and its hash table, the arena behind the
# interned state-sets, the emitter's string buffer — rather than proving one
# call site works four times.
#
# [OPT-4] 2026-08-29 — THIS ROW NEEDED A FLAG FOR ONE AFTERNOON AND DOES NOT
# ANY MORE. Under the knee this pattern's prefilter collapsed at the default,
# its peak RSS fell to 5 MB, the 60,000 KB limit stopped binding, and the cell
# had to pass `-fno-prefilter-collapse` to keep its subject. Frank's ruling B
# made the exact prefilter the default again, so the demand is back where the
# comment always said it was: MEASURED 112 MB at the default (the original
# "needs 111 MB", reproduced). The flag is removed rather than left as a
# harmless belt — a flag whose reason has gone is a flag the next reader has to
# re-derive.
# [MACPORT] `ulimit -v` (RLIMIT_AS) is not enforceable on macOS at all —
# verified live on this box: `ulimit -v N` itself errors ("cannot modify
# limit: Invalid argument") rather than merely failing to bind, so every
# enomem_case call below would run the compile with NO limit whatsoever
# and hit the FIRST branch ("did not bind"), which `enomem_case` scores as
# a FAILURE by design (K7's own "an unbinding limit is a silently vacuous
# control" rule) — not because the allocator-failure path this section
# tests is broken, but because this platform has no instrument that can
# reach it at all. Frank's ruling (interim disposition): a loud, named
# SKIP of the whole section, never a fabricated pass and never a red run
# for a platform limitation nothing here can fix. The Linux path is
# unchanged — this is a guard around the section, not a rewrite of it.
if [ "$(uname -s)" = "Darwin" ]; then
    skip "Section 2 (allocation-failure diagnosis under ulimit -v) — RLIMIT_AS is not enforceable on macOS (ulimit -v itself errors here, verified live); this section needs a BINDING address-space limit and has none on this platform. Linux is unaffected."
else
    enomem_case 100000 'a{9000}'                 # needs 175 MB
    enomem_case  60000 '((a)|bc){0,4000}d'       # needs 112 MB (VM route + prefilter)
    enomem_case  80000 '[a-zA-Z0-9_.-]{9000}'    # needs 175 MB, wide alphabet
    enomem_case  60000 'a{8000}'                 # needs 140 MB
fi

echo

# ---------------------------------------------------------------------------
# Section 2b — [REVW.U L8-F6(b)] A DARWIN-VIABLE POSITIVE CONTROL for K7's
# own promise ("pcrec is a library, and aborting kills the caller's process"
# — src/core/NOTES.md): runs UNCONDITIONALLY on both platforms, never
# `uname`-gated, because it needs no `ulimit -v` at all.
#
# Section 2 above is the ONLY positive control this discipline had, and it
# has been SKIPPED on this dev box since the 2026-09-04 Mac move (F6's own
# finding) — combined with K54 (`san` silently broken on darwin until
# 2026-09-14), the whole memory-error tier was Linux-only, and F1
# (Job.scr_test/scr_desc's own missing back-pointer, fix-now #1 of the
# 2026-09-17 code review) shipped and lived unnoticed in exactly that
# window. This section is the lever that closes it: `tests/core/
# alloc_check.c`'s allocation-failure INJECTOR (`docs/dev/reviews/
# lens_reports/lens5_unit_seams.md` R1) steers a chosen Nth
# malloc/calloc/realloc/strdup call to return NULL — no address-space
# limit, no platform dependency, works identically on darwin and Linux.
#
# [D110] (2026-09-18, lane allocpins, Frank's ruling) NOW ALSO ASSERTS
# `alloc_check`'s OWN VERDICT, NOT ONLY K7's ABORT/SIGNAL OUTCOME. This
# section was originally SCOPED NARROWER, to K7's own promise alone,
# because `alloc_check.c`'s witnesses also carried K60
# (docs/dev/known_issues.md, filed 2026-09-17): a compile could SUCCEED
# despite a forced allocation failure, via an unrelated retry-ladder
# absorption mechanism, and `make test` was not to go red for a known,
# disposed defect that was not this section's job. **K60 is now CLOSED IN
# BOTH ITS CLASSES** (D105 + D109, 2026-09-18) — `alloc_check.c`'s four
# witnesses all pin zero absorbed, in both directions — so an absorption
# reappearing here (a genuine regression, OR the population falling below
# its D110 floor, K35) is exactly the thing `make test` should now catch
# rather than pass silently. Section 2b therefore asserts TWO things: the
# signal grep (K7's own worst case, unchanged) AND `alloc_check`'s own
# rc plus the absence of any `SUCCEEDED THROUGH` line (an absorption, in
# EITHER of `alloc_check`'s own senses — a real absorbed allocation, or a
# population-floor FAIL, since both print through this same log). It
# still runs argument-free (single-shot only — this section's own claim
# needs no more) and still needs no `ulimit -v`, so nothing about its
# darwin-viability changes. The PER-WITNESS pins/floors themselves stay
# in `make alloc` (opt-in, `scripts/battery.sh`'s own `alloc` stage) —
# this section's job is the coarser make-test-level verdict, not the
# per-witness detail.
build_alloc_scratch() {
    local scratch="$1"
    if [ ! -f "$scratch/libpcrec.a" ]; then
        # $CC (this script's own [OPT-4.1] REFCAP build's resolution, above)
        # — the same "cc" this file already trusts to build pcrec's own
        # sources correctly, not a second resolution.
        if ! "$MAKE_BIN" -C "$ROOT_DIR" CC="$CC" BUILD_DIR="$scratch" \
                CFLAGS="-O1 -g -include $ROOT_DIR/tests/core/alloc_inject.h" \
                "$scratch/libpcrec.a" >"$scratch/build.log" 2>&1; then
            return 1
        fi
    fi
    return 0
}
MAKE_BIN="${MAKE:-make}"
ALLOC_SCRATCH="$WORKDIR/build-alloc"
mkdir -p "$ALLOC_SCRATCH"
if ! build_alloc_scratch "$ALLOC_SCRATCH"; then
    bad "[F6(b)] could not build the allocation-injected scratch library: see $ALLOC_SCRATCH/build.log"
else
    ALLOCBIN="$WORKDIR/f6b_alloc_check"
    LIBPCREC="$ALLOC_SCRATCH/libpcrec.a"
    . "$ROOT_DIR/tests/lib/unit_cc.sh"   # sets unit_build; LIBPCREC above must be set first (unit_cc.sh's own default only fires when unset)
    # [ARENA-SCOPES] W7: the arena-window hook lives in the test link alone
    # (alloc_check.c defines the __wrap_ pair; tests/core/run_alloc_tests.sh links the same way;
    # [CHECKERS] U2c-2 W8's decline window wraps pcrec_build_dfa the same way)
    if ! unit_build "$ALLOCBIN" "$ROOT_DIR/tests/core/alloc_check.c" \
            -Wl,--wrap=pcrec_arena_alloc -Wl,--wrap=pcrec_arena_free -Wl,--wrap=pcrec_build_dfa \
            -Wl,--wrap=pcrec_facts_force_all -Wl,--wrap=pcrec_scope_check_closed 2>"$WORKDIR/f6b.build.log"; then
        bad "[F6(b)] FAILED TO BUILD tests/core/alloc_check.c against the injected scratch library: see $WORKDIR/f6b.build.log"
    else
        ALLOCOUT="$WORKDIR/f6b_alloc_check.out"
        ALLOCRC=0
        "$ALLOCBIN" >"$ALLOCOUT" 2>&1 || ALLOCRC=$?
        if grep -q 'KILLED THE PROCESS BY SIGNAL' "$ALLOCOUT"; then
            bad "[F6(b)] the allocation-failure injector found an ABORT/SIGNAL (K7's worst case, live) — see $ALLOCOUT: $(grep 'KILLED THE PROCESS BY SIGNAL' "$ALLOCOUT")"
        elif [ "$ALLOCRC" -ne 0 ] || grep -q 'SUCCEEDED THROUGH' "$ALLOCOUT"; then
            # [D110] rc != 0 covers a real absorption AND a population that
            # fell below its floor (K35); the SUCCEEDED-THROUGH grep is
            # belt-and-braces against the two ever disagreeing.
            bad "[F6(b)] [D110] the allocation-failure injector's own verdict is non-clean (rc=$ALLOCRC, both K60 classes are closed so this is a regression or a collapsed population) — see $ALLOCOUT: $(grep -E 'SUCCEEDED THROUGH|POPULATION fell|EMPTY message' "$ALLOCOUT" | head -3)"
        else
            ok "[F6(b)] [D110] the allocation-failure injector's witnesses: no forced allocation failure kills the process (K7's own promise holds), and none is silently absorbed (K60, both classes closed) — darwin-viable, no ulimit needed."
        fi
    fi
    # the command line under the same injector
    if LIBPCREC="$ALLOC_SCRATCH/libpcrec.a" CC="$CC" bash "$ROOT_DIR/tests/core/run_cli_alloc.sh" >"$WORKDIR/cli_alloc.out" 2>&1; then
        ok "[K99] the command line under the injector: $(grep -c '^PASS' "$WORKDIR/cli_alloc.out") rows, every forced failure said to be out of memory"
    else
        bad "[K99] the command line under the injector: $(grep '^FAIL' "$WORKDIR/cli_alloc.out" | head -3)"
    fi
fi
fi   # group alloc

echo

# ---------------------------------------------------------------------------
# Section 3 — the refusal is the RIGHT refusal, not merely a nonzero exit.
#
# `a{0,65535}` is PCRE2's largest legal bounded repeat, so its subset
# construction charges on the order of 65535^2/2 = 2.1e9 state-set elements —
# tens of gigabytes at the measured cost per element. No retuning of
# PCREC_MAX_SUBSET_ELEMS that anyone would make for a real pattern can let this
# one through, which is what makes it safe to pin a verdict on when section 1
# deliberately pins none.
#
# The wording matters for the reason every diagnostic in this tree does: it is
# the caller's only pointer to what happened. "Too complex for the DFA engine"
# is the EXISTING family (D26 — no new wording tier was invented for this), and
# naming the subset construction is what tells a reader which of the two DFA
# bounds they hit and therefore which direction to shrink in.
# ---------------------------------------------------------------------------
if group pfdrop "[PF-DROP] the size-cap ladder's last rung, and --size-cap=refuse (D135)"; then
# THE LAST RUNG. `(\p{Xwd})` under `-e utf8` is a VM hybrid whose byte-DFA
# PREFILTER alone puts it over the total cap; the ladder's last rung drops the
# prefilter and re-emits. Refused at 736a07f1 (the failing direction, and
# what S420 restores). tests/uprops/run_uprops_tests.sh §5 holds what the
# rescued artifact MATCHES; this section holds what compiling it does.
#
# THE SWITCH. `--size-cap=refuse` denies every DEGRADING SIZE-CAP rung (all
# five today; `compile.c`'s `fit_rungs[]`, whose `fof` column keeps the
# degrading [SEL-1] rows outside the switch's reach), so each rung's own witness must
# REFUSE under it on the size cap, and a pattern that fits must be the same
# artifact with or without it. One witness per rung, each checked to take
# that rung WITHOUT the switch first, so a witness that stopped reaching its
# rung reads as its own failure rather than as the switch working
# ([MECH-REACH]).
pfd_emit() {    # pfd_emit <out.c> <label> <pcrec args...> — rc, stderr in <out.c>.err
    local out="$1" label="$2"; shift 2
    rm -f "$out"
    "$ROOT_DIR/scripts/watchdog" -l "pfdrop $label" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -p rx -o "$out" "$@" 2>"$out.err"
}
mkdir -p "$WORKDIR/pfd" "$WORKDIR/pfn"
PFD_WIT='(\p{Xwd})\b'
# [START-LANDING] (lane slbuild, 2026-10-10): the bare `(\p{Xwd})` takes the
# `landing` start by default; without its reverse machine the hybrid is 359,103 B
# and keeps its prefilter, so the last rung never fires (a FIT mover). Lane sltri
# kept it reaching the rung with `--harness=no-start-landing`; lane mechwit (2026-10-13)
# re-pointed all four /ff witnesses at DEFAULT-PATH patterns instead, because a
# sabotage of the ladder must be detectable by what a caller gets (the
# bare-form reach probes of mech rows S421-S423 had gone UNREACHED). Measured
# 2026-10-13 at the default cap, `-e utf8 --features assertions`:
#   prefilter drop  `(\p{Xwd})\b`          hybrid 1,173,222 B (17% over the cap)
#   anchored drop   `\p{L}\p{N}\p{Lu}`        1,367,780 B with the machine, 828,475 B after rung 1
#   premul drop     `[^\p{C}\p{M}\p{P}]xy`    1,441,473 B / 1,046,700 B after rung 1 / 458,919 B after rung 2
# The collapse witness `(a|b){1,30000}` still needs `-fno-scan-edge` AND the
# landing deny: at the default it fits (680,965 B) and keeps its hybrid.
PFD_NL=--harness=no-start-landing
PFD_FT='--features assertions'
if pfd_emit "$WORKDIR/pfd/x.c" "xwd default" -e utf8 $PFD_FT --pattern "$PFD_WIT"; then
    pfd_sel=$(grep -oE '^#define RX_ENGINE_SEL .*' "$WORKDIR/pfd/x.c" | sed 's/.*SEL //;s/"//g')
    pfd_pf=$(grep -oE '^#define RX_VM_PREFILTER .*' "$WORKDIR/pfd/x.c" | sed 's/.*PREFILTER //;s/"//g')
    pfd_why=$(grep -oE '^#define RX_VM_PREFILTER_WHY .*' "$WORKDIR/pfd/x.c" | sed 's/.*WHY //;s/"//g')
    if [ "$pfd_sel" = size-cap-retry ] && [ "$pfd_pf" = none ]; then
        ok "[PF-DROP] '$PFD_WIT' -e utf8 compiles at the default via the prefilter-drop rung ($(wc -c < "$WORKDIR/pfd/x.c" | tr -d " ") B, RX_ENGINE_SEL '$pfd_sel', RX_VM_PREFILTER '$pfd_pf')"
    else
        bad "[PF-DROP] '$PFD_WIT' compiled but stamps RX_ENGINE_SEL '$pfd_sel' / RX_VM_PREFILTER '$pfd_pf', expected 'size-cap-retry' / 'none' — something other than the last rung made it fit"
    fi
    case "$pfd_why" in
      "size cap retry, hybrid "*" > 1000000")
        ok "[PF-DROP] RX_VM_PREFILTER_WHY names the rung and the refused size: '$pfd_why'" ;;
      *)
        bad "[PF-DROP] RX_VM_PREFILTER_WHY reads '$pfd_why', expected 'size cap retry, hybrid N > 1000000'" ;;
    esac
    if grep -qF "dropped the VM hybrid's prefilter" "$WORKDIR/pfd/x.c.err"; then
        ok "[PF-DROP] the rung prints the ladder's loud note"
    else
        bad "[PF-DROP] the rung fired silently — no 'dropped the VM hybrid's prefilter' note on stderr"
    fi
    # THE RUNG'S ARTIFACT IS THE CALLER'S OWN `-fno-prefilter` ONE, but for the
    # two stamps that say a cap chose it (same `-o` basename, so the
    # `#include` line cannot differ).
    if pfd_emit "$WORKDIR/pfn/x.c" "xwd -fno-prefilter" -e utf8 $PFD_FT -fno-prefilter --pattern "$PFD_WIT"; then
        if cmp -s <(grep -v -e '^#define RX_ENGINE_SEL ' -e '^#define RX_VM_PREFILTER_WHY ' "$WORKDIR/pfd/x.c") \
                  <(grep -v -e '^#define RX_ENGINE_SEL ' "$WORKDIR/pfn/x.c"); then
            ok "[PF-DROP] the rescued artifact is -fno-prefilter's, byte for byte, but for RX_ENGINE_SEL and RX_VM_PREFILTER_WHY"
        else
            bad "[PF-DROP] the rescued artifact differs from -fno-prefilter's beyond the two stamps"
        fi
    else
        bad "[PF-DROP] '$PFD_WIT' -e utf8 -fno-prefilter does not compile: $(head -1 "$WORKDIR/pfn/x.c.err")"
    fi
else
    bad "[PF-DROP] '$PFD_WIT' -e utf8 is REFUSED at the default — the prefilter-drop rung is not rescuing it: $(head -1 "$WORKDIR/pfd/x.c.err")"
fi
# pfd_ff <label> <stamp-regex the rung leaves> <pcrec args...>: the witness
# takes its rung at the default, and REFUSES on a size cap under the switch.
pfd_ff() {
    local label="$1" rx="$2"; shift 2
    if ! pfd_emit "$WORKDIR/pfd/f.c" "$label" "$@"; then
        bad "[PF-DROP/ff] $label: does not compile at the default, so the switch has nothing to deny: $(head -1 "$WORKDIR/pfd/f.c.err")"
        return
    fi
    if ! grep -qE "$rx" "$WORKDIR/pfd/f.c"; then
        bad "[PF-DROP/ff] $label: compiles at the default without the stamp /$rx/ — the witness no longer reaches its rung"
        return
    fi
    if pfd_emit "$WORKDIR/pfd/f.c" "$label ff" --size-cap=refuse "$@"; then
        bad "[PF-DROP/ff] $label: COMPILES under --size-cap=refuse — the switch did not deny this rung"
    elif grep -qF "pattern too large" "$WORKDIR/pfd/f.c.err"; then
        ok "[PF-DROP/ff] $label: taken at the default, refused on the size cap under --size-cap=refuse"
    else
        bad "[PF-DROP/ff] $label: refused under --size-cap=refuse, but not by a size cap: $(head -1 "$WORKDIR/pfd/f.c.err")"
    fi
}
pfd_ff "prefilter drop, (\\p{Xwd})\\b -e utf8" '^#define RX_VM_PREFILTER_WHY "size cap retry' \
    -e utf8 $PFD_FT --pattern "$PFD_WIT"
pfd_ff "prefilter collapse, (a|b){1,30000} -fno-scan-edge" '^#define RX_VM_PREFILTER_LANG_WHY "size cap retry' \
    -fno-scan-edge $PFD_NL --pattern '(a|b){1,30000}'
pfd_ff "anchored drop, \\p{L}\\p{N}\\p{Lu} -e utf8" '^#define RX_DFA_MATCH "search-filter"' \
    -e utf8 --pattern '\p{L}\p{N}\p{Lu}'
pfd_ff "premul drop, [^\\p{C}\\p{M}\\p{P}]\\p{Lo}xy -e utf8" '^#define RX_DFA_TABLE "indexed"' \
    -e utf8 --pattern '[^\p{C}\p{M}\p{P}]\p{Lo}xy'
# A PATTERN THAT FITS IS THE SAME ARTIFACT UNDER THE SWITCH: it selects no
# shape (masked out of `rx_info.flags`, lib/pcrec.h). `(\p{L})` is a VM
# hybrid at 790 KB, close under the cap, so a switch that leaked into
# selection would have room to show.
if pfd_emit "$WORKDIR/pfd/y.c" "fits" -e utf8 --pattern '(\p{L})' &&
   pfd_emit "$WORKDIR/pfn/y.c" "fits ff" -e utf8 --size-cap=refuse --pattern '(\p{L})'; then
    if cmp -s "$WORKDIR/pfn/y.c" "$WORKDIR/pfd/y.c"; then
        ok "[PF-DROP/ff] a pattern that fits ((\\p{L}) -e utf8) is byte-identical under --size-cap=refuse"
    else
        bad "[PF-DROP/ff] (\\p{L}) -e utf8 differs under --size-cap=refuse though it fits — the switch leaked into selection or rx_info.flags"
    fi
else
    bad "[PF-DROP/ff] (\\p{L}) -e utf8 does not compile with and without --size-cap=refuse: $(head -1 "$WORKDIR/pfn/y.c.err")"
fi
fi   # group pfdrop

if group identity "[K7] the refusal's identity"; then

# name_check <pattern> <expected-substring> <what it proves> [extra pcrec flags...]
#
# [SEL-1] (2026-08-28) EXTRA FLAGS ARE HOW THIS STAYS A REFUSAL WITNESS. Under
# `--engine=auto`, a DFA-cap overflow is now a SELECTION OUTCOME (fall back to
# the VM) rather than a refusal (docs/spec/tuning.md §2.11) -- so plain `auto`
# on a pattern that used to reach exactly the cap this section names now
# compiles instead, and this check's own claim (name the refusal's WORDING)
# has nothing to read. `--engine=dfa` is the FORCE form and stays do-or-die,
# unconditionally, which is the one property the fallback does not touch --
# passing it as an extra flag restores the refusal text as the observable
# while the construction under test (the same DFA build, same caps) is
# unchanged. See the call sites below for which patterns also need
# `--no-captures` alongside it (a live capturing group forces the VM at
# SELECTION time, before this section's construction is ever reached).
name_check() {
    local pat="$1" want="$2" why="$3"; shift 3
    local log rc
    log="$("$ROOT_DIR/scripts/watchdog" -l "wording $pat" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -p rx "$@" -o "$WORKDIR/w.c" --pattern "$pat" 2>&1)"   # [K37]: the wrapper (watchdog) IS the bound and execs a BINARY -- the compiler itself, never a bash function -- on ONE line so the check sees both
    rc=$?
    if [ "$rc" -ne 1 ]; then
        bad "'$pat' should be a diagnosed refusal (rc 1), got rc $rc: $log"
    elif ! printf '%s' "$log" | grep -q "$want"; then
        bad "'$pat' should name '$want' ($why), said: $log"
    else
        ok "$why"
    fi
}

# THREE BOUNDS, THREE SHAPES, THREE DIFFERENT DIAGNOSTICS. K7's complaint was
# that the shape which needed a cap could not reach one; the answer is not "now
# it reaches THE cap" but "each shape reaches the cap that describes it", and
# a reader has to be able to tell which one they hit from the message alone.
#
#   `a{0,65535}` builds 2n NFA states with tiny state-sets — the NFA SIZE cap
#     is the right one, and it fires during construction, in 0.1 s.
#   `a{65535}` builds few states with enormous state-sets — the SUBSET-ELEMENT
#     bound is the only one that can see it (measured 216 MB / 0.9 s, against
#     2.1 GB / 12.3 s before this lane, when the state cap eventually caught it).
#   an exponential subset blowup builds a huge NUMBER of small states — the
#     state-COUNT cap, which is the pre-existing one, and it must still work.
#     This is the check that notices if the new bounds took the old one's
#     customers away.
# `a{0,65535}` hits PCREC_MAX_NFA_STATES. K179: that ceiling is a DFA-side
# overflow too, so under `--engine=auto` the pattern declines to the VM and
# compiles (limits.md 3.3.3); the refusal is `--engine=dfa`'s, like the two
# checks below, which force it -- see name_check's own comment for why that is
# do-or-die and unaffected by SEL-1.
name_check 'a{0,65535}' 'NFA exceeds' \
    "the bounded-OPTIONAL family reaches the NFA size cap" \
    --engine=dfa
name_check 'a{65535}' 'subset construction' \
    "the EXACT-count family reaches the subset-element bound" \
    --engine=dfa
name_check 'a{65535}' 'too complex for the DFA engine' \
    "that bound refuses inside the EXISTING diagnostic family (D26), not a new tier" \
    --engine=dfa

# [SEL-1] (2026-08-28) THE AUTO-SIDE TWIN, for this shape as the family's own
# representative (all three name_check cells above and the state-cap check
# below are the identical shape one cap over): plain `auto`, no `--engine=dfa`,
# must COMPILE (the do-or-die refusal `--engine=dfa` still gives is what SEL-1
# turns into a fallback here) and stamp the fact rather than staying silent
# about it. `a{65535}` has no capturing group, so `--engine=dfa` alone was
# already the do-or-die twin of this cell with nothing else to control for.
out="$WORKDIR/w3.c"
rm -f "$out"
log="$("$ROOT_DIR/scripts/watchdog" -l "auto fallback a{65535}" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -p rx -o "$out" --pattern 'a{65535}' 2>&1)"   # [K37]
rc=$?
if [ "$rc" -ne 0 ]; then
    bad "'a{65535}' under plain auto should COMPILE (SEL-1's fallback), got rc $rc: $log"
elif ! grep -q '^#define RX_ENGINE "vm"$' "$out"; then
    bad "'a{65535}' under auto compiled but did not stamp RX_ENGINE \"vm\" (fallback did not fire the way expected)"
elif ! grep -q '^#define RX_ENGINE_WHY "dfa overflowed: subset construction exceeds' "$out"; then
    bad "'a{65535}' under auto compiled as VM but RX_ENGINE_WHY does not name the subset-element overflow: $(grep '^#define RX_ENGINE_WHY' "$out")"
else
    ok "[SEL-1] 'a{65535}' under auto falls back instead of refusing: RX_ENGINE \"vm\", RX_ENGINE_WHY names the subset-construction overflow"
fi

# The state-COUNT cap must still be reachable by the shapes it was built for —
# the fix moves refusals EARLIER for one growth law and must not have taken the
# other cap's customers away. An exponential subset blowup has a small state-set
# per state and a huge NUMBER of states, so it is the state cap's own shape.
#
# [SEL-1] `--no-captures --engine=dfa`: this pattern's `(a|b)` groups are
# capturing groups (default on), so `--engine=dfa` ALONE would refuse on the
# earlier, unrelated "requires captures" ground before ever reaching the
# construction under test (measured, first draft of this fix; since [ENG-TDFA] T2
# it builds a second machine for the groups instead, with a refusal of its own) — exactly
# run_trie_identity.sh's own finding one section over. `--no-captures` is
# answer-neutral for what this check reads: D31's A_CAP erasure already makes
# captures invisible to nfa.c's construction, so the automaton is unchanged.
log="$("$ROOT_DIR/scripts/watchdog" -l "wording state-cap" -s "$K7_SECS" -c "$K7_CPU" -m "$K7_MEM" -L "$WORKDIR/watchdog.log" -- "$ROOT_DIR/tests/lib/pcrec_lever" "$PCREC" -p rx --no-captures --engine=dfa -o "$WORKDIR/w2.c" --pattern '(a|b)*a(a|b){20}' 2>&1)"   # [K37]: the wrapper (watchdog) IS the bound and execs a BINARY -- the compiler itself, never a bash function -- on ONE line so the check sees both
rc=$?
if [ "$rc" -eq 1 ] && printf '%s' "$log" | grep -q 'states'; then
    ok "the state-COUNT cap still fires on its own shape: $(printf '%s' "$log" | head -1)"
elif [ "$rc" -eq 1 ]; then
    bad "exponential blowup refused, but not by the state cap: $log"
else
    bad "'(a|b)*a(a|b){20}' should hit the state cap (rc 1), got rc $rc: $log"
fi
fi   # group identity

echo
# A selection that only declined to judge (load-guarded cases) prints NO failure count: the mech arm
# reads it as unmeasured, never as a catch (r446 F6).
unjudged=0
if [ -n "$ONLY" ] && [ $((pass + fail)) -eq 0 ]; then
    if [ $((inconc + skip)) -gt 0 ]; then unjudged=1; else bad "[GROUPS] RESOURCE_ONLY='$ONLY' ran no check"; fi
fi
echo "== Summary =="
[ -z "$ONLY" ] || echo "groups selected: RESOURCE_ONLY='$ONLY'"
echo "checks passed: $pass"
[ "$unjudged" -eq 1 ] && echo "NO VERDICT: no selected check was judged" || echo "checks failed: $fail"
echo "checks inconclusive: $inconc"
echo "sections skipped: $skip"
[ "$fail" -eq 0 ] && [ "$unjudged" -eq 0 ]

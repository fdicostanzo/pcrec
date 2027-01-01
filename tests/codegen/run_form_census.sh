#!/usr/bin/env bash
# tests/codegen/run_form_census.sh — [CHK-2] piece 3: THE FORM CENSUS.
#
# Compiles every `.rxt` corpus pattern (default/auto engine, AND
# `--engine=vm` forced where accepted — the WIDER population for the
# VM-only stamps, since auto only routes ~54% of the corpus to the VM) and
# COUNTS artifacts per STAMP VALUE for every stamp docs/spec/match_api.md
# §6.3 documents, plus the joint distributions §6.3 singles out:
# (RX_DFA_SCAN, RX_DFA_PREFILTER, RX_DFA_TABLE) and (RX_ENGINE,
# RX_VM_PREFILTER). K35's rule applies here exactly as it does to a
# structural check's population: a FLOOR for every value the corpus
# actually reaches (rounded down generously, so a later change can only
# cross it LOUDLY), and a REQUIRED NAMED SYNTHETIC WITNESS — built and
# asserted right here, printed as `synthetic-only` — for every value in
# the spec's own value set that the corpus alone never reaches. A value
# neither population produces is RED: "a form nobody can reach."
#
# WHY THIS IS A SEPARATE SCRIPT FROM run_dfa_stamps.sh, WHICH ALREADY
# COUNTS TWO OF THESE STAMPS (docs/spec/tuning.md §3's 2026-08-25 numbers
# come from it): that script's populations are a BY-PRODUCT of a
# STRUCTURAL check (stamp agrees with the emitted loop it names) and it
# does not print floors, does not cover RX_DFA_TABLE/RX_VM_PREFILTER/the
# RUNGS-STRATS-PRUNES bitmasks/RX_ALTCLS_*, and does not build the
# `--engine=vm`-forced population at all. This script's job is narrower and
# different in kind: not "does the stamp match the mechanism" (that check
# already exists and stays where it is) but "has every value in the spec's
# own vocabulary been produced by SOMETHING in this tree, and how often" —
# the K39/[OPT-4] style of printing populations beside a verdict, applied
# to the stamp vocabulary itself. Reuses `pcrec_run` (D45's bounded
# compiler) and the sharded-worker/tally-token shape run_dfa_stamps.sh
# established (`shard_split N`, one verdict-token stream per shard, the
# parent tallies — never a shared counter across processes); does not
# reuse that script's `read_artifact`/`mirror_check` functions, which are
# STRUCTURAL-comparison machinery this script has no use for.
#
# THE DETECT DEMONSTRATION (docs/dev/learnings.md §3). Performed once,
# 2026-08-26, in a SCRATCH copy under the session scratchpad (never this
# worktree's own `src/`): `dfa_table_name` (src/gen/emit_dfa.c:2288-2296)
# returns `"mixed"` when the forward and reverse machines took different
# table forms. Changed the final `return "mixed";` to
# `return f ? "premultiplied" : "indexed";` (collapse "mixed" into whatever
# the FORWARD machine chose) in the scratch copy, rebuilt `build/pcrec`,
# and ran this script's FULL synthetic-witness section against the
# sabotaged binary (`PCREC=<sabotaged binary> bash
# tests/codegen/run_form_census.sh`, full corpus, so the "mixed" witness
# ran alongside the (unaffected) "indexed" one and the rest of the census):
#
#     census: SYNTHETIC WITNESS '[01]*1[01]{13}' (flags: none) for RX_DFA_TABLE "mixed"...
#     FAIL: census: synthetic witness '[01]*1[01]{13}' (flags: none) was
#       built to prove RX_DFA_TABLE "mixed" is reachable, but the artifact
#       stamps RX_DFA_TABLE "indexed" instead — "mixed" is a form nobody
#       can reach on this tree
#     census: SYNTHETIC WITNESS '(?:[a-z]+)@(?:[a-z]+)' (flags: --harness=no-premul-table) for RX_DFA_TABLE "indexed"...
#       synthetic-only: RX_DFA_TABLE "indexed" <- '(?:[a-z]+)@(?:[a-z]+)' (flags: --harness=no-premul-table)
#     FAIL: census: 'D:RX_DFA_TABLE=mixed' has ZERO population (corpus AND
#       no synthetic witness) — a form nobody can reach, or the spec lists
#       a value nothing produces any more
#     checks passed: 0
#
# ("indexed" rather than "premultiplied" because the k=13 witness's FORWARD
# machine is the one that exceeds the 65,535-entry bound, so `f` is false in
# the sabotaged branch — the sabotage still fires, on the value it was
# built to fire on, just not the value a first guess at the branch's
# arithmetic would name; recorded exactly as measured, not as first
# predicted.) Named the exact value ("mixed") and the exact witness pattern
# whose whole reason for existing is producing it, TWICE — once from the
# witness's own local check, once from the completeness loop that would
# have caught it even if the witness function's own assertion had a bug.
# The scratch tree was deleted
# immediately after (never built inside this worktree, never committed).
#
# Usage: bash tests/codegen/run_form_census.sh
# Env: PCREC, CC (unused directly — compile-only, no gcc, like
#      run_dfa_stamps.sh's own corpus sweep), PROCS (shard count, default
#      tests/lib/procs_default.sh's count — [CORPUS-PCAP]), KEEP=1 to keep
#      the work directory.

set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
export LC_ALL=C   # K35

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
. "$ROOT_DIR/tests/lib/gen_timeout.sh"
. "$ROOT_DIR/tests/lib/procs_default.sh"   # [CORPUS-PCAP] perf-core count on darwin, else NCPU
export WATCHDOG_SECTION="form_census"

PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
KEEP="${KEEP:-0}"

if [ ! -x "$PCREC" ]; then
    echo "run_form_census.sh: $PCREC not built — run 'make' first" >&2
    exit 1
fi

WORKDIR="$(mktemp -d "${TMPDIR:-/tmp}/pcrec-formcensus.XXXXXX")"
cleanup() { [ "$KEEP" = "1" ] || rm -rf "$WORKDIR"; }
trap cleanup EXIT

fail=0
bad() { echo "FAIL: census: $1" >&2; fail=1; }

t_start=$(date +%s)

# ---------------------------------------------------------------------------
# §1 THE CORPUS POPULATION (K35: LC_ALL=C, never the ambient locale)
# ---------------------------------------------------------------------------
grep -rhE '^pattern ' "$ROOT_DIR/tests" 2>/dev/null | sed 's/^pattern //' \
    | LC_ALL=C sort -u > "$WORKDIR/pats"
npat="$(wc -l < "$WORKDIR/pats")"
# Same shape as run_dfa_stamps.sh's own floor: ~95% of what this tree
# measures at delivery (2,772, 2026-08-25/26) — a shrink below it is a
# population change to investigate, not silently re-pin.
if [ "$npat" -lt 2620 ]; then
    bad "corpus extraction found only $npat patterns, below the 2620 floor (K35 — a locale regression or a real shrink)"
    echo "checks passed: 0"; echo "checks failed: 1"; exit 1
fi
echo "census: $npat corpus patterns (LC_ALL=C sort -u over tests/**/*.rxt)"

# ---------------------------------------------------------------------------
# §2 THE SHARDED SWEEP — every pattern, DEFAULT engine AND --engine=vm
# ---------------------------------------------------------------------------
NSHARD="${PROCS:-$PROCS_DEFAULT}"
[ "$NSHARD" -ge 1 ] 2>/dev/null || NSHARD=1
mkdir -p "$WORKDIR/sh" "$WORKDIR/tally"
# tests/lib/shard_split.sh, not GNU `split -n` (BSD split has no -n; the old
# `|| cp pats sh/p00; NSHARD=1` fallback made darwin silently serial).
. "$ROOT_DIR/tests/lib/shard_split.sh"
shard_split "$NSHARD" "$WORKDIR/pats" "$WORKDIR/sh/p" || exit 1
NSHARD="$SHARD_COUNT"

cat > "$WORKDIR/worker.sh" <<'WORKER'
#!/usr/bin/env bash
# One shard. Reads patterns on stdin, writes tally TOKENS to stdout — one
# per fact observed, `sort | uniq -c` on the merged stream is the whole
# reduction (no shared counter across processes, run_dfa_stamps.sh's own
# discipline).
set -u
. "$ROOT_DIR/tests/lib/gen_timeout.sh" >/dev/null 2>&1
command -v pcrec_run >/dev/null || { echo "BAD_WORKER pcrec_run"; exit 1; }
art="$WORKDIR/a.$$.c"
trap 'rm -f "$art"' EXIT

# stamp <artifact-file> <name> -> prints the #define's string/hex value, or
# nothing if absent. String stamps come back WITHOUT quotes; hex stamps
# (the three OR-masks) come back as the raw 0x... token.
stamp() {
    sed -n "s/^#define $2 \"\\([^\"]*\\)\"\$/\\1/p; s/^#define $2 \\(0x[0-9a-fA-F]*u\\{0,1\\}\\)\$/\\1/p; s/^#define $2 \\([0-9][0-9]*\\)\$/\\1/p" "$1" | head -1
}

while IFS= read -r pat; do
    # ---- DEFAULT (auto) engine ------------------------------------------
    if pcrec_run "$PCREC" --features all -p rx -o "$art" --pattern "$pat" >/dev/null 2>&1; then
        eng="$(stamp "$art" RX_ENGINE)"
        [ -n "$eng" ] && echo "D:RX_ENGINE=$eng"
        scan="$(stamp "$art" RX_DFA_SCAN)"
        pf="$(stamp "$art" RX_DFA_PREFILTER)"
        tbl="$(stamp "$art" RX_DFA_TABLE)"
        # [ENG-ABS] axis G. Unlike the four above it is NOT on a VM hybrid —
        # its iff is `RX_ENGINE "dfa"` (spec §6.3), because it describes the
        # `<prefix>_match` ENTRY rather than a DFA scan — so it deliberately
        # does not join the TRIPLE below, whose members are all scan facts.
        mf="$(stamp "$art" RX_DFA_MATCH)"
        [ -n "$scan" ] && echo "D:RX_DFA_SCAN=$scan"
        [ -n "$pf" ] && echo "D:RX_DFA_PREFILTER=$pf"
        [ -n "$tbl" ] && echo "D:RX_DFA_TABLE=$tbl"
        [ -n "$mf" ] && echo "D:RX_DFA_MATCH=$mf"
        # [START-LANDING] the RECOVER slot's stamp (how the search recovers the
        # match start), on every DFA-scan artifact like the scan facts.
        st="$(stamp "$art" RX_DFA_START)"
        [ -n "$st" ] && echo "D:RX_DFA_START=$st"
        if [ -n "$scan" ] && [ -n "$pf" ] && [ -n "$tbl" ]; then
            echo "D:TRIPLE=$scan,$pf,$tbl"
        fi
        vmpf="$(stamp "$art" RX_VM_PREFILTER)"
        [ -n "$vmpf" ] && echo "D:RX_VM_PREFILTER=$vmpf"
        # [K291] who finishes a hybrid's search: the prefilter stamp alone does
        # not say the VM search behind it is still emitted
        [ "$vmpf" = hybrid ] && echo "D:HYBRID_VM_SEARCH=$(stamp "$art" RX_VM_SEARCH)"
        [ -n "$eng" ] && [ -n "$vmpf" ] && echo "D:PAIR=$eng,$vmpf"
        [ -n "$eng" ] && [ -z "$vmpf" ] && echo "D:PAIR=$eng,-"
        ceil="$(stamp "$art" RX_VM_PRUNE_CEILING)"
        [ -n "$ceil" ] && echo "D:RX_VM_PRUNE_CEILING=$ceil"
        rungs="$(stamp "$art" RX_VM_RUNGS)"
        strats="$(stamp "$art" RX_VM_STRATS)"
        prunes="$(stamp "$art" RX_VM_PRUNES)"
        if [ -n "$rungs" ]; then
            v=$(( ${rungs%u} ))
            for b in 0 1 2 3 4; do
                if [ $(( (v >> b) & 1 )) -eq 1 ]; then echo "D:RX_VM_RUNGS_BIT$b=set"; else echo "D:RX_VM_RUNGS_BIT$b=clear"; fi
            done
        fi
        if [ -n "$strats" ]; then
            v=$(( ${strats%u} ))
            for b in 0 1; do
                if [ $(( (v >> b) & 1 )) -eq 1 ]; then echo "D:RX_VM_STRATS_BIT$b=set"; else echo "D:RX_VM_STRATS_BIT$b=clear"; fi
            done
        fi
        if [ -n "$prunes" ]; then
            v=$(( ${prunes%u} ))
            for b in 0 1; do
                if [ $(( (v >> b) & 1 )) -eq 1 ]; then echo "D:RX_VM_PRUNES_BIT$b=set"; else echo "D:RX_VM_PRUNES_BIT$b=clear"; fi
            done
        fi
        am="$(stamp "$art" RX_ALTCLS_MERGES)"
        af="$(stamp "$art" RX_ALTCLS_FACTORED)"
        [ -n "$am" ] && echo "D:RX_ALTCLS_MERGES=$([ "$am" -gt 0 ] && echo '>0' || echo '0')"
        [ -n "$af" ] && echo "D:RX_ALTCLS_FACTORED=$([ "$af" -gt 0 ] && echo '>0' || echo '0')"
        # [FORM-CHAR] the fold form's activity count, RX_ALTCLS_MERGES'
        # banded shape (>0 / 0): the census's job is "can the form still be
        # reached", not the per-artifact count.
        cf="$(stamp "$art" RX_VM_CLS_FOLDS)"
        [ -n "$cf" ] && echo "D:RX_VM_CLS_FOLDS=$([ "$cf" -gt 0 ] && echo '>0' || echo '0')"
    else
        echo "D:REFUSED=1"
    fi

    # ---- FORCED --engine=vm, the WIDER population for VM-only stamps ---
    if pcrec_run "$PCREC" --features all --engine=vm -p rx -o "$art" --pattern "$pat" >/dev/null 2>&1; then
        vmpf="$(stamp "$art" RX_VM_PREFILTER)"
        [ -n "$vmpf" ] && echo "V:RX_VM_PREFILTER=$vmpf"
        cf="$(stamp "$art" RX_VM_CLS_FOLDS)"
        [ -n "$cf" ] && echo "V:RX_VM_CLS_FOLDS=$([ "$cf" -gt 0 ] && echo '>0' || echo '0')"
        ceil="$(stamp "$art" RX_VM_PRUNE_CEILING)"
        [ -n "$ceil" ] && echo "V:RX_VM_PRUNE_CEILING=$ceil"
        rungs="$(stamp "$art" RX_VM_RUNGS)"
        strats="$(stamp "$art" RX_VM_STRATS)"
        prunes="$(stamp "$art" RX_VM_PRUNES)"
        if [ -n "$rungs" ]; then
            v=$(( ${rungs%u} ))
            for b in 0 1 2 3 4; do
                if [ $(( (v >> b) & 1 )) -eq 1 ]; then echo "V:RX_VM_RUNGS_BIT$b=set"; else echo "V:RX_VM_RUNGS_BIT$b=clear"; fi
            done
        fi
        if [ -n "$strats" ]; then
            v=$(( ${strats%u} ))
            for b in 0 1; do
                if [ $(( (v >> b) & 1 )) -eq 1 ]; then echo "V:RX_VM_STRATS_BIT$b=set"; else echo "V:RX_VM_STRATS_BIT$b=clear"; fi
            done
        fi
        if [ -n "$prunes" ]; then
            v=$(( ${prunes%u} ))
            for b in 0 1; do
                if [ $(( (v >> b) & 1 )) -eq 1 ]; then echo "V:RX_VM_PRUNES_BIT$b=set"; else echo "V:RX_VM_PRUNES_BIT$b=clear"; fi
            done
        fi
    else
        echo "V:REFUSED=1"
    fi
done
WORKER

export ROOT_DIR WORKDIR PCREC
running=0
# [MACPORT] `wait -n` is bash 4.3+ and silently no-ops on this box's bash
# 3.2 — FIFO-throttle on tracked pids instead (tests/lib/run_san_group.sh's
# own precedent for the identical gap).
pids=()
for f in "$WORKDIR"/sh/p*; do
    [ -f "$f" ] || continue
    bash "$WORKDIR/worker.sh" < "$f" > "$WORKDIR/tally/$(basename "$f").out" 2>"$WORKDIR/tally/$(basename "$f").err" &
    pids+=("$!")
    running=$((running + 1))
    if [ "$running" -ge "$NSHARD" ]; then
        wait "${pids[0]}" 2>/dev/null || true
        pids=("${pids[@]:1}")
        running=$((running - 1))
    fi
done
wait

for f in "$WORKDIR"/tally/*.err; do
    [ -s "$f" ] && cat "$f" >&2
done
cat "$WORKDIR"/tally/*.out > "$WORKDIR/tally_all"
if grep -q '^BAD_WORKER' "$WORKDIR/tally_all"; then
    bad "a worker could not load pcrec_run — extraction is broken, not merely a compile failure"
    echo "checks passed: 0"; echo "checks failed: 1"; exit 1
fi

t_sweep=$(date +%s)
LC_ALL=C sort "$WORKDIR/tally_all" | LC_ALL=C uniq -c | LC_ALL=C sort -rn > "$WORKDIR/counts"

echo
echo "== census: corpus sweep ($((t_sweep - t_start))s, $npat patterns x 2 engine requests) =="
column -t "$WORKDIR/counts" 2>/dev/null || cat "$WORKDIR/counts"

# ---------------------------------------------------------------------------
# §3 FLOORS — every value WITH corpus witnesses gets one, generous (K35: a
# floor a later change can only cross LOUDLY, never an exact count).
# ---------------------------------------------------------------------------
count_of() {   # count_of <exact tally token>
    awk -v t="$2" '$2==t{print $1; found=1} END{if(!found) print 0}' "$WORKDIR/counts" \
        | awk '{s+=$1} END{print s+0}'
}
floor_check() {   # floor_check <token> <floor>
    local tok="$1" floor="$2" n
    n="$(count_of x "$tok")"
    if [ "$n" -lt "$floor" ]; then
        bad "population floor crossed: '$tok' has $n witnesses, floor is $floor"
    else
        echo "  floor OK: $tok = $n (floor $floor)"
    fi
}

echo
echo "== census: floors (every value the corpus reaches) =="
# Selection facts (a) — present on every DFA-containing artifact.
floor_check "D:RX_ENGINE=dfa"                 400
floor_check "D:RX_ENGINE=vm"                  1000
floor_check "D:RX_DFA_SCAN=unanchored"        1400
floor_check "D:RX_DFA_SCAN=attempt"           250
floor_check "D:RX_DFA_PREFILTER=none"         500
# [OPT-K] (2026-08-28, abi 9) put two candidates at the HEAD of the prefilter
# list, so ~75 memchr witnesses and some byte-class ones became offset-set
# forms: memchr measured 900+ → 825 on the union sweep (floor re-derived,
# rounded down), offset-set 360, offset-set-bounded 40 (floored on first
# sight — K35: every value the corpus reaches gets a floor in the same change).
floor_check "D:RX_DFA_PREFILTER=memchr"       590
floor_check "D:RX_DFA_PREFILTER=byte-class"   250
# [OPT-LITSCAN] S1 (2026-09-25, abi 36) put the run-pinned pair ahead of
# both: pinned-run artifacts with no k-set leave memchr[-bounded] and those
# whose k-set scans the run leave offset-set[-bounded]. Measured on this
# census at the S1 build: memchr 872, offset-set 322 (floor re-derived
# 300 -> 290), offset-set-bounded 34, run-pinned 150, run-pinned-bounded
# 14 (both floored on first sight, K35).
floor_check "D:RX_DFA_PREFILTER=offset-set"   230
floor_check "D:RX_DFA_PREFILTER=offset-set-bounded" 16
# [FIND-TIE] (2026-09-28, merge 72e3ae41, abi 43->44) legitimately re-derives
# run-pinned's floor, by mechanism (lane rpfloor, docs/dev/lanes/
# rpfloor_report.md): `pf_run_applies_common` (src/gen/emit_dfa.c ~5357)
# requires `pin.o + r->idx` (the run reader's OWN chosen scan offset,
# `pcrec_find_run_scan_index`, src/core/findings.c) to equal
# `o->walk->k[o->sel[o->scan]].k` (the offset-set walk's OWN chosen scan
# offset, an INDEPENDENT cost-greedy selection, `pcrec_prefix_ksets`,
# src/opt/prefix_k.c ~209-322, whose own ties keep its first-found/leftmost
# candidate, unchanged by FIND-TIE). FIND-TIE flipped ONLY the run reader's
# own data-tie rule from leftmost to rightmost (D126 Q4: a PICK's tie must
# equal its own NONE answer) — so on any pattern whose run bytes tie in rate
# (measured broad: FIND-TIE's own report calls out that the DEFAULT
# byte-rate table ties every zero-count byte at its floor, so the DEFAULT
# axis this census compiles under is squarely in scope), the two
# independently-computed offsets now disagree and the identity clause fails,
# dropping the artifact to offset-set/memchr/etc instead. Confirmed by
# direct A/B (pcrec built at 4666ba54 vs 72e3ae41): population 165 -> 117,
# exactly 48 corpus patterns move (`(a)(bb)(ccc)`, `SS`, `\(\)`,
# `(abc)(abc)`, ... — every witness answer-identical, matches unchanged,
# only the emitted form moves), and 165->117 is the WHOLE drop from the S1
# build's own 150/155 baseline — nothing between 72e3ae41 and today's main
# (eee1d36a) moves it further (main measures 117 directly; U2's own -4
# lands on top of that, 117->113, a distinct further application of the
# same mechanism to U2's newly-exact one-char-lookaround DFA machines).
# Floored per K35's convention (~85-90% margin, matching offset-set's own
# 290/322): 100 clears both main's 117 and U2's 113 with margin to spare.
floor_check "D:RX_DFA_PREFILTER=run-pinned"   46
# [OPT-REVEND] L2 (2026-10-10, abi 73) legitimately re-derives
# run-pinned-bounded's floor, by mechanism (lane revfloor, docs/dev/lanes/
# revfloor_report.md): the rev-end locator (tuning.md §2.46) takes every
# END-PINNED artifact before the forward prefilter ladder is asked, so the
# eleven corpus patterns that were run-pinned-bounded AND end-pinned
# (`abc$`, `abc\z`, `abc\Z`, `log$`, `/user$`, `/user\z`, `foo\b\z`,
# `(abc)$`, `(ab)(c)$`, `(foo|foobar)$`, `(log|login|logout)$`) now stamp
# RX_DFA_SCAN "rev-end" / RX_DFA_PREFILTER "none". Measured by per-pattern A/B
# (main a15fb77b vs lane/revtri): 20 -> 9, exactly those eleven leave and
# nothing moves into the form. Floored at ~80% of 9 (the 14 -> 12 convention,
# rounded down).
floor_check "D:RX_DFA_PREFILTER=run-pinned-bounded" 2
# The value that took them is floored in the same change (K35: every value the
# corpus reaches gets a floor on first sight): 235 corpus patterns stamp
# RX_DFA_SCAN "rev-end" at the L2 build (triples: 219 none/premultiplied, 8
# byte-class-bounded, 5 memchr-bounded, 3 none/mixed) — floored at ~85%.
floor_check "D:RX_DFA_SCAN=rev-end"           200
# [KIT-S3] (merge 0f425c2d0, lane memfn-s3m, abi 92, triage lane axtri,
# docs/dev/lanes/axtri1031_report.md) legitimately re-derives six floors and adds
# one: the cover scan form (the kit's locate-by-cover, `locate_cover_applies`,
# src/gen/emit_dfa.c) takes 884 corpus patterns off RX_DFA_SCAN "unanchored"
# onto "cover", where each stamps RX_DFA_PREFILTER "none" and RX_DFA_START
# "attempt-start". Per-pattern A/B (main f3a3d2b7b vs 0f425c2d0, same corpus):
# every changed pattern moves to cover/none/attempt-start and nothing else
# moves. The movers came out of memchr 853 -> 696, offset-set 377 -> 270,
# offset-set-bounded 57 -> 20, run-pinned 134 -> 55, run-pinned-bounded 9 -> 3,
# end-minus-width 1,509 -> 667; floors are ~85% of the new counts (the
# memchr/offset-set/offset-set-bounded/run-pinned/run-pinned-bounded/
# end-minus-width lines above and below carry them). Cover is floored on
# first sight (K35): 884 -> 750.
floor_check "D:RX_DFA_SCAN=cover"             750
floor_check "D:RX_DFA_TABLE=premultiplied"    1500
# [ENG-ABS] (2026-08-29, abi 10) axis G. Measured on this tree: 825
# `unwrapped` and 184 `search-filter` (180 of them ENG_ATTEMPT, 4 the empty
# engine) — floored on first sight, K35's rule. The `unwrapped` floor is the
# one that matters: the form silently ceasing to be selected leaves every
# answer in the tree right and `make test-axes` green, so a COUNT is the only
# instrument that sees it.
floor_check "D:RX_DFA_MATCH=unwrapped"        780
floor_check "D:RX_DFA_MATCH=search-filter"    150
# [START-LANDING] SL2 (lane slbuild, 2026-10-10, abi 74): the RECOVER slot's
# five values, floored on first sight (K35, ~85% of this census's count at
# the SL2 build: end-minus-width 1,407, reverse-pass 1,247, attempt-start
# 504, landing 211, pinned 191).
floor_check "D:RX_DFA_START=end-minus-width"  560
floor_check "D:RX_DFA_START=reverse-pass"     1050
floor_check "D:RX_DFA_START=attempt-start"    430
floor_check "D:RX_DFA_START=landing"          180
floor_check "D:RX_DFA_START=pinned"           160
# Capacity/activity (b) — VM artifacts, DEFAULT population.
floor_check "D:RX_VM_PREFILTER=hybrid"        900
floor_check "D:RX_VM_PREFILTER=none"          150
# [K291] hybrids whose search the VM still finishes (1121 measured 2027-01-01,
# 526 on the DFA).
floor_check "D:HYBRID_VM_SEARCH=vm"           950
floor_check "D:RX_VM_PRUNE_CEILING=prefilter-window" 100
# "none" is a THIRD value this census measured live (§6.3 does not give
# RX_VM_PRUNE_CEILING a value-set TABLE the way it does RX_DFA_PREFILTER, so
# it is floored here as an observed fact rather than asserted complete
# against a documented set) — the reading is "no MRL clamp applied at all"
# (RX_VM_PRUNES both bits clear), distinct from either ceiling arithmetic.
floor_check "D:RX_VM_PRUNE_CEILING=none"      500
# The WIDER --engine=vm-forced population.
floor_check "V:RX_VM_PREFILTER=none"          2000
floor_check "V:RX_VM_PRUNE_CEILING=subject-end" 100
# [FORM-CHAR] the fold form's floor — THE row the plan's D82 ritual owes:
# the fold silently ceasing to be selected leaves every answer right and
# every sweep green (the form is answer-identity-preserving by
# construction), so a COUNT is the only instrument that sees it. Measured
# 2026-09-05 at landing: 11 default-axis / 23 vm-axis corpus patterns stamp
# RX_VM_CLS_FOLDS > 0 — floored generously (K35: a floor a later change can
# only cross LOUDLY). The default-axis population is small because a
# capture-free caseless literal routes to the DFA; the vm-forced one is the
# wider population the fold actually serves.
floor_check "D:RX_VM_CLS_FOLDS=>0"            6
floor_check "V:RX_VM_CLS_FOLDS=>0"            12

# ---------------------------------------------------------------------------
# §4 SYNTHETIC WITNESSES — required for every §6.3 value with ZERO corpus
# population. Two turned up MEASURED (not assumed) this session:
#
#   - "mixed" (tuning.md §2.13's own documented likely-first case): the
#     corpus's largest machine is 40,010 entries, strictly inside the
#     65,535-entry bound both machines must separately clear for "mixed"
#     (forward/reverse disagreeing) to appear, so the corpus alone never
#     produces it.
#   - "indexed": every DFA-containing corpus artifact is small enough that
#     the pre-multiplied form ALWAYS wins by default ([OPT-3] ships it ON),
#     so plain "indexed" turned up as a SECOND zero-population value the
#     first run of this script found — not documented as a likely gap
#     anywhere, which is exactly why the completeness loop below exists
#     rather than a hand-picked list of "the ones we expect to be empty".
#     `--harness=no-premul-table` (§2.13's own test lever) is the direct witness: it
#     forces the indexed form on ANY DFA-containing pattern.
#
# declare -A SYN_OK tracks which values a synthetic witness actually
# produced, so the completeness loop below never needs a hand-maintained
# exclusion list — a value is clean if EITHER the corpus floor above fired
# OR its own synthetic witness (right here) confirmed the stamp.
# ---------------------------------------------------------------------------
echo
echo "== census: synthetic witnesses (zero corpus population; asserted here) =="
declare -A SYN_OK=()

synthetic_table_witness() {   # synthetic_table_witness <pattern> <extra-flags> <want-value>
    local pat="$1" flags="$2" want="$3"
    local tok="D:RX_DFA_TABLE=$want"
    local seen; seen="$(count_of x "$tok")"
    if [ "$seen" -gt 0 ]; then
        echo "  $tok now has $seen CORPUS witnesses — the synthetic below is redundant but still asserted (never silently dropped)"
    fi
    echo "census: SYNTHETIC WITNESS '$pat' (flags: ${flags:-none}) for RX_DFA_TABLE \"$want\"..."
    local wart="$WORKDIR/witness_$want.c"
    # a --harness= lever runs the harness binary (beside $PCREC, same sources)
    # shellcheck disable=SC2086
    if ! pcrec_run "$PCREC" -p rx --no-captures $flags -o "$wart" --pattern "$pat" >/dev/null 2>&1; then
        bad "synthetic witness '$pat' (flags: ${flags:-none}) failed to compile at all — the witness itself is broken, not merely unreachable"
        return
    fi
    local wv; wv="$(sed -n 's/^#define RX_DFA_TABLE "\([^"]*\)"$/\1/p' "$wart")"
    if [ "$wv" = "$want" ]; then
        SYN_OK["$tok"]=1
        echo "  synthetic-only: RX_DFA_TABLE \"$want\" <- '$pat' (flags: ${flags:-none})"
    else
        bad "synthetic witness '$pat' (flags: ${flags:-none}) was built to prove RX_DFA_TABLE \"$want\" is reachable, but the artifact stamps RX_DFA_TABLE \"$wv\" instead — \"$want\" is a form nobody can reach on this tree"
    fi
}

synthetic_table_witness '[01]*1[01]{13}' '' 'mixed'
synthetic_table_witness '(?:[a-z]+)@(?:[a-z]+)' '--harness=no-premul-table' 'indexed'

# Every OTHER §6.3 value is asserted to have EITHER a corpus floor above OR
# a synthetic witness — checked here so a value dropped from BOTH lists
# above is caught by name rather than by silent omission.
declare -A KNOWN_VALUES=(
    ["D:RX_ENGINE=vm"]=1 ["D:RX_ENGINE=dfa"]=1
    ["D:RX_DFA_SCAN=unanchored"]=1 ["D:RX_DFA_SCAN=attempt"]=1 ["D:RX_DFA_SCAN=empty"]=1 ["D:RX_DFA_SCAN=rev-end"]=1
    ["D:RX_DFA_PREFILTER=none"]=1 ["D:RX_DFA_PREFILTER=memchr"]=1
    ["D:RX_DFA_PREFILTER=byte-class"]=1 ["D:RX_DFA_PREFILTER=memchr-bounded"]=1
    ["D:RX_DFA_PREFILTER=byte-class-bounded"]=1
    ["D:RX_DFA_PREFILTER=offset-set"]=1 ["D:RX_DFA_PREFILTER=offset-set-bounded"]=1
    ["D:RX_DFA_PREFILTER=run-pinned"]=1 ["D:RX_DFA_PREFILTER=run-pinned-bounded"]=1
    ["D:RX_DFA_PREFILTER=first-memchr-bounded"]=1 ["D:RX_DFA_PREFILTER=first-class-bounded"]=1
    ["D:RX_DFA_TABLE=premultiplied"]=1 ["D:RX_DFA_TABLE=indexed"]=1
    ["D:RX_DFA_TABLE=mixed"]=1 ["D:RX_DFA_TABLE=none"]=1
    ["D:RX_VM_PREFILTER=hybrid"]=1 ["D:RX_VM_PREFILTER=none"]=1
    ["D:RX_DFA_MATCH=unwrapped"]=1 ["D:RX_DFA_MATCH=search-filter"]=1
    ["D:RX_DFA_START=pinned"]=1 ["D:RX_DFA_START=end-minus-width"]=1
    ["D:RX_DFA_START=landing"]=1 ["D:RX_DFA_START=reverse-pass"]=1
    ["D:RX_DFA_START=attempt-start"]=1
)
for tok in "${!KNOWN_VALUES[@]}"; do
    n="$(count_of x "$tok")"
    if [ "$n" -eq 0 ] && [ -z "${SYN_OK[$tok]:-}" ]; then
        bad "'$tok' has ZERO population (corpus AND no synthetic witness) — a form nobody can reach, or the spec lists a value nothing produces any more"
    fi
done

# ---------------------------------------------------------------------------
# §5 THE JOINT DISTRIBUTIONS (§6.3's own two)
# ---------------------------------------------------------------------------
echo
echo "== census: (RX_DFA_SCAN, RX_DFA_PREFILTER, RX_DFA_TABLE) triples =="
grep '^D:TRIPLE=' "$WORKDIR/tally_all" | LC_ALL=C sort | LC_ALL=C uniq -c | LC_ALL=C sort -rn
echo
echo "== census: (RX_ENGINE, RX_VM_PREFILTER) pairs =="
grep '^D:PAIR=' "$WORKDIR/tally_all" | LC_ALL=C sort | LC_ALL=C uniq -c | LC_ALL=C sort -rn

# ---------------------------------------------------------------------------
t_end=$(date +%s)
echo
echo "checks passed: $([ "$fail" -eq 0 ] && echo 1 || echo 0)"
echo "checks failed: $([ "$fail" -eq 0 ] && echo 0 || echo 1)"
echo "census total wall time: $((t_end - t_start))s"
[ "$fail" -eq 0 ] || exit 1
exit 0

#!/usr/bin/env bash
# tests/codegen/run_anchored_match.sh — [ENG-ABS]: the ANCHORED MATCH-HERE
# form, held to the artifact rather than to its stamp.
#
# =========================================================================
# WHAT IS BEING DEFENDED
# =========================================================================
# `<prefix>_match` promises a match at exactly `ctx->pos`
# (docs/spec/match_api.md §3.2). A DFA artifact reaches that answer one of two
# ways, and names which in one stamp and one `rx_info` field:
#
#     #define RX_DFA_MATCH "unwrapped"      /* its own anchored machine */
#     #define RX_DFA_MATCH "search-filter"  /* the search, starts filtered */
#     rx_info.match_form = "unwrapped" | "search-filter" | NULL
#
# `"unwrapped"` is the form [OPT-2] STEP 2's measurement opened: the artifact
# carries a THIRD machine — the same subset construction over the same NFA,
# rooted at the pattern's own first state rather than at the start-anywhere
# self-loop — and runs it forward from `ctx->pos`, with no reverse pass and no
# candidate-start skip. `docs/design/dfa_engine/anchored_match_unwrapped.md` is the note;
# §3 there is the argument that the two forms report the same length on every
# input, and `make test-axes`'s `--harness=no-anchored-dfa` sweep is what tests THAT.
#
# THIS FILE TESTS THE OTHER THING: that the artifact is the shape the stamp
# says it is. Five claims, each read out of the emitted C:
#
#   §1  the named witnesses: one pattern per documented value, expectation
#       spelled HERE rather than harvested from the artifact.
#   §2  the anchored body is prefilter-free. A candidate-start skip CHOOSES
#       WHERE THE SCAN BEGINS; under a match-here the start is the caller's,
#       so a `memchr`, a `can_begin_match` walk or an `rx_ofsskip` call inside
#       `<prefix>_match` is a MISCOMPILE, not an optimization. This is r39's
#       MISCOMPILE-1 one row over — a set derived for the SCAN role reused
#       where it does not hold — and it is the reason this section exists.
#   §3  `<prefix>_match_caps` writes the dead groups itself. Under
#       `"search-filter"` those come from `emit_dead_group_fill`, which fills
#       slots 1..NCAPS-1 with PCREC_UNSET on `<prefix>_search`'s success
#       paths (K78); the
#       unwrapped form never calls that function, so the fill has to be in
#       `_match_caps` or a DFA artifact with `RX_NCAPS > 1` returns whatever
#       the caller's array held.
#   §4  the OVERFLOW ARM IS LIVE, in TWO ways since the r41 close. §4a pins
#       the shipped ceiling `PCREC_ANCHORED_MAX_STATES` (4,096) from BOTH
#       sides with cheap 4,001- and 4,201-state machines, from which
#       `tests/resource`'s four 20,001-30,001-state shapes — the arm's real
#       population, and one no `.rxt` corpus or size-log row contains —
#       follow arithmetically. §4b keeps the lowered-cap reference compiler as
#       the control that the arm behaves the same way at a cap no real shape
#       reaches. Before r41's S1 the arm had ZERO reachable population; that
#       is what the ceiling changed.
#       §4c ([COVER-CAP] stage 2) holds the ceiling LOWER-ONLY by -D: known.c
#       alone at the kit's declared positions bound + 2 must fail on the cover
#       seam's assertion, by its message (mech S3266).
#   §5  the corpus census, with every population PINNED. The vacuity this
#       row is most exposed to is the form silently ceasing to be selected:
#       every answer in the tree would stay right, `make test-axes` would stay
#       green (its claim is that the denied and default builds AGREE, and with
#       nothing to deny they are the same build), and the row's measured gain
#       would simply be gone. Only a COUNT catches that.
#
# =========================================================================
# THE CONTROL DOES NOT SHARE A SOURCE WITH WHAT IT CONTROLS
# =========================================================================
# docs/dev/learnings.md §3. Every verdict below is derived from the EMITTED
# MATCHER TEXT — the anchored tables, the scan loop, the entry bodies — and
# compared against the stamp. The two come out of different write sites in the
# emitter (`emit_dfa_stamps` writes the macro, `pcrec_emit_dfa_anchored_match` writes
# the body), so a stamp that drifts from the mechanism it names is a RED here.
#
# The DISCRIMINATOR for "this artifact carries the anchored machine" is the
# emitted table `<prefix>_anchored_next_state[` — matcher text — never the
# stamp. Reading the stamp to decide which artifacts to check the stamp on is
# the circularity `run_dfa_stamps.sh`'s own note refuses.

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
CC="${CC:-cc}"
KEEP="${KEEP:-0}"
. "$ROOT_DIR/tests/lib/gen_timeout.sh"   # [K37] pcrec_run / gen_cc / gen_run
. "$ROOT_DIR/tests/lib/lib_srcs.sh"   # [MEMFN] R4a: the library's source list (src/ + memfn/src/)
. "$ROOT_DIR/tests/lib/procs_default.sh"   # [CORPUS-PCAP] perf-core count on darwin, else NCPU
. "$ROOT_DIR/tests/lib/c_artifact_cmp.sh"   # cmp_c_artifacts (adm71 item 5)

WORKDIR="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"
cleanup() {
    if [ "$KEEP" = "1" ]; then echo "anchored-match: KEEP=1, temp dir: $WORKDIR" >&2
    else rm -rf "$WORKDIR"; fi
}
trap cleanup EXIT

pass=0; fail=0
ok()  { echo "PASS: $1"; pass=$((pass + 1)); }
bad() { echo "FAIL: $1" >&2; fail=$((fail + 1)); }

[ -x "$PCREC" ] || { echo "FAIL: anchored-match: no compiler at $PCREC — run \`make\` first" >&2; exit 1; }

# THE DOCUMENTED VALUE SET, spelled here so this file states the contract it
# checks rather than accepting whatever the emitter says
# (docs/spec/match_api.md §6.3). A new value needs a spec hunk and a line here,
# in the same change.
MATCH_VALUES="unwrapped search-filter nomatch"

emit() { # emit <outfile> <pattern> [extra pcrec args...]
    local out="$1" pat="$2"
    shift 2
    pcrec_run "$PCREC" -p rx --no-captures --features all "$@" \
        -o "$out" --pattern "$pat" >/dev/null 2>&1
}

stamp()  { grep -m1 '^#define RX_DFA_MATCH "' "$1" | cut -d'"' -f2; }
mirror() { grep -m1 '^    \.match_form = ' "$1" \
             | sed 's/^    \.match_form = //; s/,$//; s/^"//; s/"$//'; }
# THE MECHANISM, from matcher text alone.
# [CC-DIFF] STEP 1(b): the raw table declaration (rx_anchored_next_state[)
# is NOT a fold-safe existence signal any more -- the uniform-table fold can
# legitimately remove BOTH the anchored transition table and its accept
# table while the anchored (match-here) machine itself is genuinely still
# there (e.g. a nullable body under a Kleene star folds both to constants:
# rx_anchored_step always returns 65535, rx_anchored_accepts always returns
# 1). typedef rx_anchored_state is emitted unconditionally whenever the
# machine exists, fold or no fold, and is absent whenever it does not
# (verified: 'search-filter'/'attempt'/'empty' artifacts carry neither the
# typedef nor either table) -- so it is the signal every existence check
# here actually wants, and every call site below is an existence check, not
# a claim about the table specifically.
has_anchored_tbl() { grep -qE '^typedef (unsigned|int) rx_anchored_state;' "$1"; }
# The `<prefix>__match` PRIVATE body (abi 115, U3 3d-C: `<prefix>_match` is a
# forwarder), from its signature to the closing brace at column 0 — the region every §2/§3 claim is read out of.
match_body()      { sed -n '/^ptrdiff_t rx__match(const rx_ctx \*ctx)$/,/^}$/p' "$1"; }
match_caps_body() { sed -n '/^ptrdiff_t rx__match_caps(const rx_ctx \*ctx, /,/^}$/p' "$1"; }

# =========================================================================
# §1 THE NAMED WITNESSES — one pattern per documented value
# =========================================================================
# Expectations are LITERALS from docs/design/dfa_engine/anchored_match_unwrapped.md §5.1
# and docs/spec/match_api.md §3.2, never read back out of the artifact. Every
# row also asserts the MECHANISM, so a witness cannot pass by stamping a value
# whose machinery is absent.
witness() { # witness <label> <pattern> <expected value> <expect table: y|n> [args...]
    local lbl="$1" pat="$2" want="$3" tbl="$4"; shift 4
    local f="$WORKDIR/w.c"
    emit "$f" "$pat" "$@" || { bad "§1 [$lbl] '$pat' did not compile"; return; }
    local got; got="$(stamp "$f")"
    case " $MATCH_VALUES " in *" $got "*) ;; *)
        bad "§1 [$lbl] '$pat' stamps RX_DFA_MATCH \"$got\", which is not one of the documented values ($MATCH_VALUES) — spec §6.3 and this file must move together"
        return ;;
    esac
    [ "$got" = "$want" ] || bad "§1 [$lbl] '$pat' stamps \"$got\", expected \"$want\""
    local m; m="$(mirror "$f")"
    [ "$m" = "$got" ] || bad "§1 [$lbl] the rx_info mirror reads '$m' where the macro reads '$got' — one derivation written twice, so a disagreement is an emitter defect (spec §6.3)"
    if [ "$tbl" = y ]; then
        has_anchored_tbl "$f" \
            || bad "§1 [$lbl] stamps \"unwrapped\" but emits NO rx_anchored_next_state table — the stamp and the mechanism have come apart"
    else
        has_anchored_tbl "$f" \
            && bad "§1 [$lbl] stamps \"$got\" but emits an rx_anchored_next_state table — a machine no entry runs, paid for on every artifact"
    fi
}

witness "plain literal-led"  'foo[0-9]+bar'   unwrapped     y
witness "class-led"          '[a-z]+@[a-z]+'  unwrapped     y
witness "word boundary"      '\bfoo\b'        unwrapped     y
witness "end-anchored"       'foo\z'          unwrapped     y
witness "eol view"           'foo$'           unwrapped     y
witness "attempt engine"     '^foo'           search-filter n
witness "attempt via \\G"    '\Gfoo'          search-filter n
witness "empty engine"       '\B\b'           nomatch n
witness "deny flag"          'foo[0-9]+bar'   search-filter n --harness=no-anchored-dfa
[ "$fail" -eq 0 ] && ok "§1 nine named witnesses stamp the documented value, mirror it in rx_info, and carry (or do not carry) the anchored table accordingly"

# THE NEGATIVE CONTROL FOR THE WHOLE FILE. Without it every §1 row above would
# pass just as well on a compiler in which `unwrapped` is never selected —
# `search-filter` is a legitimate value and four of the nine rows expect it.
# The deny-flag row and this one differ in exactly one flag, so a build in
# which the form is dead makes them EQUAL and this goes red.
emit "$WORKDIR/on.c"  'foo[0-9]+bar'
emit "$WORKDIR/off.c" 'foo[0-9]+bar' --harness=no-anchored-dfa
# cmp_c_artifacts (tests/lib/c_artifact_cmp.sh), not a raw cmp: "on.c" and
# "off.c" are different -o BASENAMES, so a raw cmp differs on the
# #include "<basename>.h" line alone -- the trap this file's own header
# already documents finding once (adm71 item 5, 2026-09-19: this negative
# control was a SECOND, unfixed instance of it, structurally unable to
# ever report "identical" regardless of whether --harness=no-anchored-dfa still
# does anything).
if cmp_c_artifacts "$WORKDIR/on.c" "$WORKDIR/off.c"; then
    bad "§1 the default and --harness=no-anchored-dfa artifacts for 'foo[0-9]+bar' are IDENTICAL — the axis has nothing to deny, so every row in this file is comparing a build against itself (docs/dev/learnings.md §3)"
else
    ok "§1 the axis has a live difference to deny (default vs --harness=no-anchored-dfa artifacts differ)"
fi

# =========================================================================
# §2 THE ANCHORED BODY IS PREFILTER-FREE
# =========================================================================
# The claim, from the note's §3.7: a candidate-start skip is sound for a SEARCH
# (a skipped position is one no match can begin at) and WRONG for a match-here,
# where the start is given. `<prefix>_search` may and does carry one; the
# anchored body must not. Read from the BODY REGION, so a `memchr` in the
# search 200 lines above cannot make this pass or fail.
#
# The three markers are the three prefilter mechanisms the emitter has:
# `memchr(subject + scan_position` (the memchr arms), `rx_can_begin_match[`
# (the bitmap arms) and `rx_ofsskip(` ([OPT-K]'s offset-set arms); since
# [START-SET] stage 3 a fourth, `rx_start_bytes[` (the DFA hat's set form,
# whose one-byte form is a memchr arm already).
pf_scan() { # pf_scan <label> <pattern> [extra pcrec args...]
    local lbl="$1" pat="$2" f="$WORKDIR/p.c" body
    shift 2
    emit "$f" "$pat" "$@" || { bad "§2 [$lbl] '$pat' did not compile"; return; }
    has_anchored_tbl "$f" || { bad "§2 [$lbl] '$pat' has no anchored machine to check — pick a witness that selects the form"; return; }
    body="$(match_body "$f")"
    [ -n "$body" ] || { bad "§2 [$lbl] could not extract the rx_match body — the entry's signature moved and this section is now vacuous"; return; }
    printf '%s\n' "$body" | grep -q 'memchr(subject + scan_position' \
        && bad "§2 [$lbl] '$pat' emits a memchr candidate-start skip INSIDE rx_match — the skip chooses where the scan begins, and under a match-here the start is the caller's (docs/design/dfa_engine/anchored_match_unwrapped.md §3.7)"
    printf '%s\n' "$body" | grep -q 'rx_can_begin_match\[' \
        && bad "§2 [$lbl] '$pat' emits the can_begin_match bitmap walk INSIDE rx_match — same defect, bitmap arm"
    printf '%s\n' "$body" | grep -q 'rx_start_bytes\[' \
        && bad "§2 [$lbl] '$pat' emits the [START-SET] start_bytes walk INSIDE rx_match — same defect, the DFA hat's set arm"
    printf '%s\n' "$body" | grep -q 'rx_ofsskip(' \
        && bad "§2 [$lbl] '$pat' calls the [OPT-K] offset-k skip INSIDE rx_match — same defect, offset-set arm"
    # ...and the POSITIVE half: the search this artifact carries DOES have one,
    # so the absence above is a property of the anchored body and not of a
    # compiler that emits no prefilters at all. [FINDALL-NEXT] I1: the search
    # body is `rx__find` where a prologue split exists; since iterfix2 (EMIT-1,
    # "no split without a prologue") a byte artifact carries it in `rx_search`
    # itself. Read whichever function holds it; neither found is a RED, not a
    # pass (the region is empty and the check would otherwise be vacuous).
    sbody="$(sed -n '/^static .*int rx__find(const unsigned char \*subject/,/^}$/p' "$f")"
    [ -n "$sbody" ] || sbody="$(sed -n '/^int rx__search(const unsigned char \*subject, size_t subject_length, size_t search_from, ptrdiff_t (\*capture_spans)\[2\])$/,/^}$/p' "$f")"
    [ -n "$sbody" ] || { bad "§2 [$lbl] '$pat' has neither rx__find nor an rx_search body to read — the positive half is vacuous"; return; }
    printf '%s\n' "$sbody" \
        | grep -qE 'memchr\(subject \+ scan_position|rx_can_begin_match\[|rx_start_bytes\[|rx_ofsskip\(' \
        || bad "§2 [$lbl] '$pat' has NO prefilter in its search body (rx__find or rx_search) either — this witness cannot tell 'the anchored body declines one' from 'this compiler emits none', so the negative above is vacuous"
}
pf_scan "memchr arm"    'foo[0-9]+bar'
pf_scan "bitmap arm"    '[fgh]oo[0-9]+bar'
# D172 S3 (job 600): the date shape is a fixed-width window, a `cover`
# artifact by default whose search carries no prefilter; the offset-set arm is
# the unanchored scan's, so its witness takes the cover row's deny.
pf_scan "offset-k arm"  '\d{4}-\d{2}-\d{2}' --memfn=no-window-search
pf_scan "start-set arm" '\b(?:true|false|null)\b'
[ "$fail" -eq 0 ] && ok "§2 the anchored body carries none of the four candidate-start mechanisms, on artifacts whose search carries each of them"

# The same claim ONE LEVEL DOWN: the anchored machine must not even have a
# stay-skip out of a state the SEARCH excludes for the prefilter's sake. This
# is the [ENG-ABS] bug the differential sweep found — the stay tables are named
# per machine, and a body referring to another machine's table does not even
# compile. Asserting it here makes the next direction's version of that
# mistake a named red rather than a build error in someone's harness.
badname=0
for pat in 'foo[0-9]+bar' '\bfoo\b' 'a.*=.*b' '[01]*1[01]{8}'; do
    emit "$WORKDIR/n.c" "$pat" || continue
    has_anchored_tbl "$WORKDIR/n.c" || continue
    if match_body "$WORKDIR/n.c" | grep -qE 'rx_(forward|reverse)_(next_state|is_accepting|byte_class|stay|eol_view|end_view|seed_state)'; then
        bad "§2 '$pat' — rx_match's body references a rx_forward_*/rx_reverse_* table; those are declared inside rx_search and this body is a different function (the [ENG-ABS] hardcoded-name defect)"
        badname=1
    fi
done
[ "$badname" -eq 0 ] && ok "§2 no anchored body references a forward/reverse table name"

# =========================================================================
# §3 `_match_caps` DELIVERS THE SPAN AND THE DEAD GROUPS
# =========================================================================
# `caps_out[0] == [ctx->pos, ctx->pos + length)` is spec §3.3's sentence, and
# under this form it is written rather than filtered. `RX_NCAPS > 1` on a DFA
# artifact means every group above 0 is PERMANENTLY unset (wave G's
# dead-capture elision) and the search entry's own fill (`emit_dead_group_fill`,
# on its success paths since K78) is in a function this form never calls.
f="$WORKDIR/c.c"
if emit "$f" 'foo[0-9]+bar'; then
    b="$(match_caps_body "$f")"
    [ -n "$b" ] || bad "§3 could not extract the rx_match_caps body"
    printf '%s\n' "$b" | grep -q 'capture_spans_out\[0\]\[0\] = (ptrdiff_t)ctx->pos;' \
        || bad "§3 rx_match_caps does not write caps_out[0][0] = ctx->pos — spec §3.3's own sentence"
    printf '%s\n' "$b" | grep -qF '*(unsigned __PTRDIFF_TYPE__ *)&capture_spans_out[0][1] = (unsigned __PTRDIFF_TYPE__)((ptrdiff_t)ctx->pos + rx_len);' \
        || bad "§3 rx_match_caps does not write caps_out[0][1] = ctx->pos + length"
    printf '%s\n' "$b" | grep -q 'capture_spans_out\[rx_g\]\[0\] = PCREC_UNSET;' \
        || bad "§3 rx_match_caps does not fill the dead groups with PCREC_UNSET — under this form nothing else does, and a DFA artifact with RX_NCAPS > 1 would return the caller's own array contents (wave G)"
    # UNTOUCHED ON FAILURE (A-8): every write is below the early return.
    printf '%s\n' "$b" | grep -q 'if (rx_len < 0) return rx_len;' \
        || bad "§3 rx_match_caps does not return before writing on a negative result — 'caps_out is untouched on every negative return, give-up included' (spec §3.3)"
    [ "$fail" -eq 0 ] && ok "§3 rx_match_caps writes the span from ctx->pos, fills the dead groups, and returns before any write on failure"
else
    bad "§3 the witness pattern did not compile"
fi

# A DFA ARTIFACT THAT ACTUALLY HAS DEAD GROUPS, so the loop above is checked on
# the population it exists for rather than only where RX_NCAPS is 1.
# `-o -` RATHER THAN `-o FILE`, and it is not a style choice: `RX_NCAPS` is a
# HEADER macro, so on a split output it lands in the `.h` and every grep below
# would read an empty string and report "?" — which is exactly what the first
# draft of this row did, passing its own guard for the wrong reason.
f="$WORKDIR/g.c"
if pcrec_run "$PCREC" -p rx --features all -o - \
        --pattern '(?(DEFINE)(?<g>a))(?&g)b' > "$f" 2>/dev/null \
   && [ "$(stamp "$f")" = unwrapped ]; then
    ncaps="$(grep -m1 '^#define RX_NCAPS ' "$f" | awk '{print $3}')"
    if [ "${ncaps:-1}" -gt 1 ]; then
        match_caps_body "$f" | grep -q 'PCREC_UNSET' \
            && ok "§3 the dead-group fill is present on a DFA artifact that really has dead groups (RX_NCAPS=$ncaps)" \
            || bad "§3 a DFA artifact with RX_NCAPS=$ncaps emits NO PCREC_UNSET fill in rx_match_caps — this is the population the fill exists for"
    else
        bad "§3 the dead-capture witness compiled with RX_NCAPS=${ncaps:-?} — it no longer exercises wave G's population, so the row above is only tested where the loop is empty"
    fi
else
    bad "§3 the dead-capture witness '(?(DEFINE)(?<g>a))(?&g)b' did not compile as an unwrapped DFA artifact — the population §3's loop exists for is untested"
fi

# =========================================================================
# §4a THE CEILING'S BOUNDARY, PINNED FROM BOTH SIDES
# =========================================================================
# `PCREC_ANCHORED_MAX_STATES` is 4,096 — the optional machine's OWN ceiling,
# derived at the r41 close from the corpus (largest anchored machine 2,001
# states, `a{1,2000}`) and sitting in the empty interval (2,001, 20,001)
# below `tests/resource`'s 20,001-30,001-state giant-repeat shapes.
#
# **THE PIN IS THE BOUNDARY, NOT THE CONSEQUENCE, and that is a deliberate
# change from this section's first form.** The obvious check names the four
# resource shapes and asserts each takes the fallback — but those are the
# tree's most expensive compiles (11-25 s of pcrec CPU each, which is WHY the
# ceiling exists), and putting four of them inside `make test` under
# `pcrec_run`'s 60 s WALL is exactly [TT-10]'s load-sensitivity: measured, one
# of them timed out under two concurrent invocations and the section reported
# a REFUSAL that had not happened. `a{1,4000}` and `a{1,4200}` bracket 4,096
# to within 5 %, cost under a second each, and pin the ceiling's VALUE — from
# which every one of those four shapes' membership follows arithmetically,
# since 20,001 > 4,201. A check that pins the number is stronger than one that
# pins four expensive consequences of it, and it cannot be flaky.
#
# THE POPULATION IS SEVEN, IN TWO GROUPS, and both are named because neither
# is counted anywhere else.
#
#   FOUR OUT-OF-CORPUS, the shapes S1 and S2 are about:
#   `[a-z]{0,30000}`, `a{0,25000}`, `a{0,20000}`, `(a|b){0,30000}` — 30,001 /
#   25,001 / 20,001 / 30,001 anchored states. They live in
#   `tests/resource/run_resource_tests.sh`'s bash array, no `.rxt` block holds
#   them, and `SIZELOG` writes no row for them, which is exactly how r41's S1
#   (+46 % compiler CPU) and S2 (an artifact over the size pin) escaped every
#   instrument in this tree. The design note's §7.2 has their measured CPU and
#   size both ways. They are 11-25 s compiles and are NOT run here.
#
#   THREE IN-CORPUS, under `--no-captures` only:
#   `((a)|ab){0,4000}c`, `((a)|ab){4000}c`, `((a)|bc){0,4000}d`
#   (`tests/counterk/counterk.rxt`'s 4000-count family). **These were NOT in
#   the ceiling's first derivation and finding them corrected it**: that
#   derivation used the CAPTURES-ON population, where a capture-bearing
#   pattern is VM-selected and never builds an anchored machine at all, and
#   its maximum was 2,001. Under `--no-captures` the DFA population is larger
#   (1,213 patterns select the form, against 825 captures-on) and these three
#   exceed 4,096. So "no corpus artifact loses the form" — which the first
#   draft of this comment claimed — is FALSE, and the honest statement is
#   THREE do, all of them 4000-count torture shapes whose `_match` no caller
#   optimises for. `run_anchored_diff.sh`'s compared population is the
#   standing count of the other side (1,213 → 1,210).
#
# **NONE OF THE SEVEN IS COMPILED HERE, AND THAT IS THE SECOND TIME THIS
# SECTION LEARNED IT.** The first draft compiled the four resource shapes
# (11-25 s each) and one timed out under two concurrent invocations; the
# second compiled the cheapest in-corpus one (6.5 s) and it timed out at
# load1 30 during the r41 round itself. Both times `pcrec_run`'s 60 s WALL was
# the binding constraint, both times the section reported "did NOT COMPILE" —
# a REFUSAL — for something that was a TIMEOUT, and a check that cannot tell
# its own breakage from its subject's is not a check ([TT-10]).
#
# THE BRACKET BELOW PINS THE CEILING'S VALUE TO WITHIN 5 %, and every one of
# the seven follows from it arithmetically (the smallest is 8,001 states
# against an upper bracket of 4,201). The standing IN-CORPUS pin is
# `run_anchored_diff.sh`'s compared population, printed on every run: it is
# 1,210 of 1,213 selectors, and it moves if those three shapes change form.
# That is a count this tree already pays for, against a 6.5 s compile that
# re-derives what the bracket has already established.

#
# BOTH SIDES ASSERT `RX_DFA_SCAN "unanchored"`, which is the non-vacuity: a
# witness that fell to the attempt or empty engine would reach `search-filter`
# for a DIFFERENT reason and would say nothing about the ceiling.
#
# [CHECKERS] r160 F-4: THE OVER-CEILING ROWS ARE THE STATE CAP's OPTIONAL
# DECLINE (`dfa_decline`'s DK_STATES row, src/ir/dfa.c), reached by a default
# compile: rc 0, `RX_ENGINE "dfa"` asserted explicitly, the match-here machine
# overflowed (the fallback form). An internal error on the optional decline
# path (r160's variant V2, sabotage S3861) refuses here; before r160 F-1 it
# was laundered into a silent DFA-to-VM retry (`RX_ENGINE "vm"`).
ceil_case() {   # ceil_case <pattern> <expected form> <expect table: y|n>
    local pat="$1" want="$2" tbl="$3" f="$WORKDIR/ceil.c"
    if ! emit "$f" "$pat"; then
        bad "§4a '$pat' did NOT COMPILE — a machine over its ceiling is a selection outcome, never a refusal"
        return 1
    fi
    local gs sc en; gs="$(stamp "$f")"; sc="$(grep -m1 '^#define RX_DFA_SCAN "' "$f" | cut -d'"' -f2)"
    en="$(grep -m1 '^#define RX_ENGINE "' "$f" | cut -d'"' -f2)"
    [ "$en" = dfa ] \
        || { bad "§4a '$pat' has RX_ENGINE \"$en\", not \"dfa\" — an optional machine's decline moved the ENGINE (r160 F-1's laundering class: an internal error on the decline path retried on the VM)"; return 1; }
    [ "$sc" = unanchored ] \
        || { bad "§4a '$pat' has RX_DFA_SCAN \"$sc\", not \"unanchored\" — it is not on the engine this ceiling governs, so it says nothing about the boundary"; return 1; }
    [ "$gs" = "$want" ] \
        || { bad "§4a '$pat' stamps RX_DFA_MATCH \"$gs\", expected \"$want\". Its anchored machine straddles PCREC_ANCHORED_MAX_STATES (4,096) on the '$want' side; if the ceiling moved, re-derive it from the corpus maximum rather than re-pinning this line"; return 1; }
    if [ "$tbl" = y ]; then
        has_anchored_tbl "$f" || { bad "§4a '$pat' stamps unwrapped with no anchored table"; return 1; }
    else
        has_anchored_tbl "$f" && { bad "§4a '$pat' took the fallback but still emitted an anchored table"; return 1; }
    fi
    return 0
}
ceil_ok=0
# 4,001 anchored states — UNDER the ceiling, keeps the form.
ceil_case 'a{1,4000}'     unwrapped     y && ceil_ok=$((ceil_ok + 1))
ceil_case '[a-c]{1,4000}' unwrapped     y && ceil_ok=$((ceil_ok + 1))
# 4,201 anchored states — OVER it, takes the stamped fallback.
ceil_case 'a{1,4200}'     search-filter n && ceil_ok=$((ceil_ok + 1))
ceil_case '[a-c]{1,4200}' search-filter n && ceil_ok=$((ceil_ok + 1))
[ "$ceil_ok" -eq 4 ] \
    && ok "§4a the ceiling is bracketed from BOTH sides on the ordinary build: 4,001-state machines keep the unwrapped form, 4,201-state machines take the stamped search-filter fallback with no diagnostic and no anchored table. tests/resource's four shapes (20,001-30,001 states) are above the upper bracket and are the arm's real population" \
    || bad "§4a only $ceil_ok of the 4 boundary cases held — the ceiling has moved outside (4,001, 4,201) or the fallback stopped being a selection outcome. Before the ceiling existed the overflow arm's population was ZERO and the arm was dead code"

# =========================================================================
# §4b THE SAME ARM AT A CAP NO REAL SHAPE REACHES
# =========================================================================
# §4a's four witnesses are heavy (20-30 s of compile each is why the ceiling
# exists at all), so the arm is ALSO driven on small fast patterns through a
# reference compiler with the ceiling lowered to 6 — which additionally proves
# the arm is a property of the CEILING rather than of those four shapes.
#
# WHAT THIS PROVES, and what it deliberately does not. It proves that when the
# optional build reports an overflow the compile CONTINUES, the selection sees
# it, the stamp says so, no diagnostic is produced and the ANSWERS are
# unchanged — with the fallen-back artifact byte-compared against the
# `--harness=no-anchored-dfa` build's, which is that form by construction.
REF="$WORKDIR/pcrec_capped"
REF_SRCS="$(pcrec_lib_srcs "$ROOT_DIR")"
if [ -z "$REF_SRCS" ]; then
    bad "§4b found no compiler sources under $ROOT_DIR/src for the reference build"
elif ! $CC -O0 -std=gnu11 -Wall -Wextra -I"$ROOT_DIR/lib" -I"$ROOT_DIR/src" \
        -DPCREC_ANCHORED_MAX_STATES=6 -DPCREC_DEFAULT_WINDOW_SEARCH_WIDTH=5 \
        -o "$REF" "$ROOT_DIR"/cli/main.c $REF_SRCS 2>"$WORKDIR/refbuild.log"; then
    bad "§4b could not build the -DPCREC_ANCHORED_MAX_STATES=6 reference compiler: $(head -3 "$WORKDIR/refbuild.log")"
else
    [ -s "$WORKDIR/refbuild.log" ] && bad "§4b the reference build produced warnings: $(head -3 "$WORKDIR/refbuild.log")"
    ovf=0; kept=0; diags=0; answers_moved=0
    # Patterns whose anchored machine needs MORE than 6 states, and one that
    # needs fewer — the second is the control that says the lowered cap did not
    # simply switch the form off for everything.
    for pat in 'foobarbazqux' 'abcdefghij[0-9]+' 'a[bc]d[ef]g[hi]j[kl]m' 'ab'; do
        pcrec_run "$REF" -p rx --no-captures --features all -o "$WORKDIR/r.c" \
            --pattern "$pat" > "$WORKDIR/r.err" 2>&1 || { bad "§4b the capped compiler REFUSED '$pat' — an optional machine over a cap must be a selection outcome, never a diagnostic: $(head -2 "$WORKDIR/r.err")"; continue; }
        [ -s "$WORKDIR/r.err" ] && { bad "§4b the capped compiler printed a diagnostic on '$pat': $(head -2 "$WORKDIR/r.err")"; diags=$((diags + 1)); }
        emit "$WORKDIR/d.c" "$pat" || { bad "§4b the shipped compiler did not compile '$pat'"; continue; }
        rs="$(stamp "$WORKDIR/r.c")"; ds="$(stamp "$WORKDIR/d.c")"
        if [ "$rs" = search-filter ] && [ "$ds" = unwrapped ]; then
            ovf=$((ovf + 1))
            has_anchored_tbl "$WORKDIR/r.c" && bad "§4b '$pat' fell back to search-filter but still emitted an anchored table"
            # The fallen-back artifact must be the search-and-filter artifact,
            # not a third thing: compare it against the DENIED build, which is
            # that form by construction.
            # THE `#include "<basename>.h"` LINE IS THE OUTPUT FILE'S NAME,
            # not a property of the form, so it is normalised away — comparing
            # it would make this row fail on a filename. Everything else must
            # match to the byte.
            emit "$WORKDIR/o.c" "$pat" --harness=no-anchored-dfa
            sed 's/^#include "[^"]*\.h"$/#include "ART.h"/' "$WORKDIR/r.c" > "$WORKDIR/r.norm"
            sed 's/^#include "[^"]*\.h"$/#include "ART.h"/' "$WORKDIR/o.c" > "$WORKDIR/o.norm"
            cmp -s "$WORKDIR/r.norm" "$WORKDIR/o.norm" \
                || { bad "§4b '$pat' over the cap produced an artifact that differs from the --harness=no-anchored-dfa build's — the fallback is not the form it claims to be: $(diff "$WORKDIR/o.norm" "$WORKDIR/r.norm" | head -4 | tr '\n' ' ')"; answers_moved=$((answers_moved + 1)); }
        elif [ "$rs" = unwrapped ]; then
            kept=$((kept + 1))
        fi
    done
    [ "$ovf" -ge 2 ] && [ "$answers_moved" -eq 0 ] \
        && ok "§4b $ovf patterns drove the overflow arm under a 6-state cap: no diagnostic, the stamp flipped to search-filter, and the artifact is the --harness=no-anchored-dfa build's to the byte (modulo the output filename)" \
        || bad "§4b the overflow arm's rows did not all hold: $ovf patterns reached it under a 6-state cap (expected at least 2) and $answers_moved produced the wrong fallback artifact — either the arm is unreachable or the witnesses' machines shrank; the arm's real population is already zero (§5), so this is the only place it is exercised at all"
    [ "$kept" -ge 1 ] \
        && ok "§4b the control held: at least one pattern still selects unwrapped under the lowered cap, so the cap narrows rather than disables" \
        || bad "§4b NO pattern selects unwrapped under the 6-state cap — the reference build has the form switched off wholesale, so the rows above compare a dead axis"
fi

# =========================================================================
# §4c THE CEILING MAY ONLY BE LOWERED BY -D (the cover seam's assertion)
# =========================================================================
# [COVER-CAP] stage 2 B2 (docs/design/kit_notes/cover_cap.md §11.6.3, the SEAM ASSERTION
# REMOVED row; limits.md §3.12¶3): src/gen/known.c asserts at build time that
# the ceiling fits the memfn kit's DECLARED window bounds, so a -D may lower
# PCREC_ANCHORED_MAX_STATES and never raise it past them. The reference
# compile is the ONE translation unit holding the assertion, at the kit's
# declared positions bound + 2 (read from memfn/include/memfn.h, the kit's
# declaration, not from pcrec), and it must FAIL BY THE ASSERTION'S MESSAGE,
# never by a nonzero exit alone. Control: the same command at the shipped
# ceiling must succeed, so the failure is the assertion and not the command.
# SCOPE (cover_cap.md §11.6.3): the WHOLE assertion; a plant weakening one
# conjunct is not seen (4097 fails all three, 4096 passes all three).
SEAM_MSG='the cover seam: PCREC_ANCHORED_MAX_STATES exceeds'
kit_pos="$(sed -n 's/^#define MF_WSPAN_POS \([0-9][0-9]*\)$/\1/p' "$ROOT_DIR/memfn/include/memfn.h")"
case "$kit_pos" in
    ''|*[!0-9]*) bad "§4c memfn/include/memfn.h declares no decimal MF_WSPAN_POS ('$kit_pos'): the reference compile has no bound to exceed" ;;
    *)
        seam_cc() { # seam_cc CEILING LOG: compile known.c alone at that ceiling
            $CC -O0 -std=gnu11 -I"$ROOT_DIR/lib" -I"$ROOT_DIR/src" \
                -DPCREC_ANCHORED_MAX_STATES="$1" -DPCREC_DEFAULT_WINDOW_SEARCH_WIDTH=32 \
                -c -o "$WORKDIR/seam.o" "$ROOT_DIR/src/gen/known.c" > "$2" 2>&1
        }
        if seam_cc "$((kit_pos + 2))" "$WORKDIR/seam_hi.log"; then
            bad "§4c known.c COMPILED at -DPCREC_ANCHORED_MAX_STATES=$((kit_pos + 2)), past the kit's declared $kit_pos positions: the cover seam's assertion is gone, so a -D can raise the ceiling past what the kit can state"
        elif grep -q "$SEAM_MSG" "$WORKDIR/seam_hi.log"; then
            ok "§4c known.c at -DPCREC_ANCHORED_MAX_STATES=$((kit_pos + 2)) fails on the cover seam's assertion, by its message"
        else
            bad "§4c known.c at -DPCREC_ANCHORED_MAX_STATES=$((kit_pos + 2)) failed, but NOT on the cover seam's assertion: $(head -3 "$WORKDIR/seam_hi.log")"
        fi
        if seam_cc "$((kit_pos + 1))" "$WORKDIR/seam_ok.log"; then
            ok "§4c control: known.c compiles at the shipped ceiling $((kit_pos + 1)) with the same command"
        else
            bad "§4c control: known.c does not compile at -DPCREC_ANCHORED_MAX_STATES=$((kit_pos + 1)), so the failure above says nothing about the assertion: $(head -3 "$WORKDIR/seam_ok.log")"
        fi ;;
esac

# =========================================================================
# §6 THE OPTIONAL-CONTRIBUTOR DROP ([K53-SELRETRY])
# =========================================================================
# §5.2 of the design note promises the optional machine's overflow is "a
# selection outcome, never a diagnostic". §4 tests that in the STATE-COUNT
# unit. K53 is that the promise was broken in a unit §4 cannot see — BYTES —
# because `docs/spec/limits.md` §8's emitted-size caps are applied to the
# whole artifact after all three machines are emitted, and the optional
# machine's own text is in it. Six shipped `\p` names refused because of it.
#
# The cure is a rung in `compile_driver`'s retry loop: drop the machine,
# re-emit. This section drives that rung the way §4b drives its neighbour —
# through a `-D`-capped reference compiler, so the witnesses are cheap and
# the arm is proved a property of the CAP rather than of six huge patterns.
#
# THE THREE ROWS, and each has a failure this file could not otherwise see:
#
#   (a) POSITIVE. Over the cap WITH a contributor -> an artifact, not a
#       diagnostic. Stamped `search-filter` + `size-cap-retry`, and BYTE-EQUAL
#       to the same compiler's `--harness=no-anchored-dfa` build once the two lines
#       that legitimately differ are normalised: the `#include` (the output
#       filename, §4b's own normalisation) and `RX_ENGINE_SEL` (which is the
#       whole point — the denied build says `"selected"` because the caller
#       chose, this one says `"size-cap-retry"` because pcrec did).
#   (b) BOUNDED. Over a cap the DROPPED artifact also exceeds -> still a
#       refusal, and the figure it quotes is the DROPPED artifact's, which is
#       limits.md's own claim and the number a caller raising a cap needs.
#   (c) NO CONTRIBUTOR. An `attempt`-engine pattern over the cap refuses
#       EXACTLY as its `--harness=no-anchored-dfa` build does — same byte figure —
#       so the rung fires on the presence of a droppable machine and not on
#       the refusal alone. Without this row a rung that retried every size
#       refusal would pass (a), (b) and the whole census.
#
# THE CAPS ARE DERIVED, MEASURED 2026-09-10 (comment-excluded bytes, read out
# of the refusal diagnostic of a `-DPCREC_MAX_EMIT_BYTES=1` build of each
# compiler — one at this tip, one at the branch point, which is the only way
# to see the "with machine" column at all once the rung exists):
#
#   pattern                  with machine   dropped   the machine's own bytes
#   foobarbazqux                   23,716    19,184                     4,532
#   abcdefghij[0-9]+               24,095    19,385                     4,710
#   a[bc]d[ef]g[hi]j[kl]m          21,407    17,894                     3,513
#   ab                             18,713    16,191                     2,522
#   ^foobarbazqux                  16,098    16,098      0 (attempt engine)
#
# 20,000 separates the first three (over, then under) from `ab` (under from
# the start — the control that the cap NARROWS rather than switching the form
# off, §4b's own control one row over). 15,000 is below every dropped figure,
# so it is (b)'s and (c)'s cap.
#
# THE FIGURES BELOW READ 4 BYTES HIGHER THAN THAT TABLE, and the reason is
# worth knowing before anyone "corrects" one of them: the EFFECTIVE cap is
# stamped into the artifact (`<PREFIX>_MAX_EMIT_BYTES`), so its own decimal
# width is part of the size it bounds. The table is a `=1` build's (one
# digit); §6b and §6c run a `=15000` build (five), hence 19,188 and 16,102.
# The rows are therefore written as BOUNDS rather than as equalities.
#
# RE-MEASURED 2026-09-23 (lane vartriage, triaging [VAR]'s red): `ab`'s
# WITH-MACHINE size grew past 20,000 -- several same-day landings
# ([OPTLOOP.1.impl] batches 1+2, [OPT-PRECHECK-ADMIT], [VAR]) each added a
# few dozen to a few hundred bytes of scaffolding to EVERY artifact, and
# `ab` is the smallest witness here, so it was the first to cross. Found the
# new window by binary search on the CAP itself rather than by reading a
# diagnostic (the `=1`-build trick above needs the drop ladder to still be
# ABLE to retry, which stops being informative once the pattern names the
# ONLY compiler under test rather than a size-1 probe): building the real
# compiler at successive `-DPCREC_MAX_EMIT_BYTES=N` values and reading
# `RX_DFA_MATCH`'s own stamp off the artifact, `ab` flips search-filter ->
# unwrapped between N=20,410 and N=20,420 (its own with-machine size);
# `a[bc]d[ef]g[hi]j[kl]m`, the next smallest of the three drop witnesses,
# flips the OTHER way between N=22,650 and N=22,700. The valid window is
# therefore (20,420, 22,700) exclusive; `K53_CAP_HI` moves to 21,500,
# comfortably inside it with ~1,080 bytes of margin below and ~1,200 above.
# `K53_CAP_LO` is UNCHANGED: still far below every dropped figure (live-
# verified same day: `foobarbazqux` at a 15,000 cap still fully refuses,
# quoting 19,665 bytes, under this section's own `-ge 23000` ceiling).
# RE-MEASURED 2026-12-27 (lane caprepb, the span store): storing a span's end as
# unsigned adds about 200 bytes to every artifact with captures, and `ab` crossed
# 21,500. By the same search on the cap, `ab` flips between 21,520 and 21,560 and
# `a[bc]d[ef]g[hi]j[kl]m` between 25,500 and 25,700, so the cap is their middle.
K53_CAP_HI=23500
K53_CAP_LO=15000
# [START-LANDING] SL2 (abi 74): the fixed-width witnesses now take RECOVER's
# `end-minus-width` row and drop the reverse machine, so their artifacts
# shrink under the window calibrated above and fit WITH the anchored machine.
# Every compile in this section denies both new rows (masked, answer-neutral)
# so the window and the drop rung it measures stay the reverse-pass ones
# (lane sltri, 2026-10-10). D172 S3 (job 600): `foobarbazqux` and
# `a[bc]d[ef]g[hi]j[kl]m` are fixed-width windows, `cover` artifacts by
# default with neither scan machine, so they too fit WITH the anchored
# machine; the cover row's deny joins the mask for the same reason.
K53_DENY='--harness=no-start-width --harness=no-start-landing --memfn=no-window-search'
k53_build_ref() {   # $1 = cap, $2 = output path
    # -DPCREC_HARNESS: K53_DENY's keys are test-only levers (D195), and the
    # lever rule (tests/lib/lever_bin.sh) reroutes only a binary named `pcrec`
    $CC -O0 -std=gnu11 -Wall -Wextra -I"$ROOT_DIR/lib" -I"$ROOT_DIR/src" \
        -DPCREC_HARNESS -DPCREC_MAX_EMIT_BYTES="$1" \
        -o "$2" "$ROOT_DIR"/cli/main.c $REF_SRCS 2>"$WORKDIR/k53build.log"
}
k53_bytes() {       # the figure a refusal quotes, or empty if it did not refuse
    sed -n 's/.*too large: \([0-9]*\) bytes of emitted C source.*/\1/p' "$1" | head -1
}
if [ -z "${REF_SRCS:-}" ]; then
    bad "§6 has no compiler sources to build its reference compilers from"
elif ! k53_build_ref "$K53_CAP_HI" "$WORKDIR/pcrec_k53hi"; then
    bad "§6 could not build the -DPCREC_MAX_EMIT_BYTES=$K53_CAP_HI reference compiler: $(head -3 "$WORKDIR/k53build.log")"
elif ! k53_build_ref "$K53_CAP_LO" "$WORKDIR/pcrec_k53lo"; then
    bad "§6 could not build the -DPCREC_MAX_EMIT_BYTES=$K53_CAP_LO reference compiler: $(head -3 "$WORKDIR/k53build.log")"
else
    HI="$WORKDIR/pcrec_k53hi"; LO="$WORKDIR/pcrec_k53lo"
    norm() { sed -e 's/^#include "[^"]*\.h"$/#include "ART.h"/' \
                 -e 's/^#define RX_ENGINE_SEL ".*"$/#define RX_ENGINE_SEL "SEL"/' "$1"; }

    # The stamped attribution text (limits.md §8.4¶4): a VM artifact shipped
    # after rung 4b declined the DFA stamps RX_ENGINE_SEL "size-cap-retry" once
    # and RX_ENGINE_WHY "dfa over the emitted-size cap: FIG bytes (limit CAP) at
    # pattern offset 0" twice (the #define and the descriptor's engine_why); an
    # --engine=vm artifact stamps "forced" and "--engine=vm" in the same places.
    # The byte difference is DERIVED from the compiler's own strings, not
    # tolerated: the WHY template is read off a real declined artifact (the
    # default compile of a corpus decline witness), FIG takes the digits of the
    # dropped DFA artifact's size (the $HI compile of the same pattern), CAP is
    # the cap in force. Prints the delta; fails if any input is missing.
    k53_attr_delta() {
        local tsel twhy vsel vwhy fig
        pcrec_run "$PCREC" -p rx --no-captures -o "$WORKDIR/kt.c" \
            --pattern '[ab]*a[ab]{13}c?d?e?f?' >/dev/null 2>&1 || return 1
        tsel="$(sed -n 's/^#define RX_ENGINE_SEL "\(.*\)"$/\1/p' "$WORKDIR/kt.c" | head -1)"
        twhy="$(sed -n 's/^#define RX_ENGINE_WHY "\(.*\)"$/\1/p' "$WORKDIR/kt.c" | head -1)"
        pcrec_run "$PCREC" -p rx --no-captures --engine=vm -o "$WORKDIR/kt.c" \
            --pattern '[ab]*a[ab]{13}c?d?e?f?' >/dev/null 2>&1 || return 1
        vsel="$(sed -n 's/^#define RX_ENGINE_SEL "\(.*\)"$/\1/p' "$WORKDIR/kt.c" | head -1)"
        vwhy="$(sed -n 's/^#define RX_ENGINE_WHY "\(.*\)"$/\1/p' "$WORKDIR/kt.c" | head -1)"
        pcrec_run "$HI" -p rx --no-captures --features all $K53_DENY -o "$WORKDIR/kt.c" \
            --pattern 'foobarbazqux' >/dev/null 2>&1 || return 1
        fig="$(wc -c < "$WORKDIR/kt.c" | tr -d ' ')"
        [ -n "$tsel" ] && [ -n "$twhy" ] && [ -n "$vsel" ] && [ -n "$vwhy" ] && [ -n "$fig" ] || return 1
        twhy="$(printf '%s' "$twhy" | sed -e "s/: [0-9]* bytes (limit [0-9]*)/: $fig bytes (limit $K53_CAP_LO)/")"
        echo $(( ${#tsel} - ${#vsel} + 2 * (${#twhy} - ${#vwhy}) ))
    }

    # ---- (a) the rung fires, and the artifact is the denied build's --------
    dropped=0; kept=0; wrongsel=0; wrongbytes=0
    for pat in 'foobarbazqux' 'abcdefghij[0-9]+' 'a[bc]d[ef]g[hi]j[kl]m' 'ab'; do
        pcrec_run "$HI" -p rx --no-captures --features all $K53_DENY -o "$WORKDIR/k.c" \
            --pattern "$pat" > "$WORKDIR/k.err" 2>&1 \
            || { bad "§6a the capped compiler REFUSED '$pat' — an OPTIONAL machine's bytes must never be what refuses a pattern (K53): $(head -2 "$WORKDIR/k.err")"; continue; }
        ks="$(stamp "$WORKDIR/k.c")"
        sel="$(sed -n 's/^#define RX_ENGINE_SEL "\(.*\)"$/\1/p' "$WORKDIR/k.c" | head -1)"
        if [ "$ks" = search-filter ]; then
            dropped=$((dropped + 1))
            has_anchored_tbl "$WORKDIR/k.c" && bad "§6a '$pat' dropped to search-filter but still emitted an anchored table"
            [ "$sel" = size-cap-retry ] || { bad "§6a '$pat' took the drop rung but stamps RX_ENGINE_SEL \"$sel\" — a caller cannot tell this artifact from an unremarkable compile (docs/spec/match_api.md §6.3)"; wrongsel=$((wrongsel + 1)); }
            pcrec_run "$HI" -p rx --no-captures --features all $K53_DENY --harness=no-anchored-dfa \
                -o "$WORKDIR/k_deny.c" --pattern "$pat" >/dev/null 2>&1 \
                || bad "§6a the denied build of '$pat' did not compile under the same cap — the comparison below has no control"
            norm "$WORKDIR/k.c" > "$WORKDIR/k.norm"
            norm "$WORKDIR/k_deny.c" > "$WORKDIR/kd.norm"
            cmp -s "$WORKDIR/k.norm" "$WORKDIR/kd.norm" \
                || { bad "§6a '$pat' dropped to a THIRD artifact, not the --harness=no-anchored-dfa build's: $(diff "$WORKDIR/kd.norm" "$WORKDIR/k.norm" | head -4 | tr '\n' ' ')"; wrongbytes=$((wrongbytes + 1)); }
        else
            kept=$((kept + 1))
            [ "$sel" = size-cap-retry ] && bad "§6a '$pat' kept the unwrapped form yet stamps \"size-cap-retry\" — the stamp is naming a retry that did not happen"
        fi
    done
    [ "$dropped" -ge 3 ] && [ "$wrongsel" -eq 0 ] && [ "$wrongbytes" -eq 0 ] \
        && ok "§6a $dropped patterns over a ${K53_CAP_HI}-byte cap took the DROP rung: an artifact rather than a refusal, stamped search-filter + size-cap-retry, byte-equal to the --harness=no-anchored-dfa build (modulo the output filename and that stamp)" \
        || bad "§6a the drop rung's rows did not all hold: $dropped of 3 expected patterns took it, $wrongsel stamped the wrong RX_ENGINE_SEL, $wrongbytes produced an artifact that is not the denied build's"
    [ "$kept" -ge 1 ] \
        && ok "§6a the control held: 'ab' fits under the cap WITH its anchored machine and keeps the unwrapped form, so the cap narrows rather than disabling the axis" \
        || bad "§6a NO pattern keeps the unwrapped form under the ${K53_CAP_HI}-byte cap — the rung is firing on everything and §6a compares a dead axis"

    # ---- (b) the rung is BOUNDED, and the refusal quotes the smaller figure -
    pcrec_run "$LO" -p rx --no-captures --features all $K53_DENY -o "$WORKDIR/k.c" \
        --pattern 'foobarbazqux' > "$WORKDIR/k.err" 2>&1
    lo_bytes="$(k53_bytes "$WORKDIR/k.err")"
    if [ -z "$lo_bytes" ]; then
        bad "§6b 'foobarbazqux' did NOT refuse under a ${K53_CAP_LO}-byte cap, which is below its dropped size (19,184 measured 2026-09-10) — the drop rung has become a way past the cap rather than a way to fit under it"
    else
        # K177 (limits.md section 8.4 para 4, rung 4b): the drop rung no longer
        # ends the ladder for a DFA. Under --engine=auto the DFA that is still
        # over the cap after rungs 3 and 4 is DECLINED to the VM, and when the VM
        # artifact is over the cap too, the refusal quotes the VM artifact's own
        # figure, "as --engine=vm refuses the same pattern (the figures differ
        # only by the stamped attribution text)". So the quoted figure must be
        # the VM's -- and never the with-machine DFA's (23,716 measured), the
        # figure pcrec would not have shipped, which is what this row was
        # written to refuse.
        pcrec_run "$LO" -p rx --no-captures --features all $K53_DENY --engine=vm -o "$WORKDIR/k.c" \
            --pattern 'foobarbazqux' > "$WORKDIR/kvm.err" 2>&1
        vm_bytes="$(k53_bytes "$WORKDIR/kvm.err")"
        if [ -z "$vm_bytes" ]; then
            bad "§6b 'foobarbazqux' --engine=vm did NOT refuse under a ${K53_CAP_LO}-byte cap, so rung 4b's refusal has no VM figure to be compared with"
        elif [ "$lo_bytes" -eq 23716 ]; then
            bad "§6b 'foobarbazqux' refused quoting $lo_bytes bytes — that is the artifact WITH the optional machine (23,716 measured), so the refusal is reporting a size pcrec would not have shipped; limits.md §8.4 promises the smallest artifact's figure"
        elif ! att_delta="$(k53_attr_delta)"; then
            bad "§6b could not derive the stamped attribution text a declined-DFA VM artifact carries over an --engine=vm one (needs a declined witness's RX_ENGINE_SEL/WHY and the dropped DFA artifact's size)"
        elif [ "$lo_bytes" -ne $((vm_bytes + att_delta)) ]; then
            bad "§6b 'foobarbazqux' refused quoting $lo_bytes bytes, but --engine=vm refuses it at $vm_bytes: limits.md §8.4¶4 says the refusal after rung 4b quotes the VM artifact's figure, and the two differ only by the stamped attribution text, which is exactly $att_delta bytes here (RX_ENGINE_SEL and RX_ENGINE_WHY, RX_ENGINE_WHY stamped twice, as the define and as the descriptor field; size-cap-retry plus the refused DFA's figures against forced plus --engine=vm)"
        else
            ok "§6b the rung is bounded: under a ${K53_CAP_LO}-byte cap 'foobarbazqux' still refuses, and quotes $lo_bytes bytes — the VM artifact's size after rung 4b declined the DFA (limits.md §8.4¶4; --engine=vm quotes $vm_bytes), not the 23,716 the DFA would have emitted with the machine"
        fi
    fi

    # ---- (c) no contributor, no retry ---------------------------------------
    # The pairs keep both engines' text over the cap: the `^` walker's alone is under it for the bare word.
    c_pat="^foobarbazqux$(printf '[a-f][0-9]%.0s' $(seq 20))"
    pcrec_run "$LO" -p rx --no-captures --features all $K53_DENY -o "$WORKDIR/k.c" \
        --pattern "$c_pat" > "$WORKDIR/k.err" 2>&1
    c_plain="$(k53_bytes "$WORKDIR/k.err")"
    pcrec_run "$LO" -p rx --no-captures --features all $K53_DENY --harness=no-anchored-dfa \
        -o "$WORKDIR/k.c" --pattern "$c_pat" > "$WORKDIR/k2.err" 2>&1
    c_deny="$(k53_bytes "$WORKDIR/k2.err")"
    [ -n "$c_plain" ] && [ "$c_plain" = "$c_deny" ] \
        && ok "§6c a pattern with NO optional contributor ('^foobarbazqux' and 20 pairs, RX_DFA_SCAN \"attempt\") refuses at $c_plain bytes with the axis live and at $c_deny with it denied — identical, so the rung is gated on a droppable machine being present and not on the refusal alone" \
        || bad "§6c the no-contributor control failed: the live build refused at '${c_plain:-<did not refuse>}' and the denied build at '${c_deny:-<did not refuse>}'. Equal figures are what says the rung did nothing here; a live build that compiles where the denied one refuses would mean the retry is dropping something it has not accounted for"

    # ---- (d) THE SAME RUNG ON THE DEFAULT PATH --------------------------------
    # [MECH-REACH] (lane mechwit, 2026-10-13): (a)-(c) calibrate a lowered cap
    # and deny the [START-LANDING] rows (`K53_DENY`), because that is the only
    # way the three small literal witnesses still reach the reverse-pass
    # window their figures were measured on. The caller who hit K53 had none of
    # that: a `-e utf8` pattern of three property classes at pcrec's own 1,000,000-
    # byte cap and default flags. Since [START-LANDING] took `\p{L}` off the
    # reverse pass (593 KB, fits WITH its anchored machine), no single-class
    # property witness reaches this rung by default, and sabotage S237/S238
    # (the rung never offered / never stamped) went UNREACHED. Three-class
    # chains whose reverse-pass artifact is 1.30-1.38 MB and whose dropped one
    # is 0.76-0.84 MB (measured 2026-10-13, 17%+ under the cap) do.
    #
    # Held per witness: it COMPILES (a refusal here is K53 restored), stamps
    # search-filter + size-cap-retry with no anchored table, and is byte-equal
    # to the caller's own `--harness=no-anchored-dfa` build modulo the output name and
    # that stamp. The control: `\p{L}` alone still fits WITH its machine, so
    # the rung narrows rather than firing on every property class.
    dd_dropped=0; dd_wrongsel=0; dd_wrongbytes=0
    for pat in '\p{L}\p{N}\p{Lu}' '\p{N}\p{L}\p{Lu}' '\p{L}\p{N}\p{Ll}'; do
        if ! emit "$WORKDIR/kd.c" "$pat" -e utf8 2>/dev/null; then
            bad "§6d '$pat' -e utf8 is REFUSED at pcrec's own cap and default flags — the optional anchored machine's bytes are deciding what pcrec accepts (K53 restored)"
            continue
        fi
        dd_sel="$(sed -n 's/^#define RX_ENGINE_SEL "\(.*\)"$/\1/p' "$WORKDIR/kd.c" | head -1)"
        if [ "$(stamp "$WORKDIR/kd.c")" = search-filter ] && ! has_anchored_tbl "$WORKDIR/kd.c"; then
            dd_dropped=$((dd_dropped + 1))
            [ "$dd_sel" = size-cap-retry ] || { bad "§6d '$pat' took the drop rung but stamps RX_ENGINE_SEL \"$dd_sel\" — a caller cannot tell it from an unremarkable compile"; dd_wrongsel=$((dd_wrongsel + 1)); }
            if emit "$WORKDIR/kdd.c" "$pat" -e utf8 --harness=no-anchored-dfa 2>/dev/null; then
                norm "$WORKDIR/kd.c" > "$WORKDIR/kd.norm"; norm "$WORKDIR/kdd.c" > "$WORKDIR/kdd.norm"
                cmp -s "$WORKDIR/kd.norm" "$WORKDIR/kdd.norm" \
                    || { bad "§6d '$pat' dropped to a THIRD artifact, not the --harness=no-anchored-dfa build's: $(diff "$WORKDIR/kdd.norm" "$WORKDIR/kd.norm" | head -4 | tr '\n' ' ')"; dd_wrongbytes=$((dd_wrongbytes + 1)); }
            else
                bad "§6d the denied build of '$pat' did not compile — the comparison has no control"
            fi
        else
            bad "§6d '$pat' -e utf8 kept its anchored machine at the default cap — the witness no longer reaches the rung (measured 1.30-1.38 MB WITH the machine, 2026-10-13)"
        fi
    done
    [ "$dd_dropped" -eq 3 ] && [ "$dd_wrongsel" -eq 0 ] && [ "$dd_wrongbytes" -eq 0 ] \
        && ok "§6d three property chains at the DEFAULT cap and flags took the drop rung: an artifact rather than a refusal, search-filter + size-cap-retry, byte-equal to the --harness=no-anchored-dfa build" \
        || bad "§6d the default-path drop rung's rows did not all hold: $dd_dropped of 3 took it, $dd_wrongsel stamped the wrong RX_ENGINE_SEL, $dd_wrongbytes produced an artifact that is not the denied build's"
    if emit "$WORKDIR/kdc.c" '\p{L}' -e utf8 2>/dev/null \
       && [ "$(stamp "$WORKDIR/kdc.c")" = unwrapped ] && has_anchored_tbl "$WORKDIR/kdc.c" \
       && ! grep -q '^#define RX_ENGINE_SEL "size-cap-retry"$' "$WORKDIR/kdc.c"; then
        ok "§6d the control held: \\p{L} -e utf8 fits under the default cap WITH its anchored machine, so the rung is not firing on every property class"
    else
        bad "§6d \\p{L} -e utf8 no longer keeps the unwrapped form at the default cap — the §6d witnesses are comparing a dead axis"
    fi
fi

# =========================================================================
# §5 THE CORPUS CENSUS, WITH EVERY POPULATION PINNED
# =========================================================================
# The population is every `pattern` line in every .rxt under tests/, so it
# grows with the corpus rather than with this script. `LC_ALL=C` on the
# `sort -u` is [K35]'s: under the ambient collation punctuation is ignorable
# and structured patterns are silently dropped.
#
# THE PINS ARE FLOORS AND A CEILING, not equalities, because the corpus grows.
# What each one catches:
#   - unwrapped FLOOR: the form silently stopping being selected. Nothing else
#     in the tree would notice — every answer stays right and the axis sweep
#     stays green, because with nothing to deny the two builds are one build.
#   - attempt/empty FLOORS: the two fallback populations that DO exist losing
#     their witnesses, i.e. the fallback going untested from the other side.
#   - overflow CEILING at 0: the arm's population is zero TODAY and §4 is what
#     tests it. If a pattern ever lands here the ceiling fires and the right
#     answer is to move the pin and give §4 a real witness — a red that says
#     "your assumption expired", which is the only honest kind.
grep -rhE '^pattern ' "$ROOT_DIR/tests" 2>/dev/null | sed 's/^pattern //' \
    | LC_ALL=C sort -u > "$WORKDIR/pats"
npat="$(wc -l < "$WORKDIR/pats")"
if [ "$npat" -lt 2640 ]; then
    bad "anchored-match: corpus extraction found only $npat patterns, below the 2640 floor (~95% of the 2786 this tree measures 2026-08-29). Either the corpus shrank (re-pin, deliberately) or the extraction is dropping patterns again (K35)"
else
    NSHARD="${PROCS:-$PROCS_DEFAULT}"
    [ "$NSHARD" -ge 1 ] 2>/dev/null || NSHARD=1
    mkdir -p "$WORKDIR/sh"
    # tests/lib/shard_split.sh, not GNU `split -n` (BSD split has no -n; the old
    # `|| cp pats sh/p00; NSHARD=1` fallback made darwin silently serial).
    . "$ROOT_DIR/tests/lib/shard_split.sh"
    shard_split "$NSHARD" "$WORKDIR/pats" "$WORKDIR/sh/p" || exit 1
    NSHARD="$SHARD_COUNT"
    # The shards are LINE CHUNKS of one pattern file, not an `xargs` over
    # pattern text: a pattern is arbitrary bytes and every quoting scheme for
    # passing it as an argument is a bug waiting to be found by the corpus.
    cat > "$WORKDIR/worker.sh" <<'WORKER'
set -u
. "$ROOT_DIR/tests/lib/gen_timeout.sh" >/dev/null 2>&1
command -v pcrec_run >/dev/null || { echo "BAD: worker could not load pcrec_run"; exit 1; }
. "$ROOT_DIR/tests/lib/compound_art.sh"
art="$WORKDIR/w.$$.c"
trap 'rm -f "$art"' EXIT
while IFS= read -r pat; do
    pcrec_run "$PCREC" --features all -p rx -o - --pattern "$pat" > "$art" 2>/dev/null \
        || { echo REFUSED; continue; }
    # [COMPOUND] a compound's machine stamps read "compound"; held by
    # run_dfa_stamps.sh's compound bucket, skipped and counted here.
    if is_compound "$art"; then echo COMPOUND; continue; fi
    # THE ARTIFACT KIND FROM MATCHER TEXT, never from RX_ENGINE: `goto rx_L0;`
    # is the VM program's entry (run_dfa_stamps.sh's own discriminator).
    if grep -q '^    goto rx_L0;$' "$art"; then
        # a VM artifact, hybrid or not, must mirror NULL and stamp nothing
        grep -q '^#define RX_DFA_MATCH ' "$art" && { echo IFFBAD; echo "BAD: a VM artifact stamps RX_DFA_MATCH: $pat"; }
        grep -q '^    \.match_form = NULL,$' "$art" || { echo IFFBAD; echo "BAD: a VM artifact does not mirror .match_form = NULL: $pat"; }
        echo VM; continue
    fi
    mf="$(grep -m1 '^#define RX_DFA_MATCH "' "$art" | cut -d'"' -f2)"
    sc="$(grep -m1 '^#define RX_DFA_SCAN "' "$art" | cut -d'"' -f2)"
    [ -n "$mf" ] || { echo IFFBAD; echo "BAD: a DFA artifact stamps no RX_DFA_MATCH: $pat"; }
    # THE MECHANISM AND THE STAMP, on every artifact of the corpus.
    # [CC-DIFF] STEP 1(b): the table declaration is not fold-safe (the
    # uniform-table fold can drop it while the anchored machine is genuinely
    # present, e.g. a nullable body); the typedef is emitted unconditionally
    # whenever the machine exists and absent when it does not, so it is the
    # existence signal this check actually wants — mirrors this file's own
    # has_anchored_tbl() fix, which this worker cannot call directly.
    if grep -qE '^typedef (unsigned|int) rx_anchored_state;' "$art"; then
        [ "$mf" = unwrapped ] || { echo MISMATCH; echo "BAD: carries an anchored machine but stamps \"$mf\": $pat"; }
    else
        # [OPT-REVEND] L2: the empty engine's `_match` is the `nomatch`
        # form (FINISH asks NOMATCH), every other machine-less body the
        # search-filter wrapper.
        if [ "$sc" = empty ]; then want=nomatch; else want=search-filter; fi
        [ "$mf" = "$want" ] || { echo MISMATCH; echo "BAD: stamps \"$mf\" with no anchored machine (scan $sc, want $want): $pat"; }
    fi
    # [K53-SELRETRY] THE FIFTH BUCKET, AND IT EXISTS BECAUSE THE FOURTH WAS
    # CLASSIFYING BY ELIMINATION. `DFA search-filter unanchored` meant "the
    # anchored machine exceeded a DFA STATE cap" only because that was the
    # last way left to reach the form on an ENG_UNANCH machine. The
    # optional-contributor drop is a SIXTH way and lands there silently — the
    # ceiling below would fire and blame the 4,096 state ceiling for a
    # population that never went near it, which is a check reporting the wrong
    # cause rather than a check that missed something. `RX_ENGINE_SEL` is what
    # tells them apart (`"size-cap-retry"`; see docs/spec/match_api.md §6.3),
    # so the worker reads it and the bucket is named rather than inferred.
    if [ "$mf" = search-filter ] && [ "$sc" = unanchored ] \
       && grep -q '^#define RX_ENGINE_SEL "size-cap-retry"$' "$art"; then
        echo "DFA search-filter unanchored sizedrop"; continue
    fi
    echo "DFA $mf $sc"
done
WORKER
    export ROOT_DIR WORKDIR PCREC
    for f in "$WORKDIR"/sh/p*; do
        [ -e "$f" ] || continue
        bash "$WORKDIR/worker.sh" < "$f" > "$f.out" 2>&1 &
    done
    wait
    cat "$WORKDIR"/sh/*.out > "$WORKDIR/all.out"
    cnt() { grep -cxF "$1" "$WORKDIR/all.out" || true; }
    n_unwrapped="$(cnt 'DFA unwrapped unanchored')"
    n_attempt="$(cnt 'DFA search-filter attempt')"
    n_empty="$(cnt 'DFA nomatch empty')"
    n_ovf="$(cnt 'DFA search-filter unanchored')"
    n_drop="$(cnt 'DFA search-filter unanchored sizedrop')"
    n_vm="$(cnt 'VM')"; n_ref="$(cnt 'REFUSED')"; n_comp="$(cnt 'COMPOUND')"
    n_mis="$(grep -c '^MISMATCH$' "$WORKDIR/all.out" || true)"
    n_iff="$(grep -c '^IFFBAD$' "$WORKDIR/all.out" || true)"
    echo "population: $npat corpus patterns — $n_vm vm, $n_ref refused, $n_comp compounds (tests/lib/compound_art.sh: held by run_dfa_stamps.sh), unwrapped $n_unwrapped, search-filter(attempt) $n_attempt, nomatch(empty) $n_empty, search-filter(overflow) $n_ovf, search-filter(size-drop) $n_drop"
    [ "$n_mis" -eq 0 ] && ok "§5 stamp and mechanism agree on all $((n_unwrapped + n_attempt + n_empty + n_ovf + n_drop)) DFA artifacts" \
        || { bad "§5 $n_mis DFA artifacts stamp a value their emitted body contradicts"; grep -m5 '^BAD: ' "$WORKDIR/all.out" >&2; }
    [ "$n_iff" -eq 0 ] && ok "§5 the iff holds over the corpus: RX_DFA_MATCH on exactly the DFA artifacts, .match_form NULL on every VM artifact (hybrids included)" \
        || { bad "§5 $n_iff artifacts break the RX_DFA_MATCH iff (spec §6.3)"; grep -m5 '^BAD: ' "$WORKDIR/all.out" >&2; }
    [ "$n_unwrapped" -ge 780 ] && ok "§5 the unwrapped population is $n_unwrapped (floor 780; 825 measured 2026-08-29)" \
        || bad "§5 only $n_unwrapped corpus artifacts select the unwrapped form, below the 780 floor (825 measured 2026-08-29). Every answer in the tree can stay right while this number falls to zero — that is what this pin is for"
    [ "$n_attempt" -ge 170 ] && ok "§5 the attempt-engine fallback population is $n_attempt (floor 170; 180 measured 2026-08-29)" \
        || bad "§5 the attempt-engine fallback population is $n_attempt, below the 170 floor — the fallback's largest witness set is disappearing"
    [ "$n_empty" -ge 4 ] && ok "§5 the empty-engine fallback population is $n_empty (floor 4, measured 2026-08-29)" \
        || bad "§5 the empty-engine fallback population is $n_empty, below the floor of 4 — \`\\B\\b\` and its siblings are in the corpus and must land here"
    # THE CORPUS's OVERFLOW POPULATION IS STILL 0 AND THAT IS THE POINT OF THE
    # CEILING'S VALUE. 4,096 sits above the corpus's largest anchored machine
    # (2,001 states, `a{1,2000}`) by 2.05x, so NO `.rxt` artifact loses the
    # form to it — the ceiling's population is §4a's four out-of-corpus shapes
    # and nothing else. A nonzero count here means a corpus pattern grew past
    # 4,096 states: re-derive the ceiling against the new maximum rather than
    # re-pinning this line.
    [ "$n_ovf" -eq 0 ] && ok "§5 the corpus's overflow fallback population is 0 — the 4,096 ceiling is above the corpus's largest anchored machine (2,001 states) by 2.05x, so no .rxt artifact loses the form to it; §4a's four NAMED out-of-corpus shapes are the arm's real population" \
        || bad "§5 $n_ovf corpus artifacts now reach the OVERFLOW fallback, where the pin says 0 (measured 2026-08-29 against a corpus maximum of 2,001 anchored states). A corpus pattern has grown past the 4,096 ceiling: re-derive the ceiling from the new maximum, do not simply re-pin this line"
    # [K53-SELRETRY] THE SIZE-DROP ARM'S POPULATION IS A FLOOR, NOT A CEILING,
    # AND THAT IS THE OPPOSITE PIN TO THE ONE ABOVE IT ON PURPOSE. The
    # overflow arm is asserted EMPTY in the corpus and tested out of corpus by
    # §4; this arm's whole claim is that a refusal became an artifact, so an
    # EMPTY population here means the mechanism is unreached and nothing in
    # this tree would say so ([MECH-REACH]'s shape: every answer stays right,
    # every axis sweep stays green, because a rung that never fires changes
    # nothing).
    #
    # 8 MEASURED 2026-09-10 at this corpus, and the eight are a finding in
    # themselves: every one is a WIDE LITERAL ALTERNATION from
    # tests/rxtsource/fixtures/bench_altwide_0_2.rxtin, not one is a `\p`
    # pattern, even though `\p{L}` under `-e utf8` is what found K53. This
    # census compiles each corpus `pattern` line at DEFAULT axes with no
    # encoding, so the six `\p` names that motivated the row are compiled
    # under `byte` here (where a property set is clamped to Latin-1 and is
    # tiny) and are NOT in this count. The floor is therefore pinned on a
    # population that has nothing to do with the row's own witnesses, which is
    # the stronger place for it to sit — and §1's named witnesses are where
    # the `\p` half is held.
    #
    # FLOOR 6 rather than 8: `bench_altwide_0_2.rxtin` is a generated
    # dogfood fixture whose alternation widths are the bench's to choose, so
    # an exact pin would go red on a re-export that changed nothing about this
    # mechanism. 6 is below today's 8 and far above the 0 that means "the rung
    # stopped firing".
    [ "$n_drop" -ge 6 ] && ok "§5 the size-cap drop arm's population is $n_drop (floor 6; 8 measured 2026-09-10, all of them wide literal alternations from bench_altwide_0_2.rxtin — the six \\p names that motivated K53 compile under \`byte\` here and are not in this count)" \
        || bad "§5 only $n_drop corpus artifacts reach the size-cap DROP arm, below the floor of 6 (8 measured 2026-09-10). Either compile_driver's drop rung stopped firing — in which case those patterns are REFUSING again, which no answer check in this tree can see — or the wide-alternation fixture that is its whole corpus population shrank. Check which before re-pinning: a refusal that came back is a regression, a fixture that changed is a re-pin"
fi

echo
echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ] || exit 1
exit 0

# =========================================================================
# SABOTAGE TRANSCRIPTS — what each plant does to this file
# =========================================================================
# Recorded at landing, 2026-08-29, on this tree. A check with no measured
# failing direction is the defect this project keeps recording.
#
#   PLANT 1 -- THE ACCEPT DISCIPLINE INVERTED (`emit_scan_loop`'s recorded
#     position becomes the FIRST accept rather than the LAST, on the anchored
#     direction only). This file: GREEN — every structural claim still holds,
#     which is the point of `tests/mech`'s S189 existing beside it. The corpus
#     harness and `make test-axes` are what go red. Recorded here so nobody
#     reads §1-§5 as covering the accept rule.
#
#   PLANT 2 -- THE SELECTION NEVER FIRES (`match_unwrapped_applies`, since
#     [OPT-REVEND] L0 FINISH `verify-at`'s `finish_verify_at_applies`, returns
#     false). MEASURED: this file 6 / 8 — §1's five unwrapped witnesses, §1's
#     negative control, §2's three sections and §5's unwrapped floor — while
#     the corpus stays GREEN and `make test-axes` stays green, because with
#     nothing to deny the two builds are one build. That green everywhere else
#     is the whole reason §5's floor is a pin and not a comment.
#
#   PLANT 3 -- THE ANCHORED BODY KEEPS THE PREFILTER (`anch_start` no longer
#     zeroes `kind`/`ofsk`). MEASURED: this file 2 red in §2 (memchr and
#     offset-k arms) — and the corpus goes red too, on false NO-MATCHES, which
#     is the failure direction that matters: a skip past `ctx->pos` reports no
#     match at a position where one begins.
#
#   PLANT 4 -- THE DEAD-GROUP FILL DELETED from `emit_anchored_match_caps_def`.
#     MEASURED: this file 2 red in §3. No `.rxt` row moves: the corpus driver
#     does not read capture slots above 0 on a DFA artifact, which is exactly
#     the gap §3's second witness exists to cover.

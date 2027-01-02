#!/usr/bin/env bash
# tests/registry/limits_check.sh — [LIM-1] THE REGISTRY CHECK for
# `pcrec --list-limits` (D90): CODE (the dump) vs SPEC
# (docs/spec/limits.md §3) in one direction, plus the INDEPENDENT-SOURCE
# detector D90 itself asks for — a bare numeric #define/enum member outside
# src/core/limits.def that LOOKS like a policy limit (docs/dev/learnings.md
# §3: "a control must not share a source with what it controls" — this
# script's second half reads the TREE, never limits.def, for that reason).
#
# FOUR PARTS:
#
#   1. ROW COUNT, pinned by NAME MANIFEST rather than by a bare number
#      (docs/dev/learnings.md §3: "exact counts disarm themselves via their
#      own failure message; the fix is a manifest naming irreplaceable
#      rows"). A row silently dropped from limits.def still fails even if
#      some OTHER row was added the same day and the raw count happens to
#      hold.
#   2. DUMP -> docs/spec/limits.md §3/§8, forward only: every row whose
#      `anchor` column names a section has its VALUE, comma-grouped the way
#      limits.md itself writes large numbers, findable as a literal
#      substring within THAT section's own text (extracted between its
#      heading and the next heading at the same or higher level) — never
#      the whole document, so a coincidental match in an unrelated section
#      does not pass silently. This is the derivation limits.md §3 promises
#      ("every number... verified against the shipped surface... the
#      command that produced each re-measurement is recorded"): the command
#      is now `pcrec --list-limits`, and this check is what makes that a
#      standing fact rather than a one-time claim. Reverse (every limits.md
#      §3/§8 number traces to a row) is NOT attempted as a blind sweep —
#      that document's own prose is full of MEASURED WITNESS numbers (byte
#      counts of specific artifacts, timings, corpus sizes) that are not
#      limit VALUES at all, and a blind number scan over free prose is
#      exactly the "population nobody counts" shape docs/dev/learnings.md
#      §3 (K35) warns about. The anchor->row assignment was built by hand
#      from a full read of limits.md (docs/dev/lanes/lim1_report.md records
#      it); this check is what stops a FUTURE edit from breaking the
#      forward half silently.
#   3. dump-vs-CODE: every numeric `#define`/enum-member whose NAME matches
#      a policy-limit shape (MAX/CAP/LIMIT/BUDGET/_LEN/DEPTH/NEST) anywhere
#      under src/, cli/, lib/ OUTSIDE src/core/limits.def itself must be one
#      of limits.def's own 45 names, OR be on the small NAMED, CITED
#      allowlist below — every one of which is a constant limits.h's own
#      header comment already excludes BY RULE ("local algorithmic bounds
#      whose correctness argument lives beside them", "structural
#      constants") or an API sentinel value (not the limit itself). A row
#      that is neither is the sabotage shape S208 exists to catch: a new
#      policy number introduced as a bare literal instead of a table row.
#   4. OVERRIDE HONESTY ([LIM-OVR], 2026-09-22): does the dump's `override`
#      column agree with cli/main.c's ACTUAL flag surface — the drift O-18
#      §3(a) found (four rows rendered `-D`, "never a caller lever", while
#      each one has a real cli/main.c flag) and that nothing in this file
#      checked before. Independent-source discipline again: this part reads
#      cli/main.c's `raise_only_limits[]` table BY GREP, plus the named
#      bespoke flag sites (two today) verified the same way, never limits.def's own
#      claim about itself. Two directions: every row whose override
#      CONTAINS "flag" must have a real cli/main.c site, and every row with
#      a real site must claim one. Scoped to the FLAG_D/BUILD_D population
#      specifically (the eight BUILD_D/FLAG_D rows), not to every
#      "flag" row in the table — see the arm's own header for why.
#
# Usage: bash tests/registry/limits_check.sh
# Env: PCREC (default build/pcrec), LIMITSMD (default docs/spec/limits.md),
#   ROOT (default the repo root), KEEP=1 is accepted for symmetry with the
#   sibling scripts (nothing here needs a temp dir).

set -u
. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
export LC_ALL=C   # K35 — see tests/harness/run.sh's own header for why

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
. "$ROOT_DIR/tests/lib/gen_timeout.sh"   # [K37]: pcrec_run bounds the call below
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
LIMITSMD="${LIMITSMD:-$ROOT_DIR/docs/spec/limits.md}"

if [ ! -x "$PCREC" ]; then
    echo "limits_check: $PCREC not built — run 'make' first" >&2
    exit 1
fi
if [ ! -f "$LIMITSMD" ]; then
    echo "limits_check: $LIMITSMD not found" >&2
    exit 1
fi

npass=0
nfail=0
ok()   { npass=$((npass + 1)); echo "PASS: $1"; }
bad()  { nfail=$((nfail + 1)); echo "FAIL: $1" >&2; }

DUMP="$(pcrec_run "$PCREC" --list-limits)"
DATA="$(printf '%s\n' "$DUMP" | grep -v '^#')"

# ---------------------------------------------------------------------------
# 1. ROW COUNT, by manifest
# ---------------------------------------------------------------------------
n="$(printf '%s\n' "$DATA" | grep -vc '^$' || true)"
NAMES="$(printf '%s\n' "$DATA" | cut -f1 | sort)"
EXPECT_NAMES="$(cat <<'EOF' | sort
LA_LOOKBEHIND_BRANCH_MAX
LA_LOOKBEHIND_VAR_MAX
PCREC_MAX_PREFIX_LEN
PCREC_MAX_EMIT_NAME_LEN
PCREC_DFA_OVERFLOW_WHY_LEN
PCREC_MAX_NFA_STATES
PCREC_MAX_DFA_STATES_GOTO
PCREC_MAX_DFA_STATES_TABLE
PCREC_MAX_TABLE_ENTRIES
PCREC_MAX_SUBSET_ELEMS
PCREC_MAX_AUTO_DFA_ELEMS
PCREC_MAX_LOOKAROUND_DFA_CELLS
PCREC_MAX_ATTEMPT_DFA_CELLS
PCREC_MAX_ONE_PASS_WORK
PCREC_MAX_VM_NODES
PCREC_MAX_VM_REPEAT_COPIES
PCREC_MAX_VM_REPLICATION_PRODUCT
PCREC_DEFAULT_UNROLL_K
PCREC_MAX_POSSESS_POSITIONS
PCREC_MAX_POSS_REF_DEPTH
PCREC_MAX_POSS_GATES
PCREC_MAX_REVDET_BODY_GROUPS
PCREC_MAX_ALTCLS_FACTOR_DEPTH
PCREC_MAX_REPEAT
PCREC_MAX_GROUP_DEPTH
PCREC_COMPILE_STACK_BUDGET
PCREC_MAX_GROUP_NAME
PCREC_MAX_TEMPLATE_GROUP
PCREC_MAX_TEMPLATE_NESTING
PCREC_VERB_NAME_MAX
PCREC_VERB_LIMIT_ACC_MAX
PCREC_UPROP_NAME_MAX
PCREC_MAX_SPLICE_NODES
PCREC_MAX_SPLICE_TOTAL
PCREC_ANCHORED_MAX_STATES
PCREC_DEFAULT_WINDOW_SEARCH_WIDTH
PCREC_MARK_PRIO_MAX_STATES
PCREC_MAX_VM_EMIT_CODE_BYTES
PCREC_MAX_FIND_COUNT
PCREC_MAX_FIND_CPFREQ_ROWS
PCREC_FIND_FLOOR_PPM
PCREC_MAX_FIND_CHAIN
PCREC_MAX_FIND_BUNDLE_BYTES
PCREC_DEFAULT_WARN_EMIT_BYTES
PCREC_MAX_EMIT_BYTES
PCREC_SIZE_TERM_THRESHOLD
PCREC_SIZE_TERM_BAR
PCREC_WORDLIST_MIN_WAYS
PCREC_WORDLIST_MAX_WAY_PERCENT
PCREC_WORDLIST_MIN_FIRST
PCREC_WORDLIST_MIN_CHOICES_PERCENT
PCREC_NEWLINE_LOOP_PERCENT
PCREC_WALK_MANY_SWITCHES
PCREC_WALK_MAX_SWITCHES
PCREC_WALK_MAX_TESTS
VM_DEFAULT_STEP_BUDGET
VM_DEFAULT_WORK_BUDGET
VM_DEFAULT_RESUME_FRAMES
VM_DEFAULT_TRAIL_FRAMES
VM_MAX_AUTO_RESUME_FRAMES
VM_MAX_AUTO_TRAIL_FRAMES
VM_ISL_MIN_BRANCHES
VM_ISL_MIN_BRANCHES_PREFIXED
VM_ISL_MAX_WORDS
VM_ISL_MAX_BYTES
VM_ISL_MAX_DEPTH
VM_ISL_BYTES_PER_NODE
VM_ISL_BYTES_PER_CHAIN_NODE
VM_ISL_SIZE_FACTOR
PCREC_PREFIX_K_MAX
PCREC_OFSK_MAX_SET
PCREC_MINW_MAX
PCREC_MAX_SCAN_EDGES
PCREC_MIN_SCAN_CHAIN
PCREC_STARTPOS_GUARD_TEXT_MAX
PCREC_MAX_REQ_RUN_SCAN
PCREC_MIN_REQ_RUN_BITS
PCREC_MAX_REQ_RUN_POS_SET
PCREC_MAX_ALTNF_WORK
PCREC_MAX_REQ_PIECES
PCREC_MAX_CTX_SETS
PCREC_MAX_CTX_ATOMS
PCREC_MAX_CHAR_STEP_SETS
PCREC_MAX_CHAR_STEP_ATOMS
PCREC_MAX_CODE_PAD_COLUMN
PCREC_MAX_VAR_NAME_LEN
PCREC_MAX_VAR_NEST_DEPTH
VM_INLINE_CHAIN_MAX_BYTES
RC_NUMBER_MAX
BR_NUMBER_MAX
LA_MSG_MAX
RXT_CONFIG_NAME_MAX
RXT_TARGET_PREFIX_MAX
RXT_TARGET_DEF_MAX
RXT_FROM_NEST_MAX
EOF
)"

if [ "$n" -eq 95 ] && [ "$NAMES" = "$EXPECT_NAMES" ]; then   # 95 at walkfin R-1 (PCREC_WORDLIST_MIN_CHOICES_PERCENT, PCREC_WALK_MAX_SWITCHES, PCREC_WALK_MAX_TESTS); 92 at walkfix R-11 (PCREC_MAX_ATTEMPT_DFA_CELLS); 91 at walkfix R-9 (PCREC_WORDLIST_MIN_FIRST); 90 at K294 (PCREC_WALK_MANY_SWITCHES); 89 at D255 addendum 1 (PCREC_WORDLIST_MIN_WAYS, PCREC_WORDLIST_MAX_WAY_PERCENT, PCREC_NEWLINE_LOOP_PERCENT); 86 at K271 (PCREC_MAX_ONE_PASS_WORK); 85 at K248 (PCREC_MAX_CODE_PAD_COLUMN); 84 at K206 (PCREC_MAX_POSS_GATES); 83 at [CHECKERS] U3 step 3 (PCREC_MAX_LOOKAROUND_DFA_CELLS, the lookaround DFA's cells budget, D206); 82 at [COVER-CAP] stage 2 (PCREC_DEFAULT_WINDOW_SEARCH_WIDTH, cover_cap.md §11.2); 81 at [COVER-CAP] stage 1 (the span slice's subset budget retired with the slice, cover_cap.md §3.1); 82 at R-38 K38-2 (PCREC_MAX_REQ_RUN_EMIT retired, span_runs_sheet.md §4.3; restored to the count by lane k382m); 82 at the [RUN-POS-SET] catch-up merge (lane altcatch): both sides took 78 -> 80 with different rows, git kept the shared LA_* pair once; 84 at [UCP] U3 (PCREC_MAX_CHAR_STEP_SETS, PCREC_MAX_CHAR_STEP_ATOMS); 83 at review r4 ucpu3 RULES-9 (PCREC_UCP_NARROW_MAX_INTERVALS retired: every UCP set compiles, the knee routed nothing)
    ok "[count] --list-limits reports all $n named rows, exactly the manifest this script carries"
else
    bad "[count] --list-limits reports $n row(s); manifest mismatch — a row was added, removed or renamed. Diff:"
    diff <(printf '%s\n' "$EXPECT_NAMES") <(printf '%s\n' "$NAMES") >&2 || true
fi

# ---------------------------------------------------------------------------
# 2. DUMP -> docs/spec/limits.md, forward (anchored rows only)
# ---------------------------------------------------------------------------
# Comma-group an integer the way limits.md's own prose does (500000000 ->
# 500,000,000). Values below 1000 are never comma-grouped in that document
# and are searched bare.
group() {
    local v="$1" neg=""
    case "$v" in -*) neg="-"; v="${v#-}";; esac
    if [ "${#v}" -le 3 ]; then printf '%s%s' "$neg" "$v"; return; fi
    printf '%s' "$neg"
    echo "$v" | rev | sed -E 's/([0-9]{3})/\1,/g' | sed 's/,$//' | rev
}

# Extract ONE section's own text: from its heading line to the next heading
# at the same or shallower level (### vs ##), so a value search cannot
# stray into a neighbouring section that happens to share a substring.
section_text() {
    local anchor="$1"
    awk -v anchor="$anchor" '
        BEGIN { insect = 0; level = 0 }
        /^#+ / {
            m = match($0, /^#+/)
            thislevel = RLENGTH
            hdr = $0
            sub(/^#+ */, "", hdr)
            if (insect && thislevel <= level) { insect = 0 }
            if (!insect) {
                # match "3.1 Foo", "3 The numbers", "8 Emitted..." etc at
                # the START of the heading text (section number then a
                # space or end-of-line), so "3.1" does not match "3.10".
                if (hdr ~ ("^" anchor "([ .]|$)")) { insect = 1; level = thislevel; next }
            }
        }
        insect { print }
    ' "$LIMITSMD"
}

anchored="$(printf '%s\n' "$DATA" | awk -F'\t' '$6 != ""')"
miss=0
while IFS=$'\t' read -r name value unit kind override anchor desc; do
    [ -z "$name" ] && continue
    sect="$(section_text "$anchor")"
    if [ -z "$sect" ]; then
        bad "[doc] $name cites limits.md section '$anchor' — no such heading found"
        miss=1
        continue
    fi
    g="$(group "$value")"
    if printf '%s' "$sect" | grep -qF "$g"; then
        ok "[doc] $name = $value ($g) appears in limits.md §$anchor"
    else
        bad "[doc] $name = $value ($g) NOT found in limits.md §$anchor — the table and the doc have drifted"
        miss=1
    fi
done <<< "$anchored"
[ "$miss" -eq 0 ] || nfail=$((nfail))  # (bad() already counted each; nothing to add)

# ---------------------------------------------------------------------------
# 3. dump-vs-CODE: EVERY numeric constant in the tree is DISPOSITIONED
# ---------------------------------------------------------------------------
# D107 (Frank, 2026-09-17; built [REVW.4] wave 4, 2026-09-19) INVERTED this
# arm. It used to grep for a CEILING VOCABULARY in the constant's NAME
# (`MAX|_MIN_|CAP|LIMIT|BUDGET|THRESHOLD|_LEN|DEPTH|NEST`) and check only what
# that vocabulary reached. The vocabulary missed a live constant TWICE —
# `VM_ISL_MIN_BRANCHES` (r53/[ENG-ISL]) and then lens 3's F1 population of 14,
# headed by `SIZE_TERM_BAR_DEFAULT` and `C_MEMCHR` — and BOTH repairs widened
# the vocabulary, which is the patch that fails again the next time a knee is
# spelled `WEIGHT` or `BIAS`. The filter's KIND is what was wrong. So:
#
#   THE SCAN IS NOT KEYED ON THE NAME AT ALL. It takes EVERY object-like
#   `#define NAME <numeric literal>` and EVERY explicitly numeric-valued enum
#   member under src/, cli/ and lib/, and requires each one to be a
#   `limits.def` row, on the LIMIT allowlist, or on the NON-LIMIT allowlist.
#   A constant that is on none of the three FAILS. "Every number is
#   dispositioned" is what D90's own text always claimed; this is the first
#   version of this arm for which it is true.
#
# WHAT THE SCAN CANNOT SEE, stated because §5 item 4 of docs/dev/
# coding_guide.md says a filter must say so (this arm is that rule's own
# motivating instance, so it had better):
#
#   (i)  A constant whose value is an EXPRESSION rather than a literal —
#        `COMPILE_MAX_ATTEMPTS = 3 + 3 * (SIZE_TERM_LADDER_N + 1) + 1 +
#        SDR_MAX` (compile.c) is invisible here, and deliberately: a value
#        DERIVED from other named values is not a bare number given a name,
#        which is the shape D90 is about. It was on the old allowlist and is
#        not on either new one, because an allowlist entry the scan never
#        reaches is a lie the ARM 3c vacuity check below now refuses.
#   (ii) An ORDINAL ENUM's members. An enum whose explicit initializers are
#        exactly 0, 1, 2, ... in member order is NUMBERING ITS OWN MEMBERS:
#        delete every initializer and not one value changes, so none of those
#        numbers can be a policy. That rule is STRUCTURAL, not lexical — it
#        asks what the number does, never what it is called — and it is what
#        keeps this arm from firing on all 56 of this tree's discriminated-
#        union tag enums. Its blind spot is exact and small: a real policy
#        number that happens to sit at its own ordinal position inside an
#        otherwise-ordinal enum (`enum { FOO = 0, ROUNDS = 1 };`). One
#        NON-ordinal member re-arms the WHOLE enum — every numeric member of
#        it is scanned, which is why all four `SDR_*` rows appear on an
#        allowlist below over `SDR_MAX = 2` alone.
#   (iii) Text that is not C: comments and string-literal interiors are masked
#        before anything is matched, so the ten `#define PCREC_VM_RUNG_*`
#        lines emit_dfa.c PRINTS INTO ITS ARTIFACTS are not read as pcrec's
#        own constants. Without the mask this arm would report ten failures
#        about a file it cannot fix.
#
# THREE SUB-ARMS, because a classifier alone can go quiet:
#   3a  every scanned constant is a row, on the LIMIT allowlist, or on the
#       NON-LIMIT allowlist;
#   3b  the scan found at least SCAN_FLOOR constants (K35: a masker or an awk
#       program that silently stops matching otherwise reads GREEN, having
#       classified an empty population perfectly);
#   3c  every allowlist name on BOTH lists was actually reached by the scan
#       ([MECH-REACH]: an entry that matches nothing is either a stale name
#       or a scan that stopped reaching its site, and both look like a pass).
#
# THE LIMIT ALLOWLIST — limit-SHAPED numbers excluded from limits.def BY RULE,
# each argued at its own site, never silently:
#   TRIE_MAX_RDEPTH, MAX_GROUPS (src/ir/nfa.c)     — limits.h's own header:
#     "local algorithmic bounds whose correctness argument lives beside
#     them... moving those here would separate a bound from the reason it
#     is sound"
#   ABLOCK_MIN (src/core/arena.c) — the same header's OTHER exclusion,
#     "structural constants do not [belong here]": an arena block size (its
#     own example, verbatim). (PCREC_HASH64_MUL, the FNV prime src/ir/dfa.c's
#     memo hash multiplied by, left with that hash at [OPT-CLOSURE-CTX].)
#   LEGEND_MAX_STATES, LEGEND_MAX_EXAMPLE (emit_dfa.c) — a DEBUG LISTING's
#     own truncation width, not a promise about what pcrec accepts/rejects
#   CAND_EVAL_MAX (emit_dfa.c, [CAND-PATH-READS]) — the depth of the trace
#     build's stack of running selection predicates (`PCREC_CAND_TRACE`
#     only; the shipped compiler has no such stack). It is an instrument's
#     own overflow guard, a DEBUG-LISTING-shaped bound like LEGEND_MAX_*: the
#     real depth is bounded by the acyclic read graph over the slots, the
#     guard fails the trace build LOUDLY (`table-read-recursion`) rather than
#     overrunning, and nothing a pattern or caller does can be measured
#     against it
#   VM_MAX_STRIDE, VM_FAST_TIER_BYTES, VM_FAST_TIER_MIN (emit_vm.c) —
#     emitter-internal rung-selection knobs with their own proofs beside
#     them (src/gen/NOTES.md's [OPT-1] section for the FAST_TIER pair)
#   VM_MRL_DYN_MAX (emit_vm.c) — a soundness-preserving retreat on a
#     runtime follow-min EXPRESSION LENGTH, with its own correctness
#     argument at the constant ("the arithmetic must be right where nobody
#     is watching"); unreachable on anything pcrec compiles today, and not
#     a bound on what pcrec accepts/rejects/promises
#   PCREC_WSTMT_POS, PCREC_WSTMT_REACH (src/gen/memfn_sites.h, [COVER-CAP]
#     stage 2) -- pcrec's construction bounds on its non-cover window
#     statements, a seam invariant between pcrec and the memfn kit asserted
#     at build time at each writer (`_Static_assert` beside req_pres_spans
#     and pf_window_of) with its argument beside it; the bounds a pattern is
#     measured against are the writers' own rows (PCREC_MAX_REQ_RUN_SCAN,
#     PCREC_PREFIX_K_MAX), never these
#   PCREC_LC_MAX_BACK (src/facts/facts.h, [FLIP-LOSSES] unit 4) -- the
#     landmark context's statement width, a SEAM INVARIANT equal to the
#     kit's MF_MAX_BACK (`_Static_assert` beside req_pres_spans, the one
#     writer); positions beyond it are DROPPED and counted (`cut`), never a
#     reject or a promise, so a pattern is never measured against it
#   PCREC_LC_MAX_ALIGN_UNMEASURED (src/facts/facts.h) -- THE BOUNDS' cap on
#     an entry's enumerated alignments (flipcand_design.md H1): UNMEASURED
#     by name (D149); past it the entry is NOT STATED, which is sound (a
#     context not stated constrains nothing) and changes no answer
#   LC_STACK (src/facts/landctx.c) -- a line walker's pending-item stack;
#     a push that finds it full ENDS the line where it stands (a wall at the
#     cursor: nothing nearer is skipped, nothing farther is read), so the
#     context is only shorter, the same sound omission, argued at the
#     constant (review r258 F1: the first build dropped the pushed item)
#   ANF_READS_PER_UNIT (src/opt/altnf.c) -- a PRICE, not a bound: how many
#     branches a merge pass reads for one unit of PCREC_MAX_ALTNF_WORK, which
#     is the row a pattern is measured against; derived at the constant. With
#     it ANF_PASS_READS, a pass's own cost in the same coin, and
#     ANF_COUNTS_PER_READ, how many branches a plain count steps over
#     for the price of one such read
#   WORK_THREADS, WORK_TRANSITION (src/ir/dfa.c, K271) -- PRICES again: how many
#     threads a transition steps for one closure step, and the steps of the
#     transition itself, in the coin of PCREC_MAX_ONE_PASS_WORK; counted
#     instructions, derived at the constants
#   (C_MEMCHR, C_BITMAP, C_VERIFY, C_ENTER, C_MISPRED, MATERIAL_NUM and
#     MATERIAL_DEN, src/opt/prefix_k.c's cost model, left this list with that
#     file at D172 S2 commit 6: the selection is the memfn kit's, its
#     constants memfn/src/plan_cost.def's, outside this scan.)
#
# THE NON-LIMIT ALLOWLIST — numbers that are not bounds at all. D107 names
# three kinds and the population needed a fourth:
#   SENTINELS (a reserved value the surrounding type cannot otherwise mean):
#     PREMUL_DEAD (emit_dfa.c, the pre-multiplied table's dead cell),
#     REG_SEL_ANY (internal.h), PCREC_DFA_DEAD (internal.h), ISL_SET_NONE and
#     ISL_SET_ALL (dfa.c, a character set's index: none, and the universal set),
#     PCREC_RXT_WAVE_RESERVED (internal.h, the reserved-wave marker)
#   API ENUM VALUES (a value the public header PROMISES, so it is a contract
#     rather than a policy): PCREC_ENGINE_DFA/PCREC_ENGINE_VM (lib/pcrec.h,
#     also spelled into every artifact), the five PCREC_TUNE_* dial positions
#     (D103's pinned contract — the NUMBER -2..+2 is the surface), and the two
#     `_DEFAULT`/`_NONE` budget pairs, which are 0/-1 request codes meaning
#     "use the compiled-in default" / "no budget"; the real defaults are
#     VM_DEFAULT_STEP_BUDGET / VM_DEFAULT_WORK_BUDGET, both IN the table
#   THE MEMOS' SIZE (dfa.c, the step memo and the payload edits): MEMO_SHARE,
#     a memo's share of the elements its machine holds, and MEMO_FREE, the size
#     always allowed. They move compile time and memory; neither the machine
#     nor what the element budgets are charged reads them, so no outcome does
#   THE PAYLOAD-EDIT MEMO (dfa.c): PAY_EDIT_MIN, the members from which a step
#     is remembered. The same kind: compile time and memory, no outcome
#   SCHEMA VERSIONS: PCREC_RXT_WAVE_BUILT (internal.h),
#     PCREC_ARTIFACT_ABI (emit_dfa.c, [EMIT-VERB] rider, D112 item 2 — the
#     emitted artifact's abi digit, one value shared by the two sites that
#     spell it: the essential generated-by header line and rx_info.abi's
#     own initializer)
#   THE FOURTH KIND — CARDINALITIES AND ORDINALS whose enum the (ii) rule
#     re-armed: VM_NRUNG (how many rungs exist, i.e. an array's length),
#     PAGE_SLOTS (src/gen/clskit.c, K212: a hash table's length, twice the
#     2 * max_k = 128 masks one section can put in it; it refuses nothing),
#     SDR_NONE/SDR_NO_ANCHORED/SDR_NO_PREMUL/SDR_NO_PREFILTER/SDR_MAX (the drop
#     ladder's rung ordinals plus its own highest-rung marker, which is what makes the enum
#     non-ordinal), TRIE_ENABLED (a 0/1 BUILD SWITCH, not a magnitude), and
#     PCREC_FIND_NTBL/PCREC_FIND_NBUNDLES ([FINDINGS], src/core/findings.c —
#     `sizeof pcrec_find_tbl / sizeof *pcrec_find_tbl` and its bundle-index
#     twin, VM_NRUNG's own idiom: how many rows the embedded, build-time-
#     generated store parsed to, not a value anything is measured against),
#     PCREC_LISTING_SECTIONS (src/core/internal.h — how many buffers a
#     `--emit-facts` listing is written in, one a section; facts_dump.c
#     asserts its own sections fit),
#     and SCAN_TEST_CALLS (src/gen/emit_dfa.c, [CLS-TREE] S2 — how many times
#     emit_scan_edge WRITES an edge's run test, the multiplicity the class
#     table prices a kit matcher at: a count of a code shape, forced by the
#     loop's layout, that no pattern, subject or policy can be measured
#     against), and CAND_FIN_REPORT (src/gen/emit_dfa.c, [OPT-REVEND] L0 —
#     the first of the four FINISH action tags `CandFinish.act` carries
#     (REPORT / NOMATCH / VERIFY / SEARCH). Its `= 1` is the enum's only
#     literal, the other three follow it implicitly: it reserves 0 for a
#     zero-initialised payload, so a cand_rows[] row that was never given a
#     `.u.finish` reads as "no action" and matches no `act ==` test. A tag
#     ordinal, in the same family as the SDR_* rungs above; nothing is
#     measured against it), and CRA_SEARCH_FROM (src/gen/emit_dfa.c,
#     [START-LANDING] SL2 — the first of the four RECOVER action tags
#     `CandRecover.act` carries (SEARCH_FROM / END_MINUS_W / LANDING /
#     REVERSE), CAND_FIN_REPORT's shape on the RECOVER slot: its `= 1`
#     reserves 0 for a zero-initialised payload. A tag ordinal), and
#     CO_NAME / CO_CLASS_ONCE_PER_MATCH (src/core/internal.h, [INLINE-C]
#     1b — the first member of a callout site's binding row tag and of its
#     firing class; the same `= 1` reserving 0 for a zero-initialised node,
#     so a site the parse or the sites pass never wrote matches no row. Tag
#     ordinals, recorded by lane ic1bfix: lane ic1b left them undispositioned),
#     and CAND_ASKF_EXISTS / _PROVEN0 / _LIBC_FREE / _INCLUDES / _PROVEN_PREV (src/gen/emit_dfa.c,
#     [MEMFN] R17-b' B1, lane fdb1 — the bits of `CandNode.kfields`, which
#     class fields a slot's kit ask may read: a bit set, 1/2/4/8 forced by
#     being one bit each; nothing is measured against them).
#     and NO_RAISE (src/core/limits.c, [CHECKERS] U2c-1 — the `-1` that
#     says "this limits.def row has no pcrec_options field raising it"; a
#     SENTINEL of the offset column, a value the offset type cannot otherwise
#     mean; nothing is measured against it).
#     and GCHK_PENDING (src/ir/dfa.c, [CHECKERS] U2c-3 — the `-1` id of a
#     product state's PENDING (unprojected, never interned) checker tuple;
#     every interned tuple id is >= 0, so -1 is a sentinel no id can mean;
#     nothing is measured against it; review r161 / lane u2c3tri).
#     These are numbers nothing can be measured against by construction.
#   A FIFTH KIND — A SEMANTIC WIDTH OF THE NEWLINE CONVENTION:
#     EW_EOL_SLACK (src/facts/endwin.c, [OPT-ENDWIN]). It is how many bytes
#     `$`/`\Z` may hold BEFORE the subject's end, which is the width of the
#     shipped newline convention and not a bound on anything: no pattern and
#     no subject can be measured against it, it can never be raised or
#     lowered as a policy, and the only thing that would move it is pcrec
#     adopting a multi-byte newline convention (DD-11), which is a semantics
#     change and would move the `$` position set with it. A limits.def row
#     would invite `--eol-slack=`, which is not a knob this tree can offer.
#   A SIXTH KIND — BIT POSITIONS IN A FILE-PRIVATE SET:
#     SA_BOT / SA_GSTART / SA_ANY (src/facts/startanch.c, [OPT-ANCHOR-VM],
#     [ENG-ABS-CARET]). The start
#     analysis learns TWO independent facts (`^`/`\A` and `\G`) that are not
#     ordered — a pattern can carry both and neither refines the other — so
#     the walk returns them as a set and these are which bit is which (SA_ANY,
#     "some start anchor", is the third bit, set beside either). They
#     are the same kind of number as `VM_NRUNG`'s above: nothing is measured
#     against a bit position, and the values are forced by the
#     representation rather than chosen as a policy.
#     PCREC_UCD_NS_BARE / _SC / _SCX / _BC / _BLK / _AGE (src/parse/ucd_tables.h,
#     [DPCOMPACT]) are the same kind: which bit of a property row's namespace
#     mask means which `\p` prefix. (The header is shared with the generator
#     and ucd_tables.c asserts the numbers agree, which the SIXTH kind's
#     file-private sets need not; nothing is measured against a bit position.)
#     EM_ANY (src/facts/widths.c, [NULLABLE-ANCH]): the same kind, the mask
#     set {mask 0} (`1u << EM_NONE`) that is the identity of `em_cat`'s
#     set-of-masks product; a bit-set value forced by the representation,
#     not measured against anything.
#     SA_MULTI (startanch.c too, unit U-A1 of docs/design/caret_scan_design.md):
#     the bit after the 256 byte values in that file's set of "what stands
#     before a start". Forced by the byte, not chosen.
#   A SEVENTH KIND — A TEST-BUILD FIXTURE SIZE:
#     PCREC_SIMD_WITNESS_PAD (src/gen/memfn_sites.c, [MEMFN] RQ-3): how many
#     pad lines the synthetic guarded block carries, compiled ONLY under the
#     test-only `-DPCREC_SIMD_WITNESS` build (tests/memfn/run_simd_guarded.sh).
#     The shipped compiler never contains it, nothing a caller compiles is
#     measured against it, and its size is chosen to make every length reader
#     reachable by the check, not as a policy.
#   AN EIGHTH KIND — A PART'S INTERFACE SHAPE ([COMPOUND] B1, src/core/
#     internal.h, `CompPart`): PCREC_PART_NEED_SEARCH / _MATCH_CAPS / _NEXT_POS
#     / _VALID_UPTO are which bit of a part's `need` word names which kept
#     root (a file-private bit set, the SIXTH kind's shape: nothing is
#     measured against a bit position), and PCREC_PART_ROLE_MAX is the width
#     of the role grammar itself ("1 to 3 characters" of [a-z0-9], the
#     `__<role>` suffix a part prefix is built from). It is a syntax width
#     like the newline convention's, not a resource bound: no pattern or
#     subject is measured against it and a caller cannot be offered a knob
#     for it without changing the spelling of every part's symbols.
#     [COMPOUND] B4 adds two of the same kind: PCREC_COMP_MAXPARTS (internal.h)
#     is the arity of the one combinator built (`first-nonzero` takes two
#     parts; the shell carries that many texts), and COMP_LEVER_ATTEMPTS
#     (compile.c) is the harness lever's one plain re-emission, a term of the
#     attempt bound's own arithmetic. Neither is measured against a pattern
#     or a subject.
#     K151 adds one: VM_RESTORE_MIN_CODE (emit_vm.c) is the shortest length of one emitted
#     line, a fact of the emitter that `vm_region` checks where it writes the
#     line. The bound it feeds is the emitted-code limit's own row.
#     r294 F1 adds one: VM_COST_MOST (emit_vm.c) is where the arithmetic of a
#     capacity stops instead of wrapping; every capacity an artifact declares
#     is clamped far below it, so no pattern is refused or changed by it.
#     The one writer of a DFA written as code adds three (src/gen/state_code.h,
#     one_writer_design.md section 2): CODE_FAIL, CODE_DONE and CODE_READ are the
#     places a jump goes to that are no state, below 0 beside the states'
#     numbers. Sentinels: nothing is measured against them.
#     ATTEMPT_STATE_CELLS and ATTEMPT_STATE_LEAST (src/gen/emit_dfa.c, ruling R-11) are part of the unit
#     PCREC_MAX_ATTEMPT_DFA_CELLS counts in: what a state costs beside its row.
#     The bound is that limits.def row; a caller raises it, never this.
#   A NINTH KIND — A TERM OF A COST MODEL BETWEEN ANSWER-IDENTICAL FORMS:
#     NARROW_PLACE_BYTES (src/gen/known.c, D257): the byte values a place of
#     the match may admit for the window search to have a first byte to look
#     for. No bound: it picks a search and refuses nothing. It goes with the
#     temporary row `narrow-place`.
#     FEW_BYTES, MANY_WAYS (src/gen/state_code.c): how many bytes may stay in a
#     state, and beside how many ways, for the `switch` to send them back
#     instead of a loop in front of it. Two texts of one state; counted
#     instructions, recorded at the constants.
#     LMWALK_K_HIT_UNMEASURED (src/gen/lmwalk.c, [LANDWALK] stage 1): the
#     constant cost the landmark walk's rarity row charges each landmark hit
#     beside its expected backward walk. It accepts, rejects and promises
#     nothing (both sides of the choice answer identically, and the walk has
#     its own deny); it prices a selection, so it is a number to MEASURE, not
#     a bound a caller raises, and its name carries the UNMEASURED label until
#     a measurement replaces it (docs/dev/lanes/p1build_report.md).
#     KS_MEAS_MAX (src/core/ks_measures.h, span_pick stage 2 unit S2a): the
#     measurement-set FORMAT's own field bound (docs/spec/measures.md §2.2¶1a,
#     a value and its noise are at most 10^15), the loader's mirror of the
#     kit's MF_MEASURE_MAX with equality asserted at build time. It is part of
#     a data format's grammar, like a schema version, not a policy a caller
#     raises; changing it is a format revision.
SCAN_FLOOR=30

TMP3="$(mktemp -d "${TMPDIR:-/tmp}/limits_check.XXXXXX")"
trap '[ -n "${KEEP:-}" ] || rm -rf "$TMP3"' EXIT

# (a) MASK: blank C comments (line and block, including multi-line) and the
# INTERIORS of string/char literals, preserving line numbering, and prefix
# every line with FILE:LINE. Everything downstream reads this stream, never
# the raw source — see (iii) above.
cat > "$TMP3/mask.awk" <<'AWKEOF'
{
    line = $0; out = ""; i = 1; n = length(line)
    while (i <= n) {
        c = substr(line, i, 1); d = substr(line, i, 2)
        if (inblock) {
            if (d == "*/") { inblock = 0; out = out "  "; i += 2 }
            else { out = out " "; i++ }
            continue
        }
        if (d == "/*") { inblock = 1; out = out "  "; i += 2; continue }
        if (d == "//") { while (i <= n) { out = out " "; i++ }; continue }
        if (c == "\"" || c == "'") {
            q = c; out = out q; i++
            while (i <= n) {
                e = substr(line, i, 1)
                if (e == "\\") { out = out "  "; i += 2; continue }
                if (e == q) { out = out q; i++; break }
                out = out " "; i++
            }
            continue
        }
        out = out c; i++
    }
    print FILENAME ":" FNR ":" out
}
AWKEOF

# (b) ENUM WALK over the masked stream: emit every numeric-valued member of
# every NON-ORDINAL enum (rule (ii) above). Brace-depth tracked so a nested
# initializer list cannot be read as a member boundary.
cat > "$TMP3/enums.awk" <<'AWKEOF'
{
  p1 = index($0, ":"); file = substr($0, 1, p1 - 1); r = substr($0, p1 + 1)
  p2 = index(r, ":"); lno = substr(r, 1, p2 - 1); txt = substr(r, p2 + 1)
  if (file != prevfile) { state = 0; depth = 0; nm_i = 0; prevfile = file }
  i = 1; n = length(txt)
  while (i <= n) {
    rest = substr(txt, i)
    if (state == 0) {
      if (rest ~ /^enum[^A-Za-z0-9_]/) { state = 1; i += 4; continue }
      i++; continue
    }
    if (state == 1) {
      c = substr(txt, i, 1)
      if (c == "{") { state = 2; depth = 1; buf = ""; nm_i = 0; i++; continue }
      if (c == ";" || c == "(") { state = 0; i++; continue }
      i++; continue
    }
    c = substr(txt, i, 1)
    if (c == "{") depth++
    else if (c == "}") {
      depth--
      if (depth == 0) { take(file, lno, buf); emit(); buf = ""; state = 0; i++; continue }
    }
    if (c == "," && depth == 1) { take(file, lno, buf); buf = ""; i++; continue }
    buf = buf c; i++
  }
}
function take(f, l, b,   nm, val) {
  gsub(/^[ \t]+|[ \t]+$/, "", b); if (b == "") return
  if (!match(b, /^[A-Za-z_][A-Za-z0-9_]*/)) return
  nm = substr(b, RSTART, RLENGTH); val = ""
  if (match(b, /=[ \t]*\(?-?[0-9]+[uUlL]*\)?[ \t]*$/)) {
    val = substr(b, RSTART + 1); gsub(/[ \t()uUlL]/, "", val)
  } else if (b ~ /=/) { val = "X" }
  E_f[nm_i] = f; E_l[nm_i] = l; E_n[nm_i] = nm; E_v[nm_i] = val; nm_i++
}
function emit(   j, ordinal) {
  ordinal = 1
  for (j = 0; j < nm_i; j++) if (E_v[j] != "" && E_v[j] != (j "")) { ordinal = 0; break }
  if (!ordinal)
    for (j = 0; j < nm_i; j++)
      if (E_v[j] != "" && E_v[j] != "X")
        print E_f[j] ":" E_l[j] ":enum member " E_n[j] " = " E_v[j] "\t" E_n[j]
  nm_i = 0
}
AWKEOF

find "$ROOT_DIR/src" "$ROOT_DIR/cli" "$ROOT_DIR/lib" \
     \( -name '*.c' -o -name '*.h' \) -print0 2>/dev/null \
  | sort -z | xargs -0 awk -f "$TMP3/mask.awk" > "$TMP3/masked.txt"

# object-like `#define NAME <numeric literal>` (a leading `(` allowed, so
# `#define REG_SEL_ANY (-1)` and `#define ABLOCK_MIN (64 * 1024)` are seen)
grep -E ':[[:space:]]*#[[:space:]]*define[[:space:]]+[A-Za-z_][A-Za-z0-9_]*[[:space:]]+\(?-?[0-9]' \
    "$TMP3/masked.txt" \
  | sed -E 's@^(.*:[0-9]+:)[[:space:]]*#[[:space:]]*define[[:space:]]+([A-Za-z_][A-Za-z0-9_]*)[[:space:]]+@\1#define \2 @' \
  | awk -F: '{ nm = $0; sub(/^.*#define /, "", nm); sub(/ .*$/, "", nm); print $0 "\t" nm }' \
  > "$TMP3/scan.txt"
awk -f "$TMP3/enums.awk" "$TMP3/masked.txt" >> "$TMP3/scan.txt"

# The two allowlists. Every name here is argued in the comment block above.
LIMIT_ALLOWLIST="TRIE_MAX_RDEPTH
MAX_GROUPS
ABLOCK_MIN
LEGEND_MAX_STATES
LEGEND_MAX_EXAMPLE
CAND_EVAL_MAX
VM_MAX_STRIDE
VM_FAST_TIER_BYTES
VM_FAST_TIER_MIN
VM_MRL_DYN_MAX
PCREC_WSTMT_POS
PCREC_WSTMT_REACH
PCREC_LC_MAX_BACK
PCREC_LC_MAX_ALIGN_UNMEASURED
LC_STACK
ANF_READS_PER_UNIT
ANF_PASS_READS
ANF_COUNTS_PER_READ
WORK_THREADS
WORK_TRANSITION"

NONLIMIT_ALLOWLIST="PREMUL_DEAD
PCREC_LISTING_SECTIONS
PAGE_SLOTS
MEMO_SHARE
MEMO_FREE
PAY_EDIT_MIN
REG_SEL_ANY
PCREC_DFA_DEAD
ISL_SET_NONE
ISL_SET_ALL
PCREC_RXT_WAVE_RESERVED
PCREC_ENGINE_DFA
PCREC_ENGINE_VM
PCREC_TUNE_MIN_SIZE
PCREC_TUNE_SIZE
PCREC_TUNE_BALANCED
PCREC_TUNE_SPEED
PCREC_TUNE_MAX_SPEED
PCREC_STEP_BUDGET_DEFAULT
PCREC_STEP_BUDGET_NONE
PCREC_WORK_BUDGET_DEFAULT
PCREC_WORK_BUDGET_NONE
PCREC_RXT_WAVE_BUILT
PCREC_ARTIFACT_ABI
VM_NRUNG
SDR_NONE
SDR_NO_ANCHORED
SDR_NO_PREMUL
SDR_NO_PREFILTER
SDR_MAX
TRIE_ENABLED
EW_EOL_SLACK
SA_BOT
SA_GSTART
SA_ANY
SA_MULTI
PCREC_FIND_NTBL
PCREC_SIMD_WITNESS_PAD
PCREC_FIND_NBUNDLES
SCAN_TEST_CALLS
EM_ANY
CAND_FIN_REPORT
CAND_ASKF_EXISTS
CAND_ASKF_PROVEN0
CAND_ASKF_LIBC_FREE
CAND_ASKF_INCLUDES
CAND_ASKF_PROVEN_PREV
CRA_SEARCH_FROM
CO_NAME
CO_CLASS_ONCE_PER_MATCH
NO_RAISE
GCHK_PENDING
PCREC_PART_NEED_SEARCH
PCREC_PART_NEED_MATCH_CAPS
PCREC_PART_NEED_NEXT_POS
PCREC_PART_NEED_VALID_UPTO
PCREC_PART_ROLE_MAX
PCREC_COMP_MAXPARTS
COMP_LEVER_ATTEMPTS
ATTEMPT_STATE_CELLS
ATTEMPT_STATE_LEAST
VM_RESTORE_MIN_CODE
VM_COST_MOST
CODE_FAIL
CODE_DONE
CODE_READ
FEW_BYTES
MANY_WAYS
LMWALK_K_HIT_UNMEASURED
NARROW_PLACE_BYTES
KS_MEAS_MAX
PCREC_UCD_NS_BARE
PCREC_UCD_NS_SC
PCREC_UCD_NS_SCX
PCREC_UCD_NS_BC
PCREC_UCD_NS_BLK
PCREC_UCD_NS_AGE"

TABLE_NAMES="$NAMES"
SCANNED_NAMES="$(cut -f2 "$TMP3/scan.txt" | sort -u)"
nscan="$(grep -c . "$TMP3/scan.txt" || true)"

# --- 3a: every scanned constant is dispositioned ---------------------------
bad_hits=0
while IFS=$'\t' read -r site ident; do
    [ -z "$ident" ] && continue
    grep -qxF "$ident" <<< "$TABLE_NAMES" && continue
    grep -qxF "$ident" <<< "$LIMIT_ALLOWLIST" && continue
    grep -qxF "$ident" <<< "$NONLIMIT_ALLOWLIST" && continue
    bad "[code] $site -- '$ident' is a numeric constant outside limits.def and is on NEITHER allowlist. Make it a limits.def row, or add it to the LIMIT allowlist (a bound excluded by limits.h's own rule) or the NON-LIMIT allowlist (a sentinel, API enum value, schema version or cardinality) WITH ITS REASON"
    bad_hits=$((bad_hits + 1))
done < "$TMP3/scan.txt"
if [ "$bad_hits" -eq 0 ]; then
    ok "[code] all $nscan numeric #define/enum-member constants under src/, cli/ and lib/ are dispositioned — a limits.def row, the LIMIT allowlist, or the NON-LIMIT allowlist. The scan is NOT keyed on the constant's name (D107)"
fi

# --- 3b: the scan is not vacuous (K35) -------------------------------------
if [ "$nscan" -ge "$SCAN_FLOOR" ]; then
    ok "[code-floor] the scan reached $nscan constants, at or above its floor of $SCAN_FLOOR"
else
    bad "[code-floor] the scan reached only $nscan constant(s), below its floor of $SCAN_FLOOR — the masker or the enum walk has stopped matching, and an empty population classifies perfectly"
fi

# --- 3c: no allowlist entry the scan never reaches ([MECH-REACH]) ----------
unreached=""
while IFS= read -r a; do
    [ -z "$a" ] && continue
    grep -qxF "$a" <<< "$SCANNED_NAMES" || unreached="$unreached $a"
done <<< "$LIMIT_ALLOWLIST
$NONLIMIT_ALLOWLIST"
if [ -z "$unreached" ]; then
    ok "[code-reach] every one of the $(printf '%s\n%s\n' "$LIMIT_ALLOWLIST" "$NONLIMIT_ALLOWLIST" | grep -c .) allowlist names was actually reached by the scan — no entry is excusing a constant that is no longer there, and none is masking a site the scan stopped reaching"
else
    bad "[code-reach] allowlist name(s) the scan never reached:$unreached — either the constant is gone (drop the entry) or the scan no longer reaches its site (fix the scan, do not drop the entry)"
fi

# ---------------------------------------------------------------------------
# 4. OVERRIDE HONESTY: the dump's override column vs cli/main.c's ACTUAL
#    caller-facing flag surface ([LIM-OVR], O-18 §3(a))
# ---------------------------------------------------------------------------
# BUILD_D's own rendering ("-D") carries a CLAIM — "only a build-time -D
# moves it; never a caller lever" — and this arm is what would have caught
# it being false: it reads cli/main.c directly (never limits.def's own
# override token, K35's "a control must not share a source with what it
# controls") and cross-checks BOTH directions against the dump.
#
# Scoped to the FLAG_D/BUILD_D population (the BUILD_D/FLAG_D rows the [LIM-OVR] token
# split concerns), not to every "flag"-rendering row in the table: eleven
# rows render bare "flag" and five of those have no `-D` machinery at
# all (a caller flag with no build-time-movable default is not this arm's
# question), so widening the manifest below to cover them would be a
# different, larger claim this row's charter never asked for.

# (a) cli/main.c's raise_only_limits[] table, extracted independently of
#     limits.def. Since RAISE-ONLY-FAMILY (r197 F1b) the table's rows are an
#     X-macro expansion of src/core/raise_only.def: the arm reads the array
#     literal, requires it to expand that file (else its rows are read from
#     the literal itself), and takes each PCREC_RAISE_ONLY row's first
#     argument (the flag strings and field names contain no PCREC_ token).
RO_LITERAL="$(awk '
    /raise_only_limits\[\][[:space:]]*=[[:space:]]*\{/ { f = 1; next }
    f && /^\};/ { f = 0 }
    f { print }
' "$ROOT_DIR/cli/main.c")"
if grep -q '#include "core/raise_only.def"' <<< "$RO_LITERAL"; then
    RAISE_ONLY_NAMES="$(grep -oE '^PCREC_RAISE_ONLY\(PCREC_[A-Z0-9_]+' "$ROOT_DIR/src/core/raise_only.def" \
                        | sed 's/^PCREC_RAISE_ONLY(//' | sort -u)"
else
    RAISE_ONLY_NAMES="$(grep -oE 'PCREC_[A-Z0-9_]+' <<< "$RO_LITERAL" | grep -v '^PCREC_RAISE_ONLY$' | sort -u)"
fi

EXPECT_RAISE_ONLY="$(cat <<'EOF' | sort
PCREC_MAX_VM_EMIT_CODE_BYTES
PCREC_MAX_EMIT_BYTES
PCREC_MAX_NFA_STATES
PCREC_MAX_DFA_STATES_GOTO
PCREC_MAX_SUBSET_ELEMS
PCREC_MAX_AUTO_DFA_ELEMS
PCREC_MAX_LOOKAROUND_DFA_CELLS
PCREC_MAX_ATTEMPT_DFA_CELLS
EOF
)"
if [ "$RAISE_ONLY_NAMES" = "$EXPECT_RAISE_ONLY" ]; then
    ok "[override-src] cli/main.c's raise_only_limits[] table names exactly the 8 expected limits.def rows"
else
    bad "[override-src] cli/main.c's raise_only_limits[] table drifted from the expected 8-row manifest -- a raise-only flag was added, removed or renamed with this check's manifest left behind. Diff:"
    diff <(printf '%s\n' "$EXPECT_RAISE_ONLY") <(printf '%s\n' "$RAISE_ONLY_NAMES") >&2 || true
fi

# (b) the two BESPOKE (non-table) caller levers among the FLAG_D population:
#     --warn-emit-bytes= sets pcrec_options.warn_emit_bytes and
#     --window-search-width= sets pcrec_options.window_search_width
#     ([COVER-CAP] stage 2, cover_cap.md §11.2.1) directly in cli_parse's own
#     else-if chain, never through the table above, because each is SETTABLE
#     rather than raise-only (docs/spec/match_api.md's "`warn_emit_bytes` is
#     not raise-only"; tuning.md section 2.56 for the width) and so does not
#     fit that table's shape. Verified live rather than assumed, each its own
#     ok/bad pair.
BESPOKE_FLAG_NAMES=""
if grep -q '"--warn-emit-bytes=' "$ROOT_DIR/cli/main.c"; then
    ok "[override-src] cli/main.c still carries the bespoke --warn-emit-bytes= flag (PCREC_DEFAULT_WARN_EMIT_BYTES's caller lever)"
    BESPOKE_FLAG_NAMES="PCREC_DEFAULT_WARN_EMIT_BYTES"
else
    bad "[override-src] --warn-emit-bytes= is gone from cli/main.c -- PCREC_DEFAULT_WARN_EMIT_BYTES's FLAG_D override is now UNVERIFIED against a real site"
fi
if grep -q '"--window-search-width=' "$ROOT_DIR/cli/main.c"; then
    ok "[override-src] cli/main.c still carries the bespoke --window-search-width= flag (PCREC_DEFAULT_WINDOW_SEARCH_WIDTH's caller lever)"
    BESPOKE_FLAG_NAMES="$BESPOKE_FLAG_NAMES
PCREC_DEFAULT_WINDOW_SEARCH_WIDTH"
else
    bad "[override-src] --window-search-width= is gone from cli/main.c -- PCREC_DEFAULT_WINDOW_SEARCH_WIDTH's FLAG_D override is now UNVERIFIED against a real site"
fi

CALLER_LEVER_NAMES="$(printf '%s\n%s\n' "$RAISE_ONLY_NAMES" "$BESPOKE_FLAG_NAMES" | grep -v '^$' | sort -u)"

# (c) cross-check every dump row whose RENDERED override is "-D" or
#     "flag+-D" (the two spellings override_name() gives BUILD_D/FLAG_D --
#     see limits_dump.c), BOTH directions -- this is what would have
#     caught [LIM-OVR]: a row with a real caller-facing lever whose
#     override does not say so, or a row claiming one it does not have.
FLAGD_ROWS="$(printf '%s\n' "$DATA" | awk -F'\t' '$5 == "-D" || $5 == "flag+-D"')"
n_flagd="$(printf '%s\n' "$FLAGD_ROWS" | grep -vc '^$' || true)"
n_flagd_honest=0
mismatch=0
while IFS=$'\t' read -r name value unit kind override anchor desc; do
    [ -z "$name" ] && continue
    has_lever=0
    grep -qxF "$name" <<< "$CALLER_LEVER_NAMES" && has_lever=1
    if [ "$has_lever" -eq 1 ] && [ "$override" != "flag+-D" ]; then
        bad "[override-honesty] $name has a REAL caller-facing flag in cli/main.c but its dump override is '$override' -- the exact [LIM-OVR] shape, a hidden lever"
        mismatch=$((mismatch + 1))
    elif [ "$has_lever" -eq 0 ] && [ "$override" = "flag+-D" ]; then
        bad "[override-honesty] $name's dump override is 'flag+-D' (claims a caller flag) but no cli/main.c site (table or bespoke) was found for it -- a stale claim"
        mismatch=$((mismatch + 1))
    else
        n_flagd_honest=$((n_flagd_honest + 1))
    fi
done <<< "$FLAGD_ROWS"
if [ "$mismatch" -eq 0 ]; then
    n_flag_plus_d="$(awk -F'\t' '$5=="flag+-D"' <<< "$FLAGD_ROWS" | grep -vc '^$')"
    n_plain_d="$(awk -F'\t' '$5=="-D"' <<< "$FLAGD_ROWS" | grep -vc '^$')"
    ok "[override-honesty] all $n_flagd_honest '-D'/'flag+-D' rows agree with cli/main.c's actual flag surface, both directions ($n_flag_plus_d render 'flag+-D' with a real lever each, $n_plain_d render plain '-D' with none)"
fi

echo
echo "== Summary =="
echo "checks passed: $npass"
echo "checks failed: $nfail"
[ "$nfail" -eq 0 ]

#!/usr/bin/env bash
# tests/codegen/run_dfa_stamps.sh — [DD-13]: the DFA artifact's D46 SELECTION
# STAMPS, held to the loop they describe.
#
# =========================================================================
# WHAT IS BEING DEFENDED
# =========================================================================
# `src/gen/emit_dfa.c` stamps three macros on every DFA artifact:
#
#     #define RX_ENGINE        "dfa"
#     #define RX_DFA_SCAN      "unanchored" | "attempt" | "empty"
#     #define RX_DFA_PREFILTER "none" | "memchr" | "memchr-bounded"
#                            | "byte-class" | "byte-class-bounded"
#                            | "offset-set" | "offset-set-bounded"   [OPT-K]
#                            | "run-pinned" | "run-pinned-bounded"   [OPT-LITSCAN] S1
#                            | "first-memchr-bounded"
#                            | "first-class-bounded"                 [START-SET] stage 3
#                            | "handoff"                             [REQ-HANDOFF-L1]
#
# ...and, since [DD-13c], the RUNTIME MIRRORS of the last two in the emitted
# `struct rx_info` (`.scan`, `.prefilter`; docs/spec/match_api.md §6), which
# this file holds to the macros they mirror on every artifact of both engines.
#
# docs/spec/match_api.md §6.3 rules `RX_ENGINE` UNCONDITIONAL — present on every
# artifact both engines produce, so a consumer may `#if` on it without knowing
# which engine it got. pcrec-bench buckets its rows by these.
#
# [DD-13c], 2026-08-25 — r37's TWO SCOPE FINDINGS, and both of them changed
# what this file has to assert:
#
#   (#5) `"empty"` IS A THIRD SCAN VALUE. A pattern the analysis proves can
#        match nothing emits a body that is one `return 0` — no table, no loop,
#        no skip — on BOTH engines (`\B\b` unanchored, `^\B\b` under
#        ENG_ATTEMPT). Those artifacts used to stamp the name of a loop they do
#        not contain, and this check EXEMPTED them from the scan comparison to
#        avoid asserting against a `-`. There is a value for them now, so the
#        bucket asserts `"empty"` instead of exempting.
#
#   (#6) THE SCAN FACTS ARE NOT DFA-ARTIFACTS-ONLY; they belong to every
#        artifact that CONTAINS a DFA scan. The §6.1 HYBRID is a VM artifact
#        that inlines this same emitter's scan as `static rx_prefilter` —
#        tables, D11 bound, candidate-start filter and all — and it stamps the
#        two DFA lines for it. So the old rule here ("no RX_DFA_* on a VM
#        artifact") is replaced by an IFF, asserted both ways over the corpus:
#
#            a VM artifact carries RX_DFA_SCAN + RX_DFA_PREFILTER
#              <=> its emitted text contains an inlined `rx_prefilter` body
#              <=> RX_VM_PREFILTER is "hybrid"
#
#        `RX_VM_PREFILTER` (does the VM RUN a capture-erased DFA ahead of the
#        program) and `RX_DFA_PREFILTER` (what candidate-start filter the DFA
#        scan itself carries) are two different selections and both are stamped;
#        they are not two spellings of one fact.
#
# =========================================================================
# THE CONTROL DOES NOT SHARE A SOURCE WITH WHAT IT CONTROLS
# =========================================================================
# docs/dev/learnings.md §3 is the rule this file is built against, and the
# obvious wrong version of this check is the one that reads the stamp and
# checks it is well-formed: that asserts the emitter can print a string.
#
# So EVERY verdict below is derived from the EMITTED MATCHER TEXT — the loop,
# the tables and the `memchr` call — and compared against the stamp. The two
# come out of different WRITE SITES in the emitter (both read the ONE
# `unanch_start` derivation — a defect inside it leaves stamp and loop
# agreeing; that is the differential suites' job, r37 B3) (`emit_dfa_stamps` writes the
# macros; `emit_unanchored`/`emit_attempt` write the loop), so a stamp that
# drifts from the mechanism it names is a RED here. That is the whole claim: a
# stamp nobody can check against the artifact is decoration, and D46 asks for
# an observable selection point, not a comment.
#
# THE ENGINE DISCRIMINATOR IS THE PROGRAM, NOT A MACRO. A VM artifact is one
# that contains `goto rx_L0;` (its computed-goto program's entry — the same
# marker `run_recursion_identity.sh`'s program-region extractor uses). Reading
# `RX_ENGINE` to decide which artifact kind to check `RX_ENGINE` on is the
# circularity this note exists to refuse.
#
# THE HYBRID DISCRIMINATOR IS THE SAME KIND OF THING: the emitted DEFINITION
# `static int rx_prefilter(const unsigned char *subject, ...` — the line
# `emit_search_head` writes when emit_vm.c asks emit_dfa.c for a scan under a
# private name. It is matcher text, not a stamp, so BOTH `#define` families the
# iff relates are compared against it and neither is ever checked against the
# other alone. (MEASURED on this tree: on `(a)\1`, a non-hybrid VM artifact,
# every DFA marker in `read_artifact` reads 0.)
#
# =========================================================================
# VALIDATION (the check was made to fail on purpose before it shipped)
# =========================================================================
# Recorded 2026-08-25, lane srStamp, each planted in src/gen/emit_dfa.c,
# rebuilt, run, and reverted:
#
#   1. `emit_dfa_stamps`'s `_DFA_SCAN` value inverted (attempt <-> unanchored):
#      RED, 8 checks failed -- all 7 witnesses, plus [agreement] "991 artifacts
#      stamp a scan shape their emitted loop does not have" (991 = every DFA
#      artifact that HAS a loop; the 4 empty-engine ones are exempt from that
#      axis by construction and stayed green, which is the bucket working).
#   2. `dfa_prefilter_name`'s bounded arms dropped (`us.views` ignored):
#      RED, 3 checks failed -- the two `-bounded` witnesses, plus [agreement]
#      "112 artifacts stamp a prefilter their emitted loop does not have".
#      **112 is exactly the 61 `memchr-bounded` + 51 `byte-class-bounded` in
#      the corpus distribution below**, i.e. the red is precisely plan.md
#      [DD-13] (b)'s distinction going silent and nothing else. Note the SCAN
#      axis and the empty-engine bucket stayed GREEN through this one: the
#      check localises the defect to the axis that broke rather than going
#      uniformly red, which is what makes a failure here readable.
#   3. the whole `emit_dfa_stamps` call removed: RED, 9 checks failed -- all 7
#      witnesses, plus [stamps] "995 artifacts are missing a selection stamp"
#      (995 = every DFA artifact), plus the empty-engine bucket's own
#      non-vacuity check -- with every stamp absent nothing reaches the bucket
#      (r37 #5 spelled out the ninth). The VM half stayed green, correctly: the
#      VM stamps its own `RX_ENGINE` through the shared emitter.
#   4. the witness table pointed at a VM artifact (`(a)\1` in place of `abc`):
#      RED with "'(a)\1' is a vm artifact, not a DFA one -- this row has
#      stopped testing what it names", and the OTHER six witnesses stayed
#      green. A pattern that changes engine cannot quietly stop testing.
#
# THE COUNTS ABOVE ARE MEASURED, and the first draft of this comment had them
# wrong (386 / 92 / 2,022, written from expectation before the plants were
# run). They are recorded here as run, from
# `scratchpad/srStamp/validate.log`.
#
# [DD-13c], 2026-08-25, lane srStamp2 — THREE MORE, one per rule this change
# added. Each planted in the emitter, rebuilt (`make -j4`), run at `PROCS=4`,
# and reverted; the clean baseline for all three is **26 passed / 0 failed**.
#
#   5. `emit_vm.c`'s `if (job->fit.prefilter) pcrec_emit_dfa_scan_stamps(...)`
#      REMOVED — r37 #6 restored as a defect, the hybrid silent again:
#      RED, 21/5 — both hybrid VM witnesses ("carries an inlined DFA scan, but
#      stamps scan=0 prefilter=0"), [iff] "1263 VM hybrid artifact(s) inline a
#      DFA scan and stamp nothing about it", AND the two comparison-shortfall
#      lines ("the SCAN comparison ran on 995 artifacts but 2258 contain a DFA
#      scan ... 1263 were routed past it"; the same for the prefilter axis).
#      The DFA half, the empty bucket and its manifest all stayed GREEN.
#      **THOSE LAST TWO REDS ARE WHY THE DENOMINATORS ARE COUNTED.** On the
#      first pass this plant scored 21/3: the [agreement] verdicts read "all
#      2258 artifacts" while 1,263 had been routed past the comparison by the
#      missing-stamp `continue` — a TRUE sentence about a population nobody
#      compared, which is docs/dev/learnings.md §3's failure appearing inside a
#      check written to that lesson. `SCANCMP`/`PFCMP` are counted at the
#      comparison sites now and the shortfall is asserted.
#   6. the same call left in but the `fit.prefilter` GATE dropped, so a
#      NON-hybrid VM artifact carries the macros too (`job->engine` unset =>
#      it stamps "empty"/"none" about a DFA that does not exist):
#      RED, 24/2 — the `(a)\1` witness and [iff] "225 VM artifact(s) carry a
#      RX_DFA_* macro with no DFA scan in the artifact to describe". The
#      hybrid direction of the iff stayed GREEN, which is the point of
#      asserting an iff as two verdicts rather than one.
#   7. `dfa_scan_name`'s `if (dfa_engine_is_empty(cx)) return "empty";`
#      REMOVED — r37 #5 restored as a defect:
#      RED, 23/3 — both `empty` witnesses (`\B\b` reverts to "unanchored",
#      `^\B\b` to "attempt": the two engines' different wrong answers) and
#      [agreement] "8 artifact(s) stamp a scan shape their emitted body does
#      not have" — 4 DFA artifacts + the 4 hybrids that inline an empty scan.
#      The printed scan tally reverts to `unanchored=815 attempt=180` with no
#      `empty` value at all, which is the distribution [DD-13] shipped. The
#      iff and the manifest stayed GREEN.
#
#   8. `emit_info_def`'s `.scan` written from a SECOND spelling (the literal
#      "unanchored") instead of `dfa_scan_name` — the runtime mirror and the
#      macro derived independently, which is the one thing the "one derivation,
#      two spellings" claim forbids:
#      RED, 28/1 — [mirror] "376 rx_info field(s) disagree with the macro they
#      mirror". **376 IS EXACTLY 368 `attempt` + 8 `empty`**, i.e. every
#      artifact whose scan is not the planted constant and nothing else, which
#      is the red localising to the defect rather than going uniformly red.
#   9. the mirror fields not emitted at all (`if (0)` on both arms):
#      RED, 27/2 — [mirror] "2483 artifact(s) are missing an rx_info mirror
#      field" AND [mirror] "the mirror comparison ran on 0 artifacts but 2483
#      compiled — 2483 were routed past it". **THE SECOND RED IS THE POINT.**
#      Without the line-count assertion and the counted denominator, a mirror
#      that silently stopped being emitted would make the value comparison
#      VACUOUSLY TRUE and this check would have gone green on an artifact
#      surface that no longer existed.
#
# Recorded as run, from `scratchpad/srStamp2/v_*.log`.
#
# THE POPULATION IS PRINTED AND FLOORED (K35's remedy): a check whose
# population comes from a pipeline nobody counts cannot report that the
# pipeline lost a third of it.
#
# Usage: bash tests/codegen/run_dfa_stamps.sh
# Env: PCREC (default <root>/build/pcrec), KEEP=1

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
KEEP="${KEEP:-0}"
. "$ROOT_DIR/tests/lib/gen_timeout.sh"   # [K37] pcrec_run: a bounded compiler
. "$ROOT_DIR/tests/lib/procs_default.sh"   # [CORPUS-PCAP] perf-core count on darwin, else NCPU

WORKDIR="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"
cleanup() {
    if [ "$KEEP" = "1" ]; then echo "dfa-stamps: KEEP=1, temp dir: $WORKDIR" >&2
    else rm -rf "$WORKDIR"; fi
}
trap cleanup EXIT

pass=0; fail=0
ok()  { echo "PASS: $1"; pass=$((pass + 1)); }
bad() { echo "FAIL: $1" >&2; fail=$((fail + 1)); }

[ -x "$PCREC" ] || { echo "FAIL: dfa-stamps: no compiler at $PCREC — run \`make\` first" >&2; exit 1; }

# THE DOCUMENTED VALUE SETS, spelled here so this file states the contract it
# checks rather than accepting whatever the emitter says. Any value outside
# these is a failure even if it agrees with the loop: a new mechanism needs a
# spec hunk (docs/spec/match_api.md §6.3) and a line here, in the same change.
SCAN_VALUES="unanchored rev-end cover attempt empty landmark-walk"   # landmark-walk: [LANDWALK] stage 1, match_api.md §6.3.4
PF_VALUES="none memchr memchr-bounded byte-class byte-class-bounded offset-set offset-set-bounded run-pinned run-pinned-bounded first-memchr-bounded first-class-bounded handoff"

# ---------------------------------------------------------------------------
# The per-artifact derivation: read an artifact on stdin, print
#     <engine> <scan> <prefilter>
# derived ENTIRELY from the emitted matcher text.
# ---------------------------------------------------------------------------
# `awk` and not a pile of `grep`s because each artifact is read ONCE and every
# marker is an anchored, exact-substring test on a line the emitter writes
# verbatim (the strings below are `pcrec_sb_puts`/`pcrec_sb_printf` literals in
# src/gen/emit_dfa.c; each is named in the comment beside it).
read_artifact() {
    # ONE PASS, ONE PROCESS. The sweep runs this ~2,800 times, so the derived
    # facts AND the stamps come out of a single `awk` rather than a `derive`
    # plus four `sed`/`grep` calls (measured: 3m50s -> 1m10s for the sweep).
    # The two halves stay VISIBLY SEPARATE inside it — the `d_*` fields are
    # built only from matcher text, the `s_*`/`n_*` fields only from `#define`
    # lines — because a single pass is a performance choice and must not
    # become a shared source (docs/dev/learnings.md §3).
    awk '
        # ---- (i) DERIVED: the emitted matcher text, and nothing else -------
        /^    goto rx_L0;$/                    { vm = 1 }                       # emit_vm.c: the program entry
        /^static int rx_prefilter\(const unsigned char \*subject, /            \
                                               { hybrid = 1 }                   # emit_search_head (emit_dfa.c) under the private name emit_vm.c gives it: THE INLINED DFA SCAN
        /^    \(void\)subject; \(void\)subject_length; \(void\)search_from; \(void\)capture_spans;$/ \
                                               { mtnothing = 1 }                # emit_dfa.c: the empty engine
        /^    const size_t start_max = /       { attempt = 1 }                  # emit_attempt: the per-start loop
        /^    for \(int revend_seed = 0; /    { revend = 1 }                   # emit_rev_end: the reverse walk from the end ([OPT-REVEND] L2)
        /^    if \(subject_length > 0 && subject\[subject_length - 1\] == / { revend = 1 } # D164 B3: the walk in form one-seed (emit_rev_end_one_seed)
        /^    unsigned revend_dist = 0;/       { revend = 1 }                   # D164 B3: the walk in form tagged (emit_rev_end_tagged)
        # [CC-DIFF] STEP 1(b): was rx_forward_next_state[ (the forward table
        # declaration itself) until the uniform-table fold made that
        # declaration OPTIONAL -- a folded machine emits no table at all, so
        # that anchor read no loop on every folded artifact (31 in the
        # corpus at this writing) though the unanchored scan is genuinely
        # there. The call site survives folding UNCHANGED (token_step keeps
        # the call and the state/class arguments; only the table argument
        # drops) and is unique to this shape -- attempt dispatches by
        # goto star, never by a _step call -- so it is the anchor that does
        # not go stale when the table it used to name stops existing.
        /forward_state = rx_forward_step\(/    { unanch = 1 }                   # emit_unanchored: the forward step call
        # [LANDWALK] THE LANDMARK WALK: its reach local, written once before the
        # per-landmark loop (emit_landmark_walk). The walk ends in the
        # relocate (an unanchored scan from the walk start), so this marker
        # outranks the forward step call above in the END rule.
        /^    size_t lmwalk_reach = search_from;$/ { lmwalk = 1 }               # emit_landmark_walk
        # D172 S3 THE COVER WALK: the report of [c, c + k) off the kit candidate
        # (emit_cover: emit_search_success over `scan_position`, its only caller
        # with that start); no machine runs in it
        /capture_spans\[0\]\[0\] = \(ptrdiff_t\)scan_position; \*\(unsigned __PTRDIFF_TYPE__ \*\)&capture_spans\[0\]\[1\] = \(unsigned __PTRDIFF_TYPE__\)\(\(ptrdiff_t\)scan_position \+ [0-9]+\);/ \
                                               { cover = 1 }                    # emit_cover
        /const void \*q = memchr\(subject \+ start, /   { pf_at = 1 }           # emit_attempt: D63 attempt skip
        /const void \*q = memchr\(subject \+ scan_position, / {                 # emit_unanchored: the memchr arm
                                                 pf_mc = 1
                                                 if ($0 ~ /subject_length - 1 - scan_position\)/) bnd = 1 }
        /!rx_can_begin_match\[subject\[scan_position\]\]/ {                     # emit_unanchored: the bitmap arm
                                                 pf_bc = 1
                                                 if ($0 ~ /while \(scan_position \+ 1 < subject_length &&/) bnd = 1 }
        # [START-SET] stage 3, THE DFA HAT: its own table (the start set, not
        # the escape set) and the conditional re-seed only its two forms write
        # (pf_emit_moved_reseed); a memchr arm WITH that re-seed is the hat.
        /!rx_start_bytes\[subject\[scan_position\]\]/ { pf_fc = 1 }          # pf_emit_first_class_bounded
        /if \(scan_position > skip_from\) forward_state = rx_forward_seed_state\[/ { hat = 1 }  # pf_emit_moved_reseed
        # [OPT-K] the offset-k arm. The CALL is the marker, not the body of
        # the helper: that body is emitted at file scope and its `memchr` and
        # bitmap lines read `pos` where the four older arms above read
        # `scan_position`, so no pattern of theirs can fire on it and the two
        # derivations stay independent by spelling rather than by order.
        # (NO APOSTROPHES IN THIS BLOCK: it is inside a single-quoted awk
        # program, and one closes it -- which is how this comment was written
        # the first time, and bash reported the syntax error 14 lines below.)
        /size_t cand = rx_ofsskip\(subject, subject_length, scan_position/ {
                                                 pf_ofs = 1 }
        /^            if \(cand < subject_length\) \{$/ { ofs_bnd = 1 }         # emit_unanchored: the D11 clamp arm
        # [REQ-HANDOFF-L1] THE RE-ENTERED HANDOFF: the restart block re-asks the
        # pre-check gate when its kept hit is behind the scan (pf_emit_handoff).
        # [CHECKERS] U3 step 4: the K<0 form (a run reached behind the start, a
        # checker-product lookbehind) re-asks only past the reach back of the run,
        # `... && scan_position - landmark_position > K` (both spellings read).
        /^ *if \(landmark_position < scan_position( && scan_position - landmark_position > [0-9]+)?\) \{$/ { pf_ho = 1 }
        # [OPT-LITSCAN] S1 the RUN TERM, read off the helper body itself: the
        # one compare an offset-set helper never emits (its verifies are byte
        # compares and table probes), so it tells the run rows apart without
        # reading the stamp. SCOPED TO THE rx_ofsskip BODY since S1 step 6:
        # the run pre-check blocks (rx_reqrun, rx_reqrun_whole) come from the
        # same emitter and carry the same compare, and an unscoped match read
        # every offset-set artifact with a run pre-check as run-pinned.
        /^static inline size_t rx_ofsskip__body\(/      { in_ofs = 1 }   # the loop (R4e.0b routing)
        /^}$/                                           { in_ofs = 0 }
        # [OPT-LITSCAN] S4 C1: the overlap row of the run compare spells the
        # term as word loads (`rx_w4(subject + cand ...`), its `memcmp` row
        # as before; either is the run term.
        in_ofs && /(!memcmp|rx_w[248])\(subject \+ cand/ { ofs_run = 1 }
        # [OPT-REVEND] L2.1 HOW THE START IS RECOVERED, from the text: a
        # reverse machine anywhere (its accessors are `rx_reverse_*`), else the
        # start write of the pinned body, else no recovery at all.
        # [FINDALL-NEXT] I1: the iterator retry `rx__retry` (the notempty
        # machine, anchored at search_from) writes the pinned start too, and
        # is no part of the search entry, so its body is read past.
        /^static .*ptrdiff_t rx__retry\(/               { in_retry = 1 }
        in_retry && /^}$/                               { in_retry = 0 }
        /rx_reverse_/                                   { rev = 1 }
        !in_retry && /capture_spans\[0\]\[0\] = \(ptrdiff_t\)search_from;/ { pinned = 1 }
        # [START-LANDING] the two rows that recover the start with no reverse
        # machine: the end minus the fixed width, or the record of the NEXT block.
        /size_t match_start_position = last_accept_position - [0-9]+;/ { emw = 1 }
        /capture_spans\[0\]\[0\] = \(ptrdiff_t\)landing_position;/ { landing = 1 }
        # ---- (ii) STAMPED: the `#define` lines, and nothing else -----------
        /^#define RX_ENGINE "/        { ne++; s_eng  = substr($3, 2, length($3) - 2) }
        /^#define RX_DFA_SCAN "/      { ns++; s_scan = substr($3, 2, length($3) - 2) }
        /^#define RX_DFA_PREFILTER "/ { np++; s_pf   = substr($3, 2, length($3) - 2) }
        /^#define RX_VM_PREFILTER "/  { s_vmpf = substr($3, 2, length($3) - 2) }   # [DD-13c] the OTHER side of the iff
        /^#define RX_DFA_START "/     { s_start = substr($3, 2, length($3) - 2) }  # [OPT-REVEND] L2.1
        # ---- (iii) MIRRORED: the rx_info struct literal, and nothing else ---
        # [DD-13c] A THIRD SOURCE, kept as separate from the other two as they
        # are from each other. These are emit_info_def initializer lines, not
        # #defines and not matcher text, so "macro == field" below is a claim
        # about the emitter rather than about arithmetic. NULL is carried
        # through as "-" so an absent field and a present-but-NULL one stay
        # distinguishable (nf* count the LINES).
        /^    \.scan = /      { nfscan++
                                f_scan = ($3 == "NULL,") ? "-" : substr($3, 2, length($3) - 3) }
        /^    \.prefilter = / { nfpf++
                                f_pf   = ($3 == "NULL,") ? "-" : substr($3, 2, length($3) - 3) }
        END {
            eng = vm ? "vm" : "dfa"
            scan = attempt ? "attempt" : (revend ? "rev-end" : (lmwalk ? "landmark-walk" : (unanch ? "unanchored" : (cover ? "cover" : (mtnothing ? "empty" : "-")))))
            if (pf_ofs && ofs_run) pf = ofs_bnd ? "run-pinned-bounded" : "run-pinned"
            else if (pf_ofs) pf = ofs_bnd ? "offset-set-bounded" : "offset-set"
            else if (pf_ho) pf = "handoff"
            else if (pf_fc && hat) pf = "first-class-bounded"
            else if (pf_mc && hat && bnd) pf = "first-memchr-bounded"
            else if (pf_bc) pf = bnd ? "byte-class-bounded" : "byte-class"
            else if (pf_mc) pf = bnd ? "memchr-bounded"     : "memchr"
            else if (pf_at) pf = "memchr"
            else            pf = "none"
            # [DD-13c] (r37 #6) A VM ARTIFACT NO LONGER DISCARDS THESE. It used
            # to read `if (vm) { scan = "-"; pf = "-" }`, which threw away the
            # HYBRID inlined scan facts and left the check unable to say
            # anything about the artifact kind that carries the mechanism. The
            # markers above are emit_dfa.c literals and fire on the inlined
            # copy exactly as they do on a DFA-only artifact (MEASURED: on
            # the non-hybrid VM artifact (a)\1, every one of them is 0).
            #
            # `dfascan` is the INDEPENDENT discriminator, and it is the emitted
            # DEFINITION of the scan function rather than any stamp or any
            # derived value: emit_vm.c calls pcrec_emit_dfa_engine under the
            # private name <prefix>_prefilter, so the presence of that line IS
            # "this artifact contains a DFA scan". A non-hybrid VM artifact has
            # no such body and reports "-" on both axes, which is what the iff
            # below is asserted against.
            dfascan = vm ? hybrid : 1
            if (!dfascan) { scan = "-"; pf = "-" }
            print eng, scan, pf, (s_eng == "" ? "-" : s_eng), (s_scan == "" ? "-" : s_scan), \
                  (s_pf == "" ? "-" : s_pf), ne + 0, ns + 0, np + 0, \
                  (s_vmpf == "" ? "-" : s_vmpf), \
                  (f_scan == "" ? "-" : f_scan), (f_pf == "" ? "-" : f_pf), \
                  nfscan + 0, nfpf + 0, \
                  (!dfascan ? "-" : rev ? "reverse-pass" : pinned ? "pinned" : emw ? "end-minus-width" : landing ? "landing" : "attempt-start"), \
                  (s_start == "" ? "-" : s_start)
        }'
}

# ---------------------------------------------------------------------------
# [DD-13c] THE RUNTIME MIRRORS: `rx_info.scan` / `.prefilter` vs the macros.
# ---------------------------------------------------------------------------
# Frank's D40-addendum ruling gave the two selection facts RUNTIME mirrors, for
# a consumer with no header to read the macros from (dlopen, an FFI binding, a
# linker walking several `<prefix>_info` symbols). The emitter derives macro and
# field from ONE pair of functions, so what is worth checking is not the value
# — the corpus sweep above already holds the MACRO to the emitted loop — but
# that the two SPELLINGS of it did not come apart:
#
#     .scan       == <PREFIX>_DFA_SCAN        when the macro is present
#     .scan       == NULL                     when it is absent
#     .prefilter  == <PREFIX>_DFA_PREFILTER   when the macro is present
#     .prefilter  == "none"                   when it is absent (the VM's own
#                                             vocabulary: a non-hybrid VM
#                                             artifact has no candidate-start
#                                             filter, and RX_VM_PREFILTER reads
#                                             "none" on exactly those)
#
# BOTH FIELDS ARE ON EVERY ARTIFACT, both engines, so the LINE COUNT is checked
# too (exactly one of each): a mirror that silently stopped being emitted on one
# engine would otherwise leave the comparison vacuous on that half.
#
# Echoes MIRRORCMP per comparison so the verdict quotes a COUNTED population
# rather than one derived from bucket sizes — the lesson validation 5 below
# taught this file about its own agreement denominators.
mirror_check() {
    _ms="$1"; _mp="$2"; _fs="$3"; _fp="$4"; _nfs="$5"; _nfp="$6"; _what="$7"
    if [ "$_nfs" -ne 1 ] || [ "$_nfp" -ne 1 ]; then
        echo MIRRORMISS; echo "BAD: rx_info is missing a mirror field (scan lines=$_nfs prefilter lines=$_nfp): $_what"
        return
    fi
    echo MIRRORCMP
    _ws="$_ms"; [ "$_ms" = "-" ] && _ws="-"
    _wp="$_mp"; [ "$_mp" = "-" ] && _wp="none"
    [ "$_fs" = "$_ws" ] || { echo MIRRORBAD; echo "BAD: rx_info.scan '$_fs' vs macro '$_ms' (expected '$_ws'): $_what"; }
    [ "$_fp" = "$_wp" ] || { echo MIRRORBAD; echo "BAD: rx_info.prefilter '$_fp' vs macro '$_mp' (expected '$_wp'): $_what"; }
}

# ---------------------------------------------------------------------------
# §1 THE NAMED WITNESSES — one pattern per documented value, expectation
#     spelled out here rather than harvested from the corpus.
# ---------------------------------------------------------------------------
# WHY BOTH THIS AND THE SWEEP. The sweep below asserts AGREEMENT (stamp ==
# loop) over the whole corpus, and agreement is a property two wrong answers
# can also have: an emitter that stamped "none" everywhere AND emitted no
# prefilter anywhere would sail through it. These rows pin the actual VALUES
# on patterns whose mechanism is known independently, so the sweep's agreement
# is a claim about a moving population and this is a claim about the mechanism.
# Each row: <expected-scan> <expected-prefilter> <pattern>
#
# `(?:...)\z` IS THE SPECIMEN CASE plan.md [DD-13] (b) names: the same
# `rx_can_begin_match` table as the plain form, but a loop bounded at n-1 that
# cannot early-exit, so it must NOT stamp the same value as its unbounded twin.
witness() {
    exp_scan="$1"; exp_pf="$2"; wpat="$3"; wflags="${4:-}"
    art="$WORKDIR/w.c"
    if ! pcrec_run "$PCREC" --features all $wflags -p rx -o - --pattern "$wpat" > "$art" 2>/dev/null; then
        bad "[witness] '$wpat' does not compile — the row cannot assert anything"; return
    fi
    set -- $(read_artifact < "$art")
    if [ "$1" != "dfa" ]; then
        bad "[witness] '$wpat' is a $1 artifact, not a DFA one — this row has stopped testing what it names"; return
    fi
    gs="$4"; ss="$5"; ps="$6"
    if [ "$gs" = "dfa" ] && [ "$ss" = "$exp_scan" ] && [ "$ps" = "$exp_pf" ]; then
        ok "[witness] '$wpat' stamps RX_ENGINE \"dfa\" / RX_DFA_SCAN \"$exp_scan\" / RX_DFA_PREFILTER \"$exp_pf\""
    else
        bad "[witness] '$wpat' stamps engine '$gs' scan '$ss' prefilter '$ps', expected 'dfa'/'$exp_scan'/'$exp_pf'"
    fi
}
# [OPT-K] RE-ANCHORED, and the reason is the finding rather than a rename: the
# four patterns these rows used to name (`abc`, `[af]bc|[gz]bc`, `abc$`,
# `(?:[af]bc|[gz]bc)\z`) all have a SECOND selective offset and now take the
# offset-set form, measured 1.7x-3.5x faster for it. A witness for the
# offset-0 forms must therefore be a pattern with NO second offset at all --
# one byte long -- which is what these four are. They are strictly better
# witnesses than the old ones: each names its value for a structural reason
# (a one-byte pattern cannot have an offset 1) instead of by happening to
# fall on the near side of a cost model.
# D172 S3: a one-byte pattern is a k = 1 `cover` (the kit's window site
# finds it) by default, so the offset-0 forms' witnesses compile under the
# cover row's deny, `--memfn=no-window-search`, which is the default build before
# S3 (registry.md §6¶8a); `a` itself is the cover witness.
witness cover      none               'a'
witness unanchored memchr             'a' --memfn=no-window-search
witness unanchored byte-class         '[af]' --memfn=no-window-search
# [OPT-REVEND] L2 the two `-bounded` rows read a WORD-CONTEXT accept: an
# end-pinned `a$`/`[af]$` now walks back from the end (`rev-end`, below) and
# carries no forward scan to bound.
witness unanchored memchr-bounded     'a\b' --memfn=no-window-search
witness unanchored byte-class-bounded '[af]\b' --memfn=no-window-search
witness rev-end    none               'a$'
witness rev-end    none               '[af]+\z'
witness unanchored none               '.*'
# [START-SET] stage 3, THE DFA HAT's two forms: a seeded machine whose start set
# is a proper subset of the escape set (\b's E is the 63 word bytes).
witness unanchored first-class-bounded  '\b(?:ab|cd)\b'
witness unanchored first-memchr-bounded '\B(?<!a)d' --memfn=no-window-search
# [REQ-HANDOFF-L1] the re-entered handoff: a byte landmark at K = 3.
witness unanchored handoff            '(?:\d{1,3}\.){3}\d{1,3}'
witness attempt    memchr             '(?m)^ERROR'
witness attempt    none               '^abc'
# [DD-13c] (r37 #5) THE EMPTY ENGINE, ON BOTH SIDES OF THE ENG_UNANCH/
# ENG_ATTEMPT FORK. `\B\b` cannot match (a position is a word boundary or it is
# not, never both) and `^\B\b` cannot either; the two take DIFFERENT emitters
# to the same one-`return 0` body, and until [DD-13c] the first stamped
# "unanchored" and the second "attempt" — a loop neither contains. The second
# row is the one that makes this a general mechanism rather than a fix for the
# four unanchored artifacts the corpus happens to hold: it is NOT in the corpus,
# so nothing but this row tests it.
witness empty      none               '\B\b'
witness empty      none               '^\B\b'
# K178: a never-match whose only accept sits behind a position view's step on
# a byte other than its guard's (the `b` after `a$`): the proof walks the
# views a run reaches, so both routes are empty (the scan over every state
# read `no` and stamped "unanchored"/"attempt").
witness empty      none               'a$b'
witness empty      none               '^a$b'
# [OPT-K] THE TWO OFFSET-SET FORMS, and a REQUIRED synthetic witness each: the
# corpus's own patterns are short and mostly reach the form through `\b`, so
# the unbounded arm has no natural population at all ([CHK-2] piece 3's rule —
# a value with zero corpus witnesses gets a synthetic one or it is untested).
# `\d{4}-\d{2}-\d{2}` is `iso-ts`'s prefix: no view, no word context, so the
# skip keeps its early-out. `\b[0-9a-f]{8}-[0-9a-f]{4}` is `uuid`'s: the `\b`
# puts a word context on the machine, so it takes the D11 clamp.
witness unanchored offset-set         '\d{4}-\d{2}-\d{2}' --memfn=no-window-search
witness unanchored offset-set-bounded '\b[0-9a-f]{8}-[0-9a-f]{4}' --memfn=no-window-search
# [OPT-LITSCAN] S1 THE TWO RUN-PINNED FORMS: router (class B, a scan at
# offset 0 with no model selection) and `foo\b` (the bounded twin under the
# trailing word context).
witness unanchored run-pinned         '/user|/users' --memfn=no-window-search
witness unanchored run-pinned-bounded 'foo\b' --memfn=no-window-search

# ---------------------------------------------------------------------------
# THE VM SIDE, AS AN IFF — [DD-13c], r37 finding #6.
# ---------------------------------------------------------------------------
# `RX_ENGINE` is present on a VM artifact too and says "vm" (§6.3's (a): a
# SELECTION fact is unconditional). What changed is the other half. The old
# rule here was "NONE of the DFA-family names may appear on a VM artifact",
# and it was wrong about the §6.1 HYBRID: that artifact INLINES this same
# emitter's forward+reverse scan as `static rx_prefilter`, tables, D11 bound,
# candidate-start filter and all, and stamping nothing about it left the
# artifact kind that carries the specimen's mechanism the one kind that could
# not say so.
#
# So the rule is now an IFF, asserted in BOTH directions on named witnesses
# and again over the whole corpus below:
#
#     a VM artifact carries RX_DFA_SCAN + RX_DFA_PREFILTER
#       <=>  it contains an inlined DFA scan  ( <=> RX_VM_PREFILTER "hybrid" )
#
# THE THREE SOURCES ARE KEPT APART, which is the point of writing it this way.
# The LEFT side is `#define` lines; the MIDDLE is the emitted DEFINITION of
# `rx_prefilter` (matcher text, `read_artifact`'s `hybrid` marker); the RIGHT
# is a different `#define`. The middle is what both sides are compared to, so
# neither stamp is ever checked against the other stamp alone — a stamp block
# that lied consistently would still be caught by the function body.
#
# Each row: <expect-hybrid: yes|no> <pattern>
vm_witness() {
    exp_hy="$1"; wpat="$2"
    vmart="$WORKDIR/vm.c"
    if ! pcrec_run "$PCREC" --features all -p rx -o - --pattern "$wpat" > "$vmart" 2>/dev/null; then
        bad "[vm] '$wpat' does not compile — this row has no subject"; return
    fi
    set -- $(read_artifact < "$vmart")
    d_eng="$1"; d_scan="$2"; s_eng="$4"; ns="$8"; np="$9"; shift 9; s_vmpf="$1"
    if [ "$d_eng" != "vm" ]; then
        bad "[vm] '$wpat' is a $d_eng artifact, not a VM one — this row has stopped testing what it names"; return
    fi
    if [ "$s_eng" != "vm" ]; then
        bad "[vm] '$wpat': a VM artifact does not stamp RX_ENGINE \"vm\""; return
    fi
    # the middle term, from the matcher text
    if [ "$d_scan" = "-" ]; then got_hy=no; else got_hy=yes; fi
    if [ "$got_hy" != "$exp_hy" ]; then
        bad "[vm] '$wpat': expected inlined-DFA-scan=$exp_hy, the emitted text says $got_hy — this row has stopped testing what it names"; return
    fi
    # the right term
    want_vmpf=none; [ "$exp_hy" = yes ] && want_vmpf=hybrid
    if [ "$s_vmpf" != "$want_vmpf" ]; then
        bad "[vm] '$wpat': RX_VM_PREFILTER '$s_vmpf', but the emitted text says inlined-DFA-scan=$got_hy (expected '$want_vmpf')"; return
    fi
    # the left term, both directions
    if [ "$exp_hy" = yes ]; then
        if [ "$ns" -eq 1 ] && [ "$np" -eq 1 ]; then
            ok "[vm] '$wpat' is a hybrid (inlined rx_prefilter, RX_VM_PREFILTER \"hybrid\") and stamps RX_DFA_SCAN + RX_DFA_PREFILTER for it"
        else
            bad "[vm] '$wpat' is a hybrid and carries an inlined DFA scan, but stamps scan=$ns prefilter=$np RX_DFA_* line(s) — the artifact kind that ships the mechanism cannot say so (r37 #6)"
        fi
    else
        if [ "$ns" -eq 0 ] && [ "$np" -eq 0 ]; then
            ok "[vm] '$wpat' is a non-hybrid VM artifact and carries NO RX_DFA_* macro"
        else
            bad "[vm] '$wpat' carries a RX_DFA_* macro with no DFA scan in the artifact to describe (scan=$ns prefilter=$np)"
        fi
    fi
}
vm_witness no  '(a)\1'
vm_witness yes 'a(b|c)+d'
vm_witness yes '^(a)b'

# ---------------------------------------------------------------------------
# §2 THE CORPUS SWEEP: every artifact's stamps agree with its own loop.
# ---------------------------------------------------------------------------
# The population is every `pattern` line in every .rxt under tests/, so it
# grows with the corpus rather than with this script.
#
# [K35] `LC_ALL=C` ON THE `sort -u`: under the ambient collation punctuation is
# IGNORABLE, so `a{0,0}b` and `(a){0,0}b` compare EQUAL and `-u` drops the
# structured one. Measured on this tree: 1,784 ambient vs 2,772 under LC_ALL=C
# (2,758 was written before the count was taken -- r37 #1; the check prints
# the live number every run, which is the only figure to trust).
grep -rhE '^pattern ' "$ROOT_DIR/tests" 2>/dev/null | sed 's/^pattern //' \
    | LC_ALL=C sort -u > "$WORKDIR/pats"
npat="$(wc -l < "$WORKDIR/pats")"
# THE FLOOR, ~95% of the 2,772 this tree measures (2026-08-25). If this goes
# red, read it as "the population moved" and find out why before re-pinning.
if [ "$npat" -lt 2620 ]; then
    bad "dfa-stamps: corpus extraction found only $npat patterns, below the 2620 floor (~95% of the 2758 this tree measures). Either the corpus shrank (re-pin, deliberately) or the extraction is dropping patterns again (K35)"
    echo; echo "checks passed: $pass"; echo "checks failed: $fail"; exit 1
fi

# THE EMPTY-ENGINE BUCKET IS NAMED AND COUNTED, NEVER FILTERED. A pattern the
# analysis proves can match nothing (`\B\b`, `\d\b\w`) emits a search function
# whose entire body is `(void)...; return 0;` — no table, no loop, no skip.
# There is therefore NO EMITTED SCAN SHAPE for `RX_DFA_SCAN` to be checked
# against, and asserting agreement on those four artifacts would be asserting
# against a `-`. What IS checkable on them, and is asserted below, is the
# prefilter: an artifact with no loop cannot carry a prefilter, so its stamp
# must read "none" — and that is a real red, because the stamp comes from
# `job->engine`+`unanch_start` while the emptiness comes from the emitted text.
# The bucket's own size is asserted NON-ZERO, so a marker that stopped matching
# announces itself instead of silently exempting the whole population.
#
# SHARDED, because the whole population is ~2,800 compiles and this script runs
# inside `make test-codegen` — the inner-loop group `make smoke` includes.
# MEASURED on this box: 3m50s with a `derive` plus four `sed`/`grep` per
# artifact, 2m03s after collapsing those into one `awk`, ~35s at PROCS=4.
# The shards are LINE CHUNKS of one pattern file (`shard_split N`), not an
# `xargs` over pattern text: a pattern is arbitrary bytes and every quoting
# scheme for passing it as an argument is a bug waiting to be found by the
# corpus. Each worker writes VERDICT TOKENS to its own file and the parent
# tallies them, so no counter is shared across processes.
NSHARD="${PROCS:-$PROCS_DEFAULT}"
[ "$NSHARD" -ge 1 ] 2>/dev/null || NSHARD=1
mkdir -p "$WORKDIR/sh"
# tests/lib/shard_split.sh, not GNU `split -n` (BSD split has no -n; the old
# `|| cp pats sh/p00; NSHARD=1` fallback made darwin silently serial).
. "$ROOT_DIR/tests/lib/shard_split.sh"
shard_split "$NSHARD" "$WORKDIR/pats" "$WORKDIR/sh/p" || exit 1
NSHARD="$SHARD_COUNT"

cat > "$WORKDIR/worker.sh" <<'WORKER'
#!/usr/bin/env bash
# One shard. Reads patterns on stdin, writes verdict tokens to stdout.
# `pcrec_run` (D45's bounded compiler, [K37]) is sourced HERE rather than
# inherited, so the worker cannot silently run an unbounded compiler if an
# export ever stops arriving; `read_artifact` IS inherited (`export -f`),
# because a second copy of the derivation is the one thing this file's own
# check-design note forbids.
set -u
. "$ROOT_DIR/tests/lib/gen_timeout.sh" >/dev/null 2>&1
command -v pcrec_run >/dev/null || { echo "BAD: worker could not load pcrec_run"; exit 1; }
command -v read_artifact >/dev/null || { echo "BAD: worker did not inherit read_artifact"; exit 1; }
command -v mirror_check >/dev/null || { echo "BAD: worker did not inherit mirror_check"; exit 1; }
art="$WORKDIR/a.$$.c"
trap 'rm -f "$art"' EXIT
while IFS= read -r pat; do
    if ! pcrec_run "$PCREC" --features all -p rx -o - --pattern "$pat" > "$art" 2>/dev/null; then
        echo REFUSED; continue
    fi
    set -- $(read_artifact < "$art")
    d_eng="$1"; d_scan="$2"; d_pf="$3"
    s_eng="$4"; s_scan="$5"; s_pf="$6"; ne="$7"; ns="$8"; np="$9"; shift 9
    s_vmpf="$1"; f_scan="$2"; f_pf="$3"; nfscan="$4"; nfpf="$5"; d_start="$6"; s_start="$7"
    # [COMPOUND] (match_api.md §6.3.12) A COMPOUND ARTIFACT's machine-level
    # stamps read "compound": its text is the parts' bodies and a controller,
    # so no single scan, prefilter or start recovery exists for them to name
    # and the text comparisons below do not apply. Asserted, counted, and the
    # mirror still runs (rx_info reads the same "compound").
    s_comp=$(sed -n 's/^#define RX_COMPOUND "\(.*\)"$/\1/p' "$art")
    if [ -n "$s_comp" ] && [ "$s_comp" != "none" ]; then
        echo COMPOUND
        mirror_check "$s_scan" "$s_pf" "$f_scan" "$f_pf" "$nfscan" "$nfpf" "$pat"
        [ "$s_eng $s_scan $s_pf $s_start" = "dfa compound compound compound" ] \
            || { echo COMPBAD; echo "BAD: COMPOUND '$s_comp' stamps engine/scan/prefilter/start '$s_eng $s_scan $s_pf $s_start', not 'dfa compound compound compound': $pat"; }
        continue
    fi
    # [OPT-REVEND] L2.1 THE GENERATED STAMP RULE's witness on RECOVER: a
    # DFA-scan artifact's `_DFA_START` names the start recovery its text
    # carries -- "attempt-start" where no reverse machine, no pinned start
    # write and neither [START-LANDING] start (the end-minus-width subtraction,
    # the landing record's start write) exists (an attempt loop, the empty
    # engine) -- never a selection the path does not ask. Both engines; "-"
    # on a plain VM artifact.
    echo STARTCMP
    [ "$s_start" = "$d_start" ] || { echo STARTBAD; echo "BAD: START: stamp '$s_start' vs text '$d_start': $pat"; }
    # (K225, S744) RX_DFA_TABLE against the tables in the text: the one reader is
    # table_stamp_check.py, which is given this artifact's stamp and table
    # declaration lines and runs once after the sweep.
    if [ "$d_scan" != "-" ]; then
        printf '@@ %s\n' "$pat" >> "$WORKDIR/decls.$$"
        grep -E '_DFA_TABLE |^typedef (int|unsigned) .*_state;$|_next_state\[|_(f|r)_nxt\[' "$art" >> "$WORKDIR/decls.$$"
    fi
    # [DD-13c] THE RUNTIME MIRRORS, on EVERY artifact of BOTH engines and
    # BEFORE the engine fork below, because the claim is not engine-specific:
    # whatever the macros say (including saying nothing), the struct must agree.
    mirror_check "$s_scan" "$s_pf" "$f_scan" "$f_pf" "$nfscan" "$nfpf" "$pat"
    if [ "$d_eng" = "vm" ]; then
        echo VM
        [ "$s_eng" = "vm" ] || { echo MISS; echo "BAD: NO RX_ENGINE \"vm\": $pat"; }
        # [DD-13c] (r37 #6) THE IFF, OVER THE WHOLE CORPUS AND IN BOTH
        # DIRECTIONS. `d_scan` is "-" exactly when the artifact carries no
        # inlined `rx_prefilter` body (read_artifact's `hybrid` marker), so the
        # middle term of the iff is matcher TEXT and neither `#define` is ever
        # checked against the other alone.
        if [ "$d_scan" = "-" ]; then
            echo VMPLAIN
            [ "$s_vmpf" = "none" ] || { echo VMPFBAD; echo "BAD: RX_VM_PREFILTER '$s_vmpf' but no inlined DFA scan in the artifact: $pat"; }
            [ "$ns" -eq 0 ] && [ "$np" -eq 0 ] \
                || { echo VM_LEAK; echo "BAD: RX_DFA_* MACRO ON A VM ARTIFACT WITH NO DFA SCAN IN IT: $pat"; }
            continue
        fi
        echo VMHYBRID
        # the hybrid whose INLINED scan is itself the empty engine (`(a)\b\B`):
        # a real, small bucket, counted so it is never an uncounted population.
        [ "$d_scan" = "empty" ] && echo VMHYEMPTY
        [ "$s_vmpf" = "hybrid" ] || { echo VMPFBAD; echo "BAD: RX_VM_PREFILTER '$s_vmpf' on an artifact that inlines a DFA scan: $pat"; }
        if [ "$ns" -ne 1 ] || [ "$np" -ne 1 ]; then
            if [ "$ns" -eq 0 ] || [ "$np" -eq 0 ]; then
                echo VM_SILENT; echo "BAD: HYBRID CARRIES AN INLINED DFA SCAN AND STAMPS NOTHING ABOUT IT (scan=$ns prefilter=$np): $pat"
            else
                echo DUP; echo "BAD: DUPLICATED STAMP ON A HYBRID (scan=$ns prefilter=$np): $pat"
            fi
            continue
        fi
        # ... and the values agree with the inlined loop, on the same axes and
        # from the same markers the DFA-only artifacts are held to below.
        echo "HYPFVAL $s_pf"
        echo "HYSCANVAL $s_scan"
        case " $SCAN_VALUES " in *" $s_scan "*) ;; *) echo VALUE; echo "BAD: UNDOCUMENTED RX_DFA_SCAN '$s_scan' (hybrid): $pat" ;; esac
        case " $PF_VALUES "   in *" $s_pf "*)   ;; *) echo VALUE; echo "BAD: UNDOCUMENTED RX_DFA_PREFILTER '$s_pf' (hybrid): $pat" ;; esac
        echo SCANCMP; echo PFCMP
        [ "$s_scan" = "$d_scan" ] || { echo SCANBAD; echo "BAD: SCAN (hybrid): stamp '$s_scan' vs inlined loop '$d_scan': $pat"; }
        [ "$s_pf"   = "$d_pf"   ] || { echo PFBAD;   echo "BAD: PREFILTER (hybrid): stamp '$s_pf' vs inlined loop '$d_pf': $pat"; }
        continue
    fi
    echo DFA
    if [ "$ne" -ne 1 ] || [ "$ns" -ne 1 ] || [ "$np" -ne 1 ]; then
        # ONE LINE EACH, ASSERTED IN BOTH DIRECTIONS: a missing stamp and a
        # doubled one are different bugs and both are failures here.
        if [ "$ne" -eq 0 ] || [ "$ns" -eq 0 ] || [ "$np" -eq 0 ]; then
            echo MISS; echo "BAD: MISSING STAMP (engine=$ne scan=$ns prefilter=$np): $pat"
        else
            echo DUP;  echo "BAD: DUPLICATED STAMP (engine=$ne scan=$ns prefilter=$np): $pat"
        fi
        continue
    fi
    echo "PFVAL $s_pf"
    echo "SCANVAL $s_scan"
    case " $SCAN_VALUES " in *" $s_scan "*) ;; *) echo VALUE; echo "BAD: UNDOCUMENTED RX_DFA_SCAN '$s_scan': $pat" ;; esac
    case " $PF_VALUES "   in *" $s_pf "*)   ;; *) echo VALUE; echo "BAD: UNDOCUMENTED RX_DFA_PREFILTER '$s_pf': $pat" ;; esac
    [ "$s_eng" = "dfa" ] || { echo MISS; echo "BAD: RX_ENGINE '$s_eng' on a DFA artifact: $pat"; }
    if [ "$d_scan" = "empty" ]; then
        echo EMPTY; echo "EMPTYPAT $pat"
        [ "$s_pf" = "none" ] || { echo EMPTYPF; echo "BAD: PREFILTER '$s_pf' on an artifact with NO LOOP: $pat"; }
        # [DD-13c] (r37 #5) NO LONGER EXEMPT ON THE SCAN AXIS. There IS a value
        # for this body now -- `"empty"` -- so the comparison below applies to
        # it like any other, and the `continue` is only here because the
        # prefilter half was already asserted one line up.
        echo SCANCMP
        [ "$s_scan" = "empty" ] || { echo SCANBAD; echo "BAD: SCAN: stamp '$s_scan' on a body that is one \`return 0\` (expected 'empty'): $pat"; }
        continue
    fi
    echo SCANCMP; echo PFCMP
    [ "$s_scan" = "$d_scan" ] || { echo SCANBAD; echo "BAD: SCAN: stamp '$s_scan' vs loop '$d_scan': $pat"; }
    [ "$s_pf"   = "$d_pf"   ] || { echo PFBAD;   echo "BAD: PREFILTER: stamp '$s_pf' vs loop '$d_pf': $pat"; }
done
WORKER

export WORKDIR PCREC SCAN_VALUES PF_VALUES ROOT_DIR
export -f read_artifact mirror_check
for f in "$WORKDIR"/sh/p*; do
    bash "$WORKDIR/worker.sh" < "$f" > "$f.out" &
done
wait
cat "$WORKDIR"/sh/p*.out > "$WORKDIR/verdicts"
grep '^BAD: ' "$WORKDIR/verdicts" | sed 's/^BAD: //' > "$WORKDIR/bad"

tok() { grep -cx "$1" "$WORKDIR/verdicts" || true; }
ndfa=$(tok DFA);      nvm=$(tok VM);        nrefused=$(tok REFUSED)
nmiss=$(tok MISS);    ndup=$(tok DUP);      nleak=$(tok VM_LEAK)
nvalue=$(tok VALUE);  nempty=$(tok EMPTY);  nemptypf=$(tok EMPTYPF)
nscan=$(tok SCANBAD); npf=$(tok PFBAD)
# [DD-13c] the iff's two populations and its two failure directions.
nvmhy=$(tok VMHYBRID); nvmpl=$(tok VMPLAIN)
nvmsilent=$(tok VM_SILENT); nvmpfbad=$(tok VMPFBAD); nvmhyempty=$(tok VMHYEMPTY)
# [DD-13c] THE AGREEMENT DENOMINATORS ARE COUNTED AT THE COMPARISON SITES, not
# derived by arithmetic from the bucket sizes. MEASURED REASON, from this
# change's own validation V1 (the hybrid stamps removed): with the denominator
# written as `ndfa + nvmhy` the [agreement] line still read "all 2258
# artifacts" while 1,263 of them had been routed past the comparison by the
# missing-stamp `continue` — a true statement about a population nobody
# compared, which is docs/dev/learnings.md §3's failure exactly. A counted
# denominator collapses instead, and the assertion below makes the collapse a
# RED rather than a number a reader has to notice.
nscancmp=$(tok SCANCMP); npfcmp=$(tok PFCMP)
nstartcmp=$(tok STARTCMP); nstartbad=$(tok STARTBAD)
nmirror=$(tok MIRRORCMP); nmirrorbad=$(tok MIRRORBAD); nmirrormiss=$(tok MIRRORMISS)
ncomp=$(tok COMPOUND); ncompbad=$(tok COMPBAD)
# [DD-13c] THE TWO ARTIFACT KINDS ARE TALLIED SEPARATELY AND THEN TOGETHER.
# The DFA-only distribution is the one [DD-13] recorded and the one
# docs/spec/tuning.md §3 quotes, so folding the 1,200-odd hybrids into it would
# silently redefine a published figure; the combined line is the honest total
# for "every artifact that contains a DFA scan". Printing both is also the only
# way a reader can see that the DFA half did not move when the hybrids joined.
sed -n 's/^PFVAL //p'     "$WORKDIR/verdicts" > "$WORKDIR/seen_pf"
sed -n 's/^SCANVAL //p'   "$WORKDIR/verdicts" > "$WORKDIR/seen_scan"
sed -n 's/^HYPFVAL //p'   "$WORKDIR/verdicts" > "$WORKDIR/seen_hypf"
sed -n 's/^HYSCANVAL //p' "$WORKDIR/verdicts" > "$WORKDIR/seen_hyscan"
dist() { LC_ALL=C sort "$1" | LC_ALL=C uniq -c | LC_ALL=C sort -rn | awk '{printf "%s=%s ", $2, $1}'; }

echo
echo "== [DD-13] DFA selection stamps =="
echo "population: $npat distinct corpus patterns extracted (floor 2620; LC_ALL=C, K35)"
# r37 A9: floor the ARTIFACT population too, and ceiling the refusals — a
# feature gate or a compiler bound that quietly moved hundreds of patterns
# into REFUSED would leave every agreement check green with nothing to
# agree on. Measured 2026-08-25: 995 DFA / 1,488 VM / 289 refused.
[ "$ndfa" -ge 900 ] || bad "[population] only $ndfa DFA artifacts (floor 900; 995 measured 2026-08-25) — the population moved, find out why before re-pinning"
# CEILING RE-PINNED 2026-09-05 (the first full battery after the utf8 corpus
# merged): 289 -> 468 measured, and the growth is EXPLAINED before re-pinned —
# this sweep compiles bare pattern LINES under the DEFAULT (byte) encoding,
# and tests/utf8/'s patterns carrying \x{>FF} or raw multi-byte literals are
# range-REFUSED there by design ([M5.0] stage 2: \x{} is base grammar
# range-checked per encoding). Those patterns' stamp coverage lives in their
# own encoding-aware suites; here they are honest refusals, not eaten
# population. Ceiling 550 keeps the guard's headroom shape (~1.18x, as 400
# was to 289).
# CEILING RE-PINNED 2026-12-02 ([VLOOKBEHIND] stage 2, lane vlbbuild, manager
# ruling R-3): 631 measured. Against base 8ff7e28c9 (526 refused over its own
# population) the 107 extra refusals are ALL new corpus cells refused by design
# (the vlbd27 stage-2 refusal cells and the five K167 chain cells), 0 patterns
# that base accepted are now refused, and 2 base refusals now compile (the
# stage-2 acceptances `(a)(?<=\1)x`, `(a|bc)(?<=\1)x`). Cause classes: unbounded
# 43, contains-it 20, duplicated name 11, branch-reset unbuilt 7, the 255 cap /
# 65535 ceiling 13, variable or consuming callout 5, emitted-code size cap (K167)
# 5, missing group 3. Ceiling 655 (manager ruling R-4): the measured 631 plus
# the slack the old pin had over base's own count (550 - 526 = 24). There is
# no formula; a wider ceiling would hide that many future regressions.
# RE-PINNED AGAIN 2026-12-03 (lane vlbland, landing check): 618 measured by
# vlbfix4's make test (its box job 304-...test; the lane's later fixes only
# removed refusals), ceiling 642 = 618 + the same 24.
[ "$nrefused" -le 642 ] || bad "[population] $nrefused patterns REFUSED (ceiling 642; 618 measured 2026-12-03, 631 2026-12-02, 468 2026-09-05, 289 2026-08-25) — a feature gate or a compiler bound is eating the population"
echo "artifacts : $ndfa DFA ($nempty of them the empty engine: body is one \`return 0\`), $nvm VM ($nvmhy of them hybrids that inline a DFA scan, $nvmhyempty of THOSE inlining an empty one; $nvmpl plain), $nrefused refused"
echo "DFA artifacts     prefilter: $(dist "$WORKDIR/seen_pf")"
echo "DFA artifacts     scan     : $(dist "$WORKDIR/seen_scan")"
echo "VM hybrids        prefilter: $(dist "$WORKDIR/seen_hypf")"
echo "VM hybrids        scan     : $(dist "$WORKDIR/seen_hyscan")"
echo "every DFA scan    prefilter: $(cat "$WORKDIR/seen_pf" "$WORKDIR/seen_hypf" | dist /dev/stdin)"
echo "every DFA scan    scan     : $(cat "$WORKDIR/seen_scan" "$WORKDIR/seen_hyscan" | dist /dev/stdin)"

if [ "$ndfa" -eq 0 ] || [ "$nvm" -eq 0 ]; then
    bad "dfa-stamps: the sweep saw $ndfa DFA and $nvm VM artifacts — a bucket with no members asserts nothing"
fi
[ "$nmiss" -eq 0 ] && ok "[stamps] all $ndfa DFA artifacts carry exactly one RX_ENGINE \"dfa\", and all $nvm VM artifacts one RX_ENGINE \"vm\"" \
                   || bad "[stamps] $nmiss artifact(s) are missing a selection stamp"
[ "$ndup"  -eq 0 ] && ok "[stamps] no artifact carries a duplicated RX_DFA_SCAN/RX_DFA_PREFILTER line" \
                   || bad "[stamps] $ndup artifact(s) carry a duplicated stamp line"
# [DD-13c] (r37 #6) THE IFF, both directions, both populations printed. Two
# separate verdicts and not one, because they are two different bugs: a stamp
# on an artifact with nothing to describe, and an artifact that carries the
# whole mechanism and says nothing.
[ "$nleak" -eq 0 ] && ok "[iff] none of the $nvmpl VM artifacts WITHOUT an inlined DFA scan carries a RX_DFA_* macro" \
                   || bad "[iff] $nleak VM artifact(s) carry a RX_DFA_* macro with no DFA scan in the artifact to describe"
[ "$nvmsilent" -eq 0 ] && ok "[iff] all $nvmhy VM HYBRID artifacts stamp RX_DFA_SCAN + RX_DFA_PREFILTER for the scan they inline (r37 #6)" \
                       || bad "[iff] $nvmsilent VM hybrid artifact(s) inline a DFA scan and stamp nothing about it"
[ "$nvmpfbad" -eq 0 ] && ok "[iff] RX_VM_PREFILTER \"hybrid\" agrees with the presence of an inlined rx_prefilter body on all $nvm VM artifacts" \
                      || bad "[iff] $nvmpfbad VM artifact(s) stamp an RX_VM_PREFILTER their emitted text contradicts"
if [ "$nvmhy" -eq 0 ] || [ "$nvmpl" -eq 0 ]; then
    bad "[iff] the sweep saw $nvmhy hybrid and $nvmpl plain VM artifacts — an iff with an empty side asserts only one implication"
else
    ok "[iff] both sides of the iff are populated ($nvmhy hybrid, $nvmpl plain)"
fi
# [DD-13c] THE COMPARED POPULATION IS EVERY ARTIFACT THAT CONTAINS A DFA SCAN —
# the DFA artifacts (empty engine included, which since r37 #5 has a value of
# its own rather than an exemption) AND the VM hybrids, which are held to the
# SAME two comparisons against the SAME markers.
[ "$nscan" -eq 0 ] && ok "[agreement] RX_DFA_SCAN matches the emitted scan shape on all $nscancmp artifacts it was compared on" \
                   || bad "[agreement] $nscan artifact(s) stamp a scan shape their emitted body does not have"
[ "$npf"   -eq 0 ] && ok "[agreement] RX_DFA_PREFILTER matches the emitted prefilter on all $npfcmp artifacts it was compared on" \
                   || bad "[agreement] $npf artifact(s) stamp a prefilter their emitted loop does not have"
if "$TIMEOUT_BIN" 600 python3 -I "$SCRIPT_DIR/table_stamp_check.py" --decls "$((ndfa + nvmhy))" "$WORKDIR"/decls.* > "$WORKDIR/table_decls" 2>&1; then
    ok "[agreement] $(tail -1 "$WORKDIR/table_decls")"
else
    head -20 "$WORKDIR/table_decls" >&2
    bad "[agreement] $(tail -1 "$WORKDIR/table_decls")"
fi
# ...and the COMPARED population is the one that should have been compared.
# Anything that routes an artifact past a comparison (a missing stamp, a
# duplicated one, an undocumented value) shows up here as a shortfall rather
# than as a green claim about a population nobody looked at.
if [ "$nscancmp" -eq $((ndfa + nvmhy)) ]; then
    ok "[agreement] the SCAN comparison ran on every artifact that contains a DFA scan: $nscancmp = $ndfa DFA (incl. $nempty empty-engine) + $nvmhy hybrid"
else
    bad "[agreement] the SCAN comparison ran on $nscancmp artifacts but $((ndfa + nvmhy)) contain a DFA scan ($ndfa DFA + $nvmhy hybrid) — $(( ndfa + nvmhy - nscancmp )) were routed past it, so the agreement verdict above is a claim about a population that was not compared"
fi
if [ "$npfcmp" -eq $((ndfa - nempty + nvmhy)) ]; then
    ok "[agreement] the PREFILTER comparison ran on every artifact with a loop: $npfcmp = $((ndfa - nempty)) DFA with a loop + $nvmhy hybrid (the $nempty empty-engine DFA artifacts are asserted \"none\" instead, below)"
else
    bad "[agreement] the PREFILTER comparison ran on $npfcmp artifacts but $((ndfa - nempty + nvmhy)) were due — $(( ndfa - nempty + nvmhy - npfcmp )) were routed past it"
fi
[ "$nemptypf" -eq 0 ] && ok "[agreement] all $nempty empty-engine artifacts (a proven-no-match pattern: body is one \`return 0\`) stamp RX_DFA_PREFILTER \"none\"" \
                      || bad "[agreement] $nemptypf empty-engine artifact(s) stamp a prefilter, on a search function with no loop in it"
# r37 #2 (critDD13b): a floor of one answers "did the bucket vanish", never
# "does it hold exactly the right ones" -- a marker that started matching
# artifacts WITH a loop would route them past the scan comparison while the
# floor stayed green. So the bucket is an EXACT, NAMED set: the four
# provably-empty patterns the corpus carries today. A fifth member is a
# finding (name it here after reading why), a missing one is a regression.
# [M5.0 stage 3] TWELVE NEW MEMBERS, NAMED, and they are a DIFFERENT KIND of
# empty from the four above. Those four are empty because two assertions
# CONTRADICT (`\B\b` can never both hold). These twelve are empty because a
# PROPERTY SET INTERSECTED WITH THE `byte` ENCODING'S UNIVERSE IS EMPTY:
# `pcrec_ast_class_from_iv` clamps a property to [0, max_cp] (PCRE2's own
# 8-bit non-UTF behaviour), and every member of these twelve lies above 0xFF.
# Titlecase letters start at U+01C5; the surrogates and the private-use area
# are wholly above it; Latin-1 is fully ASSIGNED, so `Cn` has nothing there;
# and no Latin-1 code point is a combining mark, a letter modifier, a
# letter-number, or a line/paragraph separator.
#
# **ORACLE-VERIFIED, not reasoned**: `tests/uprops/`'s membership differential
# compares exactly these twelve against libpcre2 over all 256 bytes and
# reports ZERO disagreements, so an empty artifact is the RIGHT artifact here.
#
# They land in this bucket rather than being routed past the scan comparison
# by accident: the assertion directly above this one confirms all of them stamp
# `RX_DFA_PREFILTER "none"`, i.e. all of them really are loop-free.
#
# [M5.0 stage 5] TEN MORE, same KIND as stage 3's twelve — a set clamped to the
# `byte` universe and left empty — and they are worth naming individually
# because the SPLIT among them is the stage's own finding restated by a check
# that knows nothing about scripts.
#
#   `\p{sc=Greek}`, `\p{sc=Grek}`, `\p{Script:Greek}`  the STRICT Script set,
#       which starts at U+0370 and so is empty in Latin-1.
#   `\p{Greek}` is NOT HERE, and that is the point: the bare spelling is
#       `Script | Script_Extensions`, and U+00B7 MIDDLE DOT carries Greek in
#       its scx list, so the bare set has a Latin-1 member and the `sc=` set
#       does not. Same script, same encoding, two buckets.
#   `\p{Thaana}`, `\p{sc=Thaana}`   a script wholly above 0xFF under BOTH
#       spellings — the control that the split above is about the U+00B7 cell
#       and not about `sc=` being empty in general.
#   `\p{Qaai}`   the deprecated alias for Inherited, whose lowest member is
#       U+0300.
#   `\p{Unknown}`, `\p{Zzzz}`, `\p{sc=Unknown}`, `\p{scx=Unknown}`   the
#       DERIVED complement of every script Scripts.txt lists. Every Latin-1
#       code point has a script, so under `byte` this is empty in all three
#       namespaces — while under `utf8` it is the one script property that
#       exceeds the emitted-bytes cap (K53, tests/known_fail/).
#
# [UCP] U2 ADDED TWENTY-FOUR, all one-character lookarounds T3 turned into
# context nodes, whose languages are EMPTY and which the DFA now proves so:
# `(?=a)b` (the next character is both `a` and `b`), `z(?<=a)` (the previous
# character is both `z` and `a`), their non-atomic and alpha spellings, and the
# lookaround SPELLING of `a\bb` — `a(?:(?<=\w)(?!\w)|(?<!\w)(?=\w))b`, the
# empty `a\bb` two rows up by another name. Before U2 each was a VM artifact
# (lookaround sub-match) that never matched; every one is answer-checked empty
# by its own corpus file (tests/lookaround/). Named, not counted.
#
# The last four reach this sweep from `tests/known_fail/`, which this check
# harvests along with the rest of the corpus and compiles at the DEFAULT
# encoding — where they compile perfectly well. Their K53 refusal is a
# `-e utf8` fact and does not follow them here.
#
# [cgtri] 2026-10-07 ADDED SEVENTEEN from tests/possessify/composition_d27.rxt
# (D27-blinded, merged 5f91ab71 without a test-codegen run). Each is a
# contradiction the DFA proves empty, and each block in that file is all
# `n`/`ns` cells recorded from libpcre2 10.46 (11 cells each, 0 `m`):
#   a `\b`/`\B` between two bytes of known word-ness that refutes it --
#       `(?:a{1,2}\b){2}` `-+\Bb` `-{1,3}?\Ba` `[a-c]+\bB` `\s{2}\B\w`
#       `\b(?:\w+\b)+\B`;
#   a one-character lookaround whose class is disjoint from (or the
#       complement of) the adjacent consumed byte -- `.{0,2}?(?!a)a`
#       `[a-]{1,3}(?=\w)-` `[a-c]{0,}?(?=a)\W` `[ab]?(?!\w)\w`
#       `\W+(?<!\W)` `\W+(?<=\w)` `\d+(?<=\W)\b` `\s+(?<=a)b`
#       `\w+(?<=\W)` `\w{1,3}(?=a)\W` `a{1,3}?(?=\w)\W`.
# Every one is U2's context-node shape or the `a\bb` shape above, behind a
# quantifier -- new SPELLINGS of known members, not a new mechanism.
# [REQ-EMPTYCAT] (lane sae1, spanarms.rxt): `abcd(?:\b)+efgh` is a witness for the run walk and a
# proven-no-match pattern (no \b stands between `d` and `e`), so the bucket gains it: 104 -> 105
# (the corpus member is E1's; the run change does not decide it).
# [UPROP-MORE] (lane upropb): the last 37 entries are patterns from tests/utf8/uprop_more.rxt
# and uprop_blk_age.rxt whose property set is EMPTY in the byte universe (Latin-1), so the
# byte compile is a proven-no-match artifact. Bucket 104 -> 141, re-measured from this check output.
# [PFFIX] (lane pffix, 2026-11-11, abi 100): the last 18 entries are machines in which NO state
# accepts (`dfa_accepts_nowhere`): a start assertion (`\A`, `\G`, non-multiline `^`) after a
# consumed byte, a multiline `^` after a non-newline, or a `\b`/`\B` the adjacent bytes refute.
# They had a live start state, so the old tests (`d->n == 0`, a dead start) missed them and they
# emitted a loop that could never report; `ab\Gcd`'s, inlined as a hybrid's prefilter under
# -fprefilter, failed -Werror (pflost_report.md). Each is a never-match pattern; bucket +18.
# [UPROP-D27] (lane upropfix, cloud run 43112766175): 130 entries are patterns of the adopted D27
# corpus (tests/uprops/d27) whose property set is EMPTY in the byte universe -- each checked: Age=1.1 holds all
# 256 bytes in DerivedAge.txt (so every other Age value, Age=Unassigned and [^\p{Age=1.1}] are empty), only
# Basic Latin/Latin-1 Supplement have a Block member < 256, and the non-Age/Block ones were matched against
# libpcre2 10.46 non-UTF over all 256 bytes (zero hits). Bucket re-measured: 235 on upropd27 alone; 254 merged with the 18 PFFIX entries above (the +1 vs 253: ^\p{Emoji_Presentation}{2}$, a d27 pattern the pffix empty-engine test now also proves never-match, byte-mode set empty).
# [NEVER-MATCH] (lane nevermatch, 2026-11-12, abi 102): the last 16 entries were VM hybrids whose
# prefilter machines admit no match (the empty LOCATE row's own test, `pcrec_dfa_pair_matches_nothing`);
# under --engine=auto they are now the DFA engine's empty artifact rather than a VM program behind a
# prefilter that returned 0. Each is a never-match pattern (all ran green in their .rxt files); bucket
# 254 + 16 = 270, the census's count of `RX_DFA_SCAN "empty"` artifacts before and after (270 both).
# [LOOK-L1] (lane l1ttri, 2026-11-19): the last 10 entries are zero-width-assertion patterns the
# lookaround L1 feature (lane/l1feat + review r55) now PROVES never-match (a lookahead/lookbehind whose
# set is disjoint from the consuming step's, or from the preceding step's, or a byte-universe-empty
# set); each is a never-match pattern under the byte encoding this census compiles at (two of them
# match under UTF, e.g. `(?i)(?=k)(?-i)[^kK]z` on U+212A + `z` and `x[^\x00-\xff]y`, and the last
# has no zero-width assertion), so the empty artifact is correct here. Bucket +10.
# [NEW-CORPUS d27_l3] (lane l3tri3, 2026-11-21): the last 11 entries are the DEAD-group patterns of the new
# corpus file tests/lookaround/d27_l3/l3d27_witnesses.rxt (L3 blinded witnesses; no other file holds them), each
# never-match: a lookbehind chain whose byte sets are disjoint, or one no byte satisfies, or one that
# contradicts the consumed byte. libpcre2 10.46 (non-UTF, no flags -- the census compiles without the block's
# flags) matched none of them on 22 probe subjects; (?<=a)(?<=A)c and (?<=a)(?<=B)c carry /i in their
# witness blocks (live there) but are case-sensitively empty, the form this census compiles. Bucket +11.
# [K178] the last 19 members (from `$a` on) joined when the never-match proof
# began reading only REACHABLE states. Each is CONFIRMED never-matching by
# libpcre2 10.46: every subject over 'abcxyz-<nl> _' up to length 5 at every
# start offset 0..len (654321 trials per pattern, 0 matches; lane k178fix3).
# [CHECKERS] U3 step 4 (lane u3flip, 2026-12-13, the lookaround default flip): the last 83
# members are lookaround patterns the checker product (tuning.md §2.32 row 2, the default since
# the flip) proves never-match where the VM ran them before. Each is CONFIRMED never-matching by
# libpcre2 10.46 (non-UTF, no flags): every subject over 22 bytes plus the UTF-8 sequences of
# e-acute, E-acute and e-grave, up to 3 units (16,276 subjects, 0 matches; u3flip report).
# Review r232's RETIRE trade line (lane u3fix, 2026-12-13): members whose match would need a
# longer subject than 3 units (`(?<=foo)bar(?<=baz)` needs 6) were swept again to LENGTH 8 with
# libpcre2 10.46 (every subject over the pattern's own alphanumerics plus `q` and a space, every
# length 0..8, an unanchored match from 0; docs/dev/lanes/u3fix_evidence/sweep8.c): the nine
# longest members (`(?<=b)(?<!ab)(?<=ab)c`, `(?<=a[bc])(?<![bc])x`, `a(?=[a-z][a-z]z)bcy`,
# `(?<=foo)bar(?<=baz)`, `(?<=a[bc])(?<=.d)e`, `abc(?<=x[a-z]{2})`, `a(?=[a-z]{2}z)bcy`,
# `\W{1,3}(?<=a|bc)b`, `[0-4]q(?<=[5-9]q)`): 0 matches in 488,281 to 19,173,961 subjects each.
# Control: `(?<=foo)bar` matches under the same tool and alphabet. VERDICT: never-match confirmed.
# Lane shown2, 2026-12-26: `(?!)a` (tests/shown/anchored_starts.rxt), never matches by its first item.
# Lane shown4, 2026-12-27: `(?!)` (tests/shown/anchored_starts.rxt), the same assertion alone.
# [CHECKERS] U7e: `^a+$&aa` is a page example of module bool-ops (tests/bool_ops/pages.rxt). This
# census compiles without the block's `features` line, so `&` is a character here and nothing can
# follow `$` with `&aa`. With the module on it matches (the corpus runs it).
EMPTY_MANIFEST='^a+$&aa
\B\b
\b\B
abcd(?:\b)+efgh
\d\b\w
a\bb
\p{Cn}
\p{Co}
\p{Cs}
\p{Lm}
\p{Lt}
\p{M}
\p{Mc}
\p{Me}
\p{Mn}
\p{Nl}
\p{Zl}
\p{Zp}
\p{Qaai}
\p{Script:Greek}
\p{Thaana}
\p{Unknown}
\p{Zzzz}
\p{sc=Greek}
\p{sc=Grek}
\p{sc=Thaana}
\p{sc=Unknown}
\p{scx=Unknown}
(*napla:a)b
(*non_atomic_positive_lookahead:a)b
(*pla:a)b
(*positive_lookahead:a)b
(?*[ab])z
(?*a)b
(?*a)z
(?*x)a
(?=[ab])z
(?=a)b
(?=a)z
a(?:(?<=\w)(?!\w)|(?<!\w)(?=\w))b
y(?*[ab])z
y(?*a)z
y(?<*[ab])z
y(?<*a)z
y(?<=[ab])z
y(?<=a)z
y(?=[ab])z
y(?=a)z
z(?<*[ab])
z(?<*a)
z(?<=[ab])
z(?<=a)
(?:a{1,2}\b){2}
-+\Bb
-{1,3}?\Ba
.{0,2}?(?!a)a
[a-]{1,3}(?=\w)-
[a-c]+\bB
[a-c]{0,}?(?=a)\W
[ab]?(?!\w)\w
\W+(?<!\W)
\W+(?<=\w)
\b(?:\w+\b)+\B
\d+(?<=\W)\b
\s+(?<=a)b
\s{2}\B\w
\w+(?<=\W)
\w{1,3}(?=a)\W
a{1,3}?(?=\w)\W
[\p{Age=2.1}\p{Age=6.1}]
[\p{bc=R}\p{bc=AL}]
\P{Age=1.1}
\p{Age:V10_0}
\p{Age=16.0}
\p{Age=2.1}
\p{Age=6.1}
\p{Age=NA}
\p{Bidi_Control}
\p{Bidi_C}
\p{Block=Cyrillic}+
\p{Block=Greek_And_Coptic}
\p{Block=Greek}
\p{EBase}
\p{Emoji_Modifier}
\p{Emoji_Presentation}
\p{Gr_Ext}
\p{ID_Compat_Math_Start}
\p{Ideographic}
\p{Join_C}
\p{MCM}
\p{NChar}
\p{RI}
\p{UIdeo}
\p{VS}
\p{age=Unassigned}
\p{bc:AL}
\p{bc=AL}
\p{bc=AN}
\p{bc=FSI}
\p{bc=NSM}
\p{bc=R}
\p{blk:Greek_and-Coptic}
\p{blk=Currency_Symbols}
\p{blk=Emoticons}
\p{blk=Greek}
\p{blk=NB}
(?m)^a(?-m)^b
(?m)^a(?-m:^b)
.{1,3}\Aa*
.{1,3}^a*
[a-]{1,2}\A-
[a-]{2}^a*
\s{2}^
^\Bfoo
^\Bo
^a\bb
a(?m)^b
a\Gb
ab\A
ab\Acd
ab\Gcd
a{2}^-
x\Ay
x\G
^\p{Emoji_Presentation}{2}$
[\p{Age=6.0}\p{Age=6.1}]
[\p{Block=Cyrillic}\p{Block=Hebrew}]
[^\p{Age=1.1}]
\P{^Emoji_Modifier_Base}
\P{^Prepended_Concatenation_Mark}
\P{^Radical}
\p{AGE=6.1}
\p{Age=10.0}
\p{Age=11.0}
\p{Age=12.0}
\p{Age=13.0}
\p{Age=14.0}
\p{Age=15.0}
\p{Age=2.0}
\p{Age=3.1}
\p{Age=5.1}
\p{Age=6.0}
\p{Age=6.2}
\p{Age=8.0}
\p{Age=Unassigned}
\p{Age=V6_1}
\p{BC=AL}
\p{BIDI_CLASS=AL}
\p{BLK=Greek}
\p{Bc:al}
\p{Bidi_Class:AL}
\p{Bidi_Class:AN}
\p{Bidi_Class:FSI}
\p{Bidi_Class:LRE}
\p{Bidi_Class:LRI}
\p{Bidi_Class:LRO}
\p{Bidi_Class:NSM}
\p{Bidi_Class:PDF}
\p{Bidi_Class:PDI}
\p{Bidi_Class:RLE}
\p{Bidi_Class:RLI}
\p{Bidi_Class:RLO}
\p{Bidi_Class:R}
\p{Block:Cyrillic}
\p{Block=Arabic}
\p{Block=Box_Drawing}
\p{Block=CJK_Unified_Ideographs_Extension_A}
\p{Block=CJK_Unified_Ideographs}
\p{Block=Currency_Symbols}
\p{Block=Cyrillic}
\p{Block=Dingbats}
\p{Block=Emoticons}
\p{Block=GREEK_AND_COPTIC}
\p{Block=General_Punctuation}
\p{Block=Greek And Coptic}
\p{Block=Greek-And-Coptic}
\p{Block=Greek_and_Coptic}
\p{Block=Hangul_Syllables}
\p{Block=Hebrew}
\p{Block=Hiragana}
\p{Block=Katakana}
\p{Block=Mathematical_Alphanumeric_Symbols}
\p{Block=Miscellaneous_Symbols_and_Pictographs}
\p{Block=No_Block}
\p{Block=Private_Use_Area}
\p{Block=Specials}
\p{Block=Supplemental_Symbols_and_Pictographs}
\p{Block=Supplementary_Private_Use_Area_A}
\p{Block=Supplementary_Private_Use_Area_B}
\p{Block=Tags}
\p{Block=Variation_Selectors}
\p{Block=greekandcoptic}
\p{Deprecated}
\p{Dep}
\p{EMOJI_PRESENTATION}
\p{EMod}
\p{EPres}
\p{Emoji Presentation}
\p{EmojiPresentation}
\p{Emoji_Modifier_Base}
\p{Gr_Link}
\p{Grapheme_Extend}
\p{Grapheme_Link}
\p{IDSB}
\p{IDST}
\p{IDSU}
\p{IDS_Binary_Operator}
\p{IDS_Trinary_Operator}
\p{IDS_Unary_Operator}
\p{Ideo}
\p{Join_Control}
\p{LOE}
\p{Logical_Order_Exception}
\p{Modifier_Combining_Mark}
\p{Noncharacter_Code_Point}
\p{PCM}
\p{Prepended_Concatenation_Mark}
\p{Radical}
\p{Regional_Indicator}
\p{Unified_Ideograph}
\p{Variation_Selector}
\p{age:6.1}
\p{bc=LRE}
\p{bc=LRI}
\p{bc=LRO}
\p{bc=PDF}
\p{bc=PDI}
\p{bc=RLE}
\p{bc=RLI}
\p{bc=RLO}
\p{bidi_class:aL}
\p{bidiclass=AL}
\p{blk=Arabic}
\p{blk=Box_Drawing}
\p{blk=CJK_Ext_A}
\p{blk=CJK}
\p{blk=Cyrillic}
\p{blk=Dingbats}
\p{blk=Hangul}
\p{blk=Hebrew}
\p{blk=Hiragana}
\p{blk=Katakana}
\p{blk=Math_Alphanum}
\p{blk=Misc_Pictographs}
\p{blk=PUA}
\p{blk=Punctuation}
\p{blk=Specials}
\p{blk=Sup_PUA_A}
\p{blk=Sup_PUA_B}
\p{blk=Sup_Symbols_And_Pictographs}
\p{blk=Tags}
\p{blk=VS}
\p{block=greek}
\p{emoji-presentation}
\p{emoji_presentation}
((?*[ab])z)
((?*a)z)
((?=[ab])z)
((?=a)z)
(?<g>\w\b)(?&g)?x
(?=a)\Kb
(?>(?*[ab])z)
(?>(?*a)z)
(?>(?=[ab])z)
(?>(?=a)z)
(?>a\b)c
(?>a|ab)\bc
(a)\b(b)
(a+)\b(?1)
a(?=b)\Kc
(?:(?=z)a){3}
(?<=a)(?<=b)c
(?=[ab])[cd]x
(?=\x{e9})e.
(?i)(?=k)(?-i)[^kK]z
(?i)(?=k)(?-i)[a-jl-z]z
[a-p](?<=q)
\d(?<=[a-z])
x(?=[^\x00-\xff])y
x[^\x00-\xff]y
a\K\bb
(?:x(?<=y))+
(?<=[^\x00-\xff])x
(?<=\d)(?<=[a-z])x
(?<=a)(?<=A)c
(?<=a)(?<=B)c
(?<=a)(?<=b)
(?<=a)b(?<=a)
(?<=x)b(?<=c)
(?>(?<=a)(?<=b))c
(ab)(?<=a)c
x(?<=y)z
$a
(?(DEFINE)(?<g>a\z))x(?&g)b
(?m)(?<=\n[ab])$[ab]+?
(?m)a$b
-+?(?:(?=\w)|(?<=\w))$
-+?\Zb
-{0,}?\Z-
[ab]*\z\W
\A(?:x*\Zy|x*\zz)
\Aa*(?:\Zb|\zc)
\Aa\zb
\Zx
\zabc
\zx
^a$b
a$\nb
a$b
a\Zb
ab\zcd
(?!)z
(?*abc)z
((?!)z)
((?*abc)z)
((?*ab|cd)z)
((?*a|bc)z)
((?<!)z)
((?=abc)z)
((?=ab|cd)z)
((?=a|bc)z)
(\B(?<=ab)\n?\s+?\Z)
(\B(?<=ab)\s+?$)
(?*ab|cd)z
(?*a|bc)z
(?:ab)+(?<=bb)
(?<!)x
(?<!)z
(?<!a|)x
(?<=a)(?<=ab)c
(?<=a[bc])(?<![bc])x
(?<=a[bc])(?<=.d)e
(?<=aa)(?<!a)x
(?<=ab)(?<!b)c
(?<=ab)(?<=a)c
(?<=ab)(?<=bb)a
(?<=ab)(?<=cb)c
(?<=ab)(?<=cb)d
(?<=ab)c(?<=xc)
(?<=ab)cd(?<=ad)
(?<=abc)(?<!c)d
(?<=b)(?<!ab)(?<=ab)c
(?<=foo)(?<=fox)
(?<=foo)bar(?<=baz)
(?<=ro)(?<=.p)t
(?<=é)(?<=É)x
(?<=é)(?<=è)x
(?=ab)ac
(?=abc)z
(?=ab|cd)z
(?=a|bc)z
(?=xy)(?=xz)
(?=xy)(?=xz)\w+
(?=xy)(?=xz)\w\w
(?=xyz)xy[^z]
(?=xyz)xy[a-y]
(?i)(?=ab)ac
.?(?!)\b
[0-4]q(?<=[5-9]q)
[a-]?(?!)b
[a-]{1,3}(?!)
[ab]{0,}?(?!)a*
[ab]{1,3}?(?!)-
\W{1,3}(?<=a|bc)b
\b(?<=bc)d
\d{0,2}?(?!)\w
\s+(?!)a*
a(?!)b
a(?<!)b
a(?=.{2}z)bcy
a(?=[a-z][a-z]z)bcy
a(?=[a-z]{2}z)bcy
aab(?<=bb)
ab(?<=xb)
ab(?<=xb)c
(*UCP)x\b\w+@
\d{4}\b(?=:)(?=;)
abc(?<=x..)
abc(?<=x[^z]c)
abc(?<=x[a-y]c)
abc(?<=x[a-z]{2})
foo(?<=bar)
foo(?=bar)baz
qx(?=mn)mp
y(?!)z
y(?*abc)z
y(?*ab|cd)z
y(?*a|bc)z
y(?<!)z
y(?<*abc)z
y(?<*ab|cd)z
y(?<*a|bc)z
y(?<=abc)z
y(?<=ab|cd)z
y(?<=a|bc)z
y(?=abc)z
y(?=ab|cd)z
y(?=a|bc)z
z(?!)
z(?<!)
z(?<*abc)
z(?<*ab|cd)
z(?<*a|bc)
z(?<=abc)
z(?<=ab|cd)
z(?<=a|bc)
(?!)
(?!)a'
sed -n 's/^EMPTYPAT //p' "$WORKDIR/verdicts" | LC_ALL=C sort -u > "$WORKDIR/empty_seen"
printf '%s\n' "$EMPTY_MANIFEST" | LC_ALL=C sort -u > "$WORKDIR/empty_want"
if cmp -s "$WORKDIR/empty_seen" "$WORKDIR/empty_want"; then
    ok "[agreement] the empty-engine bucket is EXACTLY its named manifest ($(wc -l < "$WORKDIR/empty_want") patterns: $(paste -sd' ' "$WORKDIR/empty_want"))"
else
    bad "[agreement] the empty-engine bucket differs from its named manifest -- only: $(LC_ALL=C comm -23 "$WORKDIR/empty_seen" "$WORKDIR/empty_want" | paste -sd' ' -) ; missing: $(LC_ALL=C comm -13 "$WORKDIR/empty_seen" "$WORKDIR/empty_want" | paste -sd' ' -) -- a new member is a finding to name here, a lost one a regression; either way the scan comparison's population moved"
fi
[ "$nempty" -eq 0 ] && bad "[agreement] the empty-engine bucket is EMPTY — \`\\B\\b\` and its three siblings are in the corpus and must land here; a zero means the text marker stopped matching and the bucket is silently exempting nothing (or, worse, everything)" \
                    || ok "[agreement] the empty-engine bucket holds $nempty artifact(s), asserted non-vacuous"
# [DD-13c] the runtime mirrors, over the WHOLE population of both engines.
if [ "$nmirrormiss" -eq 0 ]; then
    ok "[mirror] every one of the $((ndfa + nvm)) artifacts carries exactly one rx_info.scan and one .prefilter field (both engines)"
else
    bad "[mirror] $nmirrormiss artifact(s) are missing an rx_info mirror field — the comparison below is vacuous on them"
fi
[ "$nmirrorbad" -eq 0 ] && ok "[mirror] rx_info.scan/.prefilter agree with <PREFIX>_DFA_SCAN/_DFA_PREFILTER on all $nmirror artifacts compared (NULL/\"none\" where the macros are absent) — one derivation, two spellings" \
                        || bad "[mirror] $nmirrorbad rx_info field(s) disagree with the macro they mirror"
if [ "$nmirror" -eq $((ndfa + nvm + ncomp)) ]; then
    ok "[mirror] the mirror comparison ran on every compiled artifact: $nmirror = $ndfa DFA + $nvm VM + $ncomp compound"
else
    bad "[mirror] the mirror comparison ran on $nmirror artifacts but $((ndfa + nvm + ncomp)) compiled — $(( ndfa + nvm + ncomp - nmirror )) were routed past it"
fi
# [OPT-REVEND] L2.1 the start-recovery agreement, over every compiled artifact.
# [COMPOUND] the compound bucket: every member stamps "compound" on the
# machine axes, and the bucket is populated (tests/compound/split.rxt's
# admitted patterns are in the corpus), so the exemption is never silent.
if [ "$ncompbad" -eq 0 ] && [ "$ncomp" -gt 0 ]; then
    ok "[compound] all $ncomp compound artifact(s) stamp RX_ENGINE \"dfa\" and \"compound\" for RX_DFA_SCAN/_PREFILTER/_START (match_api.md §6.3.12), the text comparisons exempt"
else
    bad "[compound] $ncompbad of $ncomp compound artifact(s) stamp a machine value, or the bucket is EMPTY (the corpus's admitted patterns stopped landing as compounds)"
fi
if [ "$nstartbad" -eq 0 ] && [ "$nstartcmp" -eq $((ndfa + nvm)) ]; then
    ok "[start] <PREFIX>_DFA_START names the start recovery the emitted text carries (reverse machine / pinned start write / width subtraction / landing start write / neither = attempt-start) on all $nstartcmp artifacts (the generated stamp rule: RECOVER off the path stamps its absence)"
else
    bad "[start] $nstartbad artifact(s) stamp a _DFA_START the text does not carry, over $nstartcmp of $((ndfa + nvm)) compared"
fi
[ "$nvalue" -eq 0 ] && ok "[values] every stamped value is one of the documented set (scan: $SCAN_VALUES; prefilter: $PF_VALUES)" \
                    || bad "[values] $nvalue stamp(s) carry a value outside the documented set — a new mechanism needs its match_api.md §6.3 hunk and a line in this file"

# [K233] <PREFIX>_DFA_TABLE against the tables in the text, the utf8 character
# walk and a compound's parts included (table_stamp_check.py says how).
if "$TIMEOUT_BIN" 600 python3 -I "$SCRIPT_DIR/table_stamp_check.py" "$PCREC" "$ROOT_DIR" > "$WORKDIR/table_stamp" 2>&1; then
    ok "[table] $(tail -1 "$WORKDIR/table_stamp")"
else
    head -20 "$WORKDIR/table_stamp" >&2
    bad "[table] $(tail -1 "$WORKDIR/table_stamp")"
fi

if [ -s "$WORKDIR/bad" ]; then echo; echo "FAILURES:" >&2; head -30 "$WORKDIR/bad" >&2; fi
echo
echo "checks passed: $pass"
echo "checks failed: $fail"
[ "$fail" -eq 0 ] || exit 1
exit 0

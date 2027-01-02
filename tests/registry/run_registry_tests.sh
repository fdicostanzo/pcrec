#!/usr/bin/env bash
# tests/registry/run_registry_tests.sh — build and run the registry conformance
# check (SR-1 / D24).
#
# It links against build/libpcrec.a and includes src/core/internal.h, because
# the registry is INTERNAL: the point is to compare the table with the parser
# inside one process, not to re-derive it from CLI output. `pcrec --list-syntax`
# (SR-3) is the external view, and tests/reject/ consumes that one (SR-4).
#
# Usage: bash tests/registry/run_registry_tests.sh
# Env: CC (default gcc), KEEP=1 to keep the built binary, LIBPCREC (default
#   <repo-root>/build/libpcrec.a — SAN-1 override so this can link a
#   sanitizer-built library), SANFLAGS (default empty — SAN-1: extra flags
#   appended to this file's own test-driver builds), PCREC/JOBS forwarded to
#   run_pc4.sh below (inherited process env, no export needed)

set -u

. "$(dirname "$0")/../../scripts/tmpdir.sh"    # TMPDIR -> the pcrec temp root even when not run under make
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/../.." && pwd)"
. "$ROOT_DIR/tests/lib/cc_resolve.sh"   # [MACPORT] resolves a real GNU gcc when bare gcc is Apple clang
. "$ROOT_DIR/tests/lib/unit_cc.sh"      # [REVW.U L5-R0] unit_build (registry_check.c, pcre2_check.c)
. "$ROOT_DIR/tests/lib/timeout_bin.sh"  # [K37] "$TIMEOUT_BIN" bounds the B7 --list-axes calls
KEEP="${KEEP:-0}"
SANFLAGS="${SANFLAGS:-}"

LIB="${LIBPCREC:-$ROOT_DIR/build/libpcrec.a}"
if [ ! -f "$LIB" ]; then
    echo "registry: $LIB not built — run 'make' first" >&2
    exit 1
fi

WORKDIR="$(mktemp -d "$TMPDIR/tmp.XXXXXXXXXX")"
cleanup() {
    if [ "$KEEP" = "1" ]; then echo "registry: KEEP=1, temp dir: $WORKDIR" >&2
    else rm -rf "$WORKDIR"; fi
}
trap cleanup EXIT

BIN="$WORKDIR/registry_check"
# [REVW.U L5-R0.1] unit_build (tests/lib/unit_cc.sh).
if ! unit_build "$BIN" "$SCRIPT_DIR/registry_check.c"; then
    echo "registry: FAILED TO BUILD registry_check.c" >&2
    exit 1
fi

REGOUT="$WORKDIR/registry_check.out"
"$BIN" 2>&1 | tee "$REGOUT"
rc=${PIPESTATUS[0]}

# ---- COVERAGE GUARD for registry_check itself (R15, checks critic) ------
#
# PC-3 below has carried a count + manifest since R9; registry_check — the
# suite in the SAME directory, holding the MOD-0.2 arbitration checks — had
# neither, so deleting check_row_ranks or the no-ambiguity sweep would have
# been invisible: `checks passed` shifts in output nothing compared. Same
# two layers, same rules: count evaluated always (with the R9/C1-final2
# wording split), manifest only on a green run (needles come from ok()
# lines, and a failing check never prints one).
# [M6.5.2] 178 -> 182, and the +4 is worth naming because it is NOT the twelve
# rows module `backrefs` wired. MEASURED off a run's PASS lines:
# `check_engine_capability` prints its per-row detail only on a FAILURE and one
# green line otherwise, so wiring twelve producers moves this count by ZERO.
# What moves it is `check_table_to_parser`, which prints TWO lines per RK_ESC
# row — an atom-diagnostic line and a class-position line — and the two new
# `\g<` / `\g'` rows are RK_ESC. 2 rows x 2 lines = 4.
# [M6.6.2 wave F] 182 -> 196, and the +14 splits as 12 + 2, MEASURED off a
# run's PASS lines rather than predicted. The 12 are `check_table_to_parser`'s
# one line per new RK_VERB row (the twelve `(*` alpha spellings); the 2 are the
# new `check_families` and `check_index_rows`, D71 item 3's index layer. The
# twelve SR-8 witnesses added in the same change move this by ZERO, for the
# reason the [M6.5.2] note above already gives: `check_engine_capability`
# prints its per-row detail only on a FAILURE.
# [DD-14 wave F] 196 -> 207, and the +11 is MEASURED off a run's PASS lines
# rather than predicted. It splits as 8 + 2 + 1: the EIGHT are
# `check_table_to_parser`'s per-row lines for the wave's new rows that reach
# it (the four `\g` index rows print an atom line each — their CLASS line is
# now skipped, since an index row dispatches nowhere — and the five `(?` group
# index rows print one each, minus... see the run itself; the count is read,
# not derived); the 2 are the DEFINE row's own atom line and the new
# `check_index_shape_witnesses`; the 1 is the DEFINE row reaching the group
# sweep. The nine SR-8 shape witnesses move this by ZERO for the reason the
# [M6.5.2] note above gives: witness detail prints only on FAILURE.
# [DD-11.4b] 207 -> 219, MEASURED off a run's PASS lines. The six new
# RS_BASE `\a \e \f \n \r \t` rows (docs/design/definitions_table.md's
# architectural note after §1's table) each add TWO lines to the new
# check_table_to_parser RS_BASE branch (atom + class, RK_GROUP's own
# precedent) = 12, and neither check_families' nor check_built_status_
# defects' number moved (their PASS line is one summary line each,
# unconditionally printed) — so +12 is the whole delta.
# [manager rulings, 2026-08-29] 219 -> 221: bare `\x`'s new RS_BASE row,
# the same +2 (atom + class) shape.
# [manager ruling, 2026-08-29] 221 -> 225: the new RK_BARE kind (`^`, `$`,
# plain `(...)`), MEASURED off a run's PASS lines rather than predicted --
# 3 new "bare X: supported by the base grammar" lines from
# check_table_to_parser's new RK_BARE arm, +1 more the run itself supplied.
# [VAR] 225 -> 226 (2026-09-23), MEASURED the same way: `${name}` nets
# exactly ONE new PASS line ("bare ${name}: refused, as the row claims") --
# check_table_to_parser's RK_BARE arm now emits one assertion per row
# either way (compiles or refused), so the population didn't grow, only
# the row did; every other touched check (family/engine-capability/
# built-status/row-ranks/no-ambiguity-sweep) prints ONE summary line each,
# unconditionally, so none of them move the count on their own.
# [UCP] U0 226 -> 229, MEASURED off a run's PASS lines: module `ucp`'s three
# `(*` name rows each add one "verb X: diagnostic matches the row" line.
regn="$(grep -c '^PASS: ' "$REGOUT" || true)"
# [ART-POSS-ARMS] 229 -> 231 (lane possbuild, 2026-10-07): §3.3's two
# tripwires, `(*ACCEPT)` (soundness) and `(?|` (re-verify), each assert their
# row still reads `unbuilt` (check_poss_arms_tripwires).
# [INLINE-C] 1b 231 -> 232 (lane ic1bfix, 2026-10-26), MEASURED off a run's
# PASS lines: the malformed `(?Cx)` row adds one "group (?Cx): diagnostic
# matches the row" line, the generic way.
# [INLINE-C] stage 2 232 -> 233 (lane ic2, 2026-10-27), MEASURED: module
# `code-c`'s row adds its "group (?C`c: ...`): diagnostic matches the row".
# [CHECKERS] U1 233 -> 234 (lane gfu1, 2026-12-01), MEASURED: the new
# `check_look_row_tie` (the lookaround's VM_ONLY, one source and the
# registry's 18 displayed rows) prints one PASS line.
# [CHECKERS] U7b 234 -> 236 (lane bool7b, 2026-12-22), MEASURED: module
# `bool-ops`' two rows each add "bare X: ordinary text without module".
if [ "$regn" -ne 236 ]; then
    if grep -q "^checks failed: 0" "$REGOUT"; then
        echo "registry: registry_check COVERAGE CHANGED — $regn passing checks, expected 236." >&2
        echo "registry:   if you added or removed checks on purpose, update this number" >&2
        echo "registry:   in the same commit; if not, coverage was removed" >&2
    else
        rnf="$(sed -n 's/^checks failed: //p' "$REGOUT" | tail -1)"
        echo "registry: registry_check shows $regn passing checks (236 expected; ${rnf:-?} failed," >&2
        echo "registry:   so a lower count is expected here). Fix the failures first; then this" >&2
        echo "registry:   number must return to 236 — if it does not, coverage was removed too" >&2
    fi
    rc=1
fi
if grep -q "^checks failed: 0" "$REGOUT"; then
    while IFS='|' read -r needle why; do
        [ -z "$needle" ] && continue
        if ! grep -qF "$needle" "$REGOUT"; then
            echo "registry: MANIFEST — registry_check no longer runs a check matching '$needle'." >&2
            echo "registry:   why it must exist: $why" >&2
            echo "registry:   do NOT satisfy this by editing a count; restore the check" >&2
            rc=1
        fi
    done <<'REGMANIFEST'
row ranks: all 21 tailed rows|MOD-0.2: a tailed row at the fallback tier loses every arbitration and its construct is unreachable; successor of check_tail_precedence's second half
arbitration liveness:|R11/M3 via MOD-0.2: an arbitration nothing contests is unobservable; these floors are check_tail_precedence's re-homed liveness clause
no-ambiguity sweep:|R15: after the D32 §9.5 scaffold was deleted, nothing probed the ambiguous flag over a swept space; a same-rank prefix pair would fire only in a user's compile
class ports: 7 scalar + 10 SET + 9 FN|MOD-0.3b/c/d: the unwired port data's only guard — values oracle-tied and populations pinned; deleting it makes a drifted or silently-populated port invisible until a producer ships it
class-position reach: 5 tailed/body-carrying rows|MOD-0.6/D33 §9.2, K10's fourth net: the one-byte in-class sweep above cannot express [\N{U+41}]-shaped bodies at all; this is the only check that arbitrates a tailed/body-carrying row's FULL syntax at class position and confirms it reaches itself and promises its own module
engine capability: all 64 wired-AND-BUILT VM_ONLY producers refuse|[M6.4.2]/D67, REPLACING the [M4.7a] tripwire whose premise SR-8 discharged: the tripwire asserted that no VM_ONLY row had a producer (the fact that made deferring SR-8 safe); this asserts the thing it demanded instead — every VM_ONLY row that HAS a producer refuses --engine=dfa BY NAME, on a HAND-WRITTEN witness whose cut genuinely bites (the row's own syntax cannot serve: 'a*+' correctly COMPILES, because the free discharge deletes a cut it proves dead), and every witness also COMPILES on the default engine so the check cannot go green on a compiler that stopped accepting the construct. The ITERATION is what makes it generic: a module wiring the NEXT VM_ONLY producer with no witness here is a named failure, which is how backrefs' twelve rows ([M6.5.2]) WERE caught -- they landed 2026-08-22, each with a hand-written witness, taking `wired` from 6 to 18. [M6.6.2] wave B+C took `wired` to 24 and split the number in two: module `lookaround` wires ONE port for six rows and BUILDS only three of them at that wave, so the witness requirement is gated on D65's derived `built` column and the label names the 21 wired-AND-BUILT rows. That is a REFINEMENT of the check and not a relaxation of it — a declining producer has no artifact to refuse and no default-engine compile to assert, so a witness for such a row cannot be written; the check additionally asserts that its checked count EQUALS the built-and-wired count, so a gate that excused a row it should have checked is a MISSING WITNESS rather than a smaller pass. [M6.6.2] wave D took it to 24: the port stopped declining the `<` tails when the back-step seam entry landed, the three lookbehind rows became `built`, and they started demanding witnesses WITH NO EDIT TO THE GATE -- which is the property the wave B+C refinement was built to have. `built_wired` now equals `wired`, so there is nothing left in this module for the gate to excuse. [M6.6.2] wave F took it to 36: the twelve `(*` alpha spellings carry the SAME shared port in their own `aport` and produce on their first call, so all three numbers (qualifying, wired, built) moved together for the first time. Their witnesses are PER MEMBER (D71 item 3's rule) and each one asserts the ALIAS's own syntax appears in the --engine=dfa refusal -- which is what pins that `pcrec_laport_group` stamps the row it was DISPATCHED on rather than the primary it resolved its flags from; point the stamp at the primary and exactly these twelve fail while the rest of the tree stays green. [DD-14] wave B+C took it to 60, and the SHAPE of that move is new: TWENTY-FOUR rows flip `unbuilt -> built` with NO row added and NO row reclassified -- `qualifying` holds at 66 while `wired` and `built_wired` both move by 24 -- because module `recursion`'s `(?` rows were ALREADY VM_ONLY (P4 measured all 26 that way before the module existed) and this wave gave them a PRODUCER rather than a classification. TWO of the twenty-four witnesses are CAPTURE-FREE and the rest cannot be: `(?R)` and `(?0)` call the whole pattern, so `a(?R)?b` has no group at all and is VM-forced by NOTHING BUT THE STAMP -- the sharp form the other witnesses' own capture-freedom rule asks for -- while every other spelling names a group by construction. The twenty-two still fire, because the captures arm of the `--engine=dfa` refusal names no construct and the witness matches on the NAME; the capture-free pair is what makes that argument checkable rather than merely stated. At wave B+C the two `\g<` / `\g'` rows were module `recursion`'s too and were deliberately NOT wired -- design 8.1 kept them `unbuilt` until wave D, since D65 flips `built` from the PORT and flipping them while the emitter could not compile the spelling would have shipped a compliance index that lies. [DD-14] wave D took `wired` and `built_wired` to 62: `pcrec_brport_g` (src/parse/mod_backrefs.c) gained the `<`/`'` arms, both rows' `aport` now points at it, and neither has a tail left to decline -- the same "no code at all" shape that kept them unbuilt now flips them the other way with no code at all either, via D65's live derivation rather than a declared flag
free discharge: all 4 provably-dead cuts compile to a PURE DFA|[M6.4.2]: the OTHER direction of the per-pattern split, and the only thing in the tree that would notice the free discharge silently ceasing to fire — every ANSWER would still be correct and only the ENGINE would change. VM_ONLY is too STRONG for 'a*+b' (whose cut §2.2 proves dead) and ANY_ENGINE too WEAK for '(?>a|ab)c'; this asserts the first half and the engine-capability check above asserts the second, which together are the first evidence the `engines` column has ever had in BOTH directions
look-row tie: the 18 pcrec_laport_group|[CHECKERS] U1 (checkers.md §2.3): the lookaround's VM_ONLY decision has ONE source, the `lookaround` lowering row's mask column, which the engine verdict reads; registry.c's 18 rows only DISPLAY it. This tie is the only thing that sees a registry row's displayed value drift from the decision (the engine verdict no longer reads it), and its population pin sees a row that stops reaching the port
built-status: 146 rows classified with 0 defects|D65 (docs/design/registry_built_status_memo.md, ratified wholesale 2026-08-21): the ONLY guard that pcrec_construct_built_status classifies every RS_MODULE row's own syntax cleanly (built or unbuilt), never landing in the PCREC_BUILT_DEFECT bucket the generated compliance index must never silently render — deleting it removes the one thing that would fail loudly the day a row's own well-formed syntax stops classifying, e.g. a reworded refusal or a doorway change the classifier's res.what/res.answered_at reading no longer matches
REGMANIFEST
fi
# The one NEGATIVE needle, outside the manifest loop because its polarity is
# reversed: the retired check's PASS line must NOT reappear. Someone
# resurrecting check_tail_precedence instead of maintaining its successors
# reintroduces an assertion about an engine that no longer exists.
if grep -qF "tail precedence: longest tail wins" "$REGOUT"; then
    echo "registry: the RETIRED check_tail_precedence is back — its engine was" >&2
    echo "registry:   deleted at MOD-0.2; maintain check_row_ranks and the" >&2
    echo "registry:   arbitration-liveness floors instead" >&2
    rc=1
fi

# SR-4: the dump is load-bearing for docs/pcre2_compliance.md. The construct
# INDEX in that file is generated from `pcrec --list-syntax`, so it cannot drift
# from the compiler; the surrounding analysis is hand-written and left alone.
# The names check is the one that catches the realistic failure — a module
# renamed in registry.c leaving the prose describing something that no longer
# exists.
PCREC="${PCREC:-$ROOT_DIR/build/pcrec}"
if [ ! -x "$PCREC" ]; then
    echo "FAIL: registry: pcrec binary not found at $PCREC (SR-4 checks skipped)" >&2
    exit 1
fi
if ! PCREC="$PCREC" python3 "$SCRIPT_DIR/compliance_section.py" --check; then rc=1; fi
if ! PCREC="$PCREC" python3 "$SCRIPT_DIR/compliance_section.py" --names; then rc=1; fi

# [DOC-DRV]: component 3, the keyed annotation store. Same drift-detector
# shape as --check above (a stale key or a page-vs-store render mismatch
# fails loudly, naming the fix), extended to
# docs/pcre2_compliance_annotations.txt. --tension is informational by
# design (see compliance_section.py's own docstring) and is run for
# visibility, never for its exit code.
if ! PCREC="$PCREC" python3 "$SCRIPT_DIR/compliance_section.py" --check-annotations; then rc=1; fi
PCREC="$PCREC" python3 "$SCRIPT_DIR/compliance_section.py" --tension

# [SPEC-LANG]: docs/spec/pattern_language.md §10, the hand-written construct index of the
# language definition, against the same dump: a row missing from the doc, a
# doc line naming no row, a module that disagrees, or a section the doc does
# not have fails. Two independent sources; the script plants its own
# mutations first and fails if any goes unreported.
if ! PCREC="$PCREC" python3 "$SCRIPT_DIR/syntax_index_check.py"; then rc=1; fi

# PC-3: the same table against libpcre2, which is the one authority none of the
# above is. It links the same library and includes the same header — DIRECT
# LINKING since [ORACLE-LINK] (D98, 2026-09-09; was a runtime dlopen through
# the same header before) — and SKIPS LOUDLY if libpcre2 is not resolvable, so
# a clone on a box without it still gets a green suite. The skip decision
# moved from pcre2_check.c's own main() to HERE, at build time: a link failure
# can't be caught inside the binary the way a missing dlopen symbol could, so
# tests/lib/resolve_pcre2.sh is probed BEFORE the compile is even attempted.
PC3BIN="$WORKDIR/pcre2_check"
PC3OUT="$WORKDIR/pc3.out"
. "$ROOT_DIR/tests/lib/resolve_pcre2.sh"
if [ "$PCRE2_AVAILABLE" != "1" ]; then
    {
        echo "SKIP: pcre2_check (PC-3): libpcre2 not resolvable (pkg-config"
        echo "SKIP: libpcre2-8 absent or its .pc file not on PKG_CONFIG_PATH,"
        echo "SKIP: and a bare '-lpcre2-8' compile+link probe with \$CC also"
        echo "SKIP: failed)."
        echo "SKIP: the registry's EXTERNAL checks did not run. Everything "
        echo "SKIP: else in \`make test\` compares pcrec with pcrec."
        echo "SKIP: install the PCRE2 8-bit runtime + headers (Debian/Ubuntu"
        echo "SKIP: packages 'libpcre2-8-0 libpcre2-dev', Homebrew 'pcre2')"
        echo "SKIP: to enable them."
    } | tee "$PC3OUT"
elif ! unit_build "$PC3BIN" "$SCRIPT_DIR/pcre2_check.c" $PCRE2_CFLAGS $PCRE2_LIBS; then
    echo "registry: FAILED TO BUILD pcre2_check.c (PC-3)" >&2
    exit 1
else
    echo
    if ! "$PC3BIN" | tee "$PC3OUT"; then rc=1; fi
    [ "${PIPESTATUS[0]}" -eq 0 ] || rc=1
fi

# ---- COVERAGE GUARD (R9/C1-7) -------------------------------------------
#
# Until R9 this directory had neither of the two protections tests/reject/ has
# carried since R7, and it is the directory holding the expensive checks. A
# critic deleted FIX-2's three new instruments outright — both differentials
# from main() and the 4a sweep — and everything stayed GREEN: `checks passed`
# went 129 -> 128 and 81 -> 76, in output that nothing compared. The commit
# message's whole claim is that these instruments will catch a K3/K4
# regression; they could not catch their own removal, and removal by a future
# refactor of this doorway is the likelier event.
#
# Two layers, for the reason tests/reject/ states: a count makes a deletion
# VISIBLE in the diff, and a manifest makes it FAIL. Neither replaces the other
# — the count cannot say which check went, and the manifest only covers checks
# someone thought to name.
# [M6.5.2] 167 -> 169: the two new `RK_ESC` rows with tails `<` and `'`
# (module `recursion`, splitting the `\g` doorway's SUBROUTINE half from its
# BACKREFERENCE half) each add one PC-3 check, and each needed a WRAPPER —
# their own `syntax` puts the construct LEFTMOST for pcrec, so the group
# declaration libpcre2 demands (`(a)\g<1>`) lives in pcre2_check.c's WRAPPERS
# table, the same shape the `(?P=` / `(?P>` pair already uses.
# [M6.6.2 wave F] 169 -> 181: the twelve `(*` alpha lookaround spellings, one
# PC-3 check each. NONE of them needed a wrapper -- each row's own `syntax` is
# already a pattern libpcre2 compiles standalone, which is the half of these
# rows that could not be taken on trust and was MEASURED against libpcre2 10.46
# before they were written (84 alias-vs-primary templates x 19 subjects, every
# startpos, span and every group span, 0 divergences). So this +12 is not
# bookkeeping: it is twelve new rows each now differentially checked against
# the oracle that decides whether they are real.
if [ -s "$PC3OUT" ] && ! grep -q "^SKIP:" "$PC3OUT"; then
    pc3n="$(grep -c '^PASS: ' "$PC3OUT" || true)"
    # [DD-14 wave F] 181 -> 191: ONE line per new row, and the ten new rows are
    # module `recursion`'s nine RF_INDEX spellings plus `(?(DEFINE)`. Every one
    # of them is a real construct libpcre2 accepts, which is what this check
    # asks and what makes the +10 exactly the row delta.
    # [DD-11.4b] 191 -> 197: ONE line per new row, the six RS_BASE
    # `\a \e \f \n \r \t` rows. Each is a real PCRE2 construct libpcre2
    # accepts standalone, needing no wrapper -- the same "differentially
    # checked against the oracle that decides whether they are real" as the
    # wave F note above, just for base-tier syntax instead of module rows.
    # [manager rulings, 2026-08-29] 197 -> 198: bare `\x`'s new row, same
    # shape.
    # [manager ruling, 2026-08-29] 198 -> 201: the new RK_BARE kind's 3
    # rows, each RS_BASE, tested the same way `(?:...)`'s own RS_BASE row
    # always has been (PC-3's RS_BASE/RS_MODULE branch is shared).
    # [M5.0 stage 3] 201 -> 207: `check_gated_uprops_space`'s six `ok()`
    # lines (T1, T3, the unshipped-name WORDING clause, its two vacuity
    # floors, and the enabled-set restore). MEASURED as +6 by A/B against a
    # scratch build of this lane's branch point on the same box: 187 -> 193
    # passing with the SAME 119 failures on both sides, so the delta is this
    # arm and nothing else. **The 119 are PRE-EXISTING and are not stage 3's**
    # — the `(?a)`/`(?r)` option-run family is upstream_issues.md U13 and the
    # verb differential's are U15(b)'s: on this box the dlopen shim resolves
    # macOS's SYSTEM libpcre2 10.42, not the Homebrew 10.48 every note in the
    # tree assumes, which is also why "could not read
    # '/usr/lib/libpcre2-8.0.dylib'" appears above.
    # [M5.0 stage 5] 207 -> 208: ONE `ok()` line, the shipped-name sweep that
    # asks the live oracle about every name pcrec's own property table holds
    # (1,053 of them across the three namespaces, up from 45 hand-listed
    # category names). Its two branches are mutually exclusive — exact
    # agreement when the oracle is at the pin, and "no CATEGORY drifted" with
    # a count when it is not — so the arm contributes exactly one PASS line
    # either way. MEASURED on this box: 194 passing with the SAME 119
    # failures as the branch point, i.e. 193 + 1.
    # [ORACLE-LINK] 208 -> 209 (D98, 2026-09-09): ONE `ok()`/`bad()` line, the
    # new U15b exclusion's own liveness guard (pcre2_check.c, beside K15's
    # identical shape) — exactly one of its three branches fires per run
    # (fired on 10.47+ / correctly inert on 10.46 / a version mismatch, which
    # would itself be a `bad()`), so it contributes exactly one PASS-or-FAIL
    # line regardless of which resolved library version this box has. This is
    # the FIRST TIME this count is not a property of pcrec's OWN table alone
    # — it also depends on `tests/registry/pcre2_check.c` now reading the
    # resolved library's version, which direct linking made possible.
    # MEASURED on this box (darwin, Homebrew 10.48): 209 passing, 0 failing —
    # a real re-baseline from the 194-passing/119-failing pre-[ORACLE-LINK]
    # figure above, not a regression: those 119 were ALWAYS U13/U15(b) (the
    # old dlopen shim resolving darwin's system 10.42), and direct linking
    # retires the shim rather than the divergence class it measured.
    # 209 -> 210 ([VAR], 2026-09-23): `check_rows` (pcre2_check.c) iterates
    # RK_COUNT and reaches every row including `RK_BARE`, whose own comment
    # says so ("no doorway, no PC-3 sweep of its own, but check_rows
    # iterates RK_COUNT"); `${name}`'s row is a fourth `RK_BARE` member and
    # contributes one more PASS the same generic way its three predecessors
    # already do. MEASURED on this box: 210 passing, 0 failing.
    # [UCP] U0 210 -> 213, MEASURED on this box: `check_rows` reaches module
    # `ucp`'s three `(*` name rows, one PASS each, the generic way.
    # [UPROP-MORE] 213 -> 214, MEASURED: the gated unicode-props arm's passes
    # went from 6 to 7 -- the "real-but-unshipped" wording clause and its
    # floor are replaced by the T2 converse, the Block/Age extension clause
    # and the converse list's liveness floor.
    # [INLINE-C] 1b 214 -> 216 (lane ic1bfix, 2026-10-26), MEASURED:
    # `check_rows` passes the malformed `(?Cx)` row through its by-code
    # FAMILY path, and the family path's population assertion adds one.
    # [INLINE-C] stage 2 216 -> 217 (lane ic2, 2026-10-27), MEASURED: module
    # `code-c`'s row is one more row libpcre2 compiles (a string callout).
    # [CHECKERS] U7b 217 -> 219 (lane bool7b, 2026-12-22), MEASURED: module
    # `bool-ops`' two rows, ordinary text to libpcre2 and to pcrec alike.
    if [ "$pc3n" -ne 219 ]; then
        # WORDING SPLIT BY CASE (R9/C1-final2). This guard deliberately sits
        # outside the manifest gate — that is what keeps "one check fails while
        # another is silently deleted" caught — but its message was written for
        # the silent case and asserted "coverage was removed" on every red run,
        # where a lower PASS count is simply what a failure produces. Nobody
        # knows how many PASS lines a given failure suppresses, so the number
        # carries no information there and must not be read as one.
        if grep -q "^checks failed: 0" "$PC3OUT"; then
            echo "registry: PC-3 COVERAGE CHANGED — $pc3n passing checks, expected 219." >&2
            echo "registry:   if you added or removed checks on purpose, update this number" >&2
            echo "registry:   in the same commit; if not, coverage was removed" >&2
        else
            nf="$(sed -n 's/^checks failed: //p' "$PC3OUT" | tail -1)"
            echo "registry: PC-3 shows $pc3n passing checks (219 expected; ${nf:-?} failed, so a" >&2
            echo "registry:   lower count is expected here). Fix the failures first, then this" >&2
            echo "registry:   number must return to 219 — if it does not, coverage was removed too" >&2
        fi
        rc=1
    fi
    # The manifest: checks whose ABSENCE would silently un-guard a specific past
    # finding, matched by substring of the check's name.
    #
    # ONLY EVALUATED ON A GREEN PC-3 RUN (R9/C1F-6). The needles come from each
    # check's `ok()` text, and a check that runs and legitimately FAILS never
    # calls `ok()` — so its needle vanished and the manifest announced "no
    # longer runs a check matching ..." with the remedy "restore the check",
    # when the check had run, done its job, and what the reader must actually do
    # is fix the compiler. Reproduced from two different failing checks, so it
    # was every manifested entry, and it fired exactly when the operator is
    # under the most pressure to read correctly. Worse in the other direction
    # too: a real deletion then produces a message the reader has been trained
    # to treat as noise.
    #
    # A failing run already fails. The manifest exists for the SILENT case.
    if ! grep -q "^checks failed: 0" "$PC3OUT"; then
        # Say WHICH of the two it is. The gate is also true when PC-3 produced no
        # summary at all — a truncated run — and the first version of this notice
        # announced "reported failures" for a run that reported none (R9/C1-final2).
        # The truncated case is still caught, by the count guard, at rc=1.
        if grep -q "^checks failed:" "$PC3OUT"; then
            echo "registry: PC-3 reported failures; skipping the manifest (its needles" >&2
            echo "registry:   come from PASS lines, so a failing check would look deleted)" >&2
        else
            echo "registry: PC-3 produced NO summary line — it did not finish. Skipping the" >&2
            echo "registry:   manifest; the count guard above is what catches this" >&2
        fi
    else
    while IFS='|' read -r needle why; do
        [ -z "$needle" ] && continue
        if ! grep -qF "$needle" "$PC3OUT"; then
            echo "registry: MANIFEST — PC-3 no longer runs a check matching '$needle'." >&2
            echo "registry:   why it must exist: $why" >&2
            echo "registry:   do NOT satisfy this by editing a count; restore the check" >&2
            rc=1
        fi
    done <<'MANIFEST'
probe count intact|R9/C1F-4: 89%% of this doorway's probes were deletable with every PASS line and every other needle intact
pattern set unchanged|R9/C1-final2: a blanked or duplicated shape loses coverage without moving any probe count
class-bracket doorway: no over-acceptance|the K3/K4 verdict differential itself; PC-3's stated reason for existing
no module promised for a pattern PCRE2 will never accept|R9/C1-8: the both-refuse half never read pcrec's message, so doorway 4a's own over-promise had no external check
nested opener for every delimiter|R9/C1-1: the shape that names the construct generated none for . and =
live in both directions|R9/C1-6: the over-acceptance half was comparing against nothing
class delimiter byte sweep|R9/C1-3: a construct at this doorway with no registry row was invisible
POSIX class names: every name deferred|the doorway's over-promise check (R8/C4-7)
POSIX class name pcrec claims was produced INDEPENDENTLY|R9/C1-2: the pool could contribute zero real names and stay green
pcrec varies its own answer by position|R9/C3-verify: the libpcre2-side counter stays green under a full revert; this is the half that reads pcrec
POSIX name x position|R9/C3-4: <  and > are only legal as a class's entire content
every verb name pcrec claims was produced INDEPENDENTLY|R8/C1-4: the external pool could be empty with nothing failing
(? byte differential: 7650 probes|Q2: the doorway promised module 'modifiers' for 217 of 255 bytes; this is the only external check that 217 bytes are NOT constructs
(? byte differential: libpcre2's own populations|Q2: "all 255 agree" is also what a doorway promising a module for everything prints; the 38/217 split is what makes agreement mean something
option runs: 19448 probes|Q2: splitting the catch-all into 11 letter rows fixed the BYTE and left (?iZ) still promising a module; only a run-level sweep sees that
option runs: both verdict buckets|Q2: a sweep where every run is invalid agrees with a doorway that refuses everything
tail sweep (?P|SR-9: (?P= vs (?P< was invisible to every one-byte sweep in this repo (named in tests/registry/CLAUDE.md since R5)
tail sweeps: 2 of 4 prefixes|SR-9: (?< answers alike for every tail, so its split is pinned in tests/reject/ and this counter is what stops the whole sweep becoming that
K15 exclusion: fired|K15 (2026-08-12): the exclusion is a dead branch reading as coverage unless it actually fires on the hostile-alphabet pool; a regressed pool or a closed K15 must be investigated, not silently pass
U15b exclusion|[ORACLE-LINK]/D98 (2026-09-09): the same "must actually fire, or it is dead" shape as K15's needle above, one library version over — a truncated alpha-assertion near-miss answers rc=114 on 10.47+ instead of 10.46's rc=195, and this exclusion's own liveness is checked in BOTH directions (must fire on 10.47+, must NOT fire on the 10.46 reference)
uprops differential: pcrec matched libpcre2|MOD-0.6 slice 4: the \p/\P shape-space differential, obligation-mapped against a LIVE oracle per cell; its 52-letter axis is the independent drift guard on mod_uprops.c's hand-written 14-of-52 short-name table (manager ruling 2) — measured to fail 20/20 when the table drops a letter
gated[modifiers] recognition (OPTRUN-B3)|R20/OPTRUN-B3 (MOD-0.8c slice 2): every other differential in this file runs at the DEFAULT (empty) enabled set, so all 48.7M probes of the (? doorway measure recognition and never acceptance. SPEC-1 was a gate-open-only miscompile — a(?i)* accepted, libpcre2 err 109, matcher really matching — and no closed-gate sweep could see it. Reverting the fix in a scratch build fires this check 672 times while registry_check and cli stay green (2026-08-12). The set is FOCUSED per docs/testing.md's differential gate principle -- one module per pass; a second producing module at this doorway gets its own call and its own needle here
gated[modifiers] liveness: pcrec ACCEPTED|the gated pass's own vacuity guard: if pcrec accepts nothing with the gate open, the producers never ran and T1 cannot fail, so the pass reads as coverage while measuring the closed-gate space twice — OPTRUN-B3's defect reproduced by the check written to close it
gated[unicode-props] T1|[M5.0 stage 3]: the SECOND focused gated pass, and the needle exists because the CLOSED-gate uprops differential above still reads GREEN and stopped certifying what its name claims the day a producer landed (its own per-cell wall asserts "\p/\P has no producer this phase"). This arm is what asks the acceptance question: pcrec must never emit a matcher for a property name libpcre2 rejects
gated[unicode-props] T2: pcrec refused no property name|[UPROP-MORE] (lane upropb): the converse of T1, asked now that the binary properties and Bidi_Class ship. It REPLACES the stage-3 needle "every real-but-unshipped property is refused as the module's gap": with those families shipped that population is empty, and a needle for a clause that has nothing to check would be the dead-branch-as-coverage shape. The population is the vendored PropertyAliases.txt binary section plus every bc spelling, three property-name forms and both selectors, with libpcre2 the arbiter of each cell
gated[unicode-props]: the Block and Age extensions|[UPROP-MORE] (D178): Block and Age are pcrec EXTENSIONS beyond PCRE2, so the arm asserts both halves: pcrec compiles every Block/Age row and this libpcre2 REFUSES it. If a libpcre2 ever adds Block, D26 makes PCRE2 the truth and the row must be re-measured, so that is a red here, not a note
gated[unicode-props] liveness: the converse list|[UPROP-MORE]: the converse clause's own vacuity floors (accepted and refused halves of the committed list, both non-empty) - a list that lost either half would make T2 or T1 vacuous
gated[unicode-props] liveness: the producer really compiles|[M5.0 stage 3]: the gated pass's own vacuity guard, and the sharper of its two — a gate that failed to open makes every cell refuse and every clause above pass. The floor is the seven general-category codes across both selectors
gated[modifiers] quantifier cross: both spelling lists full|SPEC-1's own family, and the reason it is generated rather than listed: check11 owns this module and missed the defect because its structural table is 21 hand-written spellings with not one quantified form. The floor is what stops the family going quiet — check14 measured a refuse-everything pcrec collapsing it to zero cells with no disagreement reported
MANIFEST
    fi
fi

# ---- PC-4 (MOD-0.3e): the SEMANTIC differential ---------------------------
#
# PC-3 proves every row names a real construct; PC-4 compares what the
# PRODUCED constructs MATCH, cell by cell, against the live oracle — the
# check R8/C4-2 asked for, buildable only once a module gave pcrec
# semantics that can differ. Skips loudly without libpcre2 (probed inside
# run_pc4.sh before the gcc sweep is paid for). The needle below is this
# suite's guard that PC-4 stays wired: a deleted call would leave every
# other line green.
PC4OUT="$WORKDIR/pc4.out"
bash "$SCRIPT_DIR/run_pc4.sh" 2>&1 | tee "$PC4OUT"
pc4rc=${PIPESTATUS[0]}
if [ "$pc4rc" -ne 0 ]; then
    rc=1
elif ! grep -q "^SKIP: pc4" "$PC4OUT" && \
     ! grep -q "^pc4: 273 patterns" "$PC4OUT"; then
    echo "registry: PC-4 ran but its population line is missing or moved —" >&2
    echo "registry:   the 273-pattern space and pc4_check.c's predictions move" >&2
    echo "registry:   in the same change or not at all" >&2
    rc=1
fi

# ---- [CHK-2] piece 1(a): the axis registry check ---------------------------
#
# The FOURTH TSV surface's own independent-side check: `pcrec --list-axes`
# read against docs/spec/tuning.md and cli/main.c, two files the dump itself
# never opens (docs/spec/registry.md §6/§7 states the boundary in full).
AXESOUT="$WORKDIR/axes_registry.out"
PCREC="$PCREC" bash "$SCRIPT_DIR/axes_registry_check.sh" 2>&1 | tee "$AXESOUT"
axesrc=${PIPESTATUS[0]}
if [ "$axesrc" -ne 0 ]; then
    rc=1
fi
# [REG-SV] 73 -> 75 -> 79 -> 83 -> 91 -> 88 -> 93 -> 96 -> 99.
#
# 96 -> 99 ([FORM-CHAR] STEP 1, abi 23; pinned 2026-09-05 by the first full
# battery AFTER the merge night — the merge itself missed this reader, the
# same class as the manifest/census re-pins that battery caught). The
# `cls-fold` axis contributes the +3 in the alt-island shape exactly:
# `PCREC_NO_CLS_FOLD` (bit 24) matches lib/pcrec.h, the `--harness=no-cls-fold`
# cli pairing, and the bit's tuning.md documentation; `RX_VM_CLS_FOLDS`
# gains no value-set pair (an activity count, `RX_ALTCLS_MERGES`' shape).
#
# 93 -> 96 ([ENG-ISL] STEP 1, 2026-09-03, READ FROM A RUN per this guard's own
# standing rule). The `alt-island` axis contributes +3 and NOT axis J's +5,
# and the difference is the part worth writing down: its two candidate rows
# (`island`, `denied`) join the per-row sweep, and the axis heading plus its
# cli/main.c lever pairing (then `PCREC_NO_ALT_ISLAND` bit 23 and `-fno-alt-island`;
# now internal key x1 and `--harness=no-alt-island`, [FLAG-DEMOTE]) are asserted
# once on the candidate that owns the flag — but `RX_VM_ALT_ISLANDS` gains NO
# value-set pair, because it is an activity COUNT rather than a closed value
# set. That is `RX_ALTCLS_MERGES`/`_FACTORED`'s own shape (neither has a pair
# either, and the dump carries an empty stamp_value on both of their rows for
# the same reason), not an omission of the kind this guard caught at axis J.
#
# 88 -> 93 ([OPT-5] STEP 2, 2026-09-02, READ FROM A RUN per this guard's own
# standing rule — the estimate beforehand was 93 and the run agreed, but the
# number below comes from the run). Axis J (`search-start`, the START-PINNED
# SEARCH) contributes +5, which is axis G's own shape at [ENG-ABS]: two
# CANDIDATE rows join the per-row sweep (`pinned`, `reverse-pass`), the
# `PCREC_NO_START_PINNED` bit-22 heading and the `--harness=no-start-pinned`
# cli/main.c pairing are asserted ONCE on the candidate that owns the flag
# (three checks, the shape ruling R1 gave `scan-edge`), and `RX_DFA_START`
# gains its own value-set PAIR (dump->spec, spec->dump) beside the seven
# macros that already had one.
#
# THE VALUE-SET PAIR WAS THE PART THAT HAD TO BE NOTICED. The first landing
# of axis J scored 91 — the three per-row checks alone — and reading THIS
# GUARD's failure is what surfaced that the new stamp had no dump<->spec
# pair while every other stamp macro in the dump does. That is the guard
# working as designed: it does not know what SHOULD have been added, but it
# knows the number moved and makes somebody look.
#
# The 91 -> 88 entry below is [OPT-5] STEP 1's, and it is the
# FIRST TIME THIS NUMBER HAD GONE DOWN, so the reason is written out rather
# than left to the diff.
#
# The row landed at 91 with the scan edge modelled as ONE hand-stated
# predicate axis whose four rows (`range`/`bitmap`/`mixed`/`none`) each
# carried `PCREC_NO_SCAN_EDGE` and `-fno-scan-edge`. Manager ruling R1 then
# split the mechanism into the TWO axes D82 actually separates -- `scan-edge`
# (per STATE: does this state emit an edge at all) and `scan-body` (per EDGE:
# which run-extension body) -- both walked live off `src/gen/emit_dfa.c`'s own
# candidate arrays rather than hand-stated here.
#
# THE THREE LOST CHECKS WERE DUPLICATE ASSERTIONS OF ONE FACT, not coverage.
# The bit-21 heading and the `-fno-scan-edge` cli/main.c pairing are now
# asserted ONCE, on the region axis's own candidate -- the axis that actually
# owns the flag -- where before they were asserted on every row that happened
# to mention it. The old shape also told a reader the BODY could be denied
# independently of the EDGE, which is false: denying a body while the edge
# survived would leave a machine with deleted states and no loop to replace
# them. Fewer checks, one of which had been asserting something untrue.
# MEASURED 88/0 by the lane at the axis swap; the value-set PAIR for
# `RX_DFA_SCAN_EDGE` (dump->spec, spec->dump) is unchanged and still present.
# ([OPT-4.1] 2026-08-30: the four RX_ENGINE_SEL
# value-set legs, MEASURED 83/0 by the lane and by battery 5 under san —
# the lane updated the check but not THIS guard, which fired exactly as
# designed; the manager missed it in make test's red too, reading only
# failures-by-file. 73 -> 75 -> 79 (2026-08-30, PREDICTED both times — read from a
# run before trusting it, this guard's own standing rule):
#
# 73 -> 75: `RX_UNROLL_K_WHY` gained its own check_value_set pair in
# axes_registry_check.sh (+2; it had NONE before — the gap [REG-SV] was
# opened to close, since both `size-term` rows stamped an empty
# `stamp_value`). `RX_DFA_TABLE`'s check count was UNCHANGED (still the
# same 2 PASS lines; its "mixed"/"none" exception is discharged, not
# added — the two composite rows are new DUMP rows, not new CHECKS, and
# Direction 1's per-row bit-macro loop is unaffected because neither
# carries a deny/force lever). The `size-term` axis's own three Direction-1
# checks (the PCREC_NO_SIZE_TERM bit match, its cli_flag pairing, its
# tuning.md bit-heading check) were also UNCHANGED IN COUNT — same bit, same
# flag, only moved from the row named "size-model" to the row correctly
# named "denied" (axes_dump.c's own comment on the size-term block explains
# why the old attribution was wrong: -fno-size-term makes the artifact
# stamp "denied", never "size-model").
#
# 75 -> 79 (team-lead review, same day): the docs-vs-dump check above
# compares two HAND-WRITTEN sources — a value added to the code that
# actually WRITES a stamp and forgotten in both would still pass. Two more
# check_value_set calls close that: `RX_UNROLL_K_WHY` against
# src/core/compile.c's own `cx.size_term_why = ...` derivation chain (the
# seven literals, independent of both the dump and match_api.md), and
# `RX_DFA_TABLE`'s two composite values against `dfa_table_name()`'s own
# `return "..."` statements in src/gen/emit_dfa.c (scoped to real returns,
# not every quoted word in the function body — that function's own comment
# names `"premultiplied"` as prose, which a naive whole-body grep would
# misread as a value the function can produce). +4 (2 PASS lines each, both
# calls, assuming both come back clean).
#
# [OPT-4] 67 -> 73 (2026-08-29, merged into lane/dd11 from main): bits
# 19/20's `prefilter-lang`/`count-collapsed` axis — a two-bit force/deny
# pair (`PCREC_NO_PREFILTER_COLLAPSE`/`PCREC_FORCE_PREFILTER_COLLAPSE`,
# `-fno-prefilter-collapse`/`-fprefilter-collapse`), the SAME shape
# `vm-prefilter`/`hybrid`'s bits 8/9 already have: 6 new named checks (2
# bit-value matches + 2 cli_flag pairings + 2 tuning.md doc checks), with
# both bits also joining the two existing bitset sweeps as MEMBERS rather
# than as new checks (bit 17's own precedent, below). Read from a run,
# not predicted, per this guard's own standing rule.
#
# [ART-SIZE] 64 -> 67 (2026-08-29): bit 18's `size-term` axis. READ FROM A
# RUN, not predicted — the estimate at ruling time was 65 and the actual is
# 67, because the axis's two candidate rows carry three checks between them,
# not one each. That gap is the reason this number is re-derived at every
# landing rather than carried forward arithmetically.
#
# [manager landing, 2026-08-28 union battery] 53 -> 59: [OPT-K]'s bit 16 joined the
# dump (six more named checks) and the check's own bound became unbounded; the
# battery's make test and san both tripped this guard while every sub-script
# was green — the wrapper's exit is the fact, the sub-scripts' counts are not.
# [manager review, 2026-08-28] 43 -> 53: added DIRECTION 3, the stamp-VALUE
# half of the charter's direction (a) ("its §6.3 VALUE... every spec value
# appears in the dump"), which the first two revisions of this check did
# not cover. +10: 2 checks each (dump->spec, spec->dump) for RX_DFA_TABLE,
# RX_DFA_PREFILTER, RX_VM_PREFILTER, RX_ENGINE (8), plus 2 for the nine D46
# bit constants' own pair of checks (RUNG/STRAT/PRUNE, sourced from
# src/gen/emit_dfa.c's literal #define block rather than lib/pcrec.h —
# those nine are emitted-artifact text, not in the public header at all).
# +5 at [ENG-ABS] (2026-08-29), 59 -> 64: axis G (`match`) contributes two
# CANDIDATE rows to the per-row sweep (`unwrapped`, `search-filter`), its
# `PCREC_NO_ANCHORED_DFA` bit 17 joins the two bit-set sweeps as a member
# rather than as a new check, and `RX_DFA_MATCH` gains its own value-set PAIR
# (dump->spec, spec->dump) beside the four macros that already had one.
# +3 at [K50-BNDSTART] (2026-09-06), 99 -> 102: axis bit 25
# (`PCREC_NO_STARTPOS_GUARD` / `-fno-startpos-guard`, the first
# answer-changing axis member) self-registered in the generic sweeps —
# the [startpos-guard/guarded] triple (bit constant, cli pairing,
# tuning.md documentation). Re-pinned by the manager at the stage-3
# battery, where the miss surfaced; the K50 merge should have moved it.
# +6 at [EMIT-VERB] (2026-09-19), 102 -> 108: the `comments` axis's TWO rows
# (`essential-only` carries the deny bit 26, `full` the force bit 27) each
# self-register the same triple the K50 entry above describes — the bit
# constant against lib/pcrec.h, the cli_flag the shipped parser must accept,
# and the `(bit N)` heading in tuning.md. THIS PIN IS THE D94 ADDENDUM'S OWN
# SHAPE, found the way that addendum says it is found: it cites no axis, no
# macro and no abi number, so the bump's grep sweep cannot reach it, and it
# moved anyway. It surfaced on the registry run, which is the suite that
# COUNTS things over the area touched.
# +12 at [OPTLOOP.1] batch 1 (2026-09-22), 108 -> 120: the three
# whole-window pre-check axes (`vm-anchor-bound`, `end-window`, `req-byte`)
# each self-register the same triple the two entries above describe — the
# bit constant against lib/pcrec.h, the cli_flag the shipped parser must
# accept, and the `(bit N)` heading in tuning.md — and `vm-anchor-bound`
# carries THREE rows rather than two, which is where the odd count comes
# from. The D94 ADDENDUM'S SHAPE a third time: this pin cites no axis, no
# macro and no abi digit, so the bump's own grep sweep cannot reach it, and
# it moved anyway; the registry run is what COUNTS over the area touched.
#
# 120 -> 123 at `[OPTLOOP.2]` batch 2 (2026-09-22): `req-run` is one more axis
# self-registering the same triple. A FOURTH instance of the addendum's shape,
# found the same way — by running the suite that counts, not by grepping the
# abi digit this line still does not cite.
#
# 123 -> 135 at `[OPT-LITSCAN]` S1 (2026-09-25): the two run-pinned prefilter
# candidates (`run-pinned-bounded`, `run-pinned`) each carry a `|`-joined
# TWO-BIT deny cell (`PCREC_NO_OFFSET_SKIP` bit 16 already registered
# elsewhere, plus the new `PCREC_NO_RUN_PREFILTER` bit 32), and
# axes_registry_check.sh's own S1 addition (the multi-bit-deny arm) checks
# EACH half of the pair as its own (macro, bit, flag) triple — 2 candidates
# x 2 bits x 3 checks = 12 new PASS lines, none of them the single new-axis
# triple a reader would guess from bit 32 alone (that guess is 6, not 12).
# A FIFTH instance of the D94 addendum's shape: this pin cites no axis, no
# macro and no abi digit, so the bump's own grep sweep cannot reach it, and
# it moved anyway; verified against the script's own live output (12 lines,
# 6 per candidate, `bit 16`/`bit 32` interleaved) rather than assumed from
# the bit count.
#
# 135 -> 138 at `[OPT-LITSCAN]` S2a (2026-09-27): `-fno-lit-run`
# (`PCREC_NO_LIT_RUN`, bit 33) is one single-bit axis self-registering the
# (macro, bit, flag) triple — 3 lines, `req-run`'s shape.
#
# 138 -> 141 at [UCP] U2 (2026-09-29): `--harness=no-ctx-node` (`PCREC_NO_CTX_NODE`,
# bit 35) is one single-bit axis self-registering its (macro, bit, flag)
# triple — 3 lines, `lit-run`'s shape. Measured: 141 PASS, 0 failed.
#
# 141 -> 144 at [CLS-TREE] S4 (2026-09-30): `-fno-cls-kit` (`PCREC_NO_CLS_KIT`,
# bit 36), one more single-bit triple, the same shape. Measured: 144 PASS,
# 0 failed.
#
# 144 -> 147 at [OPT-CLSPACK] (2026-09-30): `-fno-cls-pack`
# (`PCREC_NO_CLS_PACK`, bit 38), one more single-bit triple, the same shape.
# 147 -> 153 at [OPT-HYB-RESEED] (2026-09-29, lane reseed): `-fno-hyb-reseed`
# (`PCREC_NO_HYB_RESEED`, bit 37) sits on TWO rows of the live
# `pcrec_reseed_rows` table (`adaptive-dense`, `adaptive`), each checked as
# its own (macro, bit, flag) triple — 2 x 3 = 6 lines, the run-pinned pair's
# shape rather than lit-run's. (Measured on the reseed lane's own tree at 141 -> 147.)
# 153 -> 155 at [OPT-HYB-RESEED]'s fix lane (2026-09-30, lane reseedfix, r1
# panel chk F6.3): ONE new `check_value_set "RX_VM_RESEED"` pair (dump vs
# match_api.md §6.3's table, both directions = 2 PASS). The new `clamped` row
# carries no deny bit, so it adds no macro/flag/doc triple. Combined with land4's +6 (kit, pack)
# and re-measured on the land5 tree: 155 PASS.
# 155 -> 158 at [CLS-TREE] S2 (lane clss2, 2026-09-30): `scan-body`'s `kit`
# row carries `-fno-cls-kit` (`PCREC_NO_CLS_KIT`, bit 36), one more
# (macro, bit, flag) triple — the review's V-1 red on chain2, where the pin
# was not moved with the row. 158 -> 171 at the S2 review fixes (lane
# clss2fix, D139): `scan-body` reads its run tests off the class-form table,
# whose `fold` row carries `--harness=no-cls-fold` (bit 24), one more triple.
# Measured on the clss2fix tree: 171 PASS, 0 failed.
# 171 -> 174 at [OPT-VEDGE] (lane vedge, 2026-10-03): `--harness=no-view-edge`
# (`PCREC_NO_VIEW_EDGE`, bit 42) is one single-bit axis self-registering its
# (macro, bit, flag) triple — 3 lines, `lit-run`'s shape. Measured: 174 PASS.
# 174 -> 177 at [OPT-LITSCAN] S4 C1 (lane s4build, 2026-10-03; landed on
# lane/r1land after [OPT-VEDGE], so 174 -> 177 there, 171 -> 174 on its branch):
# `--harness=no-run-overlap` (`PCREC_NO_RUN_OVERLAP`, bit 43) on the `run-overlap`
# axis's `overlap` row, one single-bit (macro, bit, flag) triple, `lit-run`'s
# shape. Measured: 177 PASS, 0 failed.
# 177 -> 183 at [OPT-LITSCAN] S4 C3 (lane c3build, 2026-10-03): two new
# single-bit (macro, bit, flag) triples, 3 lines each as above — the new axis
# `req-run-fold`'s `fold` row (`PCREC_NO_REQ_RUN_FOLD`, bit 44) and the
# `run-overlap` axis's new `words` row (bit 43, beside `overlap`).
# Measured: 183 PASS, 0 failed.
# 183 -> 186 at [K82] (lane k82fix, 2026-10-04): the new axis `req-admit`
# (the pre-check admission table, walked live) carries one single-bit
# (macro, bit, flag) triple on its `set-leads` row (`PCREC_NO_REQ_SET_LEAD`,
# bit 45), 3 lines as above. Measured: 186 PASS, 0 failed.
# 186 -> 189 at [K82] (B) (lane k82hbuild, 2026-10-05): the new axis
# `req-use` (the pre-check's use table, walked live) carries one single-bit
# (macro, bit, flag) triple on its `handoff` row (`PCREC_NO_REQ_HANDOFF`,
# bit 46), 3 lines as above. Measured: 189 PASS, 0 failed.
# 189 -> 190 at [MEMFN] R4a (lane memfnskel, 2026-10-05): `--list-axes` gains
# the kit's `memfn` section, and axes_registry_check.sh reads it by name in
# one new arm (present, header-truthful, columns by name = 1 PASS). Its floor
# arm prints UNREACHED, never PASS, while the kit's registry is empty; the
# first row (R4d) adds a PASS here when it pins its floor. Measured: 190
# PASS, 0 failed.
# 190 -> 193 at [START-SET] stage 2 (lane ssbuild2, 2026-10-05): the
# `prefilter` axis's new `first-class` row (the VM hat) carries one
# single-bit (macro, bit, flag) triple (`PCREC_NO_START_SET`, bit 47), 3
# lines as above; no new axis. Measured: 193 PASS, 0 failed.
# 193 -> 199 at [START-SET] stage 3 (lane ssbuild3, 2026-10-06): the
# `prefilter` axis's two DFA-hat rows (`first-memchr-bounded`,
# `first-class-bounded`) each carry the same single-bit triple
# (`PCREC_NO_START_SET`, bit 47), 3 lines each; no new axis. Measured: 199
# PASS, 0 failed.
# 199 -> 205 at [MEMFN] R4c (lane r4caxis, 2026-10-06): the `memfn-simd` axis
# (`-fno-memfn-simd`/`-fmemfn-simd`, bits 48/49) is a new axis of two rows,
# 3 checks each (macro/bit, cli flag, tuning.md heading). Measured: 205 PASS,
# 0 failed.
axesn="$(grep -c '^PASS: ' "$AXESOUT" || true)"
# 205 -> 214 at [ART-POSS-ARMS] (lane possbuild, 2026-10-07): the
# `poss-ctx-follow` (a0, a1) and `poss-bref-first` (group-text) rows carry a
# deny bit each, 3 checks each. Measured: 214 PASS, 0 failed.
# 214 -> 210 at [DEC-FALLBACK] B5 (lane decfbB5, 2026-10-08): the two
# emitter-source legs (`RX_ENGINE_SEL` from `pcrec_engine_sel_name`,
# `RX_UNROLL_K_WHY` from compile.c's `cx.size_term_why` ternary) retired, 2
# PASS lines each; their emitter half is tests/codegen/run_fallback_table.sh
# (b)'s witnesses. Measured: 210 PASS, 0 failed.
# 210 -> 216 at [DEC-FALLBACK] B7 (lane decfbB7, 2026-10-09): T1 is listed
# whole as the `fallback` axis, and its two rows that carry a deny bit
# (`sel1-collapse`, `prefilter-collapse`: PCREC_NO_PREFILTER_COLLAPSE) get 3
# checks each (macro/bit, cli flag, tuning.md heading). `prefilter-admit`
# (T2) has no deny bit and adds none. Measured: 216 PASS, 0 failed.
# 216 -> 219 at [OPT-REVEND] L2 (lane revbuild, 2026-10-10): the `locate`
# axis is listed and its `rev-end` row carries a deny bit
# (PCREC_NO_REV_END), 3 checks (macro/bit, cli flag, tuning.md heading).
# 219 -> 220 at [MEMFN] R-13 (merged onto main by lane r13merge, then
# onto post-REVEND main, 2026-10-10): the kit's first rows (vrun-w16,
# vrun-w32, vrun-kb) landed with their `memfn` section floor
# (docs/spec/registry.md §6¶8b), so the `[memfn floor]` arm prints PASS
# where it printed UNREACHED. 216 + 3 + 1.
# 220 -> 226 at [START-LANDING] SL2 (lane slbuild, 2026-10-10): the
# `search-start` axis gains `end-minus-width` and `landing`, each with a deny
# bit (PCREC_NO_START_WIDTH 53, PCREC_NO_START_LANDING 54), 3 checks each.
# 226 -> 229 at [REQ-HANDOFF-L1] (lane rlhbuild, 2026-10-11): the
# `prefilter` axis gains `handoff` (the re-entered handoff, NEXT's row),
# which carries a deny bit (PCREC_NO_REQ_HANDOFF 46), 3 checks.
# 229 -> 238 at D164 B3 (lane b3build, 2026-10-12): the new `rev-end-form`
# axis's three rows that walk once or twice (one-seed, tagged, two-seed)
# each carry the deny bit (PCREC_NO_REV_END_ONEWALK 56), 3 checks each.
# 238 -> 236 at [MEMFN] R17-b' B3b (lane b3b, 2026-10-18): bit 45 RETIRED to
# the memfn kit's `--memfn=no-pres-set-lead` (KW-11): the `req-admit`
# `set-leads` row carries no deny bit, so its 3 checks (macro/bit, cli flag,
# tuning.md heading) go; axes_registry_check's new retired-bit arm (a
# tuning.md heading `bit N retired` is a header alias named on no row) adds
# 1. Measured: 236 PASS, 0 failed.
# 236 -> 242 at [REQRUN-VM] (lane reqvm1, 2026-10-27): the `req-use` axis
# gains `handoff-attempts` and `handoff-attempts-entry` (the VM attempt
# loop's rows), each carrying the deny bit (PCREC_NO_REQ_HANDOFF 46), 3
# checks each. Measured: 242 PASS, 0 failed.
# 242 -> 245 at [LANDWALK] stage 1 (lane p1build, re-pinned by lane p1tri,
# 2026-10-30): the `locate` axis gains `landmark-walk`, carrying the deny bit
# (PCREC_NO_LANDMARK_WALK 57), 3 checks (macro/bit, cli flag, tuning.md
# heading). Measured: 245 PASS, 0 failed.
# 245 -> 248 at [REQ-PAST-LAST] (lane reqpast, 2026-11-12): the `req-use`
# axis gains `handoff-attempts-unbounded` (the attempt-loop handoff with K
# unbounded), carrying the deny bit (PCREC_NO_REQ_HANDOFF 46), 3 checks.
# 248 -> 249 (lane u2efix, r164 R-8, 2026-12-04): the `ctx-node` axis's
# `product` row's `harness-only:--harness=product` cli_flag is now RUN
# (pcrec-harness accepts it, build/pcrec refuses it): before, a row with no
# deny/force macro was skipped.
# 249 -> 251 at [CHECKERS] U3 step 2 (lane u3s2, 2026-12-08, D206): the
# `product` row's cli_flag is now its deny `-fno-long-lookaround-dfa` (bit 58),
# 3 checks (macro/bit, cli flag RUN on build/pcrec, tuning.md `(bit 58)`
# heading); the `harness-only:` arm is retired with its one producer (-1).
# Measured: 251 PASS, 0 failed.
# 251 -> 281 at [FLAG-DEMOTE] C1-C3 (lane flagbuild/flagbuild2, 2026-12-15,
# D195): each demoted axis's row is now an internal key (x0..x9, 10 keys),
# 3 checks each (key in the --list-axes xrow, the lever RUN on
# pcrec-harness, the shipped compiler REFUSES it). Measured on C3's build:
# 281 PASS, 0 failed. Later batches move it by 3 per key.
# 281 -> 311 at the tip of C4-C6 (lane flagtri, 2026-12-15): x10..x19, 10 more
# keys x 3 checks; C6's reserved-block rule replaces the retired-bit rule at
# no net count. Measured on 6ca31bc66's build: 311 PASS, 0 failed. (C2 went
# red in the cloud at 269 because its 4 keys did not move the pin in the same
# commit, flagtri report "Registry red".)
# 311 -> 317 at [FLIP-LOSSES] unit 4 (lane unit4, 2026-12-20): x20
# `--harness=no-landmark-ctx`, one key on req-admit's `emitted` row, 6 checks
# (named on a row; the row's key matches axes.def; pcrec-harness accepts the
# lever; the shipped compiler refuses both spellings; the deny-wording
# check's own row). Measured on the lane's build: 317 PASS, 0 failed.
# 317 -> 323 (lane backfloor, 2026-12-25): x21 `--harness=no-rev-floor`, one key on the new
# axis `rev-floor`, the same 6 checks. Measured: 323 PASS, 0 failed.
# 323 -> 326 ([ENG-TDFA] U4d-iii, lane capu4d3, 2026-12-26): the new `vm-free-search` axis's row `dfa` carries a public deny
# bit (PCREC_NO_VM_FREE_SEARCH 59), 3 checks (macro/bit, cli flag, tuning.md heading).
# 326 -> 329 ([ENG-ABS-CARET] U-A4, lane caretua4, 2026-12-27): the new `scan-choice` axis's row `ordinary` carries a public
# deny bit (PCREC_NO_ONE_PASS_CARET 60), the same 3 checks.
# 329 -> 335 (lane walkerc, 2026-12-31): x22 `--harness=no-walker-loops`, one key on the new
# axis `walker-loops`, the same 6 checks as x21's.
# 335 -> 341 (lane walkfix, 2027-01-02): x23 `--harness=no-walker-switch`, one key on the new
# axis `walker-switch`, the same 6 checks.
AXES_PIN=341
if [ "$axesn" -ne "$AXES_PIN" ]; then
    if grep -q "^checks failed: 0" "$AXESOUT"; then
        echo "registry: axes_registry_check COVERAGE CHANGED — $axesn passing checks, expected $AXES_PIN." >&2
        echo "registry:   if you added or removed axes/checks on purpose, update this number" >&2
        echo "registry:   in the same commit; if not, coverage was removed" >&2
    else
        axesnf="$(sed -n 's/^checks failed: //p' "$AXESOUT" | tail -1)"
        echo "registry: axes_registry_check shows $axesn passing checks ($AXES_PIN expected; ${axesnf:-?} failed," >&2
        echo "registry:   so a lower count is expected here). Fix the failures first; then this" >&2
        echo "registry:   number must return to $AXES_PIN — if it does not, coverage was removed too" >&2
    fi
    rc=1
fi

# ---- [DEC-FALLBACK] B7: the fallback axes' listed order and kind -----------
#
# `engine-route` lists in the ATTRIBUTION WALK's order (dec_fallback.md §6.2;
# tuning.md §2.17's precedence sentence) and the five fallback axes are
# `kind=list`. The literal order below is the spec sentence's, written here and
# not read off the dump, so a table edit that reorders the listing fails.
fbsel="$("$TIMEOUT_BIN" 60 "$PCREC" --list-axes | awk -F'\t' '$1=="engine-route"{printf "%s%s", (n++?",":""), $3}')"
fbwant="forced,declined-lookaround-dfa,declined-nullable-default,declined-nullable,collapsed-prefilter,overflowed-dfa,overflowed-prefilter,size-cap-retry,selected"
if [ "$fbsel" != "$fbwant" ]; then
    echo "registry: engine-route lists '$fbsel', want the attribution order '$fbwant'" >&2
    rc=1
fi
for fbax in engine-route size-term prefilter-lang fallback prefilter-admit; do
    fbbad="$("$TIMEOUT_BIN" 60 "$PCREC" --list-axes | awk -F'\t' -v a="$fbax" '$1==a && $4!="list"{n++} END{print n+0}')"
    if [ "$fbbad" -ne 0 ]; then
        echo "registry: axis $fbax lists $fbbad row(s) whose kind is not 'list' (B7)" >&2
        rc=1
    fi
done
echo "registry: [DEC-FALLBACK] B7 listed order + kind checked"

# ---- [LIM-1]: the numeric-limits table's own check (D90) -------------------
#
# The SIXTH TSV surface's own independent-side check: `pcrec --list-limits`
# read against docs/spec/limits.md §3/§8 (forward) and against the TREE, for
# a bare policy-shaped #define/enum member outside src/core/limits.def, two
# files/populations the dump itself never opens.
LIMITSOUT="$WORKDIR/limits_registry.out"
PCREC="$PCREC" bash "$SCRIPT_DIR/limits_check.sh" 2>&1 | tee "$LIMITSOUT"
limitsrc=${PIPESTATUS[0]}
if [ "$limitsrc" -ne 0 ]; then
    rc=1
fi
# 24 checks: 1 (row count) + 20 (anchored-row doc checks, one per anchored
# row in the table — [LIM-2] N1's PCREC_MAX_AUTO_DFA_ELEMS row joined
# 2026-09-04 and this pin was missed at that landing; caught and re-pinned
# 2026-09-05 by the first full battery after) + 3 (the numeric-constant code
# sweep's three arms: the classifier, its population FLOOR, and its
# allowlist-REACH arm — 1 arm until [REVW.4] wave 4 inverted the filter per
# D107, and this pin was missed at THAT landing too, caught by the same
# suite one item later). Moves when a row's `anchor` field is
# added/removed, when the table gains/loses a row, or when part 3 gains an
# arm — update this number in the same commit.
#
# 24 -> 27 ([LIM-OVR], 2026-09-22): part 4, OVERRIDE HONESTY, added THREE
# new PASS lines — `[override-src]` (the raise_only_limits[] manifest check
# + the bespoke --warn-emit-bytes= site check) and `[override-honesty]`
# (the BUILD_D/FLAG_D cross-check, both directions, folded into one PASS
# line the way `[code]`'s dispositioning already is). THIS PIN WAS MISSED
# AT THAT LANDING TOO — same class as the two misses the paragraph above
# already names, caught here by lane `regred` (2026-09-22): `make test`'s
# registry section exited 1 with every check inside it, including
# limits_check itself, reporting `checks failed: 0` — this guard's own
# message never says `FAIL:`, so a log grepped for that string reads
# entirely green while the section is red. Read from a run (27), not
# predicted, per this guard's own standing rule.
#
# IT IS THE SECOND READER OF THE ROW COUNT AND IT NEVER SPELLS IT. The
# manifest inside limits_check.sh says 58; this guard says 27, because it
# counts PASS LINES — one of which is the row-count check itself and twenty
# of which are per-anchored-row. So a `grep` for the OLD ROW COUNT (which is
# how the D94 ritual finds readers) cannot reach this line, and a lane adding
# a limits.def row with an anchor will miss it exactly the way three lanes
# now have. The same class battriage_report.md named for EMITTED_BYTES
# manifests: a reader whose text never cites the number still moves with it.
#
# 27 -> 29 ([VAR], 2026-09-23): module `vars`' two new numeric limits
# (docs/spec/limits.md §3.6) added two rows to limits.def, each anchored,
# so this guard is the FOURTH reader to miss the shape its own comment
# just finished naming — caught here rather than by the D94 grep, exactly
# as predicted. Read from a run (29), not predicted, per this guard's own
# standing rule.
#
# 29 -> 31 ([FINDINGS] B1, 2026-09-27): two more anchored rows,
# PCREC_MAX_FIND_COUNT and PCREC_FIND_FLOOR_PPM (limits.md §3.7) — the FIFTH
# reader of this shape; caught by running the section, read from the run (31).
# 31 -> 33 ([FINDINGS] B2, 2026-09-27): PCREC_MAX_FIND_CHAIN and
# PCREC_MAX_FIND_BUNDLE_BYTES, two more anchored rows (limits.md §3.7).
# 33 -> 34 ([FINDINGS] B5, landed d604bee9, caught here by lane land85
# 2026-09-28 rather than at B5's own landing — the SIXTH reader to miss
# this shape): PCREC_MAX_FIND_CPFREQ_ROWS, one more anchored row
# (limits.md §3.7) — limits_check.sh's own manifest was ALSO missing this
# name (fixed in the same change; see that script's own EXPECT_NAMES).
# Read from a run (34), not predicted, per this guard's own standing rule.
# 34 -> 35 ([UCP] U1): PCREC_UCP_NARROW_MAX_INTERVALS, one more anchored row
# 35 -> 37 ([UCP] U2): PCREC_MAX_CTX_SETS and PCREC_MAX_CTX_ATOMS, two more
# anchored rows (limits.md §3.9), each one [doc] check. Measured: 37 PASS.
# (limits.md §3.8), read from a run.
# 37 -> 39 ([DD-10], lanes dd10/dd10fix): PCREC_MAX_GROUP_DEPTH gained the
# §3.10 anchor (dd10, the SEVENTH reader to miss this shape, caught by
# dd10fix) and PCREC_COMPILE_STACK_BUDGET is a new anchored row (§3.10).
# Read from a run (39).
# 39 -> 41 ([VLOOKBEHIND] stage 1, lane mttri): LA_LOOKBEHIND_BRANCH_MAX and
# LA_LOOKBEHIND_VAR_MAX, two new anchored rows (limits.md §3.11), each one
# [doc] check. Read from a run (41).
# 41 -> 43 ([UCP] U3, lane ucpu3b): PCREC_MAX_CHAR_STEP_SETS and PCREC_MAX_CHAR_STEP_ATOMS,
# two new anchored rows (limits.md §3.9¶3b/¶3c). Read from a run.
# 43 -> 42 (review r4 ucpu3 RULES-9, lane ucpu3fix): PCREC_UCP_NARROW_MAX_INTERVALS
# retired (every UCP set compiles; the knee routed nothing). Read from a run (42).
# 42 -> 44 ([COVER-CAP] stage 2, lane covs2a): PCREC_DEFAULT_WINDOW_SEARCH_WIDTH, a new
# anchored row (limits.md §3.12, one [doc] check), and part 4(b)'s second bespoke lever
# (--window-search-width=, one [override-src] check). Read from a run (44).
# 44 -> 45 ([CHECKERS] U3 step 3, lane u3s3): PCREC_MAX_LOOKAROUND_DFA_CELLS, a new
# anchored row (limits.md §3.3, one [doc] check); its raise-only lever rides the
# existing table checks. Read from a run (45).
# 45 -> 46 (K248, lane bugset3): PCREC_MAX_CODE_PAD_COLUMN, a new anchored row
# (limits.md §3.13, one [doc] check).
# 46 -> 47 (K271, lane k271): PCREC_MAX_ONE_PASS_WORK, a new anchored row (limits.md §3.3.3,
# one [doc] check). Read from a run (47).
# 47 -> 48 (ruling R-11, lane walkfix): PCREC_MAX_ATTEMPT_DFA_CELLS, a new anchored row
# (limits.md §8, one [doc] check); its raise-only lever rides the table checks.
limitsn="$(grep -c '^PASS: ' "$LIMITSOUT" || true)"
if [ "$limitsn" -ne 48 ]; then
    if grep -q "^checks failed: 0" "$LIMITSOUT"; then
        echo "registry: limits_check COVERAGE CHANGED — $limitsn passing checks, expected 48." >&2
        echo "registry:   if you added/removed a limits.def row, an anchor or a part-3 arm" >&2
        echo "registry:   on purpose, update this number in the same commit; if not," >&2
        echo "registry:   coverage was removed" >&2
    else
        limitsnf="$(sed -n 's/^checks failed: //p' "$LIMITSOUT" | tail -1)"
        echo "registry: limits_check shows $limitsn passing checks (48 expected; ${limitsnf:-?} failed," >&2
        echo "registry:   so a lower count is expected here). Fix the failures first; then this" >&2
        echo "registry:   number must return to 48 — if it does not, coverage was removed too" >&2
    fi
    rc=1
fi

# ---- [DD-11.1]/[DD-11.3]: the definitions table's structural check and
#      option-matrix self-oracle, D85's fifth registry surface -----------
#
# GRADUATED FROM STANDALONE (was run only via `bash tests/registry/
# run_definitions_tests.sh`, per this directory's own CLAUDE.md note,
# "until [DD-11.3] lands the standing self-oracle this check is a
# precursor to") now that [DD-11.3] exists. The structural check proves
# every definition parses to core-only vocabulary; the self-oracle proves
# it MATCHES the same strings as the construct it stands for (A==B, no
# external oracle needed) AND agrees with libpcre2 (A==C) — the two
# things the structural check's own header names as OUT OF SCOPE.
DEFOUT="$WORKDIR/definitions.out"
bash "$SCRIPT_DIR/run_definitions_tests.sh" 2>&1 | tee "$DEFOUT"
defrc=${PIPESTATUS[0]}
if [ "$defrc" -ne 0 ]; then
    rc=1
elif ! grep -q "^PASS: definitions: table_contract.md" "$DEFOUT"; then
    echo "registry: run_definitions_tests.sh ran but its own final PASS line" >&2
    echo "registry:   is missing — a deleted call would leave every other" >&2
    echo "registry:   line green" >&2
    rc=1
fi

ORACLEOUT="$WORKDIR/definitions_oracle.out"
bash "$SCRIPT_DIR/run_definitions_oracle.sh" 2>&1 | tee "$ORACLEOUT"
oraclerc=${PIPESTATUS[0]}
if [ "$oraclerc" -ne 0 ]; then
    rc=1
elif ! grep -qE "^definitions-oracle: [0-9]+ cells generated" "$ORACLEOUT"; then
    echo "registry: run_definitions_oracle.sh ran but its own population" >&2
    echo "registry:   line is missing or moved — the generator and this" >&2
    echo "registry:   needle move in the same change or not at all" >&2
    rc=1
fi
exit $rc

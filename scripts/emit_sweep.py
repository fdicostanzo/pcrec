#!/usr/bin/env python3
"""scripts/emit_sweep.py -- [BSWEEP] the COMMITTED emitter byte-neutrality
sweep.

WHY THIS EXISTS. Five wave-2 lanes (w2a, w2b, w2x, w2y, w2census) each
REBUILT this instrument from prose in their own scratchpads, and three of
them landed on THREE DIFFERENT composition-arm populations (30/72, 29/84,
32/96) for what the brief calls one mandatory arm. w2y traced the cause
(docs/dev/lanes/w2y_report.md S3.1/S3.2): the composition arm reaches
vm_splice's DELIVER block ONLY under --features all (both DELIVER-reaching
fixtures need module `recursion`, and a bare `--source FILE` passes no
features of its own), and the three argv streams likewise need
--features all or reach collapses to 1,500 of 3,938 corpus pattern lines
(the module-gated ~62%, invisible in a pass-count -- every backreference and
every lookbehind in the tree). "A mandatory arm whose reach depends on a
flag nobody wrote down can be silently empty." This script is that
instrument, built once, with its populations PINNED so a future lane
compares against a floor instead of re-deriving one from memory.

WHAT IT COMPARES. A REFERENCE pcrec (built from `git archive REF`, a
revision that never moves under you) against a WORKING pcrec (the tree's
own build, or an explicit --bin/second revision), across SIX streams, the
first four under --features all (and under `--extra`, below; a row whose own
`features` line names a module `all` leaves out, `bool-ops`, is compiled by
the argv streams with that line: OwnFeatures, [FEATURE-MIX]), plus two
optional families ([START-TABLE] C0, docs/design/start_table.md §3.2-§3.3):

  1. corpus argv, `.c` at the DEFAULT engine       (-p rx --features all)
  2. corpus argv, `.c` at --engine=vm               (forces the VM route)
  3. corpus argv, `--emit-ir` at --engine=vm         (the VM program listing;
     --emit-ir at the default engine REFUSES on every DFA-winning pattern --
     w2x S5 -- so this stream ALWAYS forces --engine=vm, independent of the
     .c streams' own engine choice for stream 1)
  4. composition: `--source FILE` over every `.rxt`/`.rxtin` under
     <tree>/tests/ (304 files at this writing) -- the ONLY route that
     reaches vm_splice's DELIVER block (gated on a->u.call.deliver,
     written exclusively by src/parse/rxt_compose.c; no corpus .rxt file
     declares an `export`, and no argv pattern can express one -- w2a S2).
  5. registry dumps: the seven `--list-*` surfaces, whole-file byte
     comparison ([REVW.4] wave 4). Streams 1-4 compare EMITTED ARTIFACTS and
     no `--list-*` surface appears in any of them, so a change that re-derives
     what `--list-axes` prints is invisible to all four -- see sweep_dumps'
     own comment. Always identity-required.
  6. facts: `--emit-facts=byte,utf8` over streams 1/2's patterns ([START-
     TABLE] C0). The facts listing's `used` column records which facts a
     predicate ASKED; it is the only stream that sees an ask that changes no
     emitted byte. Both encodings in one call, so `--extra` never reaches it.
     Identity-required.
  7. emit-ir-auto ([DEC-FALLBACK] B0 item 2, the B4 hard gate): `--emit-ir`
     at the DEFAULT engine, stdout + rc + stderr compared, refusals included
     (a DFA-winning pattern refuses the listing), at the base and at each of
     IR_AUTO_ARMS (`-fno-prefilter`, `-fprefilter`, `-fno-prefilter-
     collapse`). A TALLY stream: each side counts the listing's `prefilter`
     token (or `refused`) per pattern, held to per-token floors.
  8. stderr ([DEC-FALLBACK] B0 item 3): the full stderr and rc of the stream
     1 and 2 compiles, compared verbatim (notes, warnings, refusal text, the
     cap a refusal names). A TALLY stream: refusals per engine.

  VARIANTS (`--variant NAME|all|NAME=CFLAGS`, [DEC-FALLBACK] B0 item 1): both
  sides built from `git archive` with a limit variant's `-D` set (VARIANTS:
  plain, lowsize, lowdfa, lowboth, lowthr), the argv streams run once per
  base of `--bases` (default byte,utf8), and each (variant, base) cell held to
  VARIANT_PINS (reach, tag floors, thin-tag manifests). A variant's own
  plumbing is checked by VARIANT_WITNESSES (stamps only that variant's limits
  produce; plain produces none). `--trace` composes: each variant gets its own
  trace pair (`-DPCREC_CAND_TRACE` + the variant's set), compared with
  `--trace-order SLOT=ordered|set` per slot. `--emit-pins FILE` writes the
  measured cells (a measurement for a reviewed re-pin).

  ARMS (`--arms start`, or one arm via `--extra`). An arm is (BASE, FLAG): a
  base option set (`byte` = nothing, `utf8` = `-e utf8`) and the flag under
  test, both spliced into the argv by ONE function (`opt_argv`). Streams 1-2
  run at BASE+FLAG on both sides (identity required), AND each side counts
  the distinct patterns whose bytes (and whose start stamps) DIFFER from the
  same side's BASE compile. An arm that silently dropped its flag would be
  byte-identical to its base and pass identity, so identity alone cannot fail
  on the arm's own plumbing: the DIFFER count is held against a pinned FLOOR
  (DIFFER_PINS, from docs/design/start_table/deny_census.tsv and
  plain_arms.tsv), a MANIFEST names one pattern per arm that must differ, a
  few cells are an asserted EXACT 0 (`--harness=no-end-window` at utf8: W1's fact
  declines every multi-byte encoding), and a NULL arm (an empty flag) must
  read exactly 0 on every population.

  TRACE (`--trace`): both sides built with `-DPCREC_CAND_TRACE` (the
  `cflags` pass-through of build_from_rev), streams 1-2 compiled with stderr
  captured, every `CANDTRACE` record tagged with its pattern index and arm
  BY THIS SCRIPT, and each pattern-arm's records compared by
  scripts/trace_diff.py (declared-multiplicity filter, records-per-arm
  floor): the SET of records gates, the ORDERED sequence is printed as a
  diagnostic (`--trace-ordered` swaps them; C1's condition 2). The trace
  build's stdout must equal the default build's.

The corpus POPULATION (which patterns exist) is always read from the
WORKING side's tree (--tree, live by default, or the source extracted for
--tree-rev) via one canonical binary's own `--list-source` -- the same
--list-source-plus-escape-decode methodology
docs/dev/w1stage0_evidence/longprefix_sweep.py and
docs/dev/dialtrain_byteid_evidence/byteid_sweep.py both already use, so a
fourth independent re-derivation is not required. Pattern TEXT is then fed
to both binaries via argv directly (never a shell string -- a corpus
pattern can itself be operator syntax, and letting a shell interpret it is
a known trap this house has hit before).

REACH_FLOORS holds streams 1-3's floors by the run's extra options (the
default, `--engine=vm`, `--engine=dfa`); options with no row there get no
floor of their own: a loud line with the measured reach, red below half the corpus.

PINS. Reach and composition-population expectations are FLOORS, not
equality pins (D110's shape, `tests/core/alloc_check.c`'s own precedent for
this project) -- see the PINS dict below for the reasoning on why a small
margin (not D110's "half the measured value") is the right shape for THIS
population.

SELF-CHECK. Builds two INDEPENDENT binaries from the SAME revision (two
separate `git archive` extractions and `make` invocations, catching a
build-nondeterminism confound as a bonus) and runs the whole sweep between
them -- must come back all-identical at full reach before a real ref-vs-tree
run is trusted (w2x S5: "the instrument was validated before it was
trusted"). Runs automatically first unless --no-self-check.

--only-emit-ir-reach: for a render-path customer (DD-8, [EMIT-VERB]) whose
--emit-ir listing is EXPECTED to move, report reach only on stream 3 and
require full byte identity on streams 1/2/4.

USAGE
  python3 scripts/emit_sweep.py --ref REV [options]

  # self-check only (no real comparison), against the live tree's own build:
  python3 scripts/emit_sweep.py --ref HEAD --bin build/pcrec --no-real-run

  # ref REV vs the live working tree's own build/pcrec (the common case: a
  # lane comparing its own edits against its own branch point):
  python3 scripts/emit_sweep.py --ref <branch-point-sha>

  # ref REV1 vs a DIFFERENT historical revision REV2, touching no live
  # build/ directory anywhere (both sides built from `git archive` into
  # scratch) -- what this lane's own validation #2 uses:
  python3 scripts/emit_sweep.py --ref REV1 --tree-rev REV2

OPTIONS
  --ref REV            git revision to build as the reference (anything
                        `git archive` accepts). Required unless --ref-bin.
  --ref-bin PATH        skip building; use this pre-built pcrec as the
                        reference (no source tree needed -- the corpus is
                        always drawn from the WORKING side).
  --bin PATH            the working-tree pcrec binary to compare (default:
                        <tree>/build/pcrec). Mutually exclusive with
                        --tree-rev.
  --tree-rev REV        instead of --bin, archive+build the WORKING side
                        from this revision too (same mechanism as --ref) --
                        and draw the corpus/composition file set from ITS
                        extracted tests/ directory rather than the live
                        --tree. Lets two arbitrary historical revisions be
                        compared with no live build/ directory touched.
  --tree DIR            repo root for the corpus/composition file set when
                        --tree-rev is not given (default: this script's own
                        repo root, inferred from its path). READ ONLY --
                        this tool never writes there.
  --out DIR             scratch/output directory for archived sources,
                        scratch builds, per-run composition trees, and the
                        TSV/log report (default: <tree>/build-emitsweep,
                        gitignored, same shape as build-ubsan/ etc).
  --jobs N              parallel pcrec invocations for the argv streams
                        (default: min(8, os.cpu_count())).
  --no-self-check        skip the ref-vs-ref self-check (NOT recommended --
                        see the header above).
  --no-real-run          run only the self-check, skip the real ref-vs-tree
                        comparison (useful for validating the instrument
                        alone).
  --only-emit-ir-reach   report reach only on the --emit-ir stream; require
                        full byte identity on the other three (for a
                        render-path-only change).
  --keep                 keep scratch trees/artifacts after the run
                        (default: cleaned up on exit).
  --timeout SECONDS      per-invocation timeout (default 30, D45's shape).
  --streams LIST         comma list of the six streams to run (default all:
                        c-default,c-vm,emit-ir,composition,dumps,facts).
                        A floor of a stream not run is not applied.
  --extra=ARGS           repeatable; shell-split and appended to streams 1-4
                        on BOTH sides, before the pattern. With --extra the
                        run is ONE ARM: streams 1-2 also count DIFFER against
                        --extra-base, and fail unless DIFFER_PINS has a floor
                        for it (--no-differ-floor to waive, loudly).
  --extra-base=ARGS      the arm's base (default nothing; `-e utf8` is the
                        utf8 base), also on every stream.
  --arms start           every DIFFER_PINS arm (the start-family deny arms at
                        byte and utf8, plain `-e utf8`, `-i`, `-fmemfn-simd=x86-64`,
                        `-fcomments` ([SWEEPARM]: S981/S982), the null arm),
                        streams 1-2, over the DISTINCT patterns. Exclusive
                        with --extra.
  --arms-ref-predates FLAG
                        repeatable, with --arms start: REF predates FLAG (it
                        refuses the option), so every table arm of FLAG is
                        SKIPPED and named on one `arms: REF predates` line
                        with its count; a FLAG naming no table arm fails the
                        run (a stale declaration). The flag's own cells are
                        then a one-binary run's (lane partdfix).
  --patterns-file FILE   constructed witnesses (one per line, --list-source
                        escapes \\t \\n \\r \\\\ \\xNN; `#` and blank lines
                        skipped) ADDED to streams 1-3, 6, the arms and the
                        trace. Repeatable.
  --no-corpus            drop the corpus (and the composition files): the
                        population is the patterns files alone. Floors are
                        then NOT applied (said so); identity, manifests in
                        the population, asserted zeros and the null arm are.
  --every K              keep every K-th distinct pattern (sorted, as
                        deny_census.py --every does) for the arms and the
                        trace: a sample; floors not applied.
  --trace                the trace family (above). Needs --tree-rev, or
                        --trace-bin (and optionally --trace-ref-bin).
  --trace-declared FILE  the commit's declared-multiplicity file for
                        trace_diff.py (sites whose records may be added).
  --trace-ordered        gate on the ORDERED compare instead. The default
                        gate is the SET compare (order and ask multiplicity
                        ignored; trace_diff.py --unordered): [START-TABLE]
                        C1's condition 2, from C0's experiment (a reader
                        asking once more false-alarms the ordered compare and
                        no plant escaped the set one). The compare that does
                        not gate is printed too, as a diagnostic.
  --build-cflags=FLAGS   CFLAGS for every build this run makes (default: the
                        tree's own Makefile default).
  --variant V            repeatable: a VARIANTS name, `all`, or NAME=CFLAGS
                        (ad hoc: no witnesses, no pins). Needs --ref and
                        --tree-rev. Composition is not run per variant.
  --bases LIST           the bases each variant runs at (default byte,utf8);
                        facts and dumps run at the first only.
  --no-variant-floor     a variant cell without VARIANT_PINS is reported, not
                        failed (a measurement run).
  --emit-pins FILE       write the measured VARIANT_PINS cells and per-variant
                        trace record counts as python source.
  --trace-order S=M      repeatable: trace_diff's per-slot compare mode
                        (`fallback=ordered` for refactor B).
  --data KIND OLD NEW    [KNOW-SRC] the DATA-MOVER CENSUS (see the data
                        mode's section below): the sides differ only by a
                        data argument (KIND analysis: two bundle files under
                        one -DPCREC_KS_TRACE --bin; KIND limits: NAME=VALUE,
                        two -D builds of --ref, default HEAD). Streams 1, 2
                        (+ their stderr) at --bases, and 4. --ref is not
                        needed. Writes --movers FILE (default
                        OUT/movers_KIND.tsv).
  --expect-movers FILE   with --data: a hand-made movers list the census
                        must reproduce exactly (stream, base, pattern
                        [, attribution]).

  --movers-out FILE      write every mover/asymmetric key of the run's streams
                        (stream, class, key), one per line; the report
                        prints five per stream (span_arms E1's identity
                        gate compares the list with its census).
  --list-ident-arms REFREV  print the record-first identity gate's DECLARED arm
                        set (IDENT_*, [VMREC] step (a), D182) as NAME<TAB>args
                        rows for a job script; runs nothing else.
  --ident-arm NAME       this run is that arm; an IDENT_EXEMPT arm (no
                        composition stream, so no DELIVER witness) prints
                        its exemption and reason instead of skipping silently.

  When the two sides are the SAME binary (realpath), every argv compile runs
  once and is mirrored: identity is trivial and said so, and the run is a
  measurement (reach, DIFFER counts, trace records) at half the cost.

EXIT STATUS: 0 if every stream is clean against its floor/identity
requirement and the DELIVER witness holds; 1 otherwise. Report is printed
to stdout; a full per-row TSV per stream is written under --out.
"""
import argparse
import collections
import concurrent.futures
import threading
import hashlib
import os
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import tempfile
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../tests/lib")); import pcrec_tmproot  # roots tempfile + TMPDIR under scripts/tmpdir.sh, never /tmp
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
# `python3 -I` drops the script's own directory from sys.path; the sibling
# import of trace_diff below needs it (same house pattern as cls_identity.py).
sys.path.insert(0, SCRIPT_DIR)
sys.path.insert(0, os.path.join(os.path.dirname(SCRIPT_DIR), "tests", "memfn"))
import target_text  # noqa: E402
DEFAULT_TREE = os.path.dirname(SCRIPT_DIR)

# ---------------------------------------------------------------------------
# PINS -- measured at this lane's branch point (7ee40500, 2026-09-19),
# --features all, full corpus (211 .rxt files, 93 .rxtin files, 304 total),
# `python3 scripts/emit_sweep.py --ref-bin build/pcrec --bin build/pcrec
# --no-self-check` (ref==tree, so movers=0/asymmetric=0 is the correctness
# check on the instrument itself; the numbers below are its reach/population
# report). See docs/dev/lanes/bsweep_report.md for the full transcript and
# the reconciliation against w2a/w2b/w2x/w2y's own four different prose-
# rebuilt numbers.
#
# FLOORS, not equality (D110's shape) -- but with a MUCH SMALLER margin than
# D110's "half the measured value". D110's alloc_check.c populations are
# ALLOCATION COUNTS that a legitimate byte-neutral refactor genuinely moves
# (the cited instance: 158 -> 162 under one fragment-retirement change that
# altered nothing observable) -- "half" was chosen because that population
# has no reason to be monotone. THIS population is different in kind: it is
# "how many corpus patterns compile" and "how many composition files
# produce", both of which are expected to be MONOTONE NON-DECREASING under
# ordinary work (the corpus only grows; a construct that used to compile
# essentially never stops compiling, and on the rare deliberate occasion it
# does -- a bug fix that turns a miscompile into a clean refusal -- that is
# a deliberate, reviewed event that re-pins this file, not silent drift).
# A "half" floor here would be dangerously loose: the actual failure mode
# this tool exists to catch (a missing --features all) drops argv reach to
# 1,500 of 3,938 and the --emit-ir stream's own default-engine mistake drops
# it to 1,754 of 3,938 -- both comfortably BELOW half of 3,517/3,518, so a
# half floor would still catch them, but only by a margin of a few hundred
# rows on a corpus of thousands, and it would blunt the tool against a much
# smaller regression (a handful of newly-refusing patterns) that a half
# floor has no hope of noticing. So: measured value minus roughly 10%,
# rounded down to a clean number -- comfortably above ordinary day-to-day
# noise (a handful of rows), comfortably below the two known failure modes
# (which lose 45-62% of reach), and tight enough to flag a real, smaller
# collapse the way D110's own floors could not for THIS shape of count.
PINS = {
    # [REVW.4] the dumps stream: all seven registry surfaces must ANSWER on
    # both sides. A surface that starts refusing collapses this to 6 and fails
    # here rather than silently shrinking the comparison.
    "dump_surfaces_floor": 7,
    # total .rxt + .rxtin files under tests/ (the composition population).
    # RE-PINNED at [START-TABLE] C0 (lane stc0, 2026-10-06, main 73f66ba9;
    # one-binary measurement run, all six streams): the corpus had grown from
    # 304 files / 3,938 rows / 3,517 reach to the values below, and every
    # floor here had fallen ~15% behind it. Same margin as the originals
    # (~1% on the argv axes, zero slack on producing files).
    # RE-PINNED at [DEC-FALLBACK] B1 (lane decfbB1, 2026-10-08, B0 tip
    # 6794d272 + B1; one-tree measurement run, all streams): the corpus had
    # grown to 373 files / 5,423 rows, and the argv/reach floors were ~15%
    # behind it again. Same margins as C0's re-pin.
    "composition_files_floor": 365,       # measured 373 (was 360 / 369 at C0)
    # corpus pattern/pattern-esc rows found by --list-source over tests/**/*.rxt.
    "argv_population_floor": 8060,        # measured 8,145 (was 5,423)
    # (The reach floors of streams 1-3 are REACH_FLOORS below, one row per
    # engine; the facts stream takes no --extra, so its floor is here.)
    # [START-TABLE] C0 stream 6 (--emit-facts=byte,utf8): fewer than stream 1
    # because both encodings must compile (a byte-only pattern refuses).
    "reach_facts_floor": 7410,            # measured 7,493 (was 4,932)
    # composition files that produce >=1 artifact on both sides. Measured
    # 32 producing / 96 artifacts, matching w2y_report.md's own recorded
    # figure EXACTLY (also claimed at --features all) -- resolved after an
    # r1 fix found this tool's OWN first cut undercounting by exactly these
    # two files, for two independent, now-identified reasons (see
    # docs/dev/lanes/bsweep_report.md S1.4 for the full diagnosis and the
    # reconciliation against all five prior lanes' figures):
    #   (1) `sweep_composition` originally gated the whole per-file byte
    #       comparison on `rc == 0`, so `compose_encoding_clash.rxtin` --
    #       a fixture that DELIBERATELY declares one target that compiles
    #       (`ok`) and one that a later definition's encoding conflict
    #       correctly refuses (`clash`) -- was skipped entirely, even
    #       though `ok.c`/`ok.h` were genuinely on disk (`--source` writes
    #       each target in file order and stops on the first failure).
    #       Fixed: compare whenever both sides agree on rc AND on the
    #       artifact name set, never gated on rc==0 alone.
    #   (2) `bench_altwide_0_2.rxtin` (11 targets / 22 artifacts, the
    #       single largest composition file) TIMED OUT under this arm's
    #       own full argv-stream concurrency (12 jobs at a 30s budget) --
    #       a contention artifact of the SWEEP's own parallelism, not a
    #       corpus fact. Fixed: `--comp-timeout`/`--comp-jobs`, more
    #       generous and less concurrent than the argv streams by default.
    # Floor sits AT the measured value with ZERO slack: w2y measured the
    # known --features regression costing exactly 3 of these files
    # (32 -> 29), so this one axis needs maximum sensitivity, not a
    # margin -- any drop at all is worth flagging.
    # 38 -> 37 ([START-LANDING] SL2, lane sltri 2026-10-10): slbuild gave
    # tests/uprops/size_ladder_prefilter_drop.rxt a second `pattern` block
    # (the PF-DROP rung's new witness `(\p{Xwd})x`), and a file with two
    # blocks and no `target` line is a definitions library that builds
    # nothing, where the one-block file built itself (2 artifacts). Main's
    # tree measures 38 with this file and 37 without it; no other file moved.
    "composition_producing_floor": 40,    # 39 -> 40 (esfloor: 9d3f6fb0b U3 merge, tests/rxtsource/fixtures/deliver_zerocall.rxtin, +1 producing / +4 artifacts, see COMPOSITION_EXTRA_PINS). 37 -> 39 (r198 PINS-3): size_decline_nfa.rxt/size_decline_dfa.rxt added 2 producing files; measured 39 on the plain, -e utf8 and vm arms. Was: measured 37 at SL2 (38 at C0 and at B1, was 32)
    "composition_artifacts_floor": 94,    # 90 -> 94 (esfloor, same fixture). 86 -> 90 (r198 PINS-3, same 2 files; plain arm measured 90). 100 -> 86 (2026-10-29, [SWEEP-COMP-FLOOR]): F7, a file build with a refused
                                           # target writes nothing, so the plain arm measures 86 (kit job 622, lands3).
                                           # was: measured 108 at C0 and at B1 (was 88 / 96); an 8-artifact
                                           # margin (one file's worth, at
                                           # this corpus's measured 3.0
                                           # artifacts/producing-file
                                           # average) below the measured
                                           # value -- "artifact" counts
                                           # every .c and .h file written
                                           # into a per-file output
                                           # directory
}

# THE REACH FLOORS OF STREAMS 1-3 (rows where BOTH sides compile), ONE TABLE
# keyed by the run's extra options (--extra-base then --extra). A run whose
# options have no row here has no floor of its own, is told so, and is red below
# half of argv_population_floor; it never borrows another row's (a
# `--engine=dfa` run has no DFA form for some patterns and read RED against the
# default's floor with 0 movers). Each floor is the measured value less ~1%.
REACH_FLOORS = {
    # measured 7,475 / 7,475 / 7,499 (8,145 patterns, 2026-12-22; was 4,972)
    (): {"c-default": 7400, "c-vm": 7400, "emit-ir-vm": 7420},
    # streams 1-3 all run the VM here (the flag given twice is accepted), the
    # argv of the default row's c-vm stream: its measured 7,475
    ("--engine=vm",): {"c-default": 7400, "c-vm": 7400, "emit-ir-vm": 7420},
    # measured 4,818 and 4,826 (one binary, two corpora, 2026-12-22)
    ("--engine=dfa",): {"c-default": 4770},
}
# streams a row's options cannot run: under `--engine=dfa` c-vm passes
# `--engine=vm --engine=dfa`, the last wins, so it is c-default over again and
# compares no VM artifact (r285 TOOL-12); emit-ir compiles nothing and the
# DELIVER fixtures do not build.
REACH_DROPS = {("--engine=dfa",): ("c-vm", "emit-ir", "composition")}


ARGV_REACH_STREAMS = ("c-default", "c-vm", "emit-ir-vm")


def reach_of(run_extra, streams):
    """(the run's reach floors by stream or None when its options declare
    none, streams to run, streams dropped)."""
    floors = REACH_FLOORS.get(tuple(run_extra))
    drops = REACH_DROPS.get(tuple(run_extra), ())
    return (floors, [s for s in streams if s not in drops],
            [s for s in streams if s in drops])


DELIVER_FIXTURES = ("compose_delivers.rxtin", "deliver_forms.rxtin")

# The DELIVER-block witness. vm_splice's DELIVER loop (src/gen/emit_vm.c,
# the `for (int j = 0; j < dl.n; j++)` block) carries its own
# "DELIVER: keep the callee's exported span..." role text ONLY into the
# vm_ev() event stream that backs --emit-ir's listing -- and --emit-ir
# cannot be combined with --source (the CLI refuses composing any query
# with a compile mode), so there is no textual comment marker reaching the
# .c files this arm actually produces. Confirmed by direct inspection
# (this lane, 2026-09-19): the block's *code* shape is instead two adjacent
# `<PREFIX>_SET(<PREFIX>_GROUP<A>_..., slot_values[<PREFIX>_GROUP<B>_...]);`
# statements (START then END) copying a DIFFERENT group number's span into
# this one's -- ordinary backtrack-restore code only ever copies a group's
# OWN prior value back into itself (same group number both sides), because
# the callee and caller of a composed call never share a group number. This
# was verified against both fixtures below (sitecall.c/selfcall.c/flatcall.c
# and compose_delivers.rxtin's user.c each carry exactly this shape;
# plaincall.c -- the same file's non-delivering fourth call form -- carries
# NO capture-slot SET calls at all, the cleanest possible negative control).
# Corroborating, not load-bearing on its own: the load-bearing protection is
# the whole-artifact byte-identity comparison every composition file
# already gets, which necessarily covers these bytes whenever they exist.
DELIVER_RE = re.compile(
    r"(\w+)_SET\(\1_SLOT_GROUP(\d+)_START,\s*slot_values\[\1_SLOT_GROUP(\d+)_START\]\);"
    r"\s*\n\s*\1_SET\(\1_SLOT_GROUP\2_END,\s*slot_values\[\1_SLOT_GROUP\3_END\]\);"
)


def deliver_witness(text):
    for m in DELIVER_RE.finditer(text):
        if m.group(2) != m.group(3):
            return True
    return False


# ---------------------------------------------------------------------------
# THE ARMS ([START-TABLE] C0; docs/design/start_table.md §3.3 items 2 and 4).
#
# The bases an arm's flag is applied on top of. `utf8` reaches the compiler
# through the same opt_argv splice as every flag, so an arm table whose
# utf8 base silently dropped `-e utf8` measures the BYTE delta against the
# BYTE base; the cells that catch that BY DESIGN are the asserted zeros
# (byte reads 288 there) and the plain `-e utf8` arm's own floors.
ARM_BASES = {"byte": (), "utf8": ("-e", "utf8")}

# (base, flag, stream) -> (bytes_floor, stamp_floor, manifest). The DIFFER
# count is over DISTINCT corpus patterns (deny_census.py's population, so the
# two instruments count the same set), per side: patterns that compile under
# both BASE and BASE+FLAG and whose emitted bytes differ (bytes_floor), and of
# those, how many moved a start-family stamp (stamp_floor; start_keys_moved
# below). The manifest is one named pattern that must differ on each side
# (the shortest mover in deny_movers.tsv; for the plain arms `a`, and for
# -fno-length-prune `(a)*b`, the shortest corpus mover found by probing): a floor answers "did a lot stop
# moving", the manifest "did THIS one" (learnings §3: exact counts disarm
# themselves; a manifest names an irreplaceable row). A (0, 0, None) cell is
# a flag that does not act on that route (offset-skip has no VM arm): its
# only check is identity, and it is listed so the population is complete.
# Floors sit AT the measured value: the arms run at a no-mover commit with
# one corpus on both sides, so a count below it is a corpus change, which is
# a reviewed re-pin (PINS' own argument), or a plumbing loss.
#
# Measured: deny_census.tsv / plain_arms.tsv at main 4743ebb5 (start_table.md
# §3.4 and §3.3 item 2); -fno-length-prune from the full-corpus gate run on
# ubuntubudu 2026-10-06 (docs/design/start_table/heavy_linux_2026-10-06/
# arms.tsv; the earlier 1-in-10 sample floors were lower bounds).
# REVEND RE-PIN (lane sweepfloor, 2026-10-10): [OPT-REVEND] L2 (7388f1c0, abi
# 73) routes end-pinned patterns to rev-end, whose END_WINDOW reads "none",
# so the end-window / req-run / run-prefilter / req-handoff axes stop
# differing on them. Measured a15fb77b (pre) -> 7388f1c0 and main a2f66450:
# byte run-prefilter 138->127, end-window 362->272, req-run stamp 311->296,
# req-handoff 167->163; utf8 req-handoff 290->275, req-run stamp 309->294;
# every pattern that left is end-pinned and rev-end at 7388f1c0, none at
# a15fb77b (docs/dev/lanes/sweepfloor_report.md). Cells marked "REVEND
# re-pin" below carry the new floor; the byte end-window manifest `$` is now
# rev-end (no longer differs), `^$` is the shortest remaining mover.
# L1 RE-PIN (lane l1tri, 2026-10-11): [REQ-HANDOFF-L1] lets the handoff ride
# the one-byte REQ_BYTE landmark, so denying the RUN no longer drops it:
# req-run stamp byte 296->208 / utf8 294->79, EVERY leaver REQ_HANDOFF K->none
# at main 677762be and K under the deny at L1 (88 byte / 215 utf8, 0 joiners);
# req-handoff byte 163->339 / utf8 275->519 (stamp 517), base a strict subset.
# Measured against a 677762be build per pattern (l1tri_report.md). Other cells'
# floors sit below their measured values (corpus growth) and are untouched.
# S3 RE-PIN (lane s3fix600, job 600, 2026-10-23): D172 S3 routes every fixed-
# width window to `cover` by default (RX_DFA_SCAN "cover": no scan, so no
# start-family mechanism for a flag to move), so those patterns stop differing
# on the start-family arms. MEASURED at the S3 tree (ba6ebf720, one binary, the
# job's own sweep), and the cause measured per pattern by
# docs/dev/lanes/s3_evidence/armcause.py: on every re-pinned cell each pattern
# that left (differs under the cover row's deny --memfn=no-window-search, not by
# default) is a default-cover artifact, and none joined (DIFFER and STAMP
# both). Floors are pinned AT the measured value; a manifest that became cover
# is re-chosen from the arm's non-cover movers (the original's form where one
# was listed). Cells marked "S3 re-pin" below name the old value.
# U4d-iv RE-PIN (lane capu4d6, 2026-12-30): a pattern whose groups are all at
# fixed places is searched by the DFA alone (tuning.md 2.63), and then often by
# a form that reads no such step (rev-end, cover). MEASURED per pattern by
# docs/dev/lanes/capu4d6_evidence/armloss.py: byte end-window 253 by default and
# 288 with -fno-vm-free-search on both sides, the 35 between them all
# RX_VM_SEARCH "dfa", none joined. The witnesses `(ABC)` and `(\b)x` left
# their arms the same way.
DIFFER_PINS = {
    # plain arms: the encoding and caseless populations (§3.3 item 2)
    ("byte", "-e utf8", "c-default"): (3188, 674, b"a"),
    ("byte", "-e utf8", "c-vm"): (3189, 341, b"a"),
    ("byte", "-i", "c-default"): (3221, 1752, b"a"),
    ("byte", "-i", "c-vm"): (3222, 1567, b"a"),
    ("utf8", "-i", "c-default"): (3229, 1775, b"a"),
    ("utf8", "-i", "c-vm"): (3230, 1605, b"a"),
    # the start-family deny/force arms (§3.4's table), byte base
    ("byte", "-fno-offset-skip", "c-default"): (328, 328, b"ab+"),    # S3 re-pin (was 513/513, b"ab")
    ("byte", "-fno-offset-skip", "c-vm"): (0, 0, None),
    ("byte", "-fno-run-prefilter", "c-default"): (54, 54, b"(abc)+"),    # U4d-iv: manifest was b"(ABC)"; S3 re-pin (was 127/127, b"fi"); was 132: REVEND re-pin, header
    ("byte", "-fno-run-prefilter", "c-vm"): (0, 0, None),
    ("byte", "-fno-start-set", "c-default"): (136, 136, b"(a)\\1"),    # U4d-iv: manifest was b"(\\b)x"; S3 re-pin (manifest was b"\\Bx")
    ("byte", "-fno-start-set", "c-vm"): (2327, 2327, b"."),
    ("byte", "--harness=no-start-pinned", "c-default"): (183, 183, b".*"),
    ("byte", "--harness=no-start-pinned", "c-vm"): (0, 0, None),
    ("byte", "-fno-req-handoff", "c-default"): (226, 226, b"ab?c"),    # S3 re-pin (was 339/339, b"SS"); was 163: L1 re-pin, header
    ("byte", "-fno-req-handoff", "c-vm"): (0, 0, None),
    ("byte", "-fno-hyb-reseed", "c-default"): (357, 357, b"a*+a"),    # U3 flip re-pin 2026-12-15 (was 403/403): 413 lookaround patterns left VM hybrid for DFA, deny -fno-long-lookaround-dfa restores 413/413 (u3floor_report.md)
    ("byte", "-fno-hyb-reseed", "c-vm"): (0, 0, None),
    ("byte", "--harness=no-vm-anchor-bound", "c-default"): (337, 337, b"^(a)"),
    ("byte", "--harness=no-vm-anchor-bound", "c-vm"): (488, 488, b"^"),
    ("byte", "--harness=no-end-window", "c-default"): (253, 253, b"^$"),    # U4d-iv re-pin 2026-12-30 (was 272), header; was 288, b"$": REVEND re-pin, header
    ("byte", "--harness=no-end-window", "c-vm"): (288, 288, b"$"),
    ("byte", "-fno-req-byte", "c-default"): (2639, 2043, b"$"),
    ("byte", "-fno-req-byte", "c-vm"): (3222, 2043, b"$"),
    ("byte", "-fno-req-run", "c-default"): (530, 102, b"SS"),    # S3 re-pin (stamp was 208); stamp was 296: L1 re-pin (301 before REVEND), header
    ("byte", "-fno-req-run", "c-vm"): (530, 17, b"SS"),
    ("byte", "-fno-req-run-fold", "c-default"): (48, 26, b"(?i)abc"),    # S3 re-pin (stamp was 32)
    ("byte", "-fno-req-run-fold", "c-vm"): (48, 17, b"(?i)abc"),
    ("byte", "-fprefilter-collapse", "c-default"): (213, 212, b"(a){3}"),
    ("byte", "-fprefilter-collapse", "c-vm"): (0, 0, None),
    ("byte", "--harness=no-length-prune", "c-default"): (449, 112, b"(a)*b"),
    ("byte", "--harness=no-length-prune", "c-vm"): (678, 0, b"(a)*b"),
    # the two non-start-family flags, the ONLY floors that let a SIMD-on or a
    # comments-on zero-mover sweep run ([SWEEPARM]): neither moves a start stamp
    # (stamp floor 0). MEASURED, not estimated, at lane/memfn-fd 39f13e397 (main
    # 063b4a4b4 + docs, no code differs): `--extra=-fmemfn-simd` /
    # `--extra=-fcomments`, one binary, streams c-default,c-vm, 4,624 distinct
    # patterns. -fmemfn-simd renders a guarded helper only on a few forms
    # (`(?i)cat` is the shortest); -fcomments adds the artifact's prose to
    # EVERY compiled pattern, so its floor is "nearly all" and the manifest `a`
    # (its commentary diff is the orientation + legend blocks) is the witness.
    # code review r2 R2-3 (lane s3pair): S3's lowering to 9/10 was measured before the C1
    # build restored the caseless runs' SIMD rows (B-fn); job 606's sweep_start read 22/15 at
    # the C1 tip, which the PAIR widening leaves unchanged (B-pair's text is the same at both
    # layers), so the cell is pinned back AT the measure. Its members against main are named
    # by s3_evidence/simd_members.py (s3_report.md §8.8): a JUDGED trade, SIMD off by default
    # and a SIMD-on loss the SIMD thread's finding (window_site.md §6).
    # [XARCH-DEV] U3 (lane u3tgt, 2026-11-08): the arm names its CPU target, family
    # explicit, so the cells read the same on every host (bare -fmemfn-simd is the
    # HOST family's default list: an arm64 host renders no vrun row). x86-64 is what
    # bare -fmemfn-simd was on this box; it renders vrun@w16 (the w32 level is
    # x86-64-v3's). The arm sets each target's fixed text aside (target_aside), so
    # a mover is a pattern a kit SIMD row serves. Floors carried, re-measured by job
    # u3tgt-sweep-simd (STATE AT HANDOFF in docs/dev/lanes/u3tgt_report.md).
    ("byte", "-fmemfn-simd=x86-64", "c-default"): (22, 0, b"((?i:abc))"),    # r2 re-pin (S3: 9; main: 20, b"(?i)cat")
    ("byte", "-fmemfn-simd=x86-64", "c-vm"): (19, 0, b"(?i)cat"),
    ("byte", "-fcomments", "c-default"): (4243, 0, b"a"),
    ("byte", "-fcomments", "c-vm"): (4244, 0, b"a"),
    # the same arms, utf8 base
    ("utf8", "-fno-offset-skip", "c-default"): (376, 376, b"ab+"),    # S3 re-pin (was 604/604, b"SS")
    ("utf8", "-fno-offset-skip", "c-vm"): (0, 0, None),
    ("utf8", "-fno-run-prefilter", "c-default"): (2, 2, b"frank|fred"),    # S3 re-pin (was 3/3, b"aa(?i:a)")
    ("utf8", "-fno-run-prefilter", "c-vm"): (0, 0, None),
    ("utf8", "-fno-start-set", "c-default"): (127, 127, b"(a)\\1"),    # U4d-iv: manifest was b"(\\b)x"; S3 re-pin (manifest was b"\\Bx")
    ("utf8", "-fno-start-set", "c-vm"): (2352, 2352, b"."),
    ("utf8", "--harness=no-start-pinned", "c-default"): (183, 183, b".*"),
    ("utf8", "--harness=no-start-pinned", "c-vm"): (0, 0, None),
    ("utf8", "-fno-req-handoff", "c-default"): (349, 347, b"ab?c"),    # S3 re-pin (was 519/517, b"123"); was 275: L1 re-pin (280 before REVEND), header
    ("utf8", "-fno-req-handoff", "c-vm"): (0, 0, None),
    ("utf8", "-fno-hyb-reseed", "c-default"): (355, 355, b"a*+a"),    # U3 flip re-pin 2026-12-15 (was 420/420): 427 movers, deny restores 427/427 (u3floor_report.md)
    ("utf8", "-fno-hyb-reseed", "c-vm"): (0, 0, None),
    ("utf8", "--harness=no-vm-anchor-bound", "c-default"): (337, 337, b"^(a)"),
    ("utf8", "--harness=no-vm-anchor-bound", "c-vm"): (488, 488, b"^"),
    ("utf8", "--harness=no-end-window", "c-default"): (0, 0, None),   # ASSERT_ZERO
    ("utf8", "--harness=no-end-window", "c-vm"): (0, 0, None),        # ASSERT_ZERO
    ("utf8", "-fno-req-byte", "c-default"): (2631, 2071, b"$"),
    ("utf8", "-fno-req-byte", "c-vm"): (3230, 2071, b"$"),
    ("utf8", "-fno-req-run", "c-default"): (572, 58, b"SS"),    # S3 re-pin (stamp was 79); stamp was 294: L1 re-pin (299 before REVEND), header
    ("utf8", "-fno-req-run", "c-vm"): (572, 15, b"SS"),
    ("utf8", "-fno-req-run-fold", "c-default"): (38, 27, b"(?i)abc"),    # S3 re-pin (stamp was 31)
    ("utf8", "-fno-req-run-fold", "c-vm"): (38, 15, b"(?i)abc"),
    ("utf8", "-fprefilter-collapse", "c-default"): (213, 211, b"(a){3}"),
    ("utf8", "-fprefilter-collapse", "c-vm"): (0, 0, None),
    ("utf8", "--harness=no-length-prune", "c-default"): (468, 118, b"(a)*b"),
    ("utf8", "--harness=no-length-prune", "c-vm"): (815, 0, b"(a)*b"),
    ("utf8", "-fmemfn-simd=x86-64", "c-default"): (15, 0, b"((?i:abc))"),    # r2 re-pin (S3: 10; main: 15, b"(?i)cat"; byte cell's note)
    ("utf8", "-fmemfn-simd=x86-64", "c-vm"): (13, 0, b"(?i)cat"),    # S2 arms re-pin (was 15): [RUN-POS-SET] stage 3 states a utf8 caseless s/k as a wide position, so vrun declines those runs (memfn_arm.py's vrun comment: six corpus patterns left the utf8 reach); measured 13/13 by s2arms
    ("utf8", "-fcomments", "c-default"): (4255, 0, b"a"),
    ("utf8", "-fcomments", "c-vm"): (4257, 0, b"a"),
    # [MEMFN] R17-b' B1 (lane fdb1; r17b_prime.md §3.4 [rev3 B7, B13]): the
    # finder table's five denies, ASSERT_ZERO until their rows routed (fd-d1
    # at B2, below). fd-r0/fd-r5 RETIRED at B4' with their rows, fd-r8 and
    # fd-ndisp at span_pick 1f with R8, R1 and R2 (unknown options since).
    # [MEMFN] R17-b' B2 (lane fdb2; r17b_prime.md §3.4 [rev3 A17]): fd-d1
    # FLIPS. D1 is routed, so its deny moves every one-byte DFA and hybrid
    # site to D1w's walk over the offered table (answer-identical; no start
    # stamp moves: DFA_PREFILTER stays pcrec's row identity). MEASURED at
    # lane/fdb2 c5808f920, 4,624 distinct patterns: 1,004 (byte) and 985
    # (utf8) on c-default. c-vm stays an exact 0 (ASSERT_ZERO below): under
    # --engine=vm the one-byte seek is the VM hat's, which D1w already
    # decides, and a hybrid's prefilter is not built there.
    ("byte", "--memfn=no-fd-d1", "c-default"): (1004, 0, b" \\w?+\\b"),
    ("utf8", "--memfn=no-fd-d1", "c-default"): (985, 0, b" \\w?+\\b"),
    ("byte", "--memfn=no-fd-d1", "c-vm"): (0, 0, None),
    ("utf8", "--memfn=no-fd-d1", "c-vm"): (0, 0, None),
    # [MEMFN] R17-b' B3b (lane b3b; r17b_prime.md §3.4 [rev3 B13]): bit 45
    # (`-fno-req-set-lead`) is RETIRED to the kit's `--memfn=no-pres-set-lead`
    # (KW-11), so its four rows leave and the kit deny takes them; the PRES
    # slot's other two denies are born DIFFER (their rows are routed). MEASURED
    # at lane/memfn-b3b fd305b4b1 (one binary, --no-differ-floor), 4,624
    # distinct patterns:
    #   pres-set-lead  16 / 18 (byte), 8 / 8 (utf8): the retired flag's
    #     population (14 / 16 / 8 / 8 when last pinned; the corpus grew), and
    #     byte for byte the old flag's artifacts (the alias check, b3b report);
    #   fd-pres-g1     1271 (byte) / 1105 (utf8) on c-default, every one a
    #     start-stamp mover (`<PREFIX>_REQ_WHY` dominated -> emitted); c-vm an
    #     exact 0: no pre-check under --engine=vm is dominated (no DFA scan);
    #   fd-pres-pick   187 (byte) / 262 (utf8) on c-default (188 / 263 once the manifest `a.{1,5}z` joined the corpus, pinfix), no stamp moves
    #     (the parts the pre-check tests, not its admission); c-vm an exact 0:
    #     every span there is REQUIRED (P0), which the pick's deny cannot reach.
    # [KEEP] (lane keepbyte): row PL decides many of these first and P4 what is left; the witness was `(?i:select)\d+x`. Floor kept: 10 on 2026-12-22
    ("byte", "--memfn=no-pres-set-lead", "c-default"): (6, 0, b"(?:\xc3\xa9.|\xc3\xbc.){2,5}((?i:cat))"),    # SAR1/R1 re-pin (was 14, b"x{2,5}(?i:cat)"): span arms R1 (f7eb10528) gives 9 patterns a longer required run, 2 joined; flr_report.md; S3 re-pin (was 16, "é{2}cat")
    ("byte", "--memfn=no-pres-set-lead", "c-vm"): (11, 0, b"(?i:select)\\d+x"),    # SAR1/R1 re-pin (was 18, "é{2}cat"): R1 takes 11 patterns, 6 joined; flr_report.md
    # [KEEP] (lane keepbyte): as above. Floor kept: 3 on 2026-12-22, the third the witness itself, now a corpus row (presence_deny.rxt)
    ("utf8", "--memfn=no-pres-set-lead", "c-default"): (3, 0, b"(?:\xc3\xa9.|\xc3\xbc.){2,5}((?i:cat))"),    # SAR1/R1 re-pin (was 7, b"x{2,5}(?i:cat)"): R1 takes 4 patterns; flr_report.md; S3 re-pin (was 8, b"a{3}(?i:cat)")
    ("utf8", "--memfn=no-pres-set-lead", "c-vm"): (3, 0, b"(?i:select)\\d+x"),    # SAR1/R1 re-pin (was 8, b"a{3}(?i:cat)"): R1 takes 5 patterns; flr_report.md
    # [KEEP] row PL (R-58; tuning.md 2.59), the needed byte nothing implies: the
    # movers of the row, MEASURED by lane keepbyte 2026-12-22 (6,262 patterns).
    # c-vm an exact 0: every span there is REQUIRED (P0 decides first). The
    # witness is a corpus pattern in both lists of movers (`foo\\d*,` is none).
    ("byte", "--memfn=no-lone-byte", "c-default"): (29, 0, b"(?:alpha|alps|alp)x"),
    ("utf8", "--memfn=no-lone-byte", "c-default"): (51, 0, b"(?:alpha|alps|alp)x"),
    ("byte", "--memfn=no-lone-byte", "c-vm"): (0, 0, None),
    ("utf8", "--memfn=no-lone-byte", "c-vm"): (0, 0, None),
    # [PAIR] row pair-price (R-60; tuning.md 2.60): the movers of the price,
    # MEASURED by lane pairland 2026-12-24 with the price in cycles (15 and 13
    # before it, a pair counting double: (ab|ac){2,4} and [0-9]*aa[bc] went
    # back to the choice before the rule). utf8 an exact 0
    # (ASSERT_ZERO): its default analysis has no byte-rate, and without one the
    # order holds.
    ("byte", "--memfn=no-pair-price", "c-default"): (5, 0, b"(ab|cd)e"),
    ("utf8", "--memfn=no-pair-price", "c-default"): (0, 0, None),         # ASSERT_ZERO
    ("byte", "--memfn=no-pair-price", "c-vm"): (5, 0, b"(ab|cd)e"),
    ("utf8", "--memfn=no-pair-price", "c-vm"): (0, 0, None),              # ASSERT_ZERO
    # row text-first (D221 addendum 3; tuning.md 2.61): the order of a window
    # search's tests at a hit, MEASURED by lane pairland 2026-12-24. The text
    # only: no start stamp moves. c-vm 0: no window search there.
    ("byte", "--memfn=no-text-first", "c-default"): (27, 0, b".{3}cat"),
    ("utf8", "--memfn=no-text-first", "c-default"): (24, 0, b"(?:(?<=b)|(?<=x))cd"),
    ("byte", "--memfn=no-text-first", "c-vm"): (0, 0, None),
    ("utf8", "--memfn=no-text-first", "c-vm"): (0, 0, None),
    ("byte", "--memfn=no-fd-pres-g1", "c-default"): (859, 859, b"a+"),    # S3 re-pin (was 1271/1271, b"ab"); U3 flip re-pin 2026-12-15 (was 944/944): 278 movers, deny restores 278/278 (u3fdp_report.md)
    ("utf8", "--memfn=no-fd-pres-g1", "c-default"): (762, 762, b"a+"),    # S3 re-pin (was 1105/1105, b"ab"); U3 flip re-pin 2026-12-15 (was 873/873): 275 movers, deny restores 275/275 (u3fdp_report.md)
    ("byte", "--memfn=no-fd-pres-g1", "c-vm"): (0, 0, None),
    ("utf8", "--memfn=no-fd-pres-g1", "c-vm"): (0, 0, None),
    ("byte", "--memfn=no-fd-pres-pick", "c-default"): (87, 0, b"a.{1,5}z"),    # SAR1/R1 re-pin (was 142): span arms R1 (f7eb10528) gives 67 patterns a longer required run the pick cannot change, 14 joined (counted repeats now carry a run; 11 new corpus rows), flr_report.md; P1 re-pin (was 167): the landmark walk (D184) takes 35 patterns the pick served (29 net of corpus growth), pinbis; S3 re-pin (was 188); was 187: the manifest joined the corpus (presence_deny.rxt), pinfix
    ("utf8", "--memfn=no-fd-pres-pick", "c-default"): (139, 0, b"a.{1,5}z"),    # SAR1/R1 re-pin (was 224): R1 takes 90 patterns, 13 joined, flr_report.md; P1 re-pin (was 231): the landmark walk (D184) takes 18 patterns the pick served (11 net), pinbis; S3 re-pin (was 263); was 262: same
    ("byte", "--memfn=no-fd-pres-pick", "c-vm"): (0, 0, None),
    ("utf8", "--memfn=no-fd-pres-pick", "c-vm"): (0, 0, None),
    # [MEMFN] R-38 Part D (lane partd; part_d.md rev 4 §5.1.1 D2 [r2pd P13c]):
    # `run-verify-wide`'s deny clips every run stretch to its findable
    # positions. ASSERT_ZERO until [RUN-POS-SET] stage 3 stated runs with
    # wide positions; at the S2 joint landing (lane s2land, 2026-11-13) each
    # cell is a DIFFER cell with a stage-3 manifest, the corpus pattern
    # `(?i:select)\d+x`, MEASURED to differ in all four cells by single
    # compiles on the landing build. Floors re-pinned AT the measured value
    # (lane s2arms, 2026-11-14, arms sweep at 370aab9fe; was PROVISIONAL 1):
    # byte 58 / 117, utf8 99 / 181 (c-default / c-vm), the same counts
    # memfn_arm.py --measure gives at both layers.
    ("byte", "--memfn=no-run-verify-wide", "c-default"): (58, 0, b"(?i:select)\\d+x"),
    ("utf8", "--memfn=no-run-verify-wide", "c-default"): (99, 0, b"(?i:select)\\d+x"),
    ("byte", "--memfn=no-run-verify-wide", "c-vm"): (117, 0, b"(?i:select)\\d+x"),
    ("utf8", "--memfn=no-run-verify-wide", "c-vm"): (181, 0, b"(?i:select)\\d+x"),
    # [MEMFN] R-47 U2 (lane bsu2; block_span.md §9.3): `span-vector`'s deny
    # restores the inline span at the V sites, all of them span_seed.rxt's
    # (the real corpus has none, §0.1). MEASURED at lane/bsu2 c51fb2d36 by
    # memfn_arm.py --measure (both layers identical) and span_vector_identity.py
    # (the deny's movers are exactly the artifacts with a V call): 28 byte /
    # 20 utf8 on c-default; no start stamp moves (the walk's text only); c-vm
    # an exact 0 (no window walk on the VM engine).
    ("byte", "--memfn=no-span-vector", "c-default"): (28, 0, b"[0-9]{25}"),
    ("utf8", "--memfn=no-span-vector", "c-default"): (20, 0, b"[0-9]{25}"),
    ("byte", "--memfn=no-span-vector", "c-vm"): (0, 0, None),
    ("utf8", "--memfn=no-span-vector", "c-vm"): (0, 0, None),
    # [MEMFN] R-62 (B-walk-table; self-pin b619eaff5): `byte-table`'s deny gives
    # back the pre-table walk text. MEASURED by this one-binary arm run
    # (emit_sweep --extra=--memfn=no-byte-table --extra-base='' | '-e utf8',
    # --streams c-default,c-vm, run twice, same counts) on lane/r62axfix
    # 81b8a78e7: 170 byte / 16 utf8 distinct patterns on c-default, no start
    # stamp moves; c-vm an exact 0 (no table walk on the VM engine). Witness
    # `\w`, a corpus pattern that differs in both encodings.
    ("byte", "--memfn=no-byte-table", "c-default"): (170, 0, b"\\w"),
    ("utf8", "--memfn=no-byte-table", "c-default"): (16, 0, b"\\w"),
    ("byte", "--memfn=no-byte-table", "c-vm"): (0, 0, None),
    ("utf8", "--memfn=no-byte-table", "c-vm"): (0, 0, None),
    # [MEMFN] R-64 U2' (the walk macro; walk_vector.md rev 4.1 §0, §3.4):
    # `walk-vector`'s deny writes the window search's walk inline again.
    # MEASURED by this one-binary arm run (emit_sweep --ref-bin B --bin B
    # --extra=--memfn=no-walk-vector --extra-base='' | '-e utf8' --streams
    # c-default,c-vm --no-differ-floor, PCREC_BOXLOCK=0 --jobs 4) on lane
    # r64u2p's tip build (gcc-16): 411 byte / 122 utf8 distinct patterns on
    # c-default, no start stamp moves; c-vm an exact 0 (no window walk on the
    # VM engine). The same counts as memfn_arm.py --measure at both layers and
    # tests/memfn/wrap_shape_check.py (U2's function had 407 / 120 over its
    # own tree's smaller corpus). Witness `\d{8}` (B-walk), a pattern that
    # differs in both encodings.
    ("byte", "--memfn=no-walk-vector", "c-default"): (411, 0, b"\\d{8}"),
    ("utf8", "--memfn=no-walk-vector", "c-default"): (122, 0, b"\\d{8}"),
    ("byte", "--memfn=no-walk-vector", "c-vm"): (0, 0, None),
    ("utf8", "--memfn=no-walk-vector", "c-vm"): (0, 0, None),
    # [MEMFN] R-70 (lane r70; tuning.md §2.66), R-71 (lane r71), R-72 (lane r72, D258): `walk-rotated`
    # is a PAIR row, ON by default: the default writes the landmark walk's byte loop twice behind the
    # text's own `#if defined(__GNUC__) && !defined(__clang__)` (exp1, #else the plain loop), at the
    # DELEG_LMHIT site only. Its deny writes the plain line alone (the text before R-70), its force the
    # exp1 line alone: each moves exactly the default's walk artifacts, in that block. MEASURED by the
    # one-binary arm runs (emit_sweep --ref-bin B --bin B --extra=--memfn=no-walk-rotated |
    # --extra=--memfn=walk-rotated --extra-base='' | '-e utf8' --streams c-default,c-vm
    # --no-differ-floor, PCREC_BOXLOCK=0 --jobs 3) on lane r72's build (gcc-16, 7474 distinct
    # patterns): 6 byte / 5 utf8 distinct patterns on c-default for both (R-71's 5/4 plus the corpus's
    # `(?i)sel(?:ab)*ect`, reqcube.rxt, landed on main since); c-vm an exact 0. Witness
    # `(?:^|,)[a-c]+\d`, a pattern that differs in both encodings.
    ("byte", "--memfn=no-walk-rotated", "c-default"): (6, 0, b"(?:^|,)[a-c]+\\d"),
    ("utf8", "--memfn=no-walk-rotated", "c-default"): (5, 0, b"(?:^|,)[a-c]+\\d"),
    ("byte", "--memfn=no-walk-rotated", "c-vm"): (0, 0, None),
    ("utf8", "--memfn=no-walk-rotated", "c-vm"): (0, 0, None),
    ("byte", "--memfn=walk-rotated", "c-default"): (6, 0, b"(?:^|,)[a-c]+\\d"),
    ("utf8", "--memfn=walk-rotated", "c-default"): (5, 0, b"(?:^|,)[a-c]+\\d"),
    ("byte", "--memfn=walk-rotated", "c-vm"): (0, 0, None),
    ("utf8", "--memfn=walk-rotated", "c-vm"): (0, 0, None),
    # [MEMFN] R-67 U1 (the loop macro; walk_loop.md rev 2.1 §2, §3): `walk-loop`'s
    # deny writes the window search's loop inline again. Floors AT the measure
    # of tests/memfn/wrap_shape_check.py --form walk-loop --every 1 on lane
    # r67u1's tip build (gcc-16): 214 byte / 104 utf8 movers on the default
    # engine, the same one-binary default-vs-deny count that gave walk-vector's
    # 411 / 122 in this arm; NOT yet this arm's own run (no local sweep batch:
    # the cloud axes run is its first). c-vm an exact 0 (no window walk on the
    # VM engine). Witness `\d{8}` (two compares), both encodings.
    ("byte", "--memfn=no-walk-loop", "c-default"): (214, 0, b"\\d{8}"),
    ("utf8", "--memfn=no-walk-loop", "c-default"): (104, 0, b"\\d{8}"),
    ("byte", "--memfn=no-walk-loop", "c-vm"): (0, 0, None),
    ("utf8", "--memfn=no-walk-loop", "c-vm"): (0, 0, None),
}

# Cells that must read EXACTLY 0 on every population (a zero holds on any
# subset, so these apply under --no-corpus/--every too). W1's fact declines
# every non-boundary encoding, so --harness=no-end-window cannot act at utf8 — and a
# utf8 base that lost `-e utf8` reads byte's 288 here.
ASSERT_ZERO = {("utf8", "--memfn=no-pair-price", "c-default"),   # no byte-rate, no other order
               ("utf8", "--memfn=no-pair-price", "c-vm"),
               ("utf8", "--harness=no-end-window", "c-default"),
               ("utf8", "--harness=no-end-window", "c-vm")} | {
    # R17-b' B2: fd-d1 acts on the DFA body's and the hybrid's one-byte sites
    # only; under --engine=vm it has none
    ("byte", "--memfn=no-fd-d1", "c-vm"), ("utf8", "--memfn=no-fd-d1", "c-vm")} | {
    # R17-b' B3b: G1 and the pick act on the DFA-scanned routes only; under
    # --engine=vm no pre-check is dominated and every span is REQUIRED
    (base, "--memfn=no-" + row, "c-vm")
    for base in ("byte", "utf8") for row in ("fd-pres-g1", "fd-pres-pick")} | {
    # R-47 U2: the vector span is a window walk's; under --engine=vm there is none
    (base, "--memfn=no-span-vector", "c-vm") for base in ("byte", "utf8")} | {
    # R-62: no table walk on the VM engine
    (base, "--memfn=no-byte-table", "c-vm") for base in ("byte", "utf8")} | {
    # R-64 U2': the walk macro names a window walk; under --engine=vm there is none
    (base, "--memfn=no-walk-vector", "c-vm") for base in ("byte", "utf8")} | {
    # R-70: the landmark walk is a default-engine route; under --engine=vm there is none
    (base, "--memfn=no-walk-rotated", "c-vm") for base in ("byte", "utf8")} | {
    (base, "--memfn=walk-rotated", "c-vm") for base in ("byte", "utf8")} | {
    # R-67 U1: the loop macro is a window walk's; under --engine=vm there is none
    (base, "--memfn=no-walk-loop", "c-vm") for base in ("byte", "utf8")}

# The NULL arm: the flag is empty, so BASE+FLAG is BASE's argv and the
# DIFFER count must be exactly 0 (a deterministic compiler). It proves the
# counter reads 0 where nothing changed — the arithmetic half of "a dropped
# flag reads 0, below every nonzero floor".
NULL_ARM = ("byte", "", "c-default")

ARM_STREAMS = {"c-default": None, "c-vm": "vm"}


# ---------------------------------------------------------------------------
# THE LIMIT VARIANTS ([DEC-FALLBACK] B0 item 1; docs/design/dec_fallback.md
# §4.2). A variant is a `-D` set BOTH sides are built with, so the fallback
# ladder's rows that the shipped limits never reach get a population: decfb0's
# four (docs/design/decision_families/decfb0/build_ref.py) plus `lowthr`, the
# only one where `capacity-declined` has a population (run_size_term.sh §7's
# reference compiler). Each variant runs at every base of `--bases` (default
# byte and utf8: the shipped size-rung witnesses are utf8, critB2 M2).
VARIANTS = {
    "plain": "",
    "lowsize": "-DPCREC_MAX_VM_EMIT_CODE_BYTES=30000 -DPCREC_MAX_EMIT_BYTES=60000 "
               "-DPCREC_SIZE_TERM_THRESHOLD=10000",
    "lowdfa": "-DPCREC_MAX_AUTO_DFA_ELEMS=3000",
    "lowboth": "-DPCREC_MAX_VM_EMIT_CODE_BYTES=30000 -DPCREC_MAX_EMIT_BYTES=60000 "
               "-DPCREC_SIZE_TERM_THRESHOLD=10000 -DPCREC_MAX_AUTO_DFA_ELEMS=3000",
    "lowthr": "-DPCREC_SIZE_TERM_THRESHOLD=1000",
}
# The Makefile's own `CFLAGS ?= -O2 -g`: a variant's `-D` set is APPENDED to it
# (passing the `-D` set alone as CFLAGS would also drop the optimisation level).
DEFAULT_BUILD_CFLAGS = "-O2 -g"
# A variant run's streams: composition is not run per variant (the default
# run covers it; its files carry their own options), and facts/dumps take no
# base (facts lists both encodings itself), so they run at the FIRST base only.
VARIANT_STREAMS = ("c-default", "c-vm", "emit-ir", "emit-ir-auto", "stderr", "facts", "dumps")
BASELESS_STREAMS = ("facts", "dumps")


# THE VARIANT'S OWN PLUMBING CONTROL. A variant whose `-D` set never reached
# the build IS the plain build and passes every identity check, so each
# variant names witnesses whose stamp only that variant's limits produce, and
# the plain variant must produce NONE of them (both directions in one table).
# `--list-limits` cannot serve: it prints limits.def's literal, not the
# compiled-in value (measured: a -DPCREC_MAX_AUTO_DFA_ELEMS=3000 build lists
# 30000000). Hand-written, probed at B0's base; each is a design §4.3a witness.
_W_LOWSIZE = (("--pattern", "(?:a\\K){0,10}ab"), "RX_UNROLL_K_WHY", "cap-rescue")
_W_LOWDFA = (("--pattern", "(?:a|b)*a(?:a|b){11}"), "RX_ENGINE_SEL", "collapsed-prefilter")
_W_LOWTHR = (("--engine=vm", "--pattern", "(((?:a{0,2}b)+c){0,20}d){0,20}e"),
             "RX_UNROLL_K_WHY", "capacity-declined")
VARIANT_WITNESSES = {
    "lowsize": (_W_LOWSIZE,),
    "lowdfa": (_W_LOWDFA,),
    "lowboth": (_W_LOWSIZE, _W_LOWDFA),
    "lowthr": (_W_LOWTHR,),
}


def variant_plumbing(pcrec_bin, vname, timeout):
    """Problems (empty = ok) with VARIANT_WITNESSES on one binary: a named
    variant's witnesses must stamp their value; `plain` must stamp none of any
    variant's values. An ad-hoc NAME=CFLAGS variant has no witness."""
    if vname == "plain":
        checks = [(w, False) for ws in VARIANT_WITNESSES.values() for w in ws]
    else:
        checks = [(w, True) for w in VARIANT_WITNESSES.get(vname, ())]
    probs = []
    for (argv, macro, value), want in checks:
        rc, out, _ = run([pcrec_bin, "-p", "rx", "--features", "all", "-o", "-"] + list(argv), timeout)
        m = re.search(rb'^#define ' + macro.encode() + rb' "([^"]*)"', out or b"", re.M)
        got = m.group(1).decode() if m and rc == 0 else f"<rc={rc}>"
        if (got == value) != want:
            probs.append(f"{' '.join(argv)}: {macro} reads {got!r}, "
                         + ("expected" if want else "must not read") + f" {value!r}")
    return probs


# ---------------------------------------------------------------------------
# STREAM `emit-ir-auto` ([DEC-FALLBACK] B0 item 2, critB2 B1: the B4 HARD
# GATE). `--emit-ir` at the DEFAULT engine, where the prefilter admission's
# listing rows actually fire (stream 3 forces --engine=vm, where
# `would_prefilter` is false and only `no-engine-vm`/`yes`/`no-fno-prefilter`
# can print). stdout AND rc AND stderr are compared: a DFA-winning pattern
# REFUSES the listing, and that refusal is part of the stream. Runs at the base
# and at each of IR_AUTO_ARMS. The pattern is handed as DECODED bytes, as every
# stream here is (`--pattern-esc` is ignored by `--emit-ir`, F-B5/K98).
IR_AUTO_ARMS = ("", "-fno-prefilter", "-fprefilter", "-fno-prefilter-collapse")
# The listing's `prefilter` value vocabulary (docs/spec/ir_listing.md, hand
# copied: a token outside it is counted under its own name and has no floor).
IR_TOKENS = ("yes", "yes-collapsed", "no-backreference", "no-linked-call",
             "no-nullable-collapsed", "no-nullable-exact", "no-dfa-overflow",
             "no-fno-prefilter", "no-engine-vm",
             # [DEC-VAR-ATTRIB] (abi 69): T2's `var` and `size-dropped` rows
             "no-variable", "no-size-cap")


def ir_auto_stream(arm):
    return "emit-ir-auto" + (f"[{arm}]" if arm else "")


def compile_stream_ir_auto(pcrec_bin, pattern, timeout, extra=()):
    argv = [pcrec_bin, "--features", features_of(pattern)] + opt_argv(extra) + ["--emit-ir"]
    argv += _pattern_argv(pcrec_bin, pattern)
    rc, out, err = run(argv, timeout)
    v = compile_verdict(rc, err)
    if v == "failure":
        raise compile_failure(rc, err, f"emit-ir-auto {pattern!r} {pcrec_bin}")
    blob = b"rc=%s\n%s\n#stderr\n%s" % (str(rc).encode(), out, err)
    return True, blob, ""


def _rc_of(blob):
    return blob[3:blob.index(b"\n")].decode() if blob and blob.startswith(b"rc=") else None


def ir_auto_tags(blob):
    """`refused`, or the summary section's `prefilter` value: the listing read
    by section and row name (docs/spec/table_contract.md), never by line
    position."""
    if blob is None:
        return ("timeout",)
    if _rc_of(blob) != "0":
        return ("refused",)
    insum = False
    for ln in blob.split(b"\n"):
        if ln.startswith(b"#section "):
            insum = ln == b"#section summary"
        elif insum and ln.startswith(b"prefilter\t"):
            return (ln.split(b"\t")[1].decode("utf-8", "replace"),)
    return ("<no-prefilter-row>",)


# ---------------------------------------------------------------------------
# STREAM `stderr` ([DEC-FALLBACK] B0 item 3, critB2 M1; the design's stream 7).
# The FULL stderr and the rc of the stream-1 and stream-2 compiles (the same
# argv, recompiled here so streams 1-2 stay as they are), compared verbatim:
# notes, warnings, the refusal text and which cap a refusal names. Before this
# stream a refusal was only COUNTED (`both_refuse`); B3 rewrites the exhaustion
# diagnostic, so a refusal's text is part of the no-mover claim.
def compile_stream_stderr(pcrec_bin, pattern, timeout, extra=()):
    parts = []
    for engine in (None, "vm"):
        argv = [pcrec_bin, "-p", "rx", "--features", features_of(pattern)]
        if engine:
            argv.append(f"--engine={engine}")
        argv += opt_argv(extra) + ["-o", "-"] + _pattern_argv(pcrec_bin, pattern)
        rc, _, err = run(argv, timeout)
        if compile_verdict(rc, err) == "failure":
            raise compile_failure(rc, err, f"stderr stream {pattern!r} {pcrec_bin}")
        parts.append(b"%s rc=%s\n%s" % ((engine or "default").encode(), str(rc).encode(), err))
    return True, b"\n#--\n".join(parts), ""


def stderr_tags(blob):
    tags = []
    for part in blob.split(b"\n#--\n"):
        head, _, err = part.partition(b"\n")
        eng, rc = head.decode().split(" rc=")
        if rc != "0":
            tags.append("refused-" + eng)
        elif err:
            tags.append("stderr-" + eng)
    return tuple(tags)


def arm_table():
    """[(base, flag)] in DIFFER_PINS order, the null arm first."""
    seen, out = set(), [(NULL_ARM[0], NULL_ARM[1])]
    for base, flag, _ in DIFFER_PINS:
        if (base, flag) not in seen:
            seen.add((base, flag))
            out.append((base, flag))
    return out


# ---------------------------------------------------------------------------
# THE START-FAMILY STAMPS — the one implementation (moved here from
# docs/design/start_table/row_census.py at [START-TABLE] C0, which now
# imports it, so the census and this gate cannot disagree about what "a
# start stamp moved" means).
START_STAMPS = ["DFA_SCAN", "DFA_PREFILTER", "DFA_START", "VM_PREFILTER",
                "VM_PREFILTER_LANG", "VM_START", "VM_START_SCAN", "VM_RESEED",
                "REQ_WHY", "REQ_HANDOFF", "END_WINDOW", "ENGINE"]
STAMP_RX = re.compile(rb'^#define RX_([A-Z_]+) (.*)$', re.M)

# The DFA-shaped body's ROUTE is a function of the PREFILTER's engine
# (job->engine: ENG_UNANCH / ENG_ATTEMPT / empty), never of fit.chosen
# ([r2 sound-M1]): a VM hybrid whose prefilter machine is ENG_ATTEMPT is an
# ATTEMPT-route customer. ROUTE classes, disjoint by construction:
#   DFA-UNANCH  DFA-ATTEMPT  DFA-EMPTY     (ENGINE "dfa", by DFA_SCAN)
#   HYB-UNANCH  HYB-ATTEMPT  HYB-EMPTY     (ENGINE "vm", VM_PREFILTER "hybrid")
#   VM-ONLY                                (ENGINE "vm", VM_PREFILTER "none")
ROUTE_KEYED = ["DFA_PREFILTER", "DFA_START", "REQ_WHY", "REQ_HANDOFF",
               "VM_START", "VM_START_SCAN", "VM_RESEED", "END_WINDOW"]
SCAN_ROUTE = {'"unanchored"': "UNANCH", '"attempt"': "ATTEMPT", '"empty"': "EMPTY"}


def route_of(d):
    eng = d.get("ENGINE")
    if eng == '"dfa"':
        return "DFA-" + SCAN_ROUTE.get(d.get("DFA_SCAN"), "?")
    if eng == '"vm"':
        if d.get("VM_PREFILTER") == '"hybrid"':
            return "HYB-" + SCAN_ROUTE.get(d.get("DFA_SCAN"), "?")
        return "VM-ONLY"
    return "?"


def stamps_of(stdout):
    """The start-family stamps of one emitted artifact, plus ROUTE-keyed
    joint keys (one artifact, one route class: no double count)."""
    d = {}
    for k, v in STAMP_RX.findall(stdout):
        k = k.decode()
        if k in START_STAMPS:
            v = v.decode().strip()
            if k == "REQ_HANDOFF" and v != '"none"':
                v = '"<K>"'
            if k == "END_WINDOW" and v != '"none"':
                v = '"<W>"'
            d[k] = v
    route = route_of(d)
    d["ROUTE"] = route
    for k in ROUTE_KEYED:
        if k in d:
            d[route + ":" + k] = d[k]
    # The start bound literals, read off the text (B1/B2/B5 have no stamp):
    m = re.search(rb"const size_t start_max = ([^;]*);", stdout)
    if m:
        d[route + ":start_max"] = ("0" if m.group(1).startswith(b"0") else
                                   "search_from" if m.group(1).startswith(b"search_from")
                                   else "n")
    if re.search(rb"const size_t attempt_max = search_from;", stdout):
        d[route + ":attempt_max"] = "search_from"
    # H1 (root-minimum-width ceiling) is read TWO ways ([r2 checks-M4 H1]):
    #  - the stamp's VALUE against the constant's printed spelling (shares
    #    PCREC_MINW_MAX with the code, so alone it is not a control);
    #  - the EMITTED TEST itself (the row's body text), which shares nothing
    #    with the constant. The census prints both; they must agree.
    m = re.search(rb'^#define RX_VM_ROOT_MINW (\S+)', stdout, re.M)
    if m:
        d["VM_ROOT_MINW_CEIL"] = "yes" if m.group(1) == b"1099511627776ULL" else "no"
        d["H1_TEST_EMITTED"] = "yes" if b"_VM_ROOT_MINW) return 0;" in stdout else "no"
    return d


def start_keys_moved(s0, s1):
    """The start-stamp keys that differ between two stamps_of() results:
    plain keys (ROUTE itself excluded — it is derived from ENGINE/DFA_SCAN/
    VM_PREFILTER, which are keys) then route-keyed ones. Empty = a HIDDEN
    mover (bytes moved, no start stamp did)."""
    keys = set(s0) | set(s1)
    plain = sorted(k for k in keys if ":" not in k and k != "ROUTE" and s0.get(k) != s1.get(k))
    routed = sorted(k for k in keys if ":" in k and s0.get(k) != s1.get(k))
    return plain + routed


# ---------------------------------------------------------------------------
# Corpus-pattern escape decode -- verbatim copy of
# docs/dev/w1stage0_evidence/longprefix_sweep.py's own decoder (itself a
# verbatim copy of dialtrain_byteid_evidence/byteid_sweep.py's), the
# --list-source escape vocabulary: \t \n \r \\ \xNN. A third independent
# copy would be the thing memory pcrec-general-mechanisms-not-special-cases
# warns about if it diverged; kept textually identical on purpose.
def decode_escape(s):
    out = bytearray()
    i = 0
    b = s.encode("utf-8", errors="surrogateescape")
    n = len(b)
    while i < n:
        c = b[i]
        if c == 0x5C and i + 1 < n:
            nxt = b[i + 1]
            if nxt == ord('t'):
                out.append(0x09); i += 2; continue
            elif nxt == ord('n'):
                out.append(0x0A); i += 2; continue
            elif nxt == ord('r'):
                out.append(0x0D); i += 2; continue
            elif nxt == 0x5C:
                out.append(0x5C); i += 2; continue
            elif nxt == ord('x') and i + 3 < n:
                hx = bytes([b[i + 2], b[i + 3]])
                try:
                    val = int(hx, 16)
                    out.append(val)
                    i += 4
                    continue
                except ValueError:
                    pass
            out.append(c); i += 1; continue
        else:
            out.append(c); i += 1
    return bytes(out)


def log(msg):
    print(msg, file=sys.stderr, flush=True)


def run(argv, timeout, cwd=None, input_bytes=None):
    try:
        r = subprocess.run(argv, capture_output=True, timeout=timeout,
                            cwd=cwd, input=input_bytes)
        return r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired:
        return None, b"", b"TIMEOUT"


# K187: "the compiler refused" is pcrec's OWN diagnostic, never an exit code
# alone (docs/spec/cli.md §3.1: exit 1 = a usage error or compile refusal, and
# every diagnostic is `pcrec: <message>` on stderr). A timeout (rc None), a
# signal kill (rc < 0), a crash or any other exit leaves NO such text and is a
# FAILURE: it must red the run and name the cell, never drop out of the
# measured population as a "refusal". THE ONE classifier; every pcrec compile
# whose non-zero exit used to read as a refusal calls it (grep `compile_verdict`).
_SANITIZER_RE = re.compile(rb"Sanitizer|runtime error:|Assertion .* failed")


class CompileFailure(RuntimeError):
    """A pcrec compile that neither succeeded nor refused (timeout, signal, crash).
    `.cause` is the short reading the sweep's failed-cell trailer prints:
    "timeout", "signal N", "sanitizer" or "bare exit N"."""
    cause = "unknown"


def compile_failure_cause(rc, err):
    if rc is None:
        return "timeout"
    if rc < 0:
        return "signal %d" % -rc
    if _SANITIZER_RE.search(err or b""):
        return "sanitizer"
    return "bare exit %d" % rc


def compile_verdict(rc, err):
    """'ok' (rc 0), 'refused' (rc 1 AND a `pcrec: ` diagnostic line on stderr,
    no sanitizer report), else 'failure'."""
    if rc == 0:
        return "ok"
    if rc == 1 and not _SANITIZER_RE.search(err or b""):
        for ln in (err or b"").splitlines():
            if ln.startswith(b"pcrec: "):
                return "refused"
    return "failure"


def compile_failure_text(rc, err, what=""):
    how = ("TIMED OUT" if rc is None else
           "was killed by signal %d" % -rc if rc < 0 else
           "exited %d with no pcrec diagnostic" % rc)
    return "pcrec compile FAILURE%s: %s (%s)" % (
        " [" + what + "]" if what else "", how, _err_tail(err or b"", 160))


def compile_failure(rc, err, what=""):
    """The CompileFailure of one failed compile (text + .cause)."""
    e = CompileFailure(compile_failure_text(rc, err, what))
    e.cause = compile_failure_cause(rc, err)
    return e


def compile_ok(rc, out, err, what=""):
    """(ok, out-or-None, err_tail) of one pcrec compile: a refusal reads
    (False, None, tail); a failure RAISES CompileFailure naming `what`."""
    v = compile_verdict(rc, err)
    if v == "failure":
        raise compile_failure(rc, err, what)
    ok = v == "ok"
    return ok, (out if ok else None), ("" if ok else _err_tail(err))


# K187 follow-up (R1): in the SWEEP a CompileFailure is COLLECTED per cell, not
# raised. The sweep finishes, the failed cell is never compared (it reads
# neither "refused" nor identical), and the run ends RED with a trailer naming
# every failed cell (completion_trailer). Kit sites (tests/memfn, cards.py)
# keep the raising entries above.
#
# EXPECTED_FAILURES is the NAMED allowlist of corpus rows EXPECTED to crash or
# time out: {(stream, pattern-text): reason}; stream "*" = any. A hit is still
# not compared, is printed as EXPECTED and does not red. Empty: no corpus row
# crashes or times out today (measured, docs/dev/lanes/k187b_report.md).
EXPECTED_FAILURES = {}

_FAILED_LOCK = threading.Lock()
FAILED_CELLS = []      # unexpected: [(stream, arm, side, pattern, cause)]
EXPECTED_CELLS = []    # allowlisted: [(stream, arm, side, pattern, cause, reason)]


class CellFailed(Exception):
    """Internal: a cell's compile failed and was collected; `.kind` is
    "failed" or "expected" (the row tag the merges read)."""

    def __init__(self, kind):
        super().__init__(kind)
        self.kind = kind


def note_failure(stream, arm, side, pattern, exc):
    """Collect one failed cell; returns "expected" (allowlisted) or "failed"."""
    pat = pattern if isinstance(pattern, str) else repr(pattern)
    cause = getattr(exc, "cause", "unknown")
    with _FAILED_LOCK:
        for st in (stream, "*"):
            reason = EXPECTED_FAILURES.get((st, pat))
            if reason is not None:
                EXPECTED_CELLS.append((stream, arm, side, pat, cause, reason))
                return "expected"
        FAILED_CELLS.append((stream, arm, side, pat, cause))
    return "failed"


def cell_compile(fn, stream, arm, side, pattern, *args, **kw):
    """Run one compile call of a sweep cell; a CompileFailure is collected and
    re-raised as CellFailed (the caller drops the cell, never compares it)."""
    try:
        return fn(*args, **kw)
    except CompileFailure as e:
        raise CellFailed(note_failure(stream, arm, side, pattern, e))


def failed_cells_trailer():
    """(lines, red): the trailer naming every failed cell, and whether any
    UNEXPECTED one exists (the run is then RED whatever else passed)."""
    lines = []
    if FAILED_CELLS:
        lines.append(f"emit_sweep: FAILED CELLS ({len(FAILED_CELLS)}): a pcrec compile timed out, "
                     "was killed or crashed; the cell was NOT compared and the run is RED")
        for st, arm, side, pat, cause in sorted(FAILED_CELLS, key=repr):
            lines.append(f"  FAILED stream={st} arm={arm} side={side} cause={cause} pattern={pat[:100]}")
    if EXPECTED_CELLS:
        lines.append(f"emit_sweep: EXPECTED FAILURES ({len(EXPECTED_CELLS)}, EXPECTED_FAILURES allowlist):")
        for st, arm, side, pat, cause, reason in sorted(EXPECTED_CELLS, key=repr):
            lines.append(f"  EXPECTED stream={st} arm={arm} side={side} cause={cause} "
                         f"pattern={pat[:100]} ({reason})")
    return lines, bool(FAILED_CELLS)


def resolve_cc(tree):
    """ONE implementation lives in tests/lib/cc_resolve.sh; this shells out
    to it rather than re-deriving GNU-gcc resolution a second time in
    python (an explicit CC in the environment always wins, unchanged)."""
    if os.environ.get("CC"):
        return os.environ["CC"]
    script = os.path.join(tree, "tests", "lib", "cc_resolve.sh")
    rc, out, err = run(
        ["bash", "-c", f"source {script!r} >/dev/null 2>&1; echo \"$CC\""],
        timeout=15)
    cc = out.decode().strip()
    return cc or "gcc"


def build_from_rev(repo_for_archive, rev, out_dir, cc, label, timeout=600,
                   cflags=None):
    """git archive REV | tar -x into out_dir/src_<label>, then `make -j4
    CC=$cc` (plus `CFLAGS=$cflags` when given -- [START-TABLE] C0's
    pass-through, so a `-D` define such as -DPCREC_CAND_TRACE reaches a
    side; the caller passes the SAME cflags to both sides). Returns
    (bin_path, src_dir). Never touches any live build/ directory -- this is
    always a fresh extraction into scratch."""
    src_dir = os.path.join(out_dir, f"src_{label}")
    if os.path.exists(src_dir):
        shutil.rmtree(src_dir)
    os.makedirs(src_dir, exist_ok=True)
    log(f"[emit_sweep] archiving {rev} ({label}) into {src_dir} ...")
    p1 = subprocess.Popen(["git", "-C", repo_for_archive, "archive", rev],
                           stdout=subprocess.PIPE)
    with tarfile.open(fileobj=p1.stdout, mode="r|") as tf:
        tf.extractall(src_dir)
    rc = p1.wait(timeout=timeout)
    if rc != 0:
        raise RuntimeError(f"git archive {rev} failed (rc={rc})")
    log(f"[emit_sweep] building {label} (CC={cc} CFLAGS={cflags or '<default>'}) ...")
    make_argv = ["make", "-j4", f"CC={cc}"] + ([f"CFLAGS={cflags}"] if cflags else [])
    r = subprocess.run(make_argv, cwd=src_dir,
                        capture_output=True, timeout=timeout)
    if r.returncode != 0:
        sys.stderr.write(r.stdout.decode(errors="replace"))
        sys.stderr.write(r.stderr.decode(errors="replace"))
        raise RuntimeError(f"make failed for {label} ({rev}) rc={r.returncode}")
    bin_path = os.path.join(src_dir, "build", "pcrec")
    if not os.path.exists(bin_path):
        raise RuntimeError(f"{bin_path} missing after build ({label})")
    return bin_path, src_dir


def find_files(tree_dir, suffixes):
    out = []
    tests_dir = os.path.join(tree_dir, "tests")
    for dirpath, _, filenames in os.walk(tests_dir):
        for fn in filenames:
            if fn.endswith(suffixes):
                out.append(os.path.join(dirpath, fn))
    return sorted(out)


# The `.rxt` files under tests/ that hold no patterns (analysis bundles, which
# --list-source refuses): the only files the corpus enumeration skips.
NOT_PATTERN_FILES = (
    "tests/findings/golden/basic_freq_bigram.rxt",
    "tests/findings/golden/invalid_utf8_freq.rxt",
    "tests/findings/golden/utf8_mixed_all.rxt",
)


def list_source_rows(pcrec_bin, rxt_file, timeout):
    """The `pattern` / `pattern-esc` rows of one `.rxt` file, each a dict keyed
    by --list-source's own column names, the values as printed (escaped). A file
    `pcrec_bin` cannot list ends the run: its rows would otherwise leave the
    population without a word."""
    rc, out, err = run([pcrec_bin, "--list-source", rxt_file], timeout)
    if rc != 0:
        raise SystemExit(f"emit_sweep: CANNOT LIST {rxt_file} with {pcrec_bin} (rc={rc}): "
                         f"{_err_tail(err)} (is the binary older than the corpus?)")
    header, rows = None, []
    # Rows end at "\n" alone: str.splitlines() also cuts at U+0085 and U+2028,
    # which a pattern may hold and the listing prints as they are.
    for line in out.decode("utf-8", errors="surrogateescape").split("\n"):
        if line.startswith("#kind\t"):
            header = line[1:].split("\t")
        elif line.startswith(("pattern\t", "pattern-esc\t")):
            fields = line.split("\t")
            if header is None or len(fields) != len(header):
                raise SystemExit(f"emit_sweep: CANNOT LIST {rxt_file} with {pcrec_bin}: "
                                 f"a row does not fit the header: {line[:120]!r}")
            rows.append(dict(zip(header, fields)))
    return rows


def list_source_patterns(pcrec_bin, rxt_file, timeout):
    """(kind, pattern bytes) of each block of one `.rxt` file."""
    return [(r["kind"], decode_escape(r["pattern"])) for r in list_source_rows(pcrec_bin, rxt_file, timeout)]


def corpus_rows(list_source_bin, tree_dir, timeout):
    """(relative path, list_source_rows row) of every block under tests/. The
    one walk every corpus population is read through (known_issues K257)."""
    for f in find_files(tree_dir, (".rxt",)):
        rel = os.path.relpath(f, tree_dir)
        if rel not in NOT_PATTERN_FILES:
            for r in list_source_rows(list_source_bin, f, timeout):
                yield rel, r


class OwnFeatures(bytes):
    """The pattern of a row whose `features` line names a module `all` leaves
    out ([FEATURE-MIX]: `bool-ops`, whose `&` is an ordinary character under
    `all`). Every argv stream compiles it with `features`, its row's own list.
    Never equal to the same text as plain bytes: they are two programs."""
    def __new__(cls, text, features):
        self = super().__new__(cls, text)
        self.features = features
        return self

    def __eq__(self, other):
        return isinstance(other, OwnFeatures) and bytes.__eq__(self, other) and self.features == other.features

    def __ne__(self, other):
        return not self == other

    def __hash__(self):
        return hash((bytes(self), self.features))


def features_of(pattern):
    """The `--features` value an argv stream compiles `pattern` with."""
    return getattr(pattern, "features", "all")


def by_name_modules(pcrec_bin, timeout):
    """The modules only their own name enables, off `pcrec --list-syntax`
    (empty for a binary older than the first of them)."""
    rc, out, err = run([pcrec_bin, "--list-syntax"], timeout)
    if rc != 0:
        raise SystemExit(f"emit_sweep: {pcrec_bin} --list-syntax failed: {_err_tail(err)}")
    hdr, mods = None, set()
    for line in out.decode("utf-8", "replace").split("\n"):
        c = line.split("\t")
        if line.startswith("#kind\t"):
            hdr = {n: i for i, n in enumerate(line[1:].split("\t"))}
        elif hdr and len(c) == len(hdr) and "by-name" in c[hdr["flags"]].split("|"):
            mods.add(c[hdr["module"]])
    if hdr is None:
        raise SystemExit(f"emit_sweep: {pcrec_bin} --list-syntax has no header line")
    return mods


def enumerate_corpus(list_source_bin, tree_dir, timeout):
    named = by_name_modules(list_source_bin, timeout)
    out = []
    for rel, r in corpus_rows(list_source_bin, tree_dir, timeout):
        pat, own = decode_escape(r["pattern"]), r.get("features") or ""
        out.append((rel, r["kind"], OwnFeatures(pat, own) if named & set(own.split(",")) else pat))
    return out


def with_known_features(patterns, bins, timeout):
    """`patterns`, the OwnFeatures rows compiled as plain `all` where one of
    `bins` does not know the module (a reference older than it): said, never
    left to read as a refusal of one side."""
    lists = {features_of(p[2]) for p in patterns if isinstance(p[2], OwnFeatures)}
    # no such row, no question: a binary is asked only for what a row needs (K187b's stub has no --list-syntax)
    have = [by_name_modules(b, timeout) for b in bins] if lists else []  # raises on a failure
    named = set().union(*have)
    unknown = {f for f in lists if any(set(f.split(",")) & named - h for h in have)}
    n = sum(features_of(p[2]) in unknown for p in patterns)
    log(f"[emit_sweep] rows compiled with their own features: "
        f"{sum(isinstance(p[2], OwnFeatures) for p in patterns) - n}"
        + (f"; {n} more under `all` alone, where their operators are ordinary characters: "
           f"a side does not know {', '.join(sorted(unknown))}" if n else ""))
    return [(f, k, bytes(p)) if features_of(p) in unknown else (f, k, p) for f, k, p in patterns]


# ---------------------------------------------------------------------------
# The four streams. Each compile_stream* returns (ok: bool, content: bytes
# or None, err_tail: str).

def _err_tail(b, n=200):
    return b.decode("utf-8", errors="replace").strip().replace("\n", " | ")[:n]


# [REL-1.10]/D118: REF is built from an arbitrary `git archive REV` and may
# predate the gcc-shaped CLI flip; WORKING is usually the tree's own current
# build but can itself be `--bin`/a second REVISION. Neither side's dialect
# can be assumed, so each binary is probed ONCE (its own --help text names
# --pattern iff this build has it) and cached, rather than hard-coding one
# grammar for both sides the way this file did before the flip existed.
_dialect_cache = {}


def pcrec_speaks_pattern_flag(pcrec_bin):
    """True iff `pcrec_bin` understands --pattern / a positional FILE
    operand (D118) rather than the retired positional-pattern / --source
    grammar."""
    if pcrec_bin not in _dialect_cache:
        try:
            r = subprocess.run([pcrec_bin, "--help"], capture_output=True,
                               text=True, timeout=10)
            # "--pattern" alone, never "--pattern-esc" (a flag every
            # pre-D118 build also has, which made a naive substring test
            # false-positive on the OLD grammar during this fix's own
            # first validation run).
            import re as _re
            _dialect_cache[pcrec_bin] = bool(_re.search(r'--pattern(?!-)', r.stdout + r.stderr))
        except Exception:
            _dialect_cache[pcrec_bin] = True   # assume current grammar
    return _dialect_cache[pcrec_bin]


def opt_argv(extra):
    """THE ONE SPLICE POINT for every option an arm, `--extra` or
    `--extra-base` adds to a compile ([START-TABLE] C0). Every argv builder
    below calls it, so a plumbing loss is one loss for all of them -- and the
    DIFFER floors, the null arm and the asserted zeros are what catch it
    (tests/mech's emitsweep rows plant exactly that loss here)."""
    return [a.decode("utf-8", "surrogateescape") if isinstance(a, bytes) else a
            for a in extra]


def _pattern_argv(pcrec_bin, pattern):
    return ["--pattern", pattern] if pcrec_speaks_pattern_flag(pcrec_bin) else ["--", pattern]


def compile_stream_c(pcrec_bin, pattern, timeout, engine=None, extra=(),
                     want_err=False):
    argv = [pcrec_bin, "-p", "rx", "--features", features_of(pattern)]
    if engine:
        argv.append(f"--engine={engine}")
    argv += opt_argv(extra)
    # `-o -` on BOTH sides on purpose: the emitted .c carries `#include "<basename>.h"`
    # derived from -o, so writing a.c vs b.c reads 100% movers with an innocent compiler
    # (the -o basename trap, fifth instance: dd8_report.md §3.1). Vary NOTHING the artifact
    # can observe; the composition arm likewise writes fixture-named files into fresh dirs.
    argv += ["-o", "-"]
    argv += _pattern_argv(pcrec_bin, pattern)
    rc, out, err = run(argv, timeout)
    ok, out, tail = compile_ok(rc, out, err, f"stream c {pattern!r} {pcrec_bin}")
    if want_err:
        # the trace stream: stderr is the trace, NEVER mixed into the artifact
        return ok, out, err
    return ok, out, tail


def compile_stream_ir(pcrec_bin, pattern, timeout, extra=()):
    argv = [pcrec_bin, "--features", features_of(pattern), "--engine=vm"] + opt_argv(extra) + ["--emit-ir"]
    argv += _pattern_argv(pcrec_bin, pattern)
    rc, out, err = run(argv, timeout)
    return compile_ok(rc, out, err, f"stream {pattern!r} {pcrec_bin}")


# [CHECKERS] U3 step 3 THE DECLINE NORMALIZER (docs/design/checkers/checkers.md U3,
# GU1, r194 F1; `--decline-normalize`): a compile whose lookaround DFA was
# DECLINED differs from today's ONLY in THE STAMP LINE SET, and this is ONE
# table of (stream kind, line pattern) rows built from that set's two
# derivations (`git grep 'fit\.why\|st->why\|st\.why' -- src/gen`, and
# docs/dev/lanes/u3plan_evidence/rev111_surfaces.sh RUN on every surface):
# the artifact's three lines (four under -fcomments), the facts listing's two
# rows per encoding, `--emit-ir`'s role line. A pattern whose WORKING side
# carries the stream's decline mark and whose two sides are equal once both
# lose these rows is a DECLINE, counted apart from the movers; any other
# difference stays a mover. No hand-listed fifth line: a line the
# derivations find is a new row here.
DECLINE_MARK = {
    "c": re.compile(rb'^#define [A-Za-z0-9_]+_ENGINE_SEL "declined-lookaround-dfa"$', re.M),
    "facts": re.compile(rb'^[a-z0-9]+\t[A-Za-z0-9_]+_ENGINE_SEL\t"declined-lookaround-dfa"$', re.M),
    "ir": re.compile(rb'^engine\t[a-z]+\tforced by: lookaround DFA: ', re.M),
}
DECLINE_NORM = (
    ("c", re.compile(rb'^#define [A-Za-z0-9_]+_ENGINE_SEL .*\n', re.M)),
    ("c", re.compile(rb'^#define [A-Za-z0-9_]+_ENGINE_WHY .*\n', re.M)),
    ("c", re.compile(rb'^    \.engine_why = .*\n', re.M)),
    ("c", re.compile(rb'^/\* Engine: [a-z]+ \(forced by: .*\n', re.M)),
    ("facts", re.compile(rb'^[a-z0-9]+\t[A-Za-z0-9_]+_ENGINE_SEL\t.*\n', re.M)),
    ("facts", re.compile(rb'^[a-z0-9]+\t[A-Za-z0-9_]+_ENGINE_WHY\t.*\n', re.M)),
    ("ir", re.compile(rb'^engine\t[a-z]+\tforced by: .*\n', re.M)),
)
DECLINE_NORMALIZE = False


def decline_kind(stream):
    if stream in ("c-default", "c-vm"):
        return "c"
    if stream == "facts":
        return "facts"
    if stream == "emit-ir-vm" or (stream or "").startswith("emit-ir-auto"):
        return "ir"
    return None


def decline_normalized(kind, blob):
    for k, rx in DECLINE_NORM:
        if k == kind:
            blob = rx.sub(b"", blob)
    return blob


# [FLAG-DEMOTE] THE TWO-BINARY COMPARISON'S DECLARED DIFFERENCES (map rev 2.1
# G6): under `--axis-arm AXIS`, a demoted lever may differ from the parent's
# old flag ONLY in the lines named here, per stream kind; each rule rewrites
# the two sides' line to one form. A pattern equal after the rewrite is
# counted apart from the movers (AXIS-DECLARED); a declared axis whose count is
# ZERO over a stream the rule names is red (the line vanished).
def _spelling_rule(axis):
    """an emit-ir line naming the denying spelling: the working side's lever
    is rewritten to the reference's old flag"""
    rx = re.compile(rb"--harness=no-" + axis.encode())
    return lambda a, b: (a, rx.sub(b"-fno-" + axis.encode(), b))


_FLAGS_LINE = re.compile(rb"^(    \.flags = )([0-9]+)(ULL,)$", re.M)
# The measured-size figures an artifact quotes for a DECLINED attempt
# (compile.c's FIT_CARRY_SIZEWHY / FIT_CARRY_LOOKWHY texts): limits.md §8.1
# measures every non-comment byte, so the declined attempt's figure counts its
# own `.flags` line (map G6 3/4's size-figure class, lane flagtri).
_SIZE_FIGURES = (
    re.compile(rb"(dfa over the emitted-size cap: )([0-9]+)( bytes \(limit )"),
    re.compile(rb"(lookaround DFA: emitted size )([0-9]+)( > )"),
)


def _flags_bit_rule(bit):
    """the artifact's `.flags = NULL` line: the old flag was a KEPT bit (its
    value carried it), the internal key has no bit (map R3), so the bit is
    cleared on the REFERENCE side's value. A declined attempt's quoted size
    counted that line, so the reference's figure drops by exactly the
    value's digit-count change (G6 3/4, size-figure class); any other size
    difference stays a mover."""
    def rule(a, b):
        m = _FLAGS_LINE.search(a)
        if m is None:
            return a, b
        v = int(m.group(2))
        d = len(str(v)) - len(str(v & ~(1 << bit)))
        a = _FLAGS_LINE.sub(lambda m: m.group(1) + str(int(m.group(2)) & ~(1 << bit)).encode()
                            + m.group(3), a)
        if d:
            for rx in _SIZE_FIGURES:
                a = rx.sub(lambda m: m.group(1) + str(int(m.group(2)) - d).encode() + m.group(3), a)
        return a, b
    return rule


AXIS_ARM_DECLARED = {
    # G6 1/2: emit_vm.c's possessify and prune-ceiling rows name the denying spelling
    "possessify": (("ir", _spelling_rule("possessify")),),
    "length-prune": (("ir", _spelling_rule("length-prune")),),
    # G6 3/4: bits 12 and 50 leave `kept` (map R3)
    "atomic-discharge": (("c", _flags_bit_rule(12)),),
    "poss-ctx-follow": (("c", _flags_bit_rule(50)),),
}
AXIS_ARM = None


def axis_declared_equal(stream, c_a, c_b):
    rules = AXIS_ARM_DECLARED.get(AXIS_ARM or "", ())
    kind = decline_kind(stream)
    mine = [fn for k, fn in rules if k == kind]
    if not mine or c_a is None or c_b is None:
        return False
    for fn in mine:
        c_a, c_b = fn(c_a, c_b)
    return c_a == c_b


def decline_equal(stream, c_a, c_b):
    """True when the WORKING side (c_b) is a declined lookaround DFA that
    differs from the reference only in the stamp line set."""
    kind = decline_kind(stream)
    if kind is None or c_a is None or c_b is None or not DECLINE_MARK[kind].search(c_b):
        return False
    return decline_normalized(kind, c_a) == decline_normalized(kind, c_b)


# [CHECKERS] U3 step 3d-C THE TWIN NORMALIZER (`--twin-normalize`, lane
# u3bc): the one twin rule writes every entry another emitted entry calls as
# its static twin `<p>__<entry>`, adds an exported one-line forwarder, a
# `static` line and a twin prototype, and steps the abi. Both sides lose the
# forwarders, the twin prototypes and `static` lines, the twins are renamed
# back to their public names and the abi number is masked where it is
# printed; a C pattern whose two sides are then equal is a TWIN, counted apart
# from the movers. Any other difference (a selection, a program, a table)
# stays a mover. A prefix may hold single underscores (`log_base`; `__` is
# reserved, cli.md §1.6).
def _param_names(params):
    """The parameter NAMES of a C parameter list, in order (`const rx_ctx *ctx`
    -> ctx, `ptrdiff_t (*capture_spans)[2]` -> capture_spans)."""
    names = []
    for p in params.split(b","):
        m = re.search(rb"\(\s*\*\s*(\w+)\s*\)", p) or re.search(rb"(\w+)\s*(?:\[[^\]]*\]\s*)?$", p.strip())
        names.append(m.group(1) if m else None)
    return names


def _forwarder_row(m):
    """A forwarder (`<p>_X(params) { return <p>__X(args); }`) is deleted only
    when its call passes its own parameters in order [r204 CHECK-6]: one that
    passes the wrong arguments is text a mover keeps."""
    args = [a.strip() for a in m.group(4).split(b",")] if m.group(4).strip() else []
    if _param_names(m.group(3)) == args:
        return b""
    return m.group(0)


TWIN_NORM = (
    (re.compile(rb'^(?:int|ptrdiff_t|size_t) ((?:[A-Za-z0-9]+(?:_[A-Za-z0-9]+)*))_([a-z][a-z_]*)\(([^;{}]*)\)\n'
                rb'\{\n    return \1__\2\(([^\n]*)\);\n\}\n', re.M), _forwarder_row),
    (re.compile(rb'^static (?:int|ptrdiff_t|size_t) (?:[A-Za-z0-9]+(?:_[A-Za-z0-9]+)*)__[a-z][a-z_]*\([^;{}]*\);\n', re.M), b""),
    (re.compile(rb'^static\n', re.M), b""),
    (re.compile(rb'^static ((?:int|ptrdiff_t|size_t) (?:[A-Za-z0-9]+(?:_[A-Za-z0-9]+)*)__[a-z][a-z_]*\()', re.M), rb"\1"),
    (re.compile(rb'\b((?:[A-Za-z0-9]+(?:_[A-Za-z0-9]+)*))__([a-z][a-z_]*)\b'), rb"\1_\2"),
    (re.compile(rb'\(abi [0-9]+\)'), b"(abi N)"),
    (re.compile(rb'PCREC_([A-Z0-9]+)_ABI_H \+ 0\) != [0-9]+'), rb"PCREC_\1_ABI_H + 0) != N"),
    (re.compile(rb'^#define PCREC_([A-Z0-9]+)_ABI_H [0-9]+$', re.M), rb"#define PCREC_\1_ABI_H N"),
    (re.compile(rb'^    \.abi = [0-9]+,$', re.M), b"    .abi = N,"),
)
TWIN_NORMALIZE = False


def twin_normalized(blob):
    for rx, rep in TWIN_NORM:
        blob = rx.sub(rep, blob)
    return blob


def twin_equal(stream, c_a, c_b):
    """True when a C stream's two sides differ only by the one twin rule."""
    if decline_kind(stream) != "c" or c_a is None or c_b is None:
        return False
    return twin_normalized(c_a) == twin_normalized(c_b)


# `--facts-encodings` ([RUN-POS-SET] B0 part 3, lane altbuild): the listing's
# encoding list; `byte` alone holds a utf8-only change to the byte half.
FACTS_ENCODINGS = "byte,utf8"


def compile_stream_facts(pcrec_bin, pattern, timeout):
    """Stream 6: the facts listing for BOTH encodings in one call -- so no
    `--extra` (an `-e` there would fight the listing's own encoding list)."""
    argv = [pcrec_bin, "--features", features_of(pattern), "--emit-facts=" + FACTS_ENCODINGS]
    argv += _pattern_argv(pcrec_bin, pattern)
    rc, out, err = run(argv, timeout)
    return compile_ok(rc, out, err, f"stream {pattern!r} {pcrec_bin}")


def run_composition(pcrec_bin, rxt_file, out_root, tag, timeout, extra=()):
    """A FILE operand (post-D118) or `--source FILE` (pre-D118) -o <fresh
    dir>, whichever `pcrec_bin` speaks; returns (rc, {filename: bytes})."""
    outdir = os.path.join(out_root, tag)
    os.makedirs(outdir, exist_ok=True)
    if pcrec_speaks_pattern_flag(pcrec_bin):
        argv = [pcrec_bin, "--features", "all"] + opt_argv(extra) + [rxt_file, "-o", outdir]
    else:
        argv = [pcrec_bin, "--features", "all"] + opt_argv(extra) + ["--source", rxt_file, "-o", outdir]
    rc, out, err = run(argv, timeout)
    if compile_verdict(rc, err) == "failure":
        raise compile_failure(rc, err, f"composition {rxt_file} {pcrec_bin}")
    artifacts = {}
    if os.path.isdir(outdir):
        for fn in sorted(os.listdir(outdir)):
            fp = os.path.join(outdir, fn)
            if os.path.isfile(fp):
                with open(fp, "rb") as fh:
                    artifacts[fn] = fh.read()
    return rc, artifacts, ("" if rc == 0 else _err_tail(err))


# ---------------------------------------------------------------------------
# Diff helper

def first_diff_hunk(a, b, n=6):
    a_lines = a.decode("utf-8", errors="backslashreplace").splitlines()
    b_lines = b.decode("utf-8", errors="backslashreplace").splitlines()
    import difflib
    d = list(difflib.unified_diff(a_lines, b_lines, lineterm="", n=1))
    hunk = []
    seen_at = False
    for line in d:
        if line.startswith("@@"):
            if seen_at:
                break
            seen_at = True
        hunk.append(line)
        if len(hunk) >= n and seen_at:
            break
    return "\n".join(hunk[:n])


# ---------------------------------------------------------------------------
# Sweep engine

class StreamResult:
    def __init__(self, name):
        self.name = name
        self.population = 0
        self.both_ok = 0
        self.both_refuse = 0
        self.movers = []       # list of (key, hunk)
        self.declines = []     # [CHECKERS] U3 --decline-normalize: keys that moved only in the stamp line set
        self.twins = []        # [CHECKERS] U3 3d-C --twin-normalize: keys that moved only by the one twin rule
        self.axis_declared = []  # [FLAG-DEMOTE] G6: keys that moved only in the axis arm's declared lines
        self.declared_patterns = 0   # --facts-declared-moves: patterns whose listing moved as declared
        self.declared_moves = 0      # ... and the rows that moved
        self.asymmetric = []   # list of (key, side_ok_a, side_ok_b, err_a, err_b)
        self.failed = []       # K187: keys of cells whose compile FAILED (collected; RED)
        self.expected_failed = []   # ... allowlisted in EXPECTED_FAILURES (not red)
        self.mirrored = False  # both sides one binary: identity trivial
        self.hash_a = {}       # pattern index -> sha256 of side a's output
        self.hash_b = {}
        self.census_hits = None  # set of keys whose REF artifact is a census hit (None: no census)
        # [DEC-FALLBACK] B0: per-side tag tallies of a TALLY stream (emit-ir-auto's
        # listing token, stderr's refusals), and the patterns carrying each tag
        # (a manifest names one). None: the stream has no tally.
        self.tags = None         # [Counter side a, Counter side b]
        self.tag_pats = None     # [{tag: set(pattern)} side a, side b]


# [MEMFN] R4h census (lane advnorm): `--census-ref-re FILE` names a file of
# regexes (one per line, re.M) read off the REFERENCE side's artifact text. A
# mover must be a census hit and a census hit must be a mover -- a text census
# that is independent of the diff (the instrument that says WHICH artifacts a
# declared text mover may touch), 0 off-diagonal in both directions.
CENSUS_RES = None


def census_hit(text):
    if CENSUS_RES is None or text is None:
        return False
    if isinstance(text, bytes):
        text = text.decode("utf-8", "replace")
    return any(r.search(text) for r in CENSUS_RES)


def same_binary(bin_a, bin_b):
    """Both sides are one file: compile once and mirror (a MEASUREMENT run;
    identity is trivial and the report says so)."""
    return os.path.realpath(bin_a) == os.path.realpath(bin_b)


def sha(b):
    return hashlib.sha256(b).hexdigest() if b is not None else None


def facts_diff_keys(c_a, c_b):
    """The `kind\tKEY` heads of the lines that differ between two facts
    listings (a line-count change is reported as the key `<LINECOUNT>`)."""
    al = c_a.decode("utf-8", "replace").splitlines()
    bl = c_b.decode("utf-8", "replace").splitlines()
    if len(al) != len(bl):
        return {"<LINECOUNT>"}
    return {"\t".join(x.split("\t")[:2]) for x, y in zip(al, bl) if x != y}


FACTS_COLUMNS = ("encoding", "fact", "grain", "epoch", "status", "used", "value", "why", "note")


def parse_fact_moves(spec):
    """`--facts-declared-moves FACT:COLUMN:FROM>TO[,...]` -> [(fact, column
    index, from, to)]. The facts listing's data rows are tab-separated in
    FACTS_COLUMNS order (docs/spec/facts_listing.md)."""
    moves = []
    for item in spec.split(","):
        fact, col, ft = item.split(":", 2)
        frm, to = ft.split(">", 1)
        # [RUN-POS-SET] stage 2p (lane altbuild): `FACT:row:>new` declares
        # a NEW fact, one listing row per encoding the REF listing lacks.
        if col == "row":
            moves.append((fact, None, frm, to))
            continue
        # [COVER-CAP] stage 1 (lane covs1): `FACT:row:gone>` declares a GONE
        # fact (one REF row per encoding, none in NEW); `NAME:section:>new` a
        # NEW `#section NAME` block (in NEW only, absent from REF).
        if col == "section":
            moves.append((fact, "section", frm, to))
            continue
        moves.append((fact, FACTS_COLUMNS.index(col), frm, to))
    return moves


def facts_declared_delta(c_a, c_b, moves):
    """Judges two facts listings (REF, NEW) against DECLARED moves, BOTH WAYS:
    (problems, n_moved). Every data row of NEW equals REF's row except the
    declared moves' cells (REF's FROM -> NEW's TO, the rest of the row
    identical), and EVERY REF row of a declared fact whose cell is FROM has
    moved (a declared move that did not happen is a problem, as is an
    undeclared line, an added or removed line, and a row of a declared fact
    that moved by a cell other than the declared one). Comment and section
    lines must be identical."""
    al = c_a.decode("utf-8", "replace").splitlines()
    bl = c_b.decode("utf-8", "replace").splitlines()
    problems, n = [], 0
    # A declared NEW fact (`FACT:row:>new`): REF has no row of it, NEW has
    # exactly one per encoding REF lists; those rows leave NEW and the rest
    # is judged as before.
    new_facts = {m[0] for m in moves if m[1] is None and m[2] != "gone"}
    gone_facts = {m[0] for m in moves if m[1] is None and m[2] == "gone"}
    new_sections = {m[0] for m in moves if m[1] == "section"}
    moves = [m for m in moves if m[1] is not None and m[1] != "section"]
    def drop_section(lines, name):
        """lines without the `#section NAME` block (to the next section or
        the end), and whether it was there"""
        out, inside, seen = [], False, False
        for line in lines:
            if line.startswith("#section "):
                inside = line.split()[1] == name
                seen = seen or inside
            if not inside:
                out.append(line)
        return out, seen
    for ns in sorted(new_sections):
        al, in_ref = drop_section(al, ns)
        bl, in_new = drop_section(bl, ns)
        if in_ref:
            problems.append("declared-new section %s already in REF" % ns)
        if not in_new:
            problems.append("declared-new section %s absent from NEW" % ns)
        else:
            n += 1
    if gone_facts:
        def fact_of_g(line):
            f = line.split("\t")
            return f[1] if not line.startswith("#") and len(f) > 1 else None
        encs_g = {line.split("\t")[0] for line in bl
                  if not line.startswith("#") and line.strip() and len(line.split("\t")) > 1}
        for gf in sorted(gone_facts):
            if any(fact_of_g(y) == gf for y in bl):
                problems.append("declared-gone fact %s still in NEW" % gf)
            got = [x.split("\t")[0] for x in al if fact_of_g(x) == gf]
            if sorted(got) != sorted(encs_g & {"byte", "utf8"}):
                problems.append("declared-gone fact %s: REF rows for %s, want one per %s"
                                % (gf, ",".join(got) or "none", ",".join(sorted(encs_g & {"byte", "utf8"}))))
            elif got:
                n += 1
        al = [x for x in al if fact_of_g(x) not in gone_facts]
    if new_facts:
        def fact_of(line):
            f = line.split("\t")
            return f[1] if not line.startswith("#") and len(f) > 1 else None
        encs = {line.split("\t")[0] for line in al
                if not line.startswith("#") and line.strip() and len(line.split("\t")) > 1}
        for nf in sorted(new_facts):
            if any(fact_of(x) == nf for x in al):
                problems.append("declared-new fact %s already in REF" % nf)
            got = [y.split("\t")[0] for y in bl if fact_of(y) == nf]
            if sorted(got) != sorted(encs & {"byte", "utf8"}):
                problems.append("declared-new fact %s: rows for %s, want one per %s"
                                % (nf, ",".join(got) or "none", ",".join(sorted(encs & {"byte", "utf8"}))))
            elif got:
                n += 1
        bl = [y for y in bl if fact_of(y) not in new_facts]
    if len(al) != len(bl):
        return problems + ["line count %d -> %d" % (len(al), len(bl))], 0
    by_fact = {}
    for m in moves:
        by_fact.setdefault(m[0], []).append(m)
    for x, y in zip(al, bl):
        if x.startswith("#") or not x.strip():
            if x != y:
                problems.append("comment line moved: %r" % x[:60])
            continue
        fx, fy = x.split("\t"), y.split("\t")
        decl = by_fact.get(fx[1]) if len(fx) > 1 else None
        if not decl:
            if x != y:
                problems.append("undeclared row moved: %s" % "\t".join(fx[:2]))
            continue
        want = list(fx)
        for _, col, frm, to in decl:
            if want[col] == frm:
                want[col] = to
        if fy != want:
            problems.append("%s row is not the declared move of REF's (%s)"
                            % ("\t".join(fx[:2]), "unmoved" if fy == fx else "other change"))
        elif want != fx:
            n += 1
    return problems, n


def argv_stream_task(compile_fn, item, bin_a, bin_b, mirror, timeout,
                     census_fn=None, declared_keys=None, tally_fn=None,
                     declared_moves=None, stream=None):
    """ONE pattern of an argv stream, compared INSIDE the worker so only a
    small tuple (never the artifacts) crosses back to the merge:
    (key, ok_a, ok_b, hash_a, hash_b, hunk, err_a, err_b, hit, tags_a,
    tags_b, pattern); hunk is None unless both sides compiled and their bytes
    differ; tags are tally_fn's reading of each side's content (None without
    one)."""
    f, kind, pat = item
    key = f"{f}:{kind}:{pat[:60]!r}"
    try:
        return _argv_stream_cell(compile_fn, f, kind, pat, key, bin_a, bin_b, mirror, timeout,
                                 census_fn, declared_keys, tally_fn, declared_moves, stream)
    except CellFailed as cf:
        # a failed cell is dropped from the comparison (never neutral, never
        # a refusal); its row carries the tag the merge counts it under
        return key, False, False, None, None, None, "", "", False, None, None, pat, 0, False, cf.kind


def _argv_stream_cell(compile_fn, f, kind, pat, key, bin_a, bin_b, mirror, timeout,
                      census_fn, declared_keys, tally_fn, declared_moves, stream):
    ok_a, c_a, e_a = cell_compile(compile_fn, stream, "-", ("ref+working" if mirror else "ref"),
                                  pat, bin_a, pat, timeout)
    if mirror:
        ok_b, c_b, e_b = ok_a, c_a, e_a
    else:
        ok_b, c_b, e_b = cell_compile(compile_fn, stream, "-", "working", pat, bin_b, pat, timeout)
    hunk = first_diff_hunk(c_a, c_b) if ok_a and ok_b and c_a != c_b else None
    declined = False
    if hunk is not None and DECLINE_NORMALIZE and decline_equal(stream, c_a, c_b):
        hunk, declined = None, True
    # a TWIN rides the `declined` slot as the value "twin" (one tuple shape)
    if hunk is not None and TWIN_NORMALIZE and twin_equal(stream, c_a, c_b):
        hunk, declined = None, "twin"
    # [FLAG-DEMOTE] G6: an axis arm's declared line, the value "axis"
    if hunk is not None and AXIS_ARM and axis_declared_equal(stream, c_a, c_b):
        hunk, declined = None, "axis"
    if census_fn is None:
        hit = ok_a and census_hit(c_a)
    else:
        # The stream's own listing carries no loop text, so the census is read
        # off the REF side of a DIFFERENT artifact of the same pattern
        # (`census_fn`), and a mover only counts as explained when every line
        # that moved is one of the stream's DECLARED keys.
        hit = False
        if ok_a and CENSUS_RES is not None:
            # per ENCODING: a listing's `utf8` program is the --engine=vm -e utf8
            # artifact's, not the byte one's
            for enc in ("byte", "utf8"):
                if ("%s\tRX_VM_PROGRAM_BYTES\t" % enc).encode() not in c_a:
                    continue
                ok_c, c_c, _ = cell_compile(census_fn, stream, "census-" + enc, "ref", pat,
                                            bin_a, pat, timeout, enc)
                hit = hit or (ok_c and census_hit(c_c))
        if hunk is not None and declared_keys is not None:
            if not facts_diff_keys(c_a, c_b) <= declared_keys:
                hit = False
    n_declared = 0
    if declared_moves is not None and ok_a and ok_b:
        problems, n_declared = facts_declared_delta(c_a, c_b, declared_moves)
        hunk = "\n".join(problems[:6]) if problems else None
    tags_a = tags_b = None
    if tally_fn is not None:
        tags_a = tally_fn(c_a)
        tags_b = tags_a if mirror else tally_fn(c_b)
    return key, ok_a, ok_b, sha(c_a), sha(c_b), hunk, e_a, e_b, hit, tags_a, tags_b, pat, n_declared, declined, None


def merge_argv_stream(name, rows, mirror):
    """Fold one stream's per-pattern rows (in pattern order) into a
    StreamResult -- the same arithmetic the per-stream sweep always did."""
    res = StreamResult(name)
    res.population = len(rows)
    res.mirrored = mirror
    if CENSUS_RES is not None:
        res.census_hits = set()
    if any(r[9] is not None for r in rows):
        res.tags = [collections.Counter(), collections.Counter()]
        res.tag_pats = [collections.defaultdict(set), collections.defaultdict(set)]
    for idx, (key, ok_a, ok_b, h_a, h_b, hunk, e_a, e_b, hit, tags_a, tags_b, pat, n_declared, declined,
              failed) in enumerate(rows):
        if failed:
            # K187: a failed cell is counted apart: not reach, not a refusal,
            # not asymmetric, not a comparison
            (res.failed if failed == "failed" else res.expected_failed).append(key)
            res.hash_a[idx], res.hash_b[idx] = None, None
            continue
        if declined == "twin":
            res.twins.append(key)
        elif declined == "axis":
            res.axis_declared.append(key)
        elif declined:
            res.declines.append(key)
        if n_declared:
            res.declared_patterns += 1
            res.declared_moves += n_declared
        if res.tags is not None:
            for side, tags in ((0, tags_a), (1, tags_b)):
                for t in tags:
                    res.tags[side][t] += 1
                    res.tag_pats[side][t].add(pat)
        if hit and ok_b:
            res.census_hits.add(key)
        # per-index output hashes: the trace family checks that the trace
        # build's stdout equals THIS (the default build's) per pattern.
        res.hash_a[idx], res.hash_b[idx] = h_a, h_b
        if ok_a and ok_b:
            res.both_ok += 1
            if hunk is not None:
                res.movers.append((key, hunk))
        elif not ok_a and not ok_b:
            res.both_refuse += 1
        else:
            res.asymmetric.append((key, ok_a, ok_b, e_a, e_b))
    return res


def composition_task(item, bin_a, bin_b, out_root, timeout, extra):
    """ONE composition file, both sides, compared inside the worker. Returns
    (f, verdict, payload): verdict "asym" (payload = the asymmetric row),
    "refuse", "failed"/"expected" (K187: a compile failed, collected), or "ok" (payload = (base, [(name, hunk-or-None)], deliver_seen))."""
    idx, f = item
    tag = f"f{idx}"
    try:
        rc_a, art_a, e_a = cell_compile(run_composition, "composition", "-", "ref", f,
                                        bin_a, f, os.path.join(out_root, "a"), tag, timeout, extra)
        rc_b, art_b, e_b = cell_compile(run_composition, "composition", "-", "working", f,
                                        bin_b, f, os.path.join(out_root, "b"), tag, timeout, extra)
    except CellFailed as cf:
        return f, cf.kind, None
    # [BSWEEP r1 fix, 2026-09-19] Compare artifacts whenever BOTH sides agree
    # on the artifact NAME SET, regardless of the overall process's rc --
    # NOT gated on `rc == 0`. First cut of this function gated the whole
    # comparison on `ok_a` (rc_a == 0) and skipped straight to `both_refuse`
    # otherwise. That is wrong for a fixture like
    # `tests/rxtsource/fixtures/compose_encoding_clash.rxtin`, which
    # DELIBERATELY declares one target that compiles (`ok`) and one that a
    # later definition's encoding conflict correctly refuses (`clash`):
    # `--source` writes each target's artifact in file order and stops
    # (rc=1) on the failing one, so `ok.c`/`ok.h` are genuinely on disk
    # despite the nonzero rc -- and a byte-neutrality sweep has every reason
    # to want those two files compared, since they are exactly the kind of
    # artifact this arm exists to protect. Both sides still have to AGREE
    # on rc (an rc mismatch is a real asymmetry, caught below) and on the
    # artifact NAME SET (a name-set mismatch is a real structural
    # asymmetry, also caught below) before any byte comparison happens.
    ok_a = rc_a == 0
    ok_b = rc_b == 0
    if ok_a != ok_b:
        return f, "asym", (f, ok_a, ok_b, e_a, e_b)
    names_a = set(art_a.keys())
    names_b = set(art_b.keys())
    if names_a != names_b:
        return f, "asym", (f, f"artifacts={sorted(names_a)}", f"artifacts={sorted(names_b)}", "", "")
    if not names_a:
        return f, "refuse", None
    deliver = False
    arts = []
    for nm in sorted(names_a):
        content_a = art_a[nm]
        content_b = art_b[nm]
        if nm.endswith(".c") and (deliver_witness(content_a.decode("utf-8", "replace"))
                                  or deliver_witness(content_b.decode("utf-8", "replace"))):
            deliver = True
        hunk = first_diff_hunk(content_a, content_b) if content_a != content_b else None
        # --twin-normalize: a composition `.c`/`.h` that moved only by the one
        # twin rule (and the abi number) is a TWIN, the string "TWIN" here
        if (hunk is not None and TWIN_NORMALIZE and nm.endswith((".c", ".h"))
                and twin_normalized(content_a) == twin_normalized(content_b)):
            hunk = "TWIN"
        arts.append((nm, hunk, nm.endswith(".c") and census_hit(content_a)))
    return f, "ok", (os.path.basename(f), arts, deliver)


def merge_composition(files, rows):
    """Fold the per-file rows (in file order) into the composition
    StreamResult; sets the sticky deliver flag like the old per-stream sweep."""
    res = StreamResult("composition")
    res.population = len(files)
    if CENSUS_RES is not None:
        res.census_hits = set()
    producing = 0
    artifact_count = 0
    fixture_produced = {name: False for name in DELIVER_FIXTURES}
    for f, verdict, payload in rows:
        if verdict == "asym":
            res.asymmetric.append(payload)
            continue
        if verdict in ("failed", "expected"):
            (res.failed if verdict == "failed" else res.expected_failed).append(f)
            continue
        if verdict == "refuse":
            res.both_refuse += 1
            continue
        base, arts, deliver = payload
        producing += 1
        if base in fixture_produced:
            fixture_produced[base] = True
        if deliver:
            nonlocal_flag[0] = True
        for nm, hunk, hit in arts:
            artifact_count += 1
            if hit:
                res.census_hits.add(f"{f}::{nm}")
            if hunk == "TWIN":
                res.twins.append(f"{f}::{nm}")
            elif hunk is not None:
                res.movers.append((f"{f}::{nm}", hunk))
        res.both_ok += 1
    return res, producing, artifact_count, fixture_produced


def run_pooled(tasks, jobs, comp_jobs):
    """ONE pool for every stream's tasks. tasks: [(is_comp, fn)]; returns the
    results in TASK order (so the merge is deterministic whatever the finish
    order). Composition tasks (heavy, long-tailed; submitted FIRST so the tail
    overlaps the cheap argv work) are capped at `comp_jobs` concurrent -- the
    contention the cap exists for (bsweep_report.md S1.4) is unchanged -- and
    a worker with no eligible task retires, the running ones carrying on. The
    first exception, in task order, is re-raised after the pool drains."""
    import threading
    from collections import deque
    results = [None] * len(tasks)
    errors = [None] * len(tasks)
    comp = deque(i for i, (c, _) in enumerate(tasks) if c)
    rest = deque(i for i, (c, _) in enumerate(tasks) if not c)
    lock = threading.Lock()
    running_comp = [0]

    def worker():
        while True:
            with lock:
                if comp and running_comp[0] < comp_jobs:
                    i = comp.popleft()
                    running_comp[0] += 1
                elif rest:
                    i = rest.popleft()
                else:
                    return
            try:
                results[i] = tasks[i][1]()
            except BaseException as e:   # re-raised in task order below
                errors[i] = e
            if tasks[i][0]:
                with lock:
                    running_comp[0] -= 1

    threads = [threading.Thread(target=worker) for _ in range(max(1, jobs))]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    for e in errors:
        if e is not None:
            raise e
    return results


nonlocal_flag = [False]  # deliver_witness sticky flag, set inside sweep_composition


# ---------------------------------------------------------------------------
# The FIFTH stream: the REGISTRY DUMPS ([REVW.4] wave 4).
#
# The four streams above compare EMITTED ARTIFACTS. Nothing in them reads a
# `--list-*` surface, so a change that re-derives what `--list-axes` or
# `--list-limits` prints -- exactly what [REVW.4]'s axes.def extraction does --
# is invisible to all four and reads as a clean green (w4_facts.md open
# question 6 named the gap). These are seven whole-file byte comparisons and
# cost under a second; the population is the SURFACE LIST, pinned below, so a
# dump that stops existing is a FAILED row rather than a smaller population.
DUMP_SURFACES = ("--list-syntax", "--list-definitions", "--list-verbs",
                 "--list-families", "--list-axes", "--list-limits",
                 "--list-schema")


def dumps_declared_delta(flag, out_a, out_b, declared, gone=frozenset(),
                         new=frozenset()):
    """Judges one registry dump against DECLARED line moves, BOTH ways:
    `declared` is {(flag, first tab field): True}; every other line is
    byte-identical in order, every declared row exists on both sides and
    differs. `gone` is {(flag, first tab field or KEY@ORDER)}: each such
    row exists once on the REF side and on neither side after it is
    dropped from REF (a KEY@ORDER one also renumbers its key's later REF
    rows down by one), i.e. the row was removed and nothing else moved.
    Returns the problems."""
    la = out_a.decode("utf-8", "replace").splitlines()
    lb = out_b.decode("utf-8", "replace").splitlines()
    problems = []
    if gone:
        # [CHECKERS] r165 R-4: a gone row on a surface that lists its key on
        # several rows is named `KEY@SECOND-FIELD`, as `new` and a declared
        # row are (`--list-axes:fallback@1`, the deleted `forcing` rung). The
        # second field is an ORDER: the REF rows of that key after the gone
        # one are renumbered down by one before the line compare (the
        # deletion's own consequence; every other byte of them must match),
        # and the HEAD side is judged by the gone row's LINE (its ORDER is
        # reused by the next row there). A plain key is judged as before.
        def is_gone(x, g):
            f = x.split("\t")
            return g[1] == f[0] or ("@" in g[1] and len(f) > 1 and g[1] == f[0] + "@" + f[1])
        renum = []
        for g in sorted(k for k in gone if k[0] == flag):
            hits = [x for x in la if is_gone(x, g)]
            if not hits:
                problems.append("%s: declared gone row %s is not in the REF dump" % g)
            elif len(hits) > 1:
                problems.append("%s: declared gone row %s is listed %d times in the REF dump (one expected)" % (g + (len(hits),)))
            if "@" in g[1]:
                if any(x in lb for x in hits):
                    problems.append("%s: declared gone row %s is still in the HEAD dump" % g)
                k, _, o = g[1].partition("@")
                if o.isdigit():
                    renum.append((k, int(o)))
            elif any(is_gone(x, g) for x in lb):
                problems.append("%s: declared gone row %s is still in the HEAD dump" % g)
        la = [x for x in la if not any(is_gone(x, g) for g in gone if g[0] == flag)]
        # DESCENDING by ORDER (r171 IDENTITY-1): each removal's "down by one"
        # is in the REF numbering, so the highest one goes first; ascending
        # would re-test an already-decremented ORDER against a later one and
        # under-count with two gone rows of one key.
        for k, o in sorted(renum, key=lambda r: -r[1]):
            def down(x):
                f = x.split("\t")
                if len(f) > 1 and f[0] == k and f[1].isdigit() and int(f[1]) > o:
                    f[1] = str(int(f[1]) - 1)
                    return "\t".join(f)
                return x
            la = [down(x) for x in la]
    # `new` is `gone` mirrored ([RUN-POS-SET] stage 2p, lane altbuild): each
    # row is in the working dump once and not in REF's.
    if new:
        # [CHECKERS] U2e a new row on a surface that lists its key on several
        # rows is named `KEY@SECOND-FIELD`, as a declared row is below
        # (`--list-axes:ctx-node@2`, the `product` row). The second field is
        # an ORDER, which the rows after the new one shift into, so for such a
        # key the REF side is judged by the LINE (the new row's text is not in
        # REF's dump), a plain key by the key as before.
        def is_new(x, g):
            f = x.split("\t")
            return g[1] == f[0] or (len(f) > 1 and g[1] == f[0] + "@" + f[1])
        for g in sorted(k for k in new if k[0] == flag):
            hits = [x for x in lb if is_new(x, g)]
            if len(hits) != 1:
                problems.append("%s: declared new row %s is listed %d times in the HEAD dump (one expected)" % (g + (len(hits),)))
            if "@" in g[1]:
                if any(x in la for x in hits):
                    problems.append("%s: declared new row %s is already in the REF dump" % g)
            elif any(is_new(x, g) for x in la):
                problems.append("%s: declared new row %s is already in the REF dump" % g)
        lb = [x for x in lb if not any(is_new(x, g) for g in new if g[0] == flag)]
        # [CHECKERS] U2e-2 (a) (lane u2e2b2): the gone rule's renumbering,
        # mirrored: a KEY@ORDER new row INSERTED before its key's other rows
        # (`--list-axes:seed@1`, the `primed` row ahead of `seeded` and
        # `constant`) shifts their ORDER up by one on the HEAD side; they are
        # renumbered back down before the line compare (every other byte of
        # them must match). A new row appended last moves nothing. DESCENDING
        # by ORDER, as `gone`'s (r171 IDENTITY-1): the orders are HEAD's.
        ins = [(k, int(o)) for k, _, o in (g[1].partition("@") for g in new
               if g[0] == flag and "@" in g[1]) if o.isdigit()]
        for k, o in sorted(ins, key=lambda r: -r[1]):
            def down(x, k=k, o=o):
                f = x.split("\t")
                if len(f) > 1 and f[0] == k and f[1].isdigit() and int(f[1]) > o:
                    f[1] = str(int(f[1]) - 1)
                    return "\t".join(f)
                return x
            lb = [down(x) for x in lb]
    if len(la) != len(lb):
        return problems + ["%s: line count %d -> %d" % (flag, len(la), len(lb))]
    for x, y in zip(la, lb):
        # a surface that lists one key on several rows (`--list-axes`' row 1 and
        # row 2 of an axis) names ONE of them as `KEY@SECOND-FIELD` ([RUN-POS-SET]
        # B0, lane altbuild: `--list-axes:altcls-merge@1`)
        f = x.split("\t")
        key = (flag, f[0])
        if key not in declared and len(f) > 1 and (flag, f[0] + "@" + f[1]) in declared:
            key = (flag, f[0] + "@" + f[1])
        if key in declared:
            if x == y:
                problems.append("%s: declared row %s did not move" % key)
            declared[key] = True
            if y.split("\t")[0] != key[1].split("@")[0]:
                problems.append("%s: declared row %s lost its key" % key)
        elif x != y:
            problems.append("%s: undeclared row moved: %r" % (flag, x[:60]))
    # A declared row this surface never listed is a problem too (review r5
    # altcode CHK-2): an INVENTED declaration beside a real one used to pass
    # and count as a declared move.
    for k in sorted(k for k in declared if k[0] == flag and not declared[k]):
        problems.append("%s: declared row %s is not in the dump" % k)
    return problems


def facts_declarations(label, spec):
    """The declared facts moves a sweep labelled `label` judges its facts
    stream by: `spec`'s parsed moves on the REAL comparison; none on a
    self-check (`selfcheck`, `selfcheck-NAME`), which compares one revision
    with itself, so no declared move may be demanded there (a declared GONE
    fact would read red against an unchanged listing)."""
    if not spec or label.startswith("selfcheck"):
        return []
    return parse_fact_moves(spec)


def dumps_declarations(label, rows_arg, gone_arg, new_arg=None):
    """The (declared rows, declared gone rows) a sweep labelled `label`
    judges its dumps by: the declared deltas are the REAL comparison's; a
    self-check (label `selfcheck` or a variant's `selfcheck-NAME`) compares
    one revision with itself, so nothing may move there."""
    if label.startswith("selfcheck"):
        return (), (), ()
    return ((rows_arg.split(",") if rows_arg else ()), (gone_arg.split(",") if gone_arg else ()),
            (new_arg.split(",") if new_arg else ()))


def sweep_dumps(bin_a, bin_b, timeout, declared_rows=(), gone_rows=(), new_rows=()):
    res = StreamResult("dumps")
    declared = {tuple(r.split(":", 1)): False for r in declared_rows}
    gone = frozenset(tuple(r.split(":", 1)) for r in gone_rows)
    new = frozenset(tuple(r.split(":", 1)) for r in new_rows)
    res.population = len(DUMP_SURFACES)
    for flag in DUMP_SURFACES:
        rc_a, out_a, err_a = run([bin_a, flag], timeout)
        rc_b, out_b, err_b = run([bin_b, flag], timeout)
        ok_a, ok_b = rc_a == 0, rc_b == 0
        if ok_a != ok_b:
            res.asymmetric.append((flag, ok_a, ok_b, _err_tail(err_a), _err_tail(err_b)))
        elif not ok_a:
            res.both_refuse += 1
        elif out_a != out_b:
            res.both_ok += 1
            if any(k[0] == flag for k in declared) or any(k[0] == flag for k in gone) \
                    or any(k[0] == flag for k in new):
                problems = dumps_declared_delta(flag, out_a, out_b, declared, gone, new)
                if problems:
                    res.movers.append((flag, "\n".join(problems[:6])))
                else:
                    res.declared_patterns += 1
                    res.declared_moves += sum(1 for k in declared if k[0] == flag)
                    res.declared_moves += sum(1 for k in gone if k[0] == flag)
                    res.declared_moves += sum(1 for k in new if k[0] == flag)
            else:
                res.movers.append((flag, first_diff_hunk(out_a, out_b)))
        else:
            res.both_ok += 1
            for k in declared:
                if k[0] == flag:
                    res.movers.append((flag, "declared row %s did not move (surface identical)" % k[1]))
            for k in gone:
                if k[0] == flag:
                    res.movers.append((flag, "declared gone row %s is still listed (surface identical)" % k[1]))
            for k in new:
                if k[0] == flag:
                    res.movers.append((flag, "declared new row %s is not listed (surface identical)" % k[1]))
    return res


# ---------------------------------------------------------------------------
# --patterns-file: constructed witnesses ([START-TABLE] C0, [r2 checks-m7]).

def encode_escape(b):
    """decode_escape's inverse (the --list-source vocabulary), for writing a
    patterns file: \\t \\n \\r \\\\ literally, every other byte outside
    printable ASCII as \\xNN. A leading `#` or space is written as \\xNN too:
    read_patterns_file would skip the line as a comment or a blank."""
    out = []
    for c in b:
        if c == 0x5C:
            out.append("\\\\")
        elif c == 0x09:
            out.append("\\t")
        elif c == 0x0A:
            out.append("\\n")
        elif c == 0x0D:
            out.append("\\r")
        elif 0x20 <= c < 0x7F:
            out.append(chr(c))
        else:
            out.append(f"\\x{c:02x}")
    if out and out[0] in ("#", " "):
        out[0] = f"\\x{ord(out[0]):02x}"
    return "".join(out)


def read_patterns_file(path):
    """One pattern per line in --list-source escapes; `#` lines and blank
    lines skipped, and the skipped count is SAID (a hand-written pattern that
    starts `#` must be spelled \\x23). An EMPTY file is an error, never an empty
    population."""
    rows = []
    comments = blank = 0
    with open(path, encoding="utf-8", errors="surrogateescape") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line.strip():
                blank += 1
                continue
            if line.startswith("#"):
                comments += 1
                continue
            rows.append((f"patterns-file:{os.path.basename(path)}", "pattern",
                         decode_escape(line)))
    if not rows:
        raise SystemExit(f"[emit_sweep] --patterns-file {path}: no patterns (K35)")
    log(f"[emit_sweep] --patterns-file {path}: {len(rows)} patterns, "
        f"{comments} `#` lines and {blank} blank lines skipped")
    return rows


def distinct_patterns(patterns, every=1):
    """The arms' and deny census's population: distinct pattern BYTES,
    sorted, every K-th kept (deny_census.py's exact rule, so a sample here
    and a sample there are the same set)."""
    return sorted(set(p[2] for p in patterns), key=lambda p: (bytes(p), features_of(p)))[::every]


# ---------------------------------------------------------------------------
# THE ARMS sweep (DIFFER_PINS' header says what it checks and why).

# [XARCH-DEV] U3: an arm that names a SIMD CPU target writes that target's
# FIXED text into EVERY artifact (`<PREFIX>_TARGETS`, the kit's family guard,
# the region's open and close, the guarded-byte count; match_api.md
# §6.3.10¶14-¶15), so a raw byte compare would read every pattern as a mover
# and the DIFFER floor could no longer fail. The fixed text is MEASURED per
# side, never spelled here: the arm's and the base's compile of a control
# pattern no kit row serves (TARGET_CONTROL) differ by exactly that text, and
# the arm's compiles are compared with it set aside. A side whose arm writes
# no such text (a build before U3, or a non-SIMD arm) sets nothing aside.
# The control's EXPECTATION comes from the target table (target_row /
# target_expects_text), not from the output it checks, and keyed on the level
# table (does the target admit a SIMD level) and the family column, never on
# the text columns: a target that admits a level but wrote no text fails (a
# vacuous arm; armv8-a once its NEON row lands is held to this by the same
# rule); the portable target (no family) must write none; a family target
# with no level yet (armv8-a today, which writes its family guard) is free. Without a tree there
# is no table and every `=` arm must write text, as before.
TARGET_CONTROL = b"a"
TARGET_STAMP_RE = re.compile(rb"^#define \w+_(?:TARGETS|SIMD_GUARDED_BYTES) [^\n]*\n", re.M)


def target_fixed_text(pcrec_bin, base_args, flag, timeout):
    """The blocks the arm adds to the control pattern's artifact: the line runs
    inserted against the base's compile, stamp lines aside ([] if none)."""
    import difflib
    ok_b, base = compile_stream_c(pcrec_bin, TARGET_CONTROL, timeout, extra=list(base_args))[:2]
    ok_a, arm = compile_stream_c(pcrec_bin, TARGET_CONTROL, timeout,
                                 extra=list(base_args) + shlex.split(flag))[:2]
    if not (ok_a and ok_b):
        return []
    bl = TARGET_STAMP_RE.sub(b"", base).splitlines(keepends=True)
    al = TARGET_STAMP_RE.sub(b"", arm).splitlines(keepends=True)
    sm = difflib.SequenceMatcher(None, bl, al, autojunk=False)
    return [b"".join(al[j1:j2]) for tag, _, _, j1, j2 in sm.get_opcodes()
            if tag in ("insert", "replace")]


def target_table(tree):
    """The kit's declared target rows, read from the levels dumper built
    against the tree's libpcrec (tests/memfn/target_text.py, the one reader of
    the target's own text); the header lines the target places ahead of its
    region are target text too (R1, docs/dev/lanes/u3d27_rulings.md)."""
    with tempfile.TemporaryDirectory(prefix="emitsweep_levels.") as d:
        exe = os.path.join(d, "simd_levels")
        r = subprocess.run(["gcc", "-O2", "-I", os.path.join(tree, "memfn", "include"), "-o", exe,
                            os.path.join(tree, "tests", "memfn", "simd_levels.c"),
                            os.path.join(tree, "build", "libpcrec.a")],
                           capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            sys.exit("emit_sweep: the levels dumper did not build:\n" + r.stderr)
        try:
            return target_text.read_table(exe)
        except (IndexError, ValueError, subprocess.CalledProcessError) as e:
            sys.exit(f"emit_sweep: the levels dumper's table did not parse ({e!r})")


def target_row(targets, flag):
    """The target-table row the arm's `-fmemfn-simd=NAME` flag names, or None."""
    for tok in shlex.split(flag):
        if tok.startswith("-fmemfn-simd="):
            for t in targets:
                if t["name"] == tok.split("=", 1)[1]:
                    return t
    return None


def target_expects_text(row, levels):
    """What the arm's target must write, from facts that are NOT the text
    columns the output is made from: True when the level table admits at least
    one SIMD level for the row (target_text.admitted: family and features
    against each level's needs); False when the target has no family at all
    (the portable target: nothing can be written); None when it has a family
    but the table admits no level for it (a family with no level row: its
    family guard may be written, nothing is required). A vanished text row cannot empty both the
    expectation and the output."""
    if target_text.admitted(row, levels):
        return True
    return False if row["family"] == "-" else None


def same_but_target(ta, tb, fixed_a, fixed_b, targets):
    """True when two arm artifacts (reference, working) differ only in their
    target's own text: the header lines a side places ahead of its region (the
    reference's copy inside the region, target_text.moved_out) and the fixed
    blocks, each set aside."""
    sa, sb = (x.decode("utf-8", "surrogateescape") for x in (ta, tb))
    t = target_text.target_of(sb, targets)
    if t:
        sa = target_text.moved_out(sa, sb, t)
    sa, sb = (x.encode("utf-8", "surrogateescape") for x in (sa, sb))
    return target_aside(sa, fixed_a, targets) == target_aside(sb, fixed_b, targets)


def target_aside(text, fixed, targets=()):
    """`text` with the arm's fixed target text removed (each block once), the
    header lines its target places ahead of the region (target_text.header_run)
    and its TARGETS / SIMD_GUARDED_BYTES stamp lines dropped."""
    if not fixed:
        return text
    if targets:
        s = text.decode("utf-8", "surrogateescape")
        t = target_text.target_of(s, targets)
        start, end, _ = target_text.header_run(s, t) if t else (None, None, [])
        if start is not None:
            text = (s[:start] + s[end:]).encode("utf-8", "surrogateescape")
    for blk in fixed:
        text = text.replace(blk, b"", 1)
    return TARGET_STAMP_RE.sub(b"", text)


class ArmResult:
    def __init__(self, base, flag, stream):
        self.base, self.flag, self.stream = base, flag, stream
        self.ok_base = [0, 0]      # per side: compiled under BASE
        self.ok_arm = [0, 0]       # per side: compiled under BASE+FLAG
        self.differ = [0, 0]       # per side: both compiled, bytes differ
        self.stamp = [0, 0]        # per side: of those, a start stamp moved
        self.refusal = [0, 0]      # per side: one of BASE / BASE+FLAG refused
        self.manifest_hit = [False, False]
        self.movers = []           # (pattern, hunk): side a vs side b at BASE+FLAG
        self.asymmetric = []       # (pattern, ok_a, ok_b)


def sweep_arms(arms, pats, bin_a, bin_b, timeout, jobs, tree=None):
    """arms: [(base_name, base_args, flag_str)]; pats: distinct bytes.
    Returns {(base, flag, stream): ArmResult} plus base-identity results
    {(base, stream): ArmResult} (flag "" there: the base itself, a vs b)."""
    mirror = same_binary(bin_a, bin_b)
    bases = {}
    for base, base_args, flag in arms:
        bases[base] = base_args
    results = {}
    for stream in ARM_STREAMS:
        for base in bases:
            results[(base, "<base>", stream)] = ArmResult(base, "<base>", stream)
        for base, _, flag in arms:
            results[(base, flag, stream)] = ArmResult(base, flag, stream)
    manifests = {k: v[2] for k, v in DIFFER_PINS.items() if v[2] is not None}
    fixed = {}   # (side, base, flag) -> the arm's measured target text (U3)
    levels, targets = (target_table(tree) if tree and any("memfn-simd" in f for _, _, f in arms)
                       else ([], []))
    for base, base_args, flag in arms:
        if "memfn-simd" in flag:
            fixed[(0, base, flag)] = target_fixed_text(bin_a, base_args, flag, timeout)
            fixed[(1, base, flag)] = (fixed[(0, base, flag)] if mirror else
                                      target_fixed_text(bin_b, base_args, flag, timeout))
            if "memfn-simd=" in flag:
                # the expectation is the level table's fact (target_expects_text),
                # never the kit's text columns or output: an admitted level
                # must write text (else the arm is vacuous), the portable
                # target must write none. No table (no tree) or no row of that
                # name: today's rule, text required.
                row = target_row(targets, flag)
                wrote = (bool(fixed[(0, base, flag)]), bool(fixed[(1, base, flag)]))
                if row is None:
                    want = True
                    if tree:
                        print(f"emit_sweep: arm {flag}: no target-table row of that name; "
                              "target text required", file=sys.stderr)
                else:
                    want = target_expects_text(row, levels)
                if want is not None and any(w != want for w in wrote):
                    sys.exit(f"emit_sweep: arm {flag} "
                             + ("wrote no target text on the control pattern" if want else
                                "wrote target text its table row does not declare"))

    def compile_pair(p, engine, args, stream="arms", arm="<base>"):
        """(a, b), or None when either side's compile FAILED (collected; the
        cell is dropped, never compared)."""
        # [FLAG-DEMOTE] a lever cell resolves per side (lever_argv, map R4)
        xa, aa = lever_argv(bin_a, args)
        try:
            a = cell_compile(compile_stream_c, "arms-" + stream, arm, "ref", p,
                             xa, p, timeout, engine=engine, extra=aa)
            if mirror:
                b = a
            else:
                xb, ab = lever_argv(bin_b, args)
                b = cell_compile(compile_stream_c, "arms-" + stream, arm, "working", p,
                                 xb, p, timeout, engine=engine, extra=ab)
        except CellFailed:
            return None
        return a, b

    def side_cmp(arm_side, base_side, aside=()):
        """(ok, base_ok, refusal, differ, stamp) of one side's arm compile
        against the same side's base compile, the arm's fixed target text
        (`aside`) set aside."""
        ok, c = arm_side[0], arm_side[1]
        bok, bc = base_side[0], base_side[1]
        if ok != bok:
            return ok, bok, True, False, False
        if ok and aside and target_aside(c, aside, targets) == target_aside(bc, aside, targets):
            return ok, bok, False, False, False
        if ok and c != bc:
            return ok, bok, False, True, bool(start_keys_moved(stamps_of(bc), stamps_of(c)))
        return ok, bok, False, False, False

    def job(p):
        # compares INSIDE the worker and returns small tuples, never the
        # artifacts: 30-odd arms x two streams of a large artifact would
        # otherwise sit in ex.map's buffer.
        out = []
        for stream, engine in ARM_STREAMS.items():
            base_out = {}
            for base, base_args in bases.items():
                pair = base_out[base] = compile_pair(p, engine, list(base_args), stream)
                if pair is None:
                    continue
                ra, rb = pair
                hunk = first_diff_hunk(ra[1], rb[1]) if ra[0] and rb[0] and ra[1] != rb[1] else None
                # [FLAG-DEMOTE] G6 (flagtri4): an axis arm's declared line is no mover here either
                if hunk is not None and AXIS_ARM and axis_declared_equal(stream, ra[1], rb[1]):
                    hunk = None
                out.append(((base, "<base>", stream), ra[0], rb[0], hunk, None))
            for base, base_args, flag in arms:
                pair = compile_pair(p, engine, list(base_args) + shlex.split(flag), stream, flag)
                if pair is None or base_out[base] is None:
                    continue
                ra, rb = pair
                hunk = first_diff_hunk(ra[1], rb[1]) if ra[0] and rb[0] and ra[1] != rb[1] else None
                if hunk is not None and AXIS_ARM and axis_declared_equal(stream, ra[1], rb[1]):
                    hunk = None
                if hunk is not None and targets and "memfn-simd" in flag and \
                        same_but_target(ra[1], rb[1], fixed[(0, base, flag)], fixed[(1, base, flag)], targets):
                    hunk = None
                ba, bb = base_out[base]
                out.append(((base, flag, stream), ra[0], rb[0], hunk,
                            (side_cmp(ra, ba, fixed.get((0, base, flag), ())),
                             side_cmp(rb, bb, fixed.get((1, base, flag), ())))))
        return p, out

    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as ex:
        for p, out in ex.map(job, pats):
            for key, ok_a, ok_b, hunk, sides in out:
                r = results[key]
                if ok_a != ok_b:
                    r.asymmetric.append((p, ok_a, ok_b))
                elif hunk is not None:
                    r.movers.append((p, hunk))
                if sides is None:
                    r.ok_base[0] += ok_a
                    r.ok_base[1] += ok_b
                    continue
                for side, (ok, bok, refusal, differ, stamp) in enumerate(sides):
                    r.ok_arm[side] += ok
                    r.ok_base[side] += bok
                    r.refusal[side] += refusal
                    r.differ[side] += differ
                    r.stamp[side] += stamp
                    if differ and manifests.get(key) == p:
                        r.manifest_hit[side] = True
    return results, mirror


def report_arms(results, pats, full_population, mirror, waive_unpinned=False):
    """Every check of the arms family; returns (ok, text, tsv_rows)."""
    lines = ["-- family: arms (streams 1-2, distinct patterns) --",
             f"  population={len(pats)} full_corpus={'yes' if full_population else 'NO (floors NOT applied)'}"
             f" sides={'ONE BINARY (identity trivial; a measurement)' if mirror else 'two'}"]
    ok = True
    rows = []
    patset = set(pats)
    for key, r in results.items():
        base, flag, stream = key
        verdict = []
        if r.asymmetric:
            verdict.append(f"ASYMMETRIC {len(r.asymmetric)} (first {r.asymmetric[0][0]!r})")
        if r.movers:
            verdict.append(f"MOVERS {len(r.movers)} (first {r.movers[0][0]!r}:\n"
                           + "\n".join("      " + h for h in r.movers[0][1].splitlines()) + ")")
        if flag != "<base>":
            if flag == NULL_ARM[1] or key in ASSERT_ZERO:
                if r.differ != [0, 0] or r.refusal != [0, 0]:
                    verdict.append(f"ASSERTED ZERO VIOLATED: differ={r.differ} refusal={r.refusal}")
            elif key not in DIFFER_PINS:
                if not waive_unpinned:
                    verdict.append("NO DIFFER FLOOR PINNED (an arm that cannot fail on its "
                                   "own plumbing is not a check; --no-differ-floor waives)")
            else:
                bf, sf, man = DIFFER_PINS[key]
                if man is not None:
                    if man in patset:
                        if r.manifest_hit != [True, True]:
                            verdict.append(f"MANIFEST {man!r} did not differ (sides {r.manifest_hit})")
                    elif full_population:
                        verdict.append(f"MANIFEST {man!r} NOT IN THE POPULATION (K35)")
                if full_population:
                    for side in (0, 1):
                        if r.differ[side] < bf:
                            verdict.append(f"DIFFER FLOOR side {'ab'[side]}: {r.differ[side]} < {bf}")
                        if r.stamp[side] < sf:
                            verdict.append(f"STAMP FLOOR side {'ab'[side]}: {r.stamp[side]} < {sf}")
        if verdict:
            ok = False
        bf, sf, _ = DIFFER_PINS.get(key, ("-", "-", None))
        rows.append((base, flag, stream, r.ok_base[0], r.ok_arm[0], r.differ[0], r.differ[1],
                     r.stamp[0], r.stamp[1], r.refusal[0], r.refusal[1], len(r.movers),
                     len(r.asymmetric), bf, sf, "FAIL" if verdict else "ok"))
        tag = f"{base:4s} {flag or '<null>':22s} {stream:9s}"
        lines.append(f"  {tag} differ={r.differ[0]}/{r.differ[1]} stamp={r.stamp[0]}/{r.stamp[1]}"
                     f" refusal={r.refusal[0]}/{r.refusal[1]} floor={bf}/{sf}"
                     + ("" if not verdict else "  <-- " + "; ".join(verdict)))
    return ok, "\n".join(lines), rows


ARMS_TSV_HEADER = ("base\tflag\tstream\tok_base\tok_arm\tdiffer_a\tdiffer_b\tstamp_a\tstamp_b"
                   "\trefusal_a\trefusal_b\tmovers\tasymmetric\tfloor\tstamp_floor\tverdict\n")


# ---------------------------------------------------------------------------
# THE TRACE family ([START-TABLE] C0 deliverable (i)-(vi), §3.3 item 5).

TRACE_CFLAGS = "-O2 -g -DPCREC_CAND_TRACE"
TRACE_TAG = b"CANDTRACE\t"
# Records-per-arm floor (a trace arm that prints nothing passes any diff),
# over the full corpus rows. A --trace run against a build with no hook
# FAILS here, as it should.
TRACE_RECORDS_FLOOR = {"c-default": 270131, "c-vm": 120691}
# [OPT-REVEND] L0 re-pin (lane lfl0, 2026-10-09): the plain variant's
# working side at the L0 tip 9afe18f7 against main e1e387b9, byte base, the
# SET gate clean (declared sites `locate`/`finish-match`/`boundary`,
# studies/locate_finish/trace_declared_L0.txt). c-default FELL by 64,936:
# the machine-membership folds read the PATH derivation, which runs quiet,
# so their per-call re-prints of RECOVER/ROUTE records are gone (each record
# still prints from its emitter or stamp, so no record left the SET). c-vm
# ROSE by 4,996: the VM-only LOCATE ask and the hybrids' BOUNDARY record.
# The floor binds BOTH sides, so each arm pins min(base, tip): the tip for
# c-default, the base (120,691) for c-vm.
# [DEC-FALLBACK] B1 re-pin (lane decfbB1): the plain variant's working-side
# count in the B1 gate run (the same streams, CFLAGS and byte base this
# non-variant trace run uses), C1's records plus the fallback trace's; it was
# 262,901 / 64,776, a lower bound from an older, smaller corpus.
# [START-TABLE] C1 re-pin: the C1 hook's own count over the 4,612 corpus rows
# (stc1_report.md §5; the C0 prototype's 89,135 / 38,523 were lower bounds).
# Every declared C1 site key must print at least once on the WORKING side of a
# full-population run: a site whose record stopped printing would otherwise
# hide inside the arm totals (K35). The keys are the C1 hook's site literals.
# [OPT-REVEND] L2 (lane revbuild): `form-other` retired -- NEXT is asked only
# for the forward machine (`dfa_form_derive`); reverse and anchored machines
# take the slot's fallback row without a selection.
# `ofs-need` retired: wsc6 (76e80e89b, D172 S2 commit 6) deleted
# `ofs_pred_trace` (the PRESENCE / `ofs-need` record) with the old-decision
# statements; the offset-skip block states window facts only. No src emitter
# for the literal remains (lane trsite).
TRACE_SITES = ("pf-of", "vm-start", "scan-state", "form-fwd",
               "search-start", "req-admit", "req-use", "reseed", "end-window",
               "attempt-cand", "attempt-bound", "vm-bound", "root-minw",
               "dfa-engine", "entry-gate", "engine-empty", "run-tests",
               "set-rest", "prefix-k", "req-site", "req-gate", "req-handoff",
               "req-from")


# [CAND-PATH-READS] triage (lane pathtri): a trace run at an `--extra` that
# changes WHICH decisions are asked has its own floors. `--engine=vm` forces
# the VM on every pattern, so both streams carry the same records (the
# c-default stream is forced too) and the DFA machine's decisions are never
# asked; the plain floors above (270,131 / 120,691) and the all-24-keys rule
# then fail a run whose two sides are identical (base vs base reads the same
# red). Pinned per extra tuple, BOTH directions: the records floor is the
# measured count at main 23fb7a52 (159,657 on each stream), and the unreached
# key set must EQUAL the pinned one, so a key that starts printing (or stops)
# is a re-pin, not a silent pass. An extra with no entry here keeps the plain
# floors and the all-keys rule.
TRACE_EXTRA_PINS = {
    ("--engine=vm",): {
        "floor": {"c-default": 159657, "c-vm": 159657},
        "unreached": ("pf-of", "scan-state", "form-fwd", "search-start",
                      "reseed", "attempt-cand", "attempt-bound", "dfa-engine",
                      "entry-gate", "engine-empty", "prefix-k"),
    },
}


# THE COMPOSITION FLOORS PER ARM. PINS' composition_producing_floor and
# composition_artifacts_floor count the PLAIN arm's composition stream: the
# `--source` fixtures that build >= 1 artifact (producing) and the .c/.h files
# those fixtures write (artifacts), on both sides, at `--features all`. An
# `--extra` arm compiles the same fixtures with its flag on top, and a fixture
# whose block refuses under the flag drops out of that arm's count, so the
# plain numbers are not the arm's (slot24: `-e utf8` reads 36 producing / 104
# artifacts on BOTH sides, ref-vs-ref, against the plain arm's 37 / 106). Keyed
# by the run's extra tuple exactly as TRACE_EXTRA_PINS is; an extra with no
# entry keeps PINS' plain floors. Each floor sits where its PLAIN sibling sits
# relative to its measured value: producing AT the measured value (zero slack),
# artifacts 6 below it (plain: 100 against 106).
#   RE-PIN (kit, 2026-10-30, after F7 / [SWEEP-COMP-FLOOR] d7a425f41 moved the
#   plain arm and missed these entries): job 695-kit-simdset-comppin measured
#   EVERY arm (plain, -fmemfn-simd, -fcomments, -e utf8, --engine=vm) at
#   producing 38 / artifacts 88, ref-vs-working (merged main 6bc45b974 vs
#   lane/memfn-simdset 93433207c), 435 composition files: F7 removed the
#   files a refused target used to write, so no arm differs from plain now.
#   ("-e", "utf8"): producing 37, artifacts 86 -- the plain floors (its own
#   stance: sit where the plain sibling sits). Was 36 / 98, measured at
#   a080c69a and at fae3987e8, population 384 composition files.
#   ("--engine=vm",): producing 37, artifacts 86 (BOTH AT the measured value: the counts are deterministic) -- measured ref-vs-ref at
#   b72291d84 (the plain arm reads 37 / 106 there): `--engine=vm` refuses or
#   reshapes blocks the default engine compiles, so 20 fewer files are written. Re-pinned 38 / 88 (job 695, header above): AT the measured value, so the self-test +1 plant goes red.
#   ("-fmemfn-simd",) and ("-fcomments",): producing 37, artifacts 106 each,
#   AT the measured value ([COMPPIN], lane/comppin 4464e1c10): neither flag
#   changes which fixtures compile, so both read the plain arm's population.
# A FLOOR IS PER ARM: the plain floors were measured on the plain arm and are
# applied to it ONLY. An --extra arm with no entry here has no composition
# floor (the run says so), never the plain arm's (the `--engine=vm` run read
# 86 < 100 on both sides, ref-vs-ref).
COMPOSITION_EXTRA_PINS = {
    ("-e", "utf8"): {"composition_producing_floor": 40,
                     "composition_artifacts_floor": 94},  # r198 PINS-3: 37 / 86 -> measured 39 / 90 (479 files, all three arms identical)
    ("--engine=vm",): {"composition_producing_floor": 40,
                       "composition_artifacts_floor": 94},  # [U3-CHECKDEBT] 5 re-pin (was 38 / 88; job 695: 37 / 86)
    # [COMPPIN] the two non-start-family DIFFER_PINS arms ([SWEEPARM]). Neither
    # changes WHICH composition files compile, only the text: both read the
    # plain arm's population, producing 37 / artifacts 106, measured at
    # lane/comppin 4464e1c10 (`--streams composition --extra=FLAG`, one
    # binary, 386 composition files). Floors AT the measured value (the
    # counts are deterministic), the --engine=vm entry's stance. Re-pinned
    # 37 / 106 -> 38 / 88 from job 695-kit-simdset-comppin (header above).
    ("-fmemfn-simd=x86-64",): {"composition_producing_floor": 40,
                        "composition_artifacts_floor": 94},
    ("-fcomments",): {"composition_producing_floor": 40,
                      "composition_artifacts_floor": 94},
    # [ESFLOOR] (lane esfloor, 2026-12-16): every arm above, and PINS' plain
    # floors, now read 40 / 94 (489 composition files), up from 39 / 90 (488):
    # the U3 merge 9d3f6fb0b added tests/rxtsource/fixtures/deliver_zerocall.rxtin,
    # a ONE-file fixture with two targets (zerocall, zerocallplain) that builds
    # itself (+1 producing, +4 artifacts; bisected, 2bf56c0be and 9d3f6fb0b^1
    # 488 files 39 / 90 -> 9d3f6fb0b 489 files 40 / 94, one binary per side).
    # Re-pinned AT the measured value, the stance of every entry here.
    # [U3-CHECKDEBT] 5 (lane u3debt, 2026-12-08): the three arms above read
    # 39 / 90 since 45c64738a (k179fix) added tests/size/size_decline_nfa.rxt,
    # a ONE-`pattern`-block file that builds itself (+1 producing, +2
    # artifacts; bisected, e0eeb474d 478 files 38 / 88 -> 6f0995a83 479 files
    # 39 / 90, one binary per side). The pins stayed at 38 / 88, BELOW the
    # measured value, so scripts/tests/emit_sweep.py.test's "+1 goes red"
    # plants read 38 < 39 -> no violation: the six failures. Re-pinned AT the
    # measured value, the stance of every entry here.
}


def composition_floor(name, run_extra):
    """The composition floor `name` (a PINS key) for a run at `run_extra`:
    the plain floor for the plain arm, the arm's own entry for an --extra arm,
    None for an --extra arm with no entry (nothing was measured on it)."""
    if not run_extra:
        return PINS[name]
    return COMPOSITION_EXTRA_PINS.get(tuple(run_extra), {}).get(name)


# [DEC-FALLBACK] B1: the fallback trace's site keys (src/core/compile.c's
# FIT_TRACE sites, the gate/stwhy records, src/opt/select_engine.c's
# admit/attrib), held reached by --variant --trace on a full population.
# `fb-forcing` and `fb-nomem` are not here: no corpus compile arrives with
# those labels (dec_fallback.md §4.3a), and docs/design/dec_fallback/
# row_reach.py declares both cells zero.
FALLBACK_TRACE_SITES = ("fb-trial", "fb-sel1", "fb-size", "fb-refuse", "admit",
                        "attrib", "gate", "st-why")


def trace_records(err):
    """The CANDTRACE lines of one compile's stderr, in print order, tag
    stripped. The compiler prints no seq and no pattern index: the order IS
    the sequence and the sweep attaches the index (deliverable (iii))."""
    return [ln[len(TRACE_TAG):].decode("utf-8", "replace")
            for ln in err.split(b"\n") if ln.startswith(TRACE_TAG)]


def sweep_trace(patterns, tbin_a, tbin_b, timeout, jobs, out_dir, default_hashes, extra=(),
                tag=""):
    """Compile streams 1-2 with the TRACE builds; write trace_a.tsv /
    trace_b.tsv (idx, arm, seq, record fields); count the patterns whose
    trace-build stdout differs from the same side's DEFAULT build (the
    trace must move no emitted byte). default_hashes: {stream: (ha, hb)}."""
    mirror = same_binary(tbin_a, tbin_b)
    byte_moves = {s: [0, 0] for s in ARM_STREAMS}
    paths = (os.path.join(out_dir, f"trace{tag}_a.tsv"), os.path.join(out_dir, f"trace{tag}_b.tsv"))

    def job(item):
        idx, (f, kind, pat) = item
        res = []
        for stream, engine in ARM_STREAMS.items():
            try:
                a = cell_compile(compile_stream_c, "trace-" + stream, "-", "ref", pat,
                                 tbin_a, pat, timeout, engine=engine, extra=extra, want_err=True)
                b = a if mirror else cell_compile(compile_stream_c, "trace-" + stream, "-", "working", pat,
                                                  tbin_b, pat, timeout, engine=engine, extra=extra,
                                                  want_err=True)
            except CellFailed:
                continue    # collected: no trace rows, no hash compare for this cell
            res.append((stream, a, b))
        return idx, res

    fa, fb = (open(p, "w") for p in paths)
    try:
        for fh in (fa, fb):
            fh.write("idx\tarm\tseq\trecord\n")
        with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as ex:
            for idx, res in ex.map(job, list(enumerate(patterns))):
                for stream, a, b in res:
                    for side, (ok, out, err), fh in ((0, a, fa), (1, b, fb)):
                        hd = default_hashes.get(stream)
                        if hd is not None and sha(out) != hd[side].get(idx):
                            byte_moves[stream][side] += 1
                        for seq, rec in enumerate(trace_records(err)):
                            fh.write(f"{idx}\t{stream}\t{seq}\t{rec}\n")
    finally:
        fa.close()
        fb.close()
    return paths, byte_moves, mirror


# ---------------------------------------------------------------------------

def report_stream(res, floor=None, identity_required=False, self_check=False):
    lines = []
    lines.append(f"-- stream: {res.name} --")
    lines.append(f"  population={res.population} both_ok(reach)={res.both_ok} "
                 f"both_refuse={res.both_refuse} movers={len(res.movers)} "
                 f"asymmetric={len(res.asymmetric)}")
    ok = True
    if res.failed:
        ok = False
        lines.append(f"  FAILED CELLS ({len(res.failed)}): a compile timed out / crashed; "
                     "not compared (named in the trailer)")
        lines.extend(f"    {k}" for k in res.failed[:5])
    if res.expected_failed:
        lines.append(f"  EXPECTED FAILURES ({len(res.expected_failed)}, allowlisted, not compared)")
    if res.twins:
        lines.append(f"  TWINS (--twin-normalize: moved only by the one twin rule, "
                     f"counted apart from the movers): {len(res.twins)}")
    rules = [k for k, _ in AXIS_ARM_DECLARED.get(AXIS_ARM or "", ())]
    if res.axis_declared or decline_kind(res.name) in rules:
        lines.append(f"  AXIS-DECLARED (--axis-arm {AXIS_ARM}: moved only in the map's G6 "
                     f"declared lines, counted apart from the movers): {len(res.axis_declared)}")
        # the self-check compares the ref with itself: no declared line can move there
        if decline_kind(res.name) in rules and res.both_ok and not res.axis_declared and not self_check:
            ok = False
            lines.append("  RED: the declared line count is ZERO on a stream its rule names")
    if res.declines:
        lines.append(f"  DECLINES (--decline-normalize: moved only in the stamp line set, "
                     f"counted apart from the movers): {len(res.declines)}")
        lines.extend(f"    {k}" for k in res.declines)
    if res.declared_patterns:
        lines.append(f"  DECLARED MOVES (--facts-declared-moves, judged both ways): "
                     f"patterns={res.declared_patterns} rows={res.declared_moves}")
    if res.asymmetric:
        ok = False
        lines.append(f"  ASYMMETRIC ROWS ({len(res.asymmetric)}), first 5:")
        for key, ok_a, ok_b, e_a, e_b in res.asymmetric[:5]:
            lines.append(f"    {key}: side_a_ok={ok_a} side_b_ok={ok_b} "
                         f"err_a={e_a!r} err_b={e_b!r}")
    if res.movers:
        if identity_required:
            ok = False
        lines.append(f"  MOVERS ({len(res.movers)}), first 5 with diff hunk:")
        for key, hunk in res.movers[:5]:
            lines.append(f"    {key}:")
            for hl in hunk.splitlines():
                lines.append(f"      {hl}")
    if res.census_hits is not None:
        mk = {k for k, _ in res.movers}
        off_a = sorted(mk - res.census_hits)       # moved, REF text has no census shape
        off_b = sorted(res.census_hits - mk)       # REF text has the shape, did not move
        lines.append(f"  CENSUS: movers={len(mk)} text-census-hits={len(res.census_hits)} "
                     f"off-diagonal(moved-without-shape)={len(off_a)} "
                     f"off-diagonal(shape-without-move)={len(off_b)}")
        for tag, off in (("moved without a REF census shape", off_a),
                         ("REF census shape but no move", off_b)):
            if off:
                ok = False
                lines.append(f"  CENSUS OFF-DIAGONAL, {tag} ({len(off)}), first 10:")
                lines.extend(f"    {k}" for k in off[:10])
    if floor is not None and res.both_ok < floor:
        ok = False
        lines.append(f"  REACH FLOOR VIOLATION: {res.both_ok} < floor {floor}")
    return ok, "\n".join(lines)


def stream_check(name, identity_required_default):
    """(floor, identity_required) of a stream the PINS dict does not name: the
    tally streams are identity-required like streams 1-2 (their floors are the
    per-tag ones, report_tally)."""
    return None, identity_required_default


# A tag whose measured count is below this is THIN and gets a MANIFEST: one
# named pattern that must carry it on both sides (a floor answers "did a lot
# stop", the manifest "did THIS one"; learnings §3).
THIN_TAG = 100


def report_tally(res, cell_pins, full_population):
    """The per-tag floors and manifests of one tally stream in one (variant,
    base) cell. cell_pins: VARIANT_PINS[cell] or None. Returns (ok, text)."""
    if res.tags is None:
        return True, ""
    lines = ["  tags (side a / side b): " + " ".join(
        f"{t}={res.tags[0][t]}/{res.tags[1][t]}" for t in sorted(set(res.tags[0]) | set(res.tags[1])))]
    ok = True
    if cell_pins is None:
        lines.append("  tag floors: NOT APPLIED (no VARIANT_PINS cell for this run)")
        return ok, "\n".join(lines)
    floors = cell_pins["tags"].get(res.name, {})
    if not floors:
        lines.append(f"  NO TAG FLOORS PINNED for {res.name} (K35: an unpinned tally is not a check)")
        return False, "\n".join(lines)
    for tag, fl in sorted(floors.items()):
        if full_population:
            for side in (0, 1):
                if res.tags[side][tag] < fl:
                    ok = False
                    lines.append(f"  TAG FLOOR side {'ab'[side]}: {tag} {res.tags[side][tag]} < {fl}")
    for tag, pat in sorted(cell_pins["manifest"].get(res.name, {}).items()):
        if not full_population and not any(pat in v for s in (0, 1) for v in res.tag_pats[s].values()):
            continue   # off the full corpus the manifest may be outside the sample
        for side in (0, 1):
            if pat not in res.tag_pats[side].get(tag, ()):
                ok = False
                lines.append(f"  MANIFEST side {'ab'[side]}: {pat!r} does not carry {tag}")
    if ok:
        lines.append(f"  tag floors: {len(floors)} pinned, all held"
                     + ("" if full_population else " (partial population: floors NOT applied, manifests are)"))
    return ok, "\n".join(lines)


def measured_cell(res_by_stream):
    """A VARIANT_PINS cell measured from one run's results: every reach (the
    smaller side), every tag count (the smaller side) and, for a THIN tag, the
    shortest pattern carrying it on both sides as its manifest."""
    cell = {"reach": {}, "tags": {}, "manifest": {}}
    for name, r in res_by_stream.items():
        if name in ("c-default", "c-vm", "emit-ir-vm", "facts"):
            cell["reach"][name] = r.both_ok
        if r.tags is None:
            continue
        tags = set(r.tags[0]) | set(r.tags[1])
        cell["tags"][name] = {t: min(r.tags[0][t], r.tags[1][t]) for t in sorted(tags)}
        for t in sorted(tags):
            if 0 < cell["tags"][name][t] < THIN_TAG:
                both = r.tag_pats[0][t] & r.tag_pats[1][t]
                if both:
                    cell["manifest"].setdefault(name, {})[t] = min(both, key=lambda p: (len(p), p))
    return cell


def write_pins(path, measured, trace_records):
    """The measured cells as python source for VARIANT_PINS /
    TRACE_VARIANT_RECORDS_FLOOR (a measurement, pasted in by a reviewed
    re-pin; never read back by this script)."""
    with open(path, "w") as fh:
        fh.write("VARIANT_PINS = {\n")
        for key in sorted(measured):
            fh.write(f"    {key!r}: {measured[key]!r},\n")
        fh.write("}\nTRACE_VARIANT_RECORDS_FLOOR = {\n")
        for v in sorted(trace_records):
            fh.write(f"    {v!r}: {trace_records[v]!r},\n")
        fh.write("}\n")


def run_variants(args, variants, bases, patterns, full_population, flag_args, tree, out_dir,
                 cc, run_full_sweep, trace_order, t0, plain_ref, plain_tree):
    """[DEC-FALLBACK] B0 item 1: the sweep once per (variant, base) cell, both
    sides built with the variant's `-D` set from `git archive` (the plain
    variant reuses the two default builds, whose CFLAGS are the Makefile's).
    Per cell: identity on every stream, the reach floors and the tally
    streams' tag floors/manifests from VARIANT_PINS. Per variant: the plumbing
    control, a self-check (first base) and, under --trace, the variant's own
    trace pair compared with trace_diff (records floor per variant)."""
    import trace_diff
    vstreams = [s for s in VARIANT_STREAMS if s in args.streams.split(",")]
    all_ok = True
    measured, trace_records = {}, {}
    fb_seen = set()
    for vname, vflags in variants:
        cf = (DEFAULT_BUILD_CFLAGS + " " + vflags).strip()
        if vflags.strip():
            vref, _ = build_from_rev(tree, args.ref, out_dir, cc, f"ref-{vname}", cflags=cf)
            vtree, _ = build_from_rev(tree, args.tree_rev, out_dir, cc, f"tree-{vname}", cflags=cf)
        else:
            vref, vtree = plain_ref, plain_tree
        print(f"\n===== VARIANT {vname} ({vflags or 'shipped limits'}): {args.ref} vs {args.tree_rev} =====")
        probs = [f"side {s}: {p}" for s, b in (("a", vref), ("b", vtree))
                 for p in variant_plumbing(b, vname, args.timeout)]
        for p in probs:
            print(f"  VARIANT PLUMBING: {p}")
        if probs:
            all_ok = False
            continue
        nwit = (sum(len(w) for w in VARIANT_WITNESSES.values()) if vname == "plain"
                else len(VARIANT_WITNESSES.get(vname, ())))
        print(f"  plumbing: {nwit} variant witness(es) read as this variant's limits predict, "
              f"both sides" + ("" if nwit else " (an ad-hoc variant: NO plumbing control)"))
        first_extra = list(ARM_BASES[bases[0]]) + flag_args
        if not args.no_self_check:
            vref2, _ = build_from_rev(tree, args.ref, out_dir, cc, f"ref2-{vname}", cflags=cf)
            res, *_ = run_full_sweep(vref, vref2, f"selfcheck-{vname}", run_extra=first_extra,
                                     streams=vstreams)
            sc_ok = True
            for r in res.values():
                ok, text = report_stream(r, identity_required=True)
                if not ok:
                    print(text)
                sc_ok = sc_ok and ok
            print(f"  self-check ({bases[0]}, {vref} vs an independent rebuild): "
                  f"{'PASSED' if sc_ok else 'FAILED'}")
            if not sc_ok:
                all_ok = False
                continue
        hashes = None
        for i, base in enumerate(bases):
            cell_streams = [s for s in vstreams if i == 0 or s not in BASELESS_STREAMS]
            extra = list(ARM_BASES[base]) + flag_args
            res, *_ = run_full_sweep(vref, vtree, f"{vname}-{base}", run_extra=extra,
                                     streams=cell_streams)
            if i == 0:
                hashes = {st: (res[st].hash_a, res[st].hash_b) for st in ARM_STREAMS if st in res}
            pins = None if flag_args else VARIANT_PINS.get((vname, base))
            print(f"-- cell {vname}/{base}" + (f" + {' '.join(flag_args)}" if flag_args else "")
                  + (" (no VARIANT_PINS cell)" if pins is None else "") + " --")
            if pins is None and not args.no_variant_floor:
                print("  NO VARIANT_PINS CELL: an unpinned variant cell is not a check "
                      "(--no-variant-floor waives, for a measurement)")
                all_ok = False
            for name, r in res.items():
                fl = None
                if name == "dumps":
                    fl = PINS["dump_surfaces_floor"]
                elif pins and full_population:
                    fl = pins["reach"].get(name)
                ok, text = report_stream(r, floor=fl, identity_required=True)
                print(text)
                all_ok = all_ok and ok
                if r.tags is not None:
                    ok, text = report_tally(r, pins, full_population)
                    print(text)
                    all_ok = all_ok and ok
            if not flag_args:
                measured[(vname, base)] = measured_cell(res)
        if args.trace:
            tcf = (TRACE_CFLAGS + " " + vflags).strip()
            tb_a, _ = build_from_rev(tree, args.ref, out_dir, cc, f"ref-trace-{vname}", cflags=tcf)
            tb_b, _ = build_from_rev(tree, args.tree_rev, out_dir, cc, f"tree-trace-{vname}", cflags=tcf)
            paths, byte_moves, _ = sweep_trace(patterns, tb_a, tb_b, args.timeout, args.jobs,
                                               out_dir, hashes or {}, extra=first_extra,
                                               tag=f"_{vname}")
            print(f"-- variant {vname}: trace ({bases[0]} base, {tcf}) --")
            for st, (ma, mb) in byte_moves.items():
                print(f"  trace build vs default build, {st}: stdout differs on {ma} / {mb} (must be 0)")
                all_ok = all_ok and not (ma or mb)
            ta, tb = trace_diff.load(paths[0]), trace_diff.load(paths[1])
            trace_records[vname] = {arm: min(sum(len(v) for k, v in ta.items() if k[1] == arm),
                                             sum(len(v) for k, v in tb.items() if k[1] == arm))
                                    for arm in ARM_STREAMS}
            floor = TRACE_VARIANT_RECORDS_FLOOR.get(vname) if full_population else 1
            if floor is None:
                print("  NO TRACE RECORDS FLOOR for this variant" +
                      (" (waived: --no-variant-floor)" if args.no_variant_floor else ""))
                all_ok = all_ok and args.no_variant_floor
                floor = 1
            declared = trace_diff.read_declared(args.trace_declared) if args.trace_declared else set()
            ok_t, text_t = trace_diff.compare(ta, tb, declared=declared, min_records=floor,
                                              unordered=not args.trace_ordered, order=trace_order)
            print(text_t)
            all_ok = all_ok and ok_t
            fb_seen |= {rec[trace_diff.FIELDS.index("site")] for recs in tb.values()
                        for rec in recs if len(rec) > trace_diff.FIELDS.index("site")}
    if args.trace and full_population:
        # [DEC-FALLBACK] B1: every fallback-trace site key prints on the
        # WORKING side of at least one variant (K35: a record that stopped
        # printing would otherwise hide inside the records floor), except the
        # two whose arrival no corpus compile makes (row_reach's declared
        # zeros; their witness is alloc_check W4/W5).
        missing = [k for k in FALLBACK_TRACE_SITES if k not in fb_seen]
        print(f"-- fallback-trace site keys reached (working, any variant): "
              f"{len(FALLBACK_TRACE_SITES) - len(missing)}/{len(FALLBACK_TRACE_SITES)}"
              + (f"; NOT REACHED: {', '.join(missing)}" if missing else ""))
        all_ok = all_ok and not missing
    with open(os.path.join(out_dir, "variant_tallies.tsv"), "w") as fh:
        fh.write("variant\tbase\tstream\tkey\tfloor\tmanifest\n")
        for (v, b), cell in sorted(measured.items()):
            for st, n in cell["reach"].items():
                fh.write(f"{v}\t{b}\t{st}\treach\t{n}\t\n")
            for st, tags in cell["tags"].items():
                for t, n in tags.items():
                    man = cell["manifest"].get(st, {}).get(t)
                    fh.write(f"{v}\t{b}\t{st}\t{t}\t{n}\t{encode_escape(man) if man else ''}\n")
    print(f"\nper-cell measurement: {os.path.join(out_dir, 'variant_tallies.tsv')}")
    if args.emit_pins:
        write_pins(args.emit_pins, measured, trace_records)
        print(f"measured pins written: {args.emit_pins}")
    if not full_population:
        print("(PARTIAL POPULATION: reach and tag floors NOT applied; identity, plumbing and "
              "manifests in the population are)")
    print(f"population: argv={len(patterns)}\nelapsed: {time.time() - t0:.1f}s")
    print("VARIANTS: " + ("CLEAN" if all_ok else "FAILED"))
    return 0 if all_ok else 1


# MEASURED per (variant, base) cell ([DEC-FALLBACK] B0 item 4: every floor in
# the instrument's OWN population -- corpus `pattern`/`pattern-esc` rows,
# `--features all`, 5,423 rows -- never decfb0's). One run, main ab583f6b
# against itself, both sides built separately from `git archive`, every cell
# identical (0 movers, 0 asymmetric), `--emit-pins`'s output pasted here:
#   python3 scripts/emit_sweep.py --ref HEAD --tree-rev HEAD --variant all \
#       --no-variant-floor --no-self-check --trace --trace-order fallback=ordered \
#       --emit-pins pins.py
# RE-MEASURED 2026-10-09 (lane decattr, abi 69: [DEC-VAR-ATTRIB]'s `no-variable`/
# `no-size-cap` tokens and [DEC-COLLAPSE-WASTE]'s shorter fallback sequences), the
# same command at 365caa6c against itself, every cell 0 movers / 0 asymmetric.
# RE-MEASURED again 2026-10-09 (lane decland, after the merge of main 5761cd03):
# K100's restart-restores-K turns lowered-cap refusals into compiles, so the
# lowsize/lowboth cells' `refused`/`refused-default` floors fell (lowsize byte
# 3270 -> 3255, stderr 487 -> 472) and their reach/`no-size-cap`/`yes-collapsed`
# counts rose; plain/lowdfa/lowthr unchanged. Same command at c0a0b76a against
# itself, every cell 0 movers / 0 asymmetric, manifests unchanged.
# RE-PINNED 2026-10-09 (lane rq3tri, session 102): R4e'.0b (abi 70, 82ff9432)
# grew each VM FUNC by +139..+184 B, which pushes `(x?)([a-z]+)+S\d(?i:s)qz\1`
# (tests/litscan/reqcube.rxt:480 and :492) over the LOWERED 30000-byte VM-code
# cap (30098 B), so it is refused on both sides: reach -2 on six lowsize/lowboth
# byte streams (c-default, c-vm, emit-ir-vm), never a mover. Reproduced with
# --ref 9c181041 --tree-rev 82ff9432 --variant lowsize --bases byte.
# RE-PINNED 2026-10-09 (lane rq2land, main 5a8b233e; its emitted text is d8c1b489's,
# every commit between them is docs): 6973d7f5 moved the six reach floors R4e'.0b
# moved and no tag floor, and RQ-3 (631771b7, abi 71) then moved the cells again, so
# `--variant all` read VARIANTS: FAILED on main with 0 movers and identical sides.
# Measured per commit, `--variant lowsize --variant lowboth`, each rev against itself
# (146 s a rev): c0a0b76a, 32a1c91f and 9c181041 read the pinned tags exactly.
# (1) 82ff9432 (R4e'.0b, +139..+184 B per VM FUNC) moves 9 distinct patterns across
# the lowered caps: the reqcube one over the VM-code cap (rq3tri's -2 reach), seven
# `yes` -> `no-size-cap` (`(a+)(a+?)`, `(?:aa|a)++ab`, `(?:a|aa)++ab`, `((a)(a))(a)`,
# `(log|login|logout)$`, `(?!(?1))(a\Kb)c`, `(?=(?1))(a\Kb)c`) and `(ab|ac){2,4}?`
# `yes` -> `yes-collapsed`; that is where the byte cells' no-backreference -2, yes -5,
# no-size-cap +4 come from, which 6973d7f5 left red. (2) 631771b7 adds `#define <PREFIX>_SIMD_
# GUARDED_BYTES 0x...ULL` to every artifact, a constant +52 B (16 of 16 measured
# pairs; the cap's quoted "bytes of emitted code" moves by the same 52, 30098 -> 30150
# for the reqcube pattern), so 18 more patterns cross: `(a{1,3}){64}`
# .. `{66}` (refused at c-default), `(\w*)(\W*)\2\1`, `(?1)a((?2))c(a+)b`,
# `(?:(?:b?|a+){0,2})+`, `(?:(?:b{0,2}|a+){0,2})+`, `^(?(DEFINE)(?<g>a+))(?&g)++ab$`
# (reach -2 or -5) and ten `yes` -> `no-size-cap`/`yes-collapsed`. Neither is a
# mover: the cap compares the same text on both sides. Re-measured at 5a8b233e
# against itself (the command above, `--variant lowsize --variant lowboth` only,
# no --trace) and pasted into the lowsize/lowboth cells; plain, lowdfa and lowthr
# are unchanged and TRACE_VARIANT_RECORDS_FLOOR was not re-measured. One thin-tag
# manifest left: lowsize/byte `-fno-prefilter-collapse` no-size-cap is now 104.
# Floors sit AT the measured value (the smaller side), DIFFER_PINS' stance: a
# B commit is a no-mover over one corpus, so a count below it is a corpus
# change (a reviewed re-pin) or a plumbing loss. `reach` is both_ok per
# stream; `tags` is the per-tag count of each TALLY stream; `manifest` names,
# for every tag under THIN_TAG, the shortest pattern carrying it on both
# sides. A tag absent from a cell had a measured count of 0 and has no floor.
# RE-PINNED 2026-10-09 (memfn R-12 VMLAZY, abi 72; slot17b, --ref 7b98a046 --tree-rev 1d8fae3b
# --variant all, the tree's own measurement): VMLAZY's lazy rmin prefix is +58 B of VM
# program per lazy prefix, so `(a{2,3}?){2,3}` (3 prefixes, hybrid 29936 -> 30110 B)
# crosses the LOWERED 30000-byte cap and drops its prefilter: yes-collapsed -1 in
# lowsize/lowboth byte emit-ir-auto and -fprefilter (21->20, 20->19, 31->30, 13->12).
# Every other move is a rise: tests/base/vm_lazy_rmin_prefix.rxt adds 20 corpus rows
# (reach +20 per stream). Pasted from variant_tallies.tsv via write_pins; every mover
# by id is a lazy pattern (lane vartri). Manifests unchanged; TRACE_VARIANT_RECORDS_FLOOR
# not re-measured (no --trace in that run).
# RE-PINNED 2026-10-11 (lane rlhbuild; the measured values are the kit's slot22 variants
# sweep, r15 62261bc3 vs f18935d4, population 5621; byte-identical in slot21): 13 tag
# floors (26 FLOOR lines, a/b pairs) in lowsize/lowdfa/lowboth/lowthr/plain stderr and
# emit-ir-auto* cells fell BELOW their pins with no mover (0 artifact diffs), so they are
# lowered to the measured value (floors sit AT the measured smaller side). MANIFESTS NOT
# re-measured: `(\p{Xwd})` and `((a)+)+` no longer carry their thin tags in slot22 and
# need a tree-measured --emit-pins run (OWED, see rlhbuild_report.md).
# RE-PINNED 2026-10-12 (lane sweeppins, main fae3987e8; discharges the OWED above): the
# header command without --trace (`--variant all --no-variant-floor --no-self-check
# --emit-pins`), HEAD against itself, corpus 5,645 rows / 384 composition files, every cell
# 0 movers / 0 asymmetric, the emitted VARIANT_PINS pasted through pprint (width 120, the
# block's own style); TRACE_VARIANT_RECORDS_FLOOR not re-measured. One reason per group:
#  - every cell's reach floors and most tag floors RISE: the corpus grew from the rows the
#    last full re-pin (decattr/decland, 5,423) and the slot22 partial re-pin measured; the
#    old floors had 1-4% slack. Each floor is again AT the measured smaller side.
#  - FALL by one: lowsize/utf8 emit-ir-auto no-size-cap 290->289 and stderr stderr-default
#    357->356, lowboth/utf8 no-size-cap 267->266 and stderr-default 416->415 (the four
#    cells slot24 read as "one count low", a/b alike, 0 artifact diffs). Cause: seambuild
#    (abi 76, 337f9a6ed) makes the seam helpers `static inline`, so a lowered-cap compile
#    emits slightly less code and one pattern leaves `no-size-cap`. BISECTED: `--ref
#    337f9a6ed^ --tree-rev 337f9a6ed --variant lowsize --bases utf8` reads no-size-cap
#    290/289, refused 3348/3347, yes 1238/1239, no-backreference 461/462 (a/b), so the
#    parent holds the old pins and the commit is the sole cause.
#  - MANIFESTS (thin tags, shortest pattern carrying the tag on both sides): `((a)+)+` ->
#    `((ab)+c)+` (lowsize/lowboth byte no-size-cap, lowsize stderr-default) and
#    `(\p{Xwd})` -> `(\p{Xwd})x` (plain/lowthr utf8 no-size-cap): the tag moved to the
#    pattern that still crosses the cap after the stamps grew (rlhbuild/seambuild);
#    `a.{1,50000}z` replaces three no-dfa-overflow / yes-collapsed witnesses (a corpus row
#    that is shorter); lowboth/byte stderr-default has 111 carriers now, no longer thin.
# RE-PINNED 2026-10-16 (lane swfix, main b72291d84; the header command with
# `--ref HEAD --tree-rev HEAD --variant all --no-self-check --emit-pins`, HEAD against
# itself, corpus 5,790 rows, every cell 0 movers / 0 asymmetric; the emitted VARIANT_PINS
# pasted through pprint, width 120). `--variant all` had read 40 TAG FLOOR lines (20 a/b
# pairs, identical on both sides) since the 2026-10-12 re-pin. Every FALL is one of two
# compiler events, each BISECTED with a two-revision run (`--ref A --tree-rev B --variant
# lowsize --bases byte,utf8 --no-variant-floor`: the corpus is B's for both sides, so the
# a/b columns isolate the compiler) and attributed per pattern with the two lowsize
# binaries, so no floor fell for a lost witness; reach and the other tag floors RISE
# with the corpus (5,645 -> 5,790 rows) and each floor is again AT the measured smaller side.
#  - fae3987e8 -> e842fe537 (cpb02 B0-B2 + B4, abi 77): `<PREFIX>_COMPOUND` is +27 B on
#    every artifact, so six utf8/byte patterns cross the LOWERED code cap that fit before:
#    no-backreference -1 (`(\w*)(\W*)\2\1` utf8 -> refused; its byte twin crossed at
#    631771b7), yes -> no-size-cap `((\xb0)|\xb1){2}\xb2`, `[a-c]*(?:(?=)|)\W`,
#    `^(?:(?<g>a)){0}(?:(?<h>bc)){0}xbc(?<=(?&g)|(?&h))$`, yes -> yes-collapsed `(.{3})cat`,
#    `^(a?)(?2){2}$(?(DEFINE)(a))`. That is the lowsize/lowboth no-backreference 462 -> 461.
#  - e842fe537 -> 206cf0a0b (B3 [OPT-REVEND], abi 78: the one-seed/tagged rev-end walk,
#    the removed reverse view selector): end-pinned patterns got SMALLER artifacts and no
#    longer need the lowered cap's prefilter drop. utf8: 23 distinct patterns (32 rows),
#    every one a `$`/`\z` pattern (`(?s)(.+)$`, `([^/]+)$`, `(.*)\.txt$`, ...), move
#    `no-size-cap` -> `yes` (no-size-cap 295 -> 263, yes +32, stderr-default 362 -> 330 on
#    lowsize); byte: the same, -7 / +7 (and yes-collapsed -1 under `-fprefilter`).
#    The tag is not retired: it keeps 263 (utf8) / 76 (byte) carriers and its manifests
#    are unchanged.
#  - 206cf0a0b -> HEAD moves no tag (kit, docs, test pins only).
# MANIFESTS (thin tags) re-measured by the run itself and unchanged.
# RE-PINNED 2026-10-22 (lane vrepin/vrepin3, re-measured after merging main a8897e529). `--variant all` read
# the lowered-cap TAG FLOORS below pin: lowsize/lowboth byte no-linked-call 123 -> 122, yes
# 1456 -> 1446, no-size-cap 76 -> 83, yes-collapsed 33 -> 35, refused 3444 -> 3446. CAUSE,
# bisected (705-vrepin-bisect) to 813f43ec8 ([MEASURE-SET] M0, abi 81 -> 82): its stamp
# scaffolding (`<PREFIX>_MEASURES`, rx_info.measures) grows every artifact, the size cap counts
# code bytes scaffolding included (D84, m0build_report.md 8.3: +79), so ~10 patterns just under
# the LOWERED 30000 B cap now cross it (yes -> no-size-cap / yes-collapsed). Not a corpus move
# for those cells (M0 adds no corpus rows) and not a regression: a declared mover, the R4e'.0b
# / VMLAZY shape above (ruled legitimate, manager 2026-10-22; docs/dev/lanes/vrepin_report.md).
# The paste also carries the corpus growth since 7900bfeb2 (every reach and the rising tag
# floors, from `--variant all --emit-pins`, jobs 709/711-vrepin-*), and utf8's thin
# yes-collapsed manifest witness is now the shorter `(a){2,4}`. Pasted through pprint
# (width 120); TRACE_VARIANT_RECORDS_FLOOR not re-measured.
# RE-PINNED 2026-11-12 (lane kclose4; BYTE cells only, utf8 untouched): job 580-kit-kclose2-r13a
# (`--ref dc1988069 --tree-rev HEAD --variant all --bases byte --trace --emit-pins`, lane/memfn-kclose
# tip, corpus 6,479 rows, 0 movers / 0 asymmetric) read 13 TAG FLOORs below pin with IDENTICAL a/b
# sides, so main dc1988069 itself reads them: the pins were stale on main (last byte re-pin 7924c9136,
# 2026-10-22, corpus ~5.8k), not a branch effect. Every FALL is in a LOWERED-cap cell:
#  - lowsize/lowboth no-linked-call 122 -> 96, yes-collapsed 35 -> 22 / 46 -> 31 (-fprefilter 32 -> 20),
#    while no-size-cap rose 83 -> 214 / 81 -> 199 and plain/lowdfa/lowthr no-linked-call ROSE 131 -> 132:
#    artifacts grew past the LOWERED 30000 B code cap (`(a|b(?1)c)+d` is refused at 31331 B on both
#    sides; it compiles in plain), the R4e'.0b / M0 shape above. Not attributed to one main commit.
#  - lowdfa/lowboth fall by one: yes-collapsed 28 -> 27, no-dfa-overflow 14 -> 13 / 37 -> 36 /
#    9 -> 8 / 32 -> 31, stderr-default 37 -> 36 (one pattern no longer crosses the 3000-element DFA cap).
# Reach and the other floors RISE with the corpus. The emitted byte cells (reach, tags, manifests)
# pasted through pprint (width 120): no-linked-call is now thin in lowsize/lowboth (`(?R)a`),
# no-size-cap no longer is; no-callout (`a(?C)b`) and stderr-vm (`(a{3,5}){3,6}`) are new tags.
# RE-PINNED 2026-11-12 (lane kclose5; UTF8 cells only, byte cells as kclose4 left them): job
# 597-kit-kclose5-utf8 (`--ref dc1988069 --tree-rev HEAD --variant all --bases utf8 --trace --emit-pins`,
# corpus 6,479 rows, 0 movers / 0 asymmetric, a == b in every stream) read the utf8 TAG FLOORs below pin.
# Cause: ebcc10aa1 (lane/trailgc, K134, D183, abi 93) adds ~1860 B per artifact with a trail checkpoint
# (cost accepted 2026-11-10), so more artifacts cross the LOWERED size caps (no-size-cap rises, e.g.
# lowboth no-size-cap 256 -> 410, lowsize 279 -> 439; lowered-cap no-linked-call 100 -> 16, others fall), plus
# corpus growth. Pasted through pprint (width 120) from the job's pins.py.
# RE-PINNED 2026-11-13 (lane yespin; plain/lowthr BYTE emit-ir-auto and -fno-prefilter-collapse 'yes' only,
# 1740 -> 1727): `--ref 233e0af5d --tree-rev 233e0af5d --variant plain --variant lowthr --bases byte
# --emit-pins` (corpus 7,034 rows, 0 movers / 0 asymmetric, a == b) read those four floors high; every
# other floor held. CAUSE, bisected over the 16 distinct corpus patterns that read 'yes' at 646a8c0be and
# not at the tip (13 corpus rows): a60681ae2 (lane nevermatch, abi 100 -> 102; 004a7849e merges it) turns a
# never-matching VM hybrid into the DFA empty artifact, and a DFA winner refuses --emit-ir, so yes -> refused:
# `(?=a)z`, `((?*a)z)`, `(?>a\b)c`, `(a)\b(b)`, `a\K\bb`, `(?=a)\Kb` and their siblings. Intended effect
# (nevermatch's own +16 hybrids in the partlayout never-match set), no answer changes.
# RE-PINNED 2026-11-13 (lane yespin2; 36 TAG FLOOR cells, every variant/base the floors read low in,
# measured `--ref HEAD --tree-rev HEAD --variant all --emit-pins` at a07f76d6c, 7,034 rows, a == b; only the
# floors that read BELOW their pin were lowered, the others (corpus growth, +refused) stay as floors). CAUSES,
# each shown by compiling the corpus with the SAME variant -D set at 646a8c0be (last byte pin) and at the tip:
#   (1) 'yes' in every cell (plain/lowthr utf8 1788 -> 1776, lowdfa 1719/1755 -> 1706/1742, the lowsize/lowboth
#       yes and -fprefilter yes cells): the 16 never-match patterns of the entry above go yes -> refused in
#       EVERY variant and base (a60681ae2); utf8 also gains `(*UCP)(?<=\w)x` refused -> yes (UCP lookbehind),
#       which is why the utf8 drop is 12 rows, not 13. Intended.
#   (2) lowsize/lowboth ONLY: abi 103 [FIND-MINW] (06699f615) adds ~106-120 emitted bytes per artifact (entry
#       and skip checks, `attempt_max`; its report's re-pin list), so artifacts sitting at the LOWERED size
#       caps cross them: byte `((a)|ab){9,17}c` and 2 siblings yes-collapsed -> no-size-cap, `(a+)(a+)` yes ->
#       no-size-cap, 3 yes -> yes-collapsed, `(?:a(?R)?)+b` no-linked-call -> refused (96 -> 95); utf8
#       `(a)(?!\1)*z` and `(a)(?=\1)*z` no-backreference -> refused (421 -> 419) and 5 yes-collapsed ->
#       no-size-cap (yes-collapsed 26 -> 23, 32 -> 29). The probe stepped to 06699f615 exactly (004a7849e and
#       its first parent read as the old state). Not reachable at the shipped caps.
#   (3) lowsize/lowboth utf8, two smaller edge steps on the same mechanism: abi 99 famland (e30a31174; its
#       famfix lane re-records +18 bytes on 12 stamp rows) moves `(?!)*z` yes -> no-size-cap, and abi 100
#       pffix (e41ac3534, src diff is emit_dfa.c only) moves `((?:a|){0,4}c)` yes -> yes-collapsed; both are
#       cap-edge artifacts, bisected to those merges by the same probe. (Inferred, not separately rebuilt:
#       that the +bytes are the stamp/abi text; the commit step is measured.)
#   The lowsize/lowboth UTF8 `stderr-vm` manifest witness `(a{2,4})+` (no-size-cap -> refused by (2)) becomes
#   `(a)(?!\1)*z`, the pick `--emit-pins` measures; the tag's population (14) is unchanged.
#   No answer changed in any cell (0 movers, 0 asymmetric); no optimisation lost at the shipped caps.
# RE-PINNED 2026-12-03 (lane vlbland; pre-existing on main f979cbfbd, which read the same `TAG FLOOR side a/b:
# no-callout 44 < 45` and `no-dfa-overflow 1 < 3`; closes the small-fix list's stale VARIANT_PINS item). Measured
# ON THIS TREE (62c938174, corpus 7,880 rows): `--ref 62c938174 --tree-rev 62c938174 --variant all --no-self-check
# --emit-pins`, a == b, box job 300-vlbland-*.floorsmeas. Pasted through pprint (width 120) from its pins.py;
# TRACE_VARIANT_RECORDS_FLOOR not re-measured.
# RE-PINNED 2026-12-03 (lane vlbmerge): main ee85ccf0f merged into [VLOOKBEHIND] stage 2. Measured ON THE MERGED
# TREE (d72ea0120, corpus 7,902 rows: main's +22 over stage 2's 7,880): `--ref d72ea0120 --tree-rev d72ea0120
# --variant all --no-self-check --emit-pins`, a == b, VARIANTS CLEAN, box job 153-vlbmerge-floorsmeas. Every moved
# leaf rises (107 leaves: reach +22 per stream, tag counts +2..+22), the corpus rows main added; pasted through
# pprint (width 120) from its pins.py; TRACE_VARIANT_RECORDS_FLOOR not re-measured.
# RE-PINNED 2026-12-08 ([U3-CHECKDEBT] 4, lane u3debt): `refused-default` fell in 8 cells
# (plain/lowdfa/lowthr byte 671 -> 670 and utf8 568 -> 565, lowsize utf8 1092 -> 943, lowboth
# utf8 973 -> 969), both sides identical on main (VARIANTS: FAILED on tag floors only, 0
# movers). Every drop is a REFUSAL THAT NOW COMPILES, no loss: K177's size-cap decline to
# the VM (f4aeae23c's witnesses, carried to main by 3956e78dd) and K179's NFA-state-cap decline
# (45c64738a, merged 23b104038). Bisected on the plain/byte cell with `--ref 103c9abe7
# --tree-rev HEAD --variant plain --bases byte --streams stderr` (population 7,964 both sides;
# 4 movers, all `default rc=1 -> rc=0`): the two that were refused "NFA exceeds 131072 states"
# (`a{0,65535}b`, the size_term row) are K179's; the two refused "pattern too large: N bytes of
# emitted C source" (`[ab]*a[ab]{13}c?d?e?f?`, the 30-group alternation row) are K177's. Single
# patterns bisected over the commit list (`git log` order): `a{0,65535}b` first compiles at
# d5bf65ea0, `[ab]*a[ab]{13}c?d?e?f?` at 3956e78dd (the merge of main's K177 into k178fix2). The utf8 and lowered-cap
# cells carry the same two causes (lowsize utf8: 158 movers, refused 1,095 -> 943,
# stderr-default 784 -> 934; lowboth utf8 12; plain utf8 6), every mover refused -> compiled.
# MOVER COUNTS, reconciled (r198 PINS-4; ROWS, not behaviour changes): lowsize utf8 `refused-default`
# 1,095 -> 943 = 152 rows (94 distinct patterns); lowboth utf8 976 -> 969 = 7 rows; plain utf8 6 rows; plain/byte
# 671 -> 670 is ONE behaviour mover on the 103c9abe7 population plus 3 rows ADDED since (size_decline_nfa.rxt /
# size_decline_dfa.rxt): 671 + 3 - 4 = 670. Nothing went compiled -> refused. Two lowsize/lowboth movers were
# refused by the VM-emit-CODE cap, still K177's rung 4b (K177 names both caps).
# r198 PINS-1: that re-pin lowered only the red `refused-default` leaves; the cells' `stderr` streams ROSE with the
# same cause (the K177 notes), and the corpus had grown since the other streams were pinned (the reach floors sat
# 60-210 below measured), so ALL TEN cells (reach, every tag stream, thin-tag manifests) are re-pinned WHOLE,
# pprint width 120, from one `--ref HEAD --tree-rev HEAD --variant all --bases byte,utf8 --emit-pins` run
# (7,964 patterns, 479 composition files, a == b, VARIANTS CLEAN), not leaf by leaf.
# RE-PINNED 2026-12-13 ([CHECKERS] U3 step 4, lane u3fix, r232 FREEZE NOTE: u3flip's named follow-up). Measured ON
# THIS TREE (694f4ecbe, corpus 8,088 rows: +124 since the r198 pin's 7,964): `--ref 694f4ecbe --tree-rev 694f4ecbe
# --variant all --bases byte,utf8 --no-self-check --emit-pins`, a == b, 0 movers / 0 asymmetric in every stream, box
# job 100-main-u3fix-floorsmeas; red on the tag floors below only. ALL TEN cells re-pinned WHOLE (pprint width 120);
# TRACE_VARIANT_RECORDS_FLOOR not re-measured. Every manifest witness unchanged; 90 leaves rose (corpus growth).
# LOWERED (80 leaves), each with its reason:
# - emit-ir-auto, emit-ir-auto[-fno-prefilter], emit-ir-auto[-fno-prefilter-collapse]: `yes`, `yes-collapsed`,
#   `no-nullable-exact`, `no-size-cap`, `no-fno-prefilter` fall in every cell (plain/byte `yes` 2187 -> 1554) and
#   `refused` rises by the same plus the corpus growth (plain/byte: tags -681, refused +805 = 681 + 124): the flip
#   hosts a lookaround on the DFA by default (tuning.md §2.32¶1 row 2), and `--emit-ir=auto`'s VM listing refuses
#   a DFA artifact, so those patterns leave the VM tags for `refused` (u3flip's 4a/4b/4c sweeps read the same
#   falls on both sides: docs/dev/lanes/u3flip_report.md).
# - stderr (lowsize/lowboth only; byte `stderr-default`, utf8 `refused-default`/`stderr-default`/`stderr-vm`):
#   bisected on lowsize/utf8, b95e667b9 (pre-flip) vs this tree, stderr stream (box job 100-main-u3fix-stderrbisect:
#   159 movers, 0 asymmetric; refused-default 945 -> 930, stderr-default 950 -> 810): lookaround patterns the DFA now
#   hosts no longer hit the lowered VM code cap ("pattern too large ... bytes of emitted code", e.g.
#   `(?<=foo|fob|fo{2,3}x)y` rc 1 -> 0) or its "dropped the VM hybrid's prefilter" note (`(?<=ab|ac|a{1,2})x`).
#   `--engine=vm` alone (every corpus pattern, both lowsize builds, u3fix scratch vmbisect.py): 16 movers, all TEXT,
#   the size-cap refusal's byte count 36 lower, rc unchanged; the fall in `refused-vm`/`stderr-vm`
#   (1086 -> 1085, 35 -> 34) is TWO patterns, one per tag (lane u3bisect, docs/dev/lanes/u3bisect_report.md):
#   `(?<!a|bc)*z` (size-cap refusal) and `(?<=a{1,2})(?:foo|fob|fox)` (required-run-handoff drop note) under
#   `--engine=vm -e utf8` at the lowered caps; the flip a5d3b4417 moves both (a forced-VM artifact now hosts
#   its lookaround as the DFA checker product, tuning.md §2.32¶1 row 2, so its emitted VM code is smaller and
#   fits the cap); `-fno-long-lookaround-dfa` restores both.
# LOWERED 2026-12-24 (lane bugset3, K257), 12 leaves: plain/lowdfa/lowthr `refused-default` and `refused-vm`, byte
#   670 -> 669 and utf8 565 -> 562, 614 -> 611. Three of tests/modifiers/xmode_utf8.rxt's patterns (`(?x)a\\`, `(?x)[`,
#   `(?xx)[`) were refused only because the reader cut them at U+2028; read whole, they compile. Measured with
#   `--variant all --bases byte,utf8 --streams stderr`: 0 movers, no other floor below its pin.
# RE-PINNED 2026-12-25 (lane corpwalk): the lowdfa and lowboth utf8 cells' `no-nullable-collapsed` floors 4 -> 2 and
# their manifest witness `[^c]{0,4}$` -> `(?:ab){0,16000}`. 94c4a66d3 (K237) builds the utf8 start gate node only where
# an empty match can lie before a non-ASCII byte, so `[^c]{0,4}$` and `(?m)[^c]{0,4}$` now build their DFA inside the
# lowered 3000 elements and take the DFA engine (no VM listing, tag `refused`); at its parent both carry the tag. Right:
# the DFA artifact of `[^c]{0,4}$` answers as libpcre2 does. No other floor or witness of these cells failed.
VARIANT_PINS = {('lowboth', 'byte'): {'manifest': {'emit-ir-auto': {'no-callout': b'a(?C)b',
                                                                    'no-dfa-overflow': b'x(?!a)(?!b)(?!c)(?!d)(?!e)(?'
                                                                                       b'!f)(?!g)(?!h)(?!i)(?!j)(?!k)'
                                                                                       b'(?!l)(?!m)(?!n)(?!o)(?!p)(?!'
                                                                                       b'q)',
                                                                    'no-nullable-collapsed': b'(?:ab){0,16000}',
                                                                    'no-variable': b'${v}x',
                                                                    'yes-collapsed': b'a{500}'},
                                                   'emit-ir-auto[-fno-prefilter-collapse]': {'no-callout': b'a(?C)b',
                                                                                             'no-dfa-overflow': b'a{50'
                                                                                                                b'0}',
                                                                                             'no-variable': b'${v}x'},
                                                   'emit-ir-auto[-fno-prefilter]': {'no-callout': b'a(?C)b',
                                                                                    'no-dfa-overflow': b'a{500}',
                                                                                    'no-nullable-collapsed': b'(?:ab){0'
                                                                                                             b',16000}',
                                                                                    'no-variable': b'${v}x'},
                                                   'emit-ir-auto[-fprefilter]': {'yes-collapsed': b'(a){2,4}?'},
                                                   'stderr': {'stderr-vm': b'((ab)+c)+'}},
                                      'reach': {'c-default': 7280, 'c-vm': 7273, 'emit-ir-vm': 7290, 'facts': 7032},
                                      'tags': {'emit-ir-auto': {'no-backreference': 646,
                                                                'no-callout': 44,
                                                                'no-dfa-overflow': 1,
                                                                'no-linked-call': 100,
                                                                'no-nullable-collapsed': 1,
                                                                'no-nullable-exact': 159,
                                                                'no-size-cap': 198,
                                                                'no-variable': 45,
                                                                'refused': 5529,
                                                                'yes': 1325,
                                                                'yes-collapsed': 40},
                                               'emit-ir-auto[-fno-prefilter-collapse]': {'no-backreference': 646,
                                                                                         'no-callout': 44,
                                                                                         'no-dfa-overflow': 42,
                                                                                         'no-linked-call': 100,
                                                                                         'no-nullable-exact': 159,
                                                                                         'no-size-cap': 217,
                                                                                         'no-variable': 45,
                                                                                         'refused': 5509,
                                                                                         'yes': 1326},
                                               'emit-ir-auto[-fno-prefilter]': {'no-backreference': 646,
                                                                                'no-callout': 44,
                                                                                'no-dfa-overflow': 13,
                                                                                'no-fno-prefilter': 1595,
                                                                                'no-linked-call': 100,
                                                                                'no-nullable-collapsed': 1,
                                                                                'no-nullable-exact': 159,
                                                                                'no-variable': 45,
                                                                                'refused': 5485},
                                               'emit-ir-auto[-fprefilter]': {'refused': 5863,
                                                                             'yes': 2203,
                                                                             'yes-collapsed': 22},
                                               'stderr': {'refused-default': 808,
                                                          'refused-vm': 815,
                                                          'stderr-default': 221,
                                                          'stderr-vm': 10}}},
                ('lowboth', 'utf8'): {'manifest': {'emit-ir-auto': {'no-callout': b'a(?C)b',
                                                                    'no-linked-call': b'(?R)a',
                                                                    'no-nullable-collapsed': b'(?:ab){0,16000}',
                                                                    'no-variable': b'${v}x',
                                                                    'yes-collapsed': b'a{500}'},
                                                   'emit-ir-auto[-fno-prefilter-collapse]': {'no-callout': b'a(?C)b',
                                                                                             'no-linked-call': b'(?R)a',
                                                                                             'no-variable': b'${v}x'},
                                                   'emit-ir-auto[-fno-prefilter]': {'no-callout': b'a(?C)b',
                                                                                    'no-linked-call': b'(?R)a',
                                                                                    'no-nullable-collapsed': b'(?:ab){0,16000}',
                                                                                    'no-variable': b'${v}x'},
                                                   'emit-ir-auto[-fprefilter]': {'yes-collapsed': b'(a){2,4}'},
                                                   'stderr': {'stderr-vm': b'(?:a+)+b'}},
                                      'reach': {'c-default': 7130, 'c-vm': 7003, 'emit-ir-vm': 7016},
                                      'tags': {'emit-ir-auto': {'no-backreference': 551,
                                                                'no-callout': 39,
                                                                'no-dfa-overflow': 280,
                                                                'no-linked-call': 18,
                                                                'no-nullable-collapsed': 2,
                                                                'no-nullable-exact': 158,
                                                                'no-size-cap': 417,
                                                                'no-variable': 38,
                                                                'refused': 5432,
                                                                'yes': 1113,
                                                                'yes-collapsed': 38},
                                               'emit-ir-auto[-fno-prefilter-collapse]': {'no-backreference': 551,
                                                                                         'no-callout': 39,
                                                                                         'no-dfa-overflow': 321,
                                                                                         'no-linked-call': 18,
                                                                                         'no-nullable-exact': 158,
                                                                                         'no-size-cap': 440,
                                                                                         'no-variable': 38,
                                                                                         'refused': 5410,
                                                                                         'yes': 1113},
                                               'emit-ir-auto[-fno-prefilter]': {'no-backreference': 551,
                                                                                'no-callout': 39,
                                                                                'no-dfa-overflow': 283,
                                                                                'no-fno-prefilter': 1611,
                                                                                'no-linked-call': 18,
                                                                                'no-nullable-collapsed': 2,
                                                                                'no-nullable-exact': 158,
                                                                                'no-variable': 38,
                                                                                'refused': 5386},
                                               'emit-ir-auto[-fprefilter]': {'refused': 6240,
                                                                             'yes': 1818,
                                                                             'yes-collapsed': 30},
                                               'stderr': {'refused-default': 958,
                                                          'refused-vm': 1085,
                                                          'stderr-default': 836,
                                                          'stderr-vm': 34}}},
                ('lowdfa', 'byte'): {'manifest': {'emit-ir-auto': {'no-callout': b'a(?C)b',
                                                                   'no-dfa-overflow': b'x(?!a)(?!b)(?!c)(?!d)(?!e)(?'
                                                                                      b'!f)(?!g)(?!h)(?!i)(?!j)(?!k)'
                                                                                      b'(?!l)(?!m)(?!n)(?!o)(?!p)(?!q)',
                                                                   'no-nullable-collapsed': b'(?:ab){0,16000}',
                                                                   'no-variable': b'${v}x',
                                                                   'yes-collapsed': b'a{500}'},
                                                  'emit-ir-auto[-fno-prefilter-collapse]': {'no-callout': b'a(?C)b',
                                                                                            'no-dfa-overflow': b'a{50'
                                                                                                               b'0}',
                                                                                            'no-variable': b'${v}x'},
                                                  'emit-ir-auto[-fno-prefilter]': {'no-callout': b'a(?C)b',
                                                                                   'no-dfa-overflow': b'a{500}',
                                                                                   'no-nullable-collapsed': b'(?:ab){0'
                                                                                                            b',16000}',
                                                                                   'no-variable': b'${v}x'},
                                                  'stderr': {'stderr-default': b'a{500}'}},
                                     'reach': {'c-default': 7418, 'c-vm': 7418, 'emit-ir-vm': 7442, 'facts': 7436},
                                     'tags': {'emit-ir-auto': {'no-backreference': 681,
                                                               'no-callout': 57,
                                                               'no-dfa-overflow': 8,
                                                               'no-linked-call': 141,
                                                               'no-nullable-collapsed': 1,
                                                               'no-nullable-exact': 167,
                                                               'no-variable': 45,
                                                               'refused': 5385,
                                                               'yes': 1562,
                                                               'yes-collapsed': 41},
                                              'emit-ir-auto[-fno-prefilter-collapse]': {'no-backreference': 681,
                                                                                        'no-callout': 57,
                                                                                        'no-dfa-overflow': 50,
                                                                                        'no-linked-call': 141,
                                                                                        'no-nullable-exact': 167,
                                                                                        'no-variable': 45,
                                                                                        'refused': 5385,
                                                                                        'yes': 1562},
                                              'emit-ir-auto[-fno-prefilter]': {'no-backreference': 681,
                                                                               'no-callout': 57,
                                                                               'no-dfa-overflow': 19,
                                                                               'no-fno-prefilter': 1614,
                                                                               'no-linked-call': 141,
                                                                               'no-nullable-collapsed': 1,
                                                                               'no-nullable-exact': 167,
                                                                               'no-variable': 45,
                                                                               'refused': 5363},
                                              'emit-ir-auto[-fprefilter]': {'refused': 5623, 'yes': 2465},
                                              'stderr': {'refused-default': 669,
                                                         'refused-vm': 669,
                                                         'stderr-default': 48}}},
                ('lowdfa', 'utf8'): {'manifest': {'emit-ir-auto': {'no-callout': b'a(?C)b',
                                                                   'no-nullable-collapsed': b'(?:ab){0,16000}',
                                                                   'no-variable': b'${v}x',
                                                                   'yes-collapsed': b'a{500}'},
                                                  'emit-ir-auto[-fno-prefilter-collapse]': {'no-callout': b'a(?C)b',
                                                                                            'no-variable': b'${v}x'},
                                                  'emit-ir-auto[-fno-prefilter]': {'no-callout': b'a(?C)b',
                                                                                   'no-nullable-collapsed': b'(?:ab){0,16000}',
                                                                                   'no-variable': b'${v}x'},
                                                  'stderr': {'stderr-vm': b'((?:(?:(?:[^a]{1,2}|[^a]??|.{0,2}?)+){0,'
                                                                          b'6}(){2,3}){1,2}){2,3}'}},
                                     'reach': {'c-default': 7523, 'c-vm': 7474, 'emit-ir-vm': 7498},
                                     'tags': {'emit-ir-auto': {'no-backreference': 687,
                                                               'no-callout': 57,
                                                               'no-dfa-overflow': 287,
                                                               'no-linked-call': 141,
                                                               'no-nullable-collapsed': 2,
                                                               'no-nullable-exact': 171,
                                                               'no-variable': 45,
                                                               'refused': 5029,
                                                               'yes': 1618,
                                                               'yes-collapsed': 49},
                                              'emit-ir-auto[-fno-prefilter-collapse]': {'no-backreference': 687,
                                                                                        'no-callout': 57,
                                                                                        'no-dfa-overflow': 340,
                                                                                        'no-linked-call': 141,
                                                                                        'no-nullable-exact': 171,
                                                                                        'no-variable': 45,
                                                                                        'refused': 5029,
                                                                                        'yes': 1618},
                                              'emit-ir-auto[-fno-prefilter]': {'no-backreference': 687,
                                                                               'no-callout': 57,
                                                                               'no-dfa-overflow': 292,
                                                                               'no-fno-prefilter': 1684,
                                                                               'no-linked-call': 141,
                                                                               'no-nullable-collapsed': 2,
                                                                               'no-nullable-exact': 171,
                                                                               'no-variable': 45,
                                                                               'refused': 5007},
                                              'emit-ir-auto[-fprefilter]': {'refused': 5575, 'yes': 2513},
                                              'stderr': {'refused-default': 562,
                                                         'refused-vm': 611,
                                                         'stderr-default': 341,
                                                         'stderr-vm': 1}}},
                ('lowsize', 'byte'): {'manifest': {'emit-ir-auto': {'no-callout': b'a(?C)b',
                                                                    'no-dfa-overflow': b'x(?!a)(?!b)(?!c)(?!d)(?!e)(?'
                                                                                       b'!f)(?!g)(?!h)(?!i)(?!j)(?!k)'
                                                                                       b'(?!l)(?!m)(?!n)(?!o)(?!p)(?!'
                                                                                       b'q)',
                                                                    'no-nullable-collapsed': b'(?:ab){0,16000}',
                                                                    'no-variable': b'${v}x',
                                                                    'yes-collapsed': b'(a){2,4}?'},
                                                   'emit-ir-auto[-fno-prefilter-collapse]': {'no-callout': b'a(?C)b',
                                                                                             'no-dfa-overflow': b'a{0,'
                                                                                                                b'6553'
                                                                                                                b'5}b',
                                                                                             'no-variable': b'${v}x'},
                                                   'emit-ir-auto[-fno-prefilter]': {'no-callout': b'a(?C)b',
                                                                                    'no-dfa-overflow': b'a{0,65535}b',
                                                                                    'no-nullable-collapsed': b'(?:ab){0'
                                                                                                             b',16000}',
                                                                                    'no-variable': b'${v}x'},
                                                   'emit-ir-auto[-fprefilter]': {'yes-collapsed': b'(a){2,4}?'},
                                                   'stderr': {'stderr-vm': b'((ab)+c)+'}},
                                      'reach': {'c-default': 7305, 'c-vm': 7273, 'emit-ir-vm': 7290, 'facts': 7060},
                                      'tags': {'emit-ir-auto': {'no-backreference': 646,
                                                                'no-callout': 44,
                                                                'no-dfa-overflow': 1,
                                                                'no-linked-call': 100,
                                                                'no-nullable-collapsed': 1,
                                                                'no-nullable-exact': 148,
                                                                'no-size-cap': 211,
                                                                'no-variable': 45,
                                                                'refused': 5565,
                                                                'yes': 1299,
                                                                'yes-collapsed': 28},
                                               'emit-ir-auto[-fno-prefilter-collapse]': {'no-backreference': 646,
                                                                                         'no-callout': 44,
                                                                                         'no-dfa-overflow': 7,
                                                                                         'no-linked-call': 100,
                                                                                         'no-nullable-exact': 148,
                                                                                         'no-size-cap': 235,
                                                                                         'no-variable': 45,
                                                                                         'refused': 5563,
                                                                                         'yes': 1300},
                                               'emit-ir-auto[-fno-prefilter]': {'no-backreference': 646,
                                                                                'no-callout': 44,
                                                                                'no-dfa-overflow': 5,
                                                                                'no-fno-prefilter': 1560,
                                                                                'no-linked-call': 100,
                                                                                'no-nullable-collapsed': 1,
                                                                                'no-nullable-exact': 148,
                                                                                'no-variable': 45,
                                                                                'refused': 5539},
                                               'emit-ir-auto[-fprefilter]': {'refused': 5849,
                                                                             'yes': 2212,
                                                                             'yes-collapsed': 27},
                                               'stderr': {'refused-default': 783,
                                                          'refused-vm': 815,
                                                          'stderr-default': 220,
                                                          'stderr-vm': 10}}},
                ('lowsize', 'utf8'): {'manifest': {'emit-ir-auto': {'no-callout': b'a(?C)b',
                                                                    'no-dfa-overflow': b'x(?!a)(?!b)(?!c)(?!d)(?!e)(?'
                                                                                       b'!f)(?!g)(?!h)(?!i)(?!j)(?!k)'
                                                                                       b'(?!l)(?!m)(?!n)(?!o)(?!p)(?!'
                                                                                       b'q)',
                                                                    'no-linked-call': b'(?R)a',
                                                                    'no-nullable-collapsed': b'(?:ab){0,16000}',
                                                                    'no-variable': b'${v}x',
                                                                    'yes-collapsed': b'(a){2,4}'},
                                                   'emit-ir-auto[-fno-prefilter-collapse]': {'no-callout': b'a(?C)b',
                                                                                             'no-dfa-overflow': b'a{0,'
                                                                                                                b'6553'
                                                                                                                b'5}b',
                                                                                             'no-linked-call': b'(?R)a',
                                                                                             'no-variable': b'${v}x'},
                                                   'emit-ir-auto[-fno-prefilter]': {'no-callout': b'a(?C)b',
                                                                                    'no-dfa-overflow': b'a{0,65535}b',
                                                                                    'no-linked-call': b'(?R)a',
                                                                                    'no-nullable-collapsed': b'(?:ab){0'
                                                                                                             b',16000}',
                                                                                    'no-variable': b'${v}x'},
                                                   'emit-ir-auto[-fprefilter]': {'yes-collapsed': b'(a){2,4}'},
                                                   'stderr': {'stderr-vm': b'(?:a+)+b'}},
                                      'reach': {'c-default': 7158, 'c-vm': 7003, 'emit-ir-vm': 7016},
                                      'tags': {'emit-ir-auto': {'no-backreference': 551,
                                                                'no-callout': 39,
                                                                'no-dfa-overflow': 1,
                                                                'no-linked-call': 18,
                                                                'no-nullable-collapsed': 1,
                                                                'no-nullable-exact': 143,
                                                                'no-size-cap': 407,
                                                                'no-variable': 38,
                                                                'refused': 5793,
                                                                'yes': 1073,
                                                                'yes-collapsed': 24},
                                               'emit-ir-auto[-fno-prefilter-collapse]': {'no-backreference': 551,
                                                                                         'no-callout': 39,
                                                                                         'no-dfa-overflow': 4,
                                                                                         'no-linked-call': 18,
                                                                                         'no-nullable-exact': 143,
                                                                                         'no-size-cap': 430,
                                                                                         'no-variable': 38,
                                                                                         'refused': 5792,
                                                                                         'yes': 1073},
                                               'emit-ir-auto[-fno-prefilter]': {'no-backreference': 551,
                                                                                'no-callout': 39,
                                                                                'no-dfa-overflow': 2,
                                                                                'no-fno-prefilter': 1528,
                                                                                'no-linked-call': 18,
                                                                                'no-nullable-collapsed': 1,
                                                                                'no-nullable-exact': 143,
                                                                                'no-variable': 38,
                                                                                'refused': 5768},
                                               'emit-ir-auto[-fprefilter]': {'refused': 6236,
                                                                             'yes': 1820,
                                                                             'yes-collapsed': 32},
                                               'stderr': {'refused-default': 930,
                                                          'refused-vm': 1085,
                                                          'stderr-default': 810,
                                                          'stderr-vm': 34}}},
                ('lowthr', 'byte'): {'manifest': {'emit-ir-auto': {'no-callout': b'a(?C)b',
                                                                   'no-dfa-overflow': b'x(?!a)(?!b)(?!c)(?!d)(?!e)(?'
                                                                                      b'!f)(?!g)(?!h)(?!i)(?!j)(?!k)'
                                                                                      b'(?!l)(?!m)(?!n)(?!o)(?!p)(?!q)',
                                                                   'no-nullable-collapsed': b'(?:ab){0,16000}',
                                                                   'no-variable': b'${v}x',
                                                                   'yes-collapsed': b'a{0,65535}b'},
                                                  'emit-ir-auto[-fno-prefilter-collapse]': {'no-callout': b'a(?C)b',
                                                                                            'no-dfa-overflow': b'a{0,'
                                                                                                               b'6553'
                                                                                                               b'5}b',
                                                                                            'no-variable': b'${v}x'},
                                                  'emit-ir-auto[-fno-prefilter]': {'no-callout': b'a(?C)b',
                                                                                   'no-dfa-overflow': b'a{0,65535}b',
                                                                                   'no-nullable-collapsed': b'(?:ab){0'
                                                                                                            b',16000}',
                                                                                   'no-variable': b'${v}x'},
                                                  'stderr': {'stderr-default': b'((a)|ab){4000}c'}},
                                     'reach': {'c-default': 7418, 'c-vm': 7418, 'emit-ir-vm': 7442, 'facts': 7436},
                                     'tags': {'emit-ir-auto': {'no-backreference': 681,
                                                               'no-callout': 57,
                                                               'no-dfa-overflow': 1,
                                                               'no-linked-call': 141,
                                                               'no-nullable-collapsed': 1,
                                                               'no-nullable-exact': 156,
                                                               'no-variable': 45,
                                                               'refused': 5447,
                                                               'yes': 1554,
                                                               'yes-collapsed': 5},
                                              'emit-ir-auto[-fno-prefilter-collapse]': {'no-backreference': 681,
                                                                                        'no-callout': 57,
                                                                                        'no-dfa-overflow': 7,
                                                                                        'no-linked-call': 141,
                                                                                        'no-nullable-exact': 156,
                                                                                        'no-variable': 45,
                                                                                        'refused': 5447,
                                                                                        'yes': 1554},
                                              'emit-ir-auto[-fno-prefilter]': {'no-backreference': 681,
                                                                               'no-callout': 57,
                                                                               'no-dfa-overflow': 5,
                                                                               'no-fno-prefilter': 1577,
                                                                               'no-linked-call': 141,
                                                                               'no-nullable-collapsed': 1,
                                                                               'no-nullable-exact': 156,
                                                                               'no-variable': 45,
                                                                               'refused': 5425},
                                              'emit-ir-auto[-fprefilter]': {'refused': 5591, 'yes': 2497},
                                              'stderr': {'refused-default': 669,
                                                         'refused-vm': 669,
                                                         'stderr-default': 8}}},
                ('lowthr', 'utf8'): {'manifest': {'emit-ir-auto': {'no-callout': b'a(?C)b',
                                                                   'no-dfa-overflow': b'x(?!a)(?!b)(?!c)(?!d)(?!e)(?'
                                                                                      b'!f)(?!g)(?!h)(?!i)(?!j)(?!k)'
                                                                                      b'(?!l)(?!m)(?!n)(?!o)(?!p)(?!q)',
                                                                   'no-nullable-collapsed': b'(?:ab){0,16000}',
                                                                   'no-variable': b'${v}x',
                                                                   'yes-collapsed': b'a{0,65535}b'},
                                                  'emit-ir-auto[-fno-prefilter-collapse]': {'no-callout': b'a(?C)b',
                                                                                            'no-dfa-overflow': b'a{0,'
                                                                                                               b'6553'
                                                                                                               b'5}b',
                                                                                            'no-variable': b'${v}x'},
                                                  'emit-ir-auto[-fno-prefilter]': {'no-callout': b'a(?C)b',
                                                                                   'no-dfa-overflow': b'a{0,65535}b',
                                                                                   'no-nullable-collapsed': b'(?:ab){0'
                                                                                                            b',16000}',
                                                                                   'no-variable': b'${v}x'},
                                                  'stderr': {'stderr-vm': b'((?:(?:(?:[^a]{1,2}|[^a]??|.{0,2}?)+){0,'
                                                                          b'6}(){2,3}){1,2}){2,3}'}},
                                     'reach': {'c-default': 7523, 'c-vm': 7474, 'emit-ir-vm': 7498},
                                     'tags': {'emit-ir-auto': {'no-backreference': 687,
                                                               'no-callout': 57,
                                                               'no-dfa-overflow': 1,
                                                               'no-linked-call': 141,
                                                               'no-nullable-collapsed': 1,
                                                               'no-nullable-exact': 156,
                                                               'no-variable': 45,
                                                               'refused': 5419,
                                                               'yes': 1575,
                                                               'yes-collapsed': 6},
                                              'emit-ir-auto[-fno-prefilter-collapse]': {'no-backreference': 687,
                                                                                        'no-callout': 57,
                                                                                        'no-dfa-overflow': 8,
                                                                                        'no-linked-call': 141,
                                                                                        'no-nullable-exact': 156,
                                                                                        'no-variable': 45,
                                                                                        'refused': 5419,
                                                                                        'yes': 1575},
                                              'emit-ir-auto[-fno-prefilter]': {'no-backreference': 687,
                                                                               'no-callout': 57,
                                                                               'no-dfa-overflow': 5,
                                                                               'no-fno-prefilter': 1599,
                                                                               'no-linked-call': 141,
                                                                               'no-nullable-collapsed': 1,
                                                                               'no-nullable-exact': 156,
                                                                               'no-variable': 45,
                                                                               'refused': 5397},
                                              'emit-ir-auto[-fprefilter]': {'refused': 5527, 'yes': 2561},
                                              'stderr': {'refused-default': 562,
                                                         'refused-vm': 611,
                                                         'stderr-default': 158,
                                                         'stderr-vm': 1}}},
                ('plain', 'byte'): {'manifest': {'emit-ir-auto': {'no-callout': b'a(?C)b',
                                                                  'no-dfa-overflow': b'x(?!a)(?!b)(?!c)(?!d)(?!e)(?!f)('
                                                                                     b'?!g)(?!h)(?!i)(?!j)(?!k)(?!l)(?!'
                                                                                     b'm)(?!n)(?!o)(?!p)(?!q)',
                                                                  'no-nullable-collapsed': b'(?:ab){0,16000}',
                                                                  'no-variable': b'${v}x',
                                                                  'yes-collapsed': b'a{0,65535}b'},
                                                 'emit-ir-auto[-fno-prefilter-collapse]': {'no-callout': b'a(?C)b',
                                                                                           'no-dfa-overflow': b'a{0,'
                                                                                                              b'6553'
                                                                                                              b'5}b',
                                                                                           'no-variable': b'${v}x'},
                                                 'emit-ir-auto[-fno-prefilter]': {'no-callout': b'a(?C)b',
                                                                                  'no-dfa-overflow': b'a{0,65535}b',
                                                                                  'no-nullable-collapsed': b'(?:ab){0'
                                                                                                           b',16000}',
                                                                                  'no-variable': b'${v}x'},
                                                 'stderr': {'stderr-default': b'((a)|ab){4000}c'}},
                                    'reach': {'c-default': 7418, 'c-vm': 7418, 'emit-ir-vm': 7442, 'facts': 7436},
                                    'tags': {'emit-ir-auto': {'no-backreference': 681,
                                                              'no-callout': 57,
                                                              'no-dfa-overflow': 1,
                                                              'no-linked-call': 141,
                                                              'no-nullable-collapsed': 1,
                                                              'no-nullable-exact': 156,
                                                              'no-variable': 45,
                                                              'refused': 5447,
                                                              'yes': 1554,
                                                              'yes-collapsed': 5},
                                             'emit-ir-auto[-fno-prefilter-collapse]': {'no-backreference': 681,
                                                                                       'no-callout': 57,
                                                                                       'no-dfa-overflow': 7,
                                                                                       'no-linked-call': 141,
                                                                                       'no-nullable-exact': 156,
                                                                                       'no-variable': 45,
                                                                                       'refused': 5447,
                                                                                       'yes': 1554},
                                             'emit-ir-auto[-fno-prefilter]': {'no-backreference': 681,
                                                                              'no-callout': 57,
                                                                              'no-dfa-overflow': 5,
                                                                              'no-fno-prefilter': 1577,
                                                                              'no-linked-call': 141,
                                                                              'no-nullable-collapsed': 1,
                                                                              'no-nullable-exact': 156,
                                                                              'no-variable': 45,
                                                                              'refused': 5425},
                                             'emit-ir-auto[-fprefilter]': {'refused': 5591, 'yes': 2497},
                                             'stderr': {'refused-default': 669,
                                                        'refused-vm': 669,
                                                        'stderr-default': 8}}},
                ('plain', 'utf8'): {'manifest': {'emit-ir-auto': {'no-callout': b'a(?C)b',
                                                                  'no-dfa-overflow': b'x(?!a)(?!b)(?!c)(?!d)(?!e)(?!f)('
                                                                                     b'?!g)(?!h)(?!i)(?!j)(?!k)(?!l)(?!'
                                                                                     b'm)(?!n)(?!o)(?!p)(?!q)',
                                                                  'no-nullable-collapsed': b'(?:ab){0,16000}',
                                                                  'no-variable': b'${v}x',
                                                                  'yes-collapsed': b'a{0,65535}b'},
                                                 'emit-ir-auto[-fno-prefilter-collapse]': {'no-callout': b'a(?C)b',
                                                                                           'no-dfa-overflow': b'a{0,'
                                                                                                              b'6553'
                                                                                                              b'5}b',
                                                                                           'no-variable': b'${v}x'},
                                                 'emit-ir-auto[-fno-prefilter]': {'no-callout': b'a(?C)b',
                                                                                  'no-dfa-overflow': b'a{0,65535}b',
                                                                                  'no-nullable-collapsed': b'(?:ab){0'
                                                                                                           b',16000}',
                                                                                  'no-variable': b'${v}x'},
                                                 'stderr': {'stderr-vm': b'((?:(?:(?:[^a]{1,2}|[^a]??|.{0,2}?)+){0,6}()'
                                                                         b'{2,3}){1,2}){2,3}'}},
                                    'reach': {'c-default': 7523, 'c-vm': 7474, 'emit-ir-vm': 7498},
                                    'tags': {'emit-ir-auto': {'no-backreference': 687,
                                                              'no-callout': 57,
                                                              'no-dfa-overflow': 1,
                                                              'no-linked-call': 141,
                                                              'no-nullable-collapsed': 1,
                                                              'no-nullable-exact': 156,
                                                              'no-variable': 45,
                                                              'refused': 5419,
                                                              'yes': 1575,
                                                              'yes-collapsed': 6},
                                             'emit-ir-auto[-fno-prefilter-collapse]': {'no-backreference': 687,
                                                                                       'no-callout': 57,
                                                                                       'no-dfa-overflow': 8,
                                                                                       'no-linked-call': 141,
                                                                                       'no-nullable-exact': 156,
                                                                                       'no-variable': 45,
                                                                                       'refused': 5419,
                                                                                       'yes': 1575},
                                             'emit-ir-auto[-fno-prefilter]': {'no-backreference': 687,
                                                                              'no-callout': 57,
                                                                              'no-dfa-overflow': 5,
                                                                              'no-fno-prefilter': 1599,
                                                                              'no-linked-call': 141,
                                                                              'no-nullable-collapsed': 1,
                                                                              'no-nullable-exact': 156,
                                                                              'no-variable': 45,
                                                                              'refused': 5397},
                                             'emit-ir-auto[-fprefilter]': {'refused': 5527, 'yes': 2561},
                                             'stderr': {'refused-default': 562,
                                                        'refused-vm': 611,
                                                        'stderr-default': 158,
                                                        'stderr-vm': 1}}}}

# ---------------------------------------------------------------------------
# THE DATA MODE ([KNOW-SRC] K0, docs/design/measure_sets.md rev 3 §9.3):
# `--data KIND OLD NEW`, the data-mover census. The two sides differ ONLY by
# a data argument; the population is this tool's own (the corpus and/or
# --patterns-file), and each mover is ATTRIBUTED.
#
#   analysis  OLD/NEW are bundle files (`DIR/NAME.rxt`, or `REV:PATH`, read
#             with `git show` into scratch). Both sides are ONE working
#             binary, built with -DPCREC_KS_TRACE (--bin), compiling under
#             `-I DIR --analysis NAME` for each version. Attribution is the
#             LOOKUP TRACE (src/core/findings.h): the readers that asked,
#             with the stamp as its CROSS-CHECK — the final attempt's traced
#             (query, bundle) items must equal the `<PREFIX>_FINDINGS`
#             stamp's, per artifact and side. The shipped `default` is
#             found by identity, never by -I, so a change to it goes through
#             the ordinary two-build sweep (--ref/--tree-rev), not this mode.
#   limits    OLD/NEW are `NAME=VALUE` for one limits.def row. The sides are
#             two builds of --ref (default HEAD) with `-DNAME=VALUE`, this
#             tool's existing -D variant path. Attribution is the limit and
#             the artifact's token change (a `*_WHY`/ENGINE_SEL stamp or a
#             refusal). The per-compile `--max-...` flag shortcut is not
#             built: every limit has the -D route and no measurement asks
#             for the faster one (D77).
#   measures  joins at [MEASURE-SET] M1, its first use (§9.8).
#
# Streams: 1 and 2 (`.c` at the default engine and at --engine=vm) at each
# --bases base, their stderr compared verbatim with the KSTRACE records
# removed (stream 8's comparison), and stream 4 (composition) with the
# data argument on the file operand. The stamp lines are removed before the
# byte compare (§2.4's normalization): a data change that moved ONLY the
# stamp is not a mover.
#
# Output: one movers TSV (`--movers FILE`, default OUT/movers_KIND.tsv):
#   kind stream base pattern old_hash new_hash old_tokens new_tokens
#   old_refused new_refused attribution
# `--expect-movers FILE` holds a hand-made list (stream, base, pattern
# [, attribution]) the census must reproduce exactly. Exit 1 on: an
# unattributed analysis mover (S963), a stamp/trace disagreement, an empty
# population (K35), or a hand-list mismatch.

DATA_KINDS = ("analysis", "limits")
DATA_STAMP_RE = re.compile(rb'^(#define [A-Za-z0-9_]+_FINDINGS |    \.findings = ).*\n', re.M)
DATA_STAMP_VAL = re.compile(rb'^#define [A-Za-z0-9_]+_FINDINGS "(.*)"$', re.M)
DATA_TOKEN_RE = re.compile(rb'^#define [A-Za-z0-9]+_([A-Z0-9_]*_WHY|ENGINE_SEL) (.*)$', re.M)
DATA_TSV_HEADER = ("kind\tstream\tbase\tpattern\told_hash\tnew_hash\told_tokens\t"
                   "new_tokens\told_refused\tnew_refused\tattribution")


def data_trace(err):
    """(stderr without KSTRACE records, every attempt's records, the FINAL
    attempt's records); a record is (query, reader, bundle)."""
    keep, attempts = [], [[]]
    for ln in err.split(b"\n"):
        if ln.startswith(b"KSRCTRACE\t"):
            continue   # [WINDOW-E1] the analysis object's record: an OFFER, not a
                       # read, and it carries the data's digest (never compared)
        if ln.startswith(b"KSTRACE\t"):
            f = ln.decode("utf-8", "replace").split("\t")
            if len(f) >= 5 and f[3] == "resolve":
                attempts.append([])
            elif len(f) >= 5:
                attempts[-1].append((f[2], f[3], f[4]))
        else:
            keep.append(ln)
    every = [r for a in attempts for r in a]
    return b"\n".join(keep), every, attempts[-1]


def data_stamp_items(out):
    """The `<PREFIX>_FINDINGS` stamp's (query, bundle) items, bundle `none`
    where nothing answered; None for an artifact with no stamp line."""
    m = DATA_STAMP_VAL.search(out or b"")
    if not m:
        return None
    items = set()
    for it in m.group(1).decode().split(";"):
        if not it:
            continue
        q, _, v = it.partition("=")
        items.add((q, v.split(":")[0]))
    return items


def data_tokens(ok, out):
    if not ok:
        return "-"
    return ",".join(f"{k.decode()}={v.decode().strip()}"
                    for k, v in sorted(DATA_TOKEN_RE.findall(out))) or "-"


def data_compile(pcrec_bin, pattern, base_args, data_args, engine, timeout):
    """One stream-1/2 compile, both outputs kept: (ok, normalized bytes,
    raw bytes, clean stderr, every-attempt trace, final-attempt trace)."""
    ok, out, err = compile_stream_c(pcrec_bin, pattern, timeout, engine=engine,
                                    extra=list(base_args) + list(data_args),
                                    want_err=True)
    clean, every, final = data_trace(err or b"")
    norm = DATA_STAMP_RE.sub(b"", out) if ok else None
    return ok, norm, out, clean, every, final


def data_side_args(args, kind, spec, side, out_dir, tree):
    """The data argument for one side: (pcrec_bin, extra argv)."""
    if kind == "analysis":
        path = spec
        if not os.path.exists(spec) and ":" in spec:
            rev, _, rel = spec.partition(":")
            d = os.path.join(out_dir, f"data_{side}")
            os.makedirs(d, exist_ok=True)
            path = os.path.join(d, os.path.basename(rel))
            r = subprocess.run(["git", "-C", tree, "show", f"{rev}:{rel}"],
                               capture_output=True)
            if r.returncode != 0:
                raise SystemExit(f"[emit_sweep] --data analysis: git show {spec} failed")
            with open(path, "wb") as fh:
                fh.write(r.stdout)
        if not path.endswith(".rxt") or not os.path.isfile(path):
            raise SystemExit(f"[emit_sweep] --data analysis: {spec} is not a DIR/NAME.rxt file")
        name = os.path.basename(path)[:-4]
        if name == "default":
            raise SystemExit("[emit_sweep] --data analysis: the shipped `default` is "
                             "found by identity, never by -I: census a change to it "
                             "with --ref/--tree-rev (two store builds)")
        pcrec_bin = os.path.abspath(args.bin) if args.bin else os.path.join(tree, "build", "pcrec")
        return pcrec_bin, ["-I", os.path.dirname(os.path.abspath(path)), "--analysis", name]
    name, _, value = spec.partition("=")
    if not re.fullmatch(r"PCREC_[A-Z0-9_]+", name) or not value:
        raise SystemExit(f"[emit_sweep] --data limits: {spec} is not NAME=VALUE")
    cflags = f"{args.build_cflags or DEFAULT_BUILD_CFLAGS} -D{name}={value}"
    pcrec_bin, _ = build_from_rev(tree, args.ref or "HEAD", out_dir, resolve_cc(tree),
                                  f"data_{side}", cflags=cflags)
    return pcrec_bin, []


def read_expect_movers(path):
    """A hand-made movers list: `stream<TAB>base<TAB>pattern[<TAB>attribution]`
    per line, the pattern in --list-source escapes; `#`/blank skipped."""
    rows = {}
    with open(path, encoding="utf-8", errors="surrogateescape") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if not line.strip() or line.startswith("#"):
                continue
            f = line.split("\t")
            rows[(f[0], f[1], f[2])] = f[3] if len(f) > 3 else None
    return rows


def run_data_census(args):
    kind, old_spec, new_spec = args.data
    if kind not in DATA_KINDS:
        raise SystemExit(f"[emit_sweep] --data: kind {kind!r} not in {DATA_KINDS} "
                         "(`measures` joins at [MEASURE-SET] M1)")
    tree = os.path.abspath(args.tree)
    out_dir = os.path.abspath(args.out) if args.out else os.path.join(tree, "build-emitsweep")
    os.makedirs(out_dir, exist_ok=True)
    if kind == "limits" and old_spec.partition("=")[0] != new_spec.partition("=")[0]:
        raise SystemExit("[emit_sweep] --data limits: OLD and NEW must name ONE limit")
    bin_a, data_a = data_side_args(args, kind, old_spec, "old", out_dir, tree)
    bin_b, data_b = data_side_args(args, kind, new_spec, "new", out_dir, tree)
    bases = [b for b in args.bases.split(",") if b]
    log(f"[emit_sweep] --data {kind}: old={old_spec} ({bin_a} {data_a}) "
        f"new={new_spec} ({bin_b} {data_b}) bases={bases}")
    if kind == "analysis":
        _, _, err = compile_stream_c(bin_a, "abc", args.timeout, extra=data_a, want_err=True)
        if b"KSTRACE\t" not in (err or b""):
            raise SystemExit(f"[emit_sweep] --data analysis: {bin_a} writes no KSTRACE "
                             "record; build it with -DPCREC_KS_TRACE and pass --bin")

    patterns = [] if args.no_corpus else enumerate_corpus(bin_a, tree, args.timeout)
    patterns = with_known_features(patterns, (bin_a, bin_b), args.timeout)
    for pf in args.patterns_file:
        patterns += read_patterns_file(pf)
    pats = distinct_patterns(patterns, args.every)
    if args.limit:
        pats = pats[:args.limit]
    cells = [(st, b, p) for p in pats for b in bases for st in ("c-default", "c-vm")]
    if not cells:
        raise SystemExit("[emit_sweep] --data: empty population (K35)")
    engine_of = {"c-default": None, "c-vm": "vm"}

    def one(cell):
        st, b, p = cell
        try:
            a = cell_compile(data_compile, "data-" + st, b, "old", p,
                             bin_a, p, ARM_BASES[b], data_a, engine_of[st], args.timeout)
            z = cell_compile(data_compile, "data-" + st, b, "new", p,
                             bin_b, p, ARM_BASES[b], data_b, engine_of[st], args.timeout)
        except CellFailed:
            return cell, None, None
        return cell, a, z

    movers, problems, compiled = [], [], 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as ex:
        for (st, b, p), a, z in ex.map(one, cells):
            if a is None:
                continue    # K187: a failed cell, collected, never compared
            compiled += 1
            pe = encode_escape(p if isinstance(p, bytes) else
                               p.encode("utf-8", "surrogateescape"))
            if kind == "analysis":
                for side, r in (("old", a), ("new", z)):
                    stamp = data_stamp_items(r[2]) if r[0] else None
                    traced = {(q, bun) for q, _, bun in r[5]}
                    if stamp is not None and stamp != traced:
                        problems.append(f"STAMP/TRACE {st} {b} {pe} ({side}): stamp "
                                        f"{sorted(stamp)} != final attempt's trace {sorted(traced)}")
            moved = a[0] != z[0] or a[1] != z[1] or a[3] != z[3]
            if not moved:
                continue
            if kind == "analysis":
                att = ",".join(sorted({f"{q}@{rd}" for q, rd, _ in a[4] + z[4]}))
            else:
                att = f"limit:{old_spec.partition('=')[0]}"
                if data_tokens(a[0], a[2]) != data_tokens(z[0], z[2]) or a[0] != z[0]:
                    att += "+tokens"
            if kind == "analysis" and not att:
                problems.append(f"UNATTRIBUTED {st} {b} {pe}: the artifact moved and "
                                "no reader is traced (an empty attribution, S963)")
            movers.append((kind, st, b, pe,
                           sha(a[1])[:16] if a[0] else "-", sha(z[1])[:16] if z[0] else "-",
                           data_tokens(a[0], a[2]), data_tokens(z[0], z[2]),
                           "0" if a[0] else "1", "0" if z[0] else "1", att or "-"))

    # stream 4: composition, the data argument on the file operand
    comp = [] if args.no_corpus else find_files(tree, (".rxt", ".rxtin"))
    if args.limit:
        comp = comp[:args.limit]
    for i, f in enumerate(comp):
        try:
            ra, fa, _ = cell_compile(run_composition, "data-composition", "-", "old", f,
                                     bin_a, f, os.path.join(out_dir, "data_comp"), f"a{i}",
                                     args.comp_timeout or 90, extra=data_a)
            rb, fb, _ = cell_compile(run_composition, "data-composition", "-", "new", f,
                                     bin_b, f, os.path.join(out_dir, "data_comp"), f"b{i}",
                                     args.comp_timeout or 90, extra=data_b)
        except CellFailed:
            continue
        na = {k: DATA_STAMP_RE.sub(b"", v) for k, v in fa.items()}
        nb = {k: DATA_STAMP_RE.sub(b"", v) for k, v in fb.items()}
        compiled += 1
        if ra != rb or na != nb:
            movers.append((kind, "composition", "-", os.path.relpath(f, tree), "-", "-",
                           "-", "-", "0" if ra == 0 else "1", "0" if rb == 0 else "1",
                           "composition"))

    mpath = args.movers or os.path.join(out_dir, f"movers_{kind}.tsv")
    with open(mpath, "w") as fh:
        fh.write(DATA_TSV_HEADER + "\n")
        for m in sorted(movers):
            fh.write("\t".join(m) + "\n")
    print(f"[data {kind}] {compiled} artifacts compiled per side, {len(movers)} movers "
          f"-> {mpath}")
    for m in sorted(movers):
        print(f"  MOVER {m[1]} {m[2]} {m[3]}  tokens {m[6]} -> {m[7]}  "
              f"refused {m[8]}->{m[9]}  attribution {m[10]}")
    if args.expect_movers:
        want = read_expect_movers(args.expect_movers)
        got = {(m[1], m[2], m[3]): m[10] for m in movers}
        for k in sorted(set(want) - set(got)):
            problems.append(f"EXPECTED MOVER MISSING: {' '.join(k)}")
        for k in sorted(set(got) - set(want)):
            problems.append(f"UNEXPECTED MOVER: {' '.join(k)} ({got[k]})")
        for k in sorted(set(want) & set(got)):
            if want[k] is not None and want[k] != got[k]:
                problems.append(f"ATTRIBUTION {' '.join(k)}: census {got[k]}, "
                                f"hand list {want[k]}")
        print(f"[data {kind}] hand list {args.expect_movers}: {len(want)} rows")
    for pr in problems:
        print(f"  FAIL {pr}")
    print(f"[data {kind}] {'OK' if not problems else 'FAIL'} ({len(problems)} problem(s))")
    return 0 if not problems else 1


STREAMS_ALL = ("c-default", "c-vm", "emit-ir", "composition", "dumps", "facts",
               "emit-ir-auto", "stderr")


# ---------------------------------------------------------------------------
# The record-first identity gate's ARM SET ([VMREC] step (a), D182): the
# validated population of two-compiler byte-identity arms, DECLARED here so
# a job script lists it (`--list-ident-arms`) instead of carrying it. One
# arm = one emit_sweep run; `--ident-arm NAME` marks the run as that arm.
IDENT_STREAMS = "c-default,c-vm,emit-ir,composition"
IDENT_NOCOMP = "c-default,c-vm,emit-ir"
IDENT_MEMFN = ("vrun-w32", "vrun-w16", "vrun-kb", "vrun-trim", "vrun-pad",
               "precheck-assign-byte", "fd-d1", "fd-pres-g1",
               "fd-pres-pick", "lone-byte", "pres-set-lead", "pair-price", "text-first",
               "window-search", "window-skip",
               "run-verify-wide", "pres-ctx", "byte-table", "walk-vector", "walk-rotated", "walk-loop")  # R-38 Part D: a gate whose REF predates it skips it
# EXEMPT from the DELIVER witness: the arm removes the composition artifacts
# the witness needs (no composition stream, so no cross-group SET pair). Its
# byte identity is checked on IDENT_NOCOMP; the composition stream rides the
# other arms. The sweep REPORTS the exemption, it never skips silently.
IDENT_EXEMPT = {
    "nocaptures": "--no-captures leaves no composition stream, so no cross-group SET pair",
    "axis-fno-splice-calls": "-fno-splice-calls leaves no composition stream, so no cross-group SET pair",
}
# Stream override per flag arm: -fprefilter requires the VM engine (c-default
# refuses 4463/6263; the reach floor is the plain arm's) and has no
# composition artifacts either.
IDENT_AXIS_STREAMS = {"-fprefilter": "c-vm,emit-ir"}
# -fstartpos-guard is not an optimization axis flag that changes a body (every
# pattern refuses it: a vacuous arm), so it is not an arm.
IDENT_AXIS_DROPPED = ("-fstartpos-guard",)
# [FLAG-DEMOTE] (docs/design/flag_demote_map.md 6.2) THE AXIS-ARM PIN: public
# `-f` arms plus demoted-axis LEVER arms (`--axis-arm NAME`, below). A demoted
# spelling leaves the shipped binary's accepted set, so without this pin the
# gate's population would shrink silently by one arm per demotion. 50 through
# [FLAG-DEMOTE] C5; 49 from C6 (the dropped alias `-fno-req-set-lead` leaves).
IDENT_ARMS_PIN = 49


def ident_lever_axes(tree_bin):
    """The demoted axes: every `--list-axes` row whose cli_flag cell names a
    `--harness=no-NAME` lever (an internal key's, registry.md §6)."""
    out = subprocess.run([tree_bin, "--list-axes"], capture_output=True, text=True).stdout
    names = set()
    for line in out.splitlines():
        cells = line.split("\t")
        if line.startswith("#") or len(cells) < 11:
            continue
        names |= set(re.findall(r"--harness=no-([a-z0-9-]+)", cells[10]))
    return sorted(names)


_LISTINGS = {}


def lever_spelling(side_bin, axis, strict=True):
    """[FLAG-DEMOTE] (map R4) how ONE side spells the denial of demoted AXIS,
    read from that side's own `--list-axes`: (exe, flag) = its pcrec-harness
    with `--harness=no-AXIS` where the listing names the lever, its pcrec with
    `-fno-AXIS` where it names the old flag (a ref older than the demotion).
    Neither is a hard error, never a skipped arm (`strict`); non-strict, it
    is None (a lever that is no demoted axis, e.g. `--harness=no-compound`)."""
    if side_bin not in _LISTINGS:
        _LISTINGS[side_bin] = subprocess.run([side_bin, "--list-axes"], capture_output=True,
                                             text=True).stdout
    listing = _LISTINGS[side_bin]
    lever, old = f"--harness=no-{axis}", f"-fno-{axis}"
    if re.search(r"(?:^|[\s|])" + re.escape(lever) + r"(?:$|[\s|])", listing, re.M):
        exe = os.path.join(os.path.dirname(side_bin), "pcrec-harness")
        if not os.path.exists(exe):
            log(f"[emit_sweep] lever {lever}: {exe} missing")
            sys.exit(2)
        return exe, lever
    if re.search(r"(?:^|[\s|])" + re.escape(old) + r"(?:$|[\s|])", listing, re.M):
        return side_bin, old
    if not strict:
        return None
    log(f"[emit_sweep] lever {lever}: {side_bin}'s --list-axes names neither {lever} nor {old}")
    sys.exit(2)


def lever_argv(side_bin, args):
    """(exe, args) for one side's compile whose `args` may name demoted
    levers `--harness=no-AXIS` (an `--arms` table cell): each resolved by
    lever_spelling on THIS side; any other `--harness=` lever runs on the
    side's pcrec-harness as spelled; args naming none pass through."""
    exe, out = side_bin, []
    harness = os.path.join(os.path.dirname(side_bin), "pcrec-harness")
    for a in args:
        m = re.fullmatch(r"--harness=no-([a-z0-9-]+)", a) if isinstance(a, str) else None
        r = lever_spelling(side_bin, m.group(1), strict=False) if m else None
        if r:
            if r[0] != side_bin:
                exe = r[0]
            out.append(r[1])
        else:
            if isinstance(a, str) and a.startswith("--harness="):
                exe = harness
            out.append(a)
    return exe, out


def axis_arm_wrapper(side_bin, axis, out_dir, label):
    """[FLAG-DEMOTE] one SIDE of a demoted axis's arm, resolved from THAT side's
    own `--list-axes` (map R4): where it names the lever `--harness=no-AXIS`,
    the side runs its pcrec-harness with the lever; where it names `-fno-AXIS`
    (a ref older than the demotion), its pcrec with that flag. A wrapper script
    prepends the spelling, so every stream runs the side identically. Neither
    spelling on the side's listing is a hard error, never a skipped arm."""
    exe, flag = lever_spelling(side_bin, axis)
    w = os.path.join(out_dir, f"axisarm_{label}_{axis}")
    with open(w, "w") as f:
        f.write(f"#!/bin/sh\nexec {shlex.quote(exe)} {shlex.quote(flag)} \"$@\"\n")
    os.chmod(w, 0o755)
    log(f"[emit_sweep] --axis-arm {axis}: {label} side runs {exe} {flag}")
    return w


def ident_axes(tree_bin):
    """The axis flags the compiler ACCEPTS (--list-axes text also names flags
    it refuses; those would be vacuous arms)."""
    def run(*a):
        return subprocess.run([tree_bin, *a], capture_output=True, text=True)
    flags = sorted(set(re.findall(r"(?:^|\s)(-f[a-z0-9-]+)", run("--list-axes").stdout)))
    out = []
    for f in flags:
        if f.startswith("-fstack-protector") or f in IDENT_AXIS_DROPPED:
            continue
        r = run("-p", "rx", f, "--emit-main", "-o", os.devnull, "--pattern", "a")
        if f"unknown option '{f}'" not in r.stderr:
            out.append(f)
    return out


def ident_arms(tree_bin, ref_rev):
    """(name, emit_sweep args) rows of the identity gate's arm set."""
    q = shlex.quote
    rows = [
        ("base", f"--streams {IDENT_STREAMS},dumps,facts"),
        ("start", "--arms start"),
        ("trace", f"--streams {IDENT_STREAMS} --extra=--trace --no-differ-floor"),
        ("nocaptures", f"--streams {IDENT_NOCOMP} --extra=--no-captures --no-differ-floor"),
        ("utf8", f"--streams {IDENT_STREAMS} --extra={q('-e utf8')} --no-differ-floor"),
    ]
    for m in IDENT_MEMFN:
        rows.append((f"memfn-{m}", f"--streams {IDENT_STREAMS} --extra=--memfn=no-{m} --no-differ-floor"))
    pub = ident_axes(tree_bin)
    for f in pub:
        st = IDENT_AXIS_STREAMS.get(f, IDENT_NOCOMP if f"axis{f}" in IDENT_EXEMPT else IDENT_STREAMS)
        rows.append((f"axis{f}", f"--streams {st} --extra={f} --no-differ-floor"))
    levers = ident_lever_axes(tree_bin)
    for a in levers:
        rows.append((f"axis--harness=no-{a}", f"--streams {IDENT_STREAMS} --axis-arm {a} --no-differ-floor"))
    if len(pub) + len(levers) != IDENT_ARMS_PIN:
        sys.exit(f"emit_sweep: ident arm pin: {len(pub)} public -f arms + {len(levers)} lever arms "
                 f"!= IDENT_ARMS_PIN {IDENT_ARMS_PIN} (an axis arm appeared or vanished)")
    rows.append(("witness", f"--ref {ref_rev} --tree-rev HEAD --build-cflags={q('-O2 -g -DPCREC_SIMD_WITNESS')} "
                            "--streams c-default,c-vm --every 4"))
    return [(n, a if n == "witness" else f"{a} --ident-arm {n}") for n, a in rows]


BOX_LOCK_CAP = 50   # BOILERPLATE's sweep cap: a loop above this many compiles takes the box lock


def take_box_lock(args):
    """[runkit] THE BOX LOCK (scripts/boxlock). A corpus sweep is thousands of
    compiles: the heavy run the box's one-at-a-time rule is about, broken most
    often by sweeps that did not feel heavy (apply_here.md proposal 6). A run
    over the corpus argv streams, a --variant or a --data census re-execs
    itself under the lock (waiting, naming the holder) unless it already runs
    inside the holder's tree (a mech row, a battery, a chainrun heavy stage)
    or PCREC_BOXLOCK=0; --no-corpus and --limit <= BOX_LOCK_CAP runs, and the
    composition/dumps-only runs the self-test makes, take nothing."""
    streams = [s for s in args.streams.split(",") if s]
    corpus = not args.no_corpus and not (0 < args.limit <= BOX_LOCK_CAP)
    heavy = corpus and (args.data or args.variant
                        or any(s not in ("composition", "dumps") for s in streams))
    boxlock = os.path.join(os.path.dirname(os.path.abspath(__file__)), "boxlock")
    if not heavy or not os.path.exists(boxlock):
        return
    if subprocess.run(["bash", boxlock, "held"]).returncode == 0:
        return
    os.execvp("bash", ["bash", boxlock, "run", "--label", "emit_sweep", "--",
                       sys.executable, os.path.abspath(__file__)] + sys.argv[1:])


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                  formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ref")
    ap.add_argument("--ref-bin")
    ap.add_argument("--bin")
    ap.add_argument("--tree-rev")
    ap.add_argument("--tree", default=DEFAULT_TREE)
    ap.add_argument("--out")
    ap.add_argument("--jobs", type=int, default=min(8, os.cpu_count() or 4))
    ap.add_argument("--comp-timeout", type=int, default=0,
                     help="per-invocation timeout for the composition arm "
                          "specifically (default: max(3x --timeout, 90) -- "
                          "a composition file can declare many targets in "
                          "one --source call and needs more budget than a "
                          "single-pattern argv compile)")
    ap.add_argument("--comp-jobs", type=int, default=0,
                     help="concurrency for the composition arm specifically "
                          "(default: min(--jobs, 6) -- less contention per "
                          "item than the argv streams, since each item is "
                          "itself heavier)")
    ap.add_argument("--no-self-check", action="store_true")
    ap.add_argument("--no-real-run", action="store_true")
    ap.add_argument("--only-emit-ir-reach", action="store_true")
    ap.add_argument("--keep", action="store_true")
    ap.add_argument("--census-facts-keys", metavar="KIND:KEY[,...]",
                    help="with --census-ref-re: the facts stream's census. A facts "
                         "mover is explained iff the REF listing has an RX_VM_PROGRAM_BYTES line and the pattern's REF --engine=vm .c is "
                         "a census hit AND every moved listing line is one of these "
                         "kind:KEY heads (e.g. byte:RX_VM_PROGRAM_BYTES,"
                         "utf8:RX_VM_PROGRAM_BYTES)")
    ap.add_argument("--facts-declared-moves", metavar="FACT:COLUMN:FROM>TO[,...]",
                    help="the facts stream's DECLARED delta, judged both ways per "
                         "pattern: the listing's only movers are these cells (e.g. "
                         "kset_walk:used:yes>no), every REF row holding FROM has "
                         "moved to TO, nothing else moved; the stream is then "
                         "required at movers=0 and reports the declared count. "
                         "FACT:row:>new declares a NEW fact (one row per encoding "
                         "REF lists, none in REF); FACT:row:gone> a GONE fact (one "
                         "REF row per encoding, none in NEW); NAME:section:>new a "
                         "NEW `#section NAME` block, judged both ways")
    ap.add_argument("--facts-encodings", metavar="LIST", default="byte,utf8",
                    help="the facts stream's --emit-facts encoding list (default "
                         "byte,utf8); `byte` holds a utf8-only change to the byte half")
    ap.add_argument("--dumps-declared-rows", metavar="FLAG:KEY[,...]",
                    help="the dumps stream's DECLARED delta, judged both ways: on "
                         "each named surface (e.g. --list-limits) the row whose "
                         "first field is KEY must differ and every other line must "
                         "be byte-identical; KEY@F names the one row of a key "
                         "listed on several whose second field is F")
    ap.add_argument("--dumps-declared-gone", metavar="FLAG:KEY[,...]",
                    help="the dumps stream's DECLARED removals, judged both ways: on "
                         "each named surface (e.g. --list-axes) the row whose first "
                         "field is KEY is in REF's dump and not in the working one, "
                         "and every other line is byte-identical in order; KEY@N "
                         "names the one row of a key listed on several whose second "
                         "field (an ORDER) is N, and that key's later REF rows are "
                         "renumbered down by one before the compare")
    ap.add_argument("--dumps-declared-new", metavar="FLAG:KEY[,...]",
                    help="the dumps stream's DECLARED additions, --dumps-declared-gone "
                         "mirrored: the row whose first field is KEY is in the "
                         "working dump once and not in REF's, every other line "
                         "byte-identical in order")
    ap.add_argument("--decline-normalize", action="store_true",
                    help="[CHECKERS] U3: a pattern whose working side is a declined "
                         "lookaround DFA and which differs only in the stamp line set "
                         "(DECLINE_NORM) is a DECLINE, listed apart, not a mover")
    ap.add_argument("--twin-normalize", action="store_true",
                    help="[CHECKERS] U3 3d-C: a C pattern whose sides differ only by the "
                         "one twin rule (TWIN_NORM) is a TWIN, counted apart, not a mover")
    ap.add_argument("--movers-out", metavar="FILE",
                    help="write every mover and asymmetric key of the base run's "
                         "streams (stream, class, key) to FILE: the report prints "
                         "five per stream")
    ap.add_argument("--census-ref-re", metavar="FILE",
                    help="[MEMFN] R4h: file of regexes (one per line); streams 1-4 hold "
                         "movers == REF artifacts matching any of them, 0 off-diagonal")
    ap.add_argument("--timeout", type=int, default=30)
    ap.add_argument("--limit", type=int, default=0,
                     help="truncate the argv corpus to the first N rows "
                          "(smoke-testing the instrument only -- floors are "
                          "NOT applied under --limit; not for a real delivery run)")
    ap.add_argument("--streams", default=",".join(STREAMS_ALL))
    ap.add_argument("--extra", action="append", default=[])
    ap.add_argument("--extra-base", default="")
    ap.add_argument("--no-differ-floor", action="store_true")
    ap.add_argument("--arms", choices=("start",))
    ap.add_argument("--arms-ref-predates", metavar="FLAG", action="append", default=[])
    ap.add_argument("--axis-arm", metavar="AXIS",
                    help="[FLAG-DEMOTE] a demoted axis's arm: each side runs the "
                         "spelling its own --list-axes names (lever on pcrec-harness, "
                         "or -fno-AXIS on a ref older than the demotion)")
    ap.add_argument("--patterns-file", action="append", default=[])
    ap.add_argument("--no-corpus", action="store_true")
    ap.add_argument("--every", type=int, default=1)
    ap.add_argument("--trace", action="store_true")
    ap.add_argument("--trace-bin")
    ap.add_argument("--trace-ref-bin")
    ap.add_argument("--trace-declared")
    ap.add_argument("--trace-ordered", action="store_true")
    ap.add_argument("--build-cflags")
    ap.add_argument("--variant", action="append", default=[],
                    help="[DEC-FALLBACK] B0: NAME (a VARIANTS entry), `all`, or NAME=CFLAGS")
    ap.add_argument("--bases", default="byte,utf8")
    ap.add_argument("--no-variant-floor", action="store_true")
    ap.add_argument("--emit-pins")
    ap.add_argument("--trace-order", action="append", default=[])
    ap.add_argument("--data", nargs=3, metavar=("KIND", "OLD", "NEW"))
    ap.add_argument("--movers")
    ap.add_argument("--list-ident-arms", metavar="REFREV",
                    help="print the identity gate's declared arm set (NAME<TAB>args, IDENT_*) "
                         "for the binary --bin (default TREE/build/pcrec), the witness arm "
                         "against REFREV; runs nothing else")
    ap.add_argument("--ident-arm", metavar="NAME",
                    help="this run IS identity-gate arm NAME; an IDENT_EXEMPT arm reports its "
                         "DELIVER-witness exemption (and must not run the composition stream)")
    ap.add_argument("--expect-movers")
    args = ap.parse_args()
    global DECLINE_NORMALIZE
    DECLINE_NORMALIZE = args.decline_normalize
    global TWIN_NORMALIZE
    TWIN_NORMALIZE = args.twin_normalize
    global FACTS_ENCODINGS
    FACTS_ENCODINGS = args.facts_encodings
    if args.list_ident_arms:
        tb = os.path.abspath(args.bin) if args.bin else os.path.join(os.path.abspath(args.tree), "build", "pcrec")
        for n, a in ident_arms(tb, args.list_ident_arms):
            print(f"{n}\t{a}")
        sys.exit(0)
    if args.trace:
        # Resolve the late `import trace_diff` NOW: an import failure after the
        # sweep's tables had printed once left movers=0 tables standing as the
        # run's apparent verdict (exit code of the traceback aside).
        import trace_diff  # noqa: F401
    take_box_lock(args)

    if args.data:
        sys.exit(run_data_census(args))
    if not args.ref and not args.ref_bin:
        ap.error("one of --ref / --ref-bin is required")
    if args.bin and args.tree_rev:
        ap.error("--bin and --tree-rev are mutually exclusive")
    streams = [s for s in args.streams.split(",") if s]
    bad = [s for s in streams if s not in STREAMS_ALL]
    if bad:
        ap.error(f"--streams: unknown {bad} (known: {','.join(STREAMS_ALL)})")
    if args.arms and (args.extra or args.extra_base):
        ap.error("--arms and --extra/--extra-base are exclusive (an arm's base is the table's)")
    # r245 F20: a `--harness=` lever in --extra/--extra-base goes to the plain
    # `pcrec` of both sides (which refuses it), never through the axis-arm
    # wrapper that routes it to pcrec-harness: say so before the first compile.
    if not args.axis_arm and any(a.startswith("--harness=")
                                 for e in list(args.extra) + ([args.extra_base] if args.extra_base else [])
                                 for a in shlex.split(e)):
        ap.error("--extra/--extra-base carries a --harness= lever without --axis-arm AXIS: "
                 "the shipped pcrec refuses it (a demoted axis's lever is routed to "
                 "pcrec-harness only under --axis-arm)")
    if args.no_corpus and not args.patterns_file:
        ap.error("--no-corpus needs at least one --patterns-file")
    if args.trace and not (args.tree_rev or args.trace_bin):
        ap.error("--trace needs --tree-rev (both sides built traced) or --trace-bin")
    variants = []
    for v in args.variant:
        if v == "all":
            variants += [(k, c) for k, c in VARIANTS.items() if k not in dict(variants)]
        elif "=" in v:
            variants.append(tuple(v.split("=", 1)))
        elif v in VARIANTS:
            variants.append((v, VARIANTS[v]))
        else:
            ap.error(f"--variant {v}: not in VARIANTS ({','.join(VARIANTS)}) and not NAME=CFLAGS")
    if variants:
        if not (args.ref and args.tree_rev):
            ap.error("--variant builds BOTH sides with its -D set: it needs --ref and --tree-rev")
        if args.build_cflags or args.extra_base or args.arms or args.only_emit_ir_reach:
            ap.error("--variant: --build-cflags/--extra-base/--arms/--only-emit-ir-reach do not compose with it")
        if args.trace and args.trace_bin:
            ap.error("--variant --trace builds each variant's trace pair itself (no --trace-bin)")
    bases = [b for b in args.bases.split(",") if b]
    if any(b not in ARM_BASES for b in bases) or not bases:
        ap.error(f"--bases: each of {','.join(ARM_BASES)}")
    trace_order = {}
    for o in args.trace_order:
        slot, _, mode = o.partition("=")
        if not slot or mode not in ("ordered", "set"):
            ap.error(f"--trace-order wants SLOT=ordered|set, got {o!r}")
        trace_order[slot] = mode
    base_args = shlex.split(args.extra_base)
    flag_args = [a for e in args.extra for a in shlex.split(e)]
    run_extra = base_args + flag_args   # what streams 1-4 run at, BOTH sides
    reach_floors, streams, dropped = reach_of(run_extra, streams)
    if dropped:
        log(f"[emit_sweep] {','.join(dropped)} not run at {' '.join(run_extra)}: it cannot run there (REACH_DROPS)")
    if not streams:
        ap.error(f"--streams: nothing left to run at {' '.join(run_extra)}")
    full_population = not (args.no_corpus or args.limit or args.every > 1)

    tree = os.path.abspath(args.tree)
    out_dir = os.path.abspath(args.out) if args.out else os.path.join(tree, "build-emitsweep")
    os.makedirs(out_dir, exist_ok=True)
    cc = resolve_cc(tree)
    if not args.comp_timeout:
        args.comp_timeout = max(3 * args.timeout, 90)
    if not args.comp_jobs:
        args.comp_jobs = min(args.jobs, 6)
    log(f"[emit_sweep] tree={tree} out={out_dir} cc={cc} jobs={args.jobs} "
        f"comp_timeout={args.comp_timeout} comp_jobs={args.comp_jobs} "
        f"streams={','.join(streams)} extra={run_extra} arms={args.arms} trace={args.trace}")

    overall_ok = True
    t0 = time.time()

    # -- resolve reference binary --
    if args.ref_bin:
        ref_bin = os.path.abspath(args.ref_bin)
        ref_label = f"ref-bin:{ref_bin}"
    else:
        ref_bin, _ = build_from_rev(tree, args.ref, out_dir, cc, "ref", cflags=args.build_cflags)
        ref_label = f"ref:{args.ref}"

    # -- resolve working (tree) binary + corpus source dir --
    if args.tree_rev:
        tree_bin, tree_src = build_from_rev(tree, args.tree_rev, out_dir, cc, "tree",
                                            cflags=args.build_cflags)
        corpus_dir = tree_src
        tree_label = f"tree-rev:{args.tree_rev}"
    else:
        tree_bin = os.path.abspath(args.bin) if args.bin else os.path.join(tree, "build", "pcrec")
        if not os.path.exists(tree_bin):
            log(f"[emit_sweep] {tree_bin} missing; building in place is refused "
                f"(scope mandate) -- pass --bin or build it yourself first")
            sys.exit(2)
        corpus_dir = tree
        tree_label = f"bin:{tree_bin}"

    if args.axis_arm:
        global AXIS_ARM
        AXIS_ARM = args.axis_arm
        ref_bin = axis_arm_wrapper(ref_bin, args.axis_arm, out_dir, "ref")
        tree_bin = axis_arm_wrapper(tree_bin, args.axis_arm, out_dir, "tree")
        ref_label += f" [{os.path.basename(ref_bin)}]"
        tree_label += f" [{os.path.basename(tree_bin)}]"
    log(f"[emit_sweep] reference={ref_label} working={tree_label} corpus_dir={corpus_dir}")

    patterns = [] if args.no_corpus else enumerate_corpus(tree_bin, corpus_dir, args.timeout)
    if args.limit:
        patterns = patterns[:args.limit]
        log(f"[emit_sweep] --limit {args.limit}: truncated corpus to {len(patterns)} rows")
    corpus_rows = len(patterns)
    patterns = with_known_features(patterns, (ref_bin, tree_bin), args.timeout)
    for pf in args.patterns_file:
        patterns += read_patterns_file(pf)
    comp_files = [] if args.no_corpus else find_files(corpus_dir, (".rxt", ".rxtin"))
    if args.limit:
        comp_files = comp_files[:args.limit]
    log(f"[emit_sweep] corpus: {corpus_rows} pattern rows (+{len(patterns) - corpus_rows} "
        f"from patterns files), {len(comp_files)} composition files")

    def run_full_sweep(bin_a, bin_b, label, run_extra=run_extra, streams=streams):
        res = {}
        argv_streams = [
            ("c-default", "stream 1 (.c default engine)",
             lambda b, p, t: compile_stream_c(b, p, t, engine=None, extra=run_extra)),
            ("c-vm", "stream 2 (.c --engine=vm)",
             lambda b, p, t: compile_stream_c(b, p, t, engine="vm", extra=run_extra)),
            ("emit-ir-vm", "stream 3 (--emit-ir --engine=vm)",
             lambda b, p, t: compile_stream_ir(b, p, t, extra=run_extra)),
            ("facts", "stream 6 (--emit-facts=byte,utf8)",
             lambda b, p, t: compile_stream_facts(b, p, t))]
        # [DEC-FALLBACK] B0 items 2-3: the tally streams (their tags carry the
        # token and refusal floors). emit-ir-auto runs at the base and per arm.
        tally = {}
        if "emit-ir-auto" in streams:
            for arm in IR_AUTO_ARMS:
                nm = ir_auto_stream(arm)
                argv_streams.append((nm, f"stream emit-ir-auto (--emit-ir, default engine) {arm or '<base>'}",
                                     lambda b, p, t, arm=arm: compile_stream_ir_auto(
                                         b, p, t, extra=list(run_extra) + shlex.split(arm))))
                tally[nm] = ir_auto_tags
        if "stderr" in streams:
            argv_streams.append(("stderr", "stream stderr (full stderr + rc of streams 1-2)",
                                 lambda b, p, t: compile_stream_stderr(b, p, t, extra=run_extra)))
            tally["stderr"] = stderr_tags
        # ONE pool across every stream (was: a pool per stream, waited out
        # before the next began, so each stream's slowest compile -- the
        # composition stream's most of all -- left the box at a fraction of
        # its threads). Results are tagged by stream and merged in stream
        # order, so the output is byte-identical to the per-stream form.
        mirror = same_binary(bin_a, bin_b)
        # [MEMFN] R4h (lane advtri): the facts stream's census. RX_VM_PROGRAM_BYTES
        # reports the VM program's emitted length (the quantity the entry-shape size
        # term compares) and is listed only for an artifact that carries a VM program,
        # so it moves exactly where the REF listing has that line AND the layout
        # census hits the --engine=vm artifact of that listing's encoding, and NO other fact may move.
        facts_census = {}
        if args.census_facts_keys:
            facts_census["facts"] = dict(
                census_fn=lambda b, p, t, enc: compile_stream_c(
                    b, p, t, engine="vm",
                    extra=list(run_extra) + (["-e", "utf8"] if enc == "utf8" else [])),
                declared_keys={"\t".join(k.split(":", 1)) for k in
                               args.census_facts_keys.split(",")})
        fmoves = facts_declarations(label, args.facts_declared_moves)
        if fmoves:
            facts_census.setdefault("facts", {})["declared_moves"] = fmoves
        tasks = []
        comp_files_run = []
        comp_out = None
        if "composition" in streams:
            log(f"[emit_sweep] === {label}: stream 4 (composition) ===")
            comp_out = os.path.join(out_dir, "comp_" + label.replace(" ", "_"))
            if os.path.exists(comp_out):
                shutil.rmtree(comp_out)
            nonlocal_flag[0] = False
        # [BSWEEP r1 fix, 2026-09-19] A composition FILE can declare many
        # targets in one `--source` invocation (measured:
        # bench_altwide_0_2.rxtin alone is 11 targets / 22 artifacts) --
        # proportionally more compiling per item than one argv pattern, and
        # under this stream's own full concurrency (--jobs parallel
        # composition items, each spawning a multi-target pcrec) that
        # legitimately needs more wall-clock budget than the single-pattern
        # streams do. MEASURED: at the argv streams' own --timeout (30s)
        # and --jobs (12), that one file alone timed out under the
        # resulting contention every time, silently reading as "2 fewer
        # producing files, 24 fewer artifacts" -- not a corpus fact, a
        # self-inflicted contention artifact of this tool's own
        # concurrency (see docs/dev/lanes/bsweep_report.md S1.4 for the
        # full diagnosis). `--comp-timeout` (default max(3x --timeout, 90))
        # and `--comp-jobs` (default min(--jobs, 6), less concurrent
        # pressure per item) fix it -- confirmed by measurement, not by
        # raising the numbers until it stopped happening once.
            comp_files_run = list(enumerate(comp_files))
            for item in comp_files_run:
                tasks.append((True, lambda item=item: composition_task(
                    item, bin_a, bin_b, comp_out, args.comp_timeout, run_extra)))
        spans = {}
        for name, title, fn in argv_streams:
            if (name if name != "emit-ir-vm" else "emit-ir") not in streams and name not in tally:
                continue
            log(f"[emit_sweep] === {label}: {title} ===")
            spans[name] = (len(tasks), len(patterns))
            for item in patterns:
                tasks.append((False, lambda item=item, fn=fn, name=name: argv_stream_task(
                    fn, item, bin_a, bin_b, mirror, args.timeout,
                    tally_fn=tally.get(name), stream=name, **facts_census.get(name, {}))))
        done = run_pooled(tasks, args.jobs, args.comp_jobs)
        # merge in the old per-stream order: argv streams, composition, dumps
        for name, (lo, n) in spans.items():
            res[name] = merge_argv_stream(name, done[lo:lo + n], mirror)
        producing = artifacts = 0
        fixtures_hit = {}
        if "composition" in streams:
            res["composition"], producing, artifacts, fixtures_hit = merge_composition(
                [f for _, f in comp_files_run], done[:len(comp_files_run)])
        if "dumps" in streams:
            log(f"[emit_sweep] === {label}: stream 5 (registry dumps) ===")
            # the declared deltas are the REAL comparison's: the self-check
            # compares one revision with itself, so nothing may move there
            rows, gone, new = dumps_declarations(label, args.dumps_declared_rows,
                                                 args.dumps_declared_gone,
                                                 args.dumps_declared_new)
            res["dumps"] = sweep_dumps(bin_a, bin_b, args.timeout, rows, gone, new)
        return res, producing, artifacts, fixtures_hit, nonlocal_flag[0]

    if variants:
        sys.exit(run_variants(args, variants, bases, patterns, full_population, flag_args,
                              tree, out_dir, cc, run_full_sweep, trace_order, t0,
                              ref_bin, tree_bin))

    # -- self-check: two independent builds of the SAME ref revision --
    if not args.no_self_check:
        log("[emit_sweep] === SELF-CHECK: building a second independent copy "
            f"of {ref_label} ===")
        if args.ref_bin:
            selfcheck_bin = ref_bin
        else:
            selfcheck_bin, _ = build_from_rev(tree, args.ref, out_dir, cc, "ref2",
                                              cflags=args.build_cflags)
        res, producing, artifacts, fixtures_hit, deliver_hit = \
            run_full_sweep(ref_bin, selfcheck_bin, "selfcheck")
        print("\n===== SELF-CHECK (ref vs. independent rebuild of the same rev) =====")
        sc_ok = True
        for s in res.values():
            ok, text = report_stream(s, floor=None, identity_required=True, self_check=True)
            print(text)
            sc_ok = sc_ok and ok
        print("self-check reach: " + " ".join(f"{k}={v.both_ok}" for k, v in res.items())
              + f" composition producing={producing} artifacts={artifacts}")
        if not sc_ok:
            print("SELF-CHECK FAILED -- the instrument itself disagrees with a rebuild "
                  "of identical source. Not trusting the real comparison. Aborting.")
            sys.exit(1)
        print("SELF-CHECK PASSED: all-identical, no asymmetry, at full reach.")
        overall_ok = overall_ok and sc_ok

    if args.no_real_run:
        print(f"\n(--no-real-run: skipping the real {ref_label} vs {tree_label} comparison)")
        sys.exit(0 if overall_ok else 1)

    # -- the real comparison --
    if args.census_ref_re:
        global CENSUS_RES
        with open(args.census_ref_re) as fh:
            CENSUS_RES = [re.compile(l.rstrip("\n"), re.M) for l in fh
                          if l.strip() and not l.startswith("#")]
        log(f"[emit_sweep] census: {len(CENSUS_RES)} REF-side regexes from {args.census_ref_re}")
    log(f"[emit_sweep] === REAL RUN: {ref_label} vs {tree_label} ===")
    res, producing, artifacts, fixtures_hit, deliver_hit = \
        run_full_sweep(ref_bin, tree_bin, "real")

    print(f"\n===== REAL RUN: {ref_label}  vs  {tree_label} =====")
    if run_extra:
        print(f"(streams 1-4 at --extra {' '.join(run_extra)!r} on BOTH sides)")
    if same_binary(ref_bin, tree_bin):
        print("(ONE BINARY on both sides: identity is trivial; this run is a MEASUREMENT "
              "of reach and DIFFER counts, not a comparison)")
    if not full_population:
        print("(PARTIAL POPULATION (--no-corpus/--limit/--every): reach, population and "
              "DIFFER floors are NOT applied; identity, manifests in the population, "
              "asserted zeros and the null arm are)")
    identity_required_default = not args.only_emit_ir_reach
    floor = (lambda k: PINS[k] if full_population else None)
    stream_checks = {
        "c-default": (None, identity_required_default),
        "c-vm": (None, identity_required_default),
        "emit-ir-vm": (None, False),
        "composition": (None, identity_required_default),
        # The dumps stream is ALWAYS identity-required, --only-emit-ir-reach
        # included: that flag exists for a change whose `--emit-ir` LISTING is
        # expected to move, which says nothing about a registry surface.
        "dumps": (PINS["dump_surfaces_floor"], True),
        "facts": (floor("reach_facts_floor"), True),
    }
    run_ok = True
    # the tally streams' floors: the plain variant's cell at this run's base,
    # when the run's options ARE a base (no --extra flag on top)
    inv = {tuple(v): k for k, v in ARM_BASES.items()}
    base_name = inv.get(tuple(run_extra))
    cell = VARIANT_PINS.get(("plain", base_name)) if base_name else None
    if args.movers_out:
        # [REQ-EMPTYCAT] span_arms E1's identity gate: EVERY mover and
        # asymmetric key per stream (the report prints only five), for a
        # comparison against a census's mover list
        with open(args.movers_out, "w") as fh:
            fh.write("#stream\tclass\tkey\n")
            for name, s in res.items():
                for key, _ in s.movers:
                    fh.write(f"{name}\tmover\t{key}\n")
                for key in s.declines:
                    fh.write(f"{name}\tdecline\t{key}\n")
                for row in s.asymmetric:
                    fh.write(f"{name}\tasymmetric\t{row[0]}\n")
    for name, s in res.items():
        fl, ident = stream_checks.get(name) or stream_check(name, identity_required_default)
        if cell and name in cell["reach"] and name not in stream_checks:
            fl = cell["reach"][name] if full_population else None
        if name in ARGV_REACH_STREAMS and full_population:
            if reach_floors and name in reach_floors:
                fl = reach_floors[name]
            else:
                fl = PINS["argv_population_floor"] // 2
                print(f"REACH FLOOR: NONE DECLARED for stream {name} at "
                      f"{' '.join(run_extra)!r} (REACH_FLOORS); held to half the corpus, {fl}. "
                      f"Measured here: {s.both_ok}")
        ok, text = report_stream(s, floor=fl, identity_required=ident)
        print(text)
        run_ok = run_ok and ok
        if s.tags is not None:
            ok, text = report_tally(s, cell, full_population)
            print(text)
            run_ok = run_ok and ok

    # -- population/composition floors --
    if full_population:
        if len(patterns) < PINS["argv_population_floor"]:
            run_ok = False
            print(f"ARGV POPULATION FLOOR VIOLATION: {len(patterns)} < "
                  f"{PINS['argv_population_floor']}")
        if "composition" in streams:
            if len(comp_files) < PINS["composition_files_floor"]:
                run_ok = False
                print(f"COMPOSITION FILES FLOOR VIOLATION: {len(comp_files)} < "
                      f"{PINS['composition_files_floor']}")
            fl_producing = composition_floor("composition_producing_floor", run_extra)
            fl_artifacts = composition_floor("composition_artifacts_floor", run_extra)
            if fl_producing is None or fl_artifacts is None:
                print(f"COMPOSITION FLOORS: NOT APPLIED (no COMPOSITION_EXTRA_PINS entry for "
                      f"--extra {' '.join(run_extra)!r}; the plain floors were measured on the "
                      f"plain arm). Measured here: producing={producing} artifacts={artifacts}")
            else:
                if producing < fl_producing:
                    run_ok = False
                    print(f"COMPOSITION PRODUCING FLOOR VIOLATION: {producing} < {fl_producing}")
                if artifacts < fl_artifacts:
                    run_ok = False
                    print(f"COMPOSITION ARTIFACTS FLOOR VIOLATION: {artifacts} < {fl_artifacts}")

            # -- the DELIVER witness --
            missing_fixtures = [n for n, hit in fixtures_hit.items() if not hit]
            if missing_fixtures:
                run_ok = False
                print(f"DELIVER WITNESS FAILURE: fixture(s) did not produce: {missing_fixtures}")
            if not deliver_hit:
                run_ok = False
                print("DELIVER WITNESS FAILURE: no composition artifact anywhere in the sweep "
                      "carries the cross-group SET-pair shape (see DELIVER_RE's header comment) "
                      "-- the composition arm may not be reaching vm_splice's DELIVER block.")
            else:
                print("DELIVER witness: OK (at least one composition artifact carries the "
                      "cross-group SET-pair shape; both named fixtures produced).")

    if args.ident_arm in IDENT_EXEMPT:
        if "composition" in streams:
            run_ok = False
            print(f"DELIVER WITNESS EXEMPTION INVALID: arm {args.ident_arm} is declared exempt "
                  f"but runs the composition stream")
        print(f"DELIVER witness: EXEMPT for arm {args.ident_arm} ({IDENT_EXEMPT[args.ident_arm]}); "
              f"byte identity is checked on {','.join(streams)}")

    # -- the arms: one (--extra) or the table (--arms start) --
    arms = []
    if args.arms == "start":
        arms = [(b, ARM_BASES[b], f) for b, f in arm_table()]
        for flag in args.arms_ref_predates:
            gone = [a for a in arms if a[2] == flag]
            arms = [a for a in arms if a[2] != flag]
            print(f"arms: REF predates {flag}: {len(gone)} table arms skipped "
                  f"({', '.join(a[0] for a in gone) or 'NONE'})")
            if not gone:
                run_ok = False
                print(f"arms: --arms-ref-predates {flag} names no table arm (a stale declaration)")
    elif args.arms_ref_predates:
        sys.exit("[emit_sweep] --arms-ref-predates needs --arms start")
    elif flag_args:
        inv = {v: k for k, v in ARM_BASES.items()}
        arms = [(inv.get(tuple(base_args), " ".join(base_args)), tuple(base_args),
                 " ".join(flag_args))]
    if arms:
        pats = distinct_patterns(patterns, args.every)
        log(f"[emit_sweep] === arms: {len(arms)} arms x 2 streams over {len(pats)} "
            f"distinct patterns ===")
        ares, mirror = sweep_arms(arms, pats, ref_bin, tree_bin, args.timeout, args.jobs, tree)
        ok_a, text_a, rows = report_arms(ares, pats, full_population, mirror,
                                         waive_unpinned=args.no_differ_floor)
        print(text_a)
        if args.no_differ_floor:
            print("  (--no-differ-floor: an unpinned arm was WAIVED, not checked)")
        with open(os.path.join(out_dir, "arms.tsv"), "w") as fh:
            fh.write(ARMS_TSV_HEADER)
            for r in rows:
                fh.write("\t".join(map(str, r)) + "\n")
        print(f"  per-arm table: {os.path.join(out_dir, 'arms.tsv')}")
        run_ok = run_ok and ok_a

    # -- the trace family --
    if args.trace:
        import trace_diff
        if args.trace_bin:
            tbin_b = os.path.abspath(args.trace_bin)
        else:
            tbin_b, _ = build_from_rev(tree, args.tree_rev, out_dir, cc, "tree-trace",
                                       cflags=TRACE_CFLAGS)
        if args.trace_ref_bin:
            tbin_a = os.path.abspath(args.trace_ref_bin)
        elif args.ref:
            tbin_a, _ = build_from_rev(tree, args.ref, out_dir, cc, "ref-trace",
                                       cflags=TRACE_CFLAGS)
        else:
            sys.exit("[emit_sweep] --trace with --ref-bin needs --trace-ref-bin")
        hashes = {s: (res[s].hash_a, res[s].hash_b) for s in ARM_STREAMS if s in res}
        tpats = [row for i, row in enumerate(patterns) if i % args.every == 0] \
            if args.every > 1 else patterns
        if args.every > 1:
            hashes = {}   # sampled indices no longer line up with the streams'
        log(f"[emit_sweep] === trace: {len(tpats)} patterns x 2 streams ===")
        paths, byte_moves, tmirror = sweep_trace(tpats, tbin_a, tbin_b, args.timeout,
                                                 args.jobs, out_dir, hashes, extra=run_extra)
        print("-- family: trace (streams 1-2, trace builds) --")
        if hashes:
            for s, (ma, mb) in byte_moves.items():
                print(f"  trace build vs default build, {s}: stdout differs on "
                      f"{ma} (ref) / {mb} (working) patterns (must be 0)")
                if ma or mb:
                    run_ok = False
        else:
            print("  trace build vs default build: NOT CHECKED (streams 1-2 not run, or --every)")
        declared = trace_diff.read_declared(args.trace_declared) if args.trace_declared else set()
        ta, tb = trace_diff.load(paths[0]), trace_diff.load(paths[1])
        extra_pin = TRACE_EXTRA_PINS.get(tuple(run_extra)) if full_population else None
        floor = (extra_pin["floor"] if extra_pin else
                 TRACE_RECORDS_FLOOR if full_population else 1)
        ok_t, text_t = trace_diff.compare(ta, tb, declared=declared, min_records=floor,
                                          unordered=not args.trace_ordered, order=trace_order)
        print(f"  GATE ({'ordered' if args.trace_ordered else 'SET'} compare):")
        print(text_t)
        ok_d, text_d = trace_diff.compare(ta, tb, declared=declared, min_records=floor,
                                          unordered=args.trace_ordered)
        print(f"  DIAGNOSTIC, not gating ({'SET' if args.trace_ordered else 'ordered'} "
              f"compare): {'clean' if ok_d else 'DIFFERS'}")
        if not ok_d:
            print(text_d)
        if full_population:
            seen = {rec[trace_diff.FIELDS.index("site")] for recs in tb.values()
                    for rec in recs if len(rec) > trace_diff.FIELDS.index("site")}
            missing = [k for k in TRACE_SITES if k not in seen]
            print(f"  declared site keys reached (working): {len(TRACE_SITES) - len(missing)}"
                  f"/{len(TRACE_SITES)}" + (f"; NOT REACHED: {', '.join(missing)}" if missing else ""))
            if extra_pin:
                pinned = set(extra_pin["unreached"])
                if set(missing) != pinned:
                    run_ok = False
                    print(f"  UNREACHED SET differs from TRACE_EXTRA_PINS for {' '.join(run_extra)!r}: "
                          f"newly unreached {sorted(set(missing) - pinned)}, "
                          f"newly reached {sorted(pinned - set(missing))}")
                else:
                    print(f"  unreached set equals the pin for {' '.join(run_extra)!r}")
            elif missing:
                run_ok = False
        print(f"  trace streams: {paths[0]} {paths[1]}")
        run_ok = run_ok and ok_t

    print(f"\npopulation: argv={len(patterns)} composition_files={len(comp_files)} "
          f"composition_producing={producing} composition_artifacts={artifacts}")
    print(f"elapsed: {time.time() - t0:.1f}s")

    overall_ok = overall_ok and run_ok

    if not args.keep:
        for d in ("comp_selfcheck", "comp_real"):
            p = os.path.join(out_dir, d)
            if os.path.exists(p):
                shutil.rmtree(p, ignore_errors=True)

    sys.exit(0 if overall_ok else 1)


def completion_trailer():
    """[BOXQUEUE] ONE completion line on every ending (a pass, a red, an
    argparse refusal, a traceback): `emit_sweep: DONE rc=N`, the `TOOL: DONE
    rc=N` convention scripts/verdict and scripts/watchrun read. Without it a
    finished sweep read INCOMPLETE (lane p2dland read arms.tsv by hand,
    2026-10-20). A run re-exec'd under scripts/boxlock never reaches this
    line in the parent; the exec'd child prints its own."""
    def failed_trailer():
        # K187: every ending names the failed cells; an unexpected one makes the
        # ending RED whatever the comparison said
        lines, red = failed_cells_trailer()
        for ln in lines:
            print(ln, flush=True)
        return red

    try:
        main()
    except SystemExit as e:
        c = e.code
        rc = 0 if c is None else c if isinstance(c, int) else 1
        sys.stderr.flush()
        if failed_trailer() and rc == 0:
            rc = 1
        print(f"emit_sweep: DONE rc={rc}", flush=True)
        if rc != c and isinstance(c, (int, type(None))):
            sys.exit(rc)
        raise
    except BaseException:
        sys.stderr.flush()
        failed_trailer()
        print("emit_sweep: DONE rc=1 (uncaught exception, traceback follows)", flush=True)
        raise
    rc = 1 if failed_trailer() else 0
    print(f"emit_sweep: DONE rc={rc}", flush=True)
    if rc:
        sys.exit(rc)


if __name__ == "__main__":
    completion_trailer()

#!/usr/bin/env python3
"""tests/memfn/simd_floor_check.py -- C18, THE FLOOR RULE and the
scaffolding lint, plus C9 ([MEMFN] R4e' batch 1, request R-13;
docs/design/memfn/integration.md §R4.9.2.3's floor rule and §R4.9.8's C18
and C9-x86 rows, as amended by D155; re-aimed for the target seam, units
U2+U3, docs/design/memfn/target_seam.md §6-§8, lane u3floor). Driven by
run_simd_floor.sh (`make test-memfn-simdfloor`).

THE TARGET SEAM. An artifact is planned for ONE target: `-fmemfn-simd=T`
renders T's admitted levels with no CPU `#if`, inside T's REGION (the kit's
`mf_target_c_of(T)` text) under T's family GUARD (`mf_family_c_of`), and
stamps `<P>_TARGETS "FAMILY:T"`. The `#if` arms, and with them the old
off-target leg (a) (the ON text preprocessed off-target IS the OFF text),
are gone: a no-vector consumer compiles the default target (match_api.md
§10.7¶4), and another family's compiler is refused by the guard
(run_targets.sh's guard cells).

THE POPULATION, counted by pcrec's own compile: every corpus pattern (plus
named witnesses, one per batch-1 route bin) at the default engine and at
--engine=vm, compiled at -fno-memfn-simd (OFF) and at -fmemfn-simd=T (ON)
for every target T whose family has a level (read from the dumper, so a new
target joins). Admission is recomputed HERE from the table's facts (a level
of T's family whose needs T's features supply), never read from the kit's
gate. Every ON artifact carries scaffolding; a MOVER is a cell whose ON text,
the scaffolding and the moved stamps aside, differs from OFF. Its SIMD FUNCs
are the selectors whose one call names a level helper `<fn>__<stamp>`, the
stamp one of the dumper's (the regexes are BUILT from the table's stamps and
every helper name is READ with its stamp, never built from a width; NEON V
N2, neon_v.md §8.4). Per target, movers, SIMD FUNCs and the selectors calling
each admitted level are printed with a literal floor (K35). On every cell:

  scaffolding lint, PLACEMENT: the TARGETS stamp reads "FAMILY:T"; the
      family guard occurs once, ahead of every `#include` and every function
      body; where T DECLARES a region (its open text is not empty) the open
      and close occur once each, in that order, and every function body and
      initializer of the file lies between them. A target with no region
      (armv8-a) is legal exactly where its needs are empty: the dumper's
      appended `needs` column, never "open is empty" (neon_v.md §3.8).
  scaffolding lint, EXCLUSIVITY: with those three texts cut out (exactly the
      kit's declared spellings, from the dumper), the lines ON inserts over
      OFF hold no preprocessor line but `#include <H>` for an ADMITTED
      level's header and, at a walk site, the walk's ONE redefinition pair
      (C18 as amended at R-64 U3, main's ruling (P); walk_vector.md rev 4.1
      §0.5): `#undef NAME` / `#define NAME(p1, p2, p3) p3 = STEMwv(p1, p2,
      p3);`, two consecutive inserted lines of the ON text, after the end of
      the selector `STEMwv` (WALK_REDEF's comment has the rule in full); no
      helper of an unadmitted level appears.
  (c) SOURCE-LEVEL, ONE REPLACED CALL PER SIMD FUNC: the raw diff OFF -> ON
      deletes no line but the moved stamps (`<P>_TARGETS`, `<P>_MEMFN_FORMS`,
      `<P>_SIMD_GUARDED_BYTES`) and, per SIMD FUNC, its one
      `    return <fn>__body(<args>);`, replaced by the same call to
      `<fn>__<stamp>` with an admitted level's stamp; a WALK selector
      (`STEMwv`) replaces no call and is exempt exactly where it is wholly
      inserted and named by an admitted pair (mech S5896); the inserted lines'
      bytes (stamps aside) equal the ON artifact's `<P>_SIMD_GUARDED_BYTES`
      exactly (pcrec's sink counts what the kit bracketed plus the guard and
      region; this script counts the diff).
  (d) NO DIRECTIVE IN A FUNCTION BODY, one call per selector: routing_shape.py
      (D155 addendum 1's rule, sharing no code with the kit) over the ON text.
A header line ahead of the region whose `#include` OFF also carries (a
compound part's own <string.h>, moved there: match_api.md §6.3.10¶15) is set
aside on every leg (target_text.moved_headers_aside), and OFF's own copy of
it, which ON no longer repeats inside the region, with it (moved_out); C9
compiles the artifact as emitted.
  SIZE FIGURES (limits.md 8.3 para 1; K264): every length figure pcrec quotes
      is one number OFF and ON, in the --warn-emit-bytes note (the artifact's
      and each compound part's), the two stamp wordings and a refusal's text;
      the kit's P4 clause, below, is the one stated exception.
On every mover of a target of the HOST's family additionally (the
TOOLCHAIN-BOUND legs; another family's are SKIPPED and COUNTED, never a FAIL:
its compiler cannot build the text here, the family guard refuses it;
neon_v.md §8.4 rule 8 and its C18 row):
  (b) PREPROCESSED: `$CC -E -P` of OFF and ON, diffed, deletes exactly the one
      `return <fn>__body(...)` line per SIMD FUNC that replaces a floor call
      and, per admitted walk pair, at most one line whose replacement is its
      expanded walk statement substituted by `p3 = STEMwv(p1, p2, p3);`, each
      inserted line taken once (a macro in the inserted text that rewrites
      the scalar floor shows as more).
  C9: the ON artifact compiles -Wall -Wextra -Werror at each of its family's
      cells (C9_MARCH) by each of its family's compilers: amd64 by $CC with
      no -march and at x86-64, x86-64-v2, sandybridge, x86-64-v3, x86-64-v4
      and -mgeneral-regs-only; arm64 by gcc-16 AND Apple clang (two cells
      each, C9_ARM64_COMPILERS) with no -march and at armv8-a, armv8.2-a and
      -mcpu=apple-m1. At -O0 each SIMD FUNC's called helper is defined in the
      object at EVERY cell: the region (or, at a region-less target, the
      family's own baseline), not the consumer's flags, supplies the ISA.
      Symbols through ONE helper that strips the object format's prefix
      (Mach-O `_`; defined_syms), the disassembly one whole-object `objdump
      -d` cut per symbol here (no `--disassemble=`), any tool rc but 0 a FAIL.
      A selector whose own head says `always_inline` (the vector span's,
      R-47 U3, docs/design/memfn/block_span.md §10.2) takes the -O0 RULE
      instead: no symbol of its family (`<fn>`, `<fn>__*`) is defined, and
      each function calling it holds its family's LEVEL INSTRUCTION (amd64
      `pshufb`, any register width; arm64 `tbl`); its control, judged by that
      rule ALONE and required to red for the RIGHT reason (a defined caller
      holding no level instruction), is an in-script plant per family (the
      level helper's instruction replaced, text-neutral; V_O0_CONTROL; mech
      row S3516 disables the rule).
      A -O0 compile that fails or times out is an issue for EVERY selector,
      the always_inline ones included (o0_compile_issues; mech row S3517).
      Mech row S3515 plants the same `__w32` in the emitter: both the V head
      leg and this rule reject it, so it proves the suite, not either leg.
THE HEAD FAMILY (U3): a SELECTOR or HELPER head is `static inline`, an optional
`__attribute__((...))` naming always_inline and/or unused, then `size_t` or
`int`; a HELPER is `<fn>__<stamp>` or the block helper `<fn>__<stamp>_b`. The
vector span's functions (`<p>_mf<h>_vs<j>` and its parts) carry their declared
heads (`V head`: always_inline, `__body` also unused; review r75 CHECKS-8),
with one planted control (V_PLANTS) on a clean V mover at each family's
V_CONTROL_TARGETS target (x86-64-v3, armv8-a).

THE LINE DIFF every leg reads is target_text.diff_records (GNU diff where it is
GNU, else the config-isolated git branch; a tool rc but 0/1 is a FAIL), and its
STANDING CONTROL runs first on every run (DIFF_CONTROL; `--diff-control` runs it
alone): a known pair's ordered records, and the x86-64-v3 `(?i)cat` cell read as
a mover (neon_v.md §8.4; an empty diff once read every Mac cell "not a mover").

CONTROLS, on every run: each target's first mover is judged again with one
plant at a time (a stray `#pragma` outside the region, the region close
dropped, the guard moved after an `#include`, a stray `#if` around a level
include inside the region, a scalar floor call deleted); each must be
rejected by the leg it names; a plant that edits the region's open or close is
N/A at a target that declares none, and counted. The lint's SPELLINGS share a source with the
emitter by design (the kit's table: the check holds placement and
exclusivity, not the text); the compiler is their control (C9 here,
run_targets.sh's stripped-region refusal). The kit's `moved`, FORMS and
trace are never read to find a mover. Prints `checks passed: N` /
`checks failed: N`.
"""
import argparse
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../lib")); import pcrec_tmproot  # roots tempfile + TMPDIR under scripts/tmpdir.sh, never /tmp
import concurrent.futures
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import types

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(TREE, 'scripts'))
sys.path.insert(0, HERE)
import emit_sweep as es  # noqa: E402
import routing_shape  # noqa: E402
import span_pins  # noqa: E402
from target_text import (DiffError, admitted, cut, diff_branch, diff_lines, diff_records,  # noqa: E402
                         has_region, host_family, moved_headers_aside, moved_out, read_table)

# Floors per target, pinned AT the measure (deterministic counts of emitted
# text). History of the pre-seam single count: 44 at w16 (R-13); 33 at D172
# S3; 46 at code review r1 C1 (lane s3), both rungs under one `#if` chain.
# The target seam (lane u3floor) splits it per target and per level: 55 and
# 55 measured at both targets on the full corpus (2026-11-08, 5095 patterns;
# the corpus grew since r1 C1), every selector at its target's top level.
# RAISED by lane pairland, 2026-12-24 (66 -> 81, 98 -> 113): a search is priced in
# cycles (tuning.md 2.60) and no longer a pair at double, which had cost the corpus
# 16 cells a target (lane pairfix); all but one, `(?<=foo)(?i)bar` on the VM, search
# their pair again. Three of the 81 are NAMED's witnesses for the kinds that had
# lost theirs.
FLOORS = {
    # target: (movers, SIMD FUNCs, {level stamp: selectors calling it})
    'x86-64': (81, 81, {'w16': 81}),
    'x86-64-v3': (113, 113, {'w32': 113}),
    'armv8-a': (32, 32, {'q16': 32}),
}
# NEON V N2 pin, at the measure (lane neonn2, 2026-12-11, the Mac, `make CC=gcc-16
# test-memfn-simdfloor`: "armv8-a: movers 32, SIMD FUNCs 32, selectors per level q16=32"):
# armv8-a's movers are the vector span's alone (vrun and vany serve no arm64 level), the
# V sites of tests/memfn/span_seed.rxt plus the armv8-a span NAMED witness.
# R-47 U4 re-pin, at the measure (lane bsu4p, 2026-11-22, 5700 corpus patterns x 2 engines + the
# named witnesses): x86-64 74 (the corpus grew since the 55 above; the vector span adds none: it
# renders no mover there, block_span.md §11); x86-64-v3 = x86-64's movers + the
# 28 vector span sites of tests/memfn/span_seed.rxt at the default engine + the span NAMED
# witnesses, 3 and since NEON V N2 the armv8-a one.
LEVELS_FLOOR = 3       # mf_levels() rows: w16, w32 (R-13), q16 (NEON V N2)
TARGETS_FLOOR = 3      # targets whose family has a level (U2; armv8-a from NEON V N2)
# NAMED is (name, pattern, extra flags [, targets [, stamps]]): the optional fifth column is
# the KIND the witness stands for, stamps its scalar text must carry (an issue otherwise). The optional fourth column names the
# targets a witness is NAMED at (None: every target). The vector span's witnesses are
# NAMED per FAMILY at the family's span target: x86-64-v3 (x86-64 renders no V mover,
# §11, so a span witness there would read "NOT a mover" on correct text; R-47 U4,
# block_span.md §10.2 [R71-1]) and armv8-a (NEON V N2, neon_v.md §8.3).
NAMED = [
    # `(?i)cat` is a fixed-width `cover` artifact by default (D172 S3); since code
    # review r1 C1 its window search's SIMD FUNC is fn-pair's again, on the DEFAULT
    # path (S3 had moved the witness under `--memfn=no-window-search`)
    ('mod-i (DFA, ASSIGN)', '(?i)cat', [], ('x86-64', 'x86-64-v3')),
    ('union-select (DFA)', '(?i)union.*?select.*?from', [], ('x86-64', 'x86-64-v3')),
    ('union-select (no-DFA, ON_MISS)', '(?i)union.*?select.*?from', ['--engine=vm'], ('x86-64', 'x86-64-v3')),
    # [RUN-POS-SET] S2 re-aim (PCREC_MAX_REQ_RUN_POS_SET 2 -> 128): `\d+` and
    # `(a|b)+` became run POSITIONS (`[30-39]`, `[41426162]` joined the
    # caseless cat run), which left both bins unreached; `.` (255 members)
    # stays outside the run, so the run is the cube pair cat again.
    ('no-DFA ON_MISS', '(?i).+cat', ['--engine=vm'], ('x86-64', 'x86-64-v3')),
    ('VM hybrid', '(?i)(.)+cat', [], ('x86-64', 'x86-64-v3')),
    # [PAIR] (lane pairfix): the three kinds whose corpus witnesses searched a single
    # byte while a pair counted double (`a{2,4}(?:bb|c)`; `(ab|ac){2,4}` and two more; `(?<=foo)(?i)bar`), each with a
    # pair rare enough to win at either price
    ('run in front of an offset set (DFA)', 'e{2,4}(?:zz|x)', [], ('x86-64', 'x86-64-v3'),
     ('RX_ENGINE "dfa"', 'RX_REQ_HANDOFF "2"', 'RX_DFA_PREFILTER "offset-set"')),
    ('run in front of an offset set (VM hybrid)', '(ex|ez){2,4}', [], ('x86-64', 'x86-64-v3'),
     ('RX_VM_PREFILTER "hybrid"', 'RX_REQ_HANDOFF "0"', 'RX_DFA_PREFILTER "offset-set"')),
    ('run that starts before the match (VM)', '(?<=foo)(?i)qar', ['--engine=vm'], ('x86-64', 'x86-64-v3'),
     ('RX_ENGINE "vm"', 'RX_REQ_HANDOFF "-3"')),
    # R-47 U4: the vector span's three witnesses (block_span.md §10.2): HORS k 16 at B 16,
    # R7w k 24 at B 16, and HORS k 40 at width 4095, the one B = 32 witness
    ('span HORS k16 (B16)', '[0-9a-f]{17}', [], ('x86-64-v3',)),
    ('span R7w k24 (B16)', '[0-9]{25}', [], ('x86-64-v3',)),
    ('span HORS k40 (B32)', '[0-9a-f]{41}', ['--window-search-width=4095'], ('x86-64-v3',)),
    # NEON V N2 (neon_v.md §8.3): the armv8-a witness, HORS k 16 at q16 (B 16)
    ('span HORS k16 (q16)', '[0-9a-f]{17}', [], ('armv8-a',)),
    # R-69 (R-8): the walk's loop macro under a vector level, its one-arm WL pair after the block (the PLACE
    # CLAUSE), so the WL control has a host at every sample
    # (lane r69z1: at d = w = 0 with a real test since R-69 v2 landed at class z; `\d{8}`, w = 7, keeps today's loop)
    ('walk loop WL pair (R-69)', '\\b[A-Z]', ['--no-captures'], ('x86-64', 'x86-64-v3', 'armv8-a')),
]
# The batch-1 witnesses (vrun/window routes) name the amd64 targets: no arm64 level
# serves those forms (their rows in memfn/src/formlevels.def, neon_v.md §4.7), so at armv8-a they
# are no mover by design and are not NAMED there.
# the span witnesses' LITERAL floor per family's span target, written before the build:
# SIMD FUNCs that are the vector span's (always_inline selector), one `vs0` selector each
SPAN_NAMED_FLOOR = {'x86-64-v3': 3, 'armv8-a': 1}
# [COMPOUND] the artifact's own stamp lines: a compound's .c also carries its
# PARTS' lines under `<prefix>__<role>` (match_api.md §3.7¶1, not contract),
# and an artifact prefix never contains `__` (cli.md §1.6¶2's `parts` row).
STAMP_MOVES = re.compile(r'^#define (?:(?!__)\w)+_(TARGETS|MEMFN_FORMS|SIMD_GUARDED_BYTES) ')
TARGETS = re.compile(r'^#define (?:(?!__)\w)+_TARGETS "([^"]*)"$', re.M)
GUARDED = re.compile(r'^#define (?:(?!__)\w)+_SIMD_GUARDED_BYTES (0x[0-9a-f]+)ULL$', re.M)
# THE HEAD FAMILY (R-47 U3, block_span.md §10.2 [R71-4]): `static inline`, then an
# optional `__attribute__((...))` naming `always_inline` and/or `unused`, then
# `size_t` (ofsskip's FUNC) or `int` (the vector span's selector `<p>_mf<h>_vs<j>`).
# A HELPER is `<fn>__<stamp>` or the level's block helper `<fn>__<stamp>_b` [R-10],
# its STAMP one of the table's (neon_v.md §8.4 rule 7: tokens, distinct): the
# regexes are BUILT from the dumper's stamps (set_stamps), never `__w(\d+)`, and
# every helper name below is READ with its stamp, never synthesised from a width.
HEAD = r'^static inline (?:__attribute__\(\((?P<attr>(?:always_inline|unused)(?:, (?:always_inline|unused))?)\)\) )?(?:size_t|int) '
SELECTOR = HELPER = None   # set_stamps
STAMP_TOKEN = re.compile(r'^[a-z0-9]+$')


def set_stamps(levels):
    """Build SELECTOR and HELPER from the table's level stamps (longest first)."""
    global SELECTOR, HELPER
    alt = '|'.join(re.escape(s) for s in sorted({l['stamp'] for l in levels}, key=lambda x: (-len(x), x)))
    SELECTOR = re.compile(HEAD + r'(?P<fn>\w+)\([^)]*\)\n\{\n    return (?P<callee>\w+)__(?P<stamp>%s)\(.*\);\n\}$'
                          % alt, re.M)
    HELPER = re.compile(HEAD + r'(\w+)__(%s)(?:_b)?\(' % alt, re.M)


# CHECKS-8 (review r75): the vector span's functions, by NAME (`<p>_mf<h>_vs<j>` and
# its parts), each with its declared head: `always_inline` and `int`, `__body`
# also `unused` (block_span.md §5: its OFF and ON head lines are one line).
VHEAD = re.compile(r'^static inline (?:__attribute__\(\(([^)]*)\)\) )?(\w+) (\w+_mf\d+_vs\d+)(__\w+)?\(', re.M)
# A V selector's -O0 path is fixed by ITS head (always_inline): the call site of
# the selector, its CALLER, is found in the text (a column-0 definition line).
DEF_LINE = re.compile(r'^[A-Za-z_][\w \*]*?\b(\w+)\(')
BODY_OPEN = re.compile(r'^(\{|\S.*= \{$)', re.M)
FLOOR_CALL = re.compile(r'^    return (\w+)__body\((.*)\);$')

# THE WALK'S REDEFINITION PAIR (walk_vector.md rev 4.1 §0.5; C18 as AMENDED at R-64 U3,
# main's ruling (P), 2026-12-29: "the #undef/#define pair for the site's own macro exactly
# as rev 4's two-line rule words it, nothing wider"). The rule is written from §0.5's
# paragraph, never from the kit's writer (window_find.c) or the design's prototype. An
# inserted preprocessor line (`^\s*#`) is admitted beyond an admitted level's `#include`
# ONLY as the pair, on two consecutive inserted lines: `#undef NAME`, NAME a function-like
# macro OFF itself defines, then `#define NAME(p1, p2, p3) p3 = STEMwv(p1, p2, p3);` with
# OFF's own parameters, p3 ending `_c`, STEM = p3 less its `c`, and STEM uppercased = NAME
# less its `WV`: this name's own cursor from this name's own selector. The `$` anchors are
# part of the rule (mech S5894), the stem's tie to the name too (S5895).
# The pair's PLACE and ADJACENCY are read at its POSITION (review r424 C18-3, C18-5): the two
# lines are consecutive lines OF THE ON TEXT, each an inserted record of the diff (a common
# line between them, or a second copy elsewhere, is no pair), and the pair stands after the
# end of its own selector `STEMwv` (spec match_api.md §6.3.10¶15: "after the walk's
# selector"), so a redefinition ahead of bracket A cannot rewrite the floor `__body` reads.
# A pair of the right shape at the wrong place is named (`the walk pair of NAME does not
# stand after its selector`) and admitted nowhere (its in-script control: W_PLANTS' "the pair
# ahead of bracket A").
ID = r'[A-Za-z_][A-Za-z0-9_]*'
WALK_NAME = r'[A-Z_][A-Z0-9_]*_MF[0-9]+_WV'
WALK_UNDEF = re.compile(r'^#undef (?P<name>%s)$' % WALK_NAME)
WALK_REDEF = re.compile(r'^#define (?P<name>%s)\((?P<p1>%s), (?P<p2>%s), (?P<p3>%s)\) (?P=p3) = '
                        r'(?P<stem>%s)wv\((?P=p1), (?P=p2), (?P=p3)\);$' % (WALK_NAME, ID, ID, ID, ID))
WALK_OFFDEF = re.compile(r'^#define (%s)\((%s), (%s), (%s)\) (.*)$' % (WALK_NAME, ID, ID, ID), re.M)


def walk_offdefs(toff):
    """{NAME: ((p1, p2, p3), body)}: each walk macro the OFF text defines."""
    return {m.group(1): ((m.group(2), m.group(3), m.group(4)), m.group(5)) for m in WALK_OFFDEF.finditer(toff)}


def walk_redef(offdefs, name, line):
    """The STEM of `line` where it is NAME's one admitted redefinition, else None."""
    m = WALK_REDEF.match(line)
    if not m or m.group('name') != name or name not in offdefs:
        return None
    p3 = m.group('p3')
    if (m.group('p1'), m.group('p2'), p3) != offdefs[name][0]:
        return None
    if not (p3.endswith('_c') and m.group('stem') == p3[:-1] and m.group('stem').upper() == name[:-2]):
        return None
    return m.group('stem')


def walk_pairs(toff, tcut):
    """({NAME: STEM}, {line: admitted count}, [issue]) over OFF and the cut ON text `tcut`: each
    pair is two CONSECUTIVE lines of tcut, both inserted records of the one diff, after the end
    of its selector's match in tcut. The count lets the exclusivity leg set aside exactly the
    admitted lines and no other copy of them."""
    offdefs, walks, at, why = walk_offdefs(toff), {}, {}, []
    on, pos = [], 0                       # tcut's lines in order: (op, line, offset in tcut)
    for op, l in diff_records(toff, tcut):
        if op == '-':
            continue
        on.append((op, l[:-1] if l.endswith('\n') else l, pos))
        pos += len(l)
    sel_end = {m.group('fn'): m.end() for m in SELECTOR.finditer(tcut)}
    for (o1, u, _), (o2, d, at2) in zip(on, on[1:]):
        mu = WALK_UNDEF.match(u)
        if o1 != '+' or o2 != '+' or not mu or mu.group('name') not in offdefs:
            continue
        name = mu.group('name')
        st = walk_redef(offdefs, name, d)
        if not st:
            continue
        if sel_end.get(st + 'wv', len(tcut) + 1) > at2:
            why.append('guard lint: the walk pair of %s does not stand after its selector %swv' % (name, st))
            continue
        walks[name] = st
        for l in (u, d):
            at[l] = at.get(l, 0) + 1
    return walks, at, why


# THE LOOP MACRO'S ONE-ARM PAIR (R-69's PLACE CLAUSE: walk_bound.md §2.3 and its rev 3.1 note; R-7, R-8). Under
# a vector level the walk is the level's, so the site's loop macro `<UP>_MF<h>_WL` (R-67) is redefined as its
# `#else` arm under every compiler. The rule, written from the ruling's words, never from the kit's writer: an
# inserted `#undef NAME` / `#define NAME(..)` pair is admitted ONLY as two consecutive inserted lines of the ON
# text where NAME ends `_WL`, OFF holds NAME's compiler block (`#else`, then NAME's one `#define` line, then
# `#endif`) and the pair's `#define` line is that `#else` line BYTE FOR BYTE, the pair stands DIRECTLY AFTER that
# block in the ON text (its `#endif` the line before the `#undef`), and the same site's walk pair (NAME less its
# `WL`, plus `WV`) is admitted. Anywhere else the pair is named (`the WL pair of NAME ...`) and admitted nowhere
# (its in-script controls: WL_PLANTS, one per admission clause, R-10 item 4; a mech row for it is OWED, its id main's).
WL_NAME = r'[A-Z_][A-Z0-9_]*_MF[0-9]+_WL'
WL_UNDEF = re.compile(r'^#undef (?P<name>%s)$' % WL_NAME)
WL_ELSE_LINE = re.compile(r'^#else\n(#define (%s)\(.*)\n#endif$' % WL_NAME, re.M)


def wl_pairs(toff, tcut, walks):
    """({NAME}, {line: admitted count}, [issue]): each admitted one-arm WL pair over OFF and the cut ON text (the
    clause above); `walks` the admitted walk pairs (walk_pairs)."""
    elses = {m.group(2): m.group(1) for m in WL_ELSE_LINE.finditer(toff)}
    on, pos = [], 0
    for op, l in diff_records(toff, tcut):
        if op == '-':
            continue
        on.append((op, l[:-1] if l.endswith('\n') else l, pos))
        pos += len(l)
    got, at, why = set(), {}, []
    for (o1, u, at1), (o2, d, _) in zip(on, on[1:]):
        mu = WL_UNDEF.match(u)
        if o1 != '+' or o2 != '+' or not mu:
            continue
        name = mu.group('name')
        if name not in elses or d != elses[name]:
            continue
        block = '#else\n%s\n#endif\n' % elses[name]
        if not tcut[:at1].endswith(block):
            why.append('guard lint: the WL pair of %s does not stand directly after its block' % name)
            continue
        if name[:-2] + 'WV' not in walks:
            why.append('guard lint: the WL pair of %s stands at a site with no admitted walk pair' % name)
            continue
        got.add(name)
        for l in (u, d):
            at[l] = at.get(l, 0) + 1
    return got, at, why


def wl_off_else(toff, names):
    """(OFF read through its `#else` arm at each named loop macro's block, edits): the block's `#if` line written
    `#if 0`, one text edit per site (walk_loop.md §9 leg (b)), so OFF's preprocessed use is the arm ON's pair
    puts in force under every compiler."""
    n = 0
    for name in sorted(names):
        a = '#if defined(__GNUC__) && !defined(__clang__)\n#define %s(' % name
        if toff.count(a) == 1:
            toff = toff.replace(a, '#if 0\n#define %s(' % name, 1)
            n += 1
    return toff, n


def walk_wholly_inserted(fn, ton, toff, ins_code):
    """True iff the selector fn's head and call lines are inserted lines, none in OFF."""
    m = next((m for m in SELECTOR.finditer(ton) if m.group('fn') == fn), None)
    if not m:
        return False
    offl, insl = set(toff.split('\n')), set(ins_code)
    lines = [l for l in m.group(0).split('\n') if l not in ('{', '}')]
    return bool(lines) and all(l in insl and l not in offl for l in lines)


def walk_stems(walks):
    return {st + 'wv' for st in walks.values()}


def pp_issues(x, y, sel, walks, offdefs):
    """Leg (b) over the preprocessed OFF x and ON y: exactly the one `return <fn>__body(..)`
    line per SIMD FUNC that replaces a floor call, and per admitted walk pair at most ONE
    line, replaced by SUBSTITUTION only: OFF's expanded macro body replaced once by
    `p3 = STEMwv(p1, p2, p3);` EQUALS an inserted line, each inserted line taken by at most
    one deletion (review r424 C18-6: a set's membership let two deletions share one line;
    mech S5897 loosens it)."""
    dele, ins = p4_pairs(*diff_lines(x, y))
    insleft, wsel = list(ins), walk_stems(walks)
    floor_fns = [fn for fn in sel if fn not in wsel]
    floor = [l for l in dele if FLOOR_CALL.match(l) and FLOOR_CALL.match(l).group(1) in floor_fns]
    used, other = set(), []
    for l in dele:
        if l in floor:
            continue
        hit = None
        for name, st in sorted(walks.items()):
            (p1, p2, p3), body = offdefs[name]
            exp = body.strip()
            sub = l.replace(exp, '%s = %swv(%s, %s, %s);' % (p3, st, p1, p2, p3), 1) if exp else None
            if name not in used and exp and exp in l and sub in insleft:
                insleft.remove(sub)
                hit = name
                break
        if hit:
            used.add(hit)
        else:
            other.append(l)
    if len(floor) != len(floor_fns) or other:
        return ['(b) %d deleted line(s) for %d SIMD FUNC(s) and %d walk pair(s): %r'
                % (len(dele), len(floor_fns), len(walks), (other or dele)[:3])]
    return []

# PER FAMILY, the check's OWN columns (never the kit's table; neon_v.md §8.4):
# the host family (the ONE probe, target_text.host_family: r224 SLOT-4, N3), each family's C9 cells and the
# compilers that compile them, and the -O0 rule's LEVEL INSTRUCTION. A cell of
# another family than the host's is SKIPPED and COUNTED (its compiler cannot
# build it here: the family guard refuses it), never a FAIL: the text legs run
# on every host, the toolchain-bound legs ((b), C9, the -O0 rule and its
# control) only for the host family's targets.
C9_MARCH = {
    'amd64': [[], ['-march=x86-64'], ['-march=x86-64-v2'], ['-march=sandybridge'],
              ['-march=x86-64-v3'], ['-march=x86-64-v4'], ['-mgeneral-regs-only']],
    'arm64': [[], ['-march=armv8-a'], ['-march=armv8.2-a'], ['-mcpu=apple-m1']],
}
# Rule 8 (a): the compilers come from the CALLER: amd64 takes CC (the house
# build's); the arm64 cells name gcc-16 AND Apple clang explicitly, two cells
# each, never the one bare `gcc` (on the Mac that is Apple clang).
C9_ARM64_COMPILERS = ('gcc-16', '/usr/bin/clang')
LEVEL_INSN = {'amd64': ('pshufb', re.compile(r'\bv?pshufb\b')),   # any register width: B 16 is xmm only
              'arm64': ('tbl', re.compile(r'\btbl\b'))}           # `tbl v.16b` / Apple's `tbl.16b`
# THE -O0 MAP (walk_vector.md rev 4.1 §6, r395 R7, r396 READY-U3-2; R-64 U3): leg (2) of
# the -O0 rule reads, for a WALK selector (`<H>wv`), the mnemonics of its row's `insn`
# classes (memfn/src/formlevels.def's MF_I_* column, the row keyed by the selector's name
# suffix and its callee's stamp: `<H>wv` -> `walk-vector-<stamp>`) through this map, and
# requires one of them in the caller. VECTOR-ONLY mnemonics: never LOADU's, AND's, CTZ's or
# BROADCAST's scalar-colliding spellings (a scalar -O0 matcher already holds `ldr`, `and`,
# `clz`/`bsf`). V's selectors keep LEVEL_INSN (`pshufb`/`tbl`). Mech S5670 reads LEVEL_INSN
# for a WV row instead (an eq-OR w16 walk site holds no `pshufb`).
O0_MAP = {
    'amd64': {'MF_I_CMPEQ': r'v?pcmpeqb', 'MF_I_MOVEMASK': r'v?pmovmskb', 'MF_I_SHUFFLE': r'v?pshufb',
              'MF_I_SUB': r'v?psubb', 'MF_I_MINU': r'v?pminub', 'MF_I_OR': r'v?por'},
    'arm64': {'MF_I_TABLE': r'tbl', 'MF_I_TEST': r'cmtst', 'MF_I_NARROW': r'shrn', 'MF_I_CMPEQ': r'cmeq'},
}
FORMLEVELS = os.path.join(TREE, 'memfn', 'src', 'formlevels.def')


def wv_row_insn(path=FORMLEVELS):
    """{row token: [MF_I_* class]}: the walk rows' `insn` columns, read from the table's text."""
    txt = open(path).read()
    defs = {m.group(1): re.findall(r'MF_I_\w+', m.group(2))
            for m in re.finditer(r'^#define (\w+_INSN) \(((?:[^)\\]|\\\n)*)\)', txt, re.M)}
    out = {}
    for m in re.finditer(r'^MF_FORMLV\(\w+, "(walk-vector-\w+)",.*?MF_NAMES\([^)]*\), (?:MF_NAMES\([^)]*\)|NULL), '
                         r'(\w+_INSN),', txt, re.M | re.S):
        out[m.group(1)] = defs.get(m.group(2), [])
    return out


WV_INSN = None   # main: wv_row_insn(), held to a floor of three rows


def o0_level_insn(fn, st, fam):
    """(name, regex) of the level mnemonics leg (2) requires in a caller of selector fn
    calling `fn__st`: the walk's row's mapped classes, else V's LEVEL_INSN."""
    if re.search(r'_mf\d+_wv$', fn) and WV_INSN is not None:
        cls = [c for c in WV_INSN.get('walk-vector-' + st, []) if c in O0_MAP[fam]]
        if cls:
            alts = sorted({O0_MAP[fam][c] for c in cls})
            return '/'.join(alts), re.compile(r'\b(?:%s)\b' % '|'.join(alts))
    return LEVEL_INSN[fam]


# K35 floors of the toolchain-bound population, per HOST family, literal: C9
# compile cells (compiler x cell x mover) and (b) cells run. arm64 measured on the
# Mac (NEON V N2, lane neonn2, 2026-12-11, `make CC=gcc-16 test-memfn-simdfloor`: "arm64 (host
# family): (b) 32 cells run, C9 256 compile cells run") less ~10% (256 -> 230, 32 -> 29); amd64 DERIVED from the
# FLOORS rows (x86-64 81 + x86-64-v3 113 movers, x 7 cells x 1 compiler), as
# measured on the dev box (lane pairland, 2026-12-24).
TOOL_FLOORS = {
    'amd64': {'C9 cells': 1358, '(b) cells': 194},
    'arm64': {'C9 cells': 230, '(b) cells': 29},
}


# THE SIZE FIGURES ARE EQUAL (limits.md 8.3 para 1; K264): every length pcrec
# decides on is the SIMD-off length, so every figure it quotes is the same
# number OFF and ON. Three wordings carry one: the `--warn-emit-bytes` note
# (NOTE_FIG, asked for on every compile here: the whole and the code figure of
# the artifact and of each compound part), and the two stamp wordings K177 made
# (FIGURE): a VM artifact that declined its DFA over the emitted-size cap stamps
# the DECLINED artifact's own figure, in the define and in the struct
# initializer, and one whose first try was over the cap stamps that try's
# ("size cap retry, exact N > LIMIT"). Until K264 this check let the stamped
# figure move by up to SIMD_GUARDED_BYTES, which hid the bug, and read no note.
FIGURE = re.compile(r'(emitted-size cap: |size cap retry, exact )(\d+)( bytes| > )')
NOTE_FIG = re.compile(r'large artifact: (\d+) bytes of emitted C source \((\d+) of code\)')


def fig_norm(text):
    return FIGURE.sub(r'\1N\3', text)


def fig_issues(toff, ton):
    fo, fn = [m[1] for m in FIGURE.findall(toff)], [m[1] for m in FIGURE.findall(ton)]
    return [] if fo == fn else ['size figure: the stamps quote %r OFF, %r ON' % (fo, fn)]


def note_issues(noff, non, short=0, at=-1):
    """The size notes of one cell, equal OFF and ON. `short`: the bytes of the
    P4 clause ON's scalar floor lacks (p4_bytes), WHAT K264 HAS LEFT: the kit
    drops them from text outside every bracket and tells the host nothing, so
    ON's figures read exactly that much short. Exactly: the day the kit states
    them, this goes red and the allowance is deleted. `at`: the note that
    carries the shortfall, the last (the artifact's own) unless a part's."""
    fo = [tuple(map(int, m)) for m in NOTE_FIG.findall(noff)]
    fn = [tuple(map(int, m)) for m in NOTE_FIG.findall(non)]
    if not fo:
        return ['size figure: no --warn-emit-bytes note OFF']
    want = list(fo)
    want[at] = (fo[at][0] - short, fo[at][1] - short)
    return [] if fn == want else ['size figure: the notes quote %r OFF, %r ON%s'
                                  % (fo, fn, ' (P4 clause %d bytes)' % short if short else '')]


def p4_bytes(toff, ton):
    """The bytes of the P4 clauses (below) `ton` lacks."""
    dele, ins = diff_lines(toff, ton)
    d2, i2 = p4_pairs(dele, ins)
    size = lambda ls: sum(len(l.encode('utf-8', 'surrogateescape')) for l in ls)
    return (size(dele) - size(d2)) - (size(ins) - size(i2))


# Cells the figure legs run on beside the population: an option whose artifact
# holds a header line ON moves ahead of the region (`--trace`'s <stdio.h>; a
# compound's parts' repeated lines, `^a|b$`), at each target. A cell at a target
# with a region FAILS when no header line moved: it would not reach its site.
FIG_EXTRA = [('(?i)cat', ['--trace', '--engine=vm']), ('[0-9a-f]{17}', ['--trace', '--engine=vm']),
             ('^a|b$', ['--emit-main']), ('^a|b$', ['--trace'])]
# K264 A COMPOUND'S PART that takes the P4 clause (the compound is then declined,
# so the shipped figure is equal): the part's note, the FIRST, reads short by
# exactly the clause; every other note is equal. MEASURED (lane k264fix,
# 2026-12-27), per target. Red when the figure moves any other way, a kit fix
# included: then delete this cell with the allowance.
PART_P4 = ('(?i)(?:^|[^\\w])foo(?:[^\\w]|$)', ['--no-captures', '-fno-one-pass-caret'],   # by default no compound: one pass
           {'x86-64': 211, 'x86-64-v3': 211, 'armv8-a': 0})
# K35: the figure legs' reach, per target: cells compared, and of those the cells
# with a replaced call, and with a header line moved out of the region.
# Measured (lane k264, 2026-12-27): 12606 cells at each target; 81, 113 and 32 with
# a replaced call (FLOORS' own); 38, 38 and 0 with a moved header.
FIG_FLOORS = {'x86-64': (12350, 81, 37), 'x86-64-v3': (12350, 113, 37), 'armv8-a': (12350, 32, 0)}


# THE KIT'S P4 DECLINE ([FLIP-LOSSES] unit 4; memfn/src/presence.c's `pc`
# table, landctx_design.md rev 3.1 rule P4, r251 B; lane unit4fix): the run landmark's
# stated-context check (PC1) is declined where its FUNC has a SIMD rung, since a
# rung's helpers check nothing and every level must return the same candidate.
# So ON's scalar floor line is OFF's with its context clause ` && (cand >= ...)`
# removed: that pair, and only that pair (one removed, parenthesis-balanced
# clause opening ` && (cand >= `, the rest of the line equal), is set aside
# before the legs count deletions and inserted bytes. The clause is a
# reject-only filter (D212 (b)): ON without it answers as OFF does.
P4_CLAUSE = ' && (cand >= '


def _p4_strip(d, i):
    if len(i) >= len(d):
        return False
    a = 0
    while a < len(i) and d[a] == i[a]:
        a += 1
    cut = d[a:a + len(d) - len(i)]
    if d[:a] + d[a + len(cut):] != i:
        return False
    # the common prefix may have eaten the clause's leading bytes: re-align
    for k in range(a, -1, -1):
        c = d[k:k + len(cut)]
        if c.startswith(P4_CLAUSE) and d[:k] + d[k + len(c):] == i:
            depth = 0
            for ch in c:
                depth += ch == '('
                depth -= ch == ')'
                if depth < 0:
                    return False
            return depth == 0 and c.endswith(')')
    return False


def p4_pairs(dele, ins):
    """(dele, ins) with every P4 pair (above) set aside, one-to-one."""
    dele, ins = list(dele), list(ins)
    for d in list(dele):
        for j, i in enumerate(ins):
            if _p4_strip(d, i):
                dele.remove(d)
                del ins[j]
                break
    return dele, ins


def sh(cmd, timeout=120, **kw):
    try:
        return subprocess.run(cmd, capture_output=True, timeout=timeout, **kw)
    except subprocess.TimeoutExpired:
        return None


def text_legs(toff, ton, t, adm, aside=0):
    """The text-only legs on one cell: (mover, {fn: stamp}, [issue])."""
    issues = fig_issues(toff, ton)
    toff, ton = fig_norm(toff), fig_norm(ton)
    fam_target = '%s:%s' % (t['family'], t['name'])
    stamps = {l['stamp'] for l in adm}
    headers = {l['header'] for l in adm}
    # PLACEMENT: the guard always; the region's open and close only where the
    # target DECLARES one (neon_v.md §3.8: an empty open would count len+1)
    tg = TARGETS.findall(ton)
    if tg != [fam_target]:
        issues.append('placement: TARGETS stamp(s) %r, expected [%r]' % (tg, fam_target))
    spans = {}
    for what in (('guard', 'open', 'close') if has_region(t) else ('guard',)):
        n = ton.count(t[what])
        if n != 1:
            issues.append('placement: the %s text occurs %d times, expected once' % (what, n))
        elif not ton.startswith(t[what]) and ton[ton.index(t[what]) - 1] != '\n':
            issues.append('placement: the %s text does not start a line' % what)
        else:
            spans[what] = (ton.index(t[what]), ton.index(t[what]) + len(t[what]))
    if 'guard' in spans:
        inc = re.search(r'^#\s*include\b', ton, re.M)
        if inc and inc.start() < spans['guard'][0]:
            issues.append('placement: an #include precedes the family guard: %r' % inc.group(0))
        body = BODY_OPEN.search(ton)
        if body and body.start() < spans['guard'][0]:
            issues.append('placement: a body precedes the family guard')
    if 'open' in spans and 'close' in spans:
        if spans['open'][1] > spans['close'][0]:
            issues.append('placement: the region closes before it opens')
        for m in BODY_OPEN.finditer(ton):
            if not spans['open'][1] <= m.start() < spans['close'][0]:
                line = ton[ton.rfind('\n', 0, m.start()) + 1:m.end()]
                issues.append('placement: a body outside the region: %r' % line[:80])
                break
    # EXCLUSIVITY: cut the three declared texts (target_text.cut), then only
    # admitted includes
    tcut = cut(ton, t)
    dele, ins = p4_pairs(*diff_lines(toff, tcut))
    ins_code = [l for l in ins if not STAMP_MOVES.match(l)]
    walks, pair_at, pwhy = walk_pairs(toff, tcut)
    issues += pwhy
    _, wl_at, wlwhy = wl_pairs(toff, tcut, walks)
    issues += wlwhy
    for l, k in wl_at.items():
        pair_at[l] = pair_at.get(l, 0) + k
    for l in ins_code:
        if pair_at.get(l, 0) > 0:
            pair_at[l] -= 1
            continue
        if re.match(r'^\s*#', l):
            mi = re.match(r'^#include <([^>]*)>$', l)
            if not mi or mi.group(1) not in headers:
                issues.append('guard lint: %r inserted' % l[:100])
    for _, fn, st in HELPER.findall(ton):
        if st not in stamps:
            issues.append('guard lint: helper %s__%s is no admitted level' % (fn, st))
    # (c) the deletions: stamps, and one floor call per SIMD FUNC, replaced;
    # sel maps each SIMD FUNC to the STAMP its call names (read, never built)
    sel = {m.group('fn'): m.group('stamp') for m in SELECTOR.finditer(ton) if m.group('callee') == m.group('fn')}
    # CHECKS-8: every vector span function's head is the declared one
    for m in VHEAD.finditer(ton):
        want = 'always_inline, unused' if m.group(4) == '__body' else 'always_inline'
        if m.group(1) != want or m.group(2) != 'int':
            issues.append('V head: %s%s is `%s %s`, expected `__attribute__((%s)) int`'
                          % (m.group(3), m.group(4) or '', m.group(1), m.group(2), want))
    calls = [l for l in dele if not STAMP_MOVES.match(l)]
    replaced = {}
    for l in calls:
        m = FLOOR_CALL.match(l)
        if not m or m.group(1) not in sel:
            issues.append('(c) a deleted line that is no SIMD FUNC\'s floor call: %r' % l[:80])
            continue
        replaced[m.group(1)] = m.group(2)
    for fn, st in sorted(sel.items()):
        if st not in stamps:
            issues.append('(c) %s calls __%s, no admitted level' % (fn, st))
        if fn not in replaced:
            # the walk's selector replaces none: exempt ONLY where it is wholly inserted AND
            # named by an admitted pair (rev 4.1 §0.5; mech S5896 drops both conditions)
            if fn in walk_stems(walks) and walk_wholly_inserted(fn, ton, toff, ins_code):
                continue
            issues.append('(c) SIMD FUNC %s replaced no floor call' % fn)
        elif '    return %s__%s(%s);' % (fn, st, replaced[fn]) not in ins_code:
            issues.append('(c) %s\'s level call does not forward its floor call\'s arguments' % fn)
    rdele, rins = p4_pairs(*diff_lines(toff, ton))
    # `aside`: the moved header lines' bytes (moved_headers_aside), guarded text too
    nbytes = aside + sum(len(l.encode('utf-8', 'surrogateescape')) + 1
                         for l in rins if not STAMP_MOVES.match(l))
    m = GUARDED.search(ton)
    if not m or int(m.group(1), 16) != nbytes:
        issues.append('(c) inserted %d bytes, SIMD_GUARDED_BYTES %s' % (nbytes, m.group(1) if m else 'absent'))
    # (d) the routing rule over the ON text
    _, why = routing_shape.check(ton)
    issues += ['(d) ' + w for w in why]
    mover = [l for l in dele if not STAMP_MOVES.match(l)] != [] or ins_code != []
    if mover and not sel:
        issues.append('a mover with no SIMD FUNC selector')
    return mover, sel, issues


def always_inline_sel(ton):
    """The SIMD FUNC selectors whose own head says `always_inline` (the -O0
    rule's path, R-7/R-8: fixed by the SELECTOR's head, never the helper's)."""
    return {m.group('fn') for m in SELECTOR.finditer(ton)
            if m.group('callee') == m.group('fn') and 'always_inline' in (m.group('attr') or '')}


MACRO_DEF = re.compile(r'^#\s*define\s+([A-Za-z_]\w*)\(')


def callers_of(ton, fn):
    """The functions whose bodies call `fn`, read from the text: each line
    belongs to the nearest column-0 definition line above it. A preprocessor
    line belongs to no function (R-67 U1, lane r67u1: the loop and test
    macros `#define <UP>_MF<h>_WT(..)`/`_WL(..)` stand at file scope after a
    function and their bodies name the span helper): a call in a function-like
    macro's body counts for every function that names that macro, through
    macros naming macros (WL's arms name WT), which is where the expansion
    puts it."""
    lines = ton.split('\n')
    bodies = {}
    for ln in lines:
        m = MACRO_DEF.match(ln)
        if m:
            bodies.setdefault(m.group(1), []).append(ln[m.end():])
    reach = {fn}
    grew = True
    while grew:
        grew = False
        for name, bs in bodies.items():
            if name not in reach and any(re.search(r'\b%s\(' % re.escape(r), b) for r in reach for b in bs):
                reach.add(name)
                grew = True
    call = re.compile(r'\b(?:%s)\(' % '|'.join(re.escape(r) for r in sorted(reach)))
    out, cur = set(), None
    for ln in lines:
        if ln.startswith('#'):
            continue
        m = DEF_LINE.match(ln)
        if m and not ln.rstrip().endswith(';'):
            cur = m.group(1)
            continue
        if cur and cur != fn and not cur.startswith(fn + '__') and call.search(ln):
            out.add(cur)
    return out


class ToolError(RuntimeError):
    """A box tool (nm, objdump) exited other than 0: a FAIL, never an empty
    listing (neon_v.md §8.4 rule 8 (d))."""


def _tool(name):
    """A box tool, by the caller's env (NM, OBJDUMP) or else by its name,
    resolved to a path once (printed by main)."""
    return shutil.which(os.environ.get(name.upper(), name)) or os.environ.get(name.upper(), name)


NM, OBJDUMP = _tool('nm'), _tool('objdump')


def sym_prefix(obj):
    """The object format's global symbol prefix, by the object's own magic
    (never the host): Mach-O `_`, ELF none."""
    with open(obj, 'rb') as f:
        magic = f.read(4)
    return '_' if magic in (b'\xcf\xfa\xed\xfe', b'\xce\xfa\xed\xfe', b'\xfe\xed\xfa\xcf', b'\xfe\xed\xfa\xce') else ''


def _unprefix(name, pfx):
    return name[len(pfx):] if pfx and name.startswith(pfx) else name


def defined_syms(obj, kinds='tT'):
    """THE ONE SYMBOL HELPER (rule 8 (b)): the names `nm` lists as defined text
    symbols of `kinds` in obj, the object format's prefix stripped, so every
    name compare below is format-blind. A tool rc other than 0 raises."""
    r = subprocess.run([NM, obj], capture_output=True, text=True)
    if r.returncode:
        raise ToolError('%s %s exited %d: %s' % (NM, obj, r.returncode, r.stderr[-200:]))
    pfx = sym_prefix(obj)
    return {_unprefix(m.group(2), pfx)
            for m in re.finditer(r'^\S* *([A-Za-z]) (\S+)$', r.stdout, re.M) if m.group(1) in kinds}


DIS_LABEL = re.compile(r'^[0-9a-fA-F]+ <([^>]+)>:$')


def disassembly(obj):
    """{symbol: its instruction lines}: ONE whole-object `objdump -d
    --no-show-raw-insn` (rule 8 (c): no `--disassemble=`, which LLVM's objdump
    refuses), cut per symbol at its label by this check, the prefix stripped."""
    r = subprocess.run([OBJDUMP, '-d', '--no-show-raw-insn', obj], capture_output=True, text=True)
    if r.returncode:
        raise ToolError('%s -d %s exited %d: %s' % (OBJDUMP, obj, r.returncode, r.stderr[-200:]))
    pfx = sym_prefix(obj)
    out, cur = {}, None
    for ln in r.stdout.split('\n'):
        m = DIS_LABEL.match(ln.strip())
        if m:
            cur = _unprefix(m.group(1), pfx)
            out.setdefault(cur, [])
        elif cur is not None:
            out[cur].append(ln)
    return out


def o0_inline_issues(ton, sel, obj, cell, fam):
    """The -O0 rule for a selector whose head says always_inline (block_span.md
    §10.2 [R-7, R-8]): in the -O0 object (1) NO symbol of the selector's family
    (`<fn>`, `<fn>__*`) is defined, and (2) each function calling the selector
    holds at least one of its family's LEVEL INSTRUCTION (LEVEL_INSN: amd64
    `pshufb` or `vpshufb`, any register width, the B = 16 rung being xmm only;
    arm64 `tbl`). Its control, a level helper holding no such instruction (leg
    2), is the in-script V_O0_CONTROL (mech row S3516). Symbols by the one
    helper, the disassembly whole-object and cut here (rule 8)."""
    issues = []
    sel_st = {m.group('fn'): m.group('stamp') for m in SELECTOR.finditer(ton) if m.group('callee') == m.group('fn')}
    try:
        defined = defined_syms(obj)
        dis = disassembly(obj)
    except ToolError as e:
        return ['C9 %s -O0: %s' % (cell, e)]
    for fn in sorted(always_inline_sel(ton) & set(sel)):
        famsyms = sorted(s for s in defined if s == fn or s.startswith(fn + '__'))
        if famsyms:
            issues.append('C9 %s -O0: %s is always_inline, yet its family defines %s' % (cell, fn, ', '.join(famsyms)))
        insn, insn_re = o0_level_insn(fn, sel_st.get(fn, ''), fam)
        who = sorted(callers_of(ton, fn) & defined)
        if not who:
            issues.append('C9 %s -O0: no defined function calls %s' % (cell, fn))
        for c in who:
            if c not in dis:
                issues.append('C9 %s -O0: %s is defined, yet the disassembly has no label for it' % (cell, c))
            elif not any(insn_re.search(l) for l in dis[c]):
                issues.append('C9 %s -O0: %s, which calls %s, holds no %s' % (cell, c, fn, insn))
    return issues


def o0_compile_issues(r, sel, cell, obj, ton, fam):
    """The -O0 leg of C9 for one cell, from its compile result `r` (None: timed
    out). A compile that did not succeed is an issue for EVERY selector, the
    always_inline ones too (their symbols are never defined at -O0, so the
    object cannot vouch for them; r76 CHECKS-2: the failed compile was once
    green for every V selector); a successful one is the -O0 rule's."""
    if r is None or r.returncode:
        why = 'timeout' if r is None else 'rc %d: %s' % (r.returncode, r.stderr.decode(errors='replace')[-200:])
        return ['C9 %s: %s: the -O0 compile failed (%s)' % (cell, fn, why) for fn in sorted(sel)] \
            or ['C9 %s: the -O0 compile failed (%s)' % (cell, why)]
    return o0_inline_issues(ton, sel, obj, cell, fam)


# the planted controls: (name, the leg that must reject it, plant(ton, t))
def _move_guard(ton, t):
    rest = ton.replace(t['guard'], '', 1)
    m = re.search(r'^#\s*include\b.*\n', rest, re.M)
    return rest[:m.end()] + t['guard'] + rest[m.end():]


def _stray_if(ton, t):
    m = re.search(r'^#include <[^>]*>\n', ton, re.M)
    return ton[:m.start()] + '#if 1\n' + m.group(0) + '#endif\n' + ton[m.end():]


# Each plant is (name, the leg that must reject it, plant(ton, t), edits the
# region): a plant that edits the region's open or close is N/A at a target that
# declares no region (armv8-a; neon_v.md §8.4's C18 row) and is COUNTED as such,
# never "did not apply" and never silently dropped.
PLANTS = [
    ('a stray #pragma outside the region', 'guard lint',
     lambda ton, t: ton.replace(t['open'], '#pragma GCC optimize("O3")\n' + t['open'], 1), True),
    ('the region close dropped', 'placement', lambda ton, t: ton.replace(t['close'], '', 1), True),
    ('the guard after an #include', 'placement', _move_guard, False),
    ('a stray #if around a level include', 'guard lint', _stray_if, False),
    # the first line of the first scalar floor `__body` of any head (ofsskip's
    # `size_t`, the vector span's always_inline `int`, N2: armv8-a's movers are V)
    ('a line of a scalar floor deleted', '(c)',
     lambda ton, t: re.sub(r'^(static inline (?:__attribute__\(\([^)]*\)\) )?(?:size_t|int) \w+__body\(.*\)\n\{\n).*\n',
                           r'\1', ton, count=1, flags=re.M), False),
]

# the vector span's planted control (CHECKS-8), on a target's first clean V mover:
# `__body`'s head loses always_inline, answer-identical and invisible to (c),
# whose OFF and ON head lines both lose it
V_PLANTS = [
    ("__body's always_inline dropped", 'V head',
     lambda ton, t: re.sub(r'(?m)^(static inline __attribute__\(\()always_inline, (unused\)\) int \w+_mf\d+_vs\d+__body\()',
                           r'\1\2', ton, count=1)),
]
# THE WALK'S PLANTED CONTROLS (R-64 U3; walk_vector.md rev 4.1 §0.5), on each target's first
# clean WALK mover, each (name, the leg that must reject it, plant(toff, ton) -> (toff, ton)).
# The first two are mech S5892's and S5893's shapes as text; the next three the in-script
# controls mech S5893 (indented), S5894 and S5895 must keep red; the sixth S5896's (S5658's
# shape as text); the last S5898's (main's plant), which leg (d) alone sees.
def _pair_of(ton):
    m = re.search(r'^#undef (%s)\n(#define \1\(.*)\n' % WALK_NAME, ton, re.M)
    return m


def _wp_edit(fn):
    def plant(toff, ton):
        m = _pair_of(ton)
        if not m:
            return toff, ton
        return toff, ton[:m.start()] + fn(m.group(0), m.group(1)) + ton[m.end():]
    return plant


def _wp_other_stem(pair, name):
    h = int(re.search(r'_MF(\d+)_WV$', name).group(1))
    st = name[:-2].lower()
    return pair.replace('= %swv(' % st, '= %swv(' % st.replace('_mf%d_' % h, '_mf%d_' % (h + 1)))


def _wp_sel_at_off(toff, ton):
    m = _pair_of(ton)
    if not m:
        return toff, ton
    fn = m.group(1)[:-2].lower() + 'wv'
    sm = next((x for x in SELECTOR.finditer(ton) if x.group('fn') == fn), None)
    om = re.search(r'^#define %s\(.*\n' % re.escape(m.group(1)), toff, re.M)
    if not sm or not om:
        return toff, ton
    return toff[:om.end()] + sm.group(0) + '\n' + toff[om.end():], ton


def _wp_in_body(toff, ton):
    m = _pair_of(ton)
    if not m:
        return toff, ton
    rest = ton[:m.start()] + ton[m.end():]
    # the statement names the walk macro, or (R-67) the site's loop macro whose arms name it
    use = re.search(r'^(?!#).*\b(?:%s|%sWL)\(' % (re.escape(m.group(1)), re.escape(m.group(1)[:-2])), rest[m.start():], re.M)
    if not use:
        return toff, ton
    at = m.start() + use.start()
    ob = rest.rfind('\n{\n', 0, at)
    if ob < 0:
        return toff, ton
    return toff, rest[:ob + 3] + m.group(0) + rest[ob + 3:]


def _wp_before_body(toff, ton):
    """review r424 C18-3's shape (ii), text-neutral: the pair moved, unchanged, to just ahead
    of bracket A's `STEMwv__body` head, where it would rewrite the floor's own statement."""
    m = _pair_of(ton)
    if not m:
        return toff, ton
    rest = ton[:m.start()] + ton[m.end():]
    b = re.search(r'^static inline .*\b%s__body\(' % re.escape(m.group(1)[:-2].lower() + 'wv'), rest, re.M)
    if not b:
        return toff, ton
    return toff, rest[:b.start()] + m.group(0) + rest[b.start():]


def _wl_ahead(toff, ton):
    """R-8 (a): the one-arm WL pair moved, unchanged, to just ahead of its block's WT line."""
    m = re.search(r'^#undef (%s)\n#define \1\(.*\n' % WL_NAME, ton, re.M)
    if not m:
        return toff, ton
    rest = ton[:m.start()] + ton[m.end():]
    b = re.search(r'^#define %sWT\(' % re.escape(m.group(1)[:-2]), rest, re.M)
    if not b:
        return toff, ton
    return toff, rest[:b.start()] + m.group(0) + rest[b.start():]


def _wl_not_copy(toff, ton):
    """clause (1): the one-arm WL pair's `#define` no longer the `#else` line's byte copy (its window bound cut: the
    one-arm is the LIVE loop at a vector level, r448 SHAPE-2's slip), everything else as built."""
    m = re.search(r'^#undef (%s)\n(#define \1\(.*)\n' % WL_NAME, ton, re.M)
    if not m:
        return toff, ton
    d = re.sub(r'if \(!\(\w+_mf\d+_c(?: \+ \d+)? < \w+_mf\d+_n\)\) break; ', '', m.group(2), count=1)
    return toff, ton[:m.start(2)] + d + ton[m.end(2):]


def _wl_no_walk(toff, ton):
    """clause (3): the site's walk pair renamed to another handle's stem (W_PLANTS' first shape), so no walk pair
    is admitted at the WL pair's site; the WL pair itself as built (r448 ROWS-4)."""
    return _wp_edit(lambda pair, name: re.sub(r'_MF\d+_WV\b', '_MF9_WV', pair))(toff, ton)


# THE LINT'S PER-CLAUSE CONTROLS for the one-arm WL pair (R-10 item 4; r448 ROWS-4, SHAPE-2): one plant per admission
# clause of wl_pairs, each RED by the one line only that clause writes (deleting the clause turns its control
# "NOT rejected"): (1) the byte copy (a non-copy pair is not admitted, so its `#define` line reads inserted),
# (2) the place (R-8 (a)), (3) the site's walk pair. Run at every vector target; the portable layout writes no pair.
WL_PLANTS = [
    ("(1) the one-arm WL pair not the #else line's byte copy", "' inserted", _wl_not_copy),
    ('(2) the WL pair ahead of its block', 'does not stand directly after its block', _wl_ahead),
    ('(3) the WL pair at a site with no admitted walk pair', 'stands at a site with no admitted walk pair',
     _wl_no_walk),
]


W_PLANTS = [
    ('the pair names a macro OFF does not define', 'guard lint',
     _wp_edit(lambda pair, name: re.sub(r'_MF\d+_WV\b', '_MF9_WV', pair))),
    ("the pair's body calls the floor past the level", 'guard lint',
     _wp_edit(lambda pair, name: pair.replace('wv(', 'wv__body(', 1))),
    ('the pair indented', 'guard lint',
     _wp_edit(lambda pair, name: ''.join('    ' + l + '\n' for l in pair.splitlines()))),
    ('an extra statement after the call', 'guard lint',
     _wp_edit(lambda pair, name: pair[:-1] + ' %sc++\n' % name[:-2].lower())),
    ("another site's stem", 'guard lint', _wp_edit(_wp_other_stem)),
    # its RIGHT reason, not any (c) line: a selector moved into OFF also shrinks the inserted
    # bytes, so (c)'s byte count reds too, and a (c) exempting the selector by name (S5896)
    # would hide behind it
    ('a walk selector present at OFF', '(c) SIMD FUNC', _wp_sel_at_off),
    # review r424 CHECKS-2 (j): (c)'s OTHER condition alone: the selector stays wholly inserted,
    # and no admitted pair names it (mech S5985 drops that condition, S5984 the first)
    ('the pair deleted', '(c) SIMD FUNC', _wp_edit(lambda pair, name: '')),
    ('the pair inside a function body', '(d)', _wp_in_body),
    # review r424 C18-3: the order clause's own control, judged by its own line alone
    ('the pair ahead of bracket A', 'guard lint: the walk pair of', _wp_before_body),
]


# the -O0 rule's own control (CHECKS-1), PER FAMILY, judged by o0_inline_issues
# ALONE, on the family's control target's first clean V mover: every head stays
# as emitted, but the level instruction leaves the level helper, by a rename of
# the same length, so the text legs ((c)'s byte count included) see nothing
# while at -O0 the function calling the selector holds no level instruction
# (rule leg 2). Applied to the artifact as emitted (it is compiled) and to the
# preprocessed text the text legs read, at the control target's own -march.
#  amd64: `_mm_shuffle_epi8` becomes `_mm_packus_epi16` (same arity, 16 chars).
#  arm64: both table lookups (`vqtbl2q_u8`, `vqtbl1q_u8`: each is a `tbl`) become
#   SCALAR STAND-INS of the same name length and signature (`vqsca2q_u8`,
#   `vqsca1q_u8`), defined in a header the compile force-includes (`-include`),
#   so the artifact's bytes stay neutral: a byte loop, which -O0 never vectorises.
#   The design names `vqtbl2q_u8(` alone; its `vqtbl1q_u8` sibling also emits a
#   `tbl`, so both are stood in (one alone leaves a `tbl` and the rule green).
O0_STANDIN_ARM64 = r"""#include <arm_neon.h>
static uint8x16_t vqsca2q_u8(uint8x16x2_t t, uint8x16_t i)
{
    unsigned char a[32], x[16], r[16];
    vst1q_u8(a, t.val[0]);
    vst1q_u8(a + 16, t.val[1]);
    vst1q_u8(x, i);
    for (int k = 0; k < 16; k++)
        r[k] = x[k] < 32 ? a[x[k]] : 0;
    return vld1q_u8(r);
}
static uint8x16_t vqsca1q_u8(uint8x16_t t, uint8x16_t i)
{
    unsigned char a[16], x[16], r[16];
    vst1q_u8(a, t);
    vst1q_u8(x, i);
    for (int k = 0; k < 16; k++)
        r[k] = x[k] < 16 ? a[x[k]] : 0;
    return vld1q_u8(r);
}
"""
V_O0_CONTROL = {
    'amd64': ("the level helper's pshufb replaced by a packuswb",
              lambda raw: raw.replace('_mm_shuffle_epi8(', '_mm_packus_epi16('), None),
    'arm64': ("the level helper's tbl lookups replaced by scalar stand-ins",
              lambda raw: raw.replace('vqtbl2q_u8(', 'vqsca2q_u8(').replace('vqtbl1q_u8(', 'vqsca1q_u8('),
              O0_STANDIN_ARM64),
}
# per family, the target whose population must hold a clean V mover for V_PLANTS
# and V_O0_CONTROL (K35): amd64's 32-byte one (at x86-64, w16 only, the V selector
# calls `__body`: no mover), arm64's armv8-a (q16; NEON V N2)
V_CONTROL_TARGETS = {'amd64': 'x86-64-v3', 'arm64': 'armv8-a'}

# THE WALK'S PER-WRITER -O0 CONTROL (walk_vector.md rev 4.1 §6 S5670, §9.3; R-64 U3): for
# each WV writer, a witness rendered at its target with EVERY intrinsic of a mapped class
# (O0_MAP) in the artifact replaced by a scalar stand-in of the same signature (force-
# included, a byte loop -O0 never vectorises), compiled at -O0 by the host family's
# compilers: leg (2) must red, for the RIGHT reason alone (the walk selector's caller
# holds none of its row's mapped mnemonics). A map that names a scalar-colliding mnemonic,
# or a leg (2) that stopped reading the row's `insn` (S5670), passes the control: red.
# (family, target, writer, pattern, the mnemonics leg (2) must name): the witnesses render the
# writer as the TOP level; the last field is the design's map (§9.3) WRITTEN HERE, never read
# from WV_INSN, so a leg (2) that reads another row's cell (S5670: V's pshufb/tbl) is red here.
WV_O0_WITNESS = (
    ('amd64', 'x86-64', 'eqor', '([.!?])\\s', 'v?pcmpeqb/v?pminub/v?pmovmskb/v?por/v?psubb'),
    ('amd64', 'x86-64', 'ranges', '\\d{8}', 'v?pcmpeqb/v?pminub/v?pmovmskb/v?por/v?psubb'),
    ('amd64', 'x86-64-v3', 'eqor', '([.!?])\\s', 'v?pcmpeqb/v?pmovmskb/v?por/v?pshufb'),
    ('amd64', 'x86-64-v3', 'truffle', '\\d{8}', 'v?pcmpeqb/v?pmovmskb/v?por/v?pshufb'),
    ('arm64', 'armv8-a', 'bitmap', '\\d{8}', 'cmtst/shrn/tbl'),
)
WV_STANDIN = {
    'amd64': ({'_mm_cmpeq_epi8(': 'sca_cmpeq16(', '_mm256_cmpeq_epi8(': 'sca_cmpeq32(',
               '_mm_movemask_epi8(': 'sca_movemask16(', '_mm256_movemask_epi8(': 'sca_movemask32(',
               '_mm256_shuffle_epi8(': 'sca_shuffle32(', '_mm_sub_epi8(': 'sca_sub16(', '_mm_min_epu8(': 'sca_minu16(',
               '_mm_or_si128(': 'sca_or16(', '_mm256_or_si256(': 'sca_or32('}, r"""#include <immintrin.h>
#include <string.h>
#define SCA2(name, T, n, expr) static T name(T x, T y) { unsigned char a[n], b[n], r[n]; memcpy(a, &x, n); memcpy(b, &y, n); \
    for (int k = 0; k < n; k++) r[k] = (expr); T o; memcpy(&o, r, n); return o; }
SCA2(sca_cmpeq16, __m128i, 16, a[k] == b[k] ? 0xff : 0)
SCA2(sca_cmpeq32, __m256i, 32, a[k] == b[k] ? 0xff : 0)
SCA2(sca_sub16, __m128i, 16, (unsigned char)(a[k] - b[k]))
SCA2(sca_minu16, __m128i, 16, a[k] < b[k] ? a[k] : b[k])
SCA2(sca_or16, __m128i, 16, a[k] | b[k])
SCA2(sca_or32, __m256i, 32, a[k] | b[k])
static __m256i sca_shuffle32(__m256i x, __m256i y) { unsigned char a[32], b[32], r[32]; memcpy(a, &x, 32); memcpy(b, &y, 32);
    for (int k = 0; k < 32; k++) r[k] = b[k] & 0x80 ? 0 : a[(k & 16) + (b[k] & 15)]; __m256i o; memcpy(&o, r, 32); return o; }
static int sca_movemask16(__m128i x) { unsigned char a[16]; memcpy(a, &x, 16); int m = 0; for (int k = 0; k < 16; k++) m |= (a[k] >> 7) << k; return m; }
static int sca_movemask32(__m256i x) { unsigned char a[32]; memcpy(a, &x, 32); unsigned m = 0; for (int k = 0; k < 32; k++) m |= (unsigned)(a[k] >> 7) << k; return (int)m; }
"""),
    'arm64': ({'vqtbl2q_u8(': 'vqsca2q_u8(', 'vqtbl1q_u8(': 'vqsca1q_u8(', 'vtstq_u8(': 'vtscaq_u8(',
               'vshrn_n_u16(': 'vshrnsca_u16(', 'vceqq_u8(': 'vceqscaq_u8('}, O0_STANDIN_ARM64 + r"""static uint8x16_t vtscaq_u8(uint8x16_t x, uint8x16_t y)
{
    unsigned char a[16], b[16], r[16];
    vst1q_u8(a, x);
    vst1q_u8(b, y);
    for (int k = 0; k < 16; k++)
        r[k] = (a[k] & b[k]) ? 0xff : 0;
    return vld1q_u8(r);
}
static uint8x16_t vceqscaq_u8(uint8x16_t x, uint8x16_t y)
{
    unsigned char a[16], b[16], r[16];
    vst1q_u8(a, x);
    vst1q_u8(b, y);
    for (int k = 0; k < 16; k++)
        r[k] = a[k] == b[k] ? 0xff : 0;
    return vld1q_u8(r);
}
static uint8x8_t vshrnsca_u16(uint16x8_t x, int n)
{
    unsigned short a[8];
    unsigned char r[8];
    vst1q_u16(a, x);
    for (int k = 0; k < 8; k++)
        r[k] = (unsigned char)(a[k] >> n);
    return vld1_u8(r);
}
"""),
}


def wv_o0_controls(pcrec, host, cc_of, work):
    """WV_O0_WITNESS run: [(ok, line)]; another family's cells are SKIPPED lines (ok None)."""
    out = []
    for fam, tn, writer, pat, insn in WV_O0_WITNESS:
        name = '%s %s %r' % (tn, writer, pat)
        if fam != host:
            out.append((None, 'SKIPPED: walk -O0 control %s (family %s, host %s)' % (name, fam, host)))
            continue
        cd = tempfile.mkdtemp(prefix='wvo0.', dir=work)
        r = sh([pcrec, '-p', 'rx', '--features', 'all', '--no-captures', '-fmemfn-simd=' + tn, '-o', cd + '/a.c',
                '--pattern', pat], 60)
        if r is None or r.returncode:
            out.append((False, 'walk -O0 control %s: pcrec refused or failed' % name)); continue
        raw = open(cd + '/a.c', encoding='utf-8', errors='surrogateescape').read()
        sel = {m.group('fn'): m.group('stamp') for m in SELECTOR.finditer(raw) if m.group('callee') == m.group('fn')}
        wsel = sorted(fn for fn in sel if re.search(r'_mf\d+_wv$', fn))
        rep, standin = WV_STANDIN[fam]
        planted = raw
        for k, v in rep.items():
            planted = planted.replace(k, v)
        if not wsel or planted == raw:
            out.append((False, 'walk -O0 control %s did not apply (walk selectors %s)' % (name, wsel))); continue
        with open(cd + '/a.c', 'w', encoding='utf-8', errors='surrogateescape') as f:
            f.write(planted)
        with open(cd + '/standin.h', 'w') as f:
            f.write(standin)
        for cc in cc_of[fam]:
            cell = '%s -march=%s' % (os.path.basename(cc), tn)
            r = sh([cc, '-O0', '-c', '-march=' + tn, '-include', cd + '/standin.h', '-o', cd + '/a.o', cd + '/a.c'], 120, cwd=cd)
            if r is None or r.returncode:
                out.append((False, 'walk -O0 control %s did not compile at -O0 (%s)' % (name, cell))); continue
            why = o0_inline_issues(planted, {fn: sel[fn] for fn in wsel}, cd + '/a.o', cell, fam)
            right = [w for w in why if ' -O0: ' in w and w.endswith('holds no %s' % insn)]
            if right and len(right) == len(why):
                out.append((True, 'walk -O0 control %s rejected by leg (2) alone (%s: %s)' % (name, cell, right[0])))
            else:
                out.append((False, 'walk -O0 control %s NOT rejected by leg (2) for the right reason (%s: %r)' % (name, cell, why[:2])))
        subprocess.run(['rm', '-rf', cd])
    return out


# THE DIFF PRIMITIVE'S STANDING CONTROL (neon_v.md §8.4, r212 N0E-6, r214 N0-6), on
# every run, before the population: a known record list, then the x86-64-v3 `(?i)cat`
# cell (NAMED's first witness, at a target every host renders) must read a MOVER
# whose SIMD FUNC replaced its floor call. Its failing direction is the defect it
# was written for: a tool that reads an empty diff (Apple diff refusing GNU's line
# formats) makes every cell "not a mover"; a tool rc other than 0/1 is DiffError.
DIFF_CONTROL = ('x86-64-v3', '(?i)cat', [])
DIFF_KNOWN = ('a\nb\nc\nd\n', 'a\nB\nc\nd\ne\n',
              [(' ', 'a\n'), ('-', 'b\n'), ('+', 'B\n'), (' ', 'c\n'), (' ', 'd\n'), ('+', 'e\n')])


def diff_control(emit, work, alltargets, levels, ok, bad):
    a, b, want = DIFF_KNOWN
    try:
        got = diff_records(a, b)
    except DiffError as e:
        got = 'DiffError: %s' % e
    if got == want:
        ok('diff control: the %s branch reads the known pair\'s %d ordered records' % (diff_branch(), len(want)))
    else:
        bad('diff control: the %s branch reads the known pair as %r' % (diff_branch(), got))
    tn, p, extra = DIFF_CONTROL
    t = next((x for x in alltargets if x['name'] == tn), None)
    d = os.path.join(work, 'diffctl')
    off = emit(p, extra, '-fno-memfn-simd', d + '/off')
    on = emit(p, extra, '-fmemfn-simd=' + tn, d + '/on') if t else None
    if t is None or off is None or on is None:
        bad('diff control: %s %r did not compile (target row %s)' % (tn, p, 'found' if t else 'MISSING'))
        return
    toff = open(off, encoding='utf-8', errors='surrogateescape').read()
    raw = open(on, encoding='utf-8', errors='surrogateescape').read()
    try:
        ton = moved_headers_aside(raw, toff, t)
        mover, sel, _ = text_legs(moved_out(toff, raw, t), ton, t, admitted(t, levels))
    except DiffError as e:
        bad('diff control: %s %r: the diff primitive failed: %s' % (tn, p, e))
        return
    if mover and sel:
        ok('diff control: %s %r reads mover (%s branch; SIMD FUNC(s) %s)'
           % (tn, p, diff_branch(), ' '.join(sorted(sel))))
    else:
        bad('diff control: %s %r reads NOT a mover (%s branch): the diff reads empty?' % (tn, p, diff_branch()))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pcrec', required=True)
    ap.add_argument('--levels', required=True, help='the simd_levels binary')
    ap.add_argument('--harness', help='the pcrec-harness binary (the span pins\' k source)')
    ap.add_argument('--trace', help='the harness build linked against the traced kit')
    ap.add_argument('--every', type=int, default=1)
    ap.add_argument('--jobs', type=int, default=4)
    ap.add_argument('--diff-control', action='store_true',
                    help='run only the diff primitive\'s standing control (DIFF_CONTROL) and stop')
    a = ap.parse_args()
    if not a.diff_control and not (a.harness and a.trace):
        ap.error('--harness and --trace are required (all but --diff-control)')
    passed, failed = [0], []

    def ok(msg=None):
        passed[0] += 1
        if msg:
            print('PASS: ' + msg)

    def bad(msg):
        failed.append(msg)
        print('FAIL: ' + msg)

    levels, alltargets = read_table(a.levels)
    print('levels: %s' % ', '.join('%s (%s, vw %s, needs %s)' % (l['stamp'], l['family'], l['vw'], l['needs'])
                                   for l in levels))
    if len(levels) >= LEVELS_FLOOR:
        ok('mf_levels(): %d levels (floor %d)' % (len(levels), LEVELS_FLOOR))
    else:
        bad('mf_levels(): %d levels < floor %d' % (len(levels), LEVELS_FLOOR))
    # rule 7: every stamp a token and distinct (the stamp regexes rely on it)
    st_all = [l['stamp'] for l in levels]
    if all(STAMP_TOKEN.match(x) for x in st_all) and len(set(st_all)) == len(st_all):
        ok('level stamps %s: tokens, distinct' % ' '.join(st_all))
    else:
        bad('level stamps %r: not every one a distinct [a-z0-9]+ token' % st_all)
    set_stamps(levels)
    global WV_INSN
    WV_INSN = wv_row_insn()
    if len(WV_INSN) >= 3 and all(WV_INSN.values()):
        ok('formlevels.def: %d walk rows with an insn column (floor 3)' % len(WV_INSN))
    else:
        bad('formlevels.def: walk rows read %r, floor 3 with an insn column each' % WV_INSN)
    targets = [t for t in alltargets if t['family'] != '-' and admitted(t, levels)]
    print('targets: %s' % ', '.join('%s (admits %s; needs %r; %s)'
                                    % (t['name'], '+'.join(l['stamp'] for l in admitted(t, levels)), t['needs'],
                                       'region' if has_region(t) else 'no region')
                                    for t in targets))
    if len(targets) >= TARGETS_FLOOR:
        ok('targets with a level: %d (floor %d)' % (len(targets), TARGETS_FLOOR))
    else:
        bad('targets with a level: %d < floor %d' % (len(targets), TARGETS_FLOOR))
    # THE EMPTY-REGION RULE (neon_v.md §3.8, P1-2): an empty region is legal
    # EXACTLY where the target's needs are empty, read from the dumper's needs
    # column (the independent control: never the kit's own "open is empty");
    # open and close are empty together; the guard is never empty
    for t in targets:
        why = []
        if not t['guard']:
            why.append('an empty guard text')
        if (t['open'] == '') != (t['close'] == ''):
            why.append('one of open/close empty, not both')
        if t['needs'] is None:
            why.append('the dumper printed no needs column')
        elif has_region(t) != (t['needs'] != ''):
            why.append('%s region with needs %r (an empty region is legal exactly where needs are empty)'
                       % ('a' if has_region(t) else 'an empty', t['needs']))
        if why:
            bad('target %s: %s' % (t['name'], '; '.join(why)))
        else:
            ok('target %s: %s, needs %r, guard declared' % (t['name'], 'region' if has_region(t) else 'no region',
                                                          t['needs']))
    try:
        host = host_family(a.levels)
    except SystemExit as e:
        host = None
        bad(str(e))
    print('host: %s, family %s; CC %s; nm %s; objdump %s'
          % (platform.machine(), host, os.environ.get('CC', 'gcc'), NM, OBJDUMP))
    if host is None or host not in C9_MARCH:
        bad('host machine %r: family %r has no C9_MARCH row' % (platform.machine(), host))
    # rule 8 (a): the compilers from the caller, per family
    cc_of = {'amd64': [os.environ.get('CC', 'gcc')], 'arm64': list(C9_ARM64_COMPILERS)}
    if host in cc_of:
        for c in cc_of[host]:
            r = sh([c, '--version'], 30)
            if r is None or r.returncode:
                bad('C9 compiler %s (family %s): `--version` failed (%s)'
                    % (c, host, 'timeout' if r is None else 'rc %d' % r.returncode))
            else:
                print('C9 compiler (%s): %s: %s' % (host, c, r.stdout.decode(errors='replace').split('\n')[0]))

    work = tempfile.mkdtemp(prefix='simdfloor.', dir=os.environ.get('TMPDIR'))

    def emit(p, extra, flag, d):
        os.makedirs(d, exist_ok=True)
        out = os.path.join(d, 'a.c')
        r = sh([a.pcrec, '-p', 'rx', '--features', 'all', '--warn-emit-bytes=1', flag] + extra + ['-o', out]
               + es._pattern_argv(a.pcrec, p), 60)
        # K187: a refusal is pcrec's own diagnostic; a timeout/signal/crash RAISES (reds the run)
        rc, err = (None, b'TIMEOUT') if r is None else (r.returncode, r.stderr)
        v = es.compile_verdict(rc, err)
        if v == 'failure':
            raise es.CompileFailure(es.compile_failure_text(rc, err, 'simd_floor %s %s' % (flag, p)))
        with open(os.path.join(d, 'a.note'), 'wb') as f:
            f.write(err)
        return out if v == 'ok' else None

    def note(d):
        with open(os.path.join(d, 'a.note'), encoding='utf-8', errors='surrogateescape') as f:
            return f.read()

    import compile_class_selftest   # K187: refused = pcrec's own diagnostic, a kill/timeout/crash reds
    compile_class_selftest.run(ok, bad, a.pcrec)
    compile_class_selftest.run_sweep(ok, bad)   # K187b: emit_sweep collects, never compares, reds
    diff_control(emit, work, alltargets, levels, ok, bad)
    if a.diff_control:
        subprocess.run(['rm', '-rf', work])
        print('checks passed: %d' % passed[0])
        print('checks failed: %d' % len(failed))
        return 1 if failed else 0

    corpus = es.enumerate_corpus(a.pcrec, TREE, 30)
    pats = sorted({p for _, _, p in corpus})
    pats = [p for i, p in enumerate(pats) if i % a.every == 0]
    pop = [('named:' + e[0], e[1], e[2]) for e in NAMED]
    pop += [('corpus', p, x) for p in pats for x in ([], ['--engine=vm'])]
    print('== C18/C9: %d population cells (%d corpus patterns x 2 engines, %d named) x %d targets'
          % (len(pop), len(pats), len(NAMED), len(targets)))

    def pp(path):
        r = sh([os.environ.get('CC', 'gcc'), '-E', '-P', path], 60, cwd=os.path.dirname(path))
        return r.stdout.decode('utf-8', 'surrogateescape') if r and r.returncode == 0 else None

    def one(job):
        # a diff tool failure is a FAIL of every cell of this pattern, never an empty diff
        try:
            return one_cell(job)
        except DiffError as e:
            idx, (key, p, extra) = job
            return [{'key': key, 'p': p, 'extra': extra, 'target': t['name'], 'mover': False, 'sel': {},
                     'issues': ['the diff primitive failed: %s' % e], 'tools': {}} for t in targets]

    def one_cell(job):
        idx, (key, p, extra) = job
        base = os.path.join(work, str(idx))
        off = emit(p, extra, '-fno-memfn-simd', base + '/off')
        recs = []
        if off is not None:
            toff = open(off, encoding='utf-8', errors='surrogateescape').read()
            hoff = open(off[:-1] + 'h', 'rb').read()
        for ti, t in enumerate(targets):
            rec = {'key': key, 'p': p, 'extra': extra, 'target': t['name'], 'issues': [],
                   'mover': False, 'sel': {}, 'tools': {}}
            recs.append(rec)
            d = '%s/on%d' % (base, ti)
            on = emit(p, extra, '-fmemfn-simd=' + t['name'], d)
            if off is None or on is None:
                if (off is None) != (on is None):
                    rec['issues'].append('ON and OFF disagree on refusing')
                elif note(d) != note(base + '/off'):
                    rec['issues'].append('size figure: ON and OFF refuse in different words')
                continue
            # a header line OFF also carries, moved ahead of the region, is no
            # new text: set aside for every leg; C9 compiles the artifact itself
            raw = open(on, encoding='utf-8', errors='surrogateescape').read()
            ton = moved_headers_aside(raw, toff, t)
            aside = len(raw.encode('utf-8', 'surrogateescape')) - len(ton.encode('utf-8', 'surrogateescape'))
            # and the OFF copies of a header ON moved out of its region (a
            # compound part's own lines, F1) set aside on OFF's side
            toffm = moved_out(toff, raw, t)
            if open(on[:-1] + 'h', 'rb').read() != hoff:
                rec['issues'].append('the .h moved under -fmemfn-simd (scaffolding in the header?)')
            adm = admitted(t, levels)
            mover, sel, issues = text_legs(toffm, ton, t, adm, aside)
            rec['issues'] += issues
            rec['issues'] += note_issues(note(base + '/off'), note(d), p4_bytes(toffm, ton))
            rec['mover'], rec['sel'] = mover, sel
            rec['fig'] = (1, int(bool(sel)), int(toffm != toff))
            if not mover:
                continue
            kind = next((e[4] for e in NAMED if 'named:' + e[0] == key and len(e) > 4), ())
            rec['issues'] += ['not the kind it is named for: no `#define %s`' % s for s in kind
                              if '#define %s\n' % s not in toff]
            rec['toff'], rec['ton'], rec['raw'] = toffm, ton, raw
            rec['hdr'] = hoff   # the artifact's own a.h: it #includes it
            fam = t['family']
            ncells = len(C9_MARCH.get(fam, [])) * len(cc_of.get(fam, []))
            if fam != host:
                # another family's toolchain-bound legs: SKIPPED, counted
                rec['tools'] = {'(b) skipped': 1, 'C9 skipped': ncells}
                continue
            rec['tools'] = {'(b) cells': 1, 'C9 cells': 0}
            # (b) by the preprocessor: only the floor calls change
            onpp = on[:-2] + '_pp.c'
            with open(onpp, 'w', encoding='utf-8', errors='surrogateescape') as f:
                f.write(ton)
            offpp = off
            wlw = walk_pairs(toffm, cut(ton, t))[0]
            wln = wl_pairs(toffm, cut(ton, t), wlw)[0]
            toffe, nedit = wl_off_else(toffm, wln)
            if nedit != len(wln):
                rec['issues'].append('(b) %d WL pair(s) and %d #else edit(s) of OFF' % (len(wln), nedit))
            if toffe != toff:
                offpp = off[:-2] + '_moved.c'
                with open(offpp, 'w', encoding='utf-8', errors='surrogateescape') as f:
                    f.write(toffe)
            x, y = pp(offpp), pp(onpp)
            x, y = (fig_norm(x) if x else x), (fig_norm(y) if y else y)
            if x is None or y is None:
                rec['issues'].append('(b) preprocessing failed')
            else:
                walks = walk_pairs(toffm, cut(ton, t))[0]
                rec['issues'] += pp_issues(x, y, sel, walks, walk_offdefs(toffm))
                if walks:
                    rec['pp'] = (x, y, walks)
            # C9: compile clean at every cell of the family, by each of its
            # compilers; the called helper by the symbol helper at -O0
            for cc in cc_of[fam]:
                for march in C9_MARCH[fam]:
                    cell = '%s %s' % (os.path.basename(cc), ' '.join(march) or '(no -march)')
                    rec['tools']['C9 cells'] += 1
                    r = sh([cc, '-O2', '-Wall', '-Wextra', '-Werror', '-c'] + march + ['-o', d + '/c9.o', on],
                           120, cwd=d)
                    if r is None or r.returncode:
                        err = r.stderr.decode(errors='replace') if r else ''
                        first = next((l for l in err.split('\n') if 'error' in l), err[-300:])
                        rec['issues'].append('C9 %s: does not compile -Werror: %s'
                                             % (cell, (first[-300:] if r else 'timeout')))
                        continue
                    r = sh([cc, '-O0', '-c'] + march + ['-o', d + '/c9o0.o', on], 120, cwd=d)
                    rec['issues'] += o0_compile_issues(r, sel, cell, d + '/c9o0.o', ton, fam)
                    if r is None or r.returncode:
                        continue
                    try:
                        defined = defined_syms(d + '/c9o0.o', 't')
                    except ToolError as e:
                        rec['issues'].append('C9 %s: %s' % (cell, e))
                        continue
                    inl = always_inline_sel(ton)
                    for fn, st in sorted(sel.items()):
                        if fn in inl:
                            continue
                        if '%s__%s' % (fn, st) not in defined:
                            rec['issues'].append('C9 %s: %s__%s is not defined in the -O0 object' % (cell, fn, st))
        subprocess.run(['rm', '-rf', base])
        return recs

    # the figure legs' own cells, and their controls: a figure one byte off is red
    for i, (p, extra) in enumerate(FIG_EXTRA):
        d = '%s/fig%d' % (work, i)
        off = emit(p, extra, '-fno-memfn-simd', d + '/off')
        for t in targets:
            on = emit(p, extra, '-fmemfn-simd=' + t['name'], d + '/' + t['name'])
            what = 'size figures: %s %r %s' % (t['name'], p, ' '.join(extra))
            if off is None or on is None:
                bad(what + ': refused')
                continue
            why = note_issues(note(d + '/off'), note(d + '/' + t['name']))
            with open(off, encoding='utf-8', errors='surrogateescape') as f:
                toff = f.read()
            with open(on, encoding='utf-8', errors='surrogateescape') as f:
                ton = f.read()
            if has_region(t) and moved_out(toff, ton, t) == toff:
                why.append('no header line moved: the cell does not reach its site')
            if why:
                bad('%s: %s' % (what, why[0]))
            else:
                ok(what + ': equal')
    p, extra, shorts = PART_P4
    d = '%s/part' % work
    off = emit(p, extra, '-fno-memfn-simd', d + '/off')
    for t in targets:
        on = emit(p, extra, '-fmemfn-simd=' + t['name'], d + '/' + t['name'])
        what = 'size figures: %s %r %s, a part' % (t['name'], p, ' '.join(extra))
        if off is None or on is None or t['name'] not in shorts:
            bad(what + ': refused, or a target with no measured shortfall')
            continue
        noff = note(d + '/off')
        if len(NOTE_FIG.findall(noff)) < 2:
            bad(what + ': no part note: the cell does not reach its site')
            continue
        why = note_issues(noff, note(d + '/' + t['name']), shorts[t['name']], at=0)
        if why:
            bad('%s: %s' % (what, why[0]))
        else:
            ok('%s: short by exactly %d' % (what, shorts[t['name']]))
    n1 = 'large artifact: 18967 bytes of emitted C source (17399 of code)'
    f1 = '"size cap retry, exact 1458487 > 262144"'
    for what, why in (('note', note_issues(n1, n1.replace('18967', '18966'))),
                      ('note code', note_issues(n1, n1.replace('17399', '17400'))),
                      ('note missing', note_issues(n1, '')),
                      ('retry stamp', fig_issues(f1, f1.replace('487 ', '488 '))),
                      ('cap stamp', fig_issues('emitted-size cap: 700001 bytes', 'emitted-size cap: 700002 bytes'))):
        if why:
            ok('size figure control: a %s one off is rejected' % what)
        else:
            bad('size figure control: a %s one off is NOT rejected' % what)

    stats = {t['name']: {'movers': 0, 'funcs': 0, 'levels': {}, 'fig': [0, 0, 0]} for t in targets}
    tools = {}             # family -> {'(b) cells' | 'C9 cells' | '(b) skipped' | 'C9 skipped': n}
    named_movers = set()
    span_named = {}        # (target, key) -> the vector span's selectors the witness renders
    first, first_v, first_w, first_wl = {}, {}, {}, {}
    fam_of = {t['name']: t['family'] for t in targets}
    with concurrent.futures.ThreadPoolExecutor(a.jobs) as ex:
        for recs in ex.map(one, enumerate(pop)):
            for rec in recs:
                for i in rec['issues']:
                    bad('%s %s %r %s: %s' % (rec['target'], rec['key'], rec['p'][:50], ' '.join(rec['extra']), i))
                if not rec['issues']:
                    ok()
                tf = tools.setdefault(fam_of[rec['target']], {})
                for k, v in rec.get('tools', {}).items():
                    tf[k] = tf.get(k, 0) + v
                for k, v in enumerate(rec.get('fig', ())):
                    stats[rec['target']]['fig'][k] += v
                if rec['mover']:
                    s = stats[rec['target']]
                    s['movers'] += 1
                    s['funcs'] += len(rec['sel'])
                    for st in rec['sel'].values():
                        s['levels'][st] = s['levels'].get(st, 0) + 1
                    if rec['key'].startswith('named:'):
                        named_movers.add((rec['target'], rec['key']))
                        if rec['key'].startswith('named:span') and 'ton' in rec:
                            # the walk's always_inline selector is no span's (R-64 U3): a
                            # witness counts its span selectors alone, and opens no row without one
                            vs = sorted(fn for fn in always_inline_sel(rec['ton']) & set(rec['sel'])
                                        if not re.search(r'_mf\d+_wv$', fn))
                            if vs:
                                span_named[(rec['target'], rec['key'])] = vs
                    # a walk mover is its own family's control host (its selector replaces
                    # no floor call, so the plain and V plants do not apply to it)
                    walky = 'ton' in rec and bool(_pair_of(rec['ton']))
                    if rec['target'] not in first and not rec['issues'] and 'ton' in rec and not walky:
                        first[rec['target']] = rec
                    if rec['target'] not in first_v and not rec['issues'] and 'ton' in rec and not walky \
                            and always_inline_sel(rec['ton']) & set(rec['sel']):
                        first_v[rec['target']] = rec
                    if rec['target'] not in first_w and not rec['issues'] and walky:
                        first_w[rec['target']] = rec
                    if rec['target'] not in first_wl and not rec['issues'] and 'ton' in rec and \
                            re.search(r'^#undef %s$' % WL_NAME, rec['ton'], re.M):
                        first_wl[rec['target']] = rec
    subprocess.run(['rm', '-rf', work])
    # the toolchain-bound population per family: the host's RUN against its
    # literal floors (K35), another family's SKIPPED and counted
    for fam in sorted(tools):
        tf = tools[fam]
        if fam == host:
            print('%s (host family): (b) %d cells run, C9 %d compile cells run (compiler x cell x mover)'
                  % (fam, tf.get('(b) cells', 0), tf.get('C9 cells', 0)))
        else:
            print('%s: SKIPPED on a %s host (another family): (b) %d cells, C9 %d compile cells, the -O0 rule '
                  'and its control' % (fam, host, tf.get('(b) skipped', 0), tf.get('C9 skipped', 0)))
    if host in TOOL_FLOORS:
        tf = tools.get(host, {})
        lows = ['%s %d < %d' % (k, tf.get(k, 0), v) for k, v in sorted(TOOL_FLOORS[host].items()) if tf.get(k, 0) < v]
        if lows:
            bad('%s (host family): toolchain-bound population dropped (K35): %s' % (host, '; '.join(lows)))
        else:
            ok('%s (host family): toolchain-bound population at or above its floors %r' % (host, TOOL_FLOORS[host]))
    na = {}
    for t in targets:
        tn = t['name']
        fam = t['family']
        s = stats[tn]
        print('%s: movers %d, SIMD FUNCs %d, selectors per level %s'
              % (tn, s['movers'], s['funcs'], ' '.join('%s=%d' % kv for kv in sorted(s['levels'].items()))))
        ff = FIG_FLOORS.get(tn, (1, 1, 1))
        what = '%s: size figures compared on %d cells, %d with a replaced call, %d with a moved header' \
               % ((tn,) + tuple(s['fig']))
        if a.every == 1 and any(x < y for x, y in zip(s['fig'], ff)):
            bad('%s: floor %r dropped (K35)' % (what, ff))
        else:
            ok('%s (floor %r)' % (what, ff))
        for e in NAMED:
            n = e[0]
            if len(e) > 3 and e[3] is not None and tn not in e[3]:
                continue
            if (tn, 'named:' + n) in named_movers:
                ok('%s: named witness %s is a mover' % (tn, n))
            else:
                bad('%s: named witness %s is NOT a mover (its bin is unreached)' % (tn, n))
        if tn not in FLOORS:
            bad('%s: a target with a level and no floor row (pin its measure)' % tn)
            continue
        fm, ff, fl = FLOORS[tn]
        lows = ['movers %d < %d' % (s['movers'], fm)] if s['movers'] < fm else []
        lows += ['SIMD FUNCs %d < %d' % (s['funcs'], ff)] if s['funcs'] < ff else []
        lows += ['%s selectors %d < %d' % (st, s['levels'].get(st, 0), v)
                 for st, v in sorted(fl.items()) if s['levels'].get(st, 0) < v]
        if lows:
            bad('%s: floor dropped (K35): %s' % (tn, '; '.join(lows)))
        else:
            ok('%s: population at or above its floors %r' % (tn, FLOORS[tn]))
        # the planted controls on this target's first clean mover
        rec = first.get(tn)
        if rec is None:
            bad('%s: no clean mover to plant the controls on' % tn)
            continue
        adm = admitted(t, levels)
        for name, leg, plant, edits_region in PLANTS:
            if edits_region and not has_region(t):
                na[tn] = na.get(tn, 0) + 1
                print('N/A: %s: control %s (it edits the region; %s declares none)' % (tn, name, tn))
                continue
            planted = plant(rec['ton'], t)
            if planted == rec['ton']:
                bad('%s: control %s did not apply' % (tn, name))
                continue
            _, _, why = text_legs(rec['toff'], planted, t, adm)
            if any(w.startswith(leg) for w in why):
                ok('%s: control %s rejected by %s' % (tn, name, leg))
            else:
                bad('%s: control %s NOT rejected by %s (%r)' % (tn, name, leg, why[:2]))
        # R-8 (a): the WL pair's clause, on this target's first clean mover holding one; as built it is
        # GREEN (that mover is clean), planted ahead of its block it must be RED by the clause's own line
        lrec = first_wl.get(tn)
        if lrec is None:
            bad('%s: no clean mover with a WL pair to plant the WL control on' % tn)
        else:
            ok('%s: the WL pair as built is admitted (%s, a clean mover)' % (tn, lrec['key']))
            for name, leg, plant in WL_PLANTS:
                ptoff, pton = plant(lrec['toff'], lrec['ton'])
                if (ptoff, pton) == (lrec['toff'], lrec['ton']):
                    bad('%s: WL control %s did not apply' % (tn, name))
                    continue
                _, _, why = text_legs(ptoff, pton, t, admitted(t, levels))
                # by the clause's OWN line: (1)'s is the pair's `#define` read as inserted text
                own = [w for w in why if leg in w and (not leg.startswith("'") or
                                                       w.startswith("guard lint: '#define ") and '_WL(' in w)]
                if own:
                    ok('%s: WL control %s rejected by %s' % (tn, name, leg))
                else:
                    bad('%s: WL control %s NOT rejected by %s (%r)' % (tn, name, leg, why[:2]))
        wrec = first_w.get(tn)
        if wrec is None:
            bad('%s: no clean walk mover to plant the walk controls on' % tn)
        else:
            for name, leg, plant in W_PLANTS:
                ptoff, pton = plant(wrec['toff'], wrec['ton'])
                if (ptoff, pton) == (wrec['toff'], wrec['ton']):
                    bad('%s: walk control %s did not apply' % (tn, name))
                    continue
                _, _, why = text_legs(ptoff, pton, t, adm)
                if any(w.startswith(leg) for w in why):
                    ok('%s: walk control %s rejected by %s' % (tn, name, leg))
                else:
                    bad('%s: walk control %s NOT rejected by %s (%r)' % (tn, name, leg, why[:2]))
            # leg (b)'s control (mech S5897 loosens the substitution): the preprocessed ON
            # walk line edited by hand, the call plus one other token
            if 'pp' in wrec:
                x, y, walks = wrec['pp']
                st = sorted(walks.values())[0]
                call = re.search(r'\b(%sc = %swv\([^;]*\);)' % (re.escape(st), re.escape(st)), y)
                if not call:
                    bad('%s: walk (b) control did not apply (no walk call in the preprocessed ON text)' % tn)
                else:
                    y2 = y[:call.end()] + ' %sc += 0;' % st + y[call.end():]
                    why = pp_issues(x, y2, wrec['sel'], walks, walk_offdefs(wrec['toff']))
                    if why and why[0].startswith('(b)'):
                        ok('%s: walk control "the call plus one other token" rejected by (b)' % tn)
                    else:
                        bad('%s: walk control "the call plus one other token" NOT rejected by (b)' % tn)
            elif fam == host:
                bad('%s: the walk mover carries no preprocessed pair for the (b) control' % tn)
        vrec = first_v.get(tn)
        if vrec is None:
            if V_CONTROL_TARGETS.get(fam) == tn:
                bad('%s: no clean vector span mover to plant the V controls on' % tn)
            continue
        for name, leg, plant in V_PLANTS:
            planted = plant(vrec['ton'], t)
            if planted == vrec['ton']:
                bad('%s: control %s did not apply' % (tn, name))
                continue
            _, _, why = text_legs(vrec['toff'], planted, t, adm)
            if any(w.startswith(leg) for w in why):
                ok('%s: control %s rejected by %s' % (tn, name, leg))
            else:
                bad('%s: control %s NOT rejected by %s (%r)' % (tn, name, leg, why[:2]))
        # CHECKS-1: the -O0 rule alone rejects a selector that does not reach its
        # vector helper (per family; the compile is the host family's only)
        name, plant, standin = V_O0_CONTROL[fam]
        planted = plant(vrec['raw'])
        planted_ton = plant(vrec['ton'])
        if planted == vrec['raw'] or planted_ton == vrec['ton']:
            bad('%s: control %s did not apply' % (tn, name))
        elif text_legs(vrec['toff'], planted_ton, t, adm)[2]:
            bad('%s: control %s is seen by the text legs (%r)'
                % (tn, name, text_legs(vrec['toff'], planted_ton, t, adm)[2][:2]))
        else:
            ok('%s: control %s is invisible to the text legs' % (tn, name))
            if fam != host:
                print('SKIPPED: %s: control %s at -O0 (family %s, host %s)' % (tn, name, fam, host))
            for cc in (cc_of[fam] if fam == host else []):
                cd = tempfile.mkdtemp(prefix='o0ctl.', dir=os.environ.get('TMPDIR'))
                with open(cd + '/a.c', 'w', encoding='utf-8', errors='surrogateescape') as f:
                    f.write(planted)
                with open(cd + '/a.h', 'wb') as f:
                    f.write(vrec['hdr'])
                inc = []
                if standin:
                    with open(cd + '/standin.h', 'w') as f:
                        f.write(standin)
                    inc = ['-include', cd + '/standin.h']
                cell = '%s -march=%s' % (os.path.basename(cc), tn)
                r = sh([cc, '-O0', '-c', '-march=' + tn] + inc + ['-o', cd + '/a.o', cd + '/a.c'], 120, cwd=cd)
                if r is None or r.returncode:
                    bad('%s: control %s did not compile at -O0 (%s)' % (tn, name, cell))
                else:
                    why = o0_inline_issues(planted, vrec['sel'], cd + '/a.o', cell, fam)
                    insn = LEVEL_INSN[fam][0]
                    # the RIGHT reason: a defined caller that holds no level
                    # instruction, and nothing else (not "no defined function calls")
                    right = [w for w in why if ' -O0: ' in w and w.endswith('holds no %s' % insn)]
                    if right and len(right) == len(why):
                        ok('%s: control %s rejected by the -O0 rule alone (%s: %s)' % (tn, name, cell, right[0]))
                    else:
                        bad('%s: control %s NOT rejected by the -O0 rule for the right reason (%s: %r)'
                            % (tn, name, cell, why[:2]))
                subprocess.run(['rm', '-rf', cd])
        # CHECKS-2: a failed or timed-out -O0 compile is an issue for every selector, V included
        for what, fake in (('failed', types.SimpleNamespace(returncode=1, stderr=b'x')), ('timed-out', None)):
            why = o0_compile_issues(fake, vrec['sel'], tn, '/nonexistent.o', vrec['ton'], fam)
            miss = [fn for fn in sorted(vrec['sel']) if not any(': %s: ' % fn in w for w in why)]
            if miss or not why:
                bad('%s: a %s -O0 compile leaves selector(s) %s without an issue' % (tn, what, miss))
            else:
                ok('%s: a %s -O0 compile is an issue for each of %d selector(s)' % (tn, what, len(vrec['sel'])))
    # the walk's per-writer -O0 control (above WV_O0_WITNESS), the host family's cells run
    for good, line in wv_o0_controls(a.pcrec, host, cc_of, os.environ.get('TMPDIR') or tempfile.gettempdir()):
        if good is None:
            print(line)
        elif good:
            ok(line)
        else:
            bad(line)
    if na:
        print('N/A controls (region plants at a region-less target): %s'
              % ', '.join('%s %d' % kv for kv in sorted(na.items())))
    # R-47 U4 / NEON V N2: the vector span's NAMED witnesses carry one `vs0` selector
    # each at their family's span target, and SPAN_NAMED_FLOOR span SIMD FUNCs in all
    # there (the literal floor, written before the build)
    for tn in sorted({t for t, _ in span_named} | (set(SPAN_NAMED_FLOOR) & {t['name'] for t in targets})):
        # the witnesses NAMED at tn only (every witness runs at every target; the
        # amd64 ones render at armv8-a too, and the armv8-a one at x86-64-v3)
        named_at = {'named:' + e[0] for e in NAMED if len(e) > 3 and e[3] is not None and tn in e[3]}
        got = {k: v for (t, k), v in span_named.items() if t == tn and k in named_at}
        funcs = sum(len(v) for v in got.values())
        floor = SPAN_NAMED_FLOOR.get(tn)
        odd = [k for k, v in sorted(got.items()) if len(v) != 1 or not re.search(r'_mf\d+_vs0$', v[0])]
        if floor is None:
            bad('%s: span witnesses with no SPAN_NAMED_FLOOR row: %r' % (tn, sorted(got)))
        elif odd or funcs < floor:
            bad('%s: the span witnesses hold %d span SIMD FUNCs (floor %d); not one `vs0` selector: %r'
                % (tn, funcs, floor, odd))
        else:
            ok('%s: the %d span witness(es) render %d span SIMD FUNCs, one `vs0` selector each (floor %d)'
               % (tn, len(got), funcs, floor))
    # R-47 U4: the T-table pin cells and SPAN-SEED's V-site census (tests/memfn/span_pins.py)
    span_pins.run(a.pcrec, a.harness, a.trace, ok, bad, a.jobs, levels=a.levels)
    if diff_branch() == 'compare':
        # r214 N0-6's one-off (PCREC_DIFF_BRANCH=compare, a box with GNU diff): every diff
        # this run made, by GNU diff and by the git branch, the ordered records compared
        import target_text
        c = target_text.COMPARE
        for x, y, g, gt in c['differ'][:5]:
            print('DIFFER: %d GNU records vs %d git records; first difference at record %d'
                  % (len(g), len(gt), next((i for i, (u, v) in enumerate(zip(g, gt)) if u != v), min(len(g), len(gt)))))
        (ok if c['calls'] and not c['differ'] else bad)(
            'diff branches compared: %d calls, %d with different records' % (c['calls'], len(c['differ'])))
    print('checks passed: %d' % passed[0])
    print('checks failed: %d' % len(failed))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())

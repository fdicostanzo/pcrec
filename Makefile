# pcrec — GNU make build (see docs/dev/decisions.md D2).
# Targets: all (default), test, strict, ubsan, asan, lint, alloc, mech, bench, fuzz, clean.

# `CC ?= gcc` DOES NOT WORK: GNU make predefines CC itself (as `cc`), so `?=`
# only assigns when a variable is UNSET and CC never is -- this fallback has
# never once fired. `origin` distinguishes make's own built-in default from a
# caller's explicit `make CC=...`/`CC=... make`, so only the former is
# overridden here; do not "simplify" this back to `?=`. See [CC-ORIGIN],
# docs/dev/plan.md, and studies/cls_tree_study/Makefile's own copy of this
# comment for the defect's history (found live three times: santriage's
# scripts/battery.sh, clstudy's `make discover`, tt4m2's smoke pool).
ifeq ($(origin CC),default)
CC := gcc
endif
# PCREC_TMPDIR: the one temporary-file root (scripts/tmpdir.sh owns the
# default, /var/tmp/pcrec-<user>; /tmp is a small RAM tmpfs here). TMPDIR is
# forced to it for every recipe: a caller's TMPDIR=/tmp must not win, the
# override is PCREC_TMPDIR. Created on first use (mode 0700).
PCREC_TMPDIR := $(shell sh $(dir $(abspath $(lastword $(MAKEFILE_LIST))))scripts/tmpdir.sh --print)
export PCREC_TMPDIR
TMPDIR := $(PCREC_TMPDIR)
export TMPDIR

CFLAGS  ?= -O2 -g
WARN     = -Wall -Wextra
ALLFLAGS = $(CFLAGS) $(WARN) -std=gnu11 -Ilib -Isrc

# BUILD_DIR (SAN-1): parameterizes every build output location so the
# sanitizer targets below can build a SEPARATE tree (build-ubsan/,
# build-asan/) without ever touching build/ — a stranger's plain `make`
# after `make ubsan` must still see a correct, unpolluted build/. Defaults to
# `build`, so nothing about plain `make`/`make test` changes.
BUILD_DIR ?= build

# LINTGEN (SAN-1, Frank directive 2026-08-13): opt-in "2-fer" that rides
# `make test`'s EXISTING generated-matcher compile pass (the GENCFLAGS hook)
# with gcc -fanalyzer, instead of requiring a separate lint-only run over
# generated code. `make test LINTGEN=1` — default unset/0 leaves plain
# `make test` byte-for-byte unchanged (verified: see docs/testing.md). The
# scripts that compile generated matchers (tests/harness, tests/cli,
# tests/codegen, tests/registry/run_pc4.sh) each read $LINTGEN themselves and
# append -fanalyzer to their own GENCFLAGS default or override, the same way
# they already read $GENCFLAGS — `export` here is what makes the value
# reach those child processes from a `make test LINTGEN=1` command line.
LINTGEN ?= 0
export LINTGEN

# CLANGGEN ([CC-CLANG], 2026-08-31): the SAME opt-in shape as LINTGEN above,
# one compiler over — rides `make test`'s EXISTING generated-matcher compile
# pass with clang as the COMPILEE AXIS instead of gcc, instead of requiring a
# separate clang-only run over generated code. `make test CLANGGEN=1` —
# default unset/0 leaves plain `make test` byte-for-byte unchanged (nobody's
# CC changes). gcc stays the target compiler (D2): this axis answers "does
# the SAME emitted artifact also compile under a second, independent
# toolchain", it never builds pcrec itself with clang (that survey is
# `make CC=clang`, a one-time compiler-axis check, not this flag's job — see
# docs/testing.md "Sanitizer + lint battery"). The scripts that compile
# generated matchers (tests/harness, tests/cli, tests/codegen,
# tests/registry/run_pc4.sh) each read $CLANGGEN themselves and default their
# own $CC to clang when the caller left CC unset — an explicit CC always
# wins, the same precedence LINTGEN's GENCFLAGS append has no need of since
# it only ever appends. `export` here is what makes the value reach those
# child processes from a `make test CLANGGEN=1` command line.
CLANGGEN ?= 0
export CLANGGEN

# CCACHE ([TT-3], Frank chartered 2026-08-21) — opt-in compile caching for
# BOTH compile paths: this file's own tree-build compiles below, and the
# GENCFLAGS generated-artifact compiles every test suite runs through
# tests/lib/gen_timeout.sh's gen_cc. Wiring is PATH MASQUERADE — the shape
# already validated in the union battery (build/battery_union2.log, "ccache
# via PATH masquerade"): when CCACHE=1, ccache's own compiler-name symlink
# directory is prepended to PATH, so every `gcc` invocation anywhere in this
# process tree (this Makefile's recipes, recursive $(MAKE) calls, and every
# test script's child processes, since PATH is inherited) resolves to ccache
# transparently. CC itself stays the single word "gcc", NEVER "ccache gcc" —
# that shape broke `env`'s word-splitting in UBSAN_ENV/ASAN_ENV below the
# first time it was tried (docs/dev/dev_journal.md, 2026-08-21: unquoted
# CC=$(CC) inside an `env VAR=... VAR=...` recipe treats the second word of
# a spaced value as env's OWN command).
#
# gen_cc's own compile+link SPLIT (tests/lib/gen_timeout.sh, the fix for the
# ~10%-cacheable measurement — ccache cannot cache a combined compile-and-
# link invocation) is gated on this same CCACHE var, exported below exactly
# like LINTGEN above.
#
# Default 0: a plain `make`/`make test` prepends nothing to PATH, exports
# CCACHE=0, and gen_cc's split never activates — byte-for-byte the same
# compiler commands as before this row (measured, not assumed: see
# docs/testing.md's ccache section for the command-line diff).
CCACHE          ?= 0
CCACHE_MASQ_DIR ?= /usr/lib/ccache
CCACHE_DIR      ?= $(CURDIR)/build-ccache
ifeq ($(CCACHE),1)
ifeq ($(wildcard $(CCACHE_MASQ_DIR)/gcc),)
$(warning CCACHE=1 requested but $(CCACHE_MASQ_DIR)/gcc is missing — ccache's \
  masquerade symlinks are not installed at that path, so compiles will run \
  uncached; falling back to CCACHE=0. See docs/testing.md's ccache section.)
override CCACHE := 0
else
export PATH := $(CCACHE_MASQ_DIR):$(PATH)
export CCACHE_DIR
# NOHASHDIR + BASEDIR: this file's own tree-build compiles (the pattern
# rule below) never go through tests/lib/gen_timeout.sh, which sets these
# for every generated-code compile — so mech's per-sabotage rebuild (a
# FRESH `git archive HEAD` tree per sabotage, most of whose source files
# are byte-identical across sabotages) needs them set here too, or a
# cross-tree hit is blocked the same way a cross-case one was (measured:
# CFLAGS defaults to -g, and ccache's hash_dir folds the CWD into the hash
# for correct debug-info paths — probed 2026-08-21, see gen_timeout.sh).
export CCACHE_NOHASHDIR := 1
export CCACHE_BASEDIR   := $(CURDIR)
endif
endif
export CCACHE

LIBSRCS := $(wildcard src/core/*.c) $(wildcard src/parse/*.c) \
           $(wildcard src/ir/*.c) $(wildcard src/facts/*.c) \
           $(wildcard src/opt/*.c) \
           $(wildcard src/gen/*.c) $(wildcard src/enc/*.c) \
           $(wildcard src/dump/*.c)
LIBOBJS := $(patsubst src/%.c,$(BUILD_DIR)/obj/%.o,$(LIBSRCS))

# [MEMFN] R4a: pcrec-memory-functions, the in-tree search-code kit (memfn/,
# D146/D147; memfn/CLAUDE.md). libpcrec.a LINKS the kit, so its objects join
# the archive, but the kit is compiled with KITFLAGS, which carry NO -Ilib or
# -Isrc: the kit includes nothing from pcrec, and a kit file that tried would
# not compile (the boundary held by the build, not by a reviewer). pcrec's
# sources reach the kit only through memfn/include/memfn.h. Every external
# kit symbol is `pcrec_mf_*` (MF_NS), held by C15 (tests/memfn/). Generated
# artifacts never link the kit: what reaches them is text.
# tests/lib/lib_srcs.sh is the ONE list of the library's sources for the
# test scripts that build a compiler from source; it reads the same two
# directories as LIBSRCS and KITSRCS.
KITSRCS  := $(wildcard memfn/src/*.c)
KITOBJS  := $(patsubst memfn/src/%.c,$(BUILD_DIR)/obj/memfn/%.o,$(KITSRCS))
# levels.def/targets.def/targets_c.def joined at unit U2 (lane u2): fields.def
# includes levels.def, so a levels or target row edit rebuilt NOTHING before
# (a hand plant of levels.def read a stale build)
KITHDRS  := memfn/include/memfn.h memfn/src/kit.h memfn/src/window.h memfn/src/options.def memfn/src/fields.def \
            memfn/src/plan_cost.def memfn/src/levels.def memfn/src/levels_c.def memfn/src/formlevels.def \
            memfn/src/targets.def memfn/src/targets_c.def
KITFLAGS  = $(CFLAGS) $(WARN) -std=gnu11

# [INLINE-C] stage 3: shared/, the dependency-free LEAF sources compiled
# separately into each binary that needs them (shared/CLAUDE.md;
# inline_c.md §5.5's one SHA-256): libpcrec takes their objects, and
# pcrec-analyze compiles the same .c into itself, so neither binary links
# the other. A leaf includes nothing of pcrec's, so KITFLAGS' no -Ilib
# -Isrc set is its flag set too.
SHAREDSRCS := $(wildcard shared/*.c)
SHAREDOBJS := $(patsubst shared/%.c,$(BUILD_DIR)/obj/shared/%.o,$(SHAREDSRCS))

all: $(BUILD_DIR)/pcrec $(BUILD_DIR)/libpcrec.a $(BUILD_DIR)/pcrec-analyze $(BUILD_DIR)/pcrec-harness \
     $(BUILD_DIR)/targets.check

# [XARCH-DEV] unit K0 (R-36): THE KIT'S TARGET TABLE CHECK
# (memfn/tests/check_targets.sh, its header; target_seam_units.md §5) runs at
# `make`, against gcc's own `-march`. A mismatch WARNS and does not stop the
# build (R5-Q1: a newer gcc's -march definition must not break a stranger's
# `make`); `make strict` and `make test-memfn-targets` fail on it. The compiler is the
# caller's CC (TARGETS_GCC, neon_v.md §8.4 rule 8: the Mac's house build is
# CC=gcc-16, its bare `gcc` Apple clang); the stamp depends on every input the
# check reads (the level and include tables, the library and both G2
# generators the needs-suffice cell renders, with the headers they compile
# against), so a plain `make` never keeps a stale verdict. `make strict` runs
# the check live against $(BUILD_DIR)/libpcrec.a and writes nothing, so it
# first REFUSES a stale library or stamp (`make -q`): after a merge that added
# a level it read the old library's levels and printed a false MISMATCH until a
# plain `make` rebuilt (NEON V N3; memfn/docs/journal.md, 2026-12-11).
$(BUILD_DIR)/targets.check: memfn/src/targets.def memfn/src/targets_c.def memfn/src/levels.def \
		memfn/src/includes_c.def memfn/tests/check_targets.sh $(BUILD_DIR)/libpcrec.a \
		memfn/tests/g2/g2_simd_gen.c memfn/tests/g2/g2_vspan_gen.c \
		memfn/include/memfn.h memfn/tests/g2/g2_simd.h
	@mkdir -p $(dir $@)
	@TARGETS_GCC="$(CC)" LIBPCREC="$(BUILD_DIR)/libpcrec.a" bash memfn/tests/check_targets.sh $@ >/dev/null; rc=$$?; \
	 if [ $$rc -ne 0 ]; then echo "WARNING: the kit's target table check did not pass (rc=$$rc):" >&2; cat $@ >&2; fi

# src/parse/cls_bits.inc joined the prerequisites at MOD-0.3e, found the
# hard way: a PC-4 bitmap sabotage produced ZERO disagreements because the
# edited .inc never entered the binary — hand-maintained header deps must
# grow with every new include, or a regenerated table (a libpcre2 version
# bump is a re-measurement event, D26) silently ships stale.
#
# src/core/limits.def joined at [OPT-EDGE] STEP 1.1, the same way: limits.h
# was a prerequisite but the X-macro TABLE it includes was not, so editing a
# limit rebuilt NOTHING -- `touch src/core/limits.def && make` answered
# "Nothing to be done", and a new row was absent from `--list-limits` until a
# `make clean`. Exactly the [MOD-0.3e] shape one file deeper.
# src/core/limits.def joined at [CC-DIFF] STEP 2 (2026-09-04, lane ccd2), and
# it is THE SAME DEFECT A SECOND TIME — the warning directly above it is the
# one that was not heeded when [LIM-1] introduced the file. limits.def is
# `#include`d by nine translation units (limits.h, internal.h, emit_vm.c,
# limits_dump.c and five module files), and NONE of them was rebuilt when it
# changed: `touch src/core/limits.def && make` printed "Nothing to be done".
# FOUND THE SAME WAY, and it is worth recording because it is how the class
# always shows up: this lane edited VM_INLINE_CHAIN_MAX_BYTES from 20,000 to
# 4,096, saw the EMITTER honour 4,096 (its own .c had changed too, so it was
# recompiled) and `pcrec --list-limits` still report 20,000 — one binary
# carrying two values of one constant. A lane that changed only a limit and
# then ran `make test` would have tested the OLD number and read green.
# src/parse/ucd_tables.inc (then uprops_tables.inc) joined at [M5.0] stage 3, AND IT IS THE SAME
# DEFECT A THIRD TIME — caught the same way, within minutes of the table
# growing a row: `\p{Lc}` was added to the generated .inc, `make` printed a
# clean build, and `pcrec --features unicode-props '\p{Lc}'` still answered
# "not implemented yet", because nothing had recompiled mod_uprops.c. The two
# warnings above were both written after the same discovery and neither
# prevented it, which is the argument for the `gen-tables` rule below being a
# LIST rather than another hand-maintained line: a fourth generated table will
# join `GEN_TABLES` and this prerequisite in one edit.
# src/parse/rxt_schema.def joined at [DD-13b.W23.1], WITH the file rather
# than after it — the fourth instance of the class above, forestalled rather
# than found: it is a `.def` X-macro table `#include`d by two translation
# units (rxt_schema.c and schema_dump.c), so without this line editing a
# schema row would rebuild nothing and `--list-schema` would print the old
# table while the parser enforced it (the shape ccd2_report.md §6b names,
# one binary carrying two values of one fact). It is NOT in GEN_TABLES:
# that list is for tables a `generate.py` DERIVES from a vendored data
# source, and this one is hand-authored design.
# src/core/axes.def joined at [REVW.4] wave 4 (D111), WITH the file, for the
# same reason rxt_schema.def did — it is a `.def` X-macro table `#include`d by
# two translation units (cli/main.c and src/dump/axes_dump.c), so without this
# line editing an axis row would rebuild nothing and `--list-axes` would
# advertise a spelling the parser no longer accepts. It is NOT in GEN_TABLES,
# for rxt_schema.def's reason: hand-authored design, not a vendored source.
# src/facts/facts.h and src/facts/facts_derive.h joined at [PATFACTS] step
# 3.0a WITH the files, the class above forestalled a sixth time (facts.def,
# the X-macro table, joined at 3.0 with the file): facts.h is
# included by core/internal.h (so by every translation unit), and
# facts_derive.h by the fact owners. src/core/findings.h joined at [FINDINGS]
# B1 WITH the file, for the same reason: the rate seam's header, included by
# the derived facts, the offset-k selection and G1. src/core/ksrc.h joined at
# [KNOW-SRC] K0 WITH the file: findings.h includes it. src/core/ctxfn.def
# joined at [DD-11.5] P2a WITH the file: core/internal.h includes it (the
# A_CTX truth table), so every translation unit reads it; src/core/kindrow.def
# joined at [INLINE-C] 1a the same way (the per-kind attribute row).
# src/parse/codelang.def joined at [INLINE-C] stage 2 WITH the file: the
# embedded-code language table, an X-macro `#include`d by registry.c,
# scans.c and mod_code.c (one language row, three projections).
# src/facts/walk_arms.def joined at span_arms E1 (lane sae1) WITH the file:
# facts.h includes it (the walk's restored-arm rows).
# src/core/harness_levers.def joined at [CHECKERS] U2e-2 R3 (lane u2e2b1) WITH
# the file: core/internal.h includes it (the lever ids).
# src/core/raise_only.def joined at RAISE-ONLY-FAMILY (lane u3s3fix, r197 F1b)
# WITH the file: limits.c, compile.c and cli/main.c expand its rows.
# shared/ks_name.h joined at K230 (lane anafix2) WITH the file: ksrc.h includes it.
# src/facts/startanch.h joined at RM-3 (lane caretrm) WITH the file: facts_derive.h
# and the compound driver include it.
# shared/message_fit.h: the files that write a refusal include it.
# src/opt/scan_choice.h joined at RM-1 (lane caretrm) WITH the file: the driver
# and the table's own file include it.
FACTS_HDRS := src/facts/facts.h src/facts/facts_derive.h src/facts/facts.def \
              src/facts/walk_arms.def src/facts/desc.h src/facts/nfa_width.h \
              src/facts/startanch.h \
              src/opt/scan_choice.h \
              src/core/findings.h src/core/ksrc.h src/core/ctxfn.def \
              src/core/kindrow.def src/parse/codelang.def \
              src/core/harness_levers.def src/core/raise_only.def \
              shared/ks_name.h shared/message_fit.h
GEN_TABLES := src/parse/ucd_tables.inc src/core/fold_tables.inc \
              src/enc/utf8_fold_pairs.inc

$(BUILD_DIR)/obj/%.o: src/%.c src/core/internal.h src/core/ksrc.h src/core/ks_measures.h src/core/limits.h src/core/limits.def src/core/axes.def src/parse/rxt_schema.def $(FACTS_HDRS) lib/pcrec.h src/parse/cls_bits.inc $(GEN_TABLES)
	@mkdir -p $(dir $@)
	$(CC) $(ALLFLAGS) -c -o $@ $<

$(BUILD_DIR)/obj/memfn/%.o: memfn/src/%.c $(KITHDRS)
	@mkdir -p $(dir $@)
	$(CC) $(KITFLAGS) -c -o $@ $<
# [XARCH-DEV] K0: the target table's rows, read by its one translation unit.
$(BUILD_DIR)/obj/memfn/targets.o: memfn/src/targets.def memfn/src/targets_c.def

$(BUILD_DIR)/obj/shared/%.o: shared/%.c shared/%.h
	@mkdir -p $(dir $@)
	$(CC) $(KITFLAGS) -c -o $@ $<

# The pcrec translation units that include the kit's header: the
# `--list-axes` dump's `memfn` section (mf_options()), and [MEMFN] R4c's
# site layer (src/gen/memfn_sites.h, with DELEG_SITES' memfn_sites.def)
# with the emitters and the stamp pass that describe sites through it.
# emit_vm.c is one (VMRUN since M1b, VMSPAN since R4h): its omission here
# left it compiled against a stale memfn.h after M7 prep grew mf_hooks
# (`*** stack smashing detected ***` on every backreference compile).
# known.c is one too (Z2's cover site, through src/gen/known.h): its omission
# left it compiled against a stale memfn.h after D172 grew mf_pred, and every
# `--harness=kit-proof` compile declined `cover` in an incremental build only
# (lane wsc3, 2026-10-22).
$(BUILD_DIR)/obj/dump/axes_dump.o $(BUILD_DIR)/obj/dump/cpu_targets_dump.o \
$(BUILD_DIR)/obj/gen/memfn_targets.o: memfn/include/memfn.h
$(BUILD_DIR)/obj/gen/emit_dfa.o $(BUILD_DIR)/obj/gen/emit_vm.o \
$(BUILD_DIR)/obj/gen/vm_stmt.o \
$(BUILD_DIR)/obj/gen/memfn_sites.o $(BUILD_DIR)/obj/gen/known.o \
$(BUILD_DIR)/obj/gen/memfn_stamps.o: memfn/include/memfn.h \
    src/gen/memfn_sites.h src/gen/memfn_sites.def src/gen/known.h
# [INLINE-C] 1b the call-site code table's header, read by both of its
# producers (the compound's controller and the VM's callout site).
$(BUILD_DIR)/obj/gen/callsite_rows.o $(BUILD_DIR)/obj/gen/emit_compound.o \
$(BUILD_DIR)/obj/gen/emit_vm.o $(BUILD_DIR)/obj/gen/vm_stmt.o: src/gen/callsite_rows.h
# [VMREC] (a) the VM body's record module: its header is read by its two
# translation units (the emitter that builds the records, the module that
# renders them), and it includes the class kit's header for a CLS piece.
$(BUILD_DIR)/obj/gen/emit_vm.o $(BUILD_DIR)/obj/gen/vm_stmt.o: \
    src/gen/vm_stmt.h src/gen/clskit.h

# [M5.0 stage 3] THE DERIVATION STEP, NAMED IN ITS GENERAL FORM: **a data
# source compiles to generated tables** (third_party/README.md; Frank's
# extension to the ASK 2 ruling, utf8_design.md §3.3.2). The rule iterates
# `third_party/*/generate.py` and mentions no source by name, so a second
# vendored source is a directory and nothing else — a rule spelled
# `ucd_to_intervals` would have to be renamed the day one arrives, which is
# the re-plumbing that ruling exists to prevent.
#
# The generated files are COMMITTED (src/parse/cls_bits.inc's precedent), so
# this target is for regenerating after a source bump, never a build step a
# stranger's `make` depends on — a clone with no python3 still builds. What
# `make test` runs is each generator's `--check` mode, inside
# tests/uprops/run_uprops_tests.sh (the UCD tables) and tests/findings/ §12
# (the shipped analyses), which fail if a committed table has drifted from
# what its source produces.
#
# [FINDINGS] B5: a generator may write a shipped ANALYSIS,
# src/findings/<name>.rxt, rather than a C table — and that text is itself
# the source of the embedded store (FIND_INCS below). So the loop is followed
# by `gen-findings`, and `make gen-tables && git diff --exit-code` covers the
# whole chain, corpus -> bundle -> store (design §13 B5's verdict). The
# bundles are NOT in GEN_TABLES, the object prerequisite list: no object
# reads a `.rxt`; the object that reads the store, findings.o, already has
# FIND_INCS as its prerequisite, and the step from a bundle to FIND_INCS is
# this regeneration, drift-checked by tests/findings/ §2/§3 (the r2 A-6
# defect's "editing the source rebuilds nothing" cannot recur silently).
.PHONY: gen-tables
gen-tables:
	@for g in third_party/*/generate.py; do \
	    [ -e "$$g" ] || continue; \
	    echo "  gen-tables: $$g"; \
	    python3 "$$g" || exit 1; \
	done
	$(MAKE) $(KS_STORES:%=gen-%)

# [FINDINGS] B1 THE EMBEDDED FINDINGS STORE (docs/design/findings/design.md
# §8.1-§8.2, §13 B1 (3)): every src/findings/<name>.rxt, compiled in TWICE
# from the one committed text:
#   - its TEXT, by scripts/embed_text.sh (src/core/findings_store.inc) — what
#     a later listing shows and what tests/findings/ reads back and compares
#     with the source byte for byte;
#   - its PRE-PARSE, by scripts/ksgen.c's `analysis` arm running the one
#     `.rxt` reader over that text (src/core/findings_table.inc) — what a
#     compile reads. B1 measured parsing the text on every compile at ~20%
#     of a minimal compile, so the design's rule applied: a table generated
#     from the same text, with an agreement check (tests/findings/ §3), not a
#     second source.
# BOTH ARE COMMITTED, on the GEN_TABLES precedent (src/core/fold_tables.inc),
# and NOT regenerated by the ordinary build — a deviation from design §8.2
# ("never committed") that B1 measured necessary: fifteen test scripts build
# reference compilers by compiling src/ directly, and the (B) identity gate
# builds a `git archive` of src/lib/cli, so a source tree that cannot compile
# without a build step would break all of them. `make gen-findings`
# regenerates both after editing a bundle; tests/findings/ §2/§3 are the drift
# checks (a stale text or table is red). ksgen links a STAGE-0 library whose
# findings.o is built with PCREC_FIND_STAGE0 (an empty table), because the
# real one includes ksgen's output.
#
# [KNOW-SRC] K2 (docs/design/measure_sets.md rev 3 §9.2 part 4, §9.7): ONE
# static-pattern rule, `gen-<store>`, for every knowledge kind with a store.
# The stem is the STORE's name (`findings` today; `measures` at M0, design
# §2.3's `make gen-measures`) and KS_KIND_<store>, KS_SRCS_<store>,
# KS_TEXT_<store> and KS_TABLE_<store> are its row: the kind ksgen is run
# for, the committed source texts, and the two generated `.inc` files.
FIND_STORE_SRCS := $(sort $(wildcard src/findings/*.rxt))
FIND_INCS       := src/core/findings_store.inc src/core/findings_table.inc
FIND_STAGE0     := $(BUILD_DIR)/gen/stage0
# [MEASURE-SET] M0 adds the `measures` row (docs/design/measure_sets.md §2.3,
# `make gen-measures`): every committed measure_store/<id>/<rev>/set.tsv, plus
# the DEFAULTS file the pre-parse's default table is written from (the text
# step skips it: only the sets are embedded as text). KS_ENV_<store> is the
# text step's environment (scripts/embed_text.sh's per-kind spelling).
# THE MEASURES EMBED IS CELL-LESS (span_cards.md §3.8, R-35 (d); measures.md
# §8¶2): its TEXT is not the committed file's bytes but the committed file
# with the data rows of section `cells` dropped (its `#section cells` line and
# column header kept, so the text is a loadable set with the same digest).
# The STRIP step writes those copies to $(MEAS_STRIP_DIR)/<id>/<rev>/set.tsv
# (the path shape embed_text.sh names a set by), and embed_text.sh embeds
# them unmodified; ksgen reads the committed files, writes the pre-parse with
# an empty cells table and records each file's cell count (`file_cells`).
# tests/knowledge/ compares the embedded text, and this rule's own output
# (`make meas-strip MEAS_STRIP_DIR=...`), with its own strip of each file.
MEAS_STORE_SRCS := $(sort $(wildcard measure_store/*/*/set.tsv))
MEAS_STRIP_DIR  := $(BUILD_DIR)/gen/meas
MEAS_STRIPPED   := $(MEAS_STORE_SRCS:measure_store/%=$(MEAS_STRIP_DIR)/%)
MEAS_INCS       := src/core/measures_store.inc src/core/measures_table.inc
KS_STORES             := findings measures
KS_KIND_findings      := analysis
KS_SRCS_findings      := $(FIND_STORE_SRCS)
KS_TEXTSRCS_findings  := $(FIND_STORE_SRCS)
KS_TEXT_findings      := src/core/findings_store.inc
KS_TABLE_findings     := src/core/findings_table.inc
KS_ENV_findings       :=
KS_KIND_measures      := measures
KS_SRCS_measures      := measure_store/DEFAULTS $(MEAS_STORE_SRCS)
KS_TEXTSRCS_measures  := $(MEAS_STRIPPED)
KS_TEXT_measures      := src/core/measures_store.inc
KS_TABLE_measures     := src/core/measures_table.inc
KS_ENV_measures       := EMBED_KIND=measures
$(BUILD_DIR)/obj/core/findings.o: $(FIND_INCS)
$(BUILD_DIR)/obj/core/measures.o: $(MEAS_INCS)
$(FIND_STAGE0)/measures.o: src/core/measures.c src/core/internal.h src/core/ks_measures.h src/core/ksrc.h shared/ks_name.h shared/message_fit.h lib/pcrec.h
	@mkdir -p $(dir $@)
	$(CC) $(ALLFLAGS) -DPCREC_MEAS_STAGE0 -c -o $@ $<
$(FIND_STAGE0)/findings.o: src/core/findings.c src/core/internal.h src/core/ksrc.h src/core/ks_measures.h src/core/limits.h src/core/limits.def src/core/axes.def src/parse/rxt_schema.def $(FACTS_HDRS) lib/pcrec.h src/core/findings_store.inc
	@mkdir -p $(dir $@)
	$(CC) $(ALLFLAGS) -DPCREC_FIND_STAGE0 -c -o $@ $<
$(FIND_STAGE0)/libpcrec.a: $(filter-out $(BUILD_DIR)/obj/core/findings.o $(BUILD_DIR)/obj/core/measures.o,$(LIBOBJS)) $(KITOBJS) $(SHAREDOBJS) $(FIND_STAGE0)/findings.o $(FIND_STAGE0)/measures.o
	@rm -f $@
	ar rcs $@ $^
$(FIND_STAGE0)/ksgen: scripts/ksgen.c $(FIND_STAGE0)/libpcrec.a
	$(CC) $(ALLFLAGS) -o $@ $< $(FIND_STAGE0)/libpcrec.a
$(MEAS_STRIP_DIR)/%/set.tsv: measure_store/%/set.tsv
	@mkdir -p $(dir $@)
	awk '/^#section /{ s = $$2 } s == "cells" && !/^#/ && $$0 != "" { next } { print }' $< > $@.tmp
	@mv $@.tmp $@
.PHONY: meas-strip
meas-strip: $(MEAS_STRIPPED)
gen-measures: $(MEAS_STRIPPED)
.PHONY: $(KS_STORES:%=gen-%)
$(KS_STORES:%=gen-%): gen-%: $(FIND_STAGE0)/ksgen
	$(KS_ENV_$*) sh scripts/embed_text.sh $(KS_TEXT_$*) $(KS_TEXTSRCS_$*)
	$(FIND_STAGE0)/ksgen $(KS_KIND_$*) $(KS_TABLE_$*).tmp $(KS_SRCS_$*)
	@mv $(KS_TABLE_$*).tmp $(KS_TABLE_$*)

$(BUILD_DIR)/libpcrec.a: $(LIBOBJS) $(KITOBJS) $(SHAREDOBJS)
	@rm -f $@
	ar rcs $@ $^

$(BUILD_DIR)/pcrec: cli/main.c $(BUILD_DIR)/libpcrec.a lib/pcrec.h src/core/axes.def src/core/internal.h $(FACTS_HDRS)
	@mkdir -p $(BUILD_DIR)
	$(CC) $(ALLFLAGS) -o $@ cli/main.c $(BUILD_DIR)/libpcrec.a

# [COMPOUND] THE HARNESS BUILD (docs/design/compound.md §A.11): cli/main.c
# once more with -DPCREC_HARNESS, which adds four options:
# `--harness=no-compound`, the compound family's force-decline lever,
# (R17-b' B1, lane fdb1) `--harness=measures=FILE`, the kit's measurement-set
# lever (a section-TSV set handed to mf_art_begin; read by no routed finder
# row before B4), and (R17-b' B2) `--harness=arm-reach`, the kit's per-arm
# entry counts for a routed finder decision, appended to the artifact, and
# ([KIT-VERIFY] U1 Z2) `--harness=kit-proof`, which routes the `cover` LOCATE
# row and previews the kit's REPORT routing step (kit_proof.md §7)
# (PcrecHarnessOptions, src/core/internal.h). Only the test harness and
# bisects run it; the shipped build/pcrec has no such option.
$(BUILD_DIR)/pcrec-harness: cli/main.c $(BUILD_DIR)/libpcrec.a lib/pcrec.h src/core/axes.def src/core/internal.h $(FACTS_HDRS)
	@mkdir -p $(BUILD_DIR)
	$(CC) $(ALLFLAGS) -DPCREC_HARNESS -o $@ cli/main.c $(BUILD_DIR)/libpcrec.a

# [FINDINGS] B6 (design.md §10.1's end-state row): pcrec-analyze, a
# SEPARATE, ZERO-DEPENDENCY binary -- it links neither libpcrec nor
# cli/main.c, so it has its own small flag set rather than $(ALLFLAGS)'s
# -Ilib -Isrc (unused here, and misleading about the dependency this
# binary deliberately does not have). generate.py (third_party/*/) and
# tests/findings/run_analyzer_tests.py both invoke it directly.
ANALYZEFLAGS = $(CFLAGS) $(WARN) -std=gnu11
$(BUILD_DIR)/pcrec-analyze: analyze/main.c analyze/count.c shared/sha256.c shared/message.c analyze/analyze.h shared/sha256.h shared/message.h shared/ks_name.h
	@mkdir -p $(BUILD_DIR)
	$(CC) $(ANALYZEFLAGS) -o $@ analyze/main.c analyze/count.c shared/sha256.c shared/message.c

# [TT-2] `test:` is PREREQUISITE-based, not a 13-line recipe of its own —
# each line moved to become the section target's OWN recipe below (unchanged
# byte for byte), and `test:` simply depends on all ten in the SAME order the
# old recipe ran them in. This is what "section composition" means
# concretely: GNU make runs a target's prerequisites in listed order when
# invoked without `-j` (so plain `make test` is UNCHANGED — same suites, same
# order, same claim — full suite, still the merge/close standard), and runs
# INDEPENDENT prerequisites concurrently under `-j` (so `make -j$(nproc)
# -Otarget test` parallelizes across suites with no interleaved output —
# `-Otarget`/`--output-sync=target` buffers each target's output and prints
# it as one contiguous block when that target finishes). No suite reads or
# writes another's output; each has always used its own `mktemp -d` workdir
# and only ever READS `build/pcrec`/`build/libpcrec.a`, so running them
# concurrently is safe by the same argument PROCS=N already relies on inside
# tests/harness/run.sh and (since [TT-2]) tests/reject/run_reject_tests.sh.
# See docs/testing.md "Section composition" for the measured wall-time.
TEST_SECTIONS := test-corpus test-cli test-reject test-registry test-parse \
      test-gentimeout test-codegen test-vm test-possessify test-rungselect \
      test-counterk test-mrl test-prefilter test-altcls test-island test-assertions \
      test-atomic test-backrefs test-lookaround test-recursion \
      test-encseam test-resource test-capturediff test-known-fail test-thread \
      test-stackdepth test-premul-table test-anchored-match \
      test-search-pinned test-start-landing test-vm-frameless test-dfa-uniform-fold \
      test-tune-dial test-prechecks test-tiered-entry \
      test-prefilter-collapse test-rxtsource test-definitions \
      test-entry-shape-identity test-cpset-structure test-startbnd \
      test-uprops test-core test-vars test-callouts test-bool-ops test-bool-ops-d27 test-mixed test-factproof test-code test-examples test-findings test-knowledge test-ucp \
      test-clskit test-encoding-checks test-utfcheck test-startset test-memfn-link \
      test-memfn-manifest test-memfn-g2 test-memfn-g2n test-memfn-stamps test-memfn-arms \
      test-memfn-deleg test-memfn-arch test-memfn-forms test-memfn-reach test-memfn-targets \
      test-memfn-rows test-memfn-n2sample test-cand-oracle test-fallback-table test-memfn-guarded \
      test-memfn-simdfloor test-memfn-d27region test-memfn-d27frame \
      test-memfn-rank test-memfn-finder \
      test-spec test-spec-history test-plan-lint test-doc-lint test-claudemd-size test-compound test-endmark test-partlayout \
      test-kitproof test-casemap test-findall test-subst test-subst-d27 test-alloc test-checkers-d27 test-ci-shards test-cloud-population \
      test-remover

# CI does not run `test:` as one job: see `test-shard` / `test-ci-shards` below
# and tests/ci/cloud_test_shards.tsv, which must name every member of this list exactly once
# (adding a section here without a shard row turns `make test-ci-shards` red).

# [CHK-2 trailer] `test:` STOPPED being purely prerequisite-based here
# (2026-08-26, manager finding, journal part 7): under `make -j12 test`,
# GNU make's DEFAULT (non-`-k`) behaviour on a failing prerequisite is to
# print "Waiting for unfinished jobs" and launch NO FURTHER top-level
# targets — `test-premul-table`, LAST in TEST_SECTIONS, silently never ran
# in two batteries (the known counterk cell failed under load, upstream of
# it in scheduling order), and the checks-passed/checks-failed COUNT
# aggregation could not see the absence: a target that never ran
# contributes nothing to either side of a sum, which reads identically to
# "ran and found nothing to fail" — K35's shape, applied to SECTIONS
# instead of to a corpus.
#
# THE FIX IS TWO PARTS, and `-k` ALONE is not enough to trust (a recipe can
# still silently no-op, or its own `all` prerequisite can fail without the
# outer `-k` noticing which NAMED section that took down):
#   (1) this recipe invokes `$(MAKE) -k` over TEST_SECTIONS instead of
#       listing them as `test:`'s own prerequisites, so a failing section no
#       longer stops make from LAUNCHING the rest. `$(MAKE)` (never a bare
#       `make`) inherits the PARENT's jobserver automatically, so
#       `make -j$(nproc) -Otarget test`'s parallelism is UNCHANGED — the
#       child's targets share the same job pool the parent would have given
#       them directly. Plain `make test` (no `-j`) is likewise unchanged in
#       ORDER (`-k` only changes what happens AFTER a failure, never the
#       sequence up to one).
#   (2) `tests/lib/test_trailer.sh` VERIFIES (1) worked, independent of
#       trusting `-k`'s own behaviour: every section target below touches a
#       marker file (`$(TEST_TRAILER_DIR)/<name>.ran`) as the FIRST line of
#       its OWN recipe, before running its real test script — so the marker
#       means "make launched this recipe", regardless of whether the
#       recipe's content then passed, failed, or crashed. A section whose
#       shared `all` prerequisite fails never touches its marker (correctly:
#       if the build itself is broken, no section legitimately "ran"). The
#       trailer prints `sections ran: N/M` and names every missing one.
#
# `-` on the `$(MAKE) -k` line (not `set -e`-style abort) is what lets this
# recipe's OWN next line — the trailer — run even when a section failed;
# `rc` accumulates both halves so the overall exit code still reflects a
# failure either way. Marker dir is a `mktemp -d`, matching every suite's
# own convention, removed on exit.
#
# [REL-1.5] RUN-STAMP (docs/dev/plan.md [REL-META] item a, CONTRIBUTING.md
# "Before you open a PR"): three env vars (RUN_STAMP_SHA/_DIRTY/_DURATION),
# computed HERE — the one place `test:` already runs `git`/timing — and
# handed to the EXISTING trailer script rather than a parallel mechanism.
# The trailer prints them if set and stays silent about them otherwise (a
# direct `bash tests/lib/test_trailer.sh ...` call, as any section target's
# own ad hoc debugging might do, is unaffected). This is a PASTE-INTO-YOUR-
# PR device catching honest mistakes (wrong commit, a dirty tree, a stale
# subset) — never a provenance/fraud control (CLAUDE.md's RUN-STAMP note).
test:
	@dir="$$(mktemp -d "$${TMPDIR}/pcrec-test-trailer.XXXXXX")"; \
	rc=0; \
	stamp_sha="$$(git rev-parse HEAD 2>/dev/null || echo unknown)"; \
	stamp_dirty="$$( (git diff --quiet 2>/dev/null && git diff --cached --quiet 2>/dev/null) && echo clean || echo dirty)"; \
	start=$$(date +%s); \
	$(MAKE) -k TEST_TRAILER_DIR="$$dir" $(TEST_SECTIONS); \
	[ $$? -eq 0 ] || rc=1; \
	end=$$(date +%s); \
	RUN_STAMP_SHA="$$stamp_sha" \
	RUN_STAMP_DIRTY="$$stamp_dirty" \
	RUN_STAMP_DURATION="$$((end - start))s" \
	bash tests/lib/test_trailer.sh "$$dir" $(TEST_SECTIONS); \
	[ $$? -eq 0 ] || rc=1; \
	rm -rf "$$dir"; \
	exit $$rc

# [CI-SHARD] `test-shard`: CI's form of `test:` (lane cishard, 2026-10-13).
# `make test` itself is unchanged and stays the local merge/close standard; CI
# (.github/workflows/ci.yml -> cloud-test.yml, kind test) runs `make test-shard CISHARD=K/N`
# as a matrix of N jobs because the serial suite outgrew the hosted 4-vCPU runner's 90 minutes
# (docs/dev/lanes/citime_report.md). The split is the DECLARED TABLE
# tests/ci/cloud_test_shards.tsv (section, shard, weight, weight source) -- never an
# if-chain here or in YAML -- and `test-ci-shards` (a TEST_SECTIONS member)
# holds that table to TEST_SECTIONS exactly. The recipe is `test:`'s own
# accounting restated over the shard's list: the same `$(MAKE) -k` launch, the
# same marker files, the same tests/lib/test_trailer.sh (so "sections ran: N/M"
# counts THIS shard's list and a section make never launched is named), and
# rc accumulates both halves. The verdict is still make's `*** [...test-X]
# Error` lines; a shard is green only if every section in its list was
# launched AND none failed.
test-shard:
	@secs="$$(bash tests/ci/check_shards.sh --list '$(CISHARD)')" || { echo "test-shard: usage: make test-shard CISHARD=K/N (see tests/ci/cloud_test_shards.tsv)" >&2; exit 2; }; \
	secs="$$(echo $$secs)"; \
	dir="$$(mktemp -d "$${TMPDIR}/pcrec-test-trailer.XXXXXX")"; \
	rc=0; \
	stamp_sha="$$(git rev-parse HEAD 2>/dev/null || echo unknown)"; \
	stamp_dirty="$$( (git diff --quiet 2>/dev/null && git diff --cached --quiet 2>/dev/null) && echo clean || echo dirty)"; \
	start=$$(date +%s); \
	echo "== make test-shard CISHARD=$(CISHARD): $$secs"; \
	$(MAKE) -k TEST_TRAILER_DIR="$$dir" $$secs; \
	[ $$? -eq 0 ] || rc=1; \
	end=$$(date +%s); \
	RUN_STAMP_SHA="$$stamp_sha" \
	RUN_STAMP_DIRTY="$$stamp_dirty" \
	RUN_STAMP_DURATION="$$((end - start))s" \
	TRAILER_TITLE="make test-shard CISHARD=$(CISHARD)" TRAILER_LIST_NAME="shard $(CISHARD)'s list" \
	bash tests/lib/test_trailer.sh "$$dir" $$secs; \
	[ $$? -eq 0 ] || rc=1; \
	rm -rf "$$dir"; \
	exit $$rc

# [CI-SHARD] the CONTROL on the table above: every TEST_SECTIONS member in
# exactly one shard, no unknown names, a non-empty shard each, then the planted self-test (one plant per
# check, each required red). $(TEST_SECTIONS) is passed on argv -- the list is
# spelled once, here, and the table is what is checked against it.
test-ci-shards:
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-ci-shards.ran"; fi
	@bash tests/ci/check_shards.sh $(TEST_SECTIONS)
	@bash tests/ci/check_shards.sh --selftest $(TEST_SECTIONS)

# the cloud kinds' POPULATION checks (the mech/axes/ubsan/asan tables hold every plant, axes job and san script) as a
# lane's own `make test` section; the fix is `make cloud-reweight KIND=...`. ~7 s. Needs build/pcrec (axes check).
test-cloud-population: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-cloud-population.ran"; fi
	@bash tests/ci/cloud_population.sh

# [CLOUD-SUITE] B: the structural checks of the cloud-run machinery (tests/ci/cloud_check.sh: the cloud shard
# table holds TEST_SECTIONS exactly, no kind is named in code, one shard-setup copy, one artifact-name source).
# Opt-in and NOT a TEST_SECTIONS member (cloud_test_shards.tsv is the table CI runs); run on change.
cloud-check: all
	@bash tests/ci/cloud_check.sh $(TEST_SECTIONS)

# [CLOUD-SUITE] reweigh: regenerate the cloud shard tables from MEASURED times (tests/ci/cloud_reweight.sh;
# KIND = a row of tests/ci/cloud_kinds.tsv or `all`; MEASURE=1 first re-measures from the last runs on GitHub; DRY=1
# prints the plan and writes nothing). The validator afterwards is `make cloud-check`.
cloud-reweight: all
	@bash tests/ci/cloud_reweight.sh $(or $(KIND),all) $(if $(MEASURE),--measure) $(if $(DRY),--dry)

# [TT-1] SECTION TARGETS — thin wrappers over the same scripts `test:` above
# depends on, one target per section, so a developer can spot-check just the
# section a change touches instead of paying for the whole suite. See
# docs/testing.md "Tiered testing" for the measured per-section runtimes, the
# touched-path guidance table; `test-spec` is
# one of `test:`'s prerequisites (TEST_SECTIONS) since the specfix lane (2026-11-21).
#
# Each target rebuilds `all` first (test-spec too, though it treats build/pcrec
# as a black box the way its own runner already does) so a stale binary never
# reads as a pass.
test-corpus: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-corpus.ran"; fi
	@set +e; RXTVM=1 PROCS=$${PROCS:-$$(bash tests/lib/procs_default.sh)} bash tests/size/run_size_log.sh; rc=$$?; \
	bash tests/size/check_size_tripwire.sh; rc2=$$?; \
	if [ "$$rc" -ne 0 ]; then exit "$$rc"; fi; exit "$$rc2"

# [ART-SIZE.1b] the artifact-size TRIPWIRE runs as the TAIL OF test-corpus's
# OWN RECIPE (above), not as a section with a prerequisite. The first shape
# was `test-size: test-corpus`; the first battery on it (2026-08-28, forty-
# third session) proved that wrong: under `make -k -j12`, test-corpus goes
# red on the KNOWN counterk load cell whenever the box is loaded, and make
# then does not remake a target that depends on it ("Target 'test-size' not
# remade because of errors") — the tripwire that exists to catch a size
# blowup would silently never run in exactly the batteries that matter; the
# trailer's `sections ran: 26/27` was the only thing that saw it (part 7 of
# the forty-first session, one section later). Running it inside the corpus
# recipe after run_size_log.sh, with the corpus's own exit status kept and
# the tripwire's combined in, means it runs whenever the log was written,
# red corpus or not. `make test-size` below stays as the STANDALONE post-
# test check of the last log (no prerequisite, no recompile) — Frank's
# "log metrics and examine post-test".
test-size:
	bash tests/size/check_size_tripwire.sh

test-cli: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-cli.ran"; fi
	bash tests/cli/run_cli_tests.sh

# [TT-2] PROCS defaults to tests/lib/procs_default.sh here too, same as
# test-corpus above ([CORPUS-PCAP]: the box's own performance-core count on
# darwin, nproc elsewhere):
# run_reject_tests.sh gained the harness's own worker-reinvocation pattern
# (sharded by CALL INDEX — see its own header comment), measured 59.5s at
# PROCS=1 down to ~5.8s at PROCS=12. Output at PROCS>1 is content-identical
# (same PASS/FAIL multiset, same Summary counts) but NOT byte-identical to a
# serial run — shard output is concatenated in shard order, not call order,
# so individual PASS/FAIL lines interleave differently (docs/testing.md
# "Internal parallelism"). `PROCS=1 make test-reject` (or `make test`) still
# gets the exact serial run, line order included — nothing about that path
# changed.
test-reject: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-reject.ran"; fi
	PROCS=$${PROCS:-$$(bash tests/lib/procs_default.sh)} bash tests/reject/run_reject_tests.sh

test-registry: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-registry.ran"; fi
	bash tests/registry/run_registry_tests.sh

test-parse: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-parse.ran"; fi
	bash tests/parse/run_parse_tests.sh

# [DD-13b.W1.1] INV-COMPAT — that growing the `.rxt` format changed no
# existing corpus file's meaning. Three parsers of that format now exist
# (this one's `--list-source`, tests/harness/run.sh's arm chain and
# tests/harness/verify_rxt.py's `parse_rxt`) and this section is where
# they are made to agree, on all 179 files, byte for byte.
#
# IT IS ALSO WHERE `verify_rxt.py` FINALLY RUNS. Until this step its
# `main()` was invoked by NOTHING in the tree — the only Makefile mention
# of it was a comment (see the `[DD-13c]` note above) — and its directory
# discovery was a one-level glob, so the obvious wiring
# (`verify_rxt.py tests`) matched `tests/*.rxt`, of which there are none,
# verified ZERO files and exited 0. The section runs it over a
# `find`-derived list with a short-list HARD FAIL, so a discovery that
# narrows can never read as a pass again.
#
# CHEAP ON PURPOSE: three parses of the corpus and no compiles at all, so
# it does not compete with test-corpus for the box. Its runtime is
# reported by the script itself, per leg.
test-rxtsource: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-rxtsource.ran"; fi
	bash tests/rxtsource/run_rxtsource_tests.sh
	bash tests/harness/vm_rerun_check.sh

# [DD-13b.W1.3] the COMPOSITION IDENTITY PROOF: a composed artifact answers
# what the hand-written flat one does, and both answer what python `re` does.
# Seven targets, twenty-three cells, fourteen small compiles — a fixture-bounded cost
# that does not grow with the corpus.
test-definitions: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-definitions.ran"; fi
	bash tests/definitions/run_definitions_tests.sh

# [REL-1.10] (D118)'s own test case: examples/makefile/ is a real Makefile
# build step, copied to a scratch directory and built with a stranger's
# plain `make` against THIS tree's own build/pcrec — never in place.
test-examples: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-examples.ran"; fi
	bash tests/examples/run_examples_tests.sh

# Both scripts here are the "codegen structural checks" docs/testing.md
# already describes as one thing; `test:` runs them as consecutive lines
# at PROCS=1 (tests/lib/run_group.sh's serial path is byte-for-byte that),
# and concurrently otherwise — independent scripts, each its own `mktemp -d`
# workdir, read-only against build/pcrec (docs/testing.md "Internal
# parallelism"). Neither script alone is worth internally sharding
# (run_codegen_tests.sh is ~1.3s; run_trie_identity.sh, the long one at
# ~10s, is a differential over a fixed small pattern list, not hundreds of
# independent checks the way reject's table is) — running the TWO scripts
# side by side is the whole win here.
# [DD-13] run_dfa_stamps.sh joins them as a THIRD independent script (own
# `mktemp -d`, read-only against build/pcrec), for the reason the two above
# are grouped rather than sharded: it is a corpus-wide compile-only sweep
# (~2,000 DFA artifacts, no gcc), so it rides the same group parallelism.
# [O-31 F1] run_comment_escape.sh joins the group the same way: a handful of
# small compiles (a fraction of a second), not a corpus sweep — the
# comment-escaping regression net for the DFA emitter's per-state legend.
# [EMIT-VERB] run_comments_axis.sh joins the group on the same footing: nine
# small pattern pairs, each compiled twice and gcc'd twice (a few seconds),
# and it is the only check in the tree that compares a `-fno-comments`
# artifact against anything -- which is the population every existing
# byte-identity gate is blind to by construction.
# [EMIT-BIDI] run_ctext_ascii.sh joins on the same footing: four small compiles
# of one pattern holding bidi controls and every C-text hazard (a second or two).
# [PATFACTS] run_facts_checks.sh joins at step 3.0 (design §4.2.3): an
# include scan and an `nm` join over the built objects, well under a second --
# the pattern-facts record's structural check, born with the record.
# [START-SET] run_cand_rows.sh joins at stage 0 (D148, K84): a text scan of
# src/ cli/ lib/ for a comparison reading a start-table row name (dfa_pfs[]
# until [START-TABLE] C3, cand_rows[]'s NEXT/RECOVER rows since), well under a
# second.
# [LANDWALK] run_landmark_walk.sh joins at stage 1 (lane p1build): about 45
# compiles and one gcc'd matcher (a few seconds) -- the `landmark-walk` row's
# witnesses, its deny both ways and the reach guard as a cost.
# [CASESPELL] run_case_spelling_identity.sh joins on the same footing: seven
# groups of three spellings, each compiled and gcc'd per engine and encoding
# (about 5 s) -- the check that letter case in a caseless pattern never
# reaches the emitted code.
test-codegen: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-codegen.ran"; fi
	GROUP_PROCS=$${PROCS:-$$(bash tests/lib/procs_default.sh)} bash tests/lib/run_group.sh \
	    'bash tests/codegen/run_codegen_tests.sh' \
	    'bash tests/codegen/run_dfa_stamps.sh' \
	    'bash tests/codegen/run_offset_skip.sh' \
	    'bash tests/codegen/run_size_term.sh' \
	    'bash tests/codegen/run_inline_capability.sh' \
	    'bash tests/codegen/run_trie_identity.sh' \
	    'bash tests/codegen/run_scan_edge_census.sh' \
	    'bash tests/codegen/run_n1_budget.sh' \
	    'bash tests/codegen/run_comment_escape.sh' \
	    'bash tests/codegen/run_comments_axis.sh' \
	    'bash tests/codegen/run_ctext_ascii.sh' \
	    'bash tests/codegen/run_cls_fold_agreement.sh' \
	    'bash tests/codegen/run_facts_checks.sh' \
	    'bash tests/codegen/run_cand_rows.sh' \
	    'bash tests/codegen/run_prefix_invariance.sh' \
	    'bash tests/codegen/run_nomatch_caps.sh' \
	    'bash tests/codegen/run_rev_end.sh' \
	    'bash tests/codegen/run_landmark_walk.sh' \
	    'bash tests/codegen/run_case_spelling_identity.sh' \
	    'bash tests/codegen/run_residual_twins.sh' \
	    'bash tests/codegen/run_stmt_writer.sh' \
	    'bash tests/codegen/run_skip_pins.sh' \
	    'bash tests/codegen/run_opt_werror.sh'

# [OPT-3] the PRE-MULTIPLIED DFA TRANSITION TABLE's own checks
# (docs/design/dfa_engine/premultiplied_dfa_table.md). Its OWN section rather than a
# fourth script in `test-codegen`'s group above, for the reason
# `run_endvar_identity.sh` runs under `test-assertions` and
# `run_ir_listing.sh` under `test-vm`: `make smoke` includes `test-codegen`
# and is already at its 60s target, and this script sweeps the whole corpus
# AND compiles-and-runs sixteen matchers (measured ~6 min). It IS part of
# `make test`, which is where the merge/close standard lives; only the smoke
# wrapper is spared it.
# [OPT-DIAL] the speed-vs-size dial's own checks. Its OWN section rather than
# a script in `test-codegen`'s group, on `test-premul-table`'s measured
# argument one section up: `make smoke` includes `test-codegen` and is already
# at its 60s target, and this script emits ~60 artifacts across five dial
# positions (measured ~25 s). It IS part of `make test`, which is where the
# merge/close standard lives; only the smoke wrapper is spared it.
test-tune-dial: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-tune-dial.ran"; fi
	bash tests/codegen/run_tune_dial.sh

test-premul-table: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-premul-table.ran"; fi
	bash tests/codegen/run_premul_table.sh

# [START-TABLE] the start table's trace-build check over named witnesses
# (tests/codegen/run_cand_oracle.sh; C2's both-walks oracle until C5). Its OWN
# section rather than a script in `test-codegen`'s group, on
# `test-premul-table`'s argument: it builds the compiler again (a
# -DPCREC_CAND_TRACE tree in a scratch dir; twice until C5), and `make smoke`
# includes `test-codegen`.
test-cand-oracle: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-cand-oracle.ran"; fi
	CC='$(CC)' bash tests/codegen/run_cand_oracle.sh

# [ENG-ABS] the ANCHORED MATCH-HERE form's own checks
# (docs/design/dfa_engine/anchored_match_unwrapped.md). Its OWN section rather than a
# fifth script in `test-codegen`'s group above, on `test-premul-table`'s
# measured argument: `make smoke` includes `test-codegen` and is already at
# its 60s target, and this script sweeps the whole corpus AND builds a second
# compiler for its overflow arm. It IS part of `make test`; only the smoke
# wrapper is spared it.
test-anchored-match: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-anchored-match.ran"; fi
	GROUP_PROCS=$${PROCS:-$$(bash tests/lib/procs_default.sh)} bash tests/lib/run_group.sh \
	    'bash tests/codegen/run_anchored_match.sh' \
	    'bash tests/anchored/run_anchored_diff.sh' \
	    'bash tests/anchored/run_anchored_dead_entry.sh' \
	    'bash tests/anchored/run_match_here.sh' \
	    'bash tests/captures/run_fixed_captures.sh' \
	    'bash tests/captures/run_split.sh' \
	    'bash tests/captures/run_span_store.sh' \
	    'bash tests/captures/run_finish.sh'

# [OPT-5] STEP 2 the START-PINNED SEARCH's own checks
# (docs/design/opt5_step2_twopass.md). Its OWN section rather than a sixth
# script in `test-codegen`'s group above, on `test-premul-table`'s and
# `test-anchored-match`'s measured argument: `make smoke` includes
# `test-codegen` and is already at its 60s target, and this script sweeps the
# whole corpus TWICE (each declined artifact is re-compiled under the deny
# flag for the byte-identity leg) AND builds and runs nineteen two-artifact
# differential drivers. It IS part of `make test`; only the smoke wrapper is
# spared it.
test-search-pinned: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-search-pinned.ran"; fi
	bash tests/codegen/run_search_pinned.sh

# [START-LANDING] the two RECOVER rows' standing gate
# (docs/design/start_landing.md §7.3): named witnesses, a corpus sweep with
# floors, the stamp-against-text check, the answers against the triple-deny
# build, and the hostile-utf8 timing cell (10 s). Its own section for
# `test-search-pinned`'s reason (a whole-corpus sweep plus driver builds).
test-start-landing: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-start-landing.ran"; fi
	bash tests/codegen/run_start_landing.sh

# [CC-DIFF] STEP 2 the VM ENTRY-SHAPE LADDER's ANSWER-IDENTITY GATE: the four
# `--vm-entry-shape` rungs against the artifact AUTO emits, span by span and
# group by group, with a per-witness NON-VACUITY arm and a whole-table census
# that all four rungs were actually realised. Its OWN section rather than a
# sixth script in `test-codegen`'s group, on `run_premul_table.sh`'s measured
# argument: `make smoke` includes `test-codegen` and is already at its 60s
# target, and this script emits and compiles 70 artifacts (14 witnesses x 5
# shapes). It IS part of `make test`, which is where the merge standard lives.
test-entry-shape-identity: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-entry-shape-identity.ran"; fi
	bash tests/codegen/run_entry_shape_identity.sh

# [M5.0] stage 1's TWO INSTRUMENTS, and they are wired DIFFERENTLY on purpose
# (docs/design/utf8_design.md §8.1.1, §9.2).
#
# `test-cpset-structure` IS IN `make test`. It reads the SOURCE TREE — no
# corpus sweep, no reference compiler beyond a `git archive` for its
# failing-direction demonstration and one scratch build for its assertion
# witness — and measures ~35 s. It is the half a NO-OP refactor fails, so it is
# a standing invariant: the day someone adds an emitter site that reaches past
# `pcrec_cls_bits` for a class payload, this is what says so.
#
# `test-encoding-identity` is RETIRED (2026-09-05, at the [FORM-CHAR] STEP 1
# merge): the one-shot landing gate for [M5.0] stage 1's interval-payload
# boundary went red exactly the way its own header anticipated — a later,
# legitimate byte-moving change (the ascii-fold form's stamp reaches every VM
# artifact) — and its contract says RETIRE, never re-pin forward into a
# rebuild-compared-with-itself. Its claim is DISCHARGED on the record: 14/14
# four axes at stage 1 (f22b65c4) AND at stage 2 pre-merge (utf8s2 report),
# .abi unchanged both times. The script lives in git history; the living
# encoding checks are `test-encoding-checks` below.
#
#     make test-cpset-structure                                # in `make test`
#
# [CLS-TREE] S3 rides the same section: tests/codegen/run_wclass_census.sh,
# the A_WCLASS switch census + four reader witnesses (~2 s).
# [OPT-CLSPACK] rides it too: tests/codegen/run_clspack.sh, the shared atom
# table's row read off the artifact + a 343,040-cell answer differential
# against -fno-cls-pack (~15 s).
test-cpset-structure: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-cpset-structure.ran"; fi
	bash tests/codegen/run_cpset_structure.sh
	bash tests/codegen/run_wclass_census.sh
	bash tests/codegen/run_clspack.sh

# [M5.0 stage 2] `test-encoding-checks` is the encoding backend's
# behavioural + structural acceptance (docs/design/utf8_design.md §8.5 and
# §9.2's DD-12(7)(a) pair). It WAS opt-in and IS NOW in TEST_SECTIONS
# (D136, 2026-09-30): it sat red on main unnoticed because nothing counted it.
# Its §8.5 differential compiles and runs TWO artifacts per ASCII corpus
# block, which at ENC_MAX_BLOCKS=0 is ~6,600 compiles — the battery's `test` stage
# (scripts/battery.sh) runs that sweep, and `make test` bounds it with ENC_MAX_BLOCKS (the default, 250,
# ~10 min). DD12a and S-U8 only compile to C and run in full either way.
#
#     make test-encoding-checks                            # bounded local run
#     ENC_MAX_BLOCKS=0 make test-encoding-checks           # whole corpus (battery)
test-encoding-checks: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-encoding-checks.ran"; fi
	bash tests/codegen/run_encoding_checks.sh

# [OPT-VMFL] `<PREFIX>_VM_FRAMELESS` held to the artifact's own `goto *`
# count (docs/dev/optvmfl_step0.md §4.2). Its OWN section on
# `test-search-pinned`'s argument one block up — it sweeps the whole corpus
# TWICE (the default axis and the `-fprefilter` FORCE axis, where the
# "hybrids included" half of the macro's IFF is actually at risk), which is
# more than `make smoke`'s 60 s target has room for. It IS part of
# `make test`.
test-vm-frameless: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-vm-frameless.ran"; fi
	bash tests/codegen/run_vm_frameless.sh

# [OPTLOOP.1] batch 1 (D119) — THE WHOLE-WINDOW PRE-CHECKS' structural gate:
# `<PREFIX>_VM_START`, `<PREFIX>_END_WINDOW` and `<PREFIX>_REQ_BYTE`, each
# held to the emitted text rather than to the predicate that wrote it. Its
# OWN section rather than a block of `test-codegen`, for the reason
# `test-search-pinned` and `test-vm-frameless` are each their own: what it
# guards is an ANALYSIS above both engines, orthogonal to every emitter
# property those two check, and TWO of its three mechanisms have no
# answer-level detector anywhere in the tree, so this is where they are
# defended. It IS part of `make test`.
test-prechecks: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-prechecks.ran"; fi
	bash tests/codegen/run_prechecks.sh

# [CC-DIFF] STEP 1 (b) the UNIFORM-TABLE FOLD's own check. Its OWN section for
# `test-vm-frameless`'s reason exactly, and it is the same shape: it sweeps
# the whole corpus TWICE (the default axis and the `-fprefilter` FORCE axis,
# where the "hybrids included" half of the macro's IFF is at risk), which is
# more than `make smoke`'s 60 s target has room for. It IS part of `make test`.
test-dfa-uniform-fold: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-dfa-uniform-fold.ran"; fi
	bash tests/codegen/run_dfa_uniform_fold.sh

# [OPT-4] the COUNT-COLLAPSED PREFILTER's own checks (K39; docs/design/
# prefilter_count_independence.md). Its OWN section rather than a sixth script
# in `test-codegen`'s group, on `test-premul-table`'s and `test-anchored-match`'s
# measured argument: `make smoke` includes `test-codegen` and is already at its
# 60s target, and this script sweeps the whole corpus (MEASURED 151 s). It IS
# part of `make test`; only the smoke wrapper is spared it.
test-prefilter-collapse: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-prefilter-collapse.ran"; fi
	bash tests/codegen/run_prefilter_collapse.sh

# [decfb B0] the FALLBACK TABLES' artifact-side check (docs/design/
# dec_fallback.md rev 2 §4.2 item 11): the observed-stamp leg (every
# ENGINE_SEL / UNROLL_K_WHY value stamped by a witness, held to match_api.md
# §6.3's hand-written sets), the VM_PREFILTER_LANG_WHY forms, and (from B1)
# the trace-read fallback sequences. Its OWN section like
# `test-prefilter-collapse`: it builds three reference compilers (~7 s).
test-fallback-table: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-fallback-table.ran"; fi
	bash tests/codegen/run_fallback_table.sh

# [M4.5b/c] the VM engine's own section: the two bounds as MECHANISM, the
# honest artifact stamps, the capture oracle + the §3.7 differential, the
# §5.4 byte-identity gate, and DD-8's program listing held to the artifact.
#
# The last two SCRIPTS live in tests/codegen/ — they are identity and
# structural differentials, kin to run_trie_identity.sh by technique — but
# they run HERE by subject matter, and for a measured reason: `make smoke`
# includes test-codegen, and MEASURED 2026-08-15 those two add 8.0s and 2.9s
# to its 0.7s + 7.4s, which would take smoke from ~33s to ~44s against a
# documented 60s target. docs/testing.md asks for exactly this re-check when
# a section grows. The touched-path table already routes src/gen changes to
# test-vm, so nothing loses its inner-loop home.
#
# `make test-vm` runs the --quick oracle sweep (the same one `test:` runs);
# `bash tests/vm/run_vm_tests.sh full` adds the fuzzer's trap-template shapes
# under every quantifier and is a checkpoint-scale run, not an inner-loop one.
# [M4.5c fix] D45's own checks: the generated-code compile budget fires, says
# so, and every compile site routes through the one helper. Cheap (~2s) and in
# `test:` proper, because a test-infrastructure property nothing else can see
# is exactly the kind that erodes silently.
test-gentimeout: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-gentimeout.ran"; fi
	bash tests/lib/run_gen_timeout_tests.sh

# [TT-2] the three scripts are independent (own mktemp -d workdir each,
# read-only against build/pcrec) and this section is the true long pole
# under `make -j -Otarget test` — sequentially ~32s (10.4 + 6.2 + 15.2),
# measured 2026-08-15 — so it gets the same tests/lib/run_group.sh treatment
# test-codegen above does. PROCS=1 keeps the exact old sequential order.
test-vm: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-vm.ran"; fi
	GROUP_PROCS=$${PROCS:-$$(bash tests/lib/procs_default.sh)} bash tests/lib/run_group.sh \
	    'bash tests/codegen/run_vm_identity.sh' \
	    'bash tests/codegen/run_ir_listing.sh' \
	    'bash tests/vm/run_vm_tests.sh' \
	    'bash tests/vm/run_trail_compact.sh' \
	    'bash tests/vm/run_subject_ceiling.sh'

# [ENG-BREP] The possessification rung's non-.rxt suites. Its .rxt corpus
# rides test-corpus like every other module's; these check what a .rxt file
# structurally cannot — that the two builds AGREE over a subject sweep
# (run_possdiff.sh, the row's PRIMARY validation instrument), and that the
# rewrite happened where the artifact's stamp says it did and nowhere when
# denied (run_possessify_tests.sh), and that no loop keeps what a reference
# needs back, against libpcre2 (run_refempty.sh, K265). Independent scripts with their own
# mktemp -d workdirs, so they take run_group.sh's treatment like test-vm.
test-possessify: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-possessify.ran"; fi
	GROUP_PROCS=$${PROCS:-$$(bash tests/lib/procs_default.sh)} bash tests/lib/run_group.sh \
	    'bash tests/possessify/run_possdiff.sh' \
	    'bash tests/possessify/run_possessify_tests.sh' \
	    'bash tests/possessify/run_refempty.sh'

# [ENG-BREP] The REVERSE-DETERMINISTIC rung's two non-.rxt suites, the same
# shape as test-possessify one rung up. Its .rxt corpus rides test-corpus like
# every other module's; these two check what a .rxt file structurally cannot —
# that the rung build and the --harness=no-revdet (replication = ground truth) build
# AGREE over a subject sweep (run_rungdiff.sh, the row's PRIMARY validation
# instrument), and that the rung was selected where the artifact's stamp says
# and nowhere when denied (run_rungselect_tests.sh).
test-rungselect: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-rungselect.ran"; fi
	GROUP_PROCS=$${PROCS:-$$(bash tests/lib/procs_default.sh)} bash tests/lib/run_group.sh \
	    'bash tests/rungselect/run_rungdiff.sh' \
	    'bash tests/rungselect/run_rungselect_tests.sh'

# [ENG-BREP] The COUNTER rung's differential, the third member of the deny
# family's suite set and the same shape as the two above. `--harness=no-counter` is the
# ground truth for the same reason `--harness=no-revdet` is one rung up: denying the
# rung leaves the quantifier on FRAMES, which for a bounded repeat is literal
# replication -- what ships today.
#
# It carries RESIDUE and STRIDE axes the two suites above do not, and that is
# not symmetry for its own sake: this rung's boundary arithmetic is the mod-K
# lattice, and R26 E1/E2 measured a differential blessing an unsound clamp over
# 855 cells because its corpus had neither axis. See the script's header.
test-counterk: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-counterk.ran"; fi
	GROUP_PROCS=$${PROCS:-$$(bash tests/lib/procs_default.sh)} bash tests/lib/run_group.sh \
	    'bash tests/counterk/run_counterkdiff.sh' \
	    'bash tests/counterk/run_counterk_tests.sh'

# [M4.6d] MINIMUM-REMAINING-LENGTH pruning's two non-.rxt suites, the same
# shape as the three deny-family suites above. Its .rxt corpus rides
# test-corpus like every other module's -- and it is the D27-BLINDED one, so
# it is the half of this directory that was written from the promise rather
# than from the code.
#
# `--harness=no-length-prune` is the ground truth for a REASON the three above do not
# have: MRL is not a rung, it is a bound emitted ON whichever rung a
# quantifier already took, so denying it changes no rung, no slot and no
# capacity -- an artifact built with it is byte-for-byte the one pcrec emitted
# before MRL existed, which run_mrl_tests.sh asserts over the whole corpus.
#
# The differential sweeps BOTH ENGINES, and that is this suite's own axis: the
# two get different CEILINGS (`--engine=vm` measures to the subject end, the
# default path threads the prefilter's match-end window, D51 ruling 2), and
# the window form is both the one that ships and the one whose error direction
# is unsound if it is ever stale.
test-mrl: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-mrl.ran"; fi
	GROUP_PROCS=$${PROCS:-$$(bash tests/lib/procs_default.sh)} bash tests/lib/run_group.sh \
	    'bash tests/mrl/run_mrldiff.sh' \
	    'bash tests/mrl/run_mrl_tests.sh'

# [M4.6f] the D46 close-out for the PREFILTER axis: one script, no diff
# sibling. Unlike the four suites above, this substep introduces no new
# ALGORITHM to differentially validate — the hybrid prefilter's own
# correctness already rides tests/vm's S3.7 differential and
# tests/mrl's ceiling-form coverage; what is new here is purely the
# OBSERVABILITY (the stamp) and CONTROLLABILITY (the force pair) D46 asks
# for, so a single structural script with its own independent controls
# (tests/prefilter/CLAUDE.md) is the whole of what this row owes.
test-prefilter: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-prefilter.ran"; fi
	bash tests/prefilter/run_prefilter_tests.sh

# [ENG-ISL] the VM's ALTERNATION ISLAND. Its .rxt corpus (tests/island/) rides
# test-corpus like every other module's — and is BLIND to the island by
# construction, since the axis is answer-identity-preserving. This section is
# the structural half: the island fired where the stamp says it did, declined
# where docs/spec/tuning.md §2.20 says it must, allocated no slot, and left
# the declined population byte-identical under --harness=no-alt-island. See
# tests/island/CLAUDE.md for why the "one island, not one per factored run"
# assertion is the load-bearing one.
test-island: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-island.ran"; fi
	bash tests/island/run_island_tests.sh

# [OPT-ALTCLS] the pass's two non-.rxt suites, the same shape as
# test-possessify/test-rungselect/test-counterk/test-mrl above: its .rxt
# corpus rides test-corpus like every other module's; these two check what a
# .rxt file structurally cannot -- that the merged/factored build and the
# `-fno-altcls-merge -fno-altcls-factor` (unmerged/unfactored = ground truth)
# build AGREE over a subject sweep (run_altdiff.sh, the row's PRIMARY
# validation instrument, sharing tests/possessify/possdiff_driver.c rather
# than keeping a second copy of the same comparison), and that the rewrite
# happened where the artifact's stamp says it did and nowhere when denied
# (run_altcls_tests.sh).
test-altcls: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-altcls.ran"; fi
	GROUP_PROCS=$${PROCS:-$$(bash tests/lib/procs_default.sh)} bash tests/lib/run_group.sh \
	    'bash tests/altcls/run_altdiff.sh' \
	    'bash tests/altcls/run_altcls_tests.sh'

# [M6.4.2] module `atomic-groups`. Its .rxt corpus rides test-corpus like every
# other module's; this section is the two things no `.rxt` file can check.
#
# `run_atomic_diff.sh` is the behavioural instrument and its ENGINE arm is the
# one that matters most: §4's hazard — the prefilter answers for the UNCUT
# language, so its span END is not a bound on a cut match's end — lives in the
# DIFFERENCE between the default hybrid and `--engine=vm`, and a suite that ran
# only one of them would not see it. It also carries the `--harness=no-possessify` arm
# (the only place sabotage S92 can be red) and the discharge differential (the
# only thing that checks "changes no answer" for a rewrite that changes which
# ENGINE a pattern gets).
#
# THE DIFFERENTIAL IS FAST ENOUGH TO SIT IN `make test`, and that was work
# rather than luck: its first form spawned one oracle plus three driver
# processes PER CELL over ~120,000 cells and measured 44 cells/minute. Batched
# — one python process for the whole libpcre2 side, one driver process per
# (pattern, arm) reading cells on stdin — it is ~60s.
#
# `run_atomic_identity.sh` IS NOT HERE. It is `test-atomic-identity` below.
test-atomic: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-atomic.ran"; fi
	bash tests/atomic_groups/run_atomic_diff.sh

# [M6.4.4] THE LANDING GATE, OPT-IN — moved out of `make test` on the design's
# own reading of it (§11.2, §14 item 8: a ONE-SHOT LANDING GATE), which
# [M6.4.2] did not honour when it wired the script into `test-atomic`.
#
# WHAT IT ASSERTS is a claim about a MOMENT, not a standing invariant: that
# module `atomic-groups` changed no atomic-FREE pattern's emitted bytes when it
# landed. Its reference is the PINNED PRE-MODULE COMMIT e2f81d5 — not a `-D`
# knob like its four siblings in tests/codegen/, because this module has no
# stage a knob could sit on and a knob-built reference would report 100%
# identical whatever was sabotaged. That pin is exactly what makes it one-shot:
# it re-answers the same landing question on every run, and the answer cannot
# change unless someone edits pre-module code, which is not what `make test` is
# for. Every commit after the landing pays to re-prove a fact about the
# landing.
#
# IT IS NOT DELETED AND MUST NOT BE. It stays a gate for the module's own
# re-landings (a rebase onto a moved base, a revert-and-reapply), it is the
# `atomicidentity` arm of the sabotage matrix, which today only reports
# SKIPPED (class `retired`; in a plant tree there is no .git either) and
# scores no row (r181 RETIRED-1) — and its archived result is recorded in
# docs/testing.md so the landing claim survives without being recomputed.
#
#     make test-atomic-identity          # the gate, on demand
#     ATOMIC_IDENTITY_REF=<sha> make test-atomic-identity   # a moved base
test-atomic-identity: all
	bash tests/codegen/run_atomic_identity.sh

# [M6.5.2] module `backrefs`. Its .rxt corpus rides test-corpus like every
# other module's; this section is the things a .rxt file structurally cannot
# check.
#
# TWO SCRIPTS, and they are separate because they ask different KINDS of
# question. `run_backref_diff.sh` compares pcrec against libpcre2 over a
# generated space — nine sections, four EXACT population guards, and three
# sections that exist because nothing else in the tree asks their question
# (the RE-ENTRY arm, where publish-at-close is observable and nowhere else;
# the `--no-captures` arm, the only place §6.3's "keeps internal slots,
# reports none" is exercised; and the SPAN-DIVERGENCE section, which is the
# only possible detector for a prefilter planted on a backref pattern).
# `run_dupnames_diff.sh` additionally carries an INDEPENDENTLY WRITTEN model
# of §8.3's resolution rule and checks THAT against libpcre2, which is what
# shows no fifth rule fits where a hand-picked cell set can only separate
# four.
#
# `run_backref_identity.sh` IS NOT HERE. It is `test-backrefs-identity` below,
# on the ruling ASK-4 gave it and for the reason `test-atomic-identity` has.
# [VAR] M10 — module `vars`' corpus AND its own splice oracle. The corpus
# reaches `test-corpus` too (tests/vars/ is an ordinary `.rxt` directory); this
# section is what runs the ORACLE, which nothing else does, and what makes a
# targeted run one command.
test-vars: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-vars.ran"; fi
	bash tests/vars/run_vars_tests.sh

# [INLINE-C] stage 1b — module `callouts`: the corpus (bindings linked through
# tests/callouts/harness.manifest), its libpcre2 oracle, the generated
# differential (floor 1,000), the driver checks and the firing-class table.
# See tests/callouts/CLAUDE.md.
test-callouts: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-callouts.ran"; fi
	bash tests/callouts/run_callouts_tests.sh

# [CHECKERS] U7b module `bool-ops` (`A & B`, `A & ~B`): off it touches nothing,
# on every refusal's whole text, every size limit, and the machines and the
# emitted C of such programs against libpcre2 (slices; test-span-check).
test-bool-ops: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-bool-ops.ran"; fi
	bash tests/bool_ops/run_bool_ops_tests.sh

# The same module's cases by a spec-first author (D27) who read neither src/ nor
# tests/: 306 patterns compiled and asked (about 10 s at 2 jobs). A failing case
# is a finding about the compiler or the page, never edited to fit.
test-bool-ops-d27: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-bool-ops-d27.ran"; fi
	bash tests/bool_ops_d27/run_bool_ops_d27.sh

# [FEATURE-MIX] the shared set of patterns that mix the features (tests/mixed/):
# its .rxt files are libpcre2's answers, and every reader of the set (the corpus
# run, an option of the axes sweep, emit_sweep.py, the plain list) sees every row
# with its own features and every kind at or above its floor.
test-mixed: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-mixed.ran"; fi
	bash tests/mixed/run_mixed_tests.sh

# [FACT-PROOF] each fact `--emit-facts` states about a corpus pattern, proved for
# every text by asking whether `A&~CLAIM` can match anything (tests/factproof/).
test-factproof: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-factproof.ran"; fi
	bash tests/factproof/run_fact_proof.sh

# Opt-in ([CHECKERS] U7c): every machine of about 27,000 `&` programs, built in
# process, against libpcre2 and the Python definition, and once more serially
# (about 3 minutes at 3 jobs); then the emitted C of the same programs (U7d,
# about 8 minutes at 3 jobs). `make test` runs one program in 13 and in 39.
.PHONY: test-span-check
test-span-check: all
	bash tests/bool_ops/run_span_check.sh full
	bash tests/bool_ops/run_span_check.sh emit-full

# [INLINE-C] stage 2 — module `code-c`, embedded C: the corpus (the grant and
# the user source through tests/code/harness.manifest), its libpcre2 oracle
# running the same segment text, the refusals, the entry-point table, the
# diagnostics, the live-macro, span-helper and call-form checks, and the
# inline-mode card's smoke run. See tests/code/CLAUDE.md.
test-code: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-code.ran"; fi
	bash tests/code/run_code_tests.sh

test-backrefs: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-backrefs.ran"; fi
	GROUP_PROCS=$${PROCS:-$$(bash tests/lib/procs_default.sh)} bash tests/lib/run_group.sh \
	    'bash tests/backrefs/run_backref_diff.sh' \
	    'bash tests/backrefs/run_dupnames_diff.sh'

# [M6.5.2] THE LANDING GATE, OPT-IN — the same shape and the same ruling as
# `test-atomic-identity` above (ASK-4, ruled with R32): a ONE-SHOT claim about
# a MOMENT, not a standing invariant.
#
# WHAT IT ASSERTS: that module `backrefs` changed no backref-FREE pattern's
# emitted bytes when it landed, on three axes — the default selection,
# `--engine=vm`, and `--no-captures`. The third is this module's own and is
# the reason the gate is not a formality: under that flag the parser now
# builds an `A_CAP` for EVERY numbered group and deletes the unreferenced ones
# at end of parse (§6.3, because a FORWARD reference makes "will this group be
# referenced" unanswerable at the opening paren), so "the tree is what it
# always was" is a claim about a DELETION rather than about code that never
# ran.
#
# Its reference is the PINNED PRE-MODULE COMMIT 5286265 rather than a `-D`
# knob, for the reason tests/mech/CLAUDE.md records: a knob-built reference is
# sabotaged too. And here a knob would be worse than weak — NO STAGE OF THIS
# MODULE RUNS ON THE CONTROL POPULATION, so it would gate dead code and the
# sweep would report 100% identical whatever was sabotaged.
#
#     make test-backrefs-identity        # the gate, on demand
#     BACKREF_IDENTITY_REF=<sha> make test-backrefs-identity   # a moved base
test-backrefs-identity: all
	bash tests/codegen/run_backref_identity.sh

# [M6.6.2 wave B+C] module `lookaround`. Its .rxt corpus rides test-corpus like
# every other module's; this section is the things a .rxt file structurally
# CANNOT check, and for this module there are two of them.
#
# THE FIRST IS AN ORACLE GAP RATHER THAN A KIND OF QUESTION. python3 `re` has
# no `(?*` at all (design §7, G5), so `nonatomic_ahead.rxt` is `# pcre2-only`
# IN ITS ENTIRETY and `tests/harness/verify_rxt.py` skips every cell in it —
# leaving one of the module's two shipped families with exactly one oracle
# behind it, the one that generated its expectations. §1 of the differential
# is what closes that: every pcre2-only pattern in the corpus, at every
# startpos, span AND every group span, against libpcre2.
#
# THE SECOND IS THE ATOMICITY DISCRIMINATOR (§2), and it is the only arm in
# this tree whose population is required to DISAGREE with itself. `(?=` and
# `(?*` differ in exactly one emitted line, so a compiler that cut both or
# cut neither answers them IDENTICALLY — and a suite that only checked
# agreement with libpcre2 per pattern would go green on both sabotages. The
# arm asserts the EXACT number of disagreeing cells, measured.
#
# [CHECKERS] U3 (review r232 F1): `run_lookaround_diff.sh` runs TWICE, the
# default (the checker product) and LOOK_FLAGS=-fno-long-lookaround-dfa (the
# deny, the pre-flip VM program), so the public deny keeps an answer net.
#
# `run_lookaround_identity.sh` IS NOT HERE. It is `test-lookaround-identity`
# below, on the ruling `test-atomic-identity` and `test-backrefs-identity`
# have.
# [M6.6.2 wave E2] THE SUBSTITUTION DRIVER rides this section too, and it is a
# DIFFERENT KIND of instrument from the differential above rather than more of
# it (design §10.1a). `run_lookaround_diff.sh` runs the module's OWN corpus —
# every spelling, every body shape, the refusals, the alpha forms — which is a
# BREADTH instrument. `run_expansion_diff.sh` re-expresses `tests/assertions/`'s
# 8,260 libpcre2-verified cells as lookarounds and drives 887 generated patterns
# through a THREE-WAY check (pcrec on the expanded pattern, pcrec on the folded
# one, libpcre2 on the expanded one), which is a DEPTH instrument on exactly one
# body shape: the assertion family's, a class or a literal. Neither substitutes
# for the other, and §11's landing bar asks for both.
# [span_arms L1] the D27 L1 witnesses' LISTING half (`d27_l1/check_listing.py`,
# lane l1ffix): `req_whole_run`'s value and why per witness, as the blinded
# author recorded them, with every shortfall naming a declared limit. Their
# answers ride test-corpus (`d27_l1/l1d27_witnesses.rxt`). 88 compiles, seconds.
# [span_arms L3] the same checker over `d27_l3/` (lane l3wire; 453 compiles, one
# per witness x encoding x config; answers ride test-corpus, `l3d27_witnesses.rxt`).
# [span_arms L2] the D27 L2 promise cells (`d27_l2/l2_check.py`, author l2d27, wired by
# lane l2fix): 263 listing cells (every non-SPEC-SILENT one must PASS) and 273 match
# cells compiled with $(CC) and compared to python `re`, its own oracle.
#
# It SKIPS LOUDLY without libpcre2, like every other oracle-dependent script
# here, and it parallelizes internally on PROCS (default tests/lib/
# procs_default.sh — [CORPUS-PCAP], the box's own performance-core count on
# darwin, nproc elsewhere). MEASURED on the
# project box: 40s warm, 1m43s cold, at PROCS=12.
test-lookaround: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-lookaround.ran"; fi
	bash tests/lookaround/run_lookaround_diff.sh
	LOOK_FLAGS=-fno-long-lookaround-dfa bash tests/lookaround/run_lookaround_diff.sh
	bash tests/lookaround/run_expansion_diff.sh
	bash tests/lookaround/run_product_emit.sh
	python3 -I tests/lookaround/run_decline_pins.py
	python3 tests/lookaround/d27_l1/check_listing.py build/pcrec
	python3 tests/lookaround/d27_l1/check_listing.py build/pcrec tests/lookaround/d27_l3
	python3 -I tests/lookaround/d27_l2/l2_check.py --pcrec build/pcrec
	bash tests/lookaround/d27_restart/run_lever.sh

# [restart D27] OPT-IN (not in `make test`; minutes): the blind author's exhaustive
# find-all sweep (every subject over {a,b,c} to length 6 x every start offset, vs
# python `re`) over the restart corpus's 76 patterns, the default arm (the checker
# product, the default since [CHECKERS] U3 step 4) and the deny arm
# (`-fno-long-lookaround-dfa`, the pre-flip program; review r232 F1).
# tests/lookaround/d27_restart/CLAUDE.md. PCREC_BUILD_ROOT=<checkout> sweeps another build.
test-restart-sweep: all
	python3 tests/lookaround/d27_restart/tools/sweep.py run default
	python3 tests/lookaround/d27_restart/tools/sweep.py run deny

# [DD-14] wave B+C: module `recursion`. Its `.rxt` corpus rides `test-corpus`
# like every other module's; THIS target is the behavioural instrument, and it
# exists because three of the module's claims are not expressible as `.rxt`
# cells at all:
#
#   the `--no-captures` AXIS      no `.rxt` directive for that flag exists
#                                 ANYWHERE in this tree, and design §4.3's
#                                 whole claim lives on it (a call target must
#                                 join the marked set or the flag deletes the
#                                 callee out from under the call)
#   the DEPTH CAPACITY            a `gu` cell can say THAT a pattern gives up;
#                                 nothing can measure WHERE the artifact's
#                                 honest ceiling is, and §14 ASK 2 is about
#                                 that number
#   the STARTPOS and GROUP axes   where §5.3's restore set and
#                                 `reset_for_next_attempt`'s `call_top` line
#                                 are observable at all
#
# It reuses `tests/backrefs/`'s oracle and batch driver rather than making a
# third copy, which is `tests/lookaround/`'s own decision one module over.
test-recursion: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-recursion.ran"; fi
	bash tests/recursion/run_recursion_diff.sh

# [DD-14] MODULE `recursion`'s LANDING GATE, OPT-IN — the same shape and the
# same ruling as `test-atomic-identity`/`test-backrefs-identity` above
# (ASK-4): a claim about a MOMENT, re-answered on demand, not a standing
# invariant `make test` should pay for on every commit. Its reference is a
# PINNED PRE-PRODUCER COMMIT built by `git archive`, so a run costs a full
# second build of the compiler plus a sweep over the whole corpus.
#
# TODAY IT IS THE DEFAULT AXIS ONLY, AND SAYS SO IN ITS OWN HEADER: design
# subroutines_design.md §9.1/§11 wave E charters the full four-axis gate
# (default, --engine=vm, -fno-prefilter, --no-captures) with its own floors
# and a second (SPLICE-vs-LINKAGE) control — this target is the SEED that
# wave E grows to that shape, landed now so the claim has a standing home in
# the tree rather than living only in a lane's own scratch run.
#
# D136 (2026-09-30): NOT in `make test`, but the merge battery's `recidentity`
# stage (scripts/battery.sh, last) runs it, so it no longer goes stale unseen.
#
#     make test-recursion-identity                        # the gate, on demand
#     RECURSION_IDENTITY_ABASE=<sha> make test-recursion-identity # moved (A) base ([RECID-A])
#     RECURSION_IDENTITY_REF=<sha> make test-recursion-identity   # the positive control's reference
test-recursion-identity: all
	bash scripts/boxlock run --label test-recursion-identity -- $(MAKE) --no-print-directory test-recursion-identity-locked

test-recursion-identity-locked: all
	bash tests/codegen/run_recursion_identity.sh

# [OPT-REVEND] L2 the WINDOW-IDENTITY TWIN (tests/revend/run_window_twin.sh,
# locate_finish.md §5 L3's answer-level control): the `rev-end` build against
# `-fno-rev-end` and libpcre2 over the stage-2 corpus and the twin's own
# patterns, E-VR asserted 0 on exact hybrids. OPT-IN (~30 s): it links
# libpcre2-8, whose answers are the reference 10.46's.
test-revend-twin: all
	bash tests/revend/run_window_twin.sh

# [DD-14.LB] A CALL INSIDE A LOOKBEHIND, SWEPT — OPT-IN, and deliberately NOT
# a prerequisite of `test:` above. Same shape and same ruling as
# `test-lookaround-identity` below (ASK-4): it compiles and LINKS one artifact
# per pattern — 900-odd `gcc` invocations — and the answer cannot change unless
# someone edits the width analysis, which is not what `make test` is for. The
# standing invariants for this feature already ride `make test`:
# `tests/recursion/inlookaround.rxt`'s 21 blocks, the known-fail ratchet, and
# the anchor tripwire.
#
# WHAT IT ADDS over that corpus is the thing a corpus structurally cannot be:
# the corpus is a set of AIMED questions, each written to kill a specific wrong
# implementation, and it therefore inherits its author's alphabet (D27's own
# finding). This enumerates a product space — 11 callee width-classes × 14
# lookbehind body templates × both polarities × 22 subjects — and asks libpcre2
# about every cell.
#
# ITS VERDICT IS A CLASSIFICATION. Since [VLOOKBEHIND] stage 1 (D189) a
# pattern libpcre2 compiles and pcrec refuses is an OVER-REFUSAL and FAILS the
# run (review r4 F3: no callee here holds a backreference, the one stage-2
# refusal). So does a span DISAGREEMENT, pcrec compiling what libpcre2
# refuses, a build failure, or a give-up.
#
#     make test-recursion-lbsweep          # ~4 min, needs libpcre2
#     SWEEP_TMP=/var/tmp/x make test-recursion-lbsweep
test-recursion-lbsweep: all
	python3 tests/recursion/run_lookbehind_call_sweep.py

# [DD-14 wave G] THE SPECIMEN BAR, OPT-IN — plan row [DD-14.G]'s own checkable
# claim, and the same ruling as every gate above it (ASK-4): a claim about a
# MOMENT, re-answered on demand, not a standing invariant `make test` should pay
# for on every commit. It regenerates 85 subjects and three 1 MB throughput
# subjects, builds seven matchers and times three of them five times each.
#
# WHAT IT ASSERTS is that factoring the RFC 5322 email pattern with subroutine
# calls now COSTS NOTHING: all four spellings compile to the same DFA artifact
# the hand-inlined original does, past three NAMED exclusions (the pattern text,
# the capture declaration PCRE2 requires to differ, and RX_ALTCLS_FACTORED); the
# 85 subjects agree four ways with no give-up where wave B+C measured five
# PCREC_ERR_FRAMES; libpcre2 agrees the four spellings are one language; and the
# three throughput subjects match within noise where wave B+C measured 23x and a
# PCREC_ERR_STEPS give-up.
#
#     make test-specimen                    # the whole bar
#     SKIP_THROUGHPUT=1 make test-specimen  # everything but the three timings
test-specimen: all
	bash tests/recursion/run_specimen_identity.sh

# [M6.6.2 wave 0] MODULE `lookaround`'s LANDING GATE, OPT-IN — the same shape
# and the same ruling as `test-atomic-identity` and `test-backrefs-identity`
# above (ASK-4): a claim about a MOMENT, re-answered on demand, not a standing
# invariant `make test` should pay for on every commit.
#
# WHY IT IS ON-DEMAND, in this gate's own terms. Its reference is a PINNED
# PRE-REFACTOR COMMIT built by `git archive`, so a run costs a full second
# build of the compiler plus four sweeps over the whole ~1400-pattern
# population against BOTH binaries. The answer cannot change unless someone
# edits code at or before the pin, which is not what `make test` is for; and
# the standing invariants this wave needs — the corpus, the reject table, the
# registry and codegen checks, the anchor tripwire — already ride `make test`.
#
# WHAT IT ASSERTS TODAY is the PURE-REFACTOR claim, which is strictly stronger
# than the one it will assert when module `lookaround` lands: not "a
# lookaround-free pattern is unmoved" but that EVERY pattern is unmoved on all
# four axes — exit status, raw stdout with NO feature-stamp strip, and the
# refusal text on stderr. D70's tagged union renamed ~250 access sites and is
# entitled to move exactly zero emitted bytes. When the module lands, the
# script's marked WAVE E HOOK grows the bearing/free bucket split and this
# target keeps its name.
#
#     make test-lookaround-identity        # the gate, on demand — RETIRED at
#                                          # [DD-14] wave A (0c75c96): refuses
#                                          # with the reason; see the script
#     LOOKAROUND_IDENTITY_REF=<sha> make test-lookaround-identity  # moved base
#     STRICT_ALL=0 ...                     # reserved for wave B+C; today 1
test-lookaround-identity: all
	bash tests/codegen/run_lookaround_identity.sh

# [M6.2] module `assertions`. Its .rxt corpus rides test-corpus like every
# other module's; this section is the three things a .rxt file structurally
# cannot check, PLUS the wave's byte-identity gate.
#
# [M6.2 wave E] `run_kreset_diff.sh` joins as the wave's ONLY new script, and
# the wave adds NO identity gate to the four above — deliberately. Waves A-D
# each changed a construction spanning several emitter sites, so each needed a
# corpus-wide byte comparison against a reference build to say a construct-free
# pattern paid nothing. `\K` is VM-FORCED and the emitter reads its counter
# into a DEFAULT ARTIFACT at exactly ONE site (`<prefix>_caps_out`'s body;
# `--emit-ir`'s listing and `--trace`'s ACCEPT line read it too, and neither
# writes a default artifact), so that claim is about one predicate: it is pinned as `[M6.2-KRESET rule 1b]` in
# tests/codegen/run_codegen_tests.sh, and it was MEASURED corpus-wide once
# against the genuine PRE-WAVE COMPILER — a reference sharing no sources with
# the subject, which is strictly stronger than a `-D` knob build and is what
# wave D's own knob-placement finding argues for.
#
# `run_endvar_identity.sh` LIVES in tests/codegen/ (it is an identity
# differential, kin to run_trie_identity.sh by technique) and RUNS here, which
# is exactly the split tests/codegen/CLAUDE.md already documents for
# run_vm_identity.sh and run_ir_listing.sh and for the same measured reason:
# `make smoke` includes test-codegen and is already at its 60s target, and
# this script builds a reference compiler and sweeps the whole corpus through
# BOTH of them (minutes, not seconds). `make test` runs it either way; only
# the section wrapper differs -- the LIBPCRE2 re-verification the `\Z` cells need (python's
# `\Z` is PCRE2's `\z`, so the project's default oracle is measurably wrong
# here and would go green on a miscompile), the module gate's TWO refusals
# (module off vs enabled-but-unbuilt, which a `perr` block cannot tell apart),
# and the D47.5 exemption firing, read off the artifact's own
# `<PREFIX>_VM_STRATS` stamp in both directions. See
# tests/assertions/CLAUDE.md.
test-assertions: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-assertions.ran"; fi
	GROUP_PROCS=$${PROCS:-$$(bash tests/lib/procs_default.sh)} bash tests/lib/run_group.sh \
	    'bash tests/assertions/run_assertions_tests.sh' \
	    'bash tests/codegen/run_endvar_identity.sh' \
	    'bash tests/codegen/run_wordctx_identity.sh' \
	    'bash tests/codegen/run_gstart_identity.sh' \
	    'bash tests/assertions/run_mline_diff.sh' \
	    'bash tests/assertions/run_gstart_diff.sh' \
	    'bash tests/assertions/run_kreset_diff.sh'

# [M4.7b] K7's pin: what a large bounded repeat COSTS to compile, and that a
# failed allocation is diagnosed rather than aborting the caller.
#
# DELIBERATELY ABSENT from the `ubsan`/`asan`/`lint` lists below, and it is a
# design fact rather than an oversight. Section 2 of the script needs `ulimit
# -v` to make malloc genuinely return NULL, and an ASan build reserves tens of
# terabytes of address space at startup — the same reason scripts/watchdog's
# own header gives for polling RSS instead of setting RLIMIT_AS. Under ASan
# every case in that section would die on startup and prove nothing. The
# memory CEILING in section 1 has the matching problem: instrumentation
# legitimately multiplies footprint, so a ceiling tuned to the plain axis
# either flakes or is so loose it stops asserting anything. Resource behaviour
# is measured on the axis it is promised on.
# [M5-SEAM] the ENCODING SEAM's behavioural section: docs/spec/match_api.md
# S3.1's find-all protocol, compiled against real artifacts and run, with
# python3 `re` as the oracle. It is the only suite that runs a find-all LOOP
# at all -- the .rxt corpus checks one search at a time -- and it is where
# the `<prefix>_next_pos` residual is exercised as a caller would use it.
test-encseam: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-encseam.ran"; fi
	bash tests/encseam/run_encseam_tests.sh

# [K50] the caller-startpos boundary axis's differential plus the cross-engine
# check that every position the ENGINE generates is a character boundary. The
# FIRST non-.rxt suite tests/utf8/ has — that directory's own CLAUDE.md
# records the absence of one as an owed gap, and this is not the byte-mirror
# differential it names (that one is still owed) but the axis's own.
#
# It is its own section rather than part of `test-corpus` because the two
# things it checks are structurally beyond a `.rxt` corpus: where the two ARMS
# of a non-answer-identical axis diverge (no directive spells the flag), and
# whether the engine's own invented positions agree with libpcre2 rather than
# with each other (both engines agreed on the WRONG answer for a milestone,
# which is why nothing caught K50).
test-startbnd: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-startbnd.ran"; fi
	bash tests/utf8/run_startbnd_diff.sh

# [UTF-VALID] (D133) the `-futf-check` / `-fstartpos-guard=align` suite:
# every compiled config against libpcre2 10.46's committed answers (and
# python's strict decoder as a second oracle), the LB fact per pattern, and
# the byte-inert identity. ~90 s on the Mac dev box.
test-utfcheck: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-utfcheck.ran"; fi
	bash tests/utfcheck/run_utfcheck.sh

# [MEMFN] C17, the checked site manifest (integration.md §R4.3.4): every
# search or span-compare site pcrec emits is a row of
# tests/memfn/site_manifest.tsv, `pending` or `delegated`, checked against
# what src/gen/ and src/enc/ actually spell (tests/memfn/search_vocab.tsv).
# Static half reads src/ and runs no binary (about a second); the dynamic
# half (rule 2, R4c) compiles a corpus pass with a TRACED copy of the compiler
# once a pcrec function calls the kit, hence `all`. See tests/memfn/NOTES.md.
test-memfn-manifest: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-manifest.ran"; fi
	CC="$(CC)" bash tests/memfn/run_site_manifest.sh

# [MEMFN] R4c: C4, the arch-blindness detector (integration.md §10.4): no ISA
# vocabulary in src/, cli/, lib/ or tests/ outside tests/memfn/c4_allowlist.tsv
# (counted at birth, only descends), with positive controls planted from the
# compiler's own installation and a hex-escape negative control. Static; about
# a second plus the compiler probes.
test-memfn-arch:
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-arch.ran"; fi
	CC="$(CC)" bash tests/memfn/run_arch_blind.sh

# [MEMFN] R4c: C12 (the emitted-form ratchet, tests/memfn/c12_ceilings.tsv),
# C13 (on_cand duplicability: declared UNREACHED until R4e) and C14 (shape
# bounds compiled against limits.def). Static plus one syntax-only compile.
test-memfn-forms:
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-forms.ran"; fi
	CC="$(CC)" bash tests/memfn/run_form_checks.sh

# [MEMFN] R4c: the VM hybrid handoff route's reach floor (integration.md
# §15.5): three witness patterns whose artifacts carry the route, each also a
# pattern of the oracle-verified tests/litscan/handoff.rxt. Seconds.
test-memfn-reach: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-reach.ran"; fi
	bash tests/memfn/run_handoff_reach.sh

# [MEMFN-ROWCON] N2's zero rules on a sample (K229, R-63): no kit row's
# predicate holds where its own contract declines the site. Also the matrix
# arm `n2sample`; it stands here so a red is seen on a clean tree. Builds its
# own -DMF_TRACE pcrec.
test-memfn-n2sample: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-n2sample.ran"; fi
	CC="$(CC)" bash tests/memfn/run_n2_sample.sh

# [XARCH-DEV] unit K0 (R-36): the kit's CPU target table -- its table check's
# verdict (memfn/tests/check_targets.sh), its entries against the design's
# rows spelled as literals (tests/memfn/targets_check.c), and the region and
# family-guard compile cells (target_seam.md §6.1, §8) on a kit-shaped
# fixture, gcc and clang. Seconds.
test-memfn-targets: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-targets.ran"; fi
	CC="$(CC)" bash tests/memfn/run_targets.sh

# [MEMFN] R4a: C15 (libpcrec.a exports only pcrec_ names, the kit's
# included) and C16 (every kit source file carries a D145 SPDX id and its
# provenance, agreeing with memfn/PROVENANCE.md), each with its planted
# witness run every time. Seconds; reads build/libpcrec.a and memfn/ only.
test-memfn-link: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-link.ran"; fi
	bash tests/memfn/run_link_checks.sh

# [MEMFN] R4a′: C11, the stamps' census — every artifact of a deterministic
# corpus-wide sample (five streams) carries <PREFIX>_MEMFN_FORMS "none" and a
# <PREFIX>_MEMFN_LIBC equal to the libc calls of its `-O0 -fno-builtin`
# object (`nm -u`), with K35 floors. About 40 s on the Mac.
test-memfn-stamps: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-stamps.ran"; fi
	CC="$(CC)" bash tests/memfn/run_libc_census.sh

# [MEMFN] RQ-3 (D155 item 9 + addendum 2): every artifact's
# <PREFIX>_SIMD_GUARDED_BYTES is at most its rendered SIMD rows' declared
# bounds (tests/memfn/simd_bounds.tsv), and a WITNESS build (this tree with
# -DPCREC_SIMD_WITNESS, a synthetic guarded block through the sink) emits the
# plain build's artifacts, blocks and stamp aside: no length decision sees a
# guarded byte. Builds the witness compiler, then a corpus sample at six arms.
test-memfn-guarded: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-guarded.ran"; fi
	CC="$(CC)" bash tests/memfn/run_simd_guarded.sh

# [MEMFN] R4e' batch 1 (R-13): C18, the floor rule's four legs and the
# guard lint, plus C9-x86, over every corpus pattern at -fmemfn-simd against
# -fno-memfn-simd (tests/memfn/run_simd_floor.sh; integration.md §R4.9.8).
test-memfn-simdfloor: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-simdfloor.ran"; fi
	CC="$(CC)" bash tests/memfn/run_simd_floor.sh

# [XARCH-DEV] U3: the D27 spec-first suite of the CPU-target scaffolding
# (tests/memfn/d27_region/, author d27region; landed by lane u3d27): the
# guard, the region and its headers, the counts and TARGETS stamps, the
# refusals and consumer translation units under gcc and clang, then its
# self-checked control. About 2 min at 4 jobs.
test-memfn-d27region: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-d27region.ran"; fi
	bash tests/memfn/run_d27_region.sh

# [MEMFN] span_pick 3.0b: the D27 spec-first suite of the framed phase-1
# ask's seam contract (tests/memfn/d27_frame/, author s1owed-d27; adopted by
# lane d27fix): mf_wdecide's replies against the define's and emit's own
# output over a generated site space, plain and traced kit, then its control
# (every check inverted: red) and its empty generator (the floors: red). The
# QUICK tier (gcc -O2), serial, about a minute; test-memfn-d27frame-full is
# the gcc + clang + ASan/UBSan tier, about 3 minutes, OPT-IN.
test-memfn-d27frame: all $(BUILD_DIR)/libpcrec_mftrace.a
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-d27frame.ran"; fi
	bash tests/memfn/run_d27_frame.sh

test-memfn-d27frame-full: all $(BUILD_DIR)/libpcrec_mftrace.a
	D27F_FULL=1 bash tests/memfn/run_d27_frame.sh

# [MEMFN] RQ-2 (D157): the PROBE build (-DPCREC_RANK_PROBE: every PRE/OFS
# predicate pcrec hands the kit, with the mf_pred.rank_* it carries, on
# stderr) over the corpus at three arms: since D172 S2 commit 6 every
# predicate carries rank_n 0 (the ranking is the kit's renderer interface;
# pcrec states none), and N4's FIND door holds. Seconds, plus the probe
# build.
test-memfn-rank: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-rank.ran"; fi
	CC="$(CC)" bash tests/memfn/run_rank.sh

# [MEMFN] R4c: C5, the per-arm pins (tests/memfn/pins/arms.tsv): every
# scalar arm the kit carries renders its fixed fixture sites
# (tests/memfn/arm_fixtures.c) to the pinned sha256, with a perturbed-fixture
# witness. A kit change that moves an arm re-pins it in its own commit.
# Seconds; reads build/libpcrec.a.
test-memfn-arms: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-arms.ran"; fi
	CC="$(CC)" bash tests/memfn/run_arm_pins.sh

# [MEMFN] R4c: C10's static half, DELEG_SITES (src/gen/memfn_sites.def)
# against D91's budgets and the kit's vocabulary, MF_P_INLOOP's one home and
# no by-value site description under src/, with planted controls. Seconds.
test-memfn-deleg: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-deleg.ran"; fi
	CC="$(CC)" bash tests/memfn/run_deleg_sites.sh

# [MEMFN-ROWCON] N4: the kit's ROW MANIFEST (tests/memfn/rows.tsv) against
# the rows an MF_TRACE build of the kit lists, each row's closed reach reason,
# each row's text signature in its witness's artifact and absent from its
# control's (the trace must agree with the text both ways), and the shape of
# the per-row floor file (tests/memfn/row_floors.tsv). Seconds; builds a
# traced kit and a traced pcrec in TMPDIR from build/libpcrec.a. Then the
# DECIDER CENSUS (span_pick.md rev 5.2, unit 1a): the declared deciders of
# tests/memfn/decider_census.tsv against the kit's sources, its backstop grep
# and two plants (tests/memfn/decider_census.py; well under a second).
# Then THE D252 CHECK (walk_loop.md rev 2 §10a, R-67 U1): no kit table, option,
# probe or environment read names a compiler, emitted compiler conditions only
# in their listed form writers, sizes read the whole text; four in-script
# controls (tests/memfn/compiler_agnostic_check.py, run by
# run_class_population.sh; about a second).
test-memfn-rows: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-rows.ran"; fi
	CC="$(CC)" bash tests/memfn/run_rows.sh
	python3 tests/memfn/decider_census.py --root .
	CC="$(CC)" bash tests/memfn/run_class_population.sh

# [MEMFN] R17-b' B1 (lane fdb1; docs/design/memfn/r17b_prime.md rev 3): the
# kit's FINDER TABLE and its B1 entries: the table's self-check and listing
# (R-MS4), form hashes (R-MS3), the method cards and sets (R-MS5), the set's
# channel (R-MS1, R-MS2), the finder shadow's decisions under no set, the
# full synthetic set and each read key removed in turn, the define-time
# query family (every fixture asked, the class against its define and an
# independent reading), and the pay rule's arithmetic grid. Seconds; builds
# a plain and a traced fixture driver in TMPDIR (tests/memfn/run_finder.sh).
test-memfn-finder: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-finder.ran"; fi
	CC="$(CC)" bash tests/memfn/run_finder.sh

# [MEMFN] R4a: G2, the kit's own tests (memfn/tests/, D27-blinded lane
# memfng2): the kit's rendered text against G2's own byte loop over a
# generated site space, with its planted-defect witnesses. The section runs
# the --quick tier (gcc, every site, quick subjects; ASan and the witnesses
# on a sampled third of the batches): about a minute on the Mac.
# test-memfn-g2-full is the whole run (gcc and clang, full subjects, every
# witness on every batch), about 25 minutes on the Mac: OPT-IN, never part
# of `make test`.
# The --quick tier's rows half links G2 against the TRACED library (the kit
# compiled with -DMF_TRACE) and holds each kit row to its g2_floor in
# tests/memfn/row_floors.tsv ([MEMFN-ROWCON] N4 follow-up).
$(BUILD_DIR)/libpcrec_mftrace.a: $(BUILD_DIR)/libpcrec.a $(KITSRCS) $(KITHDRS) tests/memfn/mk_mftrace_lib.sh
	CC="$(CC)" bash tests/memfn/mk_mftrace_lib.sh $@ $(BUILD_DIR)/libpcrec.a $(KITFLAGS)

test-memfn-g2: all $(BUILD_DIR)/libpcrec_mftrace.a
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-g2.ran"; fi
	G2_ROW_FLOORS=tests/memfn/row_floors.tsv bash memfn/tests/run_g2.sh --quick

test-memfn-g2-full: all $(BUILD_DIR)/libpcrec_mftrace.a
	bash memfn/tests/run_g2.sh

# [MEMFN] R-64 U1 (walk_vector.md 9.1's Check): THE RENDER DIFF, opt-in.
# Renders the SIMD forms' kit text (vany, vrun, mfind through G2's generators;
# V through build/pcrec) of RENDER_REF (a BUILT reference tree, typically a
# `git archive` of the parent commit) and of this tree, and diffs them: PASS
# iff 0 bytes moved. Not in TEST_SECTIONS (it needs a second tree); without
# RENDER_REF it prints SKIP. RENDER_REACH=1 reads this tree as RENDER_REF's
# planted copy (memfn/tests/g2_render_plant.py) and holds the plant's reach.
test-memfn-render: all
	@if [ -z "$(RENDER_REF)" ]; then echo "test-memfn-render: SKIP (set RENDER_REF=<a built reference tree>)"; \
	else bash memfn/tests/run_g2_render.sh $(if $(RENDER_REACH),--reach) "$(RENDER_REF)" .; fi

# [MEMFN] NEON V (neon_v.md 8.2): G2-N, the D27-blinded answer-and-read-bound
# test of artifacts compiled at -fmemfn-simd=armv8-a (memfn/tests/g2n/,
# lane g2n). Answers vs python re on guard-page subjects, the compile
# surface under +nosimd, and a floor on artifacts whose MEMFN_FORMS names
# span-vector@. On a host that is not arm64 it prints `g2n: SKIP ...` and a
# `g2n: DONE rc=0 skipped=1` trailer (LOUD in the log; NOT counted by
# make test: tests/lib/test_trailer.sh has no notion of a skip, so the touched
# marker reads the section as having run, r229 F8); the marker is touched either way. About 4 min on the Mac.
test-memfn-g2n: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-memfn-g2n.ran"; fi
	bash memfn/tests/g2n/run_g2n.sh

# [START-SET] (D148) the `start_set` fact's checks: C-SS* (the emitted start
# bytes of every forward DFA, seeded included, are a subset of the fact),
# NULLABLE => start_set.nullable, and the hand-written option witnesses, over
# every corpus block with its own options. ~20 s on the Mac dev box.
# Stage 2 (the VM hat) adds run_vmhat_checks.sh: the fixtures, the stamp/
# route/deny/table/mover-manifest checks and the every-startpos differential
# with the start-byte oracle. Stage 3 (the DFA hat) adds run_dfahat_checks.sh:
# its fixtures, the stamp/route/re-seed/table/deny/mover-manifest checks and
# the same differential under HAT=dfa. All three run; any failing fails the
# section.
# [COMPOUND] the compound tool's build-step unit checks (docs/design/
# compound.md §F; tests/compound/CLAUDE.md). B0: an [EMIT-ENTRIES] request
# leaves exactly its closure. `EVERY=8` keeps every 8th distinct corpus
# pattern (the full corpus is `EVERY=1`, ~6 min on the Linux dev box).
test-compound: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-compound.ran"; fi
	COMPOUND_ONLY= EVERY=$${EVERY:-8} bash tests/compound/run_compound_unit.sh

# [KIT-VERIFY] Z2 (docs/design/kit_notes/kit_proof.md §6.3, §6.4, §7): the `cover`
# row's verdicts on the harness-routed artifacts, the span slice's
# statements, and every answer against libpcre2 10.46's committed answers.
# tests/kitproof/.
test-kitproof: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-kitproof.ran"; fi
	bash tests/kitproof/run_cover.sh

# [ENTRY-TABLE] E1 (docs/design/compound_entries.md §3.6): the part-layout
# controls' checks -- the independent evaluator on the real object, the
# hand-written precedence and held fixtures, A1 disjointness, the attribute
# census and per-row populations, and I5's neutrality. tests/partlayout/.
test-partlayout: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-partlayout.ran"; fi
	bash tests/partlayout/run_partlayout_tests.sh

# [FINDALL-NEXT] the find-all iterator: its answer differential against
# libpcre2's global iteration and its ASan cells (tests/findall/).
test-findall: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-findall.ran"; fi
	bash tests/findall/run_findall_tests.sh

# [M4-SUBST] the subst artifact (compiled substitution, D173): its cells
# against pcre2_substitute, the generic arms, the template refusals and the
# header contract (tests/subst/).
test-subst: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-subst.ran"; fi
	bash tests/subst/run_subst_tests.sh

# [M4-SUBST] the D27 blinded corpus (tests/subst/d27/, lane substd27, adopted
# by lane substfix): eleven differential families against libpcre2 under
# ASan+UBSan, the API drivers, the CLI/header suite; scored by run_d27.sh.
test-subst-d27: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-subst-d27.ran"; fi
	bash tests/subst/run_d27.sh

# D164 B3 (docs/design/endmark.md §R.6): the `rev-end` walk's form table, its
# answers under three arms, the probe census, the gates and the declines.
test-endmark: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-endmark.ran"; fi
	bash tests/endmark/run_b3_checks.sh

test-startset: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-startset.ran"; fi
	@rc=0; bash tests/startset/run_startset_checks.sh || rc=1; \
	bash tests/startset/run_vmhat_checks.sh || rc=1; \
	bash tests/startset/run_dfahat_checks.sh || rc=1; exit $$rc

# [REVW.U L5-R0] tests/core/ — the unit tier's home for a check on a helper
# that belongs to no single feature (today: the saturating-arithmetic
# agreement, mrl.c/emit_vm.c/callgraph.c). One gcc invocation and one process
# spawn per subject (R0.4); fast enough to ride every `make test` run.
test-core: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-core.ran"; fi
	bash tests/core/run_core_tests.sh

# [M5.0 stage 3] module `unicode-props`: the generated table's staleness check,
# the shipped name set, the whole-code-point-space membership differential
# against libpcre2, and the oracle-free semantic invariants. See
# tests/uprops/CLAUDE.md for what each section can see that the others cannot.
#
# `ENC` SELECTS THE ENCODING ARM AND `make test` TAKES THE BYTE ONE ONLY.
# MEASURED: the `byte` arm is 33 s (45 properties, 256 code points a sweep)
# and the `utf8` arm is minutes (45 properties x 1.1M code points x two
# independent sweeps each), which is battery-scale, not `make test`-scale.
# Both arms check the same claim at different resolutions and the utf8 one is
# where the interesting disagreements live, so it is an opt-in target rather
# than dropped:
#
#     make test-uprops        # byte arm, rides `make test`
#     make test-uprops-utf8   # the whole code-point space, on demand
test-uprops: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-uprops.ran"; fi
	ENC=byte bash tests/uprops/run_uprops_tests.sh

# [UCP] module `ucp`'s own checks: the corpus against libpcre2 (tests/ucp's own
# oracle), the UCP sets against the committed 10.46 store, the byte-tier fold.
test-ucp: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-ucp.ran"; fi
	bash tests/ucp/run_ucp_tests.sh

# [CLS-TREE] S1: the class-matcher kit (src/gen/clskit.c) before any emitter
# calls it — the emitted forms compiled and checked on every code point over
# four populations, the population census, and the cross-check against
# studies/cls_tree_study/. See tests/clskit/CLAUDE.md.
test-clskit: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-clskit.ran"; fi
	bash tests/clskit/run_clskit_tests.sh

# [SUBST-CASE] the generated case map (src/core/case_tables.inc) held to the
# UCD's simple case mappings for EVERY scalar value, and to libpcre2 10.46's
# pcre2_substitute answers (the committed oracle store, `case-map` kind) except
# the 150 pinned points (D180); no libpcre2 needed at run time.
test-casemap:
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-casemap.ran"; fi
	python3 -I tests/oracle/case_map_check.py

test-uprops-utf8: all
	ENC=utf8 bash tests/uprops/run_uprops_tests.sh

test-resource: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-resource.ran"; fi
	RESOURCE_ONLY= bash tests/resource/run_resource_tests.sh

test-known-fail: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-known-fail.ran"; fi
	bash tests/known_fail/run_known_fail.sh

test-thread: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-thread.ran"; fi
	bash tests/thread/run_thread_tests.sh

# [TS-4] / [DD-14.FB] — the EMITTED MATCHER on a musl-default 128 KB thread
# stack. A SEPARATE target from test-thread above and deliberately NOT under
# ThreadSanitizer: TSan changes the stack a call needs, so a stack-fit question
# asked under it is a question about TSan. It runs in about a second and rides
# `make test`, unlike test-frame-buffer below, because what it checks is a
# standing property of every artifact this emitter produces rather than a
# measurement about one reservation.
#
# IT PRINTS ONE `KNOWN:` LINE ON A GREEN RUN, and that is not a wart. K33
# (docs/dev/known_issues.md) is a live defect that D73 chose to keep -- the
# call-bearing default entry does not fit a 128 KB thread -- so the arm that
# reproduces it is a PINNED state, and the script FAILS if it ever stops
# reproducing, because the record would then be out of date.
#
# [DD-10] ITS SECOND SCRIPT ASKS THE SAME OF THE COMPILER: pcrec_compile at the
# nesting cap, and on long chains, on a thread of docs/spec/limits.md §3.10's
# stated budget (~5 s, single-process, since K130's fix). The budget is
# measured at the default CFLAGS, so the script is told where CFLAGS came from
# and SKIPS otherwise.
test-stackdepth: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-stackdepth.ran"; fi
	bash tests/thread/run_stackdepth_tests.sh
	COMPILE_STACK_CFLAGS_ORIGIN='$(origin CFLAGS)' COMPILE_STACK_CFLAGS='$(CFLAGS)' bash tests/thread/run_compile_stack.sh

# [DD-14.FB] the caller-provided frame buffer's MEASUREMENTS, OPT-IN -- the
# same shape and the same reasoning as test-specimen below: section 2 reserves
# 2 x 64 MB of MAP_NORESERVE address space, drives it to its ceiling and builds
# 940 KB subjects, touching ~105 MB of resident memory. That is a measurement
# about a RESERVATION, and `make test`'s job is the population. The feature's
# standing checks ride `make test` already -- tests/recursion/framebuffer.rxt
# (behaviour), tests/codegen's [DD-14.FB] block (structure) and test-stackdepth
# above (the 128 KB thread).
#
#     make test-frame-buffer
test-frame-buffer: all
	bash tests/recursion/run_frame_buffer.sh

# [OPT-1] the TWO-TIER DEFAULT ENTRY. Section 2 compiles the whole .rxt corpus
# to hold every artifact's tier shape to its own stamps (split PROCS ways,
# default 4: ~30 s; ~160 s on one core), and sections 3-6 build and walk the
# tier boundary. In TEST_SECTIONS since 2026-12-30: while it was opt-in nothing
# ran it and it stood red for two months (lane tieredred).
test-tiered-entry: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-tiered-entry.ran"; fi
	bash tests/codegen/run_tiered_entry.sh

# [M4.7e] GATE-ON: the capture-span differential vs libpcre2 at a FIXED seed
# (fuzz.py's own default seed/patterns/subjects), wired into `make test`
# rather than staying manual-only like `make fuzz` -- a fixed seed is exactly
# as reproducible as any other differential in this tree, unlike the
# many-seed at-scale campaign (tests/fuzz/campaigns/), which stays a
# checkpoint-run instrument. SKIPS loudly (PC-3's own pattern) if
# libpcre2-8-0 is absent; see tests/fuzz/run_capturediff_gate.sh's header.
test-capturediff: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-capturediff.ran"; fi
	bash tests/fuzz/run_capturediff_gate.sh

# specfix (2026-11-21): tests/spec_mod0/run_spec_mod0.sh is the standalone D27 suite (spec-first:
# written blind of src/), and a `make test` section like any other: a registry row or a
# module landing that moves one of its pins now fails in the SAME change instead of
# reddening a suite nobody ran (13 of 14 red for months before this wiring; see
# docs/dev/lanes/specfix_report.md). It treats build/pcrec as a black box, so it does
# not rebuild beyond `all`; it SKIPS loudly (exit 0) if libpcre2-8 is not resolvable,
# PC-3's pattern, because every invariant in it is decided by libpcre2.
test-spec: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-spec.ran"; fi
	bash tests/spec_mod0/run_spec_mod0.sh

# [SPEC-CLEAN] docs/spec/ carries no build history (docs/spec/CLAUDE.md):
# tests/spec_history/ flags dated revision notes, ADDENDUM, walkbacks and
# panel/ruling narrative in docs/spec/*.md against an allowlist and a
# known-debt baseline. Reads text only, so it does not depend on `all`.
test-spec-history:
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-spec-history.ran"; fi
	bash tests/spec_history/run_spec_history.sh

# Opt-in (lane mechrot): the count/read-window census of tests/core/product_check.c,
# its mech rows and window widths (static, seconds, writes nothing). The MEASURED
# margin form needs two builds: `python3 scripts/count_window_census.py --margin ROW
# CLEAN_LOG PLANT_LOG` (its header). Not part of `make test`.
.PHONY: count-window-census
count-window-census:
	python3 -I scripts/count_window_census.py --selftest
	python3 -I scripts/count_window_census.py

# [PLAN-LINT] step 3: docs/dev/plan.md against the one row format its Policy
# section defines (scripts/plan_lint.sh, strict: no baseline, no warning tier),
# plus the planted-violation self-test. Reads text only, so it does not depend
# on `all`. The commit-time gate is `make hooks HOOKS=pre-commit`.
test-plan-lint:
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-plan-lint.ran"; fi
	bash tests/plan_lint/run_plan_lint.sh

# [DOC-INDEX] T1 (D192): the tracker accessor scripts/entry and its profile table
# (scripts/doc_profiles.py) against planted fixtures. Reads text only, so it does not
# depend on `all`. Unit 1 adds doc_lint's decisions profile; T2 folds plan_lint in.
test-doc-lint:
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-doc-lint.ran"; fi
	bash tests/doc_lint/run_doc_lint.sh
	python3 -I scripts/doc_census.py --check

# CLAUDE.md files are orientation guides, not history or notes (Frank,
# 2026-10-22): scripts/check_claudemd_size.sh --all over the tree (limits in
# its one table) plus its sabotage self-test. Text only, no dependence on
# `all`. The commit-time gate is the pre-commit hook's --staged row.
test-claudemd-size:
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-claudemd-size.ran"; fi
	bash tests/claudemd_size/run_claudemd_size.sh

# [FINDINGS] the findings seam's own checks. Step B3 (lane `findb3`) built the
# analyzer prototype (scripts/pcrec_analyze.py); step B6 (lane `findb6`)
# ported it to `analyze/` -> $(BUILD_DIR)/pcrec-analyze, the zero-dependency
# C end state every generator now invokes (implement-then-replace). Step B1
# (lane `findb1`) adds the compiler side — tests/findings/run_findings_tests.sh: the
# embedded default's values against RUNEST's pinned dump and an independent
# python normalization, the store's text against its source, the pre-parsed
# table against the library reader's own parse, the `<PREFIX>_FINDINGS` stamp
# and its rx_info mirror, and the structural rule that no reader tests a rate
# (design §8.1, §11.4, §11.6, §11.7). With a compiler-side suite in it, the
# section joins TEST_SECTIONS as B3's report asked B1 to do, and depends on
# `all`. Verdict per BOILERPLATE/[r2 S-F13]: `*** [test-findings] Error`.
test-findings: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-findings.ran"; fi
	bash tests/findings/run_findings_tests.sh
	python3 tests/findings/run_analyzer_tests.py
	python3 tests/findings/run_analyzer_pinned.py

# [KNOW-SRC] K3 (docs/design/measure_sets.md rev 3 §9.6, §9.7): ROUND-TRIP
# IDENTITY for the analysis kind — R1 (load->list->load keeps the item
# digest), R2 (list->load->list is a fixed point), R3 (the canonical view and
# the original read as one document by analyze/'s INDEPENDENT reader) and R5
# (pcrec's decoded view = that reader's decode of the file), plus the
# loader's refusal of a derived view fed back, over the shipped bundles and
# the fixtures. ~2 s. Verdict: `*** [test-knowledge] Error`.
test-knowledge: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-knowledge.ran"; fi
	bash tests/knowledge/run_knowledge_tests.sh

# [TT-1] make smoke — MEASURED <60s inner-loop subset (docs/testing.md
# "Tiered testing" has the per-section numbers this was chosen from). The
# three slow sections are deliberately OUT: test-corpus (~304s), test-reject
# (~55s, which alone would eat the whole budget) and test-spec (~27s, which
# would leave the total too close to 60s to survive ordinary run-to-run
# variance — see the docs section for the arithmetic). What's IN runs the
# real section targets, not a weakened subset of any of them.
#
# SMOKE_FLOOR is a LITERAL, kept independent of SMOKE_SECTIONS on purpose
# (project lesson, memory: pcrec-check-design-lessons — every check here
# that failed shared a source with the thing it controlled). $$ran below is
# counted by the loop actually running each entry in SMOKE_SECTIONS, so it
# tracks the list; SMOKE_FLOOR does not auto-follow it, which is what makes
# shrinking the list (accidentally or not) without updating SMOKE_FLOOR in
# the same commit a loud, failing gate instead of a silent shrink.
SMOKE_SECTIONS = test-cli test-registry test-parse test-codegen test-known-fail test-thread
SMOKE_FLOOR    := 6

smoke: all
	@ran=0; \
	for sec in $(SMOKE_SECTIONS); do \
	    $(MAKE) --no-print-directory $$sec || exit 1; \
	    ran=$$((ran+1)); \
	done; \
	if [ "$$ran" -lt $(SMOKE_FLOOR) ]; then \
	    echo "smoke: FLOOR TRIPPED — ran $$ran section(s), expected at least $(SMOKE_FLOOR)." >&2; \
	    echo "smoke:   SMOKE_SECTIONS shrank without SMOKE_FLOOR being updated to match." >&2; \
	    echo "smoke:   Restore the missing section(s); if the shrink is deliberate, update" >&2; \
	    echo "smoke:   BOTH SMOKE_FLOOR here AND docs/testing.md's smoke composition in the" >&2; \
	    echo "smoke:   same commit." >&2; \
	    exit 1; \
	fi; \
	echo "smoke: ran $$ran/$(SMOKE_FLOOR) sections ($(SMOKE_SECTIONS))."

# `make strict` — R5-Q1, answered 2026-08-10: OPT-IN, never the default.
#
# The question was whether to adopt -Werror. The reason it matters is that the
# project already HAS a warnings-as-errors gate and acquired it by ACCIDENT:
# tests/codegen/run_trie_identity.sh compiles the whole tree and fails on any
# warning, and R7 measured that this accident was, for a while, the only thing
# catching one class of offset bug. A guard nobody chose is a guard nobody
# maintains.
#
# Not the default, because gcc's warning set moves between releases and a
# stranger's `make` must not fail on their newer compiler's new opinion — the
# same moving-target argument D26 makes about PCRE2. So: a target you ask for.
#
# It also promotes the ONE warning ext.c's header cares about. Every doorway
# function is `noreturn` today and that is TRUE today; when SR-6 lands the first
# module handler one of them starts returning and gcc warns. Under `make strict`
# that becomes an error at the exact moment the claim stops being true, which is
# what that comment has wanted since R5 disproved its "this fails the build".
# It writes NOTHING and touches build/ not at all — objects go to /dev/null. The
# first version ran `make clean` first, which deleted build/pcrec out from under
# a `make test` running in another shell and turned that suite into a screenful
# of exit-126 "HARNESS FAILURE" lines. A diagnostic target that can break a
# concurrent run is a trap; this one is safe to invoke at any time.
# [M6.5.2] -Wshadow JOINS THE GATE, and it is a row this lane earned rather
# than a tidy-up. `-Wall -Wextra` does not include it, and a local named after
# an enclosing parameter is a silent miscompile of exactly the shape this
# emitter is exposed to: a new arm declared `const unsigned entry = ...` for a
# seam-entry id, shadowing `vm_emit`'s LABEL parameter of the same name, and
# every `^(a)\1$`-shaped artifact came out with a DUPLICATE LABEL and would
# not compile. The corpus caught it inside one run — but a shadowed variable
# that happens to hold a PLAUSIBLE value is the version that does not get
# caught, and this gate makes the whole class a compile error.
#
# The tree was measured clean under it before it was added (0 warnings across
# every source plus cli/main.c), so this costs nothing today and refuses the
# next one.
# [FINDINGS] B1: scripts/findgen.c (scripts/ksgen.c since [KNOW-SRC] K2), the store's generator, is checked
# beside the library.
strict:
	@set -e; for f in $(LIBSRCS) scripts/ksgen.c cli/main.c analyze/main.c analyze/count.c; do \
	    $(CC) $(ALLFLAGS) -Wshadow -Werror -c -o /dev/null $$f; \
	done; \
	for f in $(KITSRCS) $(SHAREDSRCS); do \
	    $(CC) $(KITFLAGS) -Wshadow -Werror -c -o /dev/null $$f; \
	done
	@$(MAKE) -q --no-print-directory CC="$(CC)" $(BUILD_DIR)/libpcrec.a $(BUILD_DIR)/targets.check || { echo "strict: $(BUILD_DIR)/libpcrec.a or $(BUILD_DIR)/targets.check is STALE (older than its sources): run a plain \`make CC=$(CC)\` first; strict reads the build and writes nothing"; exit 1; }
	@TARGETS_GCC="$(CC)" LIBPCREC="$(BUILD_DIR)/libpcrec.a" bash memfn/tests/check_targets.sh >/dev/null || { echo "strict: the kit's target table check did not pass:"; TARGETS_GCC="$(CC)" LIBPCREC="$(BUILD_DIR)/libpcrec.a" bash memfn/tests/check_targets.sh; exit 1; }
	@echo "strict: whole tree compiles clean with -Werror -Wshadow; the kit's target table check passes"

# D48 addendum 1: the clean-up tools' self-tests (scripts/saferemove.py and its four users) run with the suite, unlike the
# other scripts' tests: they delete files, and no other run would notice a break. Reads and writes only directories of its own
# under the scratch root. Text, git and python only, so it does not depend on `all`. ~4 min, most of it wtprune.test's.
test-remover:
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-remover.ran"; fi
	bash scripts/tests/wtprune.test
	@if [ ! -r /proc/self/cwd ]; then echo "SKIP: test-remover: no /proc here, the tools keep everything (tmpdir.sh.test, scratchprune.test, borrowtree.test)"; \
	else bash scripts/tests/tmpdir.sh.test && bash scripts/tests/scratchprune.test && bash scripts/tests/borrowtree.test; fi

# Self-tests for scripts/ (watchdog today), run ON CHANGE via make dependency
# rather than per suite run — opt-in like strict, never part of `make test`
# (Frank, 2026-08-16; decisions.md D48; the mechanism is scripts/Makefile's
# one derived pattern rule).
testscripts:
	$(MAKE) -C scripts test

# ---------------------------------------------------------------------------
# SAN-1: the sanitizer + lint battery (docs/dev/plan_completed.md [SAN-1], R7/T-3 carry).
#
# OPT-IN like `make strict` — never part of `make test`, never default, writes
# nothing to the source tree, safe to run alongside `make test` (separate
# BUILD_DIR trees, D2 plain-make holds). BOTH AXES on ubsan/asan: the COMPILER
# (this BUILD_DIR's pcrec + libpcrec.a + every test-driver .c the suite
# builds, via SANFLAGS) and the COMPILEE (every generated matcher the harness
# compiles, via GENCFLAGS — see docs/testing.md's "Sanitizer + lint battery"
# section for the compile-site audit: which suites already honored GENCFLAGS
# and which needed plumbing).
#
# TSan already lives in tests/thread (make test); it is deliberately NOT
# re-run here — combining ASan/UBSan instrumentation with an already-TSan'd
# build is not how sanitizers compose on this toolchain, and the thread
# suite's own two checks are the right home for concurrency bugs. See
# docs/testing.md for the full exclusion list and reasoning (bench, mech,
# fuzz, spec_mod0, probes).

# [TT-9] SAN_SCRIPTS — the ONE list `ubsan`/`asan`/`san` all read, rather
# than each carrying its own copy of the `for s in ...; do` list (which is
# exactly how they silently disagreed before: wave B+C's first patch added
# tests/recursion/run_recursion_diff.sh to `ubsan`'s copy only, and `san`
# never ran it). See tests/lib/san_scripts.txt for the full note and why a
# manifest file rather than a Makefile-only list — it also needs to be
# readable, unparsed, by tests/codegen/run_codegen_tests.sh's [TT-9]
# structural check, which asserts every `tests/*/run_*_diff.sh` in the tree
# is either in this file or in an EXCLUSION list with a reason.
SAN_SCRIPTS := $(shell grep -vE '^[[:space:]]*(\#|$$)' tests/lib/san_scripts.txt)

UBSAN_DIR   := build-ubsan
UBSAN_CFLAGS := -O1 -g -fsanitize=undefined -fno-sanitize-recover=undefined -DPCREC_SANITIZED
UBSAN_ENV    = PCREC=$(CURDIR)/$(UBSAN_DIR)/pcrec CC=$(CC) \
               LIBPCREC=$(CURDIR)/$(UBSAN_DIR)/libpcrec.a \
               LIBA=$(CURDIR)/$(UBSAN_DIR)/libpcrec.a \
               GENCFLAGS="-O1 -std=gnu11 -Wall -Wextra $(UBSAN_CFLAGS)" \
               SANFLAGS="$(UBSAN_CFLAGS)" \
               UBSAN_OPTIONS="print_stacktrace=1:halt_on_error=1" \
               PROCS=$${PROCS:-$$(bash tests/lib/procs_default.sh)}

# [M6.4.4] `tests/codegen/run_atomic_identity.sh` is deliberately ABSENT
# from both sanitizer lists as well as from `make test`. It never runs a
# generated matcher (it compares emitted C as TEXT), so it has no compilee
# axis at all, and the only thing it would instrument is a compiler built
# from the PINNED PRE-MODULE COMMIT — code that is not in this tree.
# `make test-atomic-identity` still honours SANFLAGS for anyone who wants
# that particular measurement on purpose.
ubsan:
	bash scripts/boxlock run --label ubsan -- $(MAKE) --no-print-directory ubsan-locked

ubsan-locked:
	@echo "== ubsan: building the compiler axis at $(UBSAN_DIR)/ =="
	$(MAKE) BUILD_DIR=$(UBSAN_DIR) CFLAGS="$(UBSAN_CFLAGS)" all
	@echo "== ubsan: running the suite, both axes instrumented =="
	@set -e; \
	for s in $(SAN_SCRIPTS); do \
	    echo "-- ubsan: $$s --"; \
	    env $(UBSAN_ENV) bash "$$s" || exit 1; \
	done
	@echo "ubsan: suite green under -fsanitize=undefined, both axes"

# [K54 RESOLUTION, 2026-09-14] gcc's Darwin LSan (Homebrew gcc-16 16.2.0,
# arm64) HANGS every sanitized process AT EXIT under detect_leaks=1 —
# near-100% CPU, never returns (240s+ measured on a trivial pattern; the
# IDENTICAL call returns in 0.07s at detect_leaks=0). That hang, not
# interceptor slowness, was K54's "pathologically slow" — root-caused by
# lane santriage2 (build/battery_20260913_183914/triage/, now
# docs/dev/lanes/santriage2_report.md) after two multi-hour battery kills
# (2026-09-09, 2026-09-14). So the leak tier is disabled ON DARWIN ONLY,
# one derivation consumed by ASAN_ENV and SAN_ENV both (never two
# hand-copies). Linux keeps detect_leaks=1 unchanged: the leak tier is live
# there (K26, closed 2026-12-23 by a deliberate-leak control).
# Revisit when a gcc release's Darwin LSan survives `int main(){}` at exit.
UNAME_S := $(shell uname -s)
ifeq ($(UNAME_S),Darwin)
SAN_DETECT_LEAKS := 0
else
SAN_DETECT_LEAKS := 1
endif

ASAN_DIR    := build-asan
# [r163 R-1] -DPCREC_ARENA_POISON: every ASan tree is the arena's POISON
# variant (src/core/arena.c `pcrec_arena_top`), so a pointer stranded above a
# released arena-top mark is a use-after-free ASan reports, not a reused
# tail nothing sees. No emitted byte depends on it (docs/testing.md, "The
# setjmp-memory gate").
ASAN_CFLAGS := -O1 -g -fsanitize=address,leak -DPCREC_ARENA_POISON -DPCREC_SANITIZED
# The memory guard of a sanitized compiler (pcrec_run --hostile, vlb_accept.py): ASan
# keeps up to 256 MB of freed blocks, and K221's extra moves fill that, so a 1.6 MB
# listing takes 624 MB where a normal build takes 66. The guard is for runaways, which
# pass 1 GB in seconds; 512m stays the bound of every other run.
ASAN_RUNMEM := 1g
ASAN_ENV     = PCREC=$(CURDIR)/$(ASAN_DIR)/pcrec CC=$(CC) \
               LIBPCREC=$(CURDIR)/$(ASAN_DIR)/libpcrec.a \
               LIBA=$(CURDIR)/$(ASAN_DIR)/libpcrec.a \
               GENCFLAGS="-O1 -std=gnu11 -Wall -Wextra $(ASAN_CFLAGS)" \
               SANFLAGS="$(ASAN_CFLAGS)" \
               ASAN_OPTIONS="detect_leaks=$(SAN_DETECT_LEAKS)" \
               LSAN_OPTIONS="" \
               PCRECRUNMEM="$(ASAN_RUNMEM)" \
               PROCS=$${PROCS:-$$(bash tests/lib/procs_default.sh)}

# K7 (docs/dev/known_issues.md) has NO automated repro in `make test` today — it
# is reproduced only by hand (`ulimit -v ...; pcrec -p rx ... 'a{0,65535}'`)
# and by the probes/spec-writer measurements the entry cites. There is
# therefore nothing K7-shaped to exclude here; see docs/testing.md for the
# valgrind-memcheck note recorded anyway, in case a K7 repro is ever added to
# the standing suite and hits the same rlimit-vs-ASan-shadow-memory conflict.
asan:
	bash scripts/boxlock run --label asan -- $(MAKE) --no-print-directory asan-locked

asan-locked:
	@echo "== asan: building the compiler axis at $(ASAN_DIR)/ =="
	$(MAKE) BUILD_DIR=$(ASAN_DIR) CFLAGS="$(ASAN_CFLAGS)" all
	@echo "== asan: running the suite, both axes instrumented =="
	@set -e; \
	for s in $(SAN_SCRIPTS); do \
	    echo "-- asan: $$s --"; \
	    env $(ASAN_ENV) bash "$$s" || exit 1; \
	done
	@echo "asan: suite green under ASan+LSan, both axes"

# ---------------------------------------------------------------------------
# [TT-7]: ONE combined ASan+UBSan axis, in place of running `ubsan` and
# `asan` back to back (docs/dev/chain_profile.md candidate (a), 2026-08-23:
# 32m35s + 42m25s = 75m00s measured for the two separate passes at m65 —
# two rebuilds, two full 26-script suite passes, for two sanitizer families
# that gcc/clang support combining in one build). The reason the Makefile's
# OWN comment above (lines 576-580) gives for keeping axes separate is about
# TSan ("combining ASan/UBSan instrumentation with an already-TSan'd build
# is not how sanitizers compose on this toolchain") — that says nothing
# about combining ASan and UBSan WITH EACH OTHER, which is a routine,
# well-supported combination in general. `tests/thread/` stays excluded
# here for the SAME TSan reason `ubsan`/`asan` exclude it, unchanged.
#
# `ubsan:`/`asan:` above are UNTOUCHED and stay available as opt-in singles
# if the combined axis is not adopted; this target is purely additive. The
# adoption call itself is PENDING a real timing run on this box (docs/dev/
# tt7_combined_axis.md and docs/testing.md's "[TT-7] combined axis"
# subsection record the pending decision and what would flip it).
SAN_DIR     := build-san
# Mirrors UBSAN_CFLAGS (-fsanitize=undefined -fno-sanitize-recover=undefined)
# and ASAN_CFLAGS (-fsanitize=address,leak) combined onto one sanitizer list.
# The two single-axis CFLAGS differ in exactly one place beyond their
# sanitizer lists: UBSAN_CFLAGS carries -fno-sanitize-recover=undefined and
# ASAN_CFLAGS does not. That flag only affects the `undefined` sanitizer (it
# is meaningless to `address`/`leaf`), so it is safe to carry into the
# combined flags unconditionally -- it keeps UBSan's "first-hit abort with a
# stack trace" property (the same reason `ubsan:` itself sets it) without
# changing ASan/LSan's behavior at all. Both single axes already share
# -O1 -g, so there is nothing else to reconcile.
SAN_CFLAGS  := -O1 -g -fsanitize=address,undefined,leak -fno-sanitize-recover=undefined -DPCREC_ARENA_POISON -DPCREC_SANITIZED
# UBSAN_ENV and ASAN_ENV set DIFFERENT *_OPTIONS env vars
# (UBSAN_OPTIONS="print_stacktrace=1:halt_on_error=1" vs
# ASAN_OPTIONS="detect_leaks=1" + LSAN_OPTIONS=""); a combined run needs
# both exported together, unremarkable but a real wiring step.
SAN_ENV      = PCREC=$(CURDIR)/$(SAN_DIR)/pcrec CC=$(CC) \
               LIBPCREC=$(CURDIR)/$(SAN_DIR)/libpcrec.a \
               LIBA=$(CURDIR)/$(SAN_DIR)/libpcrec.a \
               GENCFLAGS="-O1 -std=gnu11 -Wall -Wextra $(SAN_CFLAGS)" \
               SANFLAGS="$(SAN_CFLAGS)" \
               UBSAN_OPTIONS="print_stacktrace=1:halt_on_error=1" \
               ASAN_OPTIONS="detect_leaks=$(SAN_DETECT_LEAKS)" \
               LSAN_OPTIONS="" \
               PCRECRUNMEM="$(ASAN_RUNMEM)" \
               PROCS=$${PROCS:-$$(bash tests/lib/procs_default.sh)}

# Same suite list as `ubsan:`/`asan:` (tests/thread/ excluded, same TSan
# reason; see docs/testing.md's Exclusions section for the full rationale).
#
# [TT-12] STEP 1 item 3: the 34-script loop runs through tests/lib/
# run_san_group.sh's bounded job pool (SAN_PROCS, default 4) rather than
# strictly serially. Measured (docs/dev/lanes/tt12b_report.md): the D77
# concurrent-vs-sequential check on the five whole-corpus identity scripts
# found no shared-resource contention (each isolates itself with its own
# `mktemp -d` and only ever READS $PCREC), so this is safe by the same
# argument tests/lib/run_group.sh's own header already makes for its
# smaller groups. NOT tests/lib/run_group.sh itself — that script's
# GROUP_PROCS is a real throttle only at exactly 1 (serial); above that it
# launches its whole group unthrottled, which is fine for its own 2-3-
# script call sites but would stack san's 34 scripts (several already
# internally parallel at PROCS=tests/lib/procs_default.sh's default) into
# the same K44-shaped
# oversubscription this project is retiring elsewhere.
san:
	bash scripts/boxlock run --label san -- $(MAKE) --no-print-directory san-locked

san-locked:
	@echo "== san: building the compiler axis at $(SAN_DIR)/ =="
	$(MAKE) BUILD_DIR=$(SAN_DIR) CFLAGS="$(SAN_CFLAGS)" all
	@echo "== san: running the suite, both axes instrumented, SAN_PROCS=$${SAN_PROCS:-4} =="
	@env $(SAN_ENV) SAN_GROUP_PROCS=$${SAN_PROCS:-4} bash tests/lib/run_san_group.sh $(SAN_SCRIPTS)
	@echo "san: suite green under -fsanitize=address,undefined, both axes"

# `make lint` — static analysis survey (SAN-1 item 3). Adopts what earns its
# place, records rejections with reasons (OPT-A's convention). Degrades
# loudly-but-gracefully per tool, the PC-3 libpcre2-absent SKIP pattern:
# a stranger's box differs and the target must stay green either way.
lint:
	bash scripts/boxlock run --label lint -- $(MAKE) --no-print-directory lint-locked

lint-locked:
	@echo "== lint: gcc -fanalyzer =="
	@if $(CC) -fanalyzer -fsyntax-only -x c -std=gnu11 - < /dev/null >/dev/null 2>&1; then \
	    set -e; for f in $(LIBSRCS) scripts/ksgen.c cli/main.c; do \
	        $(CC) $(ALLFLAGS) -fanalyzer -c -o /dev/null $$f; \
	    done; \
	    for f in $(KITSRCS) $(SHAREDSRCS); do \
	        $(CC) $(KITFLAGS) -fanalyzer -c -o /dev/null $$f; \
	    done; \
	    echo "lint: gcc -fanalyzer: whole tree analyzed clean ($(words $(LIBSRCS)) + $(words $(KITSRCS)) kit + $(words $(SHAREDSRCS)) shared + 1 files)"; \
	else \
	    echo "lint: SKIP gcc -fanalyzer: $(CC) does not support -fanalyzer on this box"; \
	fi
	@if command -v clang-tidy >/dev/null 2>&1; then \
	    echo "lint: clang-tidy found but NOT adopted here -- see docs/testing.md rejection note"; \
	else \
	    echo "lint: SKIP clang-tidy: not installed"; \
	fi
	@if command -v cppcheck >/dev/null 2>&1; then \
	    echo "lint: cppcheck found but NOT adopted here -- see docs/testing.md rejection note"; \
	else \
	    echo "lint: SKIP cppcheck: not installed"; \
	fi
	@if command -v clang >/dev/null 2>&1; then \
	    echo "lint: clang found but not used as a second compiler here -- see docs/testing.md rejection note"; \
	else \
	    echo "lint: SKIP clang: not installed"; \
	fi
	@echo "lint: done"

# [REVW.U L5-R1] THE ALLOCATION-FAILURE INJECTOR, opt-in and NOT part of
# `make test`. The `make ubsan`/`make asan` shape one axis over — a SEPARATE
# BUILD_DIR (never touching build/) built with ONE extra flag, `-include`ing
# tests/core/alloc_inject.h ahead of every source file so every raw
# malloc/calloc/realloc/strdup call becomes a call the check driver
# (tests/core/alloc_check.c) can steer to fail on a CHOSEN Nth call.
# Nothing under src/, cli/ or lib/ is edited by this target.
#
# See docs/dev/reviews/lens_reports/lens5_unit_seams.md R1 (reclassified
# from lens 8's assumed DESIGN-EVENT to LOCAL on this exact spelling) and
# tests/core/alloc_inject.h's own header for the full mechanism.
ALLOC_DIR := build-alloc
alloc:
	bash scripts/boxlock run --label alloc -- $(MAKE) --no-print-directory alloc-locked

alloc-locked:
	@echo "== alloc: building the allocation-failure-injected axis at $(ALLOC_DIR)/ =="
	@# LIBRARY ONLY, not `all`: build-alloc/pcrec (the CLI) would need the
	@# same $(ALLOC_DIR)/pcrec_inject_* symbols the library does, and
	@# nothing defines them except tests/core/alloc_check.c — which is
	@# the CHECK, never linked into a CLI binary. The library is the one
	@# artifact this axis exists to produce.
	$(MAKE) BUILD_DIR=$(ALLOC_DIR) CFLAGS="-O1 -g -include $(CURDIR)/tests/core/alloc_inject.h" $(ALLOC_DIR)/libpcrec.a
	@echo "== alloc: running the injector check =="
	LIBPCREC=$(CURDIR)/$(ALLOC_DIR)/libpcrec.a bash tests/core/run_alloc_tests.sh
	@echo "alloc: every forced allocation failure was diagnosed, not aborted"

# [ARENA-SCOPES] T1 `memgate`: the per-compile memory and cost gate (tests/core/memgate/CLAUDE.md). OPT-IN, never in
# `make test`: builds MEMGATE_BASE (a git ref, default main) and this tree as two sides under MEMGATE_OUT, then compares
# them compile by compile: peak live heap and attempt-arena block high-water (`peak`), the growth ladder's refusals
# (`rungs`, must read IDENTICAL), user-mode instruction counts (`instr`). Holds the box lock (a sweep of ~7,400 compiles
# per side). MEMGATE_BOUND = the unit's predicted per-compile peak delta in bytes.
MEMGATE_BASE ?= main
MEMGATE_OUT ?= $(PCREC_TMPDIR)/memgate
MEMGATE_BOUND ?= 0
.PHONY: memgate memgate-locked
memgate:
	bash scripts/boxlock run --label memgate -- $(MAKE) --no-print-directory memgate-locked

memgate-locked:
	python3 -I tests/core/memgate/test_verdicts.py
	python3 -I tests/core/memgate/memgate.py prep $(MEMGATE_OUT)/base --ref $(MEMGATE_BASE) --repo $(CURDIR)
	python3 -I tests/core/memgate/memgate.py prep $(MEMGATE_OUT)/tree --tree $(CURDIR)
	rc=0; \
	python3 -I tests/core/memgate/memgate.py peak $(MEMGATE_OUT)/base $(MEMGATE_OUT)/tree $(MEMGATE_OUT)/peak --bound $(MEMGATE_BOUND) || rc=1; \
	python3 -I tests/core/memgate/memgate.py rungs $(MEMGATE_OUT)/base $(MEMGATE_OUT)/tree $(MEMGATE_OUT)/rungs || rc=1; \
	python3 -I tests/core/memgate/memgate.py instr $(MEMGATE_OUT)/base $(MEMGATE_OUT)/tree $(MEMGATE_OUT)/instr || rc=1; \
	exit $$rc

# [CHECKERS] the D27 blinded spec-first cells (tests/checkers_d27/, authors u2fd27/u2fd27b, wired by lane
# u2fwire): ~140k cells over the caller-visible promises of docs/design/checkers/checkers_d27_extract.md (answers vs
# libpcre2, engine choice, refusals and their pattern offsets, the size caps). Its own TEST_SECTIONS member
# (ruled 2026-12-06, ~1-4 min). SKIPS LOUDLY without libpcre2-8.so.0; workers = PROCS (default
# tests/lib/procs_default.sh); writes under the temp root only, never the source tree.
test-checkers-d27: all
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-checkers-d27.ran"; fi
	bash tests/checkers_d27/run_checkers_d27.sh

# [CLOUD-SUITE] `test-alloc`: the allocation-failure injector as a `make test` section. It was opt-in (`make alloc`, a
# battery stage) only because nothing ran it by default; what it checks is COMPILER-INDEPENDENT -- every forced
# malloc/calloc/realloc/strdup failure inside pcrec_compile is diagnosed (rc -1 + a message), never an abort -- so a
# newer gcc's opinion cannot move it (unlike `strict`/`lint`, whose subject IS the compiler's opinion and which stay
# opt-in, R5-Q1). ~60 s, a library-only build in its own tree (`build-alloc/`). `make alloc` is unchanged (boxlocked).
test-alloc:
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/test-alloc.ran"; fi
	$(MAKE) --no-print-directory alloc-locked

# [CLOUD-SUITE] the compiler-opinion gates as cloud shard members, NOT TEST_SECTIONS members (R5-Q1: a stranger's
# `make test` must not fail on a newer gcc's new opinion). tests/ci/cloud_test_shards.tsv's `# extras=` header names
# them; tests/ci/check_shards.sh holds them to one shard of their own. `lint-locked` skips the box lock a cloud
# runner has no use for.
cloudgate-strict:
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/cloudgate-strict.ran"; fi
	$(MAKE) --no-print-directory strict

cloudgate-lint:
	@if [ -n "$(TEST_TRAILER_DIR)" ]; then mkdir -p "$(TEST_TRAILER_DIR)" && touch "$(TEST_TRAILER_DIR)/cloudgate-lint.ran"; fi
	$(MAKE) --no-print-directory lint-locked

# [CHK-2] THE ANSWER-IDENTITY SWEEP + FORM CENSUS: every optimization-axis
# deny/force flag (docs/spec/tuning.md §2, bits 4-31 — DERIVED from
# lib/pcrec.h with no upper bound, never a hard-coded range: a `4-15` here
# filtered [OPT-K]'s bit 16 away before comparing, and would have done the
# same to [ENG-ABS]'s bit 17) plus the coarse
# `--engine=` axis, swept over the WHOLE `.rxt` corpus and compared per-case
# against the default build (tests/axes/run_axes.sh); the form census's
# floors + required synthetic witnesses over the stamp vocabulary
# (docs/spec/match_api.md §6.3, tests/codegen/run_form_census.sh). OPT-IN,
# same shape as `make strict`/`make ubsan`: never part of `make test`, never
# default, writes nothing outside its own temp dir. ~13 full corpus passes —
# see docs/testing.md "Answer-identity sweep" for the measured runtime and
# how to read a failure. `AXES=` (run_axes.sh) restricts to a subset for a
# quick local check. Both sweeps run under ONE hold of the box lock
# ([runkit], scripts/boxlock: waits for a holder, nests inside a battery or a
# chainrun heavy stage; PCREC_BOXLOCK=0 opts out).
# (lane armfloor, 2026-12-15) the recipe's last step is tests/axes/run_arm_floors.sh: emit_sweep.py --arms start's per-arm DIFFER floors over the corpus (~7 min).
test-axes: all
	bash tests/axes/giveup1_key_check.sh
	bash scripts/boxlock run --label test-axes -- bash -c 'bash tests/axes/run_axes.sh && PROCS=$${PROCS:-$$(bash tests/lib/procs_default.sh)} bash tests/codegen/run_form_census.sh && bash tests/memfn/run_d3floor.sh && bash tests/axes/run_arm_floors.sh'

# [GROWTH-SWEEP] extreme depth / length / memory cells that must REFUSE cleanly,
# never crash (tests/growth/, docs/testing.md "Growth sweep"). OPT-IN like
# test-axes: it is long (about 1,600 cells, up to 5 runs each (the count varies: a ladder rung is skipped under twice the pattern's bytes), then the library-mode
# series under ASan+LSan), so it is NOT in `make test`; the depth arm alone is
# in `make test-stackdepth`. Known-red cells (the `red` column of
# tests/growth/cells.tsv) are listed, not failures; one that starts passing fails the sweep (the ratchet).
# Two stages under ONE box-lock hold: the CLI-per-cell runner against build/,
# then LIBRARY mode (one process, every cell, memory caps set in it) against
# the ASan tree build-asan/ built the way `make asan` builds it.
test-growth: all
	bash scripts/boxlock run --label test-growth -- bash tests/growth/run_growth.sh

# [ART-SIZE] THE K-SWEEP IDENTITY GATE. `--unroll=K` is a VALUE axis, not a
# `PCREC_(NO|FORCE)_*` bit, so `run_axes.sh` — which derives its list from
# those bits — has never swept it, and until this target NO gate proved any K
# answer-identical. Opt-in for the same reason test-axes is: one full corpus
# run per rung. [CHK-2] item (c) folds value axes into the generic sweep; this
# row is its named trigger and this target is the gate meanwhile.
test-ksweep: all
	bash scripts/boxlock run --label test-ksweep -- bash tests/axes/run_ksweep.sh

# [MEMFN] R-44: THE D3 PCREC-ARTIFACT FLOOR (tests/memfn/run_d3floor.sh, d3_floor.tsv). Opt-in like test-axes, whose
# recipe also runs it (the battery's axes stage): MEASURED about 120 s at -j4, over a `make test` section's 60 s.
test-memfn-d3floor: all
	bash scripts/boxlock run --label test-memfn-d3floor -- bash tests/memfn/run_d3floor.sh

# The sabotage detection matrix (MECH-1): applies every encoded sabotage to a
# pristine `git archive HEAD` copy, builds it there, runs the relevant suites
# and prints which checks caught it. NOT part of `make test` — it builds the
# tree ~20 times (about 6 minutes); run it when a sabotage table's figures are
# in doubt and after changing any file a sabotage targets.
mech:
	PROCS=$${PROCS:-$$(bash tests/lib/procs_default.sh)} bash tests/mech/run_sabotage_matrix.sh

bench: all
	bash tests/bench/run_bench.sh

fuzz: all
	python3 tests/fuzz/fuzz.py

# [TT-1] OPT-IN local git hooks. Copies scripts/hooks/<name> for each name in
# HOOKS (default: pre-push, the full-`make test` push gate) into the resolved
# hooks directory — `git rev-parse --git-path hooks`, NOT a hardcoded
# .git/hooks, because in a worktree .git is a file pointing at the shared
# gitdir (see `git worktree`'s docs and docs/testing.md). `make hooks
# HOOKS=pre-commit` installs only the commit gate (it lints docs/dev/plan.md
# and friends when they are staged, and runs the [SPEC-HOOK] citation/spec
# checks when text files or a docs/spec file are staged; it never runs
# `make test`); `make hooks HOOKS="pre-push pre-commit"` installs both.
# `HOOKS=pre-push-light` installs the LIGHT gate (plan lint + spec scan +
# `make strict`, ~1 min) under the name `pre-push` (the `-light` suffix is
# dropped on install; it replaces the full gate). Never
# run automatically by any other target and never by CI (D2, TT-1 principle
# 4): a stranger's plain `make`/`make test` must not install anything into
# their git config.
HOOKS ?= pre-push
hooks:
	@hookdir="$$(git rev-parse --git-path hooks)"; \
	for h in $(HOOKS); do \
	  if [ ! -f scripts/hooks/$$h ]; then echo "hooks: no such hook scripts/hooks/$$h" >&2; exit 1; fi; \
	  dest="$${h%-light}"; \
	  install -m 0755 scripts/hooks/$$h "$$hookdir/$$dest"; \
	  echo "hooks: installed scripts/hooks/$$h -> $$hookdir/$$dest"; \
	done

clean:
	rm -rf build $(UBSAN_DIR) $(ASAN_DIR)

.PHONY: all test test-corpus test-cli test-reject test-registry test-parse \
        test-ksweep test-memfn-d3floor \
        test-gentimeout test-codegen test-vm test-possessify test-rungselect \
        test-counterk test-mrl test-prefilter test-altcls test-island test-assertions \
        test-known-fail test-thread test-atomic test-atomic-identity \
        test-backrefs test-backrefs-identity \
        test-lookaround test-lookaround-identity \
        test-recursion test-recursion-identity test-revend-twin test-recursion-lbsweep \
        test-specimen test-stackdepth test-frame-buffer test-tiered-entry \
        test-spec test-premul-table test-cand-oracle test-fallback-table test-anchored-match test-endmark \
        test-search-pinned test-start-landing test-vm-frameless test-dfa-uniform-fold \
        test-prechecks \
        test-prefilter-collapse test-rxtsource test-definitions \
      test-entry-shape-identity test-cpset-structure \
        test-encoding-checks test-startbnd test-utfcheck test-memfn-link test-core test-bool-ops test-bool-ops-d27 test-mixed test-factproof test-examples test-clskit \
        test-memfn-manifest test-memfn-g2 test-memfn-g2-full test-memfn-render test-memfn-g2n test-memfn-stamps test-memfn-guarded test-memfn-simdfloor test-memfn-d27region test-memfn-d27frame test-memfn-d27frame-full test-memfn-rank test-memfn-finder \
        test-memfn-arms test-memfn-deleg \
        test-memfn-arch test-memfn-forms test-memfn-reach test-memfn-targets test-memfn-rows test-memfn-n2sample \
        test-startset test-spec-history test-plan-lint test-doc-lint test-claudemd-size test-compound test-partlayout test-kitproof test-findall test-subst test-subst-d27 test-checkers-d27 test-shard test-ci-shards test-cloud-population test-remover cloud-check cloud-reweight \
        smoke hooks strict testscripts ubsan asan san lint alloc mech bench \
        ubsan-locked asan-locked san-locked lint-locked alloc-locked test-alloc cloudgate-strict cloudgate-lint test-recursion-identity-locked \
        fuzz clean

/* src/facts/startanch.h -- THE START-ANCHOR WALKS, public surface.
 *
 * Two readings of one walk over a (sub)tree (startanch.c): where can a match
 * begin, and does every way to match pass some start anchor? Both read the
 * tree and nothing else: no sealed fact, no option, no `Job`. A caller
 * outside the facts owners includes this header, never facts_derive.h
 * (tests/codegen/run_facts_checks.sh reads it as public). The FACT, which a
 * test lever can empty, is `pcrec_fact_start_anchor` (facts.h). */
#ifndef PCREC_FACTS_STARTANCH_H
#define PCREC_FACTS_STARTANCH_H

#include "core/internal.h"

/* The one position every match of `root` begins at: `PCREC_SANCH_BOT` (offset
 * 0), `_GSTART` (the caller's start) or `_NONE` (not known: the walk may miss
 * a pinned pattern, and never calls an unpinned one pinned). */
int pcrec_start_anchor(const Ast *root);

/* Does EVERY way to match `root` pass a start anchor `^`, `\A` or `\G`, not
 * always the same one? True of `(?:^|\G)a+`, of which `pcrec_start_anchor`
 * knows no one position. A `(?m)^` does not count: it holds after every
 * newline. A spliced call is read through its body. False is "not known", as
 * above: a branch that cannot match (`(?!)a`) still counts as a way, and an
 * anchor behind an optional item that is itself anchored (`(?:^a)?^b`) is not
 * read: the walk stops at the first item that can consume. */
bool pcrec_start_anchor_all(const Ast *root);

#endif

# S74 — [M6.2 wave B] MECHANISM 4's REVERSE TERMINATION BOUNDARY REMOVED.
#
# THE LOST MATCH assertions_design.md §3.8.3.1 says the first draft of this
# design would have shipped, and the row that proves the differential sweep's
# arm split is real rather than decorative.
#
# The reverse walk breaks at `rewind_position == search_from` BEFORE reading `subject[search_from-1]`,
# so a LEADING `\b`/`\B` at the match start is evaluated with no left context
# — the walk silently assuming start-of-subject. The cure is a context-indexed
# accept attached to that break, seeded from `subject[search_from-1]`. This sabotage
# takes it back out and restores the blind scalar read.
#
# WHY IT IS ON THIS LIST RATHER THAN LEFT TO THE CORPUS TO NOTICE:
#
#   `\b` IS SAFE BY ACCIDENT. Its blind assumption (no left context means
#   non-word) coincides with the cases the forward pass lets through, so a
#   leading-`\b` population reports CLEAN against an implementation that
#   throws matches away. `\B` inverts it, and only at `search_from > 0`.
#
# So the population this sabotage is visible on is narrow and specific —
# LEADING `\B` at `search_from > 0` — and a suite that did not deliberately carry
# it would run green. tests/assertions/wordb_basic.rxt carries it as `ms`/`ns`
# cells; the named one is `\B\w+\B` on "xfoo foo" at search_from 2, which is
# (2,3) and becomes "no match" under this edit (r173 CHECKS-4, r173b NETS-2).
#
# It is also the failure the wave's own FORWARD fix makes reachable: before
# mechanism 4's forward half, the forward pass never found the match for the
# reverse walk to lose.
#
# TWO INSTRUMENTS SEE IT, and they see different halves. The harness sees the
# LOST MATCHES on the narrow population above. `[M6.2-WORDB rule 2b]` sees
# something the corpus cannot state: with the context read gone there is no
# `subject[search_from - 1]` in the emitted reverse loop at all, so the rule that pins
# WHERE that read sits (R30 N9 — attached to the boundary break, never peeled
# below a loop whose other exit is a dead state) has nothing to locate and
# says so. That is this row's second job: it is the measured failing
# direction for rule 2b, which otherwise would be a check with none.
#
# RE-AIMED 2026-10-12 (lane b3build, D164 B3): the site gained a tagged
# (accept-value) arm ahead of the plain one; the anchor now starts at that
# arm's end and plants the plain arm, which every untagged reverse walk
# (the \B witnesses included) still takes.
SAB_ID="S74-reverse-termination-blind"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="harness assertions"
SAB_HARNESS_TARGET="tests/assertions/wordb_basic.rxt"   # wordb.rxt split 2026-08-21; the named \B\w+\B-on-"xfoo foo"-at-search_from-2 cell lives here
# NAMED WITNESS CORRECTED (lane u2e2b4fix, r173 CHECKS-4): the default `\Bfoo`
# artifact on "xfoo" from 1 (the former named cell) carries NO reverse walk, so
# it never reached the site (the row stayed DETECTED through other cells). The
# cell that reaches a reverse walk is `\B\w+\B` on "xfoo foo" from 2 -> (2,3)
# (tests/assertions/wordb_basic.rxt `ms 2 "xfoo foo" 2 3`; plant: nomatch), and
# SAB_REACH reads the walk's context-indexed accept off that artifact.
SAB_REACH='"$TREE/build/pcrec" -p rx --features all -o r.c --pattern "\\B\\w+\\B" && grep -c "search_from ? rx_reverse_accepts_class" r.c'
SAB_REACH_EXPECT='1'
SAB_DESC="the reverse walk's termination boundary drops its context-indexed accept and reads the blind scalar one, so a LEADING \\B at search_from > 0 loses its match (assertions_design.md S3.8.3.1); leading-\\b patterns and every trailing-assertion pattern stay green, which is why the sweep is split into arms"
SAB_DOC_FIGURE="tests/assertions/wordb_basic.rxt: the leading-\\B ms/ns cells at search_from > 0 fail; every \\b cell and every trailing-assertion cell stays green"
SAB_COUNT=1
# RE-ANCHORED 2026-08-26 ([OPT-3] STEP 2): the boundary's context-indexed
# accept now takes its INDEX EXPRESSION from `premul_ix` (built into `ixbuf`
# from a `cls` local) rather than spelling `%s * %d + ...` inline, so the
# anchor spans the whole `pcrec_sb_printf` and its argument list — the two must move
# together or the format and the args disagree. The EDIT is unchanged in kind:
# the context-indexed read is dropped and the blind scalar one is left, which
# is the LOST MATCH for a leading \B at search_from > 0 this row exists for.
# RE-ANCHORED 2026-08-29 ([ENG-ABS]): the accept-table NAMES are now derived
# from `f->dir->c.name` through a local `m` rather than spelled "reverse", for
# the reason S72's note records — a third direction shares these emitters.
# RE-ANCHORED 2026-08-26 ([ENG-FORM]): the reverse boundary's context-indexed
# accept is the DIRECTION object's `dir_rev_bound_accept` method now -- one
# site, called from axis E's `by_class` tail, rather than a branch inside
# `emit_unanchored`. The `(void)cls` the old planting needed is gone with the
# `cls` buffer it silenced.
# RE-ANCHORED 2026-09-03 ([CC-DIFF] STEP 1(b)): the boundary's SCALAR accept
# call (the ternary's `:` arm) now routes its table argument through
# `fold_arg`, which drops `<m>_is_accepting` from the call and adds a
# `char ab[...]` local to hold the (possibly empty) result -- the uniform-
# table fold's own change, unrelated to this row's edit but moving the exact
# bytes this anchor pins. The EDIT is unchanged in kind: the context-indexed
# `?`-arm is dropped and the scalar `:`-arm is kept, unconditional, which is
# still the LOST MATCH for a leading \B at search_from > 0 this row exists
# for.
# RE-ANCHORED 2026-09-18 ([REVW.2] wave 2 stage 3): the `char ab[...]` local
# the 2026-09-03 note above added is GONE -- `fold_arg` returns arena-owned
# text now, so it needs no caller buffer and the anchor loses one line while
# the `pcrec_sb_printf` and its argument list are otherwise byte-identical. Worth
# noting because this row's own history is the argument for the stage: FOUR
# of its five re-anchorings were caused by a caller-sized buffer moving, and
# one of them ([CC-DIFF] STEP 1(b)) was caused by that buffer being ADDED.
# The EDIT is unchanged in kind and the plant's own two lines keep their
# columns: the context-indexed `?`-arm is dropped and the scalar `:`-arm is
# kept, unconditional -- still the LOST MATCH for a leading \B at
# search_from > 0 this row exists for. Re-anchored by lane u2e2b4 (U2e-2 (b),
# 2026-12-05): the bound accept reads the walk's floor `b` (`f->bound`:
# `search_from`, or RESOLVE's moving floor), byte-identical on every
# default form; the plant is unchanged.
SAB_BEFORE='        return;
    }
    pcrec_sb_printf(c, "%s    if (%s"
                 " ? %s_%s_accepts_class(%s_%s_is_accepting_by_class, %s,\n"
                 "%s                          %s_%s_byte_class[subject[%s - 1]])\n"
                 "%s                 : %s_%s_accepts(%s%s))"
                 " %s = %s;\n",
              f->dir->bind, b, f->p, m, f->p, m,
              f->src,
              f->dir->bind, f->p, m, b,
              f->dir->bind, f->p, m,
              fold_arg(f, &f->acc_fold, "is_accepting"),
              f->src, f->dir->recv, f->dir->posv);'
SAB_AFTER='    /* SABOTAGE S74: the context read is dropped and the boundary takes
     * the blind scalar accept. */
        return;
    }
    pcrec_sb_printf(c, "%s    if (%s_%s_accepts(%s%s)) %s = %s;\n",
              f->dir->bind, f->p, m,
              fold_arg(f, &f->acc_fold, "is_accepting"),
              f->src, f->dir->recv, f->dir->posv);'

# S72 — [M6.2 wave B] THE REVERSE SKIP'S BLIND `sfound` WRITER, RESTORED.
#
# assertions_design.md §3.8.3.1 states an INVARIANT rather than a patch, and
# this row is why: there is more than one writer of `sfound`, and the second
# one is easy to miss.
#
#     INVARIANT: no `sfound` may be recorded at `pp == startpos` except
#     through the context-indexed accept.
#
# The loop-top writer is obvious. The reverse SKIP's is not — and it is worse
# than a first reading suggests, because `emit_dfa.c`'s `if (!views &&
# rd->st[K].up[UPC_PLAIN].accept)` is a COMPILE-TIME condition on whether to EMIT the line.
# What lands in the artifact under it is a BARE, UNCONDITIONAL `sfound = pp;`
# inside the skip block, with no runtime test to fail. So on any pattern where
# that block is emitted, every skip that stops exactly at `startpos` records a
# match start whose leading `\b`/`\B` was never evaluated against
# `s[startpos-1]` at all.
#
# The sabotage drops `!views` from that condition, which is exactly the edit
# someone would make while "restoring a lost optimization" — the line looks
# like a compensating accept the views path forgot.
#
# WHAT IT COSTS TO MISS: on `\Bx.*y\b`-shaped patterns a reverse skip landing
# on the boundary reports a match start the assertion forbids. The corpus can
# see some of that and the structural check sees ALL of it, which is the point
# of checking the invariant rather than the one site somebody remembered.
SAB_ID="S72-reverse-skip-blind-sfound"
SAB_FILE="src/gen/emit_dfa.c"
SAB_SUITES="codegen harness"
SAB_HARNESS_TARGET="tests/assertions/wordb_basic.rxt"   # wordb.rxt split 2026-08-21; both-ends/interior wildcard forms live here
SAB_DESC="the reverse self-loop skip emits its bare unconditional 'sfound = pp;' under a word context too, so a skip stopping at pp == startpos records a match start whose leading \\b/\\B was never evaluated against s[startpos-1] (assertions_design.md S3.8.3.1's second writer)"
SAB_DOC_FIGURE="tests/codegen/run_codegen_tests.sh: [M6.2-WORDB rule 2] reports an sfound writer not conditioned on an accept read"
SAB_COUNT=1
# RE-ANCHORED 2026-08-29 ([ENG-ABS]): the stay-table NAME is now derived from
# `f->dir->c.name` rather than spelled "reverse" — a THIRD direction (the
# anchored match-here machine) made the literal wrong, and it emitted a
# reference to a table that does not exist in `<prefix>_match`. The anchor
# still carries the preceding `while (...)` line for the reason below.
# RE-ANCHORED 2026-08-26 ([ENG-FORM]): the reverse skip is the DIRECTION
# object's `dir_rev_skip` method now. The guard's two-line body is now
# CHARACTER-IDENTICAL to the forward object's, so the anchor carries the
# preceding `while (rewind_position > ...)` line: without it SAB_BEFORE would
# match twice and the row's SAB_COUNT=1 would fail rather than plant.
# RE-ANCHORED 2026-10-08 ([MEMFN] R4h layout normalization, abi 66 -> 67): the
# skip's `while` is the kit's ADVANCE layout now (parenthesized more/member, a
# braced multi-line body), so the anchor carries the new printf; same intent.
# RE-ANCHORED 2026-10-08 ([MEMFN] R4h, M3, lane r4h): the skip's `while` is
# the memfn kit's now (DELEG_SITES row STAY, rendered through
# pcrec_memfn_emit), so pcrec's printf is gone. The anchor is the
# accept-store guard itself, led by the reverse skip's own builder call
# (`stay_advance(f, K, f->dir->scan_more)`, which the forward skip does not
# spell) so it matches once. Same intent: `!f->views` leaves the guard.
SAB_BEFORE='    PcrecAdvance sa = stay_advance(f, K);
    mf_hooks h;
    mf_site *s = pcrec_memfn_advance_site(f->cx, DELEG_STAY, &sa, &h);
    pcrec_memfn_emit(f->cx, DELEG_STAY, s, &h, c);
    if (!f->views && f->d->st[K].up[UPC_PLAIN].accept)'
SAB_AFTER='    PcrecAdvance sa = stay_advance(f, K);
    mf_hooks h;
    mf_site *s = pcrec_memfn_advance_site(f->cx, DELEG_STAY, &sa, &h);
    pcrec_memfn_emit(f->cx, DELEG_STAY, s, &h, c);
    if (f->d->st[K].up[UPC_PLAIN].accept)   /* SABOTAGE S72 */'
# re-anchored by u2e2b1 (U2e-2 R9, 2026-12-04): readers read the form's bound strings

# RE-ANCHORED 2026-12-20 by lane spansu1 (R-54 U1, spans_design rev 4.1): stay_advance derives `more` itself; the reverse skip's call lost its argument (the 5-line anchor stays unique: the forward skip has a comment between). Intent re-verified: the plant still drops the view guard on the reverse skip's sfound writer.

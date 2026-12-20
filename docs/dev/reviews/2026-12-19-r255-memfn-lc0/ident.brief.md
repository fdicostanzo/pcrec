# CRITIC ident (opus): memfn-lc0 — read <round>/COMMON.md FIRST.

ONE QUESTION: Is every LC-0 change byte- AND trace-identical to BASE on EVERY input the kit ADMITS (not only the pcrec
corpus), and where an identity rests on a population claim ("w is 0", "one term", "offset >= 0", "nothing writes
between"), does the claim hold, and what input breaks it?

Two sub-parts, from the code (BASE vs SUBJECT, file:line), then probed:
(a) THE VALUE REFACTORS. `kit_pres_run_span` now returns a VIEW (start 0, len - w, core_lo 0, core_len = len,
    set/table_ref advanced by w; `verify`, `core` copied): list every reader of every field of the span through its
    callers (finder.c fd_pres, presence.c kit_pres_picks, window_parts.c run_part_terms, precheck.c precheck_define, and
    whatever they hand it to: kit_run_decide, kit_wspan_at, ...) and say for each whether BASE could have seen a
    different value (a run span with start != 0, core_lo != 0 or core_len != len that the composer ADMITS today?), and
    whether any reader keeps the pointer past the local's lifetime. `kit_pres_member_term` (term[nterm-1] vs term[0]),
    `set_at`/`set_index`/`wf_at` vs BASE's printf for every offset SIGN and both one-member and table branches,
    `kit_back_bound` (`%u` of (unsigned)-off vs `%ld`), `kit_pres_head` vs the moved loop.
(b) THE REORDER. Everything `ofs_fn_decide` does (fn_select both slots, fn_rungs and its counting sink, fn_level_name,
    trace records, writes to the art / site_rec / art->fn_body / arena, any hook it calls, whether it reads or writes
    `o`) against everything `run_comment` reads and writes; the order of MFTRACE/CANDTRACE records; the failure path
    (decide fails before the comment is written); `ofs_fn_define_at`'s `||` composition and the uninitialised plan.
Drive inputs the corpus does not reach: the G2 generators' hand-built sites (memfn/tests/g2/, read them: what spans,
offsets and omin signs do they feed?), the `--memfn=no-...` deny levers, `-fmemfn-simd=x86-64`, `-e utf8`,
`--engine=vm`. The coordinator's sweeps and TRIP census (kit/STATUS.md) cover the corpus and G2; you need not repeat
them — read their verdicts, and spend your budget on the classes they cannot see (a hand-built mf_site against
build/libpcrec.a is allowed: `gcc-16 -O1 -std=gnu11 -I<W>/memfn/include -I<W>/memfn/src x.c <W>/build/libpcrec.a`,
W = the review tree; same against <round>/base/build/libpcrec.a for BASE; count each build as 5 compiles).

Your lens dir: <round>/ident/ (findings.md pre-created; deliver.txt). Budget 600 compiles.
Append each finding the moment you have it. End with CRITIC COMPLETE + lanecheck (COMMON).

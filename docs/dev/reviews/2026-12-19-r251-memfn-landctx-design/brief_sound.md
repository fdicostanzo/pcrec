# CRITIC soundness (opus): memfn-landctx-design (r251)
Read /var/tmp/pcrec-claude/scratch/crit-memfn-landctx-design/COMMON.md first.
ONE QUESTION: applied AS WRITTEN (section "The ASSIGN semantics and the read-bound argument", and "The render at the
scalar layer"), does the design's rule move any answer or read outside [0, n) in the REAL emitted artifact?
Method: emit with kit/rk, SPLICE the design's check (hand-written from the design TEXT, with every guard the emitted code
keeps) into m.c at EVERY site the landmark is computed (entry `handoff_position` AND re-entry `landmark_position`, and
any other), then `kit/rk cmp` vs libpcre2 over crafted subjects, at START 0 and nonzero START; an UNSPLICED control
for each. You derive the context sets yourself from the lookbehind (that is pcrec's unit 4; state yours).
(a) MEMBER landmark: hits at c < w, contexts lying below the search start / `lo` / START, overlapping occurrences
(`(?<=aa)a` on `aaaaa`), hull contexts (`(?<=ab|cd)z`, `(?<=a[bc])z`), `(?i)`, a lookbehind not at the pattern start
(e.g. `x(?<=x)y`, `a(?<=ba)z`?), several members, a landmark that is not the lookbehind's immediate follower; hand-execute
the illustrative loop literally (its `from`, its `rx_c++`, its NOMATCH value) at both sites.
(b) RUN landmark: the design states the context relative to the RUN's position 0 but the landmark is the run's DERIVED
part. Find where the derived part sits in the run (window_parts.c/ofsskip.c/precheck.c) and whether "prepends the context
as SET terms at -w..-1" is relative to the right origin; splice and drill runs whose derived part is NOT the run's first
position (e.g. `(?<=item )done`, `(?<=ab)xyzq`, with re-entry); and the RUN `omin`/`kit_run_floor` sentence (point 4).
Name the minimum witness length per drill. Budget: 400 compiles (state each matrix's product first).
Output: /var/tmp/pcrec-claude/scratch/crit-memfn-landctx-design/sound/findings.md (pre-created; APPEND). Lens id SOUND.

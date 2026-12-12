# CRITIC gfa: p1code r220

## Findings
### gfa-1 (NOTED, doc, N2) spec states "once" / "ahead of the region's open" for any target; true only with a region
CONFIRMED pre-existing, not a subject mover. `kit/cmp ... '^\s+foo|\s+foo$' -fmemfn-simd=generic` (also armv8-a, -fno-memfn-simd; `^ +hello world|hello  +$` likewise): the artifact has `#include <string.h>` twice (shell prologue line 23, the part's own plain line after the mark ~229); base == subject (IDENT, 24 cells). docs/spec/match_api.md §6.3.10¶15 says every header, a compound part's own included, is included "once" at file scope "ahead of the region's open": at a region-less target the dedup (held marks + has_line) never runs for the part's plain line, and "the region's open" has no referent. Harmless to compile. Fix at N2 when the NEON header text is added: say "where the region would open" (the subject's own mark comment now does) and either scope "once" to targets with a region or dedup. Also match_api.md (the no-region guard sentence, §6.3.10) "a target with no region carries the guard alone" becomes false for a NEON-level artifact (header bytes counted in SIMD_GUARDED_BYTES).
Severity doc; effort S; blast: spec only. Not a subject defect.

### gfa-2 (NOTED, check, N2) target_text.header_run anchors on t['open']; empty open => no header run
tests/memfn/target_text.py:73 (`if not t['open'] ...: return None,None,[]`), :107 (moved_out), :147 (aside). At armv8-a (empty open) the target's header lines are not found, so aside()/moved_headers_aside() do not set the level header aside. Harmless today (no region-less target admits a level, so no level header exists); reached by NEON at N2. The requirement text (3.8 "target_text.py's header helpers need NO change") holds for MOVED headers (nothing moves where nothing is held) but not for aside(): libc_census.py:313-318 compares aside(on)==aside(off) and would see the level header as extra text if a libc-census artifact carries a level bit at a NEON target. Same defect class (region stands in for level/header run). Severity maintenance; effort S; belongs to N2 CHECK half.

### gfa-3 (NOTED, check, N2) the sites the request already names, re-verified
tests/memfn/simd_floor_check.py:242-260 (ton.count(t['open']) with empty open counts len+1; BODY_OPEN), :453-454 (empty region refused); tests/memfn/simd_levels.c:43 (dumps region_open, fine). Same defect, harmless today, N2 as ruled.

### gfa-4 (grep count, classification)
`grep -rnI 'region_placed|has_region|region_open'` over src memfn/src cli lib tests docs/spec = 22 lines. src: internal.h:4379 field (correct); memfn_targets.c:259 has_region fact (correct), :274 include_line holds only inside a region (correct), :288 open (correct), :290 sets region_placed (now WRITE-ONLY: no reader remains after the deletion; field is dead state, simplification candidate, plan N2 may reuse it), :300 close (correct); compile.c:3665 refuses a left-open region (correct). tests: targets_check.c, arm_fixtures.c:2080, simd_levels.c:43, simd_target_probe.c:52 read region_open text as table data (correct). docs/spec: no hit. Plus the python checks gfa-2/gfa-3. No same-defect site in src/memfn/src/cli/lib.
Dead field: grep region_placed after subject = internal.h:4379 and the single store memfn_targets.c:290; zero readers. Severity maintenance (nit); effort S.

### gfa-5 (answer) header duplicate/misplacement witness: NONE reachable
Mechanism holds: at a region-less target `pcrec_emit_include_line` writes plain (no held mark), so `held` is empty; the mark text = kit header facts minus has_line(ahead). The part-fact duplicate the requirement predicts needs a part whose fact has MF_INC_STRING_H with a shell prologue lacking string.h. Tried 16 + 15 compound patterns at generic/armv8-a/SIMD-off (+ --emit-main, + --trace VM): every compound part reads MEMFN_LIBC "none", MEMFN_FORMS "none" (parts are attempt-route DFA, no find/precheck site), so the fact is 0 and the mark renders ""; all IDENT base vs subject. Non-compound `abcdefghij` does carry MEMFN_LIBC "memchr" at generic (fact exists there), so the class is live for any future part that gets a libc site: then the shell mark would write a second string.h (the part's own line stays plain in the part text). Not reached today; requirement's own claim confirmed. --emit-main/--trace: stdio.h/string.h plain in prologue, in `ahead`, IDENT.

## PROBED-AND-HELD
- 8 compound patterns x 3 region-less targets x {plain, --emit-main}: 48 cmp, all IDENT. 15 more at generic+armv8-a: 30, IDENT. --trace VM at armv8-a and generic: IDENT, one stdio.h. Multi-target .rxt: not compiled (per-target compile, mark per artifact, read from code; no cross-target state in target_headers_render).
- Minimum witness for the dup class not reached (gfa-5).
- Stale-comment grep ("no level renders", "without a region", "no header is owed"): only the subject's own rewritten lines; mark comment line 187 is now a >80-col line (style nit only).

Family sibling: other facts that stand for a level: `region_open` text emptiness used as "has a level" in the python checks (gfa-2/3). General form: "a target-shape fact (region, guard, family) read where the question is about a target-capability fact (needs/levels)". Unlock: key every placement/check on the declared table (needs column, ruled for N2); trigger: N2 landing the first NEON level (then region_placed is dead and can go, or be replaced by a levels-declared read).

## End
CRITIC COMPLETE

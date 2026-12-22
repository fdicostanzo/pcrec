# COMMON: critic round earlyref (code), review r274
You are ONE critic with ONE question. Read only; never edit either repo, never run make or a test suite.
Scope: only the pcrec repo (/home/pcrec/projects/pcrec) and this round dir R=/var/tmp/pcrec-pcrec/scratch/crit-earlyref. You write ONLY in your findings file and R/<LENS>/.
SUBJECT = 63efc38ac, tree R/subject (built, read code here). BASE = 0a1546290 (the lane's parent), tree R/base (built).
Diff: R/subject.diff (src, spec, tests; the shard tables and re-anchored rows are not in it: diff the two trees for those).
What it is: a bug fix for K151 and K154 (R/subject/docs/dev/known_issues.md; also touches K164, K165): patterns that spent gigabytes before a size refusal.
Parts: call-region save lists and slot counting (src/gen/emit_vm.c: vm_reach, vm_build_region_saves, vm_splice_nw/_w, vm_plan_regions); the call graph
(src/opt/callgraph.c: edge rows, condensation, cg_eligibility); the AST node made smaller with payloads out of line (src/core/internal.h: AstCallout, AstDeliver);
the alternation pass's hash map (src/opt/altnf.c); possessify's context-only walks; cpset's first allocation; the ENTRY refusal of over-long patterns (compile.c refuse_long_text);
the EARLY STOP (compile.c pcrec_size_floor, compile_attempts/compile_driver COMPILE_AGAIN; vm_stmt.c vm_code_floor_of); tests, sabotage rows S4777-S4786, docs/spec/limits.md section 8.1 paragraph 5.
THE PROMISE under review: no accepted pattern is newly refused, none newly accepted, no emitted byte moves for an accepted pattern; the only caller-visible change is the refusal text.
Guide to review against: R/subject/docs/dev/guide/{coding,architecture,style,critics}.md.
Ruled, do not relitigate: no abi bump is owed where no emitted byte moves (D207); a bug fix is not sized like a plan item (D203); PCRE2's diagnostic wording is not matched (D26).
Already run by the coordinator, do not repeat: BASE vs SUBJECT byte identity on 420 corpus patterns (260 of them recursion/definitions/callouts), 0 differences; 285 repeat/call/alternation patterns (100 crafted near and past the limits)
through lowbase, lowsubj and lowstress: same acceptance and same bytes on all, but only ~3 of the crafted ones were ACCEPTED, so accepted-after-an-early-stop is thinly covered; S4777-S4786 and the re-anchored rows all apply and build.
DENYLIST, never open or grep: docs/dev/lanes/earlyrefuse*, docs/dev/reviews/*r269* and *r273*, docs/dev/dev_journal.md, commit bodies (git log/show messages beyond the subject line), the box queue, job logs,
any worktree, R/.coord/, R/COORD/, R/merge and R/merged sources, R/plants sources, other critics' files and dirs. Grep R/subject and R/base, not the live repo. PCRE2's source is off limits; libpcre2 as a library is fine.
## Run kit
python3 -I R/kit/kit.py <LENS> CMD ... ; its docstring lists emit, diff, ans (oracle, all captures, ASan+UBSan), lib (library entry; needed above ~120 KB of pattern) and the TREES.
Trees worth knowing: lowbase/lowsubj/lowstress are compiled with low limits, so the size ladder, the caps and the early stop are reached by small patterns; lowstress stops at 1x the code limit, not 3x.
Example: python3 -I R/kit/kit.py <LENS> ans subject '(a(?1)?b)(c|(?1))\2' '["a","b","ab","c"]' -- --engine=vm
Plants built: S4777..S4786 S148 S149 S150 S151 S152 S153 S175 S177 S1649 S1659 S1665 S1672 S3705.
The kit is the ONLY way you compile: it serialises, bounds memory (4 GB) and charges your cap (emit 1, lib 1, diff 2, ans 2). Caps in compiles, 740 in total: RETRY 200, SAVES 180, NODE 130, GROWTH 70, CHECKS 50 (VERIFY 50, COORD 60).
cpu/peak figures include about 0.1 s and 11.5 MB of the kit's own.
BOX: one core for the whole round (the kit's lock does this). Do compiles EARLY: after 20:00 keep them few and small; from 01:00 to 03:00 the kit refuses. No parallel jobs of your own, no detached processes, no compile outside the kit.
For a variant of the compiler you cannot build, say in the file what it would show.
Single-quote patterns; check the `Pattern:` header of any emitted file you cite. State the longest subject your pool reached (maxlen).
## Output
APPEND to your pre-created file R/<LENS>.md, one append per finding, at the moment you have it (shell append or Edit; never overwrite with Write).
Finding: id <LENS>-n; CONFIRMED (input, command, observed, expected) or SUSPECTED (what would confirm); severity answer/speed/size/maintenance/doc; effort; blast radius; file:line in R/subject.
Findings go under "## Findings", then "## PROBED-AND-HELD" with case counts, then under "## End" the line CRITIC COMPLETE, written last.
Quality over number: no finding is a valid result. Final reply at most 100 words. A failed final reply is expected for a nested agent; the file is the delivery.

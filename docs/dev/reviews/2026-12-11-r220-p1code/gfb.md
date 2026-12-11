# CRITIC gfb: p1code r220

## Findings

GFB-1 CONFIRMED (same defect, low) severity maintenance, effort 1 line, blast: examples only. examples/makefile/Makefile:35 `$(AR) rcs $@ $(OBJS)` has no prior `rm -f $@`; OBJS comes from the hand-named PREFIXES list (:19-21). Repro: build, delete `money` from PREFIXES (and its .rxt rule), re-make: libmatchers.a is older than nothing-changed-prereqs only if no remaining .o is newer, but once any member rebuilds, `ar rcs` updates in place and gen/money.o stays a member. Expected: archive = exactly OBJS. This is a tested example (examples/CLAUDE.md, in make test), and users copy it, so it should carry the same one-liner. Same Makefile gen/.stamp rule (:28) is also a stamp on a fixed SRCS list: a removed prefix leaves gen/money.c/.o behind (harmless there since .o is not archived, once the rm is added).

GFB-2 CONFIRMED (same defect family, low) severity maintenance, tools/review/plant.sh:64 `ar rcs build/libpcrec.a $(find build/obj -name '*.o' | sort)`: appends to the existing archive with no rm, AND the member list comes from a find over build/obj rather than LIBOBJS, so any stale .o of a deleted/renamed source (nothing in the Makefile ever deletes build/obj/*.o of removed sources) is archived. Mitigation: plant.sh runs in a fresh per-row tree ($OUT/tree, :36), so exposure is a plant at a REV whose tree was built over an older checkout; low. Fix shape: use `rm -f build/libpcrec.a` and take members from the same wildcard list, or just call make.

GFB-3 SUSPECTED (observation, not a defect of the subject) severity maintenance: the root Makefile has NO .DELETE_ON_ERROR and no -MMD. After the subject, a failed/interrupted `ar rcs` writes a partial archive at $@ whose mtime is fresh, so the next make treats it as current (rm-first makes a SIGINT leave either nothing or a partial; GNU make deletes the target on interrupt/signal only if it was modified, which covers ctrl-C but not an ar error exit). Same for stage-0 (:391-392). Confirm: make with ar failing (disk full). Fix: `.DELETE_ON_ERROR:` (general form below).

GFB-4 doc/premise check, HELD: Makefile:391 premise holds. Line 391 is `@rm -f $@` in the $(FIND_STAGE0)/libpcrec.a rule, same `ar rcs $@ $^` shape. The subject makes the two rules identical in form. Differences: stage-0 is the only one whose $^ includes the stage0 objects; main rule needs no mkdir (objects' pattern rule mkdirs the dir, :241-251).

## Grep survey (SUBJECT_B tree, `git grep -n -E '\bar rcs|\$\(AR\)|\bar [rds]+ |ranlib'`, excluding .md/docs): 10 code hits
- Makefile:392 stage-0 `ar rcs`: already has rm. FIXED (before subject).
- Makefile:410 main `ar rcs`: FIXED by subject. This one rule serves build/, build-ubsan/, build-asan/, the san tree and build-alloc/ (all sub-makes pass BUILD_DIR=..., Makefile:2099,2154,2229,2293), so there is NO second libpcrec.a rule lacking the rm (only two `.a` recipes with ar exist at :390 and :408; the third `.a`, libpcrec_mftrace.a :1674, is built by script, below).
- examples/makefile/Makefile:35: SAME DEFECT (GFB-1).
- tools/review/plant.sh:64: SAME DEFECT + find-based member list (GFB-2).
- tests/memfn/mk_mftrace_lib.sh:25 `ar d ... && ar r ... && ranlib`: NOT AFFECTED. It copies the freshly built libpcrec.a to a mktemp dir, replaces named kit members, mv to $@; output is a fresh derivation of the (now clean) archive each run. Its member names come from the current memfn/src/*.c, and the `grep -cx = 1` check would fail loudly on a missing member.
- tests/memfn/run_link_checks.sh:101 `ar rcs $WORKDIR/probe.a`: NOT AFFECTED (WORKDIR is a fresh mktemp -d, :71).
- tests/compound/run_lever_fence.sh:67 `ar rs $W/two.a`: NOT AFFECTED (scratch W, built once per run).
- tests/memfn/site_census.py:267 `ar r`: NOT AFFECTED (scratch temp lib; not verified beyond the call site, SUSPECTED fine).
- studies/rwsurvey/mkprobe.sh:34,40 `ar r "$LIB"`: same shape but studies are never built or tested by make (studies/CLAUDE.md); not affected for the build.
- tests/spec_mod0/check06_cursor.sh:229 `ar` is a shell variable: not an archiver, grep noise.

Other incrementally built outputs from a changing file list:
- LIBSRCS/KITSRCS/SHAREDSRCS `$(wildcard)` (Makefile:117,135,150): drive the object lists only; archive membership follows them (now correct). A deleted source leaves a stale build/obj/**/x.o, never archived, but nothing deletes it; harmless to make, but plant.sh's find (GFB-2) and any future `build/obj/*.o` glob would pick it up. Census: 0 other globs of build/obj in scripts/tests/tools besides plant.sh (the hits run_finder.sh:216 and run_purity_reach.sh:98 glob their own $pd/$W obj dirs).
- Stamp files with wildcard prerequisites: none in the root Makefile (the only stamp-like rule, `$(BUILD_DIR)/targets.check` :161, has a fixed 3-file list). Only examples/makefile gen/.stamp has a hand list (GFB-1).
- -MMD .d files: none in the build (grep -MMD/-MP: 0). Header deps are hand lists (FACTS_HDRS :233, KITHDRS :137, pattern rule :241); a deleted header named there fails LOUDLY ("No rule to make target"), not stale. The reverse (a NEW include not in the list) is the known stale-object class but is not a deletion issue.
- Generated tables: gen-findings / gen-measures write whole files (ksgen to .tmp then mv, Makefile:~400-404; embed_text.sh has 0 `>>` appends) from the current source list (KS_TEXTSRCS = sorted wildcard / MEAS_STRIPPED), manual targets, not incremental. build/gen/meas stripped copies of a deleted set.tsv linger but are not in the list. NOT AFFECTED. A deleted src/findings/*.rxt leaves the committed .inc stale until someone runs gen-findings; that is an existing manual-regeneration contract checked by tests/knowledge, not by make.
- Makefile `>>` / `tee -a`: 0 hits.

Subject self-check:
- Parallel -j: `@rm -f $@` is inside the recipe, run after all prerequisites ($^ objects) are done; pcrec, pcrec-harness, pcrec-analyze(?) and libpcrec_mftrace.a all list libpcrec.a as a prerequisite so make orders them after. No in-make reader runs concurrently. Held.
- Non-make readers: boxlock-serialized sanitizer sub-makes build their OWN tree (separate $@). A script reading build/libpcrec.a while a concurrent `make` rebuilds it sees a missing file for a short window, versus an in-place (temp+rename) rewrite by `ar rcs` on an existing archive; the stage-0 rule has the same window; practically only a concurrently running test harness against a tree being rebuilt, which the box discipline already forbids. SUSPECTED, negligible.
- ALLOC tree: `$(MAKE) BUILD_DIR=$(ALLOC_DIR) ... $(ALLOC_DIR)/libpcrec.a` (:2293) uses the same rule. Covered.
- Not tested by the subject: no test or sabotage row shows a deleted source no longer in the archive (a one-line check: build, touch a stub src/core/zz.c, make, delete it, make, `ar t | grep zz` empty; wait: the wildcard drops it from $^, but the archive is only rebuilt if some prereq is newer, and deleting a source changes no prerequisite mtime, so make does NOT rebuild the archive at all after a pure deletion (see GFB-5).

GFB-5 CONFIRMED (by reading, behavioral gap in the subject's purpose) severity answer-latent / maintenance, effort small. The subject's rm only takes effect WHEN the archive recipe runs. After a pure deletion/rename of a source (git checkout of a commit lacking src/x/y.c), no prerequisite of libpcrec.a is newer (the removed .o simply drops out of $^), so make considers build/libpcrec.a up to date and the stale member y.o REMAINS until some other object happens to rebuild. On a rename (new file z.c) the new z.o is newer, the rule fires, rm gives the correct archive: the common case is fixed; the pure-deletion case is not. Classic fix: a prerequisite that changes when the list changes: e.g. a `$(BUILD_DIR)/objlist` file rewritten only if `echo $(LIBOBJS) $(KITOBJS) $(SHAREDOBJS)` differs (FORCE + cmp-then-mv) added to the archive rule. Confirm: make; rm src/dump/x.c (a leaf unused symbol); make; `ar t build/libpcrec.a | grep x.o` still present. (Caveat: the link would normally then fail or silently succeed with the dead member; a stale member defining a symbol still referenced elsewhere is exactly the bug the subject sets out to remove.)

## Standing questions
- Sibling of a family: yes. Family = "an output regenerated from a changing input list must be rebuilt, not updated": instances here are libpcrec.a (fixed), stage-0 archive (fixed already), examples/makefile libmatchers.a (GFB-1), plant.sh archive (GFB-2), plus the list-change blind spot (GFB-5) which applies to all of them, and the missing .DELETE_ON_ERROR (GFB-3). The class owner's rule should be named once in the Makefile near LIBOBJS.
- General form + unlocks: rule "an archive/list-derived output depends on its list": a `$(BUILD_DIR)/.libmembers` stamp (cmp-and-replace of the sorted member list) as a prerequisite of every archive rule, plus `.DELETE_ON_ERROR`. Unlocks: (a) correct incremental builds across branch switches (lanes switching worktrees/commits are the main trigger: wtprune/branch hops); (b) the stage-0 and main archive rules sharing one macro (`define mkar`), so the next archive rule cannot omit the rm; (c) lets plant.sh call make instead of hand-rolling. Triggers: first observed stale-member link or symbol-clash after a branch switch (measure: a census of `ar t` vs LIBOBJS in lane worktrees); or the first new archive rule.


## PROBED-AND-HELD
- Sanitizer/alloc trees: 5 sub-makes (Makefile:2099,2154,2229,2293 + test chain) all reuse the one rule; 0 second libpcrec.a rules. Parallel make ordering held by prerequisite edges. Premise at :391 held. 0 -MMD, 0 appends, 0 wildcard stamps.

## End
CRITIC COMPLETE

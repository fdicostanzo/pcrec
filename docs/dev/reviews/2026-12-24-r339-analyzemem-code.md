# r339 analyzemem-code (code, one critic, coordinator = critic)

SUBJECT 2e2b0f11d (lane/analyzemem), BASE 8b259a33f, main at hand-back f61ea30f1.
Builds: `git archive` of both trees, gcc, glibc 2.43, this box only. Suites (make test, mech, sanitizers) NOT run.

VERDICT: the fix HOLDS; no wrong answer, crash or partial output found. Land after F1-F3 (a few lines each).

## Findings
F1 (medium, check) An unasked allocation in a spelling outside the name list passes BOTH checks.
  Repro: `cp_table_sorted`, `xmalloc(t->used, sizeof(CpRow))` -> `valloc(...)` or `__builtin_malloc(...)`: static 0, runtime 0.
  `sscanf(hex, "%ms", &z)` in cmd_digest_only: also green on both (the format is blanked, the injector does not see libc).
  Why: alloc_calls_check.py matches 16 names; alloc_inject.h redirects calls by name too, so both share the blind spot.
  valloc, __builtin_malloc and mmap planted in main() were caught only by --digest-only's floor (2 of 3), since it
  is the one form whose floor is near its true count (scan 15 of about 33, --merge 500 of 1676, --check 250 of 836, --dump-doc 250 of 837).
  PROPOSED FIX-NOW: add valloc, pvalloc, memalign, mmap, sbrk, tmpfile, open_wmemstream, `__builtin_`/`__libc_` forms;
  refuse `%m` conversions before blanking. Stronger and not a name list: an allow-list of the objects' undefined
  symbols (`nm -u`; about 45 libc names today). Not built or tested here.
F2 (medium, check) An allocation after output has begun passes both checks when no form reaches it.
  Repro: dump_doc, `xstrdup` around `license_note` or `attribution`: static 0, runtime 0. The authored bundle of
  analyzer_alloc.py has neither field. The static check does not look at order at all.
  Tested fix: append `license-note n` and `attribution a` to that bundle's last provenance block: clean tree green,
  both plants red (allocation 848). PROPOSED FIX-NOW (one line).
F3 (low, OLD, in the asked scope) `--check` ignores a write error: `--check B F > /dev/full` gives rc 0 and no message,
  and so does a closed stdout; same on BASE. Every other form gives rc 2. `output_done`'s comment says "every form that prints".
  PROPOSED FIX-NOW: cmd_check ends in `return output_done();` plus one test row.
F4 (low, wording) The promise "every failed allocation says out of memory" has one exception: a failed `fopen` says
  "pcrec-analyze: PATH: Cannot allocate memory" (rc 2, empty stdout). The test's header states it; K250's entry,
  analyze.h and analyze/CLAUDE.md do not. findings.md [2¶8] lists the rc 2 refusals and does not name memory.
  PROPOSED DOC: one clause in K250 and one in [2¶8].
F5 (low, check) The size guards are untested: deleting the test in `array_bytes` or in `xdouble` leaves both checks
  green. I found no input that reaches them on a 64-bit box. PROPOSED NOTED.
F6 (note, landing) `git merge-tree` of main and the subject conflicts in docs/dev/known_issues.md (both add entries).
  The mech shard table is regenerated: 3 rows added, none lost, no weight changed, 898 rows change shard.
  A regenerate after the merge is the safe order if main's table moved.

## Question 1: can an allocation still fail unasked, or after output?
HELD. An LD_PRELOAD injector (malloc/calloc/realloc, libc's own calls included) failed each allocation in turn, and
separately every allocation from the n-th on, in 18 runs: all forms, stdin variants, empty input, --check with a
mismatch, and six refusals. Every trial ended either rc 2 with empty stdout, or exactly as the good run.
stdio's own buffers (stdin, stdout, the opened file) and qsort fall back without a change of output.
Real limits: 50 MB text at `ulimit -v 60000` --digest-only, and --check / --dump-doc of it at 200000: message, rc 2.
Not covered: a kernel OOM kill under overcommit, macOS or musl stdio.

## Question 2: plants (static = alloc_calls_check, runtime = analyzer_alloc; 1 = red)
clean 0/0; S5326 0/1; S5327 1/1; S5328 0/1; aligned_alloc 1/1; function pointer 1/1; macro naming malloc 1/1;
macro pasting the name 0/1; memalign with <malloc.h> 1/1 (seen by the header's name, not the call);
asprintf after output 1/0; xstrdup after output in --digest-only 0/1; exit code 1 0/1; __builtin_malloc in dup_n 0/1.
Green on both: F1's three, F2's two, F5's two.
Population: counted (36 uses, floor 30; per-form floors; 4 allocator sites). A sample cut to 6 bytes, or to one
without table growth, goes red, but only through --merge's floor (418 and 450 of 500).
The checks are red on BASE's analyze/. S5326 to S5328 were planted by hand, not through the mech runner.

## Question 3: did good runs change?
HELD. 4,217 paired runs of BASE and SUBJECT (all forms, 60 texts around the 64 KiB buffer edge, mutated bundles,
shards, refusals): 0 differences in rc, stdout or stderr; 2,005 were rc 0. `serves`, now printed in pieces, is
identical, odd shapes included. Cost, 50 MB text, three scan kinds: 11.27 G to 11.33 G instructions (+0.6%),
peak memory equal (68 MB). The two checks take about 3 s at 2 jobs.

## Freeze
lane/analyzemem still at 2e2b0f11d at hand-back. Denylisted files were not opened. Neither repository was edited.

## Rulings (main, 2026-12-24)

F1 FIX-NOW, done (b5630f2e2): the listed spellings, the `__builtin_`/`__libc_` forms and `%m` conversions; `valloc` and `__builtin_malloc` planted, both red. The allow-list by `nm -u` is not taken: its names differ per box and libc.
F2 FIX-NOW, done: the two fields are in the authored bundle; an allocation around `license-note` planted, red at allocation 848.
F3 FIX-NOW, done: `--check` ends in `output_done()`; every form is run against a full disk.
F4 DOC, done (K250's entry, findings.md [2¶8]). F5 NOTED. F6 followed at the merge.

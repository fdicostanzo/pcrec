# r285: toolrows-code: small defects of the test tools (lane toolrows)

**Subject.** 4bc9a840f on lane/toolrows. **Date.** 2026-12-22. One opus critic, sized: scripts and test tools only, no `src/` change.
**Drills.** `w.pa9b/` in the paths below is the critic's scratch ($PCREC_TMPDIR/scratch/crit-toolrows-code/w.pa9b); it is not committed and expires, so the fix lane copies what it needs into the .test files.

## Findings

(working copies and drill scripts: w.pa9b/)

### TOOL-1 CONFIRMED: the prune now deletes a YOUNG file it cannot see (severity: data loss, narrow; effort: small) — scripts/tmpdir.sh:47,52-59
Repro: w.pa9b/drill_prune.sh (entries young000, young311): entry and directory mtimes 10 days old, directory mode 000 (or 311), a file written NOW inside it (written in place, so the directory mtime stays old). BASE: `find -mtime -3` cannot read the directory, says nothing, and `rm -rf` fails: the file survives. SUBJECT: the age guard is equally blind, then chmod opens the directory and the second rm deletes the file. Expected: kept ("removes entries ... that hold no recent file", header).
Class: the age guard discards find's error; "could not look" is read as "nothing recent".
Proposed fix: open the directories first (the same chmod), run the age guard again, and only then rm. The first rm must not run before that re-check either.
Disposition: FIX-NOW.

### TOOL-2 CONFIRMED: one un-deletable name blocks its whole batch for ever (wrong verdict / leak; small; REGRESSION) — scripts/cloudrun prune, `push --delete "${batch[@]}"`
Repro: `bash w.pa9b/drill_cloud.sh w.pa9b/new w.pa9b tag` (branches a, b; the remote also has a TAG named cloud/main/test/a). SUBJECT: "could not delete 2 branch(es)", neither a nor b goes, and the same on every later --prune. BASE: b is pruned, only a fails. Cause: short names are resolved against all refs, git refuses the ambiguous one before sending anything, and nothing falls back. A branch deleted by someone else between ls-remote and the push should fail the same way for that one run (SUSPECTED, not drilled); it would heal at the next run.
Fix: delete by full name (`refs/heads/$br`), and on a failed batch re-list and record what is gone (a remote that refuses one ref still deletes the others: case `partial`, rc 1, P=0 although 2 of 3 are gone; healed at the next run, but the message says 3 were not deleted). Also print git's last stderr line: `2>/dev/null` hides a red pre-push gate, which now blocks all 100.
Disposition: FIX-NOW.

### TOOL-3 CONFIRMED: an EMPTY remote listing marks every branch pruned, for ever (wrong verdict; small; REGRESSION) — scripts/cloudrun prune, the `else printf 'P...` arm
Repro: case `empty` (CLOUDRUN_REMOTE points at another, empty bare repository). SUBJECT: `DONE rc=0 pruned 2`, 2 P rows, both branches still on the real remote; the next --prune with the right remote says `pruned 0` and never looks at them again. BASE: rc 1, no P row, and the next run deletes both. No branch is lost; the ledger is wrong and the count says "pruned".
Fix: the DONE line counts "already gone" apart from "deleted"; an empty listing while branches are waiting is refused (rc 1, nothing recorded) unless asked for.
A FAILED listing is right: rc 1, nothing recorded, nothing deleted (case `listfail`).
Disposition: FIX-NOW.

### TOOL-4 CONFIRMED: --prune deletes a branch that was re-pushed at a commit with no verdict (data loss, narrow; small; PRE-EXISTING, same on BASE) — scripts/cloudrun prune
Repro: case `repush` (ledger and verdict at commit A, the remote branch moved to B): the branch at B is deleted, rc 0. The verdict is asked for the ledger's sha and the delete never compares it with the remote's. Batching widens the window: every verdict is read before the first delete.
The new ls-remote already returns the sha and the awk throws it away. Fix: keep it, skip (count as kept) a branch whose remote sha is not the ledger's.
Disposition: FIX-NOW (same hunk as TOOL-2/3).

### TOOL-5 CONFIRMED: the prune tests stay green under five wrong versions (check adequacy; small) — scripts/tests/cloudrun.test
Planted one at a time; no prune check went red: (a) a failed listing read as empty; (b) P rows written after a FAILED push; (c) only the first batch pushed; (d) the batch step skips one branch; (e) `grep -qF` (substring) for `-qxF`. A sixth, rc left 0 on a failed delete, is green too. Caught: PRUNE_BATCH=1 (the gate-once check). No test has more than one batch, a refused delete or a failed listing.
Fix: make PRUNE_BATCH overridable by environment; add cases: 5 branches at batch 2; a remote `update` hook refusing one; an unreachable remote; a missing branch that is a prefix of a live one. w.pa9b/drill_cloud.sh has them all.
Disposition: FIX-NOW with TOOL-2..4.

### TOOL-6 CONFIRMED: the verdict's skip list is filled by "skipped: 0" lines, so a real SKIP is not named (wrong verdict; small) — tests/ci/cloud_gather.sh record
Repro: a log of 45 `checks skipped: 0` lines then `SKIP: PC-3 libpcre2-8 absent`: VERDICT GREEN, 41 SKIP-LINE rows, none names PC-3. The pattern is case-insensitive and takes SKIPPED anywhere; the first 40 win. Sources: 5 `checks skipped: ` prints under tests/ and 90 ok/pass/chk source lines whose text has the word (grep, an upper bound on noise; I did not read a real shard log, denied). Header and code comment both promise "a skipped row is listed, never green by absence".
Fix: list lines that START with SKIP first, drop `^PASS`/`^ok` and zero counts from the list, keep skip_lines as it is; test with noise before a real SKIP. The 200-character cut is also untested (planted away: no check on it).
Disposition: FIX-NOW.

### TOOL-7 CONFIRMED: cls_identity still passes with no bench population (wrong verdict; small) — scripts/cls_identity.py PINS["triples"]
The path is fixed (bench 0 -> 1,500 reproduced from the MAIN root), but the reason it stayed unseen is not: with bench absent the population is 25,950 against a floor of 14,000, so only a WARNING line says so. With bench it is 27,274: the floor is 51% of the population, its comment says ~90%. Commands: build_population() with BENCH_ROOT set each way.
In a tree that is not a git checkout (a `git archive` export, a D27 cell) bench_root falls back to the tree's own sibling and bench is absent again.
Fix: a floor per population (bench included), re-measured. Disposition: PLAN (or FIX-NOW if the row is to stay closed).

### TOOL-8 CONFIRMED: K169 is called FIXED, but its second named site still mixes characters and bytes (doc / false red) — docs/dev/known_issues.md K169; tests/harness/verify_rxt.py:87
The entry says verify_rxt.py needs no change because "pattern and subject agree". They agree only when both are escaped. w.pa9b/k169b.rxt, `python3 tests/harness/verify_rxt.py`: 3 of 5 cells FAIL: raw `pattern éa` with `m "\xc3\xa9a" 0 3`; raw pattern with raw subject (span (0,2)); `pattern-esc "\xc3\xa9a"` with raw subject `"éa"`. The file is decoded as UTF-8 with surrogateescape, `\xHH` as a latin-1 character. The failures are loud. They are byte-mode cells; that is the entry's own mode.
Siblings: 9 more test-side `chr(int(..,16))` decoders under tests/ (callouts, findall, lookaround x2, partlayout, quoting, recursion x2, vars); none but vars mentions pattern-esc; not drilled.
Disposition: DOC (K169: leg B fixed, verify_rxt.py open), the decoder fix as its own item.

### TOOL-9 CONFIRMED: other holes in the prune's busy guard (data loss; PRE-EXISTING, same on BASE) — scripts/tmpdir.sh:41-51
w.pa9b/drill2.sh, BASE and SUBJECT alike delete an entry a process holds open when (a) PCREC_TMPDIR ends in `/`; (b) PCREC_TMPDIR is a symlink; (c) the entry's name has a backslash (`awk -v` reads it as an escape). (a) and (b) disable the guard for EVERY entry. An entry whose program is running with no cwd or open file there (/proc/*/exe is not listed) went too, but I did not check the process was still alive: SUSPECTED. The subject makes this worse for read-only trees, which used to survive by failing (drill_prune.sh `slash`, a busy entry with a read-only directory: kept on BASE, deleted on SUBJECT).
Fix: resolve the root once (`cd && pwd -P`), pass the name through ENVIRON, add /proc/*/exe. Disposition: FIX-NOW for the root (one line), PLAN for the rest.

### TOOL-10 CONFIRMED: a tree that still cannot be removed is now silent for ever (maintenance; small) — scripts/tmpdir.sh:52-60
Both rm calls and the chmod drop stderr and the function prints nothing, so an entry owned by another user or on an immutable path is retried on every queue run with no trace, and tmpdir.sh.test pins silence on the success path only. Quiet on success is right; a survivor deserves ONE line (count and first name). By reading; no foreign-owned tree was built.
Disposition: FIX-NOW with TOOL-1.

### TOOL-11 CONFIRMED: tmpdir.sh.test does not see a chmod of trees that are KEPT (check adequacy; small) — scripts/tests/tmpdir.sh.test
Planted green: `find "$_pp_root" ...` for `find "$_pp_e" ...` (opens every tree under the root, the `ref` copy included), and a chmod placed before the age guard. Caught: `find -L`, no second rm. No case has a young or busy READ-ONLY entry, or TOOL-1's unreadable one.
Fix: a young read-only entry and a read-only `ref` keep their modes; TOOL-1's case. Disposition: FIX-NOW with TOOL-1.

### TOOL-12 CONFIRMED: the --engine=dfa floors have no test, and their c-vm stream is c-default again (maintenance) — scripts/emit_sweep.py:3765-3775, 4682-4689
`grep REACH_BASES|"plain", "dfa"` in emit_sweep.py.test: 0 hits, so a lowered floor stays green (a mistyped key is loud: the default floors apply and the run is red). Under this base c-vm passes `--engine=vm --engine=dfa`; the last wins: identical output to `--engine=dfa` on `abc+d` (33,459 bytes; `--engine=vm` alone gives 37,407) and on `[ab]+x|q`. That is why both floors are 4,770: the second is no independent control, and no VM artifact is compared. The comment says to drop emit-ir-vm but not this.
4,818 itself was not re-measured (a sweep, box rules).
Disposition: DOC (say c-vm is a duplicate here, drop it from the base's streams) plus a small test of the lookup.

### TOOL-13 CONFIRMED: an EMPTY pattern is still dropped by the patterns file (check population; small) — scripts/emit_sweep.py encode_escape / read_patterns_file
9,744 patterns written and read back (empty, all 256 single bytes, 9,472 byte pairs, edge cases): only `b""` is lost, counted as a blank line. The plan row says "fixed"; the vocabulary has no spelling for it. Fix: encode_escape's caller refuses it, or a named spelling. Disposition: NOTED in the row.

### TOOL-14 CONFIRMED: records (doc)
(a) [SWEEP-HASH-PATTERNS], [CLOUD-SKIP-VERDICT], [CLOUD-PRUNE] read STATE:not-started while their status lines say fixed / half done; their `next:` lines still list the finished half. (b) K170's own grep now finds a 14th .c probe, docs/design/checkers/checkers_model/span/r266/proto_span.c (2026-12-21); it is NOT stale: it compiles with -DSPAN_FLAGS=0 and -I of the tree root. The other 13 fail as K170 states, so the entry holds. (c) tests/mech comment "46 s on 15 ids" is copied at both sites; only the first is the per-id loop's early exit. Trivial.
Disposition: DOC.

### TOOL-15 NOTED: a branch NAME reused after a prune is never pruned again (leak; PRE-EXISTING)
Case `reuse`, BASE and SUBJECT: the P row is keyed by branch with no order, so a later R row of the same name counts as pruned: --prune skips it and --list says "pruned" while the branch exists. --status reads the same key. Fix: an R row clears the P. Disposition: PLAN.

## PROBED-AND-HELD
- Prune, 15 entries on both trees: symlinks to an outside directory at the root and in scratch/ (link removed, target untouched); a hard link to an outside read-only file (content and mode 444 kept); young file in a read-only READABLE tree kept, mode kept; busy read-only entry kept; names `-rf x`, `a b`, embedded newline, `br[a]ck`, backslash: removed, nothing else touched. The test's own link and `ref` cases pass (18 of 18).
- Cloud prune, 8 cases, local bare repositories only: prefixes and look-alikes (a, a.b, ab, xa, a.b.c, x/cloud/..) only the two ledger names deleted; failed listing; 5 branches at batch 2; partial refusal heals at the next run.
- esc_decode: `\xc3\xa9`, `\x41`, `\x09`, `\xff` right on SUBJECT, wrong on BASE (high bytes). "No corpus block carries a high byte" holds (cscan.rxt has `\\x80`, an escaped backslash).
- `/Users/` paths in code under scripts/, tests/, tools/: 0 left (one comment). studies/ and docs/ keep theirs as records.
- mech `${f##*/}`: same value as basename for these paths; the 2 selection loops were the per-id cost; the remaining `$(basename` uses there run once per row or on an error.
- skips.txt reaches the gather job (the whole build/cloudout is uploaded). SKIP lines do not change the verdict word.
- 14 plants: 4 caught (`find -L`, no second rm, batch of 1, case-sensitive skip list), 10 not caught (6 in TOOL-5, 1 in TOOL-6, 2 in TOOL-11, and `-exec +`, which is harmless at one level).

Environment: cloudrun.test has 2-3 queuewatch failures in my exported copies on BASE and SUBJECT alike (not a git checkout, probably); not counted. One early call was refused by the PCRE2 reference guard because it named that path in an `ls`; nothing was read. No denied file was opened, though a repo-wide grep printed single lines of older files under docs/dev/lanes/ (none of toolrows*).
Not reached: the DFA floor's measurement; a real shard log; b1_mover_answers.py run; the Mac (no /proc there, so the busy guard is empty by reading).

## End
CRITIC COMPLETE

## Rulings (manager, 2026-12-22)

**Not landed.** The two scripts that delete must not delete what they could not check. A fix lane, toolrowsfix, works on the branch; the rest of the lane's work stands.

| id | ruling |
|---|---|
| TOOL-1, 10, 11 | FIX-NOW together: open the directories, ask the age and busy guards again, only then remove; one line when a tree survives; tests for a young unreadable, a young read-only and a `ref` tree. |
| TOOL-2, 3, 4, 5 | FIX-NOW together: full ref names, the remote sha must equal the ledger's, an empty listing with branches waiting is refused, git's last error line is shown, "already gone" is counted apart; the critic's cases become tests. |
| TOOL-6 | FIX-NOW. |
| TOOL-7 | FIX-NOW: a floor for the bench population, since [CENSUS-BENCH-ROOT] is closed. |
| TOOL-8 | DOC: K169 says leg B is fixed and verify_rxt.py is open. The decoder itself is not in this lane. |
| TOOL-9 | FIX-NOW, all of it: resolved root, the name through ENVIRON, /proc/*/exe. Each is about a line, and it is the guard. |
| TOOL-12 | DOC, and drop c-vm from this base's streams; one test of the lookup. |
| TOOL-13 | NOTED in the row. [SWEEP-HASH-PATTERNS] then closes: the refusal on a differing count is dropped, since no file declares a count and the reader now says it. |
| TOOL-14 | DOC. |
| TOOL-15 | PLAN: noted in [CLOUD-PRUNE]. |

**Lesson.** A guard that cannot look must answer "keep". TOOL-1, 3 and 9 are the same mistake: an error or an empty answer read as permission to delete.

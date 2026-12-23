# r308 slowwalks: CODE round on the slow-compile fixes (K215, K216, K219 part, K220)

Drafted by the coordinator, 2026-12-23; ruled by main the same day (last section). The critics' texts and the prototype of the fixes are in the directory beside this file.

**Subject:** lane/slowwalks e5a9f2f8d. BASE 7e3ecda9b (the lane's parent). Main moved from 0b8f15e65 to 0c4e6e440 during the round; that is the landing BASE belongs to, and the subject merges into it without a conflict (`git merge-tree`). No change to decisions.md in between.

**Result in one line:** the fixes are right. No answer, byte, diagnostic or trust verdict moves. Two of the fixes are incomplete or cost memory (F1, F2), the shared lists have no answer test (F3), and the class has sites nobody named (F5 to F7).

## Lenses as run

| lens | model | question | why |
|---|---|---|---|
| SOUND | opus | does anything differ from BASE because a skip, a shared array or the one-time walk is not equal to what it replaced? | the promise is identity; the reach graph is a trust boundary (soundness, with adversary folded in) |
| CPLX | opus | each touched walk's bound, measured at n, 2n, 4n; the K entries' figures | the subject is about growth |
| GEN | opus | is the class closed, and would the tests notice a lost part? | bug fix (D203), plus 11 new sabotage rows (general form, with check adequacy folded in) |
| coordinator | - | corpus byte sweep, the resource suite on 13 plants, plant compile census, prototype of the fixes, re-runs | - |

## Findings

### F1 (CPLX-1) speed: a name whose own groups refer to it is still quadratic — FIX-NOW
src/opt/possessify.c, `first_eval`, label `refs:`. The sum of a list is kept only when every member resolved; a reference inside a group of its own name meets that group in progress, widens, and keeps nothing. `(?J)(z)(?:q` + `(?<a>x\k<a>)` x n + `){0}b`: 196 / 578 / 1,941 M instructions at 1,000 / 2,000 / 4,000 (re-run: same figures), possess steps x4 per doubling. BASE is far worse (262,636 M at 4,000). K216 is marked FIXED and does not list this.
Fix, built and tested (about 10 lines): keep the running sum and the count of members read, also when the reference widens. 191 / 391 / 865 M at 2,000 / 4,000 / 8,000. S5116's witness cannot see this shape: add one with the references inside the groups.

### F2 (CPLX-2) memory: the config set now costs up to 4 times BASE's memory — FIX-NOW
src/parse/rxt_source.c `seen_add`: one name index per target, in an arena that never frees. n targets that each take n configs: 136 / 455 MB at 1,000 / 2,000, BASE 50 / 127 (re-run). Instructions are lower than BASE.
Fix, built and tested: no index at all. A stamp on the config's row holds the last target that took it: 35 / 65 MB, below BASE, and fewer instructions than the subject. S5112 is re-aimed with it.

### F3 (GEN-2, SOUND-1) test gap, wrong answers possible: nothing reads a shared member list twice and checks an answer — FIX-NOW
The subject is right today. But all references to a name now share one array, and two wrong versions that miscompile silently pass every check that was tried:
- `rc_rebase_refs` writing the list in place: target `(z)(?&d)b` with d = `(?J)(q)(?<a>x)(?<a>y)?(?:\k<a>c)(?:\k<a>e)` gives no match on `zqxxcxeb` (libpcre2 on the inlined pattern and the subject: (0,8)) and a match on `zqxyycyeb` (libpcre2: none). Re-run, exit status 0, no message.
- a remembered FIRST used without the reference's caseless fold: `(?J)(?<n>A)(?<n>Ab)?a+(?i:\k<n>)[aB]+(?i:\k<n>)` on `Aaaaa` gives no match, libpcre2 (0,5). Re-run.
No corpus pattern refers twice to a name that several groups share, so the zero-mover corpus sweep says nothing about K216's sharing either. Rows S5111 to S5121 count steps only.
Fix: both patterns as .rxt cases with libpcre2 answers (the composed one in a file with a definition), and one sabotage row for each.

### F4 (GEN-6, GEN-7) test gap, diagnostics — FIX-NOW, minutes
- The clash witness passes a loop that reports the LAST clash. Operands `a a c b` instead of `a a b c` tell them apart (re-run: 'y' in a and b against 'x' in a and c). A second file that declares x tells apart the first and a later partner.
- `reach_add` linking a file's lines in the wrong order passes everything; a file with line 1 pinned and lines 2 and 3 unpinned names line 3 instead of 2 (re-run). The verdict does not move.

### F5 (GEN-3) speed, same class, missed: `unique-by` keys — FIX-NOW
src/parse/rxt_source.c, the `unique-by` clause: each new line's key is compared with every key given before it. n `under` lines in one pattern block: 93 / 298 / 1,077 M at 2,000 / 4,000 / 8,000 (re-run; BASE the same). `vocabulary` lines the same; `variant`, `analysis`, `serves` use the same clause. A `PcrecNames` replaces the array; the value keeps the earlier line's number for the refusal. Same file and same class as K220, so D203 asks for it here; if it is not done now it needs its own K entry.

### F6 (GEN-4, GEN-5, CPLX-4, GEN-11, and census rows) speed, same class, not named by any entry — DOC now (K220's and K216's LEFT), fix later
- `code_header` (src/gen/emit_code.c): 126 / 369 M at 2,000 / 4,000 distinct `code-header` lines (re-run; BASE the same).
- `--list-callouts` walks the graph up to twice per site (`lc_chain` in src/dump/callouts_dump.c): 201 walks for 100 sites. A listing only; BASE is 70 times worse or more (re-run: 272 against 18,712 M at 1,000 lines). K220's "a site reads that verdict" is true of the trust check only.
- `vars_intern_exp` (src/parse/mod_vars.c), beside the listed `vars_intern`: x2.1 to x2.3 per doubling.
- Read only, not measured: `vocab_lookup` (rxt_source.c), the pair loops of ks_measures.c, `qf_walk` in src/opt/derive.c.

### F7 (CPLX-5) speed: the lookbehind width table is rows x members — DOC now (K216's LEFT)
n groups that each refer to one shared name, all reached from a lookbehind: 55 / 180 M at 500 / 1,000 (re-run; x3.3), 639 M and 45 MB at 2,000. BASE is worse. The pattern is always refused in the end, so the likely cure for this and for the listed `wm_bref` is to refuse before the table is built; whether the test can run that early was not checked.

### F8 (CPLX-3) doc: K216 says `rc_mark_kept` is too small to see — FIX-NOW with F1
It is 20% at 8,000 and 29% at 16,000 references inside one definition (raised size limits only). Either skip a list already read, as `rc_rebase_refs` next to it does, or correct the sentence.

### F9 (CPLX-6) speed, low: chosen names make the string index quadratic, and slower than BASE — FIX-NOW, one line
`names_slot` uses the low bits of FNV-1a, which can be made to collide with 57-byte names. One target listing 8,000 such configs: 6,232 M, BASE 3,867 (re-run). The only family found slower than BASE. Folding the high half in before the mask, as keymap.c does, cures it: 8,000 configs 167 M (with F2's change too); 4,000 colliding group names 409 M against the subject's 1,038 (this change alone matters there). The index is older than this subject (K213), but this subject put pattern text on it. It does not stop a search over the whole hash.

### F10 (GEN-1, SOUND-2) doc: one comment is now false — FIX-NOW
src/parse/rxt_compose.c, pass 2: "the same reason `br_name_run` sorts its own run rather than trusting the walk". It no longer sorts and does trust the declaration order.

### F11 (GEN-9) check: `work_steps` drops the exit status — FIX-NOW, small
A `sites` source with a syntax error still prints one good record, so the line would pass with no site judged. Give each shape its expected exit status (1 for `lookbehind`, 0 for the others). The other half of GEN-9, that a counter fixed at n passes, is a limit of the counting method: NOTED.

### F12 (GEN-8) check: the skip in atomic.c `bref_mark` has no witness — NOTED
Its loss costs 15% on K216's own shape and cannot move an answer. One sentence in K216.

### F13 (GEN-10) maintenance: three private address maps beside `PcrecKeyMap` — PLAN
`GoMemo` (src/facts/groups.c), `LcMemo` (src/facts/landctx.c), `RnPosTab` (src/facts/req.c). All older, none slow. `PcrecNames` is declared in core and defined in src/parse; keymap.c is its natural home.

### F14 (coordinator) check, older than the subject: the [K218] include-chain line fails under a long temp path — NOTED
`pcrec_error.msg` is 256 bytes; with a temp directory of about 80 characters the text is cut before "carries no sha256 pin". Red on the subject in one directory, green in a shorter one (whole resource suite rc 0). r85 accepted deep temp paths as a limit.

### F15 (coordinator, freeze drift) register: [POSS-PASS-TAILS] fires — PLAN, manager's choice
The row landed on main during the round. Its trigger is "the next change to src/opt/possessify.c", and both this subject and the fix for F1 change that file. It was filed after the lane was cut, so the lane could not know. Proposed: leave it out of this fix (0 answers wrong) and say so in the row.

## Test of the prototype fixes (F1, F2, F9 together; review/fix_prototype.diff)
- Growth: the figures above.
- 2,940 patterns with shared names, bytes and stderr equal to the subject, and 2,090 compared with libpcre2 over 341 subjects each: 0 wrong. In the first pool of 1,100 the fix changed the step count of 33 patterns, so it was reached.
- 420 .rxt sources with definitions: 0 moved.
- Corpus sweep against BASE: 8,195 patterns and 496 .rxt files, 0 movers in every stream.
- The diff also carries a `noinline` on `rc_mark_kept`, a profiling aid to drop.
- Not run on it: the resource suite, and the sabotage rows (S5112 and S5116 need new texts).

## PROBED-AND-HELD
- Corpus sweep SUBJECT against BASE, 8,195 patterns and 496 .rxt files, all streams with self-check: 0 movers (see F3 for what this does not cover).
- tests/resource on the subject: 0 failed. On S5111 to S5121: each goes red on the line its header names. S161, S1763 and S1761 go red where their headers say (GEN, on the witness alone).
- S1761 is NOT changed by this subject, although the launch text lists it as re-aimed; it still applies and is still detected.
- All 2,051 sabotage rows find their anchor. 167 planted files among those the subject changes all compile. The cloud shard tables hold their populations.
- Trust graph: 300,000 random graphs, verdict and chain equal to BASE and to an independent model; with the allocation made to fail, both refuse. 910 graphs of real files with symlinks, repeated and wrong pins, cycles: 0 moved, 72 of 700 accepted with code. Its one caller always reads a graph that was judged.
- 2,750 random patterns with shared names: 0 moved, 1,868 compared with libpcre2, 0 wrong. 420 composed sources, 110 clash and 110 config invocations: 0 moved.
- The figures of K215, K216, K219 and K220 hold within a few percent, the listed LEFT items included (two names in turn up to 10% higher than written). Not re-run: the substitution template line and the .rxt sibling of K219.
- Everyday patterns: no cost in instructions or memory.

## By-id completeness
SOUND-1 F3, SOUND-2 F10. CPLX-1 F1, -2 F2, -3 F8, -4 F6, -5 F7, -6 F9. GEN-1 F10, -2 F3, -3 F5, -4 F6, -5 F6, -6 F4, -7 F4, -8 F12, -9 F11, -10 F13, -11 F6.
Re-run by the coordinator: F1, F2, F3 (both), F4 (all but the uncounted suites), F5, F6 (first two items), F7, F8 (the growth, not the profile share), F9, F14. Taken from the critics: the rest.

## Lessons for the guide
- A change that lets several readers SHARE one array needs a test with two readers of it and a checked answer; counting steps cannot see a wrong share.
- A memo kept only on the success path leaves the give-up path at the old cost: measure the shape that gives up.
- A zero-mover corpus sweep needs a count of corpus patterns that reach the changed fact. Here it was 0 for the shared lists.

## Rulings (main, 2026-12-23)

As proposed, with these changes. The fixes go on a branch off lane/landstack5, where slowwalks and bool7d are merged.

- F1, F2, F3, F4, F5, F8, F9, F10, F11: FIX-NOW. The prototype is a lead to be read and defended, not applied as it is.
- F6: `code_header` and `vars_intern_exp` are FIX-NOW too: measured, reachable, same class, and the index they need exists (D203). `--list-callouts`, the three sites read only, and F7 are filed as K223, so that K216 and K220 can say FIXED without a list of exceptions.
- F12: one sentence in K216. F14: NOTED, r85's limit stands.
- F13: PLAN, row [KEYMAP-JOIN].
- F15: agreed, left out; the row's next step says so.
- The launch text's error on S1761 is main's.
- Process: all three ACCEPTED (docs/dev/guide/critics.md).

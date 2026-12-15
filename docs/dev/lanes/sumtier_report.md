# sumtier report: the summary tier, its lint, the fresh-knowledge file, four pilots

Lane sumtier (opus), 2026-12-15, branch lane/sumtier cut from main 45aa532be. ADMIN lane. No `src/`, `cli/`,
`lib/` or `memfn/src` edits. Owner asks quoted in the brief (2026-12-15): a summary format "tight and
referential", "a lint that checks that the summary references are older than the summary", "Summary to source
files is n:m"; ruling summary-tier: yes, plus a fresh-knowledge file.

## Format

- ONE directory, `docs/summary/` (the brief's shape, kept): `CLAUDE.md` (D209 shape, added to the
  CONVERTED list in scripts/check_claudemd_size.sh so its shape findings fail), `NOTES.md` (the format and
  maintenance rules), `INDEX.md` (one `- [title](file.md) — hook` line per summary), `FRESH.md`, and the
  summaries. `docs/dev/summaries/` (the bench exec summaries) is untouched.
- A summary: line 1 `# title`, then `verified: <full 40-hex sha> <YYYY-MM-DD>` within the first 3 lines (the
  commit whose sources it was checked against; it must be a commit of the repo). Topics, not files.
- References are ANCHORS found anywhere in the text: a plan `[TAG]` (else a REFERENCES.md `### [KEY]`), a
  decision `D123` / `D123.a2` / `D123 add. 2`, a repository path (first component a top-level entry, or a root
  `*.md`), `path §N` (the heading whose title starts with N, `¶` ignored), a review `r231`. A line may carry
  none. Another summary is cited by bare file name (not a path, so not checked: a sibling summary moving would
  otherwise drift every summary that points at it).
- Budgets (constants at the top of the lint): 4 KB per summary, 40 KB for all summaries + INDEX.md (the wake
  read), FRESH.md 16 KB on its own. Today: 11.7 KB of summaries + 0.7 KB INDEX.
- Refinement, with reason: a PLAN anchor's text is the row's head plus its OWN lines, not its children's heads
  (entry's level 2 includes them). On the real tree a title edit of [LANDWALK-VM] drifted search_kit.md, which
  cites only the umbrella [LANDWALK]; a child is its own anchor. Umbrella rows ([MEMFN], [OPTLOOP]) would
  otherwise drift on every child edit.

## Lint

`scripts/summary_lint.py` (python3 -I, stdlib plus `scripts/entry` loaded in-process as the ONE plan parser).
Modes: default (RED lines + drift WARNINGs, exit 1 on RED), `--drift` (one line per drifting summary and one for
FRESH.md, trailer `summary_lint: drift N summaries, M fresh expired, R red`, exit 0), `--selftest`. Every run ends
`summary_lint: DONE rc=N`. ~0.2 s on the real tree.
- RED: a reference that does not resolve (a missing path, plan tag, D-number, addendum, § section, review); a
  summary without a valid `verified:` header or with a sha that is not a commit; an INDEX gap or dangling
  line; a malformed FRESH line; a size budget exceeded; an EMPTY summary population (K35: a sweep that found
  nothing is broken, not clean).
- DRIFT: anchors in trackers compare the anchor's TEXT at the verified commit with the working tree: plan rows
  via `entry`'s Ctx at `--rev` (both plan.md and plan_completed.md, so a row archived since drifts, correctly);
  D-entries by an extractor of every line decisions.md assigns to Dn (its `## Dn` extent plus every `### Dn ...`
  block wherever it sits: 10 addenda sit under a later D, e.g. `### D161 addendum 16` under D162); `path §N` by a
  heading-section extractor that skips fenced code. Plain paths use the owner's file-time rule: any commit in
  `verified..HEAD` touching the path (or anything under a cited directory), plus an uncommitted change.
- STOP-RULE answer: anchor-hash drift WAS computable with existing tools for plan rows (entry's Ctx/`--rev`).
  For D-entries entry's decisions profile is DORMANT (unit 1), so the lint carries its own 20-line extractor
  over decisions.md's heading grammar (the doc_census owner table is used only to confirm an addendum number
  exists). For spec sections no house extractor exists; the lint's own is 20 lines. No fallback to file-time
  was needed. When [DOC-INDEX] unit 1 wakes the decisions profile, the D extractor should be replaced by
  `entry` (one parser), noted in the script header.
- Drift compares the WHOLE D entry for `D123 add. 2` (an addendum is part of its entry); stated in the header.

## Fresh file

`docs/summary/FRESH.md`: entries `- YYYY-MM-DD HH:MM — text (refs)`, appended at the bottom; any other `- ` line
is RED. Its references are checked like a summary's. An entry older than 21 days is a drift line (`--drift`,
and gestalt): promote it into a summary or delete it. Cap 16 KB. Committed (lanes read it). Seeded with 10
entries from the journal's 2026-12-14/15 entries (timestamps from the journal headings or the commits that
wrote them): the flip landing, the utf8 census and open utf8-weighting question, O-128, U2 landed, flip-losses
started as the opt lane, the CI red on TT-9, jitloss ruled, flipspike verdicts, the owner's label remark, and
this lane.

## Pilot summaries

Written from the sources read in this lane (plan rows via `scripts/entry -l 2`, decisions.md D146/D147/D206/
D207/D208/D210, building_blocks.md §3/§7, cond_family.md §4, checkers.md "In one page" and Part 1, from_main.md
M-21, fixcap_design.md head and §9, tdfa_arch.md head, r232, flipspike/fliploss1/jitloss reports, the journal
12-11..12-15, and the memory file pcrec-pred-knowledge.md, read and not edited). All verified at 45aa532be.

| file | bytes | anchors | covers |
|---|---|---|---|
| pred_mapping.md | 3,258 | 14 | the block order, the checker product's (start, read) table, built vs exact-span rows, labels vs captures, [BACKREF-FINITE], contained-lookahead qualifier, the `&` lean (absorbs pcrec-pred-knowledge.md) |
| checkers_lookaround.md | 3,080 | 20 | [CHECKERS] state, the flip and its mechanism, D206's rulings, r232's identity and speed classes F19-F22, K190, open rows, [FLIP-LOSSES] census + spike verdicts |
| captures_tdfa.md | 2,900 | 25 | [ENG-TDFA] goal, D208 adds. 2-6, the accepted architecture, stage 1, units U1-U5 with state (U1, U2 landed; U3 in flight; U4 gated; U5 deferred), r231/r233 carries |
| search_kit.md | 2,534 | 21 | D146/D147/D157, D210, the closed walk-vs-V1 record, [OPT-A] evidence (jitloss, flipspike (c), R-53), where search work lands now |

Drift on the real tree at handoff: 0 summaries, 0 FRESH entries expired, 0 red (150 checks).

## Wiring

- `make test-doc-lint` (tests/doc_lint/run_doc_lint.sh check 7): the selftest, then the lint over the real tree
  (RED fails; drift never does). No new run_*.sh (TT-9 unaffected). Fixtures: tests/doc_lint/fixtures/summary_lint/.
- `scripts/gestalt`: threshold row `summary` (+ header line): one line `summary: N drifting (a.md, ...), M FRESH
  expired, R red (scripts/summary_lint.py)` when any is non-zero; `summary: unavailable` on a non-zero exit, a
  2 s timeout or a missing trailer. `GESTALT_SUMLINT` overrides the lint (test stub). scripts/tests/gestalt.test:
  7 new cases (names the drifting summary, fires on drift, fires on red, unavailable x4: no trailer, exit 2, hang,
  missing); the default fixture stubs a quiet lint so the all-normal run stays silent.
- scripts/INDEX.md line for summary_lint.py; gestalt's line names the new row; scripts/CLAUDE.md names the script
  (trimmed two phrases to stay under its 4 KB cap: 4,094 B); docs/CLAUDE.md and docs/dev/CLAUDE.md lines;
  docs/testing.md "Doc lint" paragraph; tests/doc_lint/CLAUDE.md lines.

## Sabotage

Selftest (`--selftest`, 26 cases, all pass): 14 RED plants (broken file ref, plan tag, D-number, addendum, spec §,
review; header removed; non-commit sha; summary missing from INDEX; dangling INDEX line; malformed FRESH line;
per-summary cap; total budget without a per-summary breach; empty population), 8 DRIFT plants (plan row text;
D entry text; a D addendum filed under another D; spec § text; small file; a file under a cited directory;
an uncommitted change; FRESH 22 days old), 4 controls (fixture green; `--drift` trailer only; churn outside
every anchor (another plan row, a CHILD row, another D, another §, an uncited file) drifts nothing; FRESH 21
days is not expired).

CODE mutations of the lint (scratch copies under $PCREC_TMPDIR/scratch/sumtier/mut, removed), each must turn the
selftest red, and each did: plan anchor drift never reported (1 FAIL: plan row text); D anchors on file-time
(1 FAIL: the churn control); D extent without foreign-placed addenda (1 FAIL: addendum elsewhere); broken refs
not red (6 FAIL); FRESH age `>=` instead of `>` (1 FAIL: the 21-day control); uncommitted changes ignored (1 FAIL);
section extractor reads fenced headings (1 FAIL: spec §); plan anchor including children (1 FAIL: the churn
control).

REAL TREE (uncommitted plants in the worktree, each reverted with `git checkout -- FILE`; green before and
after, 150 checks): the deny's tuning section number changed to a nonexistent 2.99 -> RED naming it; `verified:` line deleted -> RED; captures_tdfa.md grown to
5,300 B -> RED per-summary cap; 12 pad summaries (49,937 B) -> RED total budget; [OPT-A]'s `next:` text changed
-> drift on search_kit.md and checkers_lookaround.md (the same sentence is also in [ENG-LOOK], which the latter
cites); [LANDWALK]'s own text -> drift on search_kit.md; a [LANDWALK-VM] (child) title edit -> no drift; D210 text
-> drift on both summaries citing it; a D209 edit -> no drift; a blank line appended to memfn/CLAUDE.md
(file-time) -> drift on search_kit.md; a FRESH entry dated 2026-11-20 -> one FRESH drift line.

## Checks run

- `python3 -I scripts/summary_lint.py --selftest`: 26 cases, 0 failed (`summary_lint: DONE rc=0`).
- `python3 -I scripts/summary_lint.py` (real tree): checks passed 150, failed 0; drift 0, 0 fresh expired.
- `make -s test-doc-lint`: see STATE AT HANDOFF (the final run after the report commit).
- `bash scripts/tests/gestalt.test`: 105 pass, 0 fail (before the INDEX wording edit; the script is unchanged since).
- `python3 -I scripts/entry --lint-scripts`: 79 index lines, 0 failures.
- `bash scripts/check_claudemd_size.sh --all`: 502 files within limits.
- `make -s test-plan-lint`, `make test-codegen`: see STATE AT HANDOFF.

## Proposed process edits

NOT applied (the brief: report only). Exact text:

1. `.claude/skills/pcrec-manager/SKILL.md` §1, insert after step 1 (wake.md):
   "1b. **Read the summary tier** (owner 2026-12-15): `docs/summary/INDEX.md`, EVERY summary it lists, then
   `docs/summary/FRESH.md`. Run `python3 -I scripts/summary_lint.py --drift`; a drifting summary named there is
   re-read against its sources (not trusted) until it is refreshed. The summaries give the whole picture; dive
   into a source only through a summary's anchor."
2. Same skill §6, step 3 (wake.md), append:
   "wake.md keeps what the NEXT session needs to act: in-flight lanes, held merges, the work queue, owed runs,
   this session's open questions. Detail about a current issue that will matter for days (a measurement, a
   ruling's consequence, a known-red cause) goes to `docs/summary/FRESH.md` as a timestamped entry, committed;
   a fact that is now settled goes into its topic summary (bump `verified:` after re-reading the sources).
   Before rewriting wake.md run `summary_lint.py --drift`: promote or delete each expired FRESH entry, and
   refresh each drifting summary the session caused."
3. `.claude/skills/pcrec-manager/landing.md`, a new bullet:
   "- The summary tier at landing: run `python3 -I scripts/summary_lint.py --drift` on the merge. A drift line
   this landing caused is cleared in the landing (re-read the moved anchor, update the summary, bump
   `verified:`), or the landing commit names it owed in FRESH.md. RED already fails `make test-doc-lint`."
4. `docs/dev/lanes/BOILERPLATE.md`, Delivery bar, a new paragraph:
   "A lane whose change moves an anchor a summary cites (a plan row's text, a D entry, a spec §, a cited file)
   runs `python3 -I scripts/summary_lint.py --drift` before delivery and updates each summary it drifted (re-read,
   edit, bump `verified:` to the lane's tip before the summary commit). Drift a lane did not cause is not its
   to fix; name it in the report."
5. Memory files that become POINTERS (the manager's own edits; the lane writes none):
   - `pcrec-pred-knowledge.md` -> one line: "Predicate <-> pcrec mapping: docs/summary/pred_mapping.md (absorbed
     2026-12-15)"; keep only the "How to apply" judgement line if wanted.
   - `pcrec-walk-default-closed.md` and `pcrec-simd-last-lever.md` -> pointers to docs/summary/search_kit.md
     (their facts are D210 and the closed walk-vs-V1 record, both summarised there).
   - `pcrec-predicate-blocks-guiding-light.md` keeps the owner's preference line and points at
     pred_mapping.md for the block facts.
   - MEMORY.md gains one line: "[pcrec summary tier](...) — read docs/summary/ (all) + FRESH.md at wake; lint
     scripts/summary_lint.py".
6. Optional, gestalt already does it: the 30-min heartbeat needs no new step; gestalt's `summary` row fires on
   drift, expired FRESH entries or a red lint.

## STATE AT HANDOFF

STATE: delivered. Branch lane/sumtier; tip named in the handback. Rulings file: empty at every check (no R-n applied).
Validation: selftest 26/26, real tree 150 checks green with 0 drift; gestalt.test 105/0; test-doc-lint,
test-plan-lint and test-codegen as recorded in the handback message (run after this report's commit).
Owed: none. Not done: the process edits above (proposals only, by the brief).

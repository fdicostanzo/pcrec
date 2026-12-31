# Review r444 — memfn-lmrot-code (CODE): kit R-70, the rotated landmark walk, and its timing job (DRAFT)

Coordinator draft, 2026-12-31. PROPOSED dispositions are for the manager to rule.

## Subject
- SUBJECT `lane/memfn-r70` = 02ea6bf6ae5a6845c72bd1e226a5ae32a276d0f6 (rev-parsed at freeze, as expected). BASE 190e82816 (lane parent).
  14 commits; no src/, memfn/src, memfn/include, lib, cli or shared change after fc3a19f58 (checked).
- Freeze of rulings: origin/main af99e4aae, main feb75f7a4; decisions.md/plan.md last touched on origin/main at 08efc6f6a.
- FREEZE NOTE 1: the rulings record R-0..R-8 (`docs/dev/lanes/r70_rulings.md`) is NOT on the subject; it sits untracked in
  the lane's worktree. The round read a copy taken at 16:25 (sha256 0ff934e7…, `R/r70_rulings.md`). Its R-8 is stamped "~16:30"
  while the file's mtime is 15:30:27; small, but the record's clock is off by an hour or the stamp is.
- FREEZE NOTE 2: the "r429 lessons" the brief cites have no record on the subject (no `r429` in docs/dev/reviews, memfn/docs or the
  guide); the timing brief quoted the manager's list verbatim.
- Review tree worktrees/crit-memfn-lmrot-code and a clean BASE archive, both `make CC=gcc-16 -j2` (unlocked), r70_report.md removed.

## Lenses as run
| lens | model | question | why |
|---|---|---|---|
| code-scope-and-checks | opus | Is the rotation confined to exactly the fact it claims (site property, PF/MLINE/VM-hat byte-identical, deny = BASE, answers), and would its checks (S6030-S6036, S68, pins) go red if not? | manager sized ONE code critic; scope + check adequacy + pin package folded |
| timing-job-and-rule | opus | Does the job measure, gate and read what the rule says, and does the rule say exactly R-70's DONE WHEN (r429 lessons; population)? | timed tonight; the rule freezes on this round |
| verification | coordinator, inline | every CONFIRMED finding re-run (reader code read, boxqueue lines, compiles, two coordinator plants V1/V2) | all claims were quote, one-call or plant claims (skill §6.2) |

Coordinator jobs: per-plant detector runs (8 rows, plant and clean subject); V1/V2 plants; dual identity sweep (see "Pending").

## Plant detector table (coordinator; plant tree vs clean subject)
| row | detector | plant | clean | REACH on clean / plant |
|---|---|---|---|---|
| S6030 | landwalk §5 | red (7 failed) | green | prints / not |
| S6031 | landwalk §5 | red (3) | green | prints / not |
| S6032 | landwalk §5 | red (4) | green | prints / prints |
| S6033 | landwalk §5 | red (8) | green | prints / prints |
| S6034 | landwalk §5 | red (4) | green | prints / prints |
| S6035 | g2gate | red (1) | green | SAB_REACH_POP |
| S6036 | g2gate | red (1) | green | SAB_REACH_POP |
| S68 | codegen [M5-SEAM/DD-12(7)] | red (19) | (control still running at draft time; see Pending) | none |
| V1 (window_check.c `if (why_stream) return why_stream;` removed) | g2gate + landwalk | GREEN, GREEN | — | — |
| V2 (window_legacy.c `t->hit_stream = s->hit_stream;` removed) | landwalk | red | — | — |

REACH printing on the plant for S6032-S6034 is NOT a defect: the runner runs SAB_REACH on the clean tree only
(run_sabotage_matrix.sh:44-49), which is what R-2's "reached on the clean compiler only" means (code HELD-6).

## Findings (by id; PROPOSED disposition)

### Timing job and rule (these gate tonight's run)
- **TIMING-3 (CONFIRMED, verified)** — the job cannot run as queued. It derives its tree (`T=$H/../../../../..`), its leg and
  its compiler (`LEG=$(basename "$0" .job)`) from `$0`; `scripts/boxqueue add` copies the script to `$Q/.incoming/NAME.PID`
  for the dry-run (boxqueue:1047-1048) and runs it as `$rd/job` (1043, 1266). So `add` REFUSES both legs (the dry-run cannot
  find the rule), and past that `--ready` would call a missing `$T/scripts/loadshame` (exit 75 forever) and CC would be `job`.
  The clang symlink's name never reaches the job (cp follows it). loopstep's jobs hard-code absolute paths for this reason.
  **PROPOSED FIX-NOW** (before the freeze): absolute tree path pinned in each job, LEG/CC a literal per file (two real files).
- **TIMING-4 (CONFIRMED, verified by reading r70t_read.py:25-48, 66)** — completeness is read from keys PRESENT: rows come
  from whatever `args.json` exist, a cell with a missing arm/layout is dropped (`C = {k: v ... if v}`), `rows` is printed and
  never compared to 314, pop.tsv is never opened. Critic drill: a 50 %-losing cell with one tn layout line deleted vanishes,
  verdict HOLDS. This is the r429 lesson exactly. Also cell() pairs layouts by position, so two missing layouts in two arms
  shift the groups silently. **PROPOSED FIX-NOW**: expected key set = pop.tsv rows x the row's texts x {ta,tb,tn} x 16; any
  missing key is a STOP naming it.
- **TIMING-5 (CONFIRMED, verified r70t_read.py:53)** — the "3 of 4 placement groups" clause lets a cell that meets all three
  DONE WHEN bars at the median read `placement` and the gcc verdict HOLDS (drill: 27.5 % loss, noise 0, held in 2 groups),
  while rule l.66 says the LOSS is "word for word" DONE WHEN. The clause is loopstep's precedent; the noise definition itself
  is the right referent of "its program's own noise" (HELD). **PROPOSED FIX-NOW** (rule text, before freeze): either a gcc
  `placement` cell fails mark 1, or the rule states plainly that it adds loopstep's 3-of-4 clause and main accepts it at the
  freeze. Coordinator leaning: count gcc `placement` as a FAIL-pending-cause (DONE WHEN literally), since R-70 names the bars.
- **TIMING-6 (CONFIRMED, verified r70t_read.py:80-82)** — VOID outranks a LOSS: a real loss on a non-void text plus one VOID
  text reads VOID, the leg is re-run and the first file discarded, against the rule's "A FAIL is never re-run". Neither text
  nor code states the precedence. **PROPOSED FIX-NOW**: the rule states STOP > FAIL (on a non-void text) > VOID (or main's
  order) and the reader implements that sentence.
- **TIMING-7 (CONFIRMED, verified r70t_read.py:84-87)** — the closing line and exit code read the gcc leg only: a STOPped or
  VOID clang leg leaves `VERDICT r70 gcc HOLDS`, rc 0, with no clang losses listed, though DONE WHEN's second mark is "the clang
  losses listed"; the selftest ASSERTS this (`nolegs`, `differ` want gcc HOLDS). The shared-fields compare is order-dependent
  (the second leg named is the one STOPped). **PROPOSED FIX-NOW**: closing line not HOLDS unless the clang leg listed; a
  shared-field difference STOPs every leg.
- **TIMING-1 (CONFIRMED, verified: 2 compiles + movers.py:10)** — movers.py's ARMS lack groups-off x -i (byte and utf8), so
  "EVERY corpus mover of the per-arm census" is six of eight arms; 3 of the 14 are themselves nocap -i rows, and
  `(?<=\w)\s*?a` at `--no-captures -i` is a mover (rotated once, deny plain) that the census never enumerates. R-4 asked the
  population to cover the -i movers. **PROPOSED FIX-NOW** (population, before freeze): add the two arms and re-make pop.tsv,
  or state the omission in the rule. (The coordinator's own dual sweep arm list also lacks nocap -i; see Pending.)
- **TIMING-2 (CONFIRMED, verified: `[a-z]{2,}[<>][a-z]`, F824392bfaf, now in 4 other tracked lane files)** — gen_pop.py's
  unseen filter excludes only its own output path, so at the subject every kept fresh pattern is "seen" in the lane's other
  evidence files; re-running gen_pop draws a different population, and rule "Open 1" ("deterministic, re-made against the
  frozen build") is false as worded; no file names the commit the draw ran against. **PROPOSED DOC** (rule/fresh.tsv header
  names the draw commit; or `seen()` excludes `docs/dev/lanes/r70_evidence/`); and the freeze answers Open 1 as "kept as pinned".
- **TIMING-8 (CONFIRMED)** — at exactly 0.10 / 5 % the float subtraction counts a LOSS (1.1-1.0 > 0.10). Harsher than the
  request, never weaker. **PROPOSED FIX-NOW (XS, ride with TIMING-4)**: compare at the printed 3 decimals or with a 1e-9 margin.
- **TIMING-9 (CONFIRMED; selftest re-run 7/7 by the critic)** — the selftest is built with the REAL writer over two leg dirs
  (that r429 lesson HOLDS), but R70T_STUB is one constant per arm: noise 0, equal groups, so no case reaches `placement`,
  UNDECIDED, a bar edge or a missing key (4, 5, 8 all pass it); its BAD case is a state a real leg never reaches (a real BAD
  stops before `time`, so the reader STOPs for "no times" — the wrong cause). **PROPOSED FIX-NOW**: per-(arm, layout, text)
  stub figures and cases for 2-of-4, at-bar, a deleted row, a deleted cell line, loss+VOID, differ with argv reversed.
- **TIMING-10 (CONFIRMED)** — `head -1 | grep -q FROZEN` passes "NOT FROZEN"; `s256`'s `||` fallback never runs (pipeline
  status is cut's). RULE_SHA is the real gate, so no wrong run follows. **PROPOSED FIX-NOW (XS)**: whole-token FROZEN test.

### Code and checks
- **CODE-1 (CONFIRMED by coordinator plant V1)** — every pcrec FIND is a window site, so the production refusal is
  wf_check's `kit_stream_check` call (window_check.c:134-135; mf_define skips site_check when the family routes,
  compose.c:1384). S6035/S6036's G2 cases use the windowless `s0` and reach only site_check's call. Plant V1 (the wf_check
  return removed) leaves g2gate AND landwalk GREEN; `hit_stream` is set by no test besides g2_gen.c. Smaller sibling: the
  window_legacy.c:142 copy has no row (V2: landwalk goes red, so a missing ROW, not a missing detector). Severity maintenance
  (no byte today; pcrec never states a bad value). **PROPOSED FIX-NOW** (S): one G2 window-family refusal case with its
  control + a row planting window_check.c:135; one row for the translate copy (detector landwalk §5).
- **CODE-2 (CONFIRMED, static)** — S68's re-anchor leaves the DD-12(7) class's new sibling (the rotated arm's `do lo++`) with
  no plant, and the class's own detector ([M5-SEAM/DD-12(7)] in run_codegen_tests.sh) has no landmark-walk fixture; only §5's
  exact-line match would see a residual edit there, incidentally. The re-anchor comment's "the rotated arm is S6033's and
  S6032's" reads as coverage those rows (other defects) do not give. **PROPOSED FIX-NOW** (S): an S68 twin on the rotated
  kit_out + a landmark-walk fixture in the [M5-SEAM] table as its detector; correct the comment.
- **CODE-3 (judgement)** — R-7 and 0b4788647's subject read D207 as "(B) re-pin in the SAME commit"; D207 (decisions.md:10466)
  says re-pin "to that change's LAST src COMMIT", which no commit can name of itself, so a following commit is the house
  shape (every prior SELF-PIN). The real cost was 10 intermediate commits with a red recidentity. Pin itself correct
  (fc3a19f58 is the last src commit; ABASEPIN moved as habit). **PROPOSED DOC**: the record says "owed with the first commit
  after the move", not a same-commit rule; R-7 stands. Coordinator note: memfn/CLAUDE.md's own line ("a kit byte move lands
  with its pins in the SAME commit … a split commit is a delivery failure") is the rule the lane read; the manager may want
  that line and D207 reconciled.

## PROBED-AND-HELD (summary; full texts in review/)
- Scope (code HELD-1, -5): 25 hand witnesses x 6 arms x 3 trees = 450 compiles beyond the corpus: BASE vs SUBJECT moves 19
  cells, every one a multi-byte-set landmark walk, by exactly one line; PF, MLINE, VM-hat, window family, memchr landmark,
  DFA scan walk byte-identical; deny == BASE on all 150 cells. `hit_stream` is a caller statement read by no gate; no kit
  table names a compiler (D252 held).
- Answers (HELD-2): 19 rotated cells x gcc-16/clang, ans.c digests identical with guard pages; every start 0..n incl. n == 0.
- Constructions (HELD-3): every mf_site construction zeroed; whole-struct copies carry the field; set at one place.
- Other re-askers (HELD-4): MLINE is memchr-only; VM hat re-asks and is left unset per R-3 — the critic measured it at 1.00
  jump/byte on gcc-16 arm64 (record true); ideas.md's "reqrun hop between them" is slightly inexact (not filed).
- Pins (HELD-8): MF_SITE_ABI 32 readers by grep moved in fc3a19f58; floors 5/4 cover default argv only, house shape; c-vm
  ASSERT_ZERO right. Anchor checker: 2649 rows, all anchors resolve.
- Timing HELD: arms called directly (drv2.c's own noinline wrappers; one dispatch per pass by design); timed = answer-checked;
  census whole-line; VOID formula matches; pop.tsv sha matches the rule; 314 = 14+64+64+172, all 14 present; leg minutes consistent.

## Pending at draft time (.coord/HANDBACK-PENDING)
- DUAL identity sweep (SUBJECT-deny vs BASE; SUBJECT vs BASE; c-default + c-vm; byte, utf8, -i, -i utf8, nocap, nocap utf8):
  NOT STARTED — waiting in 5-minute steps for the Mac suite lock, held by r64u3rb2 since 16:24. The code critic's 450-cell
  hand sweep and the lane's census are the identity evidence until it lands; it lacks the nocap -i arm (TIMING-1).
- S68's clean-subject control (run_codegen_tests.sh) still running.
The coordinator appends both results to STATUS.md and this draft when they land.

## By-id completeness
CODE-1..3, TIMING-1..10: all verified (13/13). FIX-NOW proposed: TIMING-3, -4, -5, -6, -7, -1, -8, -9, -10, CODE-1, CODE-2.
DOC: TIMING-2, CODE-3. REJECTED: none.

## Lessons for the guide
- A queue job must never locate its tree or name its leg from `$0`: boxqueue runs a COPY (TIMING-3). Add to the timing-job
  brief template and to the harness-fidelity lens: "dry-run the job from a copy in another dir".
- A stub that is constant per arm cannot reach any boundary of the reader it tests (TIMING-9): selftests of a verdict reader
  need per-cell stub figures.
- A field checked by a shared function must be planted at EACH CALL SITE of the check, not only in the function (CODE-1).
- BSD `mktemp -d` without a template ignores TMPDIR: run_codegen_tests.sh (`WORKDIR="$(mktemp -d)"`) wrote its work dir under
  /var/folders during the coordinator's S68 detector run (self-cleaned). A repo-script fix (template) is owed; a scope-mandate
  note for the manager.

## RULINGS (kit manager, 2026-12-31 ~17:05)

Every proposed disposition is RULED AS PROPOSED. FIX-NOW: TIMING-1, -3, -4, -5, -6, -7, -8, -9, -10, CODE-1, CODE-2. DOC: TIMING-2, CODE-3. REJECTED: none. All land BEFORE the freeze. Choices:
- **TIMING-5:** DONE WHEN LITERALLY. A gcc cell that fails all three bars at the median FAILS mark 1, whatever its placement groups say. Loopstep's 3-of-4 clause is NOT added. A FAIL may name `placement` as its suspected cause in the listing, but it stays a FAIL.
- **TIMING-6:** precedence is STOP > FAIL (a loss on a non-void text) > VOID > HOLDS, stated in the rule and implemented by that sentence, with a selftest case for each pair.
- **TIMING-7:** HOLDS needs BOTH legs read and the clang losses listed. A shared-field difference STOPs every leg.
- **TIMING-1:** add the groups-off x -i arms (byte and utf8), and re-make pop.tsv. Every NEW row passes the answers and jump checks before the freeze.
- **TIMING-3:** each job is a literal file per leg, with an absolute tree path. It is proved by a `boxqueue add --dry-run`-style COPY run (the round's process lesson).
- **CODE-1, CODE-2:** new rows take ids from main.
- **CODE-3 (DOC):** the record states the (B) re-pin is owed with the first commit that moves program bytes, and that here it landed as a follow-up (0b4788647). The report says why.
- The pending dual corpus sweep is the coordinator's; its result goes in as an addendum.

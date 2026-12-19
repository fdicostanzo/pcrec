# r251 memfn-landctx-design — lens ruling

## Findings

### RULING-1 — CONFIRMED (record read) — doc (contract, D80) — effort S — blast: every pcrec handoff artifact with a stated context, from unit 4
The design's D80 hunk list (subject l.305-308: cli.md §1.16, registry.md §6) misses the caller contract the render
actually changes. docs/spec/match_api.md §6.3.7¶11 (review tree, l.2573-2575) promises for `<PREFIX>_REQ_HANDOFF`:
"the pre-check's search block returns the LEAST CANDIDATE `c >= max(0, startpos + min(0, K))`: no occurrence of the
landmark has its position 0 in `[max(0, startpos + min(0, K)), c)` ... (where that is the whole run, `c` is the least
occurrence)". Under PC1 (subject l.209-215, "the least c ... AND c >= w AND s[c - d] in S_-d") an occurrence whose
context fails IS skipped, so a landmark occurrence lies in `[lo, c)`: the sentence becomes false. Repro by reading:
subject `(?<=abc)z` on subject "xz..abcz": today c = 1 (first `z`); under PC1 c = 7, with the occurrence at 1 inside
`[0, 7)`. Same staleness, lighter: registry.md §6¶8a row `precheck-assign-byte` (l.171, "one `memchr` behind the empty
test finds it") and tuning.md §2.43¶3c (l.996, same words) describe the kept landmark as one memchr; with a context it
is the subject's l.258-264 loop. Expected: the design names these three hunks and WHO lands them (the moving fact is
stated at pcrec's unit 4; D80 says the same change), e.g. in the unit table's unit-4 row.

### RULING-2 — CONFIRMED (code read) — maintenance — effort S — blast: KR-1b's commit and pcrec's unit-4 commit (`make test` / `make test-axes` red)
The new `MF_OPT_DENY` row `pres-ctx` (subject l.237-241) meets four checks that ENUMERATE the kit's rows; the design's
gates (unit table l.343-346, "What moves" l.293-308) name none of them, and one changes owner mid-stream:
(a) tests/axes/memfn_arm.py:399 population: `--list-axes`' memfn rows must equal MEMFN_CLASS's keys exactly ("a row
the kit adds with no classification ... is RED", :19-21). KR-1b must add (`pres-ctx`,`default`) and (`pres-ctx`,`simd`)
as ASSERT_ZERO (nothing is stated before unit 4, subject l.296-300), and pcrec's UNIT-4 commit must re-class both as
DIFFER with a measured floor and a named witness, or test-axes reds at unit 4 (ASSERT_ZERO = "exactly 0 differ").
(b) tests/ci/cloud_axes_shards.tsv: the row's two axes jobs must sit in exactly one shard; `make test`'s
test-cloud-population (Makefile:606, tests/ci/cloud_population.sh -> cloud_axes_check.sh: "A job in no shard ... is
FAIL by name") reds otherwise; fix is `make cloud-reweight KIND=axes` in KR-1b's commit.
(c) docs/spec/registry.md §6¶8b `memfn` section floor 16 -> 17 (§6¶8: "raised in every change that adds a kit row"),
plus the row in §6¶8a's table AND its prose class list ("the `fd-*` rows and `pres-set-lead` of budget `any` and layer
`scalar`"). axes_registry_check.sh:195 only checks rows >= floor, so a missed raise is silent: rule only.
(d) tests/memfn/rows.tsv + row_floors.tsv (rows_check.py A/D): the `pc` table's PC1/PC2 must be printed by the trace's
exit REACH walk (rows_check.py:13-17 names the walked tables: compose.c `arms[]`, runcmp.c, ofsskip.c `fn_rows[]`) and
listed in rows.tsv, with reason `pending-site:`/`contract-reach:` at KR-1b and `pcrec` from unit 4.
Also: docs/spec/cli.md §1.16 (review tree l.288-296) carries NO row list ("the rows are the `memfn` section of
`--list-axes` (`registry.md` §6)"), so the subject's "docs/spec/cli.md's `--memfn=` list (§1.16) ... gain the row"
(l.305) names a hunk that does not exist; adding one would restate registry.md. Expected: a gate line per check, and
the unit-4 re-class in main's unit-4 row.

### RULING-3 — CONFIRMED (record read) — maintenance — effort S — blast: the kit lane that builds KR-1b
Q-5 (subject l.382-383, and l.303-304) lists the stale "a kit byte move is a pcrec abi event" wording at memfn/CLAUDE.md
and memfn/NOTES.md only, and asks it as a question. At the freeze it also stands, LIVE, in
.claude/skills/pcrec-memfn-manager/SKILL.md:83-90 ("THE ONE EXCEPTION ... A kit change that moves ANY byte pcrec emits
lands ... with pcrec's abi bump") and memfn/NOTES.md:154 (besides :55), both listed STALE in docs/dev/lanes/abiif_report.md
l.36 (the skill) or matching it. The kit manager's own skill is the brief a KR-1b/unit-4 build lane runs under: it
directs the abi bump the design rules out (l.300-302, "re-pin at the SAME abi (116 at T)"; artifact header reads
`abi 116`, kit/t/abcz/m.h:1). And it is not open: D207 Consequences already rule "The memfn files are the kit session's
to reword (listed in abiif_report.md)". Expected: Q-5 becomes an owed text change listing all live sites by grep
(`grep -rn 'abi event' memfn/CLAUDE.md memfn/NOTES.md .claude/skills/pcrec-memfn-manager/SKILL.md`), landed before or
with KR-1b. (integration.md:1177-1178 is a step record, R4e'.0b; leave it.)

### RULING-4 — CONFIRMED (record read) — doc/maintenance — effort S — blast: every cross-reference between this design, flipcand_design.md and D211
The design names its units KR-0, KR-1a, KR-1b and KR-2 (l.180, 200, 247, 339-347). In the records "KR-n" already name
MAIN'S kit requests: D211 Consequences (decisions.md l.10472) "Kit requests KR-1 (context span on the PRE entry) and
KR-2 (R-54 amendment: set-only STAY, per-state verdict via `mf_ask`, walker kind on the ADVANCE site at RM-1)";
flipcand_design.md rev 2.4 l.709, 724, 730, 779, 1088, 1159, 1362 use KR-2 for the R-54 amendment. The subject's KR-2
is "a WORD form of the chain ... or a rarest-first order" (l.347), a different thing; and KR-1 = all of R-55 in the
records, while the subject splits it. A later "KR-2's trigger" or "KR-2 lands" is ambiguous between the walker-kind
amendment and the chain's word form. Expected: unit ids in their own namespace (e.g. LC-0/LC-1a/LC-1b/LC-2, or
R55-0...), with one line mapping "KR-1 (D211) = R-55 = these units".

### RULING-5 — CONFIRMED (record read) — doc — effort XS — blast: the design's record of a ruling
l.109-110: "[FLAG-DEMOTE] LANDED ... It did not carry row 47 ("the memfn deny map stays one map", flag_demote_map.md)".
The quoted source says the opposite verb: flag_demote_map.md (freeze) l.789-790 "Rows 15 and 47 are carried as before
(15: `xdeny` names its writer, the driver; 47: the memfn deny map stays one map)". Register row 47 (architecture.md
l.659) still reads "open", and plan [ARV-10-ONE-DENY] STATE:not-started, so the design's conclusion (R-55 is not ordered
against [FLAG-DEMOTE]; R-55's step is row 47's next event) holds; only the citation inverts its source. Expected:
"[FLAG-DEMOTE] kept the deny map one map (flag_demote_map.md: row 47 'carried as before'); the row stays open".

### RULING-6 — CONFIRMED (record read) — doc — effort XS — blast: R-55's Gate, the request's own precondition
R-55's **Gate** (requests.md l.1162: "pcrec runs the fail-fast census (C-b1) FIRST ... if it stands, main WITHDRAWS this
request ... main tells you the verdict") is not mentioned anywhere in the subject. The verdict exists (dev_journal.md
2026-12-18 "flipcen DONE": "C-b1 PROCEED (V3 ...) ... R-55 to the kit stands (b proceeds)"), but the kit's ledger at the
freeze carries no verdict notice (requests.md/responses.md: no `C-b1`/`PROCEED` after l.1162; the priority note states
the order, not the verdict). The design uses C-b1 as evidence (l.67-68, 282) without stating that the Gate it rests on
is met and where. Expected: one line in the header: "Gate met: C-b1 PROCEED (dev_journal 2026-12-18, flipcen); told to
the kit by the 2026-12-19 priority note".

## PROBED-AND-HELD

Records read at the freeze (6c2473822, via `git show`): decisions.md, plan.md, requests.md, responses.md,
dev_journal.md, flipcand_design.md, plan_row_bodies/REQ-LOOKAROUND.md, flag_demote_map.md, architecture.md register,
abiif_report.md; review tree for spec/tests. 0 compiles used (budget 40); no runtime witness (min/max w n/a, subject
length n/a): every item below is a record or code read.

Owner/record quotes checked WORD FOR WORD (7, all match):
- "design first" = R-55 heading (requests.md l.1132). "kit-start: go" = priority note (l.1183).
- D212's mark sentence (l.48) = decisions.md l.10480, exact.
- `context-producer-home` "foobar" with starting index -3 = REQ-LOOKAROUND.md 2026-11-18 ruling ("foobar" is the only
  quoted span; "at index -3" at l.41 is an unquoted paraphrase).
- `flip-recovery-bar`, `flip-verify-home`, `flip-flag-budget` = D212 l.10478-10481; the design's restatements
  (l.62-63, 125-126, 136, 241) agree.
R-55 restatements diffed (Asked 1-5, semantic operation): CORE (c+d outside [0,n) fails), reads below `lo` legal,
`omin` for offsets >= 0, ASSIGN = least hit whose context holds, NOMATCH miss, "Nothing new comes up" (MF_CLASS_V 11
stays): all 6 agree. R-55's text = flipcand's KR-1 draft (l.1330-1360), identical.
Rulings paired:
- D211 DIS-5 (walker kind = SEAM event at RM-1) vs the design's separate step 31: agrees with flipcand register row 47's
  stated DEFAULT ("TWO separate MF_SITE_ABI events", flipcand l.1400). Held.
- Priority: R-55's own line vs the 2026-12-19 note "R-55 first": the design (l.106-107, 352) follows the note and keeps
  independence. Held.
- `flip-build-go` hold vs a kit build: D212 add. 1 scope ruling "The kit work is not held by optimization hold"; census
  C-b1 PROCEED (journal 2026-12-18). No conflict.
- D212 mark vs D77/Q-6: D212 (later, specific, requires the mark to CROSS) governs; Q-6's recommendation agrees. Held.
- D168's context record is {set, includes-absent, exact}; the seam carries no absent bit and the kit's CORE rule rejects
  c < w. Held because pcrec does not state negative members (flipcand l.568-573 "NEGATIVE WIDTH-1 MEMBERS: NOT TAKEN";
  sabotage `lc-negative-skipped`, l.1245), so no stated position needs "absent satisfies".
- D147 add. 9 + D144 item 4 (own `--memfn=no-NAME` row in the same commit): met (l.237-238).
- D195 caller-effect: `no-pres-ctx` classed caller-facing on a measured slower cell (x1.014-1.017): consistent. Q-4's
  "not a public flag" matches the record's literal word "bit" (D212 Decision (bits)); it reads the OWNER's ruling, so
  the owner should confirm it (the design addresses Q-4 to "main/owner": acceptable).
- D207 / abi: artifact stamps `abi 116` at T (kit/t/abcz/m.h:1, m.c:409); MF_SITE_ABI 30, MF_MAX_BACK 8, MF_CLASS_V 11
  (memfn.h:39, 308, 1217). "Not a pcrec abi event" for a program-only move agrees with D207. MF_SITE_ABI readers outside
  the kit are comments plus memfn_sites.c:499, so "pcrec needs only the rebuild" holds at the grep (D94 grep still owed).
- [FLAG-DEMOTE] LANDED (D195 add. 1; 5a55e750e): R-55 (5)'s ordering question is moot, as the design says.
- Register row 47 / [ARV-10-ONE-DENY]: trigger fires at KR-1a; the design declines it WITH a reason (no MF_D_* bit, no
  channel), as architecture.md register rule (4) requires. [KIT-DENY-CLASS]'s trigger fires too; the design classes its
  own row and asks main about the 15 (Q-3). Both correctly raised.
- Census figures (388 of 860 LC; C-b1 every regime PASS) = journal 2026-12-18; x1.044 floor and V2/V3/V4 = flipcand
  l.842-861. Root CLAUDE.md's memfn row already reads D207's way (Q-5's claim) — held; completeness is RULING-3.

## End
CRITIC COMPLETE

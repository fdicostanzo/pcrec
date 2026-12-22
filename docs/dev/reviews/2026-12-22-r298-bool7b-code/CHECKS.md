# Critic CHECKS, round bool7b-code (r298)

Coverage: the new section was run on R/subject (9 checks, 0 failed, rc 0), on all 17 new plants, on S210's tree, and on 12 plants of mine (`CHECKS/plants.py`, `plants2.py`; work tree seeded from S4941 with the subject's sources, control `P0-none` green). Logs: `CHECKS/logs/*.bool`. "Survives" = the new section stays 9/0. I did not run the other suites against my plants: only this section names the package (`features_opt_check` was also run for P11). No suite, no mech.

## Findings

### CHECKS-1 CONFIRMED: ten of my twelve plants survive the new section; at least five would be wrong answers once U7d removes row 14 (severity: maintenance today, answer for U7d; effort small; blast radius tests/bool_ops only)
Each line: plant (site) | witness | subject | planted.
- **P2** `spanned[no]` loses `|| place != AT_OUTSIDE` (span.c:128) | `--no-captures '(?:(^a)&.)(?1)'` | row 4 at 10 | row 14 at 7. This is row 4's "a call whose target lies in an operand", the design's own (0,2) miscompile from the other side. No line of refusals.tsv has it: `(a&b)(?1)` HOLDS an `&`, `(?:(^a)(?1)&..)` calls from inside.
- **P4** `edge_rep` drops the two-copies line (span.c:258) | `a$\n{1,2}&...` | row 8 at 1 | the `$` becomes empty: tree `{((a_)n{1})&...}`, so `a\n\n` would be accepted.
- **P6** the CAT arm reads `t->r->edge` after the rewrite (span.c:382-384; the code comments on exactly this order) | `a$\Z&a` | `{((a_)_)&a}` | `{((a!)_)&a}`: never matches. No case has two right-edge anchors in one concatenation.
- **P7** `flatten` does not carry the inner chain's `flag_at` (mod_boolops.c) | `a&(?:(?i)b&c)` | row 2 at 10 | row 14: the flag is accepted in silence.
- **P8** `pcrec_bool_flags_moved` drops ungreedy, nocap, dupnames, arestrict | `(?U)a+&aa`, `(?n)(a)&a`, `(?J)a&a`, `(?aW)\w&a` | row 2 | row 14, all four. The tsv has only i, s, x, m.
- **P9** `pcrec_bool_add` does not copy on growth (more than 4 operands) | `a&b&c&d&e&f` | tree `{a&b&c&d&e&f}` | tree `{e&f}`: four operands lost, same row 14 text. No case has more than 3 operands.
- **P5** rows 5 and 6 swapped in the enum | `\G(?m:^)a&a` | row 5 at 0 | row 6 at 6. Order pairs 3/5, 4/5, 5/7 and 6/7 have a case; 5/6 has none. Wording only.
- **P3** a finished group read as a cycle in `never_written_out` (span.c:177) | `(a)(b(?1)(?1))(?:(?2)&..)` | with the advice | without. Wording only.
- **P10** `hit_min` ignores the definition (span.c:79) | `.rxt`: `(?&two)x&~(?:b&c)`, two = `a&~(?:b&c)` | caller's offset 14 | "definition 'two'", offset 7. Wording only.
- **P12** a filter's end walked with nothing after it (possessify.c `pss_bool`) | `\d+&~(?>\d+)` | row 9 at 5 | row 14. I found no wrong answer from it (four lazy or alternating witnesses stay refused); it shows only that `pss_bool`'s filter line has no case.

Detected: **P1** (3 tsv lines and `def in_operand`) and **P11** (`all` matched by prefix; both the section and features_opt_check).
Smallest fix: 4 lines in resolver_check.c (P4 in `some[]`; P6, P9 and one more in `cases[]`), about 8 lines in refusals.tsv, and re-pin 91 and 33. P2, P4, P7 and P9 deserve sabotage rows.

### CHECKS-2 CONFIRMED: S4929 does not plant what it says (severity: maintenance; one line; S4929)
Header: "ROW 2 IS NEVER ASKED"; SAB_DESC: "no inline flag is seen around an `&`". The plant is `return false && m->caseless != d.caseless || m->dotall ...`. `&&` binds tighter than `||`, so only the caseless comparison is gone. Observed: 4 of the 7 row 2 lines red (the `(?i)` ones); `(?s)a&b`, `(?x)a & b` and `(?m)^...$` stay green. Its reach population (`^2	`, 7) counts lines the plant cannot touch. Fix: `return false; (void)m; (void)d;` in place of the expression, and expect 7 red lines.

### CHECKS-3 CONFIRMED: S4944 and S4947 give the same evidence (severity: maintenance; small)
The FAIL lines of the two logs are identical (`diff` of the FAIL and want lines is empty; 12 of 33 resolver cases pass in both). Every tree is read at the derivation hook, so any later placement looks like "not resolved yet". S4947's header promises more: the discharge "reads a filter's `$` as the subject's". No case shows that, so nothing tells "after the discharge" from "after the derivation". Fix: say so in the header, or give S4947 a program whose discharge verdict changes. Both rows' reach population is `then_derive|3`, an identifier in the checker; it stays satisfied if `cases[]` is emptied. Point it at a case line.

### CHECKS-4 CONFIRMED: S4949 is red only through an internal error (severity: maintenance; small)
Header: the path reader "takes `b` as the follow and drops the cut". Observed on its two red lines, `(?>a+)(?:a&a)b` and `(a)a++(?:a&a)`: `internal error: possessify: A1 continuation disagrees with FOLLOW`. The cut is not dropped; `ps_node` alone is planted, the other readers still answer, and the tie between them fires. The design's plant is "a PATH reader seeing nothing", with the group no longer named. As built the row tests the tie, not the refusal. Fix: correct the header, or plant the readers together (`ps_node`, `item_first`, `first_eval`). S4951 is also red by an internal error on 19 of its 21 lines (the two `--count-groups` lines return rc 0), but its header says so and that invariant is its subject: fine.

### CHECKS-5 CONFIRMED: two items of the design's U7b row are missing (severity: maintenance; two lines and one row)
- Test: "`a&(?i)b|c`: the letter `c` is parsed caseless [H3]". The only case is refusals.tsv line 26, which compares the row 14 text at offset 1; that text is the same whether `c` is caseless or not. The code is right today: with the case added to the resolver checker the subject gives `({a&[]}|[])`, and `a&b|c` gives `({a&b}|c)`. Fix: add those two lines to `cases[]`.
- Plant: "the call row removed (`(?:(^a)(?1)&..)`)". S4943 removes only the calls from OUTSIDE; that witness stays green under it. My P1 is the missing half and goes red on 3 lines and one definition, so the tests hold and only the row is missing.
The other plants of the design's list are delivered.

### CHECKS-6 SUSPECTED: no resolver case holds a group (severity: answer for U7d; small)
`resolve` has an arm for A_CAP, A_ATOMIC and A_LOOK (span.c:365). Every group in `cases[]` and `some[]` is `(?:...)`, which makes no node, and `render` prints `?` for a capture (observed: `(^a)&.` gives `{?&[]}`). If the arm returned early, `(^a)&.` under `--no-captures` would keep its `^` for the derivation to turn into never. Not planted (my cap of 12 was used). To confirm: plant `return` there and run the section. Fix: render A_CAP and A_ATOMIC with their body, and add one case each.

### CHECKS-7 CONFIRMED: "written from the design, not from a run" holds for most lines of refusals.tsv, not all (severity: doc; one sentence)
The design never spells some of the expected text: row 10's names (`(?R)`, `(?C1)`, `${name}` for a pattern that says `${v}`, `(?&name)`) are registry spellings, and the once-callout text is "in its own words" in the design. The texts of `empty` and `tilde` entered the design in this same change (marked [U7b]), so there the two are not independent. Fix: say this in the file's header.

### CHECKS-8 CONFIRMED: what the moved pins gave up (severity: maintenance, nits)
- check10: `D2_UNMEASURED_CEILING` 12 -> 14, because the search alphabet has no `&` or `~`. The quantifier promise for the two new rows is unmeasured, and the two slots could be filled by any other row. A structured try holding `a&b` and `a&~b` would let the ceiling stay at 12.
- check07: a by-name module is left out of every configuration, so no check asks whether switching `bool-ops` ON moves another construct. I ran it: the first four columns of every `--list-syntax` row (584 fields) under `all` and `all,bool-ops`; 5 differ, all of them `&`, `~`, `a&b` or `a&~b`. Holds today, unguarded beyond section 2's 8 patterns.
- features_opt_check part 7: the comment says "`a&b` is text under it", but the check compiles `(?=a)b` and reads the stamp. The off test does cover the claim.
- The rest gave up nothing: counts moved by the two rows or two files; the reject table skips `off-plain` rows on both sides, but its literal 133 still sees a row wrongly flagged; registry and PC-3 gained an arm for them.
- Section 3's last check ("no text outside row 12 names --engine=vm") reads the EXPECTED file, not output. It is a lint of the tsv and adds nothing once the 91 texts are equal.

## PROBED-AND-HELD
- **The 17 new rows, exact red lines** (tsv line = pattern): S4927 off test, 4 `all` cells. S4928 off test, 12 cells (4 under each of none, std1, all). S4929 4 lines of row 2 (CHECKS-2). S4941 3 lines of row 2, one by row (`(?i)(?:(?-i)a.&ab)` -> 14) and two by offset. S4942 `\d+&(\d)\d*` and `a&(~b&~c)`. S4943 3 lines of row 4 and definitions `called`, `recursive`. S4944, S4947 21 resolver trees each (CHECKS-3). S4945 2 lines of row 8 and all 8 of `some[]`. S4946 4 resolver cases, no tsv line. S4948 one line, `(?>\d+)&^\d$`. S4949 2 lines (CHECKS-4). S4950 the 3 `--count-groups` lines, rc 0. S4951 21 lines and the timing case. S4952 2 lines of row 10. S4953 3 lines and 2 resolver cases. S4954 both row 13 lines. All match the block their header credits, except as said above. None is red by a pinned count alone.
- **The 8 re-aimed rows**, header witness on subject and plant: S1154 `(?m)a$` match (0,1) -> nomatch. S210 `(a\Qb)c\E)` match -> "unmatched closing parenthesis" at 9. S3357 (0,4) -> (0,3) on `aadd`. S3704 refused at 17 -> compiles. S1683 the code-c refusal -> compiles under `all`. S1676 `(?*a+(?C1))(?C"x,once")a+c` "may change" -> "does not change what it matches". S465 HANDOFF 12 -> 0 (its header says 3; the only change to req.c here is the added A_BOOL label, so I take the drift as older). S94 internal errors on 3 of 23 `atomic_quant.rxt` patterns, which its header calls the designed outcome. Intent unchanged in all 8. I ran witnesses, not the suites.
- **Section 2 can fail**: none of the 17 new rows reddens it, but S210's tree does (`\Qa&b\E|c`).
- **Off test**: 12 of its 15 cells go red under S4928; `[a&&b]` never does, it is a control.
- **Resolver timing case**: 415 us at 50 loops, 442 us at 250 (ratio 1.07, limit 2.5; up to 1.36 seen on the busy box). By reading, a walk repeated per level would give about 5. No plant shows it.
- **Tree-wide audits** in a `git init`ed copy: check_shards, 91 sections in exactly one of 18 shards; cloud population, mech 1881 ids, axes, ubsan and asan 48 scripts each, all PASS; m6read_check_sab_anchors rc 0, 1881 sabotages and 1966 anchor sites, 117 runner plants; `test-bool-ops` is in TEST_SECTIONS, .PHONY and san_scripts.txt. 12 other sections are missing from .PHONY, none from this change.

## End
CRITIC COMPLETE

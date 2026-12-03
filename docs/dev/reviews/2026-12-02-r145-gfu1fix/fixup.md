# fixup findings — critic round gfu1fix (r145)

## Findings

### FIXUP-1 — F12's register half is not in the subject; a new comment points at text that does not exist yet (CONFIRMED)
- r143 F-id: F12 (ruled FIX-NOW: "row 19 -> done <sha> for the three named sites; N remaining listed").
- Observed: `docs/dev/guide/architecture.md` is untouched by the whole U1 change (`git diff --stat 139ec8a97 768355583` does not list it). Row 19 (architecture.md:632) still reads "open" and still lists the three walkers U1 replaced (`pflw_walk`, `st_why_walk`, `pf_admit_walk`). The fix-up's new `PCREC_FIRST_ROW` comment (internal.h:406-408) says "the older hand walkers that remain move onto it as ride-alongs (row 19 lists them)". At SUBJECT, row 19 does not list them. The history index line says "register row 19 status text for the manager". That fits docs/dev/guide/CLAUDE.md ("the manager updates the register at each landing"), so the omission may be deliberate.
- Expected: either the row-19 text lands with U1, or the manager writes it in the landing commit. Either way, until it lands the internal.h comment's "(row 19 lists them)" is false.
- Severity: doc. Effort: XS (one register row: done <sha> for 3 sites, plus the r143 F12 list of remaining walkers: findings.c:570, emit_dfa.c `pcrec_revend_form`/`dfa_select`, emit_iter.c `iter_retry_rows`, compile.c `fit_walk`, entries.c:310, req.c `RB_ROW_SCAN`). Blast radius: none in code.
- Disposition for the manager: owed AT LANDING (manager-written per the guide's rule). It is not a lane defect if that hand-off was intended.

### FIXUP-2 — graph_form.md §2.4 / units-table U1 cell still state as-built claims the fix-up made false (CONFIRMED by reading)
- r143 F-ids: F2, F3, F9.
- graph_form.md:238 (§2.4 NEW plants): "the `lookaround` row's action does not write `row`" (the WRITER: **nfa.c's loud failure fires on every lookaround**). At SUBJECT nfa.c no longer has its own check. The failure fires in `pcrec_look_row_of` at the reach raise (`plant:S3686` on `(?=ab)`: rc 1 "internal error: a lookaround's lowering row was read from a node that has none").
- graph_form.md:685 (units table, U1 cell): it still lists "the product row's raise through `pcrec_lb_raise`" (stripped to U2 by the F3 ruling) and still has S1640 in U1's binding-check column (retired).
- The §1.2 "As built" sentence corrects F1/F2's accessor part only. The F3 ruling keeps §2.4's COLUMN list as the target, so the table of columns is fine. These three sentences are U1-scoped as-built claims, not target text.
- Severity: doc (design of record). Effort: XS (one "As built (U1, r143)" line in §2.4: the first reader is the reach raise; S1640 retired; product raise to U2). Blast radius: the U2 lane reads §2.4 as its starting state.

### FIXUP-3 — F6's comment fix missed two sibling sites that still say "an unstamped node claims both engines" with no A_LOOK exception (CONFIRMED by grep)
- r143 F-id: F6 (the "three comments"). The three named comments are fixed: internal.h `Ast.reg` block :1683-1686, `pcrec_ast_engines` :6081-6083, src/parse/NOTES.md.
- Siblings still unqualified:
  - src/opt/select_engine.c:169-173 (THE MECHANISM block): "This analysis ANDs `pcrec_ast_engines()` over the tree. An UNSTAMPED node contributes ANY_ENGINE, so a forgotten stamp fails in the UNSOUND direction".
  - internal.h:5540-5543 (`pcrec_ast_stamp`'s comment): "A PRODUCER THAT FORGETS TO CALL IT yields nodes claiming BOTH engines".
- For an A_LOOK both are now false. The node excludes the DFA by its row mask, and a missing stamp is a loud internal error (`plant:S3719`: rc 1 "a DFA-excluding node carries no registry stamp to name it" on `x(?=bc)` under default, `--engine=vm` and `--no-captures`).
- Severity: doc/maintenance. Effort: XS (the same one clause, applied twice). Blast radius: comments only.

### FIXUP-4 — S3686's REACH does not discriminate: it passes whether or not `(?=ab)` still reaches the row writer (CONFIRMED by reading; REACH passes on subject)
- r143 F-id: F2 (S3686's text was rewritten by the fix-up; its REACH was carried over unchanged).
- SAB_REACH is `"$PCREC" ... --pattern "(?=ab)" && echo REACH-LOOK-BUILT`. It only checks that the compile succeeds. Suppose a later `ctx-node` widening (U2's byte-expressible conjunct, for example) made `(?=ab)` an A_CTX. The `lookaround` row's LOOK action would then never run, the plant site would be unreached, and REACH would still print REACH-LOOK-BUILT.
- Its new siblings do this correctly: S3718/S3688 grep `RX_ENGINE "vm"` for `bar(?=baz)`, and S3719 greps the `(?=...)` WHY.
- Severity: check (MECH-REACH class). Effort: XS (grep `RX_ENGINE "vm"` or the `(?=...)` WHY, as S3718/S3719 do). Blast radius: S3686 only.

## PROBED-AND-HELD

- **Rulings, by grep and reading:**
  - F1: `u.look.row` is read only in ctxnode.c (`pcrec_look_row_of` :168/:171, plus the writers :209/:231), so G2's named grep lists only ctxnode.c.
  - F1/F2: every reader goes through the accessor (`ear_row`, `nfa_look`, `pcrec_look_reach_chars`, both deferred and port raises). The first reader in pass order is the port's reach raise.
  - F4: the `stamp` row refuses A_LOOK (`ear_stamp`). No other reader of `pcrec_ast_engines`/`reg->engines` exists in src/cli/lib.
  - F5: the kindrow A_LOOK cell is `NFA_ERASED_LOOK` with the sound-default comment, and S1638 is re-anchored to it.
  - F6: `why_of_node`'s NULL `reg` is loud, and the three named comments say "name and offset only".
  - F14: the COMBINING RULE text is corrected.
  - F11: moot after the strip. Two rows again; tuning.md §2.32 "two rows" is true; `--list-axes` is byte-identical base vs subject (1 compare each).
  - F3 strip complete: 0 hits in src/lib/cli/tests/docs/spec/scripts/docs/dev/guide for LOOK_DFA_CHECKER, LOOK_DFA_ENDMARK, LOOK_VM_ENDMARK, LOOK_REACH_CWMAX, LOOK_REACH_NONE, attempt-look/attempt_look, carries_checker_row, AttemptLookFacts, checker_lb, forces_attempt_look. `earliest_dfa_excluding` lost its `checker` parameter; axes_dump.c is back to base's plain loop; `look_row_admits` lost the NULL-`applies` exit; `pcrec_bot_node`'s comment names its two real callers. No half-wired switch is left: `pcrec_look_erased` and `look_reach` switch only over existing enum values, with no `default:`.
- **Plants (status.txt: all 14 apply=ok make_rc=0).** Witnesses run on subject, plant and (where it exists) oldplant, old outputs deleted per run:
  - S3683: LOUD, the named internal error on `(a)b` and `abc` (oldplant rc 139). DESC/figure true.
  - S3686: LOUD, accessor error on `(?=ab)` and `x(?<=bc)` across default, `--engine=vm`, `--engine=dfa` and `--no-captures` (oldplant rc 139).
  - S3718: LOUD, "a lookaround reached the engine verdict's stamp row" on `bar(?=baz)`, `(?<=ab)c` and `x(?=bc)` on all routes. This is the deletion plant F4 asked for.
  - S3719: LOUD on `bar(?=baz)` (also under `--engine=dfa`, where subject names `(?=...)`) and on `(a)(?=bc)`, `x(?=bc)`, `\1(a)(?=bc)` and `(?1)(a)(?=bc)` under default, vm and `--no-captures`.
  - S3684: SILENT-MOVE, `(a)(?1)` `--no-captures` dfa -> vm, same as oldplant.
  - S3685: LOUD, a downstream internal error instead of ISLAND_ANCHOR_WHY (the new DESC is true).
  - S3687: SILENT-MOVE, `rx_VALID_LB` 3 -> 0.
  - S413: SILENT-MOVE, LB 2 -> 0.
  - S746: answer move on `((?:a(?*!q)|aq)(?:xy){0,4}q)`: aqq/aqxyq/aaqq nomatch vs pcre2 match, on the default route. That is 3 m-cells, consistent with the header's "1 pattern".
  - S3688: `bar(?=baz)` on barx gives match 0 3 vs nomatch.
  - S126: `a(?=b+c)|ab` on abd gives default 0 1 vs pcre2 0 2.
  - S1638: `a*(?=a(?!a))` on aaa gives nomatch vs 0 2.
  - S3689: moves no answer or stamp (registry display only, as its text says).
  - S342: now the UNSOUND class its title names. `(?<=a|b)x` on cx with `-fno-ctx-node` gives match 1 2 vs pcre2 nomatch; oldplant:S342 answered nomatch (sound A_CTX). The default path is unchanged.
  - Every REACH (12 rows that have one) PASSES on subject. Every row except S746 FAILS its REACH on its own plant.
- **Anchors:** `python3 -I worktrees/crit-gfu1fix/scripts/m6read_check_sab_anchors.py` exited 0: 1,449 sabotages, 1,511 anchor sites, all resolve; 81 runner plants and 39 twins apply.
- **S1640 left nothing dangling.** The file is deleted, there is no row list or script reference, and it is out of the cloud shard table. Remaining mentions: the S746 header (the retirement reason), graph_form.md §2.4/units cell (FIXUP-2), and tests/ci/measured_mech.tsv, a generated measurement history that keeps retired ids by design.
- **No admitted input reaches the new internal errors.** population_look (1,650 rows, its own flags) on subject: 1,590 compile, 60 refuse, 0 internal errors, 0 crashes. All 60 refusal messages are identical to base. A 1-in-6 sample (275 rows) x {`-fno-ctx-node`, `--engine=dfa`} had 0 internal errors and 0 crashes. Pattern length 4..1,529. About 2,700 compiles in all.

CRITIC COMPLETE

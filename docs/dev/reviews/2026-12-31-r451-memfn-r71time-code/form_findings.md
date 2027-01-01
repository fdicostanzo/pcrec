# form

## Findings


### FORM-1 (CONFIRMED; check; XS; blast: 4 sabotage rows) S6030/S6031/S6032/S6034's SAB_REACH probes the DEFAULT artifact, while their detectors now read the FORCED one, so the probe cannot tell plant from clean (r144 GATE-1)
The runner runs SAB_REACH on the CLEAN tree (run_sabotage_matrix.sh:44), so printing on the plant as well is no runner fault. But GATE-1's standard is that the probe should show the witness reaches the behaviour the plant moves. Since R-71, the plant's effect shows only under `--memfn=walk-rotated`, and none of the four REACH lines passes it.
- S6030 and S6031 are drift from this lane. Their REACH greps the plain pf / VM-hat table loop in the default artifact. Under R-70 the plant rotated that loop by default, so the grep failed on the plant (inferred: there is no R-70 plant here). Under R-71 the default loop stays plain in both trees.
- S6032 and S6034 grep only `!rx_landmark_bytes[subject[landmark_position]]`, which both loop forms contain. So they never discriminated, even under R-70 (pre-existing).
- S6073 and S6076 are the right shape: they pass the lever and grep the `, 1)) do landmark_position++; while` line.
Repro: `plants/S6030/tree/build/pcrec --features all -p rx --memfn=walk-rotated -o o.c --pattern '\d[a-z]+\d'` and then S6030's own plain-loop grep. It prints on the subject and not on the S6030 plant. Likewise S6034's witness `(?:a+)+b -i --no-captures --memfn=walk-rotated` with S6076's rotated-line grep prints on the subject and not on the S6034 plant.
Fix: add `--memfn=walk-rotated` to all four REACH commands. For S6032 and S6034, also grep the rotated line as S6076 does. Only the row files change. Detection is not affected (see PROBED): every plant is caught by §5.

### FORM-2 (CONFIRMED; doc; XS) S6030/S6031's Detector comments still claim "its deny no longer equals the default"; under the R-71 plant the deny DOES equal the default
I applied run_landmark_walk.sh §5 by hand to both plants (form/s5/plants.txt).
- S6030 goes red on `forced, a byte loop is rotated`, `no table loop` and `the lever moves nothing` at pf and memchr, and on `the lever moves more than the walk's loop` at 2 walk witnesses.
- S6031 goes red on the same three checks at vmhat.
- Neither plant goes red on `the deny is the default's text`.
The comment was half-edited ("R-71: under the lever") and half kept from R-70. Fix: "the witness's forced artifact holds a rotated loop, and the lever moves it".

### FORM-3 (CONFIRMED; doc; XS; design note for the round) "the deny wins over the force" holds only within ONE `--memfn=` string. Across two flags the later flag wins (cli.md §1.16¶4), and the spec hunks do not say so
Observed (subject, witness `\p{Lowercase}+\p{Uppercase}`):
- `--memfn=no-walk-rotated --memfn=walk-rotated` gives the ROTATED loop;
- `--memfn=walk-rotated --memfn=no-walk-rotated` gives plain;
- `--memfn=no-walk-rotated,walk-rotated` gives plain (kit_opt_state reads the string in any order).
This is the contract as written (cli.md ¶4; span-loop has the same shape), so it is not a defect. But tuning.md section 2.66 of lane/memfn-r71¶1, the registry.md row and options.def all say flatly "the deny wins over the force". Suggest "given in one `--memfn=` string (across flags the later wins, cli.md §1.16¶4)".
Consequence for this round: kit/run.sh `both`, and hence STATUS sweep D, pass TWO flags. Sweep D's zero therefore tests the CLI's later-wins rule, not kit_opt_state's deny-wins. The committed check that binds deny-wins is §5's single string `--memfn=walk-rotated,no-walk-rotated` (the r_fn comparison), which V1 turns red.

## PROBED-AND-HELD
- SEMANTICS (options.c:99 kit_opt_state; pffind.c:331): `> 0` rotates only for a bare token with no `no-` token; the deny is -1 and unset is 0. span-loop (window_span.c:54-55) reads the same. mf_opts_check accepts the bare token because the row is MF_OPT_PAIR. `--list-axes` row 255 shows `walk-rotated pair any scalar --memfn=no-walk-rotated|--memfn=walk-rotated` with the new help text, matching options.def.
- IDENTITY, 6 witnesses (the 4 walk rows of §5, `(?:^|,)[a-c]+\d`, `[a-z]+[A-Z] --no-captures`; Pattern headers checked): SUBJECT default == BASE --memfn=no-walk-rotated byte for byte, 6/6. SUBJECT force with `__builtin_expect(X, 1)` written back to `X` == BASE default (R-70's text), 6/6. So force is exp1 exactly and the default is the old text.
- §5 hand-applied to the SUBJECT: 35/35 checks pass.
- PLANT MATRIX (§5 hand-applied, 28 compiles each): every plant is red on §5.
  - S6030: 7 red; S6031: 3; S6032: 4; S6033: 16; S6034: 4; S6073: 8; S6076: 4.
  - V1 (deny rotates): 8 red, on `deny moves default` and `both != default`. emit_sweep's ASSERT_ZERO (no-walk-rotated, c-default) and memfn_arm's ASSERT_ZERO also bind it.
  - V2 (hint dropped): 8 red, on `forced not ROT-once` and `lever moves more`. Also red on codegen residlmwalk's guard regex and G2 WALKROT's strstr "if (__builtin_expect(".
  - V3 (`, 0)`): 8 red on §5, and red on residlmwalk's regex, which requires `, 1))`. G2 WALKROT would NOT catch V3 (strstr only), but it is covered twice.
  - S6033 (default on) is also bound by recursion identity (B) at 029d24b38, by emit_sweep/memfn_arm ASSERT_ZERO and by G2 (unset sites would rotate).
  - Each of the four facts (default identity, force = exp1 exactly, deny wins, hint present and correct) is bound by at least one committed check. No fact is unbound.
- PINS: 190e82816 (R-70's parent) held FILEPIN = ABASEPIN = 029d24b38, so "back to 029d24b38" is exactly the pin R-70 replaced. The src commits between 029d24b38 and 190e82816 (K278, K283-K288) landed under that pin. A grep for fc3a19f58 and 029d24b38 finds no other live reader (only r70/k278b reports and r70_rulings); the Makefile names only the env var.
- ABI: no event. The default is byte-identical to the old text, and the force moves the matcher program only (D207). The abi digits are 121 in all arms, and §5's awk check shows the forced loop line is the only difference, so the stamps do not move. MF_SITE_ABI stays 32 (no layout change). The builtin has precedent in emitted code (emit_dfa.c, emit_iter.c) and is listed in formhash.c:63.
- emit_sweep/memfn_arm: the force cells `--memfn=walk-rotated` / `walk-rotated=force` mirror span-loop's `=force` convention (memfn_arm.py:457-463, run_axes.sh:1420-1429).
- Budget: about 340 compiles of 400. Minimum witness: 7 §5 patterns x 4 arms x 11 binaries, plus 6 identity patterns x 4 arms.


## End
CRITIC COMPLETE

# CRITIC ident: memfn-lc0 (r255)

## Findings

### IDENT-1 CONFIRMED (maintenance; the guard network) -- row S3064 and its G2 twin no longer compile: `kit_pres_run_span(s, r_)->len` on a by-value return
- Where: tests/mech/sabotages/S3064_reply_claims_one_more_position.sh:25 and :31 (SAB_AFTER, SAB_AFTER2) and its twin
  memfn/tests/run_g2_pres.sh:290-291 (plant S3064, listed in PLANTS and PLANT_TWINS) at SUBJECT. Both spell the run
  span through the pointer form `kit_pres_run_span(s, r_)->len`; LC-0 changed the accessor to return `mf_wspan` BY
  VALUE (kit.h:370, presence.c:95). The lane re-aimed S3111's twin in the same file and S4651 uses `.len`, but
  missed S3064 because its ANCHOR (compose.c ask_sel/define_sel) is in a function the subject does not touch: the
  plant's AFTER text, not its anchor, is the reader of the changed signature.
- Repro: copied SUBJECT memfn/src to ident/s3064/src, applied SAB_BEFORE->SAB_AFTER and SAB_BEFORE2->SAB_AFTER2
  (count 1 each), `gcc-16 -std=gnu11 -fsyntax-only ... compose.c` -> `compose.c:1106:157: error: invalid type
  argument of '->' (have 'mf_wspan')` (ask_sel) and the same at :1297 (define_sel). At BASE the same text compiles
  (returns `const mf_wspan *`).
- Consequence: mech reports S3064 as ANOMALY ("the plant does not compile", run_sabotage_matrix.sh:4092) -- the full
  mech is no longer clean; run_g2_pres.sh `--plant S3064` (and its twin pass) dies in fail_setup ("the planted kit
  does not compile", :795). The EXTENT classifier (C2) loses its only decision plant until re-aimed. Not an answer
  defect; the subject's code is fine.
- Fix: `kit_pres_run_span(s, r_).len` in all four spellings (row x2, twin x2), and regenerate nothing else (anchor
  unchanged). Defect class: a signature change whose readers include SAB_AFTER texts of rows anchored ELSEWHERE;
  sibling grep at SUBJECT: `git grep -n "kit_pres_run_span" -- tests memfn/tests` -> these 4 are the only `->` uses
  (S4651 already `.len`). The lane's row census keyed on ANCHOR functions (kit/anchor_map_subject.tsv) cannot see it;
  a grep of every changed declaration's name over tests/mech/sabotages + memfn/tests would.
- Effort: 4 one-character edits. Blast radius: S3064 row + its G2 twin. Design: landctx_design.md "The readers
  raised" (kit_pres_run_span by value); flipcand_arch.md S24 addendum (row re-aims).

### IDENT-2 CONFIRMED (maintenance; the guard network) -- row S687 no longer builds: its AFTER names `prefix`, a local the split moved into ofs_fn_decide
- Where: tests/mech/sabotages/S687_fn_prefix_rendered_when_empty.sh row (SAB_AFTER `if (!prefix) o->puts(o->u, "\n");`
  above `for (unsigned j = nr; j-- > 0;)`). At SUBJECT the anchor still matches ONCE (ofsskip.c ofs_fn_render), so the
  row APPLIES, but `prefix` is a local of ofs_fn_decide only (ofsskip.c ~830); render sees `pl->nr`/`pl->rung`.
- Repro: the coordinator's plant (kit/PLANTS.md): `S687 | APPLIED memfn/src/ofsskip.c x1 | BUILD FAILED:
  memfn/src/ofsskip.c:843:10: error: 'prefix' undeclared`. At BASE `prefix` was fn_define's local beside the loop.
- Consequence: mech S687 -> ANOMALY (run_sabotage_matrix.sh:4092, "a compile failure is not a catch"); the
  "empty PREFIX slot writes a byte" guard (memfnarms) is unmeasured. Same class as IDENT-1: the lane re-aimed the rows
  whose ANCHOR text moved (S691/S692/S695 in the same function) but not a row whose anchor survived while its AFTER
  text reads a name the refactor removed.
- Fix: re-aim to the plan, e.g. `if (!pl->nr) o->puts(o->u, "\n");` (equivalent only if "no PREFIX row" <=> nr 0:
  fn_rungs on a non-NULL prefix returns >= 1? -- the re-aimer must check; else carry `prefix != NULL` on fn_plan,
  which D77 forbids without a reader, so the nr form is preferred if it holds). Sibling grep: every SAB_AFTER under
  tests/mech/sabotages + memfn/tests/run_g2_*.sh for names removed/retyped by the diff (`prefix`, `body`, `x.`,
  `kit_pres_run_span(...)->`, `fn_define(`): only S687 and S3064 (IDENT-1) hit.
- Effort: one line + mech row run. Blast radius: one row. Design: landctx_design.md "THE FUNC DEFINE'S TWO HALVES";
  flipcand_arch.md S24 addendum (LC-0's row re-aims).

## PROBED-AND-HELD

- (a) kit_pres_run_span view vs BASE's raw pointer: every reader listed (finder.c fd_pres: rs->len, rs->set[j],
  kit_run_decide(kit_wspan_at, rs, ...); presence.c kit_pres_picks: rs->set[*], rs->len; window_parts.c
  run_part_terms: run->set[*], run_bytes(kit_wspan_at, run, ...); precheck.c precheck_define: .len). kit_wspan_at reads
  only set[j]; kit_run_reply (mf_run_reply) holds no pointer, so no reader keeps &rv past its block. The view differs
  from the raw span only if start != 0 / core_lo != 0 / core_len != len / w != 0, and compose.c pres_run_check
  (compose.c ~596-617, reached from kit_presence_check from site_check, which ask_sel:1090/define_sel/presence.c:302
  all run first) refuses each, so BASE can never see a different value. HELD (code).
- kit_pres_member_term (term[nterm-1]) vs term[0]: every caller passes a non-run pspans entry; kit_presence_check
  refuses nterm != 1 and offset != 0 for members (compose.c ~683-688). No remaining direct `pspans[..].term`/
  `alts[0].spans[0]` reader outside presence.c's accessors (grep). HELD.
- kit_pres_head vs the moved loop: same predicate (non-run, verify, order 0), same "last wins". HELD.
- set_at/set_index/wf_at vs BASE printf: text identical for offset 0 and > 0 in all three branches (count 1, tableless,
  table); differs only for d < 0, which no caller can pass: verify_chain's terms are admitted by ofs_fn_applies
  (offset < 0 -> 0, ofsskip.c:106) via run_part/precheck (precheck.c:78) and ofsskip's own arm (ofsskip.c:979). Branch
  conditions equivalent ((count==1 || !table_ref) then count==1 inside). New arena use (an idx kb per SET term per
  render, incl. every fit-test render) is size-only; no allocation-failure injection exists in memfn/tests. HELD.
- kit_back_bound: `off` is long, admitted >= -MF_MAX_BACK (8) by pred_kinds (compose.c:491), so `%u` of
  (unsigned)-off == `%ld` of -off; PARAM_FL marking unchanged. HELD (reached: `attempt_position >= 2/3/5` emitted).
- (b) the reorder: ofs_fn_decide takes `const mf_sink *o` and reads only simd_open/simd_close (type-enforced: no
  write to the real sink is possible without a cast; none exists); its renders go to the fit test's own counting sink
  with art->words restored. run_comment reads h->note_tag (pcrec: constant "[OPT-REQPOS]"; G2 h_note_tag/pz_note_tag
  constant), p, ofs_fn_scan (pure) and writes only `o`; it reads nothing decide writes (site_rec.fn_pick, art->fn_body,
  arena) and decide reads nothing it writes. `s` passed to decide == &art->sites[handle-1].site (BASE's). Failure path:
  BASE wrote the comment then failed, SUBJECT fails first; the same first kit_fail text, and pcrec's kit_check treats
  any define error as fatal (memfn_sites.c:945), so no host output differs. ofs_fn_define_at's `||` short-circuits
  render on a decide failure; pl is fully written for j < nr before render reads it. HELD.
- Identity matrix SUBJECT vs BASE (rk cmpc): 15 patterns x 8 flag sets x 2 = 240 compiles (cap 600): flags "",
  -fcomments, -fcomments -e utf8, --engine=vm -fcomments, -fcomments -fmemfn-simd=x86-64,
  --memfn=no-fd-pres-pick, --memfn=no-pres-set-lead,no-fd-pres-g1, --memfn=no-run-verify-wide,no-precheck-assign-byte
  with SIMD: 120/120 SAME (rc 0). Reach: run comment in 81 outputs, `__body(` in 92, SIMD rung in 2, `subject[cand + `
  in 9, back bound in 3.
- Trace identity (trb vs trs, PCREC_CAND_TRACE=1 PCREC_MF_ROUTE_TRACE=1, stdout C + stderr): 6 patterns x 3 deny/
  engine flag sets = 18 cases, 36 compiles, 0 diffs (~413k stderr lines, MFTRACE present).
- Witness sizes: patterns 6..23 chars; no hand-built mf_site was needed (every population claim was settled by a
  refusal in code). Total compiles this lens: ~279 (+1 syntax check) of 600.

## End

CRITIC COMPLETE

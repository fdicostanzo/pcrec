# kitland report: merge of the kit's branch lane/memfn-fix1215 (K187 + S3061)

## Summary

Merged `origin/lane/memfn-fix1215` (ba5bb6d36, kit PR #6) into lane/kitland; merge commit 239072e93.
One conflicted file, `scripts/emit_sweep.py` (premise held: that file only). Resolved keeping both sides.
No `src/`, `memfn/src/` or emitted-byte conflict. The kit's delivery notes (k187b/k187fix/s3061fix reports) declare
no default emitted-byte move; the diff touches scripts, tests, memfn/tests and docs only.
Flag scan of the kit's diff (added lines) for the 21 removed spellings (`-fno-<flag>` and `PCREC_NO_*`): ZERO hits.
Stale spellings already in the kit's own files (NOT in this diff, not edited; for the manager to relay, text/comment only):
`memfn/src/options.def:77` (help text names `-fno-req-set-lead`, already requested in memfn/docs/requests.md R-56),
`memfn/src/runcmp.c:30` (comment, `-fno-run-overlap`), `memfn/include/memfn.h:537` (comment, `-fno-run-overlap`).
Also memfn/docs prose (journal, requests, arch_review, responses) names old spellings historically; no tests/scripts use any.

## Conflicts

`scripts/emit_sweep.py`, nested `compile_pair` in the arms stream. Main side: per-side `lever_argv(bin, args)` resolution
(FLAG-DEMOTE, map R4). Kit side: `compile_pair(p, engine, args, stream, arm)` returning None on a failed cell via
`cell_compile`/`CellFailed`. Resolution: the kit's signature and collect-and-drop shape, with `lever_argv` applied per side
before each `cell_compile` (mirror still reuses side a). The `ap.error` for `--harness=` without `--axis-arm` auto-merged
and is intact. `py_compile` clean.

## Validation

- `nice make -j8` under boxlock: rc 0. `make strict`: rc 0. `make test-codegen`: rc 0 (no `*** [test-` lines).
- `python3 -I scripts/m6read_check_sab_anchors.py`: clean ("all runner plants apply ...").
- `bash scripts/tests/emit_sweep.py.test`: NOT clean, 8 FAILs, all "plant ... floor +1: rc=0 (want 1 ...)" for the vm, plain,
  utf8 and -fmemfn-simd=x86-64 arms (producing and artifacts). The arm control check the kit fixed PASSES. Cause is NOT this
  merge: the composition stream now measures producing=40, artifacts=94 (composition_files=489) against pinned floors 39/90
  (PINS and COMPOSITION_EXTRA_PINS in scripts/emit_sweep.py), so a +1 plant no longer goes red. The identical numbers print
  from an unmerged MAIN tree (`emit_sweep.py --streams composition --extra=--engine=vm`). Stale population floors on main
  (corpus grew); a re-pin of the floors (all three arms) is needed and is main's call. The run hit my 550 s timeout after
  these (later plant sections not reached): re-run after the re-pin. Log: /var/tmp/pcrec-pcrec/kl_es.log.

## Cloud runs

At 239072e934053d9589980def75b2075fa34d321b, proven by ls-remote:
- `cloud/main/test/kitland` (kind test)
- `cloud/main/mechrows/kitland-rows.rows.S3061` (rows S3061; the delivery notes name no other rows)
Verdicts arrive as CLOUD-DONE; not waited.

## STATE AT HANDOFF

Rulings applied: none (rulings file empty). Branch lane/kitland at the merge commit plus this report; not merged to main.
OWED: none (queue). Follow-ups for main, not runs: the cloud verdicts above; the emit_sweep composition floor re-pin (pre-existing on main).

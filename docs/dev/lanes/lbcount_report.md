# lane lbcount: K168, K143, [VLB-PERR-PIN] (2026-12-23)

## Summary

- **K168 FIXED.** The class: the LB fold counted a lookbehind that libpcre2's length walk never reaches. The rule, in
  one sentence: a lookbehind written in a `(?(DEFINE)...)` body that is part of another lookbehind's own text counts
  only when a lookbehind's length reaches it through a call; every other lookbehind counts, and `\A`, `\b`, `\B` count
  anywhere. Measured on libpcre2 10.46 over 47,180 generated patterns: 4,117 wrong before, 0 after, 792 a stated
  divergence (below).
- **K143 CLOSED.** Fixed by f6b360cfe (the judging walk, on main with bcff1cb19), proved by building that commit and its
  parent 8ff7e28c9. 10,128 generated call cycles agree with libpcre2 on every verdict and every offset; the parent is
  wrong on 3,006.
- **[VLB-PERR-PIN] built**: `perr <offset>`. 88 of the 95 `vlb2_refuse.rxt` blocks promoted. The spelling is main's to
  accept.
- **No stamp mover in the corpus, no abi event.** 6,436 distinct `pattern` lines, byte and utf8, old against new
  compiler: 0 differ in output, exit status or stderr. The change moves the VALUE of `rx_VALID_LB` on some patterns
  outside the corpus; it changes no name, layout or scaffolding (D94, D207). Not bumped.

## What was built

1. **K168** (`src/parse/mod_lookaround.c`, `ctxnode.c`, `internal.h`). The judging walk has one count, `lj_count`.
   The pending driver walks the outermost lookbehinds first (counted); at postresolve it then judges the nested ones no
   walk reached (not counted). A nested one-character lookbehind (a context node) no longer raises LB when it is built;
   the walk counts it. The search of a `{0}` body skips its DEFINE bodies.
   - Every reader of the maximum: the emitted `rx_VALID_LB` (`emit_dfa.c`), read by `<prefix>_valid_upto` under
     `-futf-check`; and `lb_bytes` (`facts.c`), the req walk's BACK-row cap, a cost cap and not a soundness bound.
   - Caller-visible side effect: a DEFINE-held lookbehind's fault is now reported after every other deferred
     lookbehind's. `()(?<=\1a(?(DEFINE)(?<=b+)))(?<=\1c+)x` refuses @28 as libpcre2 does (it was @19).
   - Stated divergence: a call under `{0}` in a lookbehind is no call here (the owner's 2026-12-02 ruling), so LB is
     smaller than libpcre2's when only such a call reaches a DEFINE-held lookbehind. Before this change those 792
     family cells agreed, by over-counting.
2. **K143**: `tests/lookaround/lb_cycle_check.py` (opt-in) and the offset twin in tests/reject.
3. **`perr <offset>`** (rxt_format.md §1.5¶6). A non-negative integer after `perr`; the diagnostic must carry
   `(pattern offset N)`. Why this form: it is one optional value on the existing line, as `ms <P>` is, and every reader
   that counts `perr` lines already allowed text after the word. The schema gains the value shape `optional-int`. No
   sentence pin (D26). The offset is compared only when `RXTFLAGS` is empty: under `--engine=dfa` 35 of the promoted
   patterns are refused earlier, at a construct only the VM hosts. `--dump` shows `1@N`. The 7 latent cells
   (`branch-reset`) keep a bare `perr`. The refusal shape stays a `# tag shape=` comment.
4. **Sabotage rows**: S5264-S5267 (S5268 unused); S413, S1985, S1986, S1987, S3687 re-anchored, same plants.

## For main

- **U26 bears on K168.** libpcre2's skip, which this change copies, is the behaviour we reported as issue 1072 and
  upstream labelled a bug. If a release fixes it, MAXLOOKBEHIND will probably count these lookbehinds again and the
  exception should go. Noted on K168 and U26. The other choice was to keep the old count and state the divergence.
- `docs/dev/plan.md`: [VLB-PERR-PIN] stays `not-started` with a dated status (the plan lint allows no started row in
  the Backlog); it closes when the spelling is accepted.
- There is no `make test-utf8` target. The utf8 `.rxt` corpus was run through `tests/harness/run.sh`, and
  `test-utfcheck`, the suite that reads LB, was run.
- `scripts/summary_lint.py --drift` names four summaries; none cites an anchor this lane moved.

## Checks run

Local, all on the delivered code; logs in `/var/tmp/pcrec-pcrec/scratch/lbcount/`.

| check | result |
|---|---|
| `make strict` | clean |
| test-lookaround, test-registry, test-codegen, test-utfcheck, test-reject | green |
| test-rxtsource | red once (ARM_PIN; verify_rxt.py's refusal class), both fixed, green on the re-run (`rx2.log`) |
| `tests/harness/run.sh tests/utf8` | 5,002 cases pass, 0 fail |
| test-doc-lint, test-plan-lint, test-spec-history, test-claudemd-size, test-cloud-population | green |
| `run_axes.sh` with `--engine=dfa` over the two vlb2 files | 0 mismatches, 0 undocumented refusals; its population floors fail on a two-file subset, as expected |
| `lb_count_check.py` | total=47180 agree=46388 zerocall=792 bad=0 (old compiler: bad=4117) |
| `lb_cycle_check.py` | total=10128 accept=3542 refuse=6586 bad=0 |
| hand plants | S5264: vlb_accept 6 bad, utfcheck 37 fail; S5265: 2 bad; S5266: 1 bad; S5267: the wrong offset passes |

test-lookaround, test-registry and test-codegen ran before the last harness edit (the `perr` arms moved in run.sh, one
`elif` in verify_rxt.py); no compiler source changed after them.

## STATE AT HANDOFF

STATE: done; pending review and merge. No rulings file. Bugs found outside the brief: none.
OWED: the cloud runs `cloud/main/{test,recidentity,asan,ubsan,mechrows}/lbcount*`, dispatched at the lane's last
commit. mechrows covers S5264-S5267, the five re-anchored rows, S196 and S199. `make test` was not run on the box.

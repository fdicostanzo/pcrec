# Lane flagtri3 -- [FLAG-DEMOTE] cloud reds at 50697821d

Branch lane/flagtri3 (sonnet), fix commit 7a9d7e8a4. Scratch: `$PCREC_TMPDIR/scratch/flagtri3/`.

## Summary

- The asan reds (49721366950 shards 2, 3, 4) are ONE class, not three. Premise test passed: building `-DPCREC_NO_ENDVAR` with the asan flags (`-O1 -g -fsanitize=address,leak -DPCREC_ARENA_POISON -DPCREC_SANITIZED`, `-Wall -Wextra`) printed `compile.c:2232: variable 'w' might be clobbered by 'longjmp'`.
- The same warning printed for all four reference configs (GSTART, TRIE, ENDVAR, WORDCTX). WORDCTX was not red only because its shard passed first; it carried the same warning.
- Cause: `pcrec_deny_write_apply` (src/core/internal.h) took a `PcrecDenyWrite` BY VALUE. Inlined into the ladder's call in `compile_driver`, its parameter `w` is an automatic in the FAIL setjmp's frame. flagbuild2's earlier fix removed only the named local `dw`; the inlined parameter stayed.
- Fix: the function takes `const PcrecDenyWrite *`; both call sites changed (the tune dial, the ladder). All four configs now build warning-free with the asan flags. A combined asan+ubsan flag build of NO_TRIE is also clean. `make strict` passes. The default build is unchanged: only an inline function's parameter passing moved.
- Main's `-DPCREC_NO_ENDVAR` asan-flag build gives 0 warnings, so this is ours (C1 introduced `PcrecDenyWrite`), not pre-existing.
- mechrows 49724267118 shard 5/10 is INFRASTRUCTURE, not code: the `shard-setup` step died on `apt-get update` (`E: Failed to fetch https://packages.microsoft.com/ubuntu/26.04/prod/dists/resolute/InRelease 403 Forbidden`, exit 100, 34 s). No test ran. Re-dispatched with the same rows at the fix tip.

## Red table

| run / shard | check | class: cause | fix | proof |
|---|---|---|---|---|
| asan 49721366950 sh 2, 3, 4 | "reference build produced warnings" (run_gstart/trie/endvar_identity.sh) | by-value struct parameter inlined into a setjmp frame, -Wclobbered `w` | 7a9d7e8a4 (pointer parameter) | local rebuild of GSTART/TRIE/ENDVAR/WORDCTX with asan flags: 0 warnings; main also 0 |
| mechrows 49724267118 sh 5/10 | shard-setup | infrastructure: packages.microsoft.com 403 in apt-get update | none (re-dispatch) | log lines 731, 754-756 of job 153176213920 |

## Class and siblings

- Defect class: a by-value aggregate parameter of an always-inlined helper, in the frame of a function that holds a `setjmp` recovery point. House rule broken: the `-Wclobbered` discipline of src/core/NOTES.md (`attempt`/`dfa_disabled` stay `volatile`; `make strict` promotes it) and the comment at the call site claiming the reference builds were warning-clean. Neither `make strict` (-O2) nor the plain reference builds catch it: only the asan -O1 frame layout does.
- Why the demotion created it: C1 introduced the `PcrecDenyWrite` record and `pcrec_deny_write_apply` (map 1.3), called inside `compile_driver`'s retry loop. Before the demotion the ladder wrote plain `defo.flags |= ...`.
- Sibling count: `grep -rn "pcrec_deny_write_apply\|PcrecDenyWrite" src cli lib tests` shows 2 call sites of the apply (compile.c tune dial, ladder) and nothing else passing the record by value to a helper. The other `-DPCREC_NO_*` configs (grep of `-DPCREC_NO_` over tests, scripts, Makefile: ENDVAR, GSTART, TRIE, WORDCTX) were all built.
- Pins moved with it: the S4567 sabotage anchor text (`tests/mech/sabotages/S4567_ladder_apply_skips_xdeny.sh`: SAB_BEFORE/AFTER now carry `&(const PcrecDenyWrite)`); `python3 scripts/m6read_check_sab_anchors.py` passes; `tests/core/flag_access_check.py` passes (57 keys, 0 raw reads; its XMUST_PASS sample line is a detector self-test string, not source).

## Cloud runs

States read at handoff:
- axes 49721204433: still running, 20 shards, none finished. Unread at handoff.
- mech full 49721449957: still running, 90 shards; none of the finished shards red at read time. Unread at handoff (S3884 not read from it).
- mechrows 49724189251 (rows1): 9 of 11 jobs green, shards 1 and 7 running. Unread at handoff.
- mechrows 49724267118 (rows2): shard 5 the infra red above; shards 4, 7, 8, 9, 10 green; 1, 2, 3, 6 running. Unread at handoff.

Dispatched at 7a9d7e8a4 (`git ls-remote origin 'refs/heads/cloud/main/*/flagtri3*'`):
```
7a9d7e8a43b9165aa544c8690eb508ebedff1139	refs/heads/cloud/main/asan/flagtri3
7a9d7e8a43b9165aa544c8690eb508ebedff1139	refs/heads/cloud/main/axes/flagtri3
7a9d7e8a43b9165aa544c8690eb508ebedff1139	refs/heads/cloud/main/mechrows/flagtri3-rows.rows.S267_S295_S342_..._S221   (the rows2 list, same 24 rows)
7a9d7e8a43b9165aa544c8690eb508ebedff1139	refs/heads/cloud/main/test/flagtri3
```

S3884-reseed-reads-resolves: NOT run to a result. The local single-row run (`bash tests/mech/run_sabotage_matrix.sh S3884`, under `scripts/boxlock run --label flagtri3`) was started in the background and was WAITING on the box lock (held by queue:150-main-flagtri-sweeps) when this was written. Log: `/var/tmp/pcrec-pcrec/scratch/flagtri3/s3884_mine.log`; completion line is the `== mech run COMPLETE` trailer. OWED: that verdict, and the same row on main (not built; the scratch main worktree was removed). Until read, whether it is ours or pre-existing is unknown.

## STATE AT HANDOFF

Last ruling applied: none (rulings file empty).
OWED: none
Not owed on the box queue, but unread at handoff: the S3884 local verdict (+ main comparison) and the cloud runs listed above.
Commit 7a9d7e8a4 plus this report on lane/flagtri3. Owed: the S3884 local verdict (log above), its main comparison, and the cloud verdicts for the four runs above and the four dispatched here. Nothing queued on the box queue.

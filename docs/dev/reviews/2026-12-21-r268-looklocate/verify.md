# Verification (coordinator, inline): looklocate r268

Every CONFIRMED finding below was a quote claim or a one-call probe, so no verifier agent ran. Tools: kit/pc.sh, instructions:u.

| finding | verdict | what was run or read |
|---|---|---|
| AGGREGATION-1 / FIRSTUNIT-2 / RULING-3 | HOLDS, and worse | pc.sh base/wide on 4 witnesses: the wide run drops `[0-9]xqz`, `z`, `quux`, `fo`. Own driver (1 MiB x 20): `(?<=the )e[0-9]{1,3}xqz` 13.6 M -> 82.0 M; `(?<=te)(?:z.\|.z)` 13.6 M -> 44,478 M |
| COORD-1 | HOLDS | growth runs, section "COORD-1" of review.md; also on a build of main 5bd058388 |
| AGGREGATION-2 vs FIRSTUNIT-8 (contradict) | PARTLY / HOLDS | `(?<=zq)(?<!bzq)X(?:bzqX)*c`: NEXT `byte-class` in base (K 0) and wide (K -2): a stale machine is refused at either sign, so the choice needs `primed` only. AGG-2's other half (S4 is a shared question; `decline_rows[]` unnamed) stands |
| FIRSTUNIT-1 | HOLDS | `((?<=qz)e)\1`: auto = REQ_RUN none / memchr 101; `--engine=vm` = 717a65 / 122 |
| FIRSTUNIT-3 | HOLDS | `(?<=foo)\w*[ab](?=bar)`: base `[ab]bar`, no handoff; wide `foo`, handoff -3 |
| FIRSTUNIT-4 | HOLDS (order read) | compile.c:3538-3552 `pcrec_dfa_scan_state_written` precedes the other machines; gdb traces not re-run |
| FIRSTUNIT-5 | HOLDS | kit/anchor_map.txt lists S3455 S3713 S3715 S3409 S3673 S3674 S3717 S1907 S3382 S1707 S1712 S3412; none in the note |
| FIRSTUNIT-7 / SITEMAP-3 | HOLDS | `-fno-req-handoff` turns `(?<=ab)(?=c)` to 6162 and `(?<=f)a*x(?=yzw)` to none; req.c `rb_top_rg` reads `handoff` |
| RULING-1 | HOLDS | D160 and add. 1 read. Emoji: 128 with and without the 30% table. `😀{2,4}` loop byte moves 159 -> 128, pre-check stays 128 |
| RULING-2 | HOLDS as a conflict of text | D191 item 3 read: "ONE run value ... never a second wider fact" |
| RULING-4, -5 | HOLDS | D191 items 5-7 read |
| RULING-7 | HOLDS (numbers) | their driver re-run: 3.743/0.052/0.937/0.047 G at T; 0.088/0.052/2.064/2.060 G under `--memfn=no-pres-ctx` |
| RULING-8, -9, -10; AGGREGATION-4 | HOLDS | plan.md rows read |
| REGISTER-1, -2 | HOLDS | rows 14, 19, 23, 30 read. Row 19's rule is ride-along "on its file's next edit" |
| REGISTER-3 | HOLDS | `--emit-facts` prints `120=not:gap` |
| SITEMAP-1 | HOLDS for `ba` (97 -> 98), S461, S294 (REACH texts read: REQ_BYTE 120 / 64 stay) | the 91-row reach sweep was not re-run |
| SITEMAP-2 | HOLDS for tuning.md §2.27¶3 and match_api.md's stamp example; §2.54¶2 not re-read past its first clause | sed |
| SITEMAP-5 | HOLDS | census on T's tests/: 875/741/220; on 5bd058388's tests/: 854/720/212, the note's numbers |
| SITEMAP-6 | HOLDS | emit_dfa.c:9731 |
| SITEMAP-7 | HOLDS | 5 lines |
| signcheck, probe | reproduce | every cell but "main (before unit 4)" |

VERIFY COMPLETE

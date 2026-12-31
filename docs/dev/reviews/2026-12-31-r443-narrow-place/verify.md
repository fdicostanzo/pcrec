# Verification (coordinator, inline)

- CONTRACT-1 HOLDS. `([a-z]{8})`: base `cover` with a shift table `rx_mf2_sh` (8 for a byte outside the class); subject and main's side `unanchored`. Instructions (find-all through rx_search, gcc -O2, text generator included in every number, so only differences count), 400,000 bytes: capitals base 7,369,224, subject 9,719,247, main's side 9,719,282; words 12,017,318 / 15,796,344 / 17,926,944; digits 8,569,225 / 10,919,249 / 10,919,284. Linear at 100,000, 200,000, 400,000. `\b(\d{4})\b`, the kind the row is for, goes the other way: 10,919,225 / 9,719,253 / 9,719,302. Instructions, not time.
- CONTRACT-2 HOLDS. `([abc]{33})[xyz]`, `([abc]+)[xyz]`: landmark-walk; `([abc][cde])$`: rev-end; `([a-y])[a-y][a-y][Z#Q]`: unanchored, and landmark-walk under `--window-search-width=2`.
- CONTRACT-3 HOLDS. `(ab)$`, `x(a)b$`: `unasked`; `(a*)ab$`: `no-eol-view`, and `unasked` under `-fno-landmark-walk`.
- CONTRACT-4 HOLDS by reading (`cc_narrow` is reached only after the rows before it). `pcrec_lmwalk_conj_row` has no caller in src.
- CONTRACT-5 HOLDS. `[a-y][a-y][a-y][Z#Q]` with `--memfn=no-window-search`: landmark-walk.
- MERGE-1 HOLDS, on the critic's lowered-limit link only: `((?=abc)z)` 22465 against 22388 bytes in the refusal; the same 77-byte difference for `((?=ab|cd)z)` and `((?!)z)`. Both builds refuse.
- CHECKS-1 HOLDS: the `--window-search-width=2` row is not among S6020's reds.
- CHECKS-2 HOLDS: `u (\x{4e00})` and `u ([\x{800}-\x{fff}])x`: model None, base scan cover.
- CHECKS-3, CHECKS-4 HOLD by reading split_check.py `text_of`, `form_of`; no plant run.
- CHECKS-5 HOLDS by reading; S6024's reds are the floor and the count of other scans, as the critic says.
- CHECKS-6 REFUTED: plant first3 (`d < cv->end.k && d < 3`), run_split.sh: rc=1, 6 FAIL lines, first `(\d{4})-(\d{2})-(\d{2})`.

VERIFY COMPLETE

# verify: round earlyref (done inline by the coordinator, 2026-12-21 19:54 to 19:58)
Kit calls: `python3 -I kit/kit.py VERIFY ...` in the round dir. low* trees: code limit 30000, total 60000, size-term threshold 10000, compiled in.
- RETRY-3 HOLDS. `emit T '((((a|b){41}){41}){41}){41}' --engine=vm --tune=2`: lowbase rc 0 (handoff dropped), lowsubj rc 1 "at least 90023 bytes (limit 30000)".
  Shipped limits, `@RETRY/f.txt --engine=vm --max-emit-code-bytes=520915`: base rc 0 (520893 code bytes), subject rc 1 "at least 1563317", merged onto main rc 1.
  Mechanism HOLDS: tree lowfix = lowsubj + `if (s->cx->size_floor_refused) return !s->cx->req_handoff_dropped;` in fit_handoff_applies: rc 0, artifact equal to lowbase's but for the include line.
  Not shown: a witness at the unraised limits.
- RETRY-1 HOLDS. `(((((a|b){17}){17}){17}){17}){17}` --engine=vm -e utf8 --analysis default: the note once on base, twice on subject; both rc 0.
- RETRY-2 / GROWTH-1a HOLDS. Six levels of {41}: refused by both, 2974.1 MB base, 2974.9 MB subject; `--unroll=1` accepts at the kit's floor. ring20_4 (242 bytes): refused at 596.5 MB.
- GROWTH-2 HOLDS on one row: altw n=20,000 W=400 15.2 s, merge denied 4.0 s. The 100 s row was not re-run.
- GROWTH-3 HOLDS: stair600 (359,998 bytes) refused at 2506 MB, 33.6 s; factoring denied 124.6 MB, 1.0 s.
- CHECKS-1 PARTLY: `^(a(?1)?b)(?R)?$` identical under S4785, `^(a(?1)?b)(c(?2)?d)(?1)(?2)\1\2$` 54 diff lines. The subject agrees with libpcre2 on it (34,036 cells, 12 hits); the plant answers group 2 wrongly on `abcdabcdabcd`. The row itself was not run through its suites.
- CHECKS-7 (S148) HOLDS: `^(a\K(?1)?b)$` on `aaabbb`: libpcre2 [3,6), plant [1,6), subject right.
- RETRY-4 NOT CONFIRMED: a trace build with the stop at 1x, 17 runs over the critic's word list (bare, + `Z`, + `needle`, several limits): no illegal sequence.
- SAVES' and NODE's gap (delivering calls): driven here. compose_delivers and deliver_forms (--engine=vm), deliver_zerocall (default): base, subject and asan artifacts equal, no sanitizer report; compose_delivers writes GROUP4 from GROUP2, so the delivery loop is reached.
- Read only, not re-run: SAVES-1, SAVES-2, NODE-1, NODE-2, CHECKS-2, CHECKS-3, CHECKS-5, CHECKS-6, CHECKS-8, GROWTH-4 (its two counterexamples are the two rows above).
VERIFY COMPLETE

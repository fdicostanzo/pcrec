# CRITIC behaviour: pinproof (r189)

## Findings

## PROBED-AND-HELD

Compiles used: 396 of 1,600. Matrix: 40 patterns x 4 flag sets x 2 trees (BASE, SUBJECT) = 320, plus 10 capture patterns x 2 flag sets x 2 trees = 40, plus 6 primed shapes x 2 trees (plant:S4413, subject) x 3 runs (start-form probe, then sweeps run twice) = 36.

- **Claim (a), byte identity: HELD (CONFIRMED by construction and by observation).**
  - By construction: the only emitted-text change is the failure message, which no artifact contains. `dfa_start_from_context` is now `dfa_needs_seed || (s0 != s1u[PLAIN] || seed_rows > 1)`, the same expression as BASE. The assert's old term `fd->s1u[UPC_PLAIN] != fs`, with `fs = job->dfa.s0`, is exactly the new first term `d->s0 != d->s1u[UPC_PLAIN]`. The old `s1g[u] != s1u[u]` loop is `dfa_needs_gseed` word for word (emit_dfa.c ~4502). The only new term is `pcrec_dfa_seed_rows(d) > 1`, i.e. `primed && nprime > 1` (dfa.c:4015), which implies DFACT_PRIMED.
  - Same machine: the decline reads `s->d` for CDR_SEL (emit_dfa.c ~11958). The one RECOVER selection, `dfa_search_start_at`, builds `.d = &cx->job->dfa` (~10781). The assert reads `&job->dfa` in `emit_unanchored` (~15030), from the same `cx->job`. No site in src/gen reassigns `cx->job` or `job->dfa` (grep). The assert has one call site. The other CRA_SEARCH_FROM readers (the landmark relocate ~16095 and the K82 handoff ~14781) fail on `pinned` outright and never reach it. So whenever the new term holds, the `pinned` decline has already removed the row on the same Dfa, and the widened assert cannot fire on a machine `pinned` takes. A primed machine with nprime <= 1 is declined while the assert stays silent, which is the safe direction.
  - VM-hybrid inlined prefilter: not reached empirically. All 10 capture patterns (default path and `--harness=product`) routed to "vm" with prefilter "none". A pinned start needs a nullable language, and the nullable hybrid declines its prefilter (ESEL_DECLINED_NULLABLE*). This path is therefore covered by the single-`cx->job` argument above, not by a witness.
  - Observed: flag sets default `-p rx --features all`, `--engine=dfa`, `--harness=product --engine=dfa`, and the same with `-e utf8`. Result: 134 artifacts byte-identical under the same basename, 0 differing. 26 cases had compile rc 1 on BOTH trees (user-level errors such as "requires captures", "requires the VM engine", `\G?`, `^?`). All 180 stderr files were identical BASE vs SUBJECT. No case was rc 0 on BASE and rc 1 on SUBJECT, and no "internal error" appeared anywhere. `pinned` was taken 19 times per flag set (76 pinned artifacts), including `(?<=a)c*|` under the product lever, a lookbehind-bearing machine with a 1-byte seed. Capture runs: 20 more artifacts, all identical.
- **Claim (b), the decline is load-bearing: HELD (CONFIRMED).** All six primed shapes take `pinned` on plant:S4413. Exhaustive sweeps (every subject up to length 7 x every startpos) against libpcre2:
  - `(?<!ab)c*` over abc: wrong 1641 of 24604
  - `(?<!\d\d)z*` over 1z: wrong 201 of 1793
  - `(?<!abc)c*|d` over abcd: wrong 939 of 167481
  - `(?:x(?<!yx))*`, `(?:(?<!xa)b)*`, `(?<=ab)c*|`: 0 wrong (primed but harmless; the decline is conservative there)

  On SUBJECT all six take "reverse-pass", with 0 wrong across 244,263 cells. Minimum witness length 3: `aba` from 2 gives 2,3 (libpcre2 3,3), and `11z` from 2 gives 2,3 (libpcre2 3,3).


## End
No findings: both claims hold. CRITIC COMPLETE

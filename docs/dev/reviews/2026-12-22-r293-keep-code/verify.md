# Verification by the coordinator, r293 (inline: every finding was a one-call repro or a quoted line)

- C1 (COST-1): `perf stat -e instructions:u`, pinned, one compile each, millions, for `<[^>]+>`, `foo\d*,`, `(\d+)-(\d+)`, `user=[a-z]+;host=[a-z]+`, byte mode:
  BASE 46.1 66.8 101.4 88.3; SUBJECT 61.9 85.1 118.8 100.0; with one ask shared (plants/FIX-oneask) 50.0 74.8 69.1 69.9. HOLDS.
  The shared-ask prototype moves 0 of 6,265 corpus patterns in byte and 0 in utf8 against SUBJECT.
- C2 (RULE-1): `(?m)^a`, 64 KiB of `b\n` then `\na`: BASE 1,902,022, SUBJECT 1,908,232, handed over 6,392.
  `(?<=key=)[a-z]{0,3},` on `key=on, `, find-all: 3,252,835 / 3,474,424 / 3,146,305. HOLDS.
- C3 (RULE-2, RULE-3): `foo\d*,` stamps emitted / HANDOFF none; `(?m)^a` stamps none in byte, 0 in utf8. match_api.md 6.3.7 p11 read. HOLDS.
- C4 (RULE-4): `(?:alpha|alps|alp)x -e utf8 --memfn=no-pres-set-lead` still tests byte 120; both --list-axes texts read. HOLDS.
- C5 (RULE-5): finder.c "THE ROUTED PRES DECISION" read; its P2 sentence is false and PL is missing. HOLDS.
- C6 (ANSWER-1): `z\d*e` stamps dominated, REQ_BYTE 122. The critic's --emit-facts line (req_set 101,122) was not re-run. HOLDS.
- C7 (COST-2): `(?m)^a`, 4 KiB of `b` then `\na`: 651 to 1,101, x1.69 (the critic's own text read x1.83). HOLDS.
- C8 (CHECK-1): plant S4863: `foo\d*,` stamps none, `(?<=ab|b)a` stamps 0. HOLDS.
- C9 (CHECK-2): SUBJECT against plant CHECK-scanheld over the corpus: 0 of 6,265 move in byte, 0 in utf8. The branch has no corpus witness.
- C10 (CHECK-3): rows.tsv line for P3 reads link=v0p0m1o0. HOLDS.
- Not verified: CHECK-4, CHECK-5 (SUSPECTED by the critic).
VERIFY COMPLETE

R-1 (main via the manager, 2027-01-01): for the bit test R-69 took out, the report says:
(a) what was given for taking it out, a measurement (cited: commit, file, figure) or a simplification;
(b) how many of the 365 walk sites held it in O;
(c) how many rows of each population (fresh69.tsv, fresh69z.tsv) held it.
The x86 listing command goes to main when it is ready; main runs it after all four timings end.
R-2 (main, 2027-01-01): 113's repeat also ended VERDICT c=VOID (verdict.txt sha256 c523e210): null p95 3.9 %, with 63 of 1,084 undecided.
- Printed: natural 0.891; over 1.10: natural 9.2 %, short 5.0 %, made 9.9 %; marks 1 yes, 3 NO.
- The large cells repeat to a few cycles: z0071 2.00, z0101 1.66, z0098 1.62, z0065 and z0074 1.50.
RULED: no third run. The null is this population's own (rows whose O jumps between 8,219 and 12,311 by placement), not the day's. Neither run is a verdict, so R-69 does NOT land as it stands. 111 still runs for w>d.
TWO MORE QUESTIONS for this lane:
(1) Apart from the bit-test class, the 60 rows with `wt one` are 1.035 together, and the 60 with a real window test 0.804. So a loss may come with EVERY row whose window test is (1). Explain that from the loops too.
(2) NAME the undecided rows, and say what in O's text makes its cost depend on the PLACEMENT (alignment, code layout, a loop crossing a fetch or cache-line boundary, branch aliasing...). A next rule needs a null that can hold, set before any new time. The row names come from main's two void verdict.txt files, once committed to this branch under r69zwhy_evidence/linux/.
R-3 (main, 2027-01-01): 111 (the first population, w>d) ended VERDICT c=FAILS, and the run is VALID (null p95 2.7 %; verdict.txt sha256 e72bfc76).
- N/O: prose 0.896, log 0.874, source 0.898, records 0.896, none 0.853, late 0.856, dense 0.941, near 0.921, freq 0.967; natural 0.891.
- Over 1.10: natural 5.2 % (2 % allowed), made 4.6 %. Marks: yes, yes, NO.
- The losses:
  - g0004 `\b([\xbc-\xff]{3})\b` 1.82 to 2.00 on seven texts (4,097 to 8,193 cycles for 4 KB on records);
  - g0024 `\b([\x00-!]{3})\b` 1.99 on none and late, 1.90 on near;
  - g0060 `([\x11-\x1a\x18;])\s(\w)` 1.35 to 1.84 on seven;
  - g0093 `([8Vo\xe9]{5})(?=\W)` 1.33 to 1.44;
  - g0083, g0038, g0088, g0059 1.21 to 1.29.
  - The former bit-test class is 0.933 together.
NOTE: g0004 and g0024 are ONE range reaching the END of the byte values, so they are no bit test: O pays 1 cycle a byte and N 2. That makes at least a SECOND cause.
ADD g0004, g0024 and g0060 to this lane's rows (their texts are in fresh69.tsv, docs/dev/lanes/r69list_evidence/ at 965d4d82f or lane/memfn-r69list).
R-69 comes back to main and does NOT land. Main rules the next step after reading this lane's causes; no new build before that. lane/memfn-r69 stays as it is.

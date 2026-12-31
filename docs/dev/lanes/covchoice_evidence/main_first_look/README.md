# Main's first look, 2026-12-31 05:34 (3 rounds, core 6, quiet box, gcc 15.2 -O2, main's build; cycles a byte, find-all)
off = the group on the VM (today's default); on = the group at a fixed place on the DFA (`--harness=vm-free-search`); n = the same
pattern without its group (today's default). on and n read `RX_DFA_SCAN "cover"`, off reads "unanchored".

| program | prose | log | source | records | spaces | letters |
|---|---|---|---|---|---|---|
| `\b(\w\w)\b` off | 12.01 | 5.96 | 11.15 | 6.37 | 1.44 | 1.91 |
| `\b(\w\w)\b` on | 13.59 | 8.66 | 13.58 | 9.30 | 5.05 | 10.05 |
| `\b\w\w\b` | 13.85 | 8.72 | 14.02 | 9.65 | 5.20 | 10.29 |
| `\b(\d{4})\b` off | 2.49 | 5.06 | 2.24 | 3.52 | 1.56 | 1.52 |
| `\b(\d{4})\b` on | 4.79 | 4.23 | 3.88 | 4.63 | 4.23 | 4.44 |
| `\b\d{4}\b` | 4.08 | 4.89 | 3.52 | 6.83 | 3.74 | 4.56 |
| `\b(\d{6})\b` off | 1.67 | 3.01 | 1.39 | 2.09 | 1.12 | 1.03 |
| `\b\d{6}\b` | 2.57 | 3.14 | 2.17 | 2.94 | 2.18 | 2.26 |
| `\b([a-z]{3})\b` off | 12.25 | 3.58 | 11.65 | 1.76 | 1.16 | 4.46 |
| `\b[a-z]{3}\b` | 10.60 | 5.36 | 10.32 | 3.57 | 3.35 | 9.46 |

A run of 7 rounds two minutes earlier read `\b(\d{4})\b` lower (off 1.56 / 3.23 / 1.25 / 2.49, on 3.36 / 3.88 / 3.14 / 3.77): the
two runs differ by up to 1.8 times on one program. Not explained; a hint, not a result.

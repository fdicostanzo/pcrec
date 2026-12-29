# letterrate evidence: the common-letter count ([RUN-LETTER-RATE])

Scripts and raw figures behind docs/dev/lanes/letterrate_report.md. Paths inside them name the lane's scratch.

- `pass.patch` the measurement plant (the refusing row passes under `LR_PASS=1`; a trace line says what is hunted today)
- `census.py`, `an.py` count over corpus and bench patterns, and its summary
- `ans.c`, `ans.py` answers of today's and the copy's matcher against libpcre2
- `tm.py`, `tm.c`, `tan.py`, `runs.sh` the timing (16 layouts) and its table
- `tm_sel.json`, `times.tsv`, `times_table.md`, `times_sum.txt` the timed patterns and figures
- `control_text.tsv`, `control_loop.tsv` the one-change checks of the losses

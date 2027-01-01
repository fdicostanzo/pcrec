# R-69: main's Linux data (2027-01-01, gcc 15.2, Zen 4), records only

- `113_void1`, `113_void2`, `111_fails`: verdict.txt and times.out (gzip) of the three runs.
- `pieces.tsv`, `pieces_learnt.txt`: the build job's listing (job 106), misses a call at 32,768 and 65,536 pieces.
- `x86/`: lane/memfn-r69b's `linux_cmd.sh` at 639265224 on today's N.
- `position_test.py DIR`, `position_test2.py`: main's test. Padding right before the searching function in the .s, four offsets, then `none` alone, or prose then `none` in one process.
  Finding: today's N sat at ONE offset in all four placements of the job (its loop across a 64-byte line); at equal offsets most of the losses are gone.
- `position_test3.py`: the same objects (made by position_test.py), the last text `none` alone, after itself, after `late`, after `prose`, with a fixed mmap threshold and without address randomising, 5 processes each.
  Finding: z0071 and g0060 cost N +0.5 cycle a byte once the process has seen a match, at all four offsets; O keeps its speed in most processes.

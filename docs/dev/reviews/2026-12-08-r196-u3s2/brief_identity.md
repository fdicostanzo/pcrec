# CRITIC identity (opus): u3s2 — read COMMON.md first

Your file: /var/tmp/pcrec-pcrec/scratch/crit-u3s2/identity.md (pre-created; APPEND only). Scratch: .../crit-u3s2/identity/.
Deliver: .../crit-u3s2/identity.deliver (lanecheck NAME = identity). You do NOT use the plants (another lens owns them).

THE ONE QUESTION: does the step's identity binding hold and does the deny compose correctly with every other flag:
"lever + deny == today's default" and "lever + `-fprefilter` == today's `-fprefilter`" (checkers.md Step 2's Binding line)?

(a) PRECEDENCE MATRIX, by single-pattern compiles. Movers (each reaches row 2 under the lever, or is a named edge):
`(?<=ab)c`, `(?=ab)\w+`, `(?<!ab)c`, `a(?!bc)`, `(?<=a|bc)d`, `(?<=a{1,3})b`, `^(?<=ab)c` (attempt-look),
`(?<=ab)\bc` (the Unicode-\b island under `-e utf8 --ucp`), `(?<=é)x` (one non-ASCII char under `-e utf8`), and the
row-1 shape `(?<=a)b` (row 1 under default; row 2 under `-fno-ctx-node`). Flag columns: none, `-fno-ctx-node`,
`--engine=dfa`, `--engine=vm`, `-e utf8`, `-e utf8 --ucp`, `-fprefilter`, `-fno-prefilter`, `-fcomments`.
For each (pattern, column): SUBJECT `pcrec-harness --harness=product -fno-long-lookaround-dfa <col>` must be
byte-identical (artifact .c AND .h, rc, stderr) to BASE `build/pcrec <col>`; and SUBJECT
`pcrec-harness --harness=product -fprefilter` must equal BASE `build/pcrec -fprefilter` (also with `-e utf8`, `--ucp`,
`-fno-ctx-node` added on both sides). Matrix ~10 patterns x 9 columns x 2 sides = 180, plus the -fprefilter set ~10 x 4 x 2
= 80; cap 600 total. Also: (i) the public `build/pcrec -fno-long-lookaround-dfa` vs BASE `build/pcrec` on 10 patterns
(no lever: must be byte-identical, `rx_info.flags` masked); (ii) under the lever, deny vs no deny on a lookaround-FREE
pattern (`abc`, `a+b`): the `rx_info.flags` / `.flags =` line must not move (the bit is masked); (iii) answers: for 3 movers,
`kit/run.sh search` under lever, lever+deny and `oracle` on 3 subjects each, nonzero START included.
For every difference: is it a real identity break, or declared? Quote the diff.

(b) THE SWEEP EVIDENCE'S FIDELITY (read only; the coordinator re-runs it): read `u3s2_evidence/sweeps.sh` and the four
`sweep_*.tail.txt`. Against Step 2's "THE INVOCATIONS" text: which arm is the real binding of the YIELD (arm B runs
lever + deny + `-fprefilter`, where the row is already transparent by the deny, so B cannot see the yield; B2 runs
lever-only + `-fprefilter`)? Do B/B2 cover every stream the design names for the `-fprefilter` half (streams 1-2 AND stream
7's `-fprefilter` arm, `emit-ir-auto`)? B and B2 end `emit_sweep: DONE rc=1`: explain each line that makes them red
(`REACH FLOOR VIOLATION`; the arms family's `<base>` MOVERS 495/496 in B2) and say whether any is a real mover of the
binding or an artifact of how the sweep was invoked (read `scripts/emit_sweep.py` for what the arms family compares and
whether `--extra` applies to it). Is a sweep that ends rc=1 acceptable evidence as committed, and what invocation would
end rc=0 on the same claim?

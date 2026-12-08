# CRITIC contract (opus): u3s2 — read COMMON.md first

Your file: /var/tmp/pcrec-pcrec/scratch/crit-u3s2/contract.md (pre-created; APPEND only). Scratch: .../crit-u3s2/contract/.
Deliver: .../crit-u3s2/contract.deliver (lanecheck NAME = contract). You do NOT use the plants. You are the ONE lens that
verifies the owner's quote (D206) word for word against the record at 5420f4494.

THE ONE QUESTION: do the spec hunks (tuning.md §2.57 new, §2.32 row 2 and ¶2, §2.5¶11, the flags-to-fields table;
registry.md §6's `cli_flag` row and §7¶5; the lib/pcrec.h comment; the axes.def row) say EXACTLY what a caller sees, and
does every output surface that prints flags or axes agree with them (D80; D174 "names describe behaviour")?

(a) THE NAME "long". §2.57¶1 defines "long" as "row 2's own applies cell read against row 1's: a lookaround whose body
can match more than one character, or one non-ASCII character under `-e utf8`". Probe the boundary with the lever on
(`BIN=harness`, flag `--harness=product`), each with and without `-fno-long-lookaround-dfa`, and with and without
`-fno-ctx-node`, reading `RX_ENGINE`: one-character bodies (`(?<=a)b`, `(?<=[ab])c`, `(?<!a)b`, `(?=a)`) under `-fno-ctx-node`
(row 1 denied: do they reach row 2, and does the "long" deny then deny a ONE-character lookaround?); `(?<=é)x` and
`(?<=[é])x` under `-e utf8`; `(?i)(?<=a)b`; a nullable body `(?=a?)b`, `(?=)a`; a bounded repeat `(?<=a{2})b`; a body row 2
refuses (`(?=a+)b`, `(?<=(a))b`): which row and which deny owns each. Is the spec's definition the population the code
denies? Is each sentence of §2.57 and §2.32¶2 true as written (e.g. "`--engine=dfa` with the denial refuses", "Row 1 is not
affected", "the program this compiler emitted before the checker product")? Matrix ~12 bodies x 4 flag sets = 48 compiles.

(b) EVERY OUTPUT SURFACE that prints flags or axes: `--list-axes` (row 2's cells; its `applies` text still begins "the
lever is on": what does a public caller read there?), `rx_info.flags` in the artifact, the `<PREFIX>_*` stamps,
`-fcomments`, `--emit-facts`, `--emit-ir`, `--help`/usage text and `docs/spec/cli.md` §1 (is `-fno-long-lookaround-dfa`
listed wherever its siblings `-fno-ctx-node`/`-fno-landmark-walk` are?), `docs/spec/match_api.md` (any flag list),
lib/CLAUDE.md, the root/docs indexes that enumerate bits. Grep the tree for every place `-fno-landmark-walk` (bit 57, the
last added sibling) is listed and check bit 58 sits beside it where it should. The registry pin 249 -> 251 was MEASURED
by the coordinator (BASE 249 PASS, SUBJECT 251 PASS: -1 the retired harness-only arm, +3 bit 58's macro/bit, cli-flag RUN,
`(bit 58)` heading); do not re-run it.
Also carry the two STANDING QUESTIONS: SIBLING OF A FAMILY (the new `yields_to` column: is it the right home, do rows 1/3
or another forced route — `--engine=vm`, `-fno-prefilter`, `--engine=dfa` — need a cell; is `yields_to` a second
mechanism beside `deny` where one would do, coding.md / architecture.md "one table per slot") and GENERAL FORM + UNLOCKS
(name the general form and what it unlocks, each with its trigger).

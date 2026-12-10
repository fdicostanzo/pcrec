# CRITIC contract (opus): u3s3 — read COMMON.md first

Your file: /var/tmp/pcrec-pcrec/scratch/crit-u3s3/contract.md (pre-created; APPEND only). Scratch: .../crit-u3s3/contract/.
Deliver: .../crit-u3s3/contract.deliver (lanecheck NAME = contract). Do NOT use the plant trees (another lens owns them).
You alone verify the owner's quotes (D206 and its addenda) word for word against the record.

THE ONE QUESTION: does the code do exactly what the branch's spec says, for every admitted input class, on every
surface a caller can observe; and do the names say what the caller sees (D174, D80)?

(a) THE DECLARED SURFACE. Spec: limits.md §3.3.4a¶1-¶4, §3.3.2¶1, §8.4's `decline-product` row and ¶1b; match_api.md
§6.3.3 (the value row, ¶4), §8.2¶2/¶7f; tuning.md §2.17¶4, §2.32 row 2 (the island string); cli.md §1.15¶3; the
`--help` text (cli/main.c usage); lib/pcrec.h; limits.def's row text; `--list-limits`, `--list-axes` (the
`engine-route` axis renumbered 2..8 -> 3..9; is the renumber a contract change anyone reads?). Check each sentence
with the built compiler. Find, BY GREP, every OUTPUT SURFACE that prints `ENGINE_SEL`/`ENGINE_WHY` (the artifact `.h`
and `.c`, `-fcomments`, `--emit-facts`, `--emit-ir`, the `--list-*` dumps, stderr notes such as `--warn-emit-bytes`,
`rx_info` if any) and check each prints the decline consistently; list every caller of the function that renders the
WHY (`pcrec_decline_render`) and of the stamp writer. The FOUR WHY texts of match_api §6.3.3: produce each one (site A,
site B, a site-C overflow e.g. N1 `(?<=a{8000})x`, the goto cap `^(?s)(?=.{2}).{12000}`, the NFA cap
`x(?=(?:y{1,50000}){3})`, and a size-labelled one if any is reachable, e.g. with the dial raised); check the
`<limit>` printed is the EFFECTIVE (dial-raised) limit, and the length of the longest WHY against its buffer
(`PCREC_DFA_OVERFLOW_WHY_LEN`) with the longest prefix-bearing record (truncation is a finding). R-1: is the stamp-length
sentence of §3.3.4a¶2 true and is the population margin claim (287,377 vs a 153-byte delta, per the commit subject)
re-derivable? The island string: one node-free string, every site that prints or pins it (grep), D174.
(b) PRECEDENCE. On >= 6 declining patterns (sites A, B, C) build the matrix {auto, `--engine=dfa`, `--engine=vm`} x
{none, `-fno-long-lookaround-dfa`, `-fprefilter`, `--size-cap=refuse`, dial raised to admit, dial at UINT64-ish max,
dial `=0`} under the lever: what does the caller get (rc, ENGINE_SEL, WHY, diagnostic), and does each cell match a spec
sentence? In particular: a decline under `--engine=dfa` (spec: "the retry ends as that deny's compile ends") and the
`-fprefilter` yield. Dial parse edges (huge values, `0`, negative, non-digits, the library member's `uint64_t` vs the
CLI's parse, overflow in the budget comparisons or in `lb` sums; the dial's TOP through every `compile budget` cap of
limits.def). Is the D119 item 4 exception recorded where a reader finds it (decisions.md D206, limits.md ¶4, D119
itself)? Standing questions (yours): is this the SIBLING of an existing family (the design's GENERAL FORM: sel1 rows,
N1, K177 `decline-dfa-size`, latches) and does it follow it; name the general form and any unlock, with its trigger.
Budget: <= 900 compiles (matrix 6 patterns x 3 engines x 7 settings = 126 x 2 trees = 252; WHY texts ~60; dial edges
~60; surfaces ~150; the rest follow-ups).

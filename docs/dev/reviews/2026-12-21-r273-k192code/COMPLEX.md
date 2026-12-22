# CRITIC COMPLEX: k192code

## Findings

### COMPLEX-1 — CONFIRMED; severity speed + size; only under the deny `--memfn=no-fd-pres-pick`; effort small; blast radius: artifacts built with that deny that also re-enter
Under the deny every other necessary byte becomes a gate (nrest > 0), and ALL gates run BEFORE the landmark at the entry (emit_dfa.c:2078, and the re-entry's
`emit_req_gates` call in emit_req_reentry_use). BASE asked head byte, then the run, then the rest. So a text with no run, whose rest bytes sit late, now pays one memchr per rest byte.
- Work: `loads TREE '(?i:cat)[a-z]*0[^,]*1[^,]*2[^,]*3[^,]*4[^,]*5' '' 'the dog ' '012345' -- --memfn=no-fd-pres-pick`:
  BASE 12318/24608/49186 (3.0 per byte), SUBJECT 32813/65583/131121 (8.0 per byte). Still linear. Without the flag both trees are 3.0.
- Size: BASE tests the rest bytes in one table loop (`rq_set[]`). SUBJECT writes two full memchr statements per byte (entry + re-entry), about 740 bytes of C per gate.
  Pattern in R/COMPLEX/p2.txt (123 other necessary bytes): 730732 -> 822211 bytes of C, 6 -> 248 lines holding a memchr. 6-byte pattern above: 6 -> 14 lines. Each landmark re-ask also does one compare per gate.
Fix shape: at the entry and the re-entry ask the head gate, then the landmark, then the other gates (BASE's order); optionally keep the positions in one array walked by a loop.
Default flags are not touched: every default artifact I emitted had at most one gate, the set-lead head, which BASE also asked first.

### COMPLEX-2 — CONFIRMED (equal totals), pre-existing, NOT a regression; severity speed/doc; effort small for the memory, the quadratic itself is larger
"One search reads the subject at most once for each such byte" does not hold for one `rx_search` call on a VM hybrid. `rx_prefilter` starts with `gate_B_position = search_from`
(emit_dfa.c:15788), so its first re-ask in EVERY call reads the text again, although `rx_search_run` already holds a `gate_B_position` of its own from the entry.
`loads TREE '(?i:cat)[a-z ]*+7(?=.*!)' '' 'cat ' '7'`: BASE and SUBJECT identical, 10643616 / 42260640 / 168409248, ratios 3.97 3.99 (quadratic).
The code comment's bound (a matching call reads the gate no further than its match end) is right, and it is why the class is not made worse: the prefilter's forward and reverse
scans and the VM attempt read that same stretch per candidate. Carrying the gate would remove one pass of several, not the quadratic. (Share per pass is by reading, not measured.)
So the bound is per forward scan: per search on a DFA artifact, per prefilter call on a hybrid. The sentence should say that; the residual is the VM-rejects-candidates class, not K192.

### COMPLEX-3 — CONFIRMED, small; severity size
Default flags, one gate: +444 bytes of C (`(?i:select)\d+x` 20877 -> 21321; `(?<=foobar)[0-9a-f]+x` 25616 -> 26060), hybrid +488 (31770 -> 32258), one more local, one more compare per
landmark re-ask. No added call and no changed order. Counted loads equal or slightly lower on every BASE-linear text tried. No action proposed.

## PROBED-AND-HELD
Counted loads at n, 2n, 4n, n = 4096 (longest subject 16403 bytes), 41 pattern/text/flag cells, each on BASE and SUBJECT. SUBJECT was linear (x1.96 to x2.01) on all but two; both are
BASE-identical VM work: COMPLEX-2's, and `(?i:cat)(\d)7(?i:x)(?=.*!)` on 'cat17x ' (3600226/14387041/57520846 on both trees, a `.*` lookahead read to the end per candidate).
Eleven cells quadratic on BASE (x3.86 to x3.99) are linear on SUBJECT, among them K = -6 `(?<=foobar)[0-9a-f]+x`, K = 1 `7?(?i:cat)[0-9]a*7`, utf8 `\b(?i:cat)[a-z]*7\b`,
a DEFINE'd gate byte, the hybrid `(q|r)(?i:cat)[a-z]*7(?1)`, and 3 and 6 gates under the deny.
- One gate, one forward scan: each ask starts at scan_position and runs only when the kept hit is behind it, so the ranges read are disjoint (emit_req_gates, `if (gate < pos)`).
- Part that is not one byte: none exists. Gates come only from set members (req_gate_add fails the compile otherwise); the run stays the landmark. Lookahead bytes were not members in the 2 patterns tried.
- HELD rule: compares only one-byte run positions inside the kit's verified stretch (pcrec_run_byte gives -1 for a set or caseless position), so those never count as held. Every later landmark hit carries
  the byte, so the search stops by the next hit at or after the scan. When the held byte lies before the hit's match start (K = -7, `(?<=xfoobar)[0-9a-f]+x`) it stops one hit later; the last hit costs one
  scan to the end. Measured linear, 3.89 per byte on dense hits and 1.01 with the hits only at the front; no gate emitted there under default flags.
- Two-stream caseless landmark with one case absent: the absent stream is read in windows from 128 bytes, doubling only within a call (rx_reqrun__body). Linear, 28 to 35 loads per byte on short periods, same text on BASE.
- K < 0: landmark stale is `scan - landmark > B`, gate stale is plain `<`; the gate is asked only inside the landmark's block, so the difference delays a miss by at most B bytes. Linear, 5.00 per byte.
- Find-all: each call's entry asks reach no further than the match it returns, since the gate byte is consumed by the match. `cat7 ` repeated: 3277 calls, 30.11 per byte, equal on both trees.
- Rejected candidates with short matches in a hybrid (`qcat7 `, `qcat qcat7 `): linear.
- Kit site count: 123 gates compile with no limit hit.
Good-path diffs read: 4 patterns with a gate; a 5th (`(?i:cat)7[a-z]*7.*8` with the deny) is IDENTICAL because it takes the offset-set row, not the re-entry.
Compiles used: see kit/count.COMPLEX.

## End
CRITIC COMPLETE

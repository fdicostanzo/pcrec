# CRITIC simulate: r414 memfn-walkmacro-design

## Findings
- (no findings: SIMULATE-0 is the null result.) No mac mover in any cell; FUNC moves exactly where U2 did. Details below.


## PROBED-AND-HELD
- Population: u2time_pop.tsv, 606 rows (407 corpus, 120 corpus8, 9 named, 70 new); today's artifacts from build tree 3a139fb2d `build/pcrec -p rx --features all`, argv as u2time_lib.args/unesc builds it. Transforms are macro_proto.py's `splice` copied unchanged (census.py in this dir; res_*.tsv, work/<id>/{off,mac,fn}.c and .o).
- Transform spot check: c0000 (B-walk), c0005 (B-walk-table), c80468 (utf8): `#define RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) <piece incl. its own ; or }>` ahead of the matcher, use `RX_MF1_WV(rx_mf1_s, rx_mf1_n, rx_mf1_c) ` with no `;`, plain-name arguments: matches section 0 and 3.4.2. All 605 spliced mac.c have exactly 2 `_WV(` lines (define + use). Walk forms: 398 cmp, 207 tab minus n0528 (see below).
- Rows with a walk site: 605 of 606. DECLINES: 1, n0528 (`\b(\w\w)\b`, --no-captures): reason "0 walk pieces" = today's artifact has no walk site (the population's own `walks 0`, form `-`); no errors, no compile failures, no CCERR in any of 4 cells, no multi-walk rows (walks=1 for all 605). Reason census: no-walk-site 1, shape-not-matched 0, define-point-missing 0, pcrec compile failure 0.
- Tokens (`-E -P`, off vs mac): gcc-16 605 of 605 equal, clang 605 of 605 equal.
- Machine code, mac vs off: gcc-16 -O2 605/605 equal, -O3 605/605 equal, clang -O2 605/605 equal, -O3 605/605 equal (2420 cells, 0 movers). Method: `-w -fPIC -c` objects compared bytewise first (free); any byte difference would be confirmed by objdump -d --no-show-raw-insn with addresses cut: there were 0 byte differences for mac, so the objdump confirm never fired for mac.
- FUNC control (fn arm vs off): moved gcc-16 -O2 99, -O3 99, clang -O2 12, -O3 12 (of 605). Against mac_census.tsv `code_moved` (Darwin-arm64, 605 non-n0528 rows): set equal in all four cells: both 99/99/12/12, FUNC-only 0, U2-only 0. So section 0.4's VOID rule (FUNC must move on at least U2's movers) is satisfied at 605-row scale, and FUNC moves nowhere U2 did not.
- Proxy check for the fn arm (bytes-differ taken as moved): objdump-confirmed (addresses cut) on all 12+12 clang movers and on 18 gcc movers in the first 60 rows (per cell): 0 cases of bytes differing with disassembly equal; the 99 gcc movers beyond that rely on the byte proxy, and the set equality with U2's census (which used objdump text) supports it.
- Limits: arm64 Mac only (gcc-16.2 and Apple clang 21); x86 gcc 15.2 / x86 clang not available here, so the x86 cells are not tested. No timing. No -Werror strict compile (not asked; prototype did it on 21). Minimum witness for a mover: none exist for mac; smallest fn mover not examined.
- Call count: about 10.3k (606 pcrec, 2x605 gcc -E +2x605 clang -E, 12x605 compiles, 30 objdump + 48).

## End
CRITIC COMPLETE

# r397 critic: emit

## Findings

None. No probe found the new text answering differently from B-walk or PCRE2, reading outside [0, n), or changing anything beyond the table and cursor swap. No probe moved anything ruling (1) says must not move. The evidence is below.

## PROBED-AND-HELD

Method. The harness is emit/bin/h.sh, with drv.c and orc.py. For each configuration it emits the C with BASE, SUBJECT and deny (SUBJECT plus no-byte-table) under the same basename. It compiles BASE and SUBJECT with gcc-16 -O2 against a find-all driver and runs each twice: once with a PROT_NONE guard page right after the subject (`t`, which catches an over-read), and once with the guard right before s[0] (`h`, which catches an under-read). The answers are checked against libpcre2-8 10.48 find-all, with UTF (no UCP) for -e utf8 and CASELESS for -i. The subject corpus (emit/subj) holds 379 byte subjects and 122 valid-UTF-8 subjects:
- lengths 0, 1, 2, 3, 5, 7, 9, 17, 33, 64 and 200
- each of 22 single bytes repeated 1, 2 and 7 times (0x00, 0x80, 0xBF, 0xC0, 0xFF among them)
- random strings over 7 alphabets (all 256 bytes, high bytes, control bytes, ...), and 60 mixed-run strings
- naturally covered: the stop on the first byte and on the last byte, no stop at all, every byte a stop, and a match at position 0

Smallest subject 0 bytes, largest 200 in the corpus. Long subjects of 100,000 to 300,000 bytes (no stop, the stop only on the last byte, every byte a stop, random bytes) were also run for 7 configurations, with both guards.

(a) Answers and reads, 170 configurations in all. 88 of them render B-walk-table (a `_st[256]` table in SUBJECT):
- **Default-sweep movers:** 77 sampled plus 55 more = 132 (pattern, encoding, flags) configurations. They cover byte, -e utf8, -e utf8 -i, --ucp and --engine=vm.
- **Crafted:** 34 configurations.
  - The stop at offset 0.
  - The stop at offset 1, 2 and 3 behind untested positions (`.[acegik]`, `..[acegik]\w`, `(?s).{3}[acegik]`, `\d[acegik]`, all with --memfn=no-window-skip, because D-hors takes those windows by default).
  - A core offset below 0, which RAISEs (`(?<=.)[acegik]`, `(?<=\w)[acegik].`, `(?<![acegik])[acegik]`, `(?<=\W)[acegik]`): `if (C < 1) C = 1` stands before K's walk.
  - `(?m)[acegik]$`, `[acegik]\b`, -i, -e utf8, and --engine=vm (no window site at all, SAME both ways, matching the coordinator's c-vm count of 0).
- **SIMD text:** 4 configurations under -fmemfn-simd=armv8-a (compiled and run). x86-64-v3 is text only: the change there is the same 3 lines.

Every one of the 170 gives SUBJECT answers = BASE answers. Both guards are clean: no fault, and t equals h. Only 2 differ from PCRE2: m132 `[\d\p{Hex_Digit}]` and m214 `\w` (-e utf8 -i). In both, BASE = SUBJECT and the cause was my oracle setting PCRE2_UCP. With UTF and no UCP, both agree with PCRE2 exactly, so neither is R-62's.

Shapes no pcrec pattern reached, after about 70 probes:
- **A walk stop BELOW the candidate.** Every lookbehind shape tried (`(?<=[acegik])\w` and others, with and without no-window-skip) routes to the DFA scan, not a window walk. This agrees with ruling (2) / `neg_walk` 0.
- **An EXPRESSION floor with a table.** MLINE's floor comes with a `\n` stop, which is 1 compare and goes to memchr.
- **An E-find walk over a pcrec-OFFERED table.** None appeared in any BASE or SUBJECT output. The `!rx_can_begin_match[...]` walks seen are pcrec's own scan loops, SAME both ways.
- **Two window sites in one artifact.** None found. The names come from `wf_nm(handle, "_k"/"_st")`, are per handle, and the table is `static`, so a collision across artifacts is impossible.

These four are G2-only (the wt_alt stream).

(b) What must not move.
- **The deny:** BASE = SUBJECT plus no-byte-table, byte for byte, in all 170 configurations, including armv8-a, -e utf8, no-window-skip and the crafted shapes.
- **At most 5 compares:** BASE = SUBJECT. The 5/6 floor, counted with edges:

  | Class | Compares | BASE vs SUBJECT |
  |---|---|---|
  | `[aceg]`, `[a-bd-ef-g]`, `[\x00aceg]`, `[aceg\xfe-\xff]`, `[\x00-\x01\x03-\x04\xfe-\xff]` | 4 or 5 | SAME |
  | `[acegi]`, `[a-bd-ef-gi]`, `[\x00-\x05ace\xf0-\xff]` | 5 | SAME |
  | `[b-dx]`, `[ace]`, `[\x00-\x05x\xf0-\xff]` | 3 | SAME |
  | `[acegik]`, `[\x00acegi]`, `[b-ce-fh-i]`, `[a-bd-ef-gij-k]`, `[\x00-\x05aceg\xf0-\xff]` | 6 | DIFF (the table) |

- **The B-walk texts that remain in SUBJECT** (all outputs and probes): their written compares are only 2 (5 walks), 4 (7) and 5 (2). None has 6 or more.
- **E-stmt pf_walk and pcrec-table scans** (m015 and others): SAME.
- **Whole-artifact classification** (emit/bin/norm.py and tabchk.py, over all 92 BASE/SUBJECT diffs, which span 6 to 24 written compares):
  - Every diff is exactly 3 lines: one `static const unsigned char <H>_st[256]` line added at file scope (where D-hors's `_sh[256]` sits), and the walk line replaced.
  - Apart from that, the walk line is identical: B-walk's `while (P < N && !(T)) C++;` became `{ size_t K = C; while (P' < N && !ST[S[P']]) K++; C = K; }`, where P' is P with C renamed to K, so the same signed offset spelling.
  - Every table equals T evaluated on all 256 bytes (92/92).
  - No change to includes, defines, comments or the header.
- **Warnings:** all 92 table artifacts (plus the armv8-a ones) pass `gcc-16 -Wall -Wextra -Werror` and `clang -Wall -Wextra -Werror`. The x86-64-v3 text fails on arm64 only through its own CPU-family `#error`, and BASE does the same.
- **gcc-16 -O2 -S (arm64):** the loop is ldrb, then ldrb from the table, then cbz, with the bound compare. It is tight, with no extra resume jump.
- **Size (`size` text+data of the .o, BASE to SUBJECT):**

  | Compares | gcc-16 | clang |
  |---|---|---|
  | 6 | 2285 to 2493 (+208) | 2158 to 2118 |
  | 7 | 2475 to 2731 (+256) | 2977 to 2889 |
  | 12 | 2333 to 2493 | 2441 to 2121 |
  | 13 | 2333 to 2493 | 2231 to 2371 |
  | 15 | 2373 to 2501 | 2228 to 2124 |
  | 19 | 2333 to 2493 | 2235 to 2119 |
  | 20 | 2349 to 2493 | 2279 to 2115 |

  So gcc pays +128 to +256 bytes, about the 256-byte table, as designed. clang changes by -320 to +140.

Code read: memfn/src/window_find.c:100-135 and window_ren.c:136-189, 387-407, 447-453. kit_set_cmps shares set_test's loop with the text, so the count cannot drift from the text. The predicate answers 0 when b is NULL, and B-walk below it gives the renderable set its pick. `walk_table_holds` reads `w->table[stop_ix]`, the same offer test B-walk's C-table branch reads.

Budget: about 620 pcrec compiles.

## End
CRITIC COMPLETE

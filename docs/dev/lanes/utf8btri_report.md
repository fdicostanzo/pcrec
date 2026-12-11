# utf8btri report

## Summary
Review r208 ANSWERS-1 is a PCRE2 inconsistency, not a pcrec bug. Filed as upstream_issues.md U29 (suspected-bug, not reported upstream). No K entry, no src change.

## Repro
libpcre2 10.46 via tests/lib/p2probe.c (scratch copy with plain PCRE2_UTF, `I` = MATCH_INVALID_UTF separate); pcrec via `build/pcrec --features lookaround,assertions -e byte|utf8 --emit-main`, driver patched to take the start offset.
Minimal: `(?<=\B.)c` on `abc`, start offset 2. Byte: pcrec (2,3), libpcre2 (2,3). UTF: pcrec (2,3), libpcre2 none. Same with/without UCP, with/without MATCH_INVALID_UTF. `(?<=\b.)c` on `abc` at 2: libpcre2 UTF matches (byte: none). r208's `(?<=\Bab)c` on `xabc` at 3 reproduces.

## Diagnosis
UTF answer depends on the pattern's maximum lookbehind: adding an unrelated `(?<=..)` makes libpcre2 UTF agree with byte mode. The `\b`/`\B` that opens a lookbehind reads one character beyond the lookbehind's own reach; in UTF mode that character is outside the region libpcre2 treats as readable (pcre2api: the UTF check window starts "at the length of the longest lookbehind before the starting offset", `\b`/`\B` counted as one-character lookbehinds), so it reads as subject start. pcre2api's `\Biss\B` startoffset example says the opposite: `\B` looks behind the starting point. Byte mode matches the docs. No source read.

## Disposition
upstream_issues.md U29 (suspected-bug, status unfiled: reporting is the owner's call). pcrec keeps the documented/byte-mode semantics. No oracle exclusion needed in committed corpora (all pass); any new UTF start-offset differential over this shape needs a skip at offset = match position minus lookbehind reach. Not tested: libpcre2 10.49, JIT. Optional pcre2-reader question if upstream wants the cause: none needed.

## STATE AT HANDOFF
Committed on lane/utf8btri: U29 row + this report. Scratch in /var/tmp/pcrec-pcrec/scratch/utf8btri. No pending work.

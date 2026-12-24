# r327 widearch2: verification (coordinator, inline)
Trees: R/tree (T), R/forced (T + force_charstep.patch), first-unit/toyA and toyB (the prototype plus toy rows). Default flags -e utf8 --features all.

- X1 HOLDS. kset.c:701-706 read; `machines_final` has one write, compile.c:4172. Ran toyA `\p{L}+`: "internal error: the never_matches fact was asked before the machines were final", rc 1.
- X2 HOLDS. perf stat -e instructions:u, taskset -c 7, "the bird sang " repeated, (200 calls less 0)/200, at 10,000/20,000/40,000: `\p{L}+@` today 1,025/1,966/3,841; `x\p{L}+` 1,045/1,986/3,861; `\p{L}{2,30}@` 1,054/1,995/3,870; all three stepped 160,048/320,048/640,048. Default stamps today: `unanchored` for all three. `foo\p{L}+` not re-run.
- X3 PARTLY. Ran the critic's 11,908-character pattern with --max-emit-bytes=4000000: today refused at --tune=0 (630,688 bytes of code) and --tune=2 (630,649); stepped 2,997,085 and 2,997,086 bytes, rc 0. `dfa_disabled` has one non-initial write, `= true` (compile.c:3521); forces_dfa_overflow then returns the VM alone. The retry with K-dial set: by reading only, no key exists.
- X4 HOLDS by reading: emit_dfa.c:11181 (finish_available), compile.c:4131 and 694 (against the guard at 718), emit_dfa.c:17204 (against 17231), 16664-16668.
- X5 HOLDS. dfa.c:421-424 and 449-453 read. Ran toyB on PROBE 6's pattern: "internal error: limit 'island-sets' has no text for the vm route", rc 1. island-atoms by reading.
- X6 HOLDS. diff of anchor_map.py over the whole tree, T against prototype: S3685 S3896 S4006 S4022 S4428 S4481 S4926 S5086 S5087 go from count 1 to 0; nothing else.
- X7 by reading. X8 HOLDS by reading: compile.c:3075, 3309, 3458; 4189-4197.
- X9 figures HOLD: `\p{Lu}+` 204,451 / 30,738; `\w+` 614,202 / 37,145; `\w+$` 975,639, rev-end (all with about 800 bytes of --emit-main).
- X10 HOLDS. (20 calls less 0)/20 at 10,000 bytes, with / without -fno-prefilter's effect (with the pre-filter first): `\p{L}+(?=ab)` English 3,084,218 / 2,439,220; Russian 2,970,744 / 2,226,296; capitalised Russian 2,899,613 / 2,168,088. `(\p{Lu}\p{L}+)(?=ab)` lower-case Russian 168,503 / 674,345; capitalised English 1,347,956 / 969,358; capitalised Russian 1,178,112 / 1,235,092; lower-case English 60,106 / 60,073.
- X11 HOLDS: compared with D227.md.
- Prototype identity HOLDS as recorded: the two result tables agree on exit code, all four hashes, size and stamp over 480 rows; 85 char-step. proto_new.diff read whole: it does what RM-1 and RM-2 say at the new place.
- W15 FIXED (eng_compose_arch.md member row, PR-K and `optional-spend-cap` = no all match). W26 FIXED (item 10, the D195 row). W27 FIXED. W28 FIXED (both triggers match the roadmap, lines 522 and 583; P-2 has sites and a gate). W29 FIXED (K67 gone, PROBE 6 has its pattern, limits.md 8.4 and D135 are named, goal 2 answered). W30 FIXED.

VERIFY COMPLETE

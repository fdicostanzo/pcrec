# VERIFY: memfn-walkloop-recheck

## RECHECK-1

VERDICT: HOLDS.
Commands: (build/pcrec = review tree) `$T/build/pcrec -p rx --features all -o verify/tN.c --pattern 'PAT'` for the three patterns, rc=0 each, Pattern: header checked. WV stops: `==190||==195||>=200`; `<=40||==60||==70`; `<=40||==60||==70||==102`. verify/r1.py parses each file's WV stop, evaluates it over 256 bytes (equals the member set), then evaluates five literal readings of §2.5's words (A members LO=min SPAN=max-min, `& 63u`; A2 same with SPAN clamped to 63; B negated test over non-members, LO/SPAN from non-members; B2 B with clamp; C LO/SPAN from the COMPARED CONSTANTS, the candidacy's own span):
 t1 members span 65, non-members 199: A wrong at [255]; A2 wrong at [254,255]; B wrong at [190,195]; B2 wrong at 134 values; C wrong at 55 values.
 t2 span 70 / 214: A wrong at 6 values (64..69); A2 [70]; B 5 values; B2 151; C 40.
 t3 span 102 / 214: A wrong at 37; A2 [70,102]; B 7; B2 151; C 40.
No reading is correct for any of the three; §2.5 admits them (3, 3 and 4 written compares, constants span 10, 30, 62 <= 63). The critic's "[255] only" for t1 under A reproduces exactly.
Population: verify/pop.py over R/rerun/pop/*/a.c (398 WV defs with plain compares; 98 have 3-5 compares AND constants span <= 63, matching 91+7): 0 of 98 have BOTH members span > 63 and non-members span > 63 (so none is of this kind); 7 need the negated form (cf. RECHECK-3).

## RECHECK-2

VERDICT: HOLDS.
Commands: `grep -n -E '^(DIRECTIVE|REDEF|BLOCK)' $T/docs/dev/lanes/r67rev2_evidence/u3place.py` (DIRECTIVE = `^\s*#\s*(define|undef)\s+(\w+)`), `grep -n '_MF<digits>_W' R/subject/walk_loop_rev2.md` (line 254: "a `_MF<digits>_W<letter>` name"); place_lint's EXCLUSIVITY test is `re.search(r'_MF\d+_W[VLT]\b', L[j])` (u3place.py:70 here; critic said :69, off by one, immaterial). Python check over the lines `#undef RX_MF1_WQ` and `#define RX_MF1_WQ(x) x`: place_lint's regex does NOT match (CLEAN), a `_W[A-Za-z]\b` regex written from §4's text DOES match (RED). Controls `_WL`/`_WT` match in both. So §4 is wider than the prototype lint by exactly the letter class. Severity low (no `_WQ` exists today), as the critic said.

## RECHECK-3

VERDICT: HOLDS for the count and the members-only claim; the "two plan readings" sub-claim is not verified (it concerns kit_pos_ranges's range-end handling, which I did not read).
Commands: `grep -l -F '!(!((0x' R/rerun/pop/*/r.c` -> c0029 c0034 c0156 c0157 c0264 c0309 c0347 (7 files, 7 occurrences; `grep -h -o -F '(0x' ... | wc -l` = 91 bit-test texts, `grep -l -F '>> ((unsigned)' | wc -l` = 91). Independently verify/pop.py (a.c WV stops evaluated over 256 bytes, constants span <= 63, 3-5 compares): 98 candidates = 43 (3 cmp) + 48 (4 cmp) + 7 (5 cmp); the 7 whose members span > 63 and non-members span <= 63 are exactly those same 7 ids, all 4-compare. Hence a members-only rule leaves 43 + 41 = 84 (+7 five) and drops exactly those 7 of the 91 to the chain. §2.5's "3 of 91: c0029, c0034, c0156" is therefore 7 (c0157 c0264 c0309 c0347 missing).

## RECHECK-4

VERDICT: HOLDS (the "49 arrays" figure is 50 by my grep and `ren_loop[]` named by §10a does not exist under memfn/src: both minor).
Commands: `sed -n 112,135p memfn/src/runcmp.c`: row `overlap` doc "(where gcc's constant memcmp decomposes into 2-4 non-overlapping pieces)" and row `memcmp` doc "which gcc lowers to one load at L in {1, 2, 4, 8}..." (both inside `rows[]`, the `mf_run_rows` table). `sed -n 745,762p src/dump/axes_dump.c`: emit_kind_row(... r->doc). Caller-visible: `build/pcrec --list-axes > axes.tsv` (rc=0), `grep -n run-overlap axes.tsv` shows rows 120-123 with, in row 121 (overlap) "where gcc's constant memcmp decomposes into 2-4 non-overlapping pieces" and in row 123 (memcmp) "which gcc lowers to one load at L in {1, 2, 4, 8} and to a vector compare at L >= 16". targets.def: lines 89, 93, 95 hold "(gcc -march=...)" in the three row descriptions (grep -n -i -E 'gcc|clang'; lines 30, 71, 72 are comments). So the first run reds 3 + 2 = 5 rows; §10a/R-6 name only the 3. targets.c: `target_c_table[NTARGET]` built by `#define MF_TARGET(id,name,family,needs,features,doc) { needs },` (targets.c:110-115), `needs` = `MF_NEEDS("sse2")` etc. (targets.def:88), and MF_NEEDS (targets.c:95-) expands to a string holding `#if defined(__clang__)` and `#pragma GCC push_options`: so read as expanded VALUES the field holds compiler names (red under (a)), read as SOURCE TEXT the row is `MF_NEEDS("sse2")`; §10a (c) lists targets.c's region text as allowed. The ambiguity is real. Not verified: whether a table-vs-array enumeration rule exists elsewhere in the subject (I read §10a only).

## RECHECK-5

VERDICT: HOLDS (0 violations today, gap in the clauses).
Commands: `grep -rn -E '^[[:space:]]*#[[:space:]]*(if|ifdef|ifndef|elif)[^/]*(__GNUC__|__clang__|_MSC_VER|__INTEL_COMPILER|__GNUG__)' --include='*.c' --include='*.h' --include='*.def' src memfn/src cli lib shared` (all five dirs exist in the review tree): no hits. A wider grep for the four macro names outside comment lines gives only targets.c:96 and :103 (string literals in MF_NEEDS, covered by (c)). Reading §10a: (a) rows of tables, (b) option name/probe/env read, (c) C string literals; none names a `#if` on a compiler macro in pcrec's own C, so a plant of `#ifdef __clang__` in a kit .c reds none unless "probe" is stretched. options.def: header comment line 12 `MF_OPT(name, kind, budget, layer, doc)`; fields name, kind, budget, layer, doc: no admission/condition field (22 rows; none mentions gcc/clang). So S5999's "options.def row whose admission names __clang__" has nowhere to go except `doc` or the name.

## End

VERIFY COMPLETE

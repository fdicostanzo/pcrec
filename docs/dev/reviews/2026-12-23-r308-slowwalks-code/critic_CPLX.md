# critic CPLX: r308 slowwalks

## Findings

Driver: CPLX/m.py FAMILY SIZES [trees] [LIM = size limits lifted | REC = profile]. M = 10^6 user instructions, `--features all`, whole compile, one run each. Families are functions of that name in m.py.

### CPLX-1 CONFIRMED, speed: a name whose own groups refer to it is still quadratic (K216, not listed as LEFT)
- Site: src/opt/possessify.c `first_eval`, label `refs:`. The new list memo is written only when EVERY member resolved. A reference inside a group of its own name meets that group in progress, goes to `widen`, and keeps nothing, so member k's reference reads the k-1 members before it again: n*n/2 steps.
- Input `selfref`: `(?J)(z)(?:q` + `(?<a>x\k<a>)` x n + `){0}b`. SUBJECT 196 / 578 / 1,941 / 7,070 M at 1,000 / 2,000 / 4,000 / 8,000 (x2.94, x3.36, x3.64; LIM); possess steps 0.52 / 2.03 / 8.07 / 32.1 M. Profile at 8,000: `first_eval` 87.8%. With default limits it compiles (rc 0) at 3,300: 1,373 M.
- BASE has it too and is far worse (4,489 / 33,751 / 262,636 M at 1,000 / 2,000 / 4,000), mostly the resolver sort the subject removed. Expected from "a reader that has read a list knows it": linear.
- Fix tried (CPLX/p1/tree, about 10 lines): keep the running sum and the count of members read per list, also at `widen`. 100 / 191 / 391 / 865 M, steps 18,016 / 36,016 / 72,016 / 144,016. Output bytes equal to SUBJECT and BASE on 7 families at n = 301 only; not run on the corpus, and that a finished member's value never changes was read, not proved.
- Effort small; blast radius the possessify FIRST fold. S5116's witness cannot see it (its references are outside the groups).

### CPLX-2 CONFIRMED, memory: one name index per target in an arena that never frees (worse than BASE)
- Site: src/parse/rxt_source.c `seen_add` and the per-target `RxtSeen seen` in `pcrec_rxt_source_resolve`. A slot is 24 bytes and the table at most half full, doubled in the arena; BASE kept 8 bytes per config. Both are targets x configs.
- Input `cfgfan`: n configs, `config top from` all n, n targets `with top` (source 111 KB at 2,000, 225 KB at 4,000; rc 0). Peak MB at 500 / 1,000 / 2,000 / 3,000 / 4,000: SUBJECT 44.8 / 135.8 / 455 / 1,256 / 1,671; BASE 23.3 / 50.0 / 127 / 284 / 376. So x4.4 at 4,000.
- Instructions are better: 27,258 against 45,919 M at 2,000, 60,539 against 215,115 M at 4,000.
- Milder where each target lists 64 configs (`cfgtargets`, 4,000 targets): 144 against 126 MB. One target listing 64,000 configs: 132 against 127 MB.
- Fix: one table for the source with a per-target stamp (config names are already indexed in `src->config_rows`, so a stamp on the row is enough and needs no second index). Small; blast radius `cfg_effective` only.

### CPLX-3 CONFIRMED, doc: K216's LEFT says `rc_mark_kept` is "too little to see in a profile"; it is 20% and 29%
- Site: src/parse/rxt_compose.c `rc_mark_kept`. Input `defnames`: the K216 family inside one bound definition. SUBJECT 1,283 / 3,173 / 8,790 M at 4,000 / 8,000 / 16,000 (LIM; x2.47, x2.77). Profile: 20.2% at 8,000 and 29.1% at 16,000 in `pcrec_rxt_compose`; a build with `rc_mark_kept` kept out of line (CPLX/p1/tree) puts the same 20.1% and 29.1% in `rc_mark_kept`. n references x n members.
- Under the default size limits this family is refused from about 1,000, so the cost needs raised limits. BASE: 33,803 M at 2,000, SUBJECT 567.
- Fix: skip a list already read (`rc_rebase_refs`, called next, already has such a map). Small. Or correct the sentence.

### CPLX-4 CONFIRMED, speed: `--list-callouts` still searches the graph up to twice per SITE (K220, not listed as LEFT)
- Site: src/dump/callouts_dump.c `lc_chain` -> `pcrec_rxt_reach_chain` (src/parse/rxt_source.c), two `reach_search` calls for a pinned file. K220 says "one walk judges every file; a site of embedded code reads that verdict": true of the trust check, not of this listing.
- Input `sites` (n pinned `lib` files with code, all called) with --list-callouts, LIM: 349 / 843 / 2,292 / 7,140 M at 250 / 500 / 1,000 / 2,000 (x2.41, x2.72, x3.11); `reachwalk` 501 / 1,001 / 2,001 / 4,001 records, 94,125 to 6,003,000 lines. Profile at 1,000: `pcrec_ks_fnv1a` 39% (each line hashes the target's whole real path); that function is not in the profile's top ten for the same compile without the listing.
- Dense graph (`dag`: file i has a `lib` line to every later file): 89 / 341 / 1,890 M at 40 / 80 / 160 files, 2.09 M lines looked at 160.
- BASE is worse (dag at 80: 108,567 M). Query only, no build pays it. The refusal path of a build is one O(1) read per site, not a search.
- Fix: `reach_search` without `want` already meets every file once; record each file's arriving edge there and read the chain back. Storing the target's first-line index on the edge also removes the hash. Medium. Otherwise list it as LEFT.

### CPLX-5 CONFIRMED, speed and size: the lookbehind width table is rows x members when many groups each refer to one shared name
- Site: src/opt/callgraph.c `cg_wedges` / `cg_follow` (the new skip is per ROW), then src/opt/mrl.c `wm_bref`. Input `rowslb`: `(?J)` + `(?<a>x)` x n + `(?<ri>\k<a>c)` for n groups, all called from `(?<w>..)`, then `(?<=(?&w)y)b`. SUBJECT 19 / 55 / 180 / 639 M at 250 / 500 / 1,000 / 2,000 (x2.88, x3.26, x3.56); `lbedges` 62,750 / 250,500 / 1,001,000 / 4,002,000; 44.6 MB at 2,000. Profile at 2,000: `wm_row` 34%, `wm_bref` 21%, `pcrec_scc` 11%, `cg_w_push` 10%.
- BASE is worse (34,214 M, 59.9 MB at 2,000). K216 lists `wm_bref` for references in ONE group (rechecked, below); the edge list growing the same way across rows is not listed.
- All four sizes, and `k216lb`, end in the same refusal ("a lookbehind may not contain a backreference by a duplicated group name"). SUSPECTED fix: refuse before the table is built, which would remove both; whether that test can run earlier was not checked.

### CPLX-6 CONFIRMED, speed, low: names chosen to collide make the new indexes quadratic, and slower than BASE
- Site: src/parse/rxt_source.c `names_slot`: FNV-1a masked to its low bits. The low k bits of FNV-1a depend only on the low k bits of its state, so two 4-letter blocks that leave the same low 17 bits can be chained: m block pairs give 2^m colliding names (`coll()` in m.py finds them in under a second; 57-byte names for 16,000).
- One target listing n such configs (`cfgcoll`): SUBJECT 1,604 / 6,232 / 24,583 M at 4,000 / 8,000 / 16,000, BASE 1,011 / 3,867 / 15,139, so x1.6 slower. Same lengths without collisions: SUBJECT 91 / 177 / 358, BASE 126 / 327 / 976.
- Group names (`collide`): 1,038 M against BASE 839 at 4,000; 9,984 against 7,659 at 8,000 (refused by size there).
- Only a deliberate file does this, and the index itself is older than the subject (K213). The only families found SLOWER than BASE. Fix: fold the high half in before the mask (`h ^= h >> 32`, as keymap.c does); this defeats the low-bit chaining, not a search over the full hash. One line.

## PROBED-AND-HELD

Bounds read from the code, then measured (SUBJECT unless said; rc 0 unless said):
- K215 rechecked: 364 / 694 / 1,356 / 2,678 M at 4,000 / 8,000 / 16,000 / 32,000 (claim 365 / 693 / 1,351). BASE 5,233 at 32,000. Key-map mixing on arena addresses: 4.05 / 4.09 / 4.24 cells per atomic group at 8,000 / 16,000 / 32,000, adds and rehashing included: adequate.
- K216 rechecked: 135 / 262 M at 1,000 / 2,000 and 533 at 4,000 (claims 136 / 261 / 530); BASE 648 / 4,431 / 33,439. RSS 11.2 MB at 2,000 (claim 11.2), BASE 26.7 (claim 27.1). One doubling beyond: 1,151 / 2,679 at 8,000 / 16,000; the last is x2.33, and its profile is `vm_slot_name` 29%, `rb_union` 11%, `strstr` 9%: older, beside it, none of them in the diff.
- Listed as LEFT, figures hold: two names in turn 282 / 614 / 1,472 / 3,962 M at 2,000 / 4,000 / 8,000 / 16,000 references in all (claim 257 / 562 / 1,365 to 8,000, up to 10% lower than mine), `bref_mark_reads` 21.6% at 8,000 (claim 23%), 32% at 16,000. `wm_bref` family 399 / 1,501 / 5,817 M at 2,000 / 4,000 / 8,000 (claim 398 / 1,497). `${name}`: 107 / 295 / 927 M (claim 105 / 299 / 935). Substitution templates: not run.
- k names x m groups, references interleaved: k = 8 gives 271 / 562 / 1,247 / 3,033 M, k = 32 gives 269 / 552 / 1,197 / 2,812 M at 2,000 to 16,000; k = 2 is the worst case for `bref_mark`. `refread` steps equal items, possess steps linear.
- The same name under two options (`\k<a>` and `(?i:\k<a>)` in turn): 148 / 286 / 583 / 1,302 M at 1,000 to 8,000.
- K220 rechecked: configs 81 / 151 / 292 M at 8,000 / 16,000 / 32,000 (claim 82 / 152 / 292), 575 at 64,000. Names 120 / 228 (claim 120 / 226), 886 at 16,000. Each referenced 219 / 438 (claim 218 / 433). Each called 153 / 295 (claim 152 / 291). Sites 262 / 550 / 640 at 250 / 500 / 1,000 (claim 269 / 562 / 645), all three refused by size under the default limits, 281 / 588 at 250 / 500 with them lifted. 1,000 target files 12,202 against BASE 12,233, linear to 2,000.
- `lib` chain, my form (unpinned line in the root file): 32 / 63 / 126 / 252 M at 1,000 to 8,000; BASE 61 / 186. The claim's form (42 / 75) was not rebuilt.
- K219 rechecked: 217 / 657 / 2,250 / 4,799 M at 1,000 / 2,000 / 4,000 / 6,000 (claim 217 / 656 / 2,246 / 4,791), refused by size; `vm_reach` 51%, `vm_plan` 18%, `vm_reach_cap_slots` 13%, `pcrec_callgraph_callees` 6% as claimed. The .rxt sibling chain was not run.
- Reach walk on a dense graph, all pinned: lines looked at = lines (820 / 3,240 / 12,880 at 40 / 80 / 160 files). First line unpinned: 1,561 / 6,321 / 25,441, under the 2 x lines bound. 58 / 133 / 341 M against BASE 1,808 / 53,941 / 1,721,512. Refusal with an unpinned line: 200 M at 160 files, BASE 21,478. n targets each calling one of n files: one walk, linear.
- Configs in diamonds (layers of 8, each `from` all 8): 1.3 to 1.4 slots per ask; the 64-level limit of `from` binds first.
- 250 / 500 / 1,000 / 2,000 definitions each with 8 groups of one name and 8 references: 644 / 1,051 / 1,631 / 2,307 M, one index per bind; all refused by size.
- Everyday cost: an e-mail pattern 8.6 M in both trees; a 255-byte log-line pattern with 10 names 42.6 M in both, RSS equal within 0.2 MB. 1 / 10 / 50 / 200 names never slower than BASE (13.6 / 13.9 / 15.8 / 23.7 against 13.6 / 13.9 / 15.9 / 24.2).
- Memory of the doubling arrays: 16,000 names 18.5 MB against 16.3; 8,000 names each called 16.4 against 15.3.

Not covered: `include` fragments as the graph, the prefix clash with colliding names, `pcrec_rxt_frag_by_real` (a linear scan, read as one call per invocation, not measured).

## End

CRITIC COMPLETE

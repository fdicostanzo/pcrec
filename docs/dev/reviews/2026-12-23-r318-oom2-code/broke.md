# Critic broke, round oom2 (r318)

## Findings

### BROKE-1 — CONFIRMED (forced libc failure) — answer — a stop that could not be read for want of memory is read as ABSENT, and the search goes on to another file: exit 0, different C
- Where: `src/core/ksrc.c:281` (`readdir` NULL, errno not asked, in the very function that gained `*nomem`), `src/core/ksrc.c:68` (`ks_path_is_file`: any `stat` failure is "no such file").
- Repro A (lib): two directories la, lb, each with a `dd.rxt` defining `dd` differently; `pcrec --lib-path la --lib-path lb -o - main.rxt` (`lib "dd.rxt"`, `x(?&dd)y`). Second `stat` of la/dd.rxt fails with ENOMEM (LD_PRELOAD `broke/pre/pre.so`, `PRE_FN=stat PRE_MATCH=la/dd PRE_AT=2`): rc 0, NO message, output sha 726a29cb1f18 in place of fed5dfcb7fb1: lb's definition is compiled in. The matcher matches another language.
- Repro B (analysis): `-I sh` holding a `log.rxt` that shadows the store's `log`; `--analysis log -I sh -e utf8 --pattern 'a[Qd]b' -o -` with the first `readdir` failing ENOMEM: rc 0, `RX_FINDINGS` goes from `byte-rate=log:fc6077083f9f9cbd` (the -I file) to `byte-rate=log:13f250046ebde555` (the store's `log`), no note. With a name the store lacks (`incd`): rc 1 `unknown analysis 'incd' (searched: ...)`.
- Expected: spec 8.1 (new sentence) "A file or directory that cannot be read for want of memory is reported as out of memory, never as absent"; NOTES "Want of memory is never an answer".
- Limits of the evidence: the failure is injected; I did not produce a kernel ENOMEM from these calls. stat(2) documents ENOMEM; for readdir it is the filesystem's.
- BASE: same outputs (both shas equal). The defect is old; the sentence that denies it is new.
- CLASS, by grep (`stat|lstat|readdir` calls in src/ and cli/ whose failure is not asked for ENOMEM), 9 sites: ksrc.c:68, ksrc.c:281, ks_analysis.c:43, ks_measures.c:797, rxt_source.c:1052, :2831, :4391, cli/main.c:2297, :2306. Seen on the subject: :1052 "cannot stat .rxt source file"; :4391 "'include ...' names no readable file"; cli:2306 "not an existing file; a literal pattern is given with --pattern"; :2831 and ks_analysis:43 go on, rc 0 (the second only skips the size cap). The other two (ks_measures:797, cli:2297) are read, not run.
- Fix shape: one helper "is it there: yes / no / not known for want of memory" beside `ks_unread`, used by the two probes and the two `path_is_file` twins (ksrc.c:68 and rxt_source.c:4391 have the same body); `errno = 0` before `readdir` and read after. Or narrow the spec sentence to `opendir`/`fopen`/`realpath`. Effort small. Blast radius: the resolver of lib, include, analysis, measures. The injector has neither call, so no witness can see it today.

### BROKE-2 — CONFIRMED — wrong cause — `--include-block` out of memory says the fragment is not included
- `cli/main.c:2976-2983`: `strndup` NULL and `realpath` NULL (errno not read) both print "is not a file ... include lines reach". The other `realpath`s were converted; this one was not.
- Repro: `sweep subject -- --include-block fx/frag.rxt:1 --count-groups fx/entry.rxt`: N=23 (main.c:2976) `--include-block: .../frag.rxt:1 is not a file .../entry.rxt's include lines reach`; N=24 (main.c:2977) the same with `frag.rxt`. Unfailed: rc 0. 2 of 29 trials.
- `tests/core/cli_alloc_check.py` HAS a row for this mode and passes: it asks only for exit 1 and a non-empty message, and that some trial prints the expected text. A rule "every diagnosed trial's message names memory (or K222's text)" would have caught it, and held for every other trial of my sweeps.
- BASE: same (strndup N=16 in its sweep; the realpath line is unchanged). Effort: trivial.

### BROKE-3 — CONFIRMED (no injection) — wrong file blamed — out of memory in a fragment or a lib is reported against the ENTRY file, line 0
- `source_nomem(path)` in `parse_entry` and `pcrec_rxt_source_resolve` (rxt_source.c) knows only the entry.
- Repro: `truncate -s 40G big.rxt`; e1.rxt = `include "big.rxt"` + one pattern, e2.rxt = `lib "big.rxt"` + one pattern; `ulimit -v 2000000; pcrec -o - e1.rxt`: `e1.rxt:0: out of memory reading .rxt source file` (e2 likewise). The user is sent to a 40-byte file; big.rxt is named nowhere.
- BASE aborts here (rc 134), so this is still a gain; but BASE's own words on its non-abort paths named the line (`entry.rxt:1: out of memory reading 'include "frag.rxt"'`, BASE sweep N=9), and the subject removed them, with the lib twin.
- Fix shape: let the landing's owner say which source was open. Effort small, blast radius messages only.

### BROKE-4 — CONFIRMED — doc / behaviour not in the spec — a `.rxt` whose length differs from its `stat` size is now refused, as "error reading"
- `slurp_lines`, rxt_source.c:1058-1075. Results that move BASE to SUBJECT with memory NOT short (`--list-source FILE`):
  - `/proc/version`, `/proc/self/status` (regular, st_size 0): BASE rc 0 with an EMPTY listing; SUBJECT rc 1 "error reading .rxt source file". Better, BASE's was a false empty.
  - `/sys/class/net/lo/mtu`, `/sys/kernel/mm/transparent_hugepage/enabled` (st_size 4096, short content): BASE reads the content and answers on it ('65536' is not a file-level directive); SUBJECT rc 1 "error reading". So content BASE could parse is refused on any filesystem whose st_size is not the length.
  - By reading, not run: a file that grows or shrinks between stat and read (BASE: a truncated parse; SUBJECT: refused).
  - Same on both: mode 000, empty, directory, /dev/null, missing.
- No sentence in rxt_format.md, cli.md or findings.md says so (grep), and the message says a read failed when none did: "its length changed while it was read" would be true. Behaviour itself: keep. Effort trivial.

### BROKE-5 — doc — the spec's compound sentence states half of the change
- 8.1 says a part that runs out of MEMORY refuses the compile. `walk_part` also refuses the whole compile for a part's INTERNAL error (`PCREC_BROKE_INTERNAL`), where BASE shipped the plain form. The text before it covers internal errors only "in such an attempt", which a part is not. One clause fixes it.
- No input found that reaches it with memory available: `^\w+|\w+$`, `^(?:ab|c\d+)|(?:x|yz)$` compile unfailed to rc 0. In the sweeps it is reached only as K222.
- `docs/spec/match_api.md` 8.1 also still says `err.msg == "out of memory"`; the text is "out of memory compiling this pattern (the compiler could ...". BASE has it too.

### BROKE-6 — doc — "Want of memory is never an answer" (src/core/NOTES.md) has one exception that only facts.c states
- `--emit-facts --pattern '(a+)b|c$'`, N=1911 and 1912: rc 0, `landmark_ctx` reads `absent / decline:force-failed` where the unfailed row is `derived none`. facts_listing.md 5 par. 1 promises exactly this and the row is honest, so not a behaviour finding; but the reason does not say memory, and NOTES states the rule without the exception. One clause in NOTES.

### BROKE-7 — maintenance — one more sibling of an existing family
- `find_nomem`, `lib_nomem`, `meas_nomem` are the same one-line body, beside `find_alloc`, `lib_alloc`, `meas_alloc`, also the same body: 6 functions, 4 `KsAlloc` initialisers. One "KsAlloc over an Arena" constructor in the arena-linked code would remove all six and make a forgotten `nomem` impossible (NULL means "refused by name", silently, today). `ksrc.c` must stay arena-free, so it cannot live there.
- "Broke for want of memory" now has three shapes: `bool *nomem` out-parameter, `PcrecBroke`, `KsAlloc.nomem`. Each has a reason; the `bool *nomem` one is safe only while a NULL-passing caller just prints `err`, which its comment says and the 7 NULL callers I read keep (3 in findings_dump.c, 1 store text that parses in every build, 3 in cli/main.c). No action asked.
- compound.c: the re-worded comment above `walk_part` leaves a line of about 140 columns; the new 8.1 clause likewise.

## PROBED-AND-HELD

- (a) Sweeps, one allocation failed per run: 23,295 trials on the subject over 23 command lines, about 15,000 of them with address and leak checking (three at stride 2 or 3 among the compiles): two-target .rxt with include and lib; two --lib-path; --analysis with an -I file; compound patterns (3); counted repeats on both engines; utf8 with lookbehind and case folding; --emit-ir; --emit-facts (2); --list-callouts, --list-source, --list-analysis NAME and FILE, --list-measurements=FILE, --list-syntax, --explain; --subst; --emit-support; --include-block; --code-header. No signal, no leak report, no empty message, no time-out. rc 0 with another text: only BROKE-6's row. Wrong cause: only BROKE-2 (K222's kit text aside).
- K228: `^\w+|\w+$`: BASE 1,107 of 1,203 trials rc 0; SUBJECT 0 of 1,202.
- `--emit-facts` dependents: failing single ARENA allocations (own wrap of `pcrec_arena_alloc`), 4 patterns, --engine=vm and auto: a force-failed fact never gave a second, silently wrong row.
- Census: 103 raw lines of allocating or file calls in src/ cli/ lib/ shared/. Not asked for their cause: the 9 stat-family and readdir sites (BROKE-1), 2 in --include-block (BROKE-2), and `harness_measures_load` (cli/main.c:114, 122: "cannot open", and a failed `fgets` ends the set early), harness build only, read and not run.
- (b) `--include-block` now takes the origin from the parsed fragment, not from a copy of `realpath`: it is the string the fragment was found by, so equal by construction (read).
- Cost, BASE against SUBJECT, valgrind: `foo(bar|baz)+` 139,117,402 / 139,113,014 instructions, 3,106 / 3,106 allocations; `^\w+|\w+$` 16,108,546 / 16,099,733, 1,195 / 1,195; the .rxt project 92,361,463 / 92,359,244, 4,966 / 4,977; utf8 lookbehind 55,275,790 / 55,270,380, 4,356 / 4,356. No cost.
- Not looked at: the landing's own correctness (child arenas, nested runs), left to the landing lens; the corpus byte sweep, the coordinator's.

## End

CRITIC COMPLETE

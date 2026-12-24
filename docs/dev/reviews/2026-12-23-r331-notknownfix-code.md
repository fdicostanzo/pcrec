# r331 notknownfix-code: one-critic short re-check of 981711f2e (against aa9d2a1db)

Lens: general form and check adequacy. Tree: git archive of 981711f2e, built in scratch. Status: complete.

## Findings

### K1 (CONFIRMED by injection only; low) a transient realpath failure on a `lib` line hides an unpinned `include` chain to the same code file
src/parse/rxt_source.c `reach_real`, `closure_walk`. Case s1/c/libinc.rxt: `lib "code.rxt" sha256 <right>` and `include "code.rxt"` (no pin), code in code.rxt.
Clean: rc 1, "embedded code at code.rxt:1 refused: the include line ... carries no sha256 pin". With ONLY realpath call 4 (the library's) failing EACCES (LD_PRELOAD rp.so, RP_FAIL=4), `--allow-code=c`: rc 0, the code is compiled.
Expected: the refusal. The library is keyed by its spelling, the fragment by its real path, so the graph holds two nodes for one file.
Only a failure that comes and goes does it: with a really unsearchable parent the include line itself is refused (run: s2, libinc.rxt, refused). The code compiled is still held to the right pin of the `lib` line. The fallback was there before K234. Disposition: NOTED.

### K2 (CONFIRMED by two plants; the code is right, no check holds it) nothing tests that the fallback KEY is right
tests/cli/run_cli_tests.sh (K234 block, `nk_shut`), W10, cli_alloc_check.py. "Answers whole" is asked only of files in which the key decides nothing: no witness has embedded code or a pin.
Plant empty_key: `reach_real` returns "" instead of `path`. file_calls_check, W10 and W11 (file calls), cli_alloc_check (file errors), K234 block 31/31: all green.
Wrong answer it gives (s2/shut/c, parent mode 600, relative operand, `--allow-code=c`): nopin.rxt, whose `lib` line has no pin, is COMPILED with the library's embedded code, rc 0; root and library share one key, so the library's code counts as the caller's own. Expected, and given by 981711f2e: "embedded code at code.rxt:1 refused: the lib line at nopin.rxt:1 carries no sha256 pin".
Fix: one more `nk_shut` case, a library with embedded code reached without a pin, refused with the same words open and shut. Disposition: FIX-NOW (one case).

### K3 (CONFIRMED by plant) nothing tests the one-key change
src/parse/rxt_source.c `closure_walk`. Plant reask: `rreal = reach_real(...)` for a file already seen, as before the fix. All four checks green.
Wrong answer it gives: bad2.rxt (`lib "dd.rxt"`, then `lib "dd.rxt" sha256 <wrong>`), relative operand, realpath call 3 alone failing: rc 0, the wrong pin passes unchecked. On 981711f2e: refused, pin mismatch.
Fix: a W10 or CLI row whose second `lib` line has a wrong pin, each file call failed in turn: every trial must refuse. Or a sabotage row's worth of the same. It needs a failure that comes and goes. Disposition: PLAN, or FIX-NOW with K2 if it is a few lines.

### K4 (CONFIRMED by plant) the exemption is by function, so a second CALLER of `reach_real` is exempt too
tests/core/file_call_fallbacks.tsv and its three readers. "The function makes exactly ONE file call, so that no other hides behind it" counts calls inside, not callers.
Plant include_caller: the parser's `include` lookup and `read_fragments` call `reach_real` instead of `rxt_realpath`. All four checks green (cli_alloc_check: 48 answered by fallback, not 32; nothing compares that figure).
Wrong answer it gives: li2.rxt (`lib "code.rxt" sha256 <right>`, `include "./code.rxt"` unpinned) with the parent shut: rc 0, code compiled; on 981711f2e refused.
Fix: file_calls_check.py also counts the calls OF a listed function (2 today: `reach_root`, `closure_walk`) against a figure in the row. Disposition: FIX-NOW (small).

### K5 (CONFIRMED by plant) a file call the scanner does not know is seen by none of the three
tests/core/file_calls_check.py `CALL`, alloc_inject.h. Plant unknown_exempt: `canonicalize_file_name` in `reach_real`, its failure answered with "". All four checks green; same wrong answer as K2.
The same call in `pcrec_ks_is_file` (plant unknown_isfile) and an asked-but-misread `access` there (plant access_isfile, a call the scanner knows and the injector does not) pass the scanner and cli_alloc_check, and are caught by W10's per-row figure and by the K234 block.
No such call is in src/ or cli/ today. Fix: add canonicalize_file_name, statx, faccessat2, euidaccess, readlinkat, glob, ftw/nftw to `CALL`; or K2's case, which catches this plant by its effect. Disposition: NOTED (the word list with K4's edit).

### K6 (CONFIRMED by plant) three refusals may still name a wrong path unseen (F2's class, the sites its cases do not reach)
Plant paths: a constant in place of the path in `pcrec_ks_meas_read_file`'s stat refusal (src/core/ks_measures.c), in `frag_key`'s and in `rxt_realpath`'s (src/parse/rxt_source.c). All four checks green, while `--measures=<file in a mode-000 directory>` prints "QMEAS: cannot be read: Permission denied". Expected the file's path (981711f2e prints it).
F2 as ruled is done: the K234 block compares path and reason, and the sites it reaches are held. W10 compares only ": cannot be read: <reason>".
Fix: the injector keeps the path of the call it failed (readdir: none), and W10 asks for that path's end in the message; one place, every site. Disposition: PLAN, or FIX-NOW with K4 if small. Does not block.

### K7 (CONFIRMED, older than the change, the same on main's build) the visited set keys on the spelling, not on the file
`closure_seen`. A library named `"dd.rxt"` and `"./dd.rxt"`, or through a symlink, is read twice and refused ("'dd' dup"). A library that names itself as `"sub/../selfd.rxt"` is read again under a longer path each time until the path is too long to exist: rc 0 after about 0.35 s (cyc2.rxt the same). Terminates, loses nothing, open or shut.
Unlock: the real path is now kept beside the key; a set keyed on it would read each file once. Disposition: PLAN.

### K8 (CONFIRMED, older than the change, the same on main's build) a library's own `lib` line that names no file is passed over
`closure_walk`, `if (!rp) continue; /* refused by the caller */`: the caller checks only the entry's lines. s1/a/hroot.rxt -> hole.rxt -> `lib "nowhere.rxt"`: rc 0. A name it should have defined is refused where it is called. Disposition: file as a bug (D203) if not known; NOTED for this landing.

## Probed and held (981711f2e)
- 13 library set-ups (two spellings, symlink, right and wrong pin on each, the wrong pin on the second line, a library with no definitions reached twice, cycles, the root as its own library), each by 3 operand spellings, each with one realpath call failing, all, and all but one, EACCES and ENOMEM: 386 runs, 0 answers moved, every ENOMEM refused as memory. No pin passed, no cycle hung, no definition lost.
- 6 set-ups with embedded code and pins, the same way: 216 runs; only K1 moved from refused to built.
- 408 command lines (build, build with -I, --list-callouts, --list-source) with the parent directory open and at mode 600: a set with an `include` line is refused, as cli.md 1.1.2 paragraph 1a says; an operand spelled `../a/x` cannot be opened and is refused (136); one `--list-callouts` chain names the symlink it went through (midl.rxt), where the open run names its other spelling. Nothing else differs.
- A working directory whose path is over 4096 bytes: 3 files, same as main's build.
- The recorded real path cannot be missing: `reach_real` never returns NULL, and `real` is set for the root (`reach_root`) and each library before `closure_enter` (by reading).
- Clean checks: file_calls_check; W5, W10 and W11 in full (42 pass, 0 fail); cli_alloc_check (232 file trials, 32 by the fallback); K234 block 31/31.
- Every call site asked through `pcrec_ks_there` for a lookup is reached by W10 or the CLI rows (13 sites listed by a trace).
- Plants of mine caught: a second call through a helper that asks and ignores (W10, CLI check); the function renamed (all three); a row for a function that is gone (all three); a row for a function whose failure refuses (W10, CLI check).
- Plants: 11 built, 6 caught (helper, renamed, stale_none, stale_live, and access_isfile and unknown_isfile by W10's figure and the K234 block), 5 not (empty_key, reask, include_caller, unknown_exempt, paths).
- Plant runs used W10 and W11's file-call mode alone (rows that make file calls), not the allocation modes.
Not run: make test, the sabotage matrix, S5286 to S5289 themselves.

## Verdict
The code may land: no wrong answer from F1's fallback in any real set-up tried. The exemption's checks have two small holes to close first: K2 (one case) and K4 (count the callers).

## Rulings (main, 2026-12-23)

- K1 NOTED. K2 FIX-NOW, done by main on lane/notknown: a library's unpinned code is refused in the same words open and shut; red on the `empty_key` and `unknown_exempt` plants, green on the subject.
- K4 FIX-NOW, done by main: the row counts the callers (2); red on the `include_caller` plant (4). K5's names joined the scan's list in the same change.
- K3, K6 PLAN: written into K234's entry as what is left of its checks.
- K7 filed as K247, K8 filed as K246 (repeated by main on main's build; docs/spec/rxt_format.md promises the refusal). Neither is this change's.

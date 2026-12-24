# adversary

## Findings

Scripts: R/adversary/t1.py .. t7.py (probe.py is the helper; `pattern[N] P` there means the block `pattern P / name N / features all`).

### ADVERSARY-1 CONFIRMED: the growing SPELLING is still what is opened: a file that exists is refused as "no readable file", with no file:line
Severity answer (a false refusal) / speed; effort small-medium; blast radius the `lib` walk only; src/parse/rxt_source.c `closure_walk` (`own = path_dir(s->path)`, `lib_resolve`), `lib_find`.
Input (t6/t7 `Ch`): 800 libraries, `d<i>/x.rxt` holding `lib "../d<i+1>/x.rxt"`, all present. The visited set is keyed on the file, but the path opened is the concatenation of every line on the chain (`d0/../d1/../d2/...`), so at 525 files it passes PATH_MAX.
SUBJECT: rc 1, `[value-shape] d0/../d1/../d2/.../d22/.` and nothing more. BASE: rc 0, 525 of 800 lines in the reach graph (it silently dropped the rest).
So the silent loss is fixed, but the new refusal is false: the file exists and is readable. The depth needed falls with directory-name length (by arithmetic, about 16 levels at 255-byte names; not run).
Second effect, at modest depth: the spec's "the refusal names the file and line that hold the bad one" fails once the spelling fills `pcrec_error.msg` (256 bytes). A missing line 20 deep prints whole; 30 deep loses the reason ("names no reada"); 40 deep prints neither file name nor line number. The same follows from a long `lib "kkk..."` value (300 bytes: the file and line stay, the reason is lost). INTRODUCED as a refusal; the growth and the 256-byte cut are older.
General form: resolve a library's own lines beside a normalized directory (the real directory of the path as spelled, which `file_key` already computes) and keep the spelling for messages only. This also removes the third factor in ADVERSARY-2.

### ADVERSARY-2 CONFIRMED: the closure walk is cubic on mutual links, and quadratic in memory on flat ones; the first is far better than BASE
Severity speed; effort medium; src/parse/rxt_source.c `closure_walk`, `file_key`, `closure_real`.
Bound read from the code: a file is parsed once per (real file, directory of a link to it), so at most F*(1+D) parses, D the directories holding links; each parse walks its own `lib` lines, so up to Lines*(1+D) edges, each kept, each costing a resolve, an `lstat` and (per new spelling) a `realpath` whose cost is the spelling's length P (up to PATH_MAX).
(a) Mutual (t6 `Bn`): one file with n lines `lib "../d<i>/l.rxt"`, n links to it. CPU, SUBJECT: n=25 0.21 s, 50 0.68 s, 100 3.64 s, 200 20.5 s, from 21 KB of input; edges n*n+1. From 50 to 200 that is about 5.5x per doubling: n^2 edges times a path of length n. n=400 not finished in the time I gave it.
BASE on the same shape does not end: n=2 (392 bytes) is killed at 90 s and 1.5 GB, n=3 at 90 s and 2.1 GB (no named block in the file). The subject takes 0.1 s. A real improvement the branch may claim.
(b) Flat (t3 `A`): an index file with K lines naming K links to one file of L lines `lib "../leaf.rxt"`. K=L:
| n | edges | BASE cpu | SUBJECT cpu |
|---|---|---|---|
| 250 | 62,751 | 0.40 | 0.48 |
| 500 | 250,501 | 1.02 | 1.42 |
| 1000 | 1,001,001 | 3.57 | 5.36 |
| 2000 | 4,002,001 | 12.71 | 18.38 |
Peak memory is 3.1 GB at n=2000 from 103 KB of input (the high-water mark over both trees; I did not split them). Same order as BASE, SUBJECT 1.4-1.5x its CPU at n >= 500. Each linked spelling also re-parses the whole file: K=200 links to a 1 MB file, 1.55 s against BASE 1.64 s.
What is new: with a named block in the linked file BASE refused at the second reading (0.14 s, "'u' dup"); SUBJECT runs the whole walk (5.29 s at n=1000).

### ADVERSARY-3 CONFIRMED: the new spec words are false for `--include-block`
Severity doc; effort trivial; docs/spec/rxt_format.md 1.1 `lib` row. INTRODUCED by the wording: "when a target is built" became "when the file is read for a build", and 1.1.1 par. 2 of the same file defines "read for a build" as including `--include-block`.
`pcrec --include-block f.rxt:2 e.rxt -o o.c`, `e.rxt` holding `include "f.rxt"` and `lib "gone.rxt"` (missing): rc 0 and an artifact, BASE and SUBJECT alike. The normal build of the same entry refuses. No code is let in: a block reached by `include` cannot call a library name through this route.
Neighbour, PRE-EXISTING: a wrong pin on the entry's `lib` line also passes there (rc 0, both trees), which 1.1.1 par. 2 says is verified; cli.md 1.23 says only the INCLUDE closure's pins are. The two specs disagree; cli.md matches the code.

### ADVERSARY-4 CONFIRMED: raw control bytes from a library's `lib` line now reach the terminal through the new refusals
Severity security (low); effort small; `closure_walk`'s two refusals ("names no readable file", "is a STORE reference"), printed by cli/main.c `cli_err`.
A library whose line is `lib "<CR>pcrec: e.rxt:1: all good<ESC>[K"` prints those bytes as they are, so a terminal overwrites the real file:line with text the library chose. BASE passed that line over and printed nothing from it. The CLASS is older: a library's parse error echoes its bytes raw in BASE too (`lib "b" <ESC>[31mno`). Not caused by dropping the prefix render, which only ever replaced the placeholder.
General form: escape at the one place the message is composed (`rxt_fail`) or printed (`cli_err`), as code-header echoes already do (`\xNN`).

### ADVERSARY-5 CONFIRMED: K247 survives where real paths cannot be had
Severity answer (false refusal), rare; effort small; `reach_real`'s fallback, used by `closure_real`/`file_key`. LEFT, on a bug the branch claims to fix.
Working directory below a directory with mode 000, relative names: `lib "./a.rxt"` + `lib "a.rxt"` gives "'dd' dup: ./a.rxt:2", and the self-naming `lib "s/../sd.rxt"` the same, in BASE and SUBJECT alike. The key falls back to the spelling. It fails closed. Either key on device+inode there, or say so in the spec sentence.

### ADVERSARY-6 SUSPECTED: the second reading of a linked file parses new bytes
Severity maintenance; `closure_walk` calls `parse_entry` again for a second `file_key` of a real path already read. If the file changes in between, its definitions come from the first bytes and its `lib` lines from the second. By reading, no pin or gate is passed: each edge's pin is compared with the digest of the bytes that edge's own parse saw. Not raced. Confirm by swapping the file between the two opens.
Unlock: reuse the first parse's rows and only resolve its lines beside the link. One read per real file, no window, and the K*size re-parse in ADVERSARY-2 goes. Its `include` lines resolve beside the link too, so they need the same treatment.


## PROBED-AND-HELD

Trust boundary: 20 layouts on both trees (t2.py), none let code past a pin or the gate:
- code library pinned directly and unpinned through a link in another directory, in both orders; the same through `./`: refused, and the refusal names the unpinned line. Both lines pinned: builds.
- wrong pin on the first or the second spelling (link, directory link): refused at that line, with the right digest.
- second reading brings an unpinned line to code beside the link: refused at `s/l.rxt:1`; a pinned line that resolves beside the link to other bytes: pin mismatch or a duplicate name, never silently used. An `include` line under the link: same.
- an unpinned library that links back to the ENTRY so the entry's own lines resolve in the library's directory: pinned line, mismatch; unpinned line, code refused. The real-path equality with the root gives no "local" trust to anything else.
- `--list-callouts` shows the linked second line as the unpinned chain.
- by reading: every line reaches `reach_add` whether or not the file was read before, and each link reading adds its own `include` edges.
Placeholder: a directory named 0x01 `q` now prints as spelled in the gate's refusal and in the new `lib` refusal (BASE prints `rx`).
Contract (t1, t4): missing target at depth 2 and 3 (right file and line), store reference in a library, dangling link, directory, FIFO and /dev/zero in place of a library (no hang), link cycle at depth 1 and 2, mode 000 file, empty reference, `--lib-path` used from a library, own directory first; `./`, detour, link chain and directory link are one library; library naming the entry; entry that is itself a link; relative entry path; `/dev/stdin` redirected from a file (lines resolve in /dev, as BASE); `--list-source` opens no library. /proc/self/environ and /proc/self/exe are refused as in BASE.
Not covered: hard links (two hard-linked names are two files, by reading; the spec sentence does not list them), macOS case-insensitive names, a piped stdin, the analyzer half.
Compiles used: about 200. No plant made. STATUS read last.


## End
CRITIC COMPLETE


# K287 critic (general form), diff c51bc6c0a..31ba95571

No live leak found at a converted site. The findings are census gaps and edge behaviour.
Plants: /var/tmp/pcrec-pcrec/scratch/crit-k287-tmp/{p1..p7,q1..q5,sym,s5}, run as
`python3 -I <worktree>/tests/lib/scan_bare_tmp.py <plantdir> /dev/null`.

## Findings

F1. tests/core/alloc_check.c:280, tests/possessify/possdiff_driver.c:153 - C tmpfile() writes under /tmp whatever
TMPDIR says (glibc). CONFIRMED: TMPDIR=<scratch> ./t -> "tmpfile -> /tmp/#1509641 (deleted)".
Pre-existing; unnamed, deleted files; the census reads no C. Low. PLAN (two sites: mkstemp under $TMPDIR).

F2. tests/lib/scan_bare_tmp.py (sh_sites, last branches) - a RELATIVE template passes in a rooted file and writes
in the cwd: `mktemp -d tmp.XXXXXX`, `mktemp -d ./x.XXXXXX`. CONFIRMED (p1, p2: rc=0). Also `mktemp -d --suffix .x`
(no template; the suffix argument is read as one) rc=0 (p3). The header's rule is "a literal path outside /tmp".
No instance seen in the tree. Low-medium. PLAN.

F3. scan_bare_tmp.py code() - a trailing comment holding a quote is kept, so a bare call with no closing paren or
separator reads the comment words as its template: `mktemp -d   # it's mine` in a rooted file -> rc=0 (p4).
CONFIRMED. The shape is rare. Low. PLAN (or FIX-NOW: drop words from the first `#` word in sh_sites).

F4. scan_bare_tmp.py hits_py - `dir=base` is accepted whatever base holds: `base=os.environ.get("TMPDIR")`,
`tempfile.mkdtemp(dir=base)` unrooted -> rc=0 (q4). CONFIRMED. Unset TMPDIR gives /tmp. Not in the BLIND SPOTS
list. Pre-existing rule. Low. DOC.

F5. scan_bare_tmp.py DIRNAME_REL - it resolves only `.../tmpdir.sh`, so a wrong `../` depth to the NEW
keep_tmpdir.sh is not flagged: `. "$(dirname "$0")/../nowhere/keep_tmpdir.sh"` counts as rooting, rc=0 (q1).
CONFIRMED. Today's 12 callers use $ROOT-style paths, which are not resolved either way. Low.
FIX-NOW (`(?:keep_)?tmpdir\.sh`, plus one drill plant).

F6. tests/lib/keep_tmpdir.sh:7-10 against pcrec_tmproot.py - the shell compares strings, python compares
realpaths. CONFIRMED (sym/k.sh): root via symlink + caller realpath -> shell replaces it with the root, python
keeps it; PCREC_TMPDIR with a trailing slash + caller <root>w -> replaced; a link under the root pointing to /tmp
-> shell keeps it (files land in /tmp). The first two stay inside the root (the wrapper's private dir is merely not
used); mech builds $work from the same string, so it is not hit. Empty PCREC_TMPDIR holds (default root).
Low. PLAN (or NOTED).

F7. memfn/tests/run_g2.sh:37,292-293 (and the other runners that gained keep_tmpdir.sh) - behaviour change: an
explicit TMPDIR outside the root is now silently replaced (the documented `TMPDIR=$PWD/.scratch/tmp ... run_g2.sh`
of memfn/tests/G2M*_REPORT.md; --keep output moves). Intended by the mandate; PCREC_TMPDIR is the override.
But line 293's `: "${TMPDIR:?...}"` is now dead and the header still says "under $TMPDIR". CONFIRMED by reading
plus sym/k.sh. Low. DOC.

F8. docs/testing.md, the edited sentence: "sources it itself (one that a wrapper ... keeps it) (`. .../scripts/tmpdir.sh`)"
- the example now reads as keep_tmpdir's. CONFIRMED (diff). Cosmetic. DOC.

F9. Census limits, all CONFIRMED rc=0, all low, NOTED: rooting line inside a here-document counts (q2); a workflow
`mktemp -d "$TMPDIR/x"` passes although make does not root workflows (q3; unset TMPDIR gives /x.XXX, a loud error);
`command mktemp` / `"$TIMEOUT_BIN" 5 mktemp` (p6, p7; documented). False refusal: `echo "usage (mktemp -d) ..."`
is a hit (q5). studies/linktest_probe/resolve_pcre2.sh:27 still has a bare `mktemp -d` (studies/ is out of scope
of the census and never run by make).

## PROBED-AND-HELD
- Every converted shell script roots TMPDIR at top level before its first use; the two exceptions are sound
  (run_g2_pctx.sh:84-86, same `if` block; resolve_pcre2.sh:83, same subshell).
- monitor_preflight's `$TMPDIR` inside the chk string: the script sources tmpdir.sh at line 20.
- All callers of keep_tmpdir.sh are `#!/usr/bin/env bash` (BASH_SOURCE works); none is run with `sh`.
- No `env -i/-u` or `unset` of TMPDIR ahead of a converted site; no hard-coded /tmp redirect, `tee`, `sort -T`
  target in tests/ scripts/ memfn/ outside comments.
- Kept TMPDIR: each run still makes its own uniquely named directory and traps only that; no new sharing.
- `..` in a caller TMPDIR is refused.
- S6125: planted bare call in a copy of tests/harness/run.sh -> census rc=1 "bare mktemp" (anchor occurs once).
- S6126: mutant scanner (`if False:`) passes that plant and the real tree (3549 files, rc=0), so only the section-8
  "bare after rooting" drill can see it, as its header says. Both rows are in cloud_mech_shards.tsv.
- Not run: any make target or suite; nothing verified on a Mac.

FINDINGS COMPLETE

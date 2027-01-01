#!/usr/bin/env python3
"""tests/memfn/simd_guarded_check.py -- [MEMFN] RQ-3's check (D155 item 9 +
addendum 2; docs/spec/match_api.md §6.3 `<PREFIX>_SIMD_GUARDED_BYTES` (§6.3.10¶8),
docs/spec/limits.md "Size limits and SIMD-guarded bytes"). Driven by
tests/memfn/run_simd_guarded.sh, which builds the WITNESS compiler.

TWO COMPILERS over one population (a corpus sample plus named witnesses) at
six fixed argv arms plus one `simd:TARGET` arm per CPU target with a family
(R-13 and [XARCH-DEV] U3: the real SIMD rows, at every target the kit lists,
read from the binary's own `--list-cpu-targets`, so the arms are the same on
every host: generating for a target needs no compile for it):

  PLAIN    the tree's build/pcrec. Every compiled artifact carries exactly
           one `<UP>_SIMD_GUARDED_BYTES` line, and its value is at most the
           sum, over the rendered SIMD sites, of each row's own bound
           (D155 addendum 2: a check in place of an aggregate budget). The
           rendered sites are `<UP>_MEMFN_FORMS`' tokens, each bound read
           from tests/memfn/simd_bounds.tsv; a token with no declared bound
           FAILS (UNDECLARED), and so does a declared row no artifact reads
           (a bound nothing reaches would pass any value, review
           2026-11-08-r5-xarch X-4). An artifact for a SIMD target (its
           `<UP>_TARGETS` names a family) adds the `target-text` row: the
           kit's family guard and region, guarded whatever the forms
           (unit U3). At the default every value is 0.
  WITNESS  the same tree built with -DPCREC_SIMD_WITNESS: a synthetic guarded
           block written through the sink's simd_open/simd_close at file
           scope (both engines) and at the start of the VM program (the
           knee's buffer). It makes the check non-vacuous two ways:
           ARITHMETIC  the stamp equals blocks x the block's uncut size, the
                       same under -fno-comments (muted bytes are counted), and
                       is at most blocks x the `rq3-witness` row's bound;
           NEUTRALITY  rc, stderr and the artifact equal PLAIN's with the
                       blocks and the stamp line removed: every decision that
                       reads a length (the knee and VM_PROGRAM_BYTES, the size
                       term and its ladder, the caps and every quoted figure)
                       read the same with the blocks as without them.

The witness's own rendered-site enumeration is its guard line, counted in
the text; a real SIMD row's is MEMFN_FORMS. The two sources are independent
of the stamp, which pcrec's sink counts.

Prints `checks passed: N` / `checks failed: N`; exit 1 on any failure.
"""
import argparse
import concurrent.futures
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TREE = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(TREE, 'scripts'))
import emit_sweep as es  # noqa: E402

GUARD = b'#if defined(PCREC_RQ3_WITNESS_GUARD)'
# [COMPOUND] the artifact's own stamp lines: a compound's .c also carries its
# PARTS' lines under `<prefix>__<role>` (match_api.md §3.7¶1, not contract),
# and an artifact prefix never contains `__` (cli.md §1.6¶2's `parts` row).
STAMP = re.compile(rb'^#define ((?:(?!__)\w)+)_SIMD_GUARDED_BYTES (0x[0-9a-f]{16})ULL$', re.M)
# Every guarded-bytes stamp line, the parts' included: each part measures its
# own witness blocks, so NEUTRALITY strips every such line (the artifact's own
# is STAMP's, the one ARITHMETIC reads).
ANY_STAMP = re.compile(rb'^#define \w+_SIMD_GUARDED_BYTES (0x[0-9a-f]{16})ULL$', re.M)
FORMS = re.compile(rb'^#define (?:(?!__)\w)+_MEMFN_FORMS "([^"\n]*)"$', re.M)
# [XARCH-DEV] U3 the compile's CPU target: `family:members`, family `none`
# for the portable target (whose artifact carries no guard and no region)
TARGETS = re.compile(rb'^#define (?:(?!__)\w)+_TARGETS "([^":\n]*):[^"\n]*"$', re.M)
PROG = re.compile(rb'^#define (?:(?!__)\w)+_VM_PROGRAM_BYTES (\d+)ULL$', re.M)
UNROLL_WHY = re.compile(rb'^#define (?:(?!__)\w)+_UNROLL_K_WHY "([^"\n]*)"$', re.M)

LONG_PREFIX = 'rq3_' + 'p' * 50
ARMS = [
    ('default', []),
    ('vm', ['--engine=vm']),
    ('comments', ['-fcomments']),
    ('nocomments', ['-fno-comments']),
    ('longprefix', ['-p', LONG_PREFIX]),
    ('warn', ['--warn-emit-bytes=1']),   # every compile quotes its two sizes
]
# R-13: the SIMD layer on, so the plain half bounds REAL SIMD rows' bytes and
# the witness half holds neutrality beside them; one arm per target with a
# family (target_arms), so every level and the largest target's text reach
# their bounds. K35: at least this many such arms.
TARGET_ARMS_FLOOR = 2


def target_arms(binary):
    """One `simd:<target>` arm per CPU target with a family, from the
    binary's `--list-cpu-targets` (the kit's rows, docs/spec/cli.md §2.16):
    a `target` row whose family column is set."""
    out = subprocess.run([binary, '--list-cpu-targets'], capture_output=True,
                         check=True).stdout.decode()
    rows = [ln.split('\t') for ln in out.splitlines() if ln and not ln.startswith('#')]
    return [('simd:' + r[1], ['-fmemfn-simd=' + r[1]])
            for r in rows if len(r) > 2 and r[0] == 'target' and r[2]]

# NAMED WITNESSES, each reaching a reader the corpus sample may not: a VM
# artifact below the entry-shape knee (`forward`/`inline`) and one above it,
# the size term's ladder (NEST8, tests/codegen/run_size_term.sh: the ladder
# runs and moves K, so a trial-abort reader that counts the blocks moves it),
# and a DFA artifact. (The `warn` arm makes every compile quote its sizes, the
# caps' figures; the corpus's own refusals are the both-refuse population.)
NAMED = [
    ('knee-below', 'a(b|c)+d'),
    ('knee-above', '(?:(abc)|(def)|(ghi)){1,40}xyz'),
    ('ladder', '((?:(?:(?:[^a]{1,2}|[^a]??|.{0,2}?)+){0,8}(){2,3}){1,2}){2,3}'),
    ('dfa', 'abc[0-9]+def'),
    ('vrun', '(?i)union.*?select'),   # R-13: a vrun FUNC under a `simd:` arm
    # fsfix 3: the SIMD-form population must not ride the every-Nth corpus
    # sample (a 4-file corpus addition shifted it from 6 to 5). Each of these
    # renders a vrun level at every `simd:` arm whose target admits one (its
    # levels, top down, are the target's: `vrun@w16` at the baseline amd64
    # target, `vrun@w32+w16` at the 32-byte one); FLOORS['simd-form-named']
    # counts exactly those cells.
    ('vrun-fixed', '(?i)foobarbaz'),
    ('vrun-gap', '(?i)select.*from'),
    ('vrun-long', '(?i)abcdefghijklmnop'),
    # R-47 U3 [R71-5]: the vector span's w32 level (`span-vector@w32`, row
    # span-vector-w32), so that row has a reader that is not the every-10th
    # corpus sample: D-hors k 16, B 16; it renders at the 32-byte target only
    ('vspan', '[0-9a-f]{17}'),
    # NEON V N2 (neon_v.md §8.3): the vector span's arm64 level (`span-vector@q16`,
    # row span-vector-q16) by a witness of its own: R7w k 31 at q16 (B 16, two
    # blocks), so that row has a reader that is not the sample. It renders at
    # armv8-a (q16) and at the 32-byte target (w32); `vspan` above renders at
    # armv8-a too
    ('vspan-q16', '\\d{32}'),
]

# LEVER WITNESSES (lane mfind fix 1): a row the default picks nowhere (the
# inline one-member finder, rows `mfind-w16`/`mfind-w32`, reached only by the
# test-only lever `mfind`) is read through the PROBE binary `pcrec-harness`
# (next to each compiler) with its lever spelled in the arm, over a named
# pattern that renders it at the `simd:` targets below; the rows then meet
# their bounds exactly as a picked row does. When a table picks the row, its
# bound is also read by the ordinary arms and this witness stays as the
# lever's own control.
LEVER_ARMS = [('lever:mfind@' + t, ['--harness=mfind', '-fmemfn-simd=' + t])
              for t in ('x86-64', 'x86-64-v3')]
LEVER_NAMED = [('mfind', 'foo.*bar'),
               # review 2026-11-15 r2 F1 (lane mfindfix2): LONG verify chains, the widest
               # text the row's chain renders on pcrec's own sites (a 12-position table
               # chain; the pre-check run part's 28 tableless sets). Before the cap they
               # stamped 4,089 / 2,335 at x86-64 (bound 1,400 + 700); now the row's fit
               # test declines them and the SWAR body stays alone ('lever-capped')
               ('mfind-long-tbl', 'a.*\\x7f[acegikmoqsuwy]{12}'),
               # 28 -> 32 sets at the merge of main fff636eda ([COVER-CAP] stage 1, abi 108) with
               # the kit's mfind instrument: from there a run of 28..31 tableless sets is taken by the
               # inline cover finder (rx_mf1_*, memchr + inline verify) before the kit's row is asked,
               # so the witness stopped reaching the fit test ('lever-capped' 2 of 4); 32 sets reach it
               # again (measured: 12..31 inline, 32/40/64 SWAR body alone; same at x86-64-v3)
               ('mfind-long-run', 'b' + '[0-35-7]' * 32)]
LEVER_PROBE = 'pcrec-harness'

# K35 FLOORS, literal: each population a reader needs, counted over the run.
# PER_SAMPLE names a floor counted over the 1-in-10 corpus sample alone; a thinner
# --every scales it (the mech arm's 1-in-40 was red on every tree without it, K225).
PER_SAMPLE = ('scaffold-copy', 'simd-form')    # simd-form's control that no sample moves: 'simd-form-named'
FLOORS = {
    'compiled': 600,        # PLAIN artifacts checked
    'vm': 200,              # artifacts carrying VM_PROGRAM_BYTES (the knee)
    'dfa': 100,             # artifacts with one block only (no VM program)
    'two-blocks': 200,      # WITNESS artifacts with the VM program's block
    'ladder-moved': 1,      # UNROLL_K_WHY "size-model" (the ladder ran)
    'refused': 1,           # both sides refused alike, stderr included
    'simd-form': 16,        # R-13: artifacts whose MEMFN_FORMS names a SIMD row (simd arm; 6 measured;
                            # 3 at D172 S3, the fixed-width caseless runs became `cover`; 6 again at
                            # code review r1 C1, their window search's stop PAIR with its SIMD rows;
                            # 5 at R-30 over main 1f5574fac (job 697: a whole run's window search no
                            # longer asked); 8 measured on the merge of main 5c60e118c with R-30
                            # (lane r30bfix, 2026-10-31; the named 4 unmoved); pinned AT the measure)
                            # 18 at lane u3crit (2026-11-08): one `simd:` arm per listed target, two
                            # of the three rendering levels (the sample's cells counted at both)
                            # 16 at lane sae2mt (2026-11-09): tests/litscan/spanarms.rxt (+64 blocks) shifts the
                            # every-10th sample; the branch-point compiler (E1's parent) counts 16 too, so it is
                            # corpus drift, not a rule move; pinned AT the measure
    'simd-form-named': 9,    # fsfix 3: the NAMED witnesses alone that render a SIMD row (4 of 4 at each
                             # level-rendering `simd:` arm, 2 arms since lane u3crit); 9 at R-47 U3
                             # (lane bsu3): `vspan` renders at the 32-byte target alone (x86-64 admits no w32);
                             # the sample-independent control, so 'simd-form' above can drift with the corpus
    'named-vspan-w32': 1,    # r76 CHECKS-3: the NAMED `vspan` witness itself reads the row span-vector-w32 (at
                             # the 32-byte target alone); the total above is kind-blind, so another witness
                             # gaining a form could hide a V loss there. R71-5's reader that is not the sample
    'named-vspan-q16': 1,    # NEON V N2: the NAMED `vspan-q16` witness itself reads the row span-vector-q16
                             # (at armv8-a alone), the arm64 twin of 'named-vspan-w32' (literal, 1 of 1)
    'simd-form-lever': 2,    # lane mfind fix 1: the lever witnesses that render a SIMD row (2 of 2 measured:
                             # one per level-rendering target in LEVER_ARMS)
    'lever-capped': 4,       # lane mfindfix2 (r2 F1): lever witnesses whose helper the row's fit test
                             # declined (MEMFN_FORMS none AND the fn-mfind body present, r5 CHECKS-3): the two long-chain
                             # witnesses at both LEVER_ARMS, 4 of 4 measured
    'scaffold-copy': 200,    # [iterpin] witness artifacts whose VM program block sits in the scaffold copy (the ladder named witness; more measured)
}


def strip_blocks(text):
    """The artifact with every witness block (guard line through its
    `#endif`) and the stamp line removed; also the block count, the bytes of
    the first block, and how many of those blocks sit inside the scaffold copy
    `<prefix>__match_notempty` ([FINDALL-NEXT]: the anchored matcher's text
    written again under the scaffold bracket, so its inner block is SCAFFOLD
    bytes, not the CPU-guarded bytes the stamp counts -- iterfix2 f298d084e)."""
    out, n, first, cur, inside = [], 0, None, [], False
    ncopy, in_copy = 0, False
    for ln in text.split(b'\n'):
        if inside:
            cur.append(ln)
            if ln == b'#endif':
                inside = False
                if first is None:
                    first = len(b'\n'.join(cur)) + 1
            continue
        if not in_copy and b'__match_notempty(' in ln and not ln.endswith(b';') \
                and not ln.startswith((b' ', b'#', b'/')):
            in_copy = True
        elif in_copy and ln == b'}':
            in_copy = False
        if ln == GUARD:
            inside, n, cur = True, n + 1, [ln]
            if in_copy:
                ncopy += 1
            continue
        if STAMP.match(ln) or ANY_STAMP.match(ln):
            continue
        out.append(ln)
    return b'\n'.join(out), n, first, ncopy


def compile_one(binary, pattern, argv_arm, timeout):
    argv = [binary, '--features', 'all']
    if '-p' not in argv_arm:
        argv += ['-p', 'rx']
    argv += argv_arm + ['-o', '-'] + es._pattern_argv(binary, pattern)
    return es.run(argv, timeout)


def load_bounds(path):
    bounds = {}
    with open(path) as f:
        for ln in f:
            ln = ln.strip()
            if not ln or ln.startswith('#'):
                continue
            form, b = ln.split('\t')
            bounds[form] = int(b)
    return bounds


# The rows of a form with no MEMFN_FORMS token (walk_vector.md §6, r396
# READY-U1-6): listed by name, their count a floor of its own.
UNROUTED = ('vany-w16', 'vany-w32')
UNROUTED_FLOOR = 2
PINNED_FLOOR = 9   # + the walk's three rows (R-64 U3: walk-vector-w32/w16/q16)


def formlv_rows(path, bad, ids=None):
    """(name, guarded_max) of every MF_FORMLV row of formlevels.def: its
    cells split at top-level commas (MF_NAMES(...) cells and comments kept
    whole), the 2nd cell the name string, the 10th the guarded_max literal.
    A row line outside that shape is a failure, never skipped. A row is
    found at any indent, as the preprocessor compiles it (r391 CHECKS-4).
    `ids`, a list, gets each row's id (its 1st cell) in table order."""
    src = re.sub(r'/\*.*?\*/', ' ', open(path).read(), flags=re.S)
    out = []
    for m in re.finditer(r'^\s*MF_FORMLV\(', src, re.M):
        i, depth, cells, cur = m.end(), 1, [], ''
        while i < len(src) and depth:
            c = src[i]
            if c == '(':
                depth += 1
            elif c == ')':
                depth -= 1
                if not depth:
                    break
            if c == ',' and depth == 1:
                cells.append(cur.strip())
                cur = ''
            else:
                cur += c
            i += 1
        cells.append(cur.strip())
        nm = re.fullmatch(r'"([\w-]+)"', cells[1]) if len(cells) == 18 else None
        if not nm or not re.fullmatch(r'\d+', cells[9]):
            bad('formlevels.def: a row outside the 18-cell shape: %s' % ' '.join(cells)[:120])
            continue
        out.append((nm.group(1), int(cells[9])))
        if ids is not None:
            ids.append(cells[0])
    return out


# The files that compile the table itself (its index and its array), not
# walkers of it.
FORMLV_HOMES = ('levels.c',)


def formlv_walkers(srcdir, ids):
    """{id: [the memfn/src .c files naming FLV_<id>, comments stripped]},
    FORMLV_HOMES aside. A member names its rows by index in its walker's file
    (walk_vector.md §3.2 H2: ofsskip.c's fn_rows, window_vform.c's v_rows,
    vany.c's vany_rows), so a FILE is the unit counted: two walkers in one
    file would read as one (what this census cannot see)."""
    names = {i: [] for i in ids}
    for f in sorted(os.listdir(srcdir)):
        if not f.endswith('.c') or f in FORMLV_HOMES:
            continue
        txt = re.sub(r'/\*.*?\*/', ' ', open(os.path.join(srcdir, f)).read(), flags=re.S)
        txt = re.sub(r'//[^\n]*', ' ', txt)
        for i in ids:
            if re.search(r'\bFLV_%s\b' % re.escape(i), txt):
                names[i].append(f)
    return names


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--plain', required=True)
    ap.add_argument('--witness', required=True)
    ap.add_argument('--every', type=int, default=10)
    ap.add_argument('--jobs', type=int, default=8)
    ap.add_argument('--timeout', type=int, default=120)
    a = ap.parse_args()

    bounds = load_bounds(os.path.join(HERE, 'simd_bounds.tsv'))
    passed, failed = [0], []

    def ok(msg):
        passed[0] += 1
        print('PASS: ' + msg)

    def bad(msg):
        failed.append(msg)
        print('FAIL: ' + msg)

    if 'target-text' not in bounds:
        bad('simd_bounds.tsv declares no `target-text` bound')
    if 'rq3-witness' not in bounds:
        bad('simd_bounds.tsv declares no `rq3-witness` bound')
        bounds['rq3-witness'] = 0

    # THE KIT'S DECLARATION PINNED (review 2026-11-15 r2 F1; walk_vector.md
    # §6, r396 READY-U1-6): every row of the ONE (form, level) table,
    # memfn/src/formlevels.def, has its guarded_max (the row's 10th cell)
    # equal to its row here, and each SIMD row here names a table row. A row
    # of a form with no MEMFN_FORMS token is listed BY NAME as UNROUTED
    # (counted floor UNROUTED_FLOOR, guarded_max 0, no row here): so no row
    # is uncounted (K35), and an UNROUTED row whose form gains a token is
    # already red as UNDECLARED below until it has a pin.
    ids = []
    rows = formlv_rows(os.path.join(TREE, 'memfn', 'src', 'formlevels.def'), bad, ids)
    # EVERY ROW IS WALKED (r391 STRUCT-1): each FLV row is named by exactly
    # one walker's file, so a row the table gains and no walker names (dead:
    # nothing walks it) is red here, as is a row two members walk.
    for i, files in formlv_walkers(os.path.join(TREE, 'memfn', 'src'), ids).items():
        if len(files) != 1:
            bad('formlevels.def: row FLV_%s is named by %d walker file(s) %s (exactly 1: '
                'a member names its rows by index)' % (i, len(files), ' '.join(files) or '-'))
        else:
            ok('kit row walked: FLV_%s by %s' % (i, files[0]))
    pinned = [r for r in rows if r[0] not in UNROUTED]
    if len(pinned) < PINNED_FLOOR:
        bad('formlevels.def: %d pinned rows (floor %d: vrun-w16/w32, mfind-w16/w32, '
            'span-vector-w32/q16, walk-vector-w32/w16/q16)' % (len(pinned), PINNED_FLOOR))
    unrouted = [r for r in rows if r[0] in UNROUTED]
    if len(unrouted) != UNROUTED_FLOOR:
        bad('formlevels.def: %d of the %d UNROUTED rows %s found'
            % (len(unrouted), UNROUTED_FLOOR, ', '.join(sorted(UNROUTED))))
    for name, gmax in unrouted:
        if gmax != 0 or name in bounds:
            bad('formlevels.def: UNROUTED row %s declares guarded_max %d / a simd_bounds.tsv row %s '
                '(an UNROUTED row declares 0 and has no pin)' % (name, gmax, bounds.get(name)))
        else:
            ok('kit row UNROUTED: %s' % name)
    for name, gmax in pinned:
        if bounds.get(name) != gmax:
            bad('formlevels.def: %s guarded_max %d != simd_bounds.tsv %s' % (name, gmax, bounds.get(name)))
        else:
            ok('kit guarded_max pinned: %s %d' % (name, gmax))
    for row in bounds:
        if row.startswith(('vrun-', 'mfind-', 'span-vector-')) and row not in dict(rows):
            bad('simd_bounds.tsv row %s names no formlevels.def row' % row)

    arms = ARMS + target_arms(a.plain)
    if len(arms) - len(ARMS) < TARGET_ARMS_FLOOR:
        bad('--list-cpu-targets gave %d targets with a family (floor %d)'
            % (len(arms) - len(ARMS), TARGET_ARMS_FLOOR))

    corpus = es.enumerate_corpus(a.plain, TREE, 30)
    sample = [('%s:%s' % (f, k), p) for i, (f, k, p) in enumerate(corpus)
              if i % a.every == 0]
    pop = [('named:' + n, p) for n, p in NAMED] + sample
    print('== RQ-3 guarded-bytes check: %d corpus rows, %d sampled, %d named, %d arms =='
          % (len(corpus), len(sample), len(NAMED), len(arms)))

    jobs = [(key, pat, arm, argv, False) for key, pat in pop for arm, argv in arms]
    jobs += [('named:' + n, pat, arm, argv, True)
             for n, pat in LEVER_NAMED for arm, argv in LEVER_ARMS]

    def probe(binary):
        return os.path.join(os.path.dirname(os.path.abspath(binary)), LEVER_PROBE)

    def one(job):
        key, pat, arm, argv, lever = job
        pbin, wbin = (probe(a.plain), probe(a.witness)) if lever else (a.plain, a.witness)
        if lever and not (os.path.exists(pbin) and os.path.exists(wbin)):
            return {'key': key, 'arm': arm, 'counts': [], 'rows': set(),
                    'issues': ['lever witness: no %s beside the compilers' % LEVER_PROBE]}
        pr = compile_one(pbin, pat, argv, a.timeout)
        wr = compile_one(wbin, pat, argv, a.timeout)
        rec = {'key': key, 'arm': arm, 'issues': [], 'counts': [], 'rows': set()}
        prc, pout, perr = pr
        wrc, wout, werr = wr
        if prc is None or wrc is None:
            rec['issues'].append('timeout (plain rc %s, witness rc %s)' % (prc, wrc))
            return rec
        if prc != wrc:
            rec['issues'].append('rc differs: plain %d, witness %d (%s)'
                                 % (prc, wrc, werr.decode(errors='replace')[:160].strip()))
            return rec
        if perr != werr:
            rec['issues'].append('stderr differs: %r vs %r' % (perr[:120], werr[:120]))
        if prc != 0:
            rec['counts'].append('refused')
            return rec
        rec['counts'].append('compiled')
        # PLAIN: one stamp line, value <= the declared bounds of its forms.
        st = STAMP.findall(pout)
        fm = FORMS.findall(pout)
        if len(st) != 1 or len(fm) != 1:
            rec['issues'].append('plain carries %d stamp / %d MEMFN_FORMS lines' % (len(st), len(fm)))
            return rec
        v = int(st[0][1], 16)
        sites = [] if fm[0] == b'none' else fm[0].decode().split(',')
        total = 0
        for site in sites:
            # `FORM@L1+L2`: one row per rendered level, `FORM-Lk` (R-13)
            form, _, levels = site.partition('@')
            for row in (['%s-%s' % (form, lv) for lv in levels.split('+')] if levels else [form]):
                if row not in bounds:
                    rec['issues'].append('MEMFN_FORMS token %r: row %r has no declared bound (UNDECLARED)'
                                         % (site, row))
                total += bounds.get(row, 0)
                rec['rows'].add(row)
        tg = TARGETS.findall(pout)
        if len(tg) != 1:
            rec['issues'].append('plain carries %d TARGETS lines' % len(tg))
            return rec
        if tg[0] != b'none':
            total += bounds.get('target-text', 0)
            rec['rows'].add('target-text')
            rec['counts'].append('simd-target')
        elif v:
            rec['issues'].append('plain stamp %d on a portable-target artifact (no guard, no region)' % v)
        if v > total:
            rec['issues'].append('plain stamp %d exceeds the sum of its rows\' bounds %d' % (v, total))
        # r5 CHECKS-3: capped = the fit test DECLINED: the SWAR body is the
        # fn-mfind body (`memcpy(&w, subject`) and no level helper rendered; a
        # lever that never reached the row, or no lever at all, has no such body
        if lever and not sites and b'memcpy(&w, subject' in pout:
            rec['counts'].append('lever-capped')
        if sites:
            if lever:
                rec['counts'].append('simd-form-lever')
            else:
                rec['counts'].append('simd-form')
                if rec['key'].startswith('named:'):
                    rec['counts'].append('simd-form-named')
                if rec['key'] == 'named:vspan' and 'span-vector-w32' in rec['rows']:
                    rec['counts'].append('named-vspan-w32')
                if rec['key'] == 'named:vspan-q16' and 'span-vector-q16' in rec['rows']:
                    rec['counts'].append('named-vspan-q16')
        if PROG.search(pout):
            rec['counts'].append('vm')
        why = UNROLL_WHY.search(pout)
        if why and why.group(1) == b'size-model':
            rec['counts'].append('ladder-moved')
        # WITNESS: arithmetic, then neutrality.
        sw = STAMP.findall(wout)
        if len(sw) != 1:
            rec['issues'].append('witness carries %d stamp lines' % len(sw))
            return rec
        vw = int(sw[0][1], 16) - v   # the witness blocks' share: a real SIMD
                                      # row's bytes (the `simd` arm) are both builds'
        wstrip, nblk, _, ncopy = strip_blocks(wout)
        pstrip, pblk, _, _ = strip_blocks(pout)
        if pblk:
            rec['issues'].append('plain artifact carries %d witness blocks' % pblk)
        if nblk == 0:
            rec['issues'].append('witness artifact carries no block')
        rec['counts'].append('two-blocks' if nblk >= 2 else 'dfa')
        # The stamp counts the blocks OUTSIDE the scaffold copy; the copy's
        # inner block is scaffold bytes (read by no decision, and the
        # NEUTRALITY comparison below still strips it). A copy that holds more
        # than one block, or one that is not accounted for, breaks the multiple.
        if ncopy:
            rec['counts'].append('scaffold-copy')
        nblk -= ncopy
        if nblk <= 0:
            rec['issues'].append('every witness block sits in the scaffold copy: nothing the stamp counts')
            return rec
        rec['vw'], rec['nblk'] = vw, nblk
        if vw > nblk * bounds['rq3-witness']:
            rec['issues'].append('witness stamp %d exceeds %d blocks x bound %d'
                                 % (vw, nblk, bounds['rq3-witness']))
        if wstrip != pstrip:
            rec['issues'].append('NEUTRALITY: the artifact moved under the guarded blocks: '
                                 + es.first_diff_hunk(pstrip, wstrip)[:400])
        return rec

    counts = {}
    per_block = {}
    rows_read = {'rq3-witness'}   # the witness half's own row, read by ARITHMETIC
    with concurrent.futures.ThreadPoolExecutor(a.jobs) as ex:
        for rec in ex.map(one, jobs):
            for c in rec['counts']:
                counts[c] = counts.get(c, 0) + 1
            rows_read |= rec['rows']
            for i in rec['issues']:
                bad('%s [%s]: %s' % (rec['key'], rec['arm'], i))
            if 'vw' in rec and rec['nblk']:
                per_block.setdefault(rec['arm'], set()).add(
                    (rec['vw'] // rec['nblk'], rec['vw'] % rec['nblk']))

    # ARITHMETIC: one uncut block size, the same in every arm (comments on or
    # off, any prefix), and every stamp an exact multiple of it.
    sizes = set()
    for arm, s in per_block.items():
        for q, r in s:
            if r:
                bad('arithmetic [%s]: a stamp is not a multiple of its block count' % arm)
            sizes.add(q)
    if len(sizes) == 1:
        ok('arithmetic: every witness stamp is blocks x %d bytes, in every arm '
           '(comments on/off, prefix rx/long)' % next(iter(sizes)))
        if next(iter(sizes)) <= bounds['rq3-witness']:
            ok('arithmetic: the block (%d) is within the rq3-witness bound (%d)'
               % (next(iter(sizes)), bounds['rq3-witness']))
        else:
            bad('arithmetic: the block (%d) exceeds the rq3-witness bound (%d)'
                % (next(iter(sizes)), bounds['rq3-witness']))
    else:
        bad('arithmetic: the uncut block size differs across artifacts/arms: %s'
            % sorted(sizes)[:8])

    unread = sorted(set(bounds) - rows_read)
    if unread:
        bad('simd_bounds.tsv rows no artifact read (a bound nothing reaches): %s'
            % ', '.join(unread))
    else:
        ok('every simd_bounds.tsv row is read by some artifact (%d rows)' % len(bounds))
    for k, floor in FLOORS.items():
        if k in PER_SAMPLE and a.every > 10:
            floor = floor * 10 // a.every
        n = counts.get(k, 0)
        if n >= floor:
            ok('population %s: %d (floor %d)' % (k, n, floor))
        else:
            bad('population %s: %d below its floor %d (a reader this check needs is unreached)'
                % (k, n, floor))
    if not failed:
        ok('neutrality and the bound hold on all %d (pattern, arm) cells' % len(jobs))
    print('checks passed: %d' % passed[0])
    print('checks failed: %d' % len(failed))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())

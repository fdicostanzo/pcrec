#!/usr/bin/env python3
"""C17, the checked site manifest ([MEMFN], integration.md §R4.3.4).

Usage: site_manifest_check.py ROOT ROW_FLOOR [CC]

ROOT is the tree to check (its src/gen/, src/enc/, src/ and
tests/memfn/{site_manifest,search_vocab}.tsv). ROW_FLOOR is the K35 floor
on the manifest's row count; the caller (run_site_manifest.sh) passes its
own literal, which shares no source with the manifest.

The five failure rules (§R4.3.4):
  1. static half: a function under src/gen/ or src/enc/ spells a vocabulary
     form and no `pending` row names it;
  2. dynamic half: a pcrec function calls mf_define/mf_emit (directly, or
     through one of pcrec's doors, site_census.DOORS) with no
     `delegated` row naming it, counted over a corpus compile pass through a
     traced build (tests/memfn/site_census.py); every `delegated` row must be
     rendered at least once. UNREACHED, loudly (K35, never a pass), while no
     pcrec source calls the kit and no row is `delegated`; its machinery runs
     on a synthetic caller every time (the selftest lines);
  3. a `delegated` row's emitter still spells a form (two spellings of one
     search, D122) -- vacuous while there are no delegated rows, and said so;
  4. a `pending` row's emitter spells nothing: the row is stale. A `preview`
     row (a site whose door is reached ONLY through a harness lever, not yet
     shipped) is accepted iff its door is rendered over the corpus pass's
     harness configs and over NO shipped config (site_census.PASS_CONFIGS,
     config_class): the second half is the honesty check. Its emitters must
     spell no form (rule 3), and it is a listed site for rule 2. Flipping
     `preview` to `delegated` is the step that ships the lever's row.
  5. the `kinds` column against the corpus pass: a kind a site stated over
     the pass that its row does not list, or a listed kind no site stated
     (K35: the column is the population); UNSTATED is no kind;
Plus the manifest's own shape: three-state status (pending, preview, delegated), unique ids, every named
function and companion defined, and the row count at or above the floor.

Prints PASS:/FAIL: lines and the `checks passed:`/`checks failed:` totals
tests/mech scrapes. Exit 1 on any FAIL.
"""

import glob
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../lib")); import pcrec_tmproot  # roots tempfile + TMPDIR under scripts/tmpdir.sh, never /tmp
import os
import re
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from c17_lex import scan  # noqa: E402
import site_census  # noqa: E402
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../lib"))
import list_files  # noqa: E402  (D209 item 4: the EXACT population pins, tests/lib/populations.tsv)

STATUSES = ('delegated', 'pending', 'preview')   # the ruled vocabulary; `preview` (z2build ruling 2)
                                                  # is a site only the harness lever routes
BUDGETS = ('scan', 'loop')
SCAN_DIRS = ('src/gen', 'src/enc')      # [rev4.6] src/enc/ for N7 (Q54)

passed = 0
failed = 0


def ok(msg):
    global passed
    passed += 1
    print('PASS: ' + msg)


def bad(msg):
    global failed
    failed += 1
    print('FAIL: ' + msg)


def read_tsv(path, ncol):
    rows = []
    with open(path, encoding='utf-8') as fh:
        for n, raw in enumerate(fh, 1):
            line = raw.rstrip('\n')
            if not line.strip() or line.startswith('#'):
                continue
            f = line.split('\t')
            if len(f) != ncol:
                bad('%s:%d: %d fields, want %d' % (path, n, len(f), ncol))
                continue
            rows.append((n, f))
    return rows


def rule5(per_kinds, row_kinds):
    """Rule 5: the kinds column against the corpus pass. per_kinds maps a
    site id to the set of kinds its instances stated over the pass
    (site_census.door_kinds: the kind each door call's mf_site stated, keyed
    by its DELEG_SITES row, UNSTATED dropped as no kind). Both directions: an
    observed kind the column does not list, and a listed kind never observed
    (the column is the population)."""
    for site, ks in sorted(row_kinds.items()):
        seen = per_kinds.get(site, set())
        for k in sorted(seen - ks):
            bad('rule 5: %s: a site stated kind %s, which its kinds column does not list' % (site, k))
        for k in sorted(ks - seen):
            bad('rule 5: %s: its kinds column lists %s and no corpus-pass site stated it '
                '(a stale column, or a witness missing from the corpus)' % (site, k))
    if row_kinds:
        ok('rule 5: every kinds column matches the kinds the corpus pass observed')


def rule2(root, cc, deleg_rows, row_kinds, prev_rows):
    """Rule 2, the dynamic half, re-keyed to the kit's API (R4c, Q3): a call to
    mf_define/mf_emit from a pcrec function no `delegated` row names, counted
    over a corpus compile pass. tests/memfn/site_census.py has the mechanism."""
    for good, msg in site_census.selftest(cc):
        (ok if good else bad)(msg)
    callers = site_census.find_callers(root)
    doors = site_census.find_door_callers(root)
    ncalls = sum(sum(c.values()) for c in callers.values())
    listed = set().union(*deleg_rows.values(), *prev_rows.values()) if (deleg_rows or prev_rows) else set()
    if ncalls == 0 and not deleg_rows and not prev_rows:
        print('UNREACHED: rule 2 (dynamic half): no pcrec source under src/ calls mf_define or '
              'mf_emit and no manifest row is `delegated`, so the corpus compile pass has no '
              'site to count -- declared UNREACHED (K35), NOT passed. Kit calls counted: 0. '
              'It goes live at the first migration step\'s REPLACE commit; the census machinery '
              'itself is proven by the selftest lines above.')
        return
    if ncalls == 0:
        bad('rule 2: %d row(s) are `delegated` or `preview` (%s) but no pcrec source under src/ '
            'calls mf_define or mf_emit: the rows delegate to nothing'
            % (len(deleg_rows) + len(prev_rows), ','.join(sorted(set(deleg_rows) | set(prev_rows)))))
        return
    # pcrec's doors (site_census.DOORS): each must still call the kit; its
    # CALLERS are the sites and answer to the row rule like direct callers
    kit_fns = {fn for c in callers.values() for fn in c}
    stale = sorted(set(site_census.DOORS) - kit_fns)
    for d in stale:
        bad('rule 2: door %s (site_census.DOORS) calls neither mf_define nor mf_emit: a stale '
            'door, so its callers would go unattributed' % d)
    sites = [(f, fn, n, 'mf_define/mf_emit') for f, c in sorted(callers.items())
             for fn, n in sorted(c.items()) if fn not in site_census.DOORS]
    sites += [(f, fn, n, 'a door') for f, c in sorted(doors.items())
              for fn, n in sorted(c.items())]
    unlisted = [x for x in sites if x[1] not in listed]
    for f, fn, n, via in unlisted:
        bad('rule 2: %s: %s calls %s %d time(s) and no `delegated` row names it '
            '(an unlisted site)' % (f, fn, via, n))
    print('rule 2: %d kit call(s) in %d function(s) of %d file(s) under src/; %d site '
          'function(s) (%d through the door(s) %s)'
          % (ncalls, sum(len(c) for c in callers.values()), len(callers), len(sites),
             sum(len(c) for c in doors.values()), ','.join(sorted(site_census.DOORS))))
    if unlisted or stale:
        return                      # no point building the traced binary on a known red
    tmp = tempfile.mkdtemp(prefix='c17pass.', dir=os.environ.get('TMPDIR'))
    try:
        exe, why = site_census.build_traced(root, cc, sorted(callers), tmp, sorted(doors))
        if exe is None:
            bad('rule 2 (dynamic half): the traced build failed: %s' % why)
            return
        pats = site_census.corpus_patterns(root)
        okc, per, tags = site_census.run_corpus(exe, pats, tmp)
        print('corpus pass: %d patterns sampled, %d compiled' % (len(pats), okc))
        if okc < site_census.CORPUS_FLOOR:
            bad('rule 2 (dynamic half): only %d compiles in the corpus pass, below its K35 floor '
                'of %d: the census is not a census' % (okc, site_census.CORPUS_FLOOR))
            return
        probs, st = site_census.verdict(per, deleg_rows, preview=prev_rows, tags=tags)
        print('corpus pass: %d site render(s) over %d compiles (%d render at least one site, at '
              'most %d per compile); by function: %s'
              % (st['calls'], st['compiles'], st['withsite'], st['max'],
                 ', '.join('%s %d' % kv for kv in sorted(st['seen'].items()))))
        for p in probs:
            bad(p)
        for row, h in sorted(st['preview'].items()):
            if h['harness'] and not h['shipped']:
                ok('rule 4 (preview): %s was rendered by %d harness-config compile(s) and by no '
                   'shipped-config one' % (row, h['harness']))
        rule5(site_census.door_kinds(per), row_kinds)
        if not probs:
            ok('rule 2 (dynamic half): every function that reached the kit over the corpus pass '
               'is named by a delegated row, and every delegated row was rendered')
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    if len(sys.argv) not in (3, 4):
        print('usage: site_manifest_check.py ROOT ROW_FLOOR [CC]', file=sys.stderr)
        return 2
    root, floor = sys.argv[1], int(sys.argv[2])
    cc = sys.argv[3] if len(sys.argv) > 3 else 'gcc'
    mpath = os.path.join(root, 'tests/memfn/site_manifest.tsv')
    vpath = os.path.join(root, 'tests/memfn/search_vocab.tsv')

    # -- the vocabulary ----------------------------------------------------
    vocab = []
    for n, (cls, lid, rx, _doc) in read_tsv(vpath, 4):
        try:
            vocab.append((cls, lid, re.compile(rx)))
        except re.error as e:
            bad('%s:%d: line %s does not compile: %s' % (vpath, n, lid, e))
    if not vocab:
        bad('the search vocabulary is EMPTY: the static half would see nothing')
    else:
        ok('search vocabulary: %d lines in %d classes'
           % (len(vocab), len({c for c, _, _ in vocab})))

    # -- the emitters ------------------------------------------------------
    files = []
    for d in SCAN_DIRS:
        files += sorted(glob.glob(os.path.join(root, d, '*.c')))
        files += sorted(glob.glob(os.path.join(root, d, '*.h')))
    pm = list_files.mismatch('genenc_ch', len(files))
    if pm:
        bad('the emitters walk: ' + pm)
    defined = set()
    spells = {}         # function -> [(file:line, line-id, excerpt)]
    by_class = {}
    for path in files:
        lits, defs = scan(path)
        defined |= defs
        rel = os.path.relpath(path, root)
        for fn, line, text in lits:
            if fn.startswith('#'):
                continue
            for cls, lid, rx in vocab:
                m = rx.search(text)
                if m:
                    spells.setdefault(fn, []).append(
                        ('%s:%d' % (rel, line), lid, text[m.start():m.start() + 48]))
                    by_class[cls] = by_class.get(cls, 0) + 1
    nforms = sum(len(v) for v in spells.values())
    print('static half: %d files under %s; %d forms in %d functions (%s)'
          % (len(files), ' and '.join(d + '/' for d in SCAN_DIRS), nforms,
             len(spells), ', '.join('%s %d' % kv for kv in sorted(by_class.items()))))
    memchr = sum(1 for v in spells.values() for _, lid, ex in v
                 if lid == 'libc-call' and ex.startswith('memchr('))
    print('  (emitted-text memchr( calls = %d; C12 holds their ceiling: '
          'tests/memfn/run_form_checks.sh)' % memchr)

    # -- the manifest's shape ----------------------------------------------
    rows = read_tsv(mpath, 9)
    sk_vocab = site_census.mf_site_kinds(root)        # memfn.h's mf_site_kind, read independently
    row_kinds = {}       # site id -> the kinds its column declares
    seen = {}
    pend_fns, deleg_fns = {}, {}
    deleg_rows = {}      # delegated row id -> its emitters and companions
    prev_rows = {}       # preview row id -> its emitters and companions
    counts = {s: 0 for s in STATUSES}
    for n, (site, emitters, _op, kinds, budget, _step, status, comps, _ref) in rows:
        where = '%s:%d (%s)' % (os.path.relpath(mpath, root), n, site)
        ks = set() if kinds == '-' else set(kinds.split(','))
        for k in sorted(ks - sk_vocab):
            bad('%s: kind %r is not an mf_site_kind member (MF_SK_*) in memfn.h' % (where, k))
        if 'UNSTATED' in ks:
            bad('%s: UNSTATED is not a kind a site may state' % where)
        row_kinds[site] = ks
        if site in seen:
            bad('%s: duplicate site id (first at line %d)' % (where, seen[site]))
        seen.setdefault(site, n)
        if status not in STATUSES:
            bad('%s: status %r is not one of %s -- the vocabulary has no third '
                'state' % (where, status, '/'.join(STATUSES)))
            continue
        counts[status] += 1
        if budget not in BUDGETS:
            bad('%s: budget %r is not one of %s' % (where, budget, '/'.join(BUDGETS)))
        fns = [e for e in emitters.split(',') if e]
        if not fns:
            bad('%s: names no emitter' % where)
        for fn in fns + [c for c in comps.split(',') if c]:
            if fn not in defined:
                bad('%s: %s is defined nowhere under %s (renamed or removed?)'
                    % (where, fn, ' or '.join(SCAN_DIRS)))
        for fn in fns:
            (pend_fns if status == 'pending' else deleg_fns).setdefault(fn, []).append(site)   # preview rides rule 3
        if status in ('delegated', 'preview'):
            (deleg_rows if status == 'delegated' else prev_rows)[site] = \
                set(fns) | {c for c in comps.split(',') if c}
    total = sum(counts.values())
    print('manifest: %d rows -- delegated %d / preview %d / pending %d (K35 floor %d)'
          % (total, counts['delegated'], counts['preview'], counts['pending'], floor))
    if total < floor:
        bad('the manifest holds %d rows, below its K35 floor of %d: a row was '
            'deleted without the floor being lowered in the same change' % (total, floor))
    else:
        ok('manifest row count %d >= K35 floor %d' % (total, floor))

    # -- rule 1: an unlisted site, static half -----------------------------
    r1 = 0
    for fn in sorted(spells):
        if fn in pend_fns:
            continue
        if fn in deleg_fns:
            continue                    # rule 3's case, reported there
        r1 += 1
        for at, lid, ex in spells[fn]:
            bad('rule 1 (static half): %s in %s spells a %s form (%r) and no '
                'pending row names it' % (at, fn, lid, ex))
    if r1 == 0:
        ok('rule 1 (static half): every one of the %d functions that spell a '
           'form is named by a pending row' % len(spells))

    # -- rule 2: an unlisted site, dynamic half ----------------------------
    rule2(root, cc, deleg_rows, row_kinds, prev_rows)

    # -- rule 3: a delegated row whose emitter still spells a form ----------
    if counts['delegated'] + counts['preview'] == 0:
        print('VACUOUS: rule 3 (delegated emitter still spells a form): 0 '
              'delegated rows, nothing to check -- not counted as a pass.')
    else:
        r3 = 0
        for fn in sorted(deleg_fns):
            for at, lid, ex in spells.get(fn, []):
                r3 += 1
                bad('rule 3: %s in %s (delegated: %s) still spells a %s form (%r): '
                    'two spellings of one search (D122)'
                    % (at, fn, ','.join(deleg_fns[fn]), lid, ex))
        if r3 == 0:
            ok('rule 3: no emitter of the %d delegated or preview rows spells a form'
               % (counts['delegated'] + counts['preview']))

    # -- rule 4: a pending row whose emitter spells nothing ----------------
    for fn in sorted(pend_fns):
        if fn not in defined:
            continue                    # already a FAIL above
        if fn in spells:
            ok('rule 4: %s (pending: %s) spells %d form(s)'
               % (fn, ','.join(pend_fns[fn]), len(spells[fn])))
        else:
            bad('rule 4: %s (pending: %s) spells no vocabulary form: the row is '
                'stale (flip it to delegated in its step\'s REPLACE commit, or '
                'teach search_vocab.tsv the form it now spells)'
                % (fn, ','.join(pend_fns[fn])))

    print('checks passed: %d' % passed)
    print('checks failed: %d' % failed)
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())

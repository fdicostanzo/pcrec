#!/usr/bin/env python3
"""tests/memfn/target_text.py -- THE TARGET'S OWN TEXT in an artifact, the
one reader of it the SIMD checks share (target seam, units U2+U3; lane
u3floor). Since the seam a `-fmemfn-simd=T` artifact carries scaffolding no
SIMD form put there: `<P>_TARGETS "FAMILY:T"`, T's family GUARD
(`mf_family_c_of`), T's REGION open/close (`mf_target_c_of`) and the HEADER
lines placed at file scope just ahead of the open (the kit's header facts and
a compound part's own <string.h>), all counted in `<P>_SIMD_GUARDED_BYTES`
(match_api.md §6.3.10¶8-¶15; tuning.md §2.43¶4: "its target's own text
aside").

The spellings are the kit's declared text, read from the dumper
(tests/memfn/simd_levels.c), never a copy typed here. Readers:
simd_floor_check.py (C18: placement and exclusivity, then the cut) and
libc_census.py (C11's movers half: an ON artifact equals the default, its
target's own text aside, exactly where FORMS reads "none"), emit_sweep.py
(same_but_target). It also holds THE ONE LINE DIFF those checks read
(diff_records, below; neon_v.md §8.4).

A TARGET WITH NO REGION (armv8-a, the portable target: its declared open and
close are "", exactly where its `needs` are "", neon_v.md §3.8 P1) has no
header run: the kit's header facts are plain lines at file scope with the
prologue's, so nothing is held, nothing moves, and nothing is set aside
(header_run, moved_headers_aside, moved_out and aside all key on has_region).
In particular a level's `#include <arm_neon.h>` at a region-less target is
set aside by NOTHING here: aside() leaves it in the text, which is harmless
only because that line rides a mover (it is written exactly where a NEON V
stretch renders, so the artifact differs from the default anyway; C11's
movers half reads it as a mover, never as a stray line; review r220 gfa-2).
"""
import os
import re
import subprocess
import tempfile
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../lib")); import pcrec_tmproot  # roots tempfile + TMPDIR under scripts/tmpdir.sh, never /tmp

# the stamps that carry the target's own text (a compound's parts' lines
# carry `__`; match_api.md §3.7¶1)
TARGET_STAMPS = re.compile(r'^#define (?:(?!__)\w)+_(TARGETS|SIMD_GUARDED_BYTES) .*\n?', re.M)
TARGETS = re.compile(r'^#define (?:(?!__)\w)+_TARGETS "([^"]*)"$', re.M)
PIECES = ('guard', 'open', 'close')


def read_table(levels_bin):
    """(levels, targets) from the dumper's `level` and `target` rows."""
    levels, targets = [], []
    out = subprocess.run([levels_bin], capture_output=True, text=True, check=True).stdout
    for row in out.splitlines():
        f = row.split('\t')
        if f[0] == 'level':
            levels.append({'token': f[1], 'family': f[2], 'needs': f[3], 'header': f[4],
                           'vw': f[5], 'march': f[6], 'stamp': f[7]})
        elif f[0] == 'target':
            text = [bytes.fromhex(x).decode('utf-8') for x in f[4:7]]
            # `needs` is the dumper's LAST column (appended, NEON V N2), so the
            # earlier columns' positions are unchanged; None from a dumper
            # older than the column (emit_sweep builds a BASE tree's), which
            # C18's empty-region rule refuses
            targets.append({'name': f[1], 'family': f[2], 'features': f[3],
                            'open': text[0], 'close': text[1], 'guard': text[2],
                            'needs': f[7] if len(f) > 7 else None})
    return levels, targets


# THE HOST FAMILY (r224 SLOT-4, NEON V N3): ONE probe every runner reads. The
# answer is the kit's own (the dumper's `host` row, mf_host_family()), never a
# runner's `uname -m` case. Its independent control is held HERE, once: the
# machine's name, mapped by this table, must name the same family (a kit host
# chain that misplaces the host is a FAIL, never a silent re-aim of every
# runner). A third family adds one entry here and no runner edit.
MACHINE_FAMILY = {'x86_64': 'amd64', 'amd64': 'amd64', 'arm64': 'arm64', 'aarch64': 'arm64'}


def host_family(levels_bin):
    """This host's kit family: the dumper's `host` row, held to the machine.
    Raises SystemExit naming both on a disagreement or a missing row."""
    import platform
    out = subprocess.run([levels_bin], capture_output=True, text=True, check=True).stdout
    rows = [r.split('\t')[1] for r in out.splitlines() if r.startswith('host\t')]
    if len(rows) != 1:
        raise SystemExit('target_text.host_family: the dumper printed %d `host` rows (want 1)' % len(rows))
    mach = platform.machine().lower()
    want = MACHINE_FAMILY.get(mach, '-')
    if rows[0] != want:
        raise SystemExit('target_text.host_family: the kit says this host is family %r, the machine (%s) says %r'
                         % (rows[0], mach, want))
    return rows[0]


if __name__ == '__main__' and len(sys.argv) == 3 and sys.argv[1] == 'host-family':
    print(host_family(sys.argv[2]))     # for the shell runners: target_text.py host-family DUMPER
    sys.exit(0)


def tokens(s):
    return set(t for t in s.split(',') if t)


def has_region(t):
    """Whether the target DECLARES a region (its open text is not empty): the
    shape fact every region reader here keys on. That a region-less target is
    legal exactly where its needs are empty is C18's rule (the needs column),
    not this helper's."""
    return t['open'] != ''


def admitted(t, levels):
    """The levels t admits, by the table's facts (target_seam_units.md §2)."""
    return [l for l in levels if l['family'] == t['family'] and tokens(l['needs']) <= tokens(t['features'])]


def cut(text, t):
    """`text` with each of t's guard, region open and region close removed
    where it occurs exactly once (a missing or doubled piece is left for the
    caller's placement check to name)."""
    for what in PIECES:
        if t[what] and text.count(t[what]) == 1:
            text = text.replace(t[what], '', 1)
    return text


HEADER_LINE = re.compile(r'#include <([^>]*)>\n')


def header_run(text, t):
    """The (start, end) span of the `#include <h>` lines directly ahead of t's
    region open (the target's header lines, match_api.md §6.3.10¶15), and
    their header names; (None, None, []) when the open is not there once."""
    if not has_region(t) or text.count(t['open']) != 1:
        return None, None, []
    end = start = text.index(t['open'])
    names = []
    while True:
        line_at = text.rfind('\n', 0, start - 1) + 1 if start else 0
        m = HEADER_LINE.fullmatch(text, line_at, start)
        if not start or not m:
            break
        names.insert(0, m.group(1))
        start = line_at
    return start, end, names


def moved_headers_aside(ton, toff, t):
    """`ton` without the header lines ahead of t's region whose `#include <h>`
    the SIMD-off text `toff` also carries (a compound part's own <string.h>,
    first included there so the region never reads it first): a placement
    move, not new text. The other header lines (a level's vector header) stay
    for the caller's lint."""
    start, end, names = header_run(ton, t)
    if start is None:
        return ton
    keep = ''.join('#include <%s>\n' % h for h in names
                   if '#include <%s>\n' % h not in toff)
    return ton[:start] + keep + ton[end:]


# THE ONE LINE DIFF (neon_v.md §8.4's diff primitive; r212 N0E-6, r214 N0-5/N0-6).
# Every SIMD check that compares two artifact texts by lines reads them here:
# C18's legs (simd_floor_check.py), moved_out's readers (C18, C11's
# libc_census.py, emit_sweep.py's same_but_target). The outside tool differs
# per box: GNU diff (where `diff --version` says GNU) through its three line
# formats, else git's `--no-index` diff, config-isolated, its `-U0` hunks
# re-assembled with both texts by their `@@ -s,n +s,n @@` positions (Apple's
# /usr/bin/diff refuses GNU's `--*-line-format` with rc 2; read blind, that
# was an EMPTY diff: every Mac C18 diff leg passed vacuously). Any tool exit
# status but 0 (same) or 1 (different) raises DiffError, never an empty diff.
# PCREC_DIFF_BRANCH=gnu|git forces a branch; =compare (r214 N0-6's one-off,
# on a box with GNU diff) runs BOTH on every call, returns GNU's records and
# appends each call whose records differ to COMPARE (C18 prints the count). The parser assumes NEWLINE-TERMINATED populations
# (an artifact's text): a last line without its newline is compared as itself
# by both branches, but GNU's and git's records may then differ in that line.
class DiffError(RuntimeError):
    pass


GIT_DIFF = ['git', '-c', 'core.quotePath=false', 'diff', '--no-index', '--no-color', '--no-ext-diff',
            '--no-textconv', '--diff-algorithm=myers', '--minimal', '-U0']
GNU_DIFF = ['diff', '--unchanged-line-format= %L', '--old-line-format=-%L', '--new-line-format=+%L']
HUNK = re.compile(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@')
_branch = []
LINE = re.compile(r'[^\n]*\n|[^\n]+\Z')


def _lines(s):
    """s's lines, each with its newline: split at '\\n' only, as both tools
    do (str.splitlines also splits at \\r, \\f and others)."""
    return LINE.findall(s)


def diff_branch():
    """'gnu' or 'git': the tool this box's diff_records runs (memoised)."""
    if not _branch:
        forced = os.environ.get('PCREC_DIFF_BRANCH')
        if forced:
            if forced not in ('gnu', 'git', 'compare'):
                raise DiffError('PCREC_DIFF_BRANCH=%r: not gnu, git or compare' % forced)
            _branch.append(forced)
        else:
            try:
                v = subprocess.run(['diff', '--version'], capture_output=True, timeout=30).stdout
            except (OSError, subprocess.TimeoutExpired):
                v = b''
            _branch.append('gnu' if b'GNU diffutils' in v else 'git')
    return _branch[0]


def _git_env():
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL='/dev/null')
    return env


def _git_records(a, b, out):
    """(op, line) records from git's -U0 hunks, each hunk's lines taken from
    the two texts by its positions (and checked against the hunk's body)."""
    al, bl = _lines(a), _lines(b)
    rec, i = [], 0                                      # i: old lines consumed
    lines = out.split('\n')
    k = 0
    while k < len(lines) and not lines[k].startswith('@@'):
        k += 1                                          # the file header
    while k < len(lines):
        m = HUNK.match(lines[k])
        if not m:
            if lines[k] == '':
                k += 1
                continue
            raise DiffError('git diff: an unparsed line %r' % lines[k][:80])
        s, n = int(m.group(1)), int(m.group(2) if m.group(2) is not None else 1)
        s2, n2 = int(m.group(3)), int(m.group(4) if m.group(4) is not None else 1)
        old0 = s - 1 if n else s                        # 0-based first deleted line, or insert point
        new0 = s2 - 1 if n2 else s2
        if old0 < i or old0 + n > len(al) or new0 + n2 > len(bl):
            raise DiffError('git diff: hunk %r out of range' % lines[k])
        rec += [(' ', l) for l in al[i:old0]]
        body = [x for x in lines[k + 1:k + 1 + n + n2 + 2] if not x.startswith('\\')][:n + n2]
        want = ['-' + l.rstrip('\n') for l in al[old0:old0 + n]] + ['+' + l.rstrip('\n') for l in bl[new0:new0 + n2]]
        if body != want:
            raise DiffError('git diff: hunk %r does not match the texts at its positions' % lines[k])
        rec += [('-', l) for l in al[old0:old0 + n]] + [('+', l) for l in bl[new0:new0 + n2]]
        i = old0 + n
        k += 1
        seen = 0
        while k < len(lines) and seen < n + n2:        # skip the hunk body (and its `\ No newline` notes)
            if not lines[k].startswith('\\'):
                seen += 1
            k += 1
        while k < len(lines) and lines[k].startswith('\\'):
            k += 1
    return rec + [(' ', l) for l in al[i:]]


COMPARE = {'calls': 0, 'differ': []}


def diff_records(a, b):
    """The ORDERED line diff of text a -> b, by this box's branch (diff_branch)."""
    if diff_branch() != 'compare':
        return _records(a, b, diff_branch())
    g, t = _records(a, b, 'gnu'), _records(a, b, 'git')
    COMPARE['calls'] += 1
    if g != t:
        COMPARE['differ'].append((a, b, g, t))
    return g


def _records(a, b, branch):
    """The ORDERED line diff of text a -> b: a list of (op, line) records, op
    ' ' (unchanged), '-' (deleted from a), '+' (inserted from b), each line
    with its own newline. The unchanged and deleted records, in order, are a."""
    with tempfile.NamedTemporaryFile('w', delete=False, encoding='utf-8', errors='surrogateescape') as fa, \
         tempfile.NamedTemporaryFile('w', delete=False, encoding='utf-8', errors='surrogateescape') as fb:
        fa.write(a)
        fb.write(b)
    try:
        if branch == 'gnu':
            r = subprocess.run(GNU_DIFF + [fa.name, fb.name], capture_output=True, timeout=300)
        else:
            r = subprocess.run(GIT_DIFF + [fa.name, fb.name], capture_output=True, timeout=300,
                               env=_git_env(), cwd=os.path.dirname(fa.name))
    finally:
        os.unlink(fa.name)
        os.unlink(fb.name)
    if r.returncode not in (0, 1):
        raise DiffError('%s diff exited %d: %s' % (branch, r.returncode,
                                                   r.stderr.decode('utf-8', 'replace')[-300:]))
    out = r.stdout.decode('utf-8', 'surrogateescape')
    if branch == 'gnu':
        rec = [(l[0], l[1:]) for l in _lines(out)]
    else:
        rec = _git_records(a, b, out) if r.returncode else [(' ', l) for l in _lines(a)]
    if ''.join(l for op, l in rec if op != '+') != a or ''.join(l for op, l in rec if op != '-') != b:
        raise DiffError('%s diff: the records do not re-assemble both texts' % branch)
    return rec


def diff_lines(a, b):
    """(deleted, inserted) lines of a -> b, each without its newline, from the
    one primitive's records."""
    rec = diff_records(a, b)
    return ([l[:-1] if l.endswith('\n') else l for op, l in rec if op == '-'],
            [l[:-1] if l.endswith('\n') else l for op, l in rec if op == '+'])


def moved_out(toff, ton, t):
    """`toff` without the `#include <h>` lines the ON text `ton` moved out of
    its region (lane u3d27, F1: a compound part's own header lines are not
    repeated inside the region; match_api.md §6.3.10¶15): each OFF line the
    ON text lacks (a line diff) that includes a header ON includes ahead of
    t's region open. `toff` unchanged where ON has no open."""
    if not has_region(t) or ton.count(t['open']) != 1:
        return toff
    ahead = set(HEADER_LINE.findall(ton[:ton.index(t['open'])]))
    if not ahead:
        return toff
    out = []
    for op, l in diff_records(toff, ton):
        m = HEADER_LINE.fullmatch(l)
        if op == '+' or (op == '-' and m and m.group(1) in ahead):
            continue
        out.append(l)
    return ''.join(out)


def target_of(text, targets):
    """The row the artifact's TARGETS stamp names, or None."""
    m = TARGETS.findall(text)
    if len(m) != 1:
        return None
    for t in targets:
        if '%s:%s' % ('none' if t['family'] == '-' else t['family'], t['name']) == m[0]:
            return t
    return None


def aside(text, targets):
    """`text` with its target's own text set aside: the header lines ahead of
    the region and the pieces cut, the TARGETS / SIMD_GUARDED_BYTES stamp
    lines dropped. None when the TARGETS stamp names no row. At a target with
    NO region nothing but the guard and the two stamps is set aside: its header
    lines are plain file-scope lines (a level's `<arm_neon.h>` among them; it
    rides a mover, module docstring; review r220 gfa-2)."""
    t = target_of(text, targets)
    if t is None:
        return None
    if not has_region(t):
        return TARGET_STAMPS.sub('', cut(text, t))
    start, end, _ = header_run(text, t)
    if start is not None:
        text = text[:start] + text[end:]
    return TARGET_STAMPS.sub('', cut(text, t))

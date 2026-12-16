#!/usr/bin/env python3
"""tests/core/harness_levers_check.py -- [CHECKERS] U2e-2 R3 (checkers.md (h)).

THE LEVER TABLE'S STRUCTURAL CHECK, run by run_core_tests.sh:

 (1) every member of `PcrecHarnessOptions` (src/core/internal.h, read off the
     struct's own text) is exactly one row of src/core/harness_levers.def,
     and every row names a member: a one-bit field is a BIT row (no parser,
     spelling without '='), any other member a VALUE row (a parser, spelling
     ending '=');
 (2) THE DEAD-LEVER ARM (r168b F2): every BIT row's `LEVER_<ID>` is the
     argument of at least one `pcrec_harness_lever_on(` call under src/ (the
     compile's one way to read a bit lever; cli/ only SETS them), and every
     VALUE row's field is read THROUGH A HARNESS POINTER under src/ (r170
     CHECKSNEW-2 (a): `X->FIELD` where X is the `harness` member, a name
     declared `PcrecHarnessOptions *`, or a `pcrec_harness_of(..)` call; a
     bare `->FIELD` matched seven unrelated `measures` readers), so a row
     whose last reader goes is red, not a procedure ([CHECKERS] U3 step 4a
     held `product` here as a named exemption, a no-op alias until 4c
     deleted the row);
 (3) THE SPELLINGS (r170 CHECKSNEW-2 (c)): cli/main.c's `harness_lever_arg`
     is first-match (a bit row by its whole spelling, a valued row by its
     prefix), so every spelling is distinct and no valued spelling is a
     prefix of another row's: else the later row is unsettable.

[FLAG-DEMOTE] (docs/design/flag_demote_map.md 2) the AXIS kind: a
`PcrecXSet` member is ONE AXIS row with NO spelling (an AXIS row carrying
one is a finding) and parser 0; its spellings are the lever cells of
src/core/axes.def's `PCREC_XAXIS` rows (their one home), less
`--harness=`. Clause (2): the AXIS field is read through a harness pointer
like a valued row's (one reader for every key; the per-axis witness proves
each acts). Clause (3): the lever cells are distinct from each other and
from EVERY row spelling: equal to no BIT spelling, and no VALUE spelling is
a prefix of one (the AXIS arm runs after every BIT and VALUE row).

The independent control: the struct's member list is parsed from the C
declaration, not from the .def; a SELF-TEST plants, in memory, a member
without a row, a dropped `measures` row, a NEW bit member with no reader,
the one harness read of `measures` removed, and a duplicate spelling; each
must fail ON ITS OWN CLAUSE'S LINE (the expected text is stated per plant)
before the real tree is judged (r170 CHECKSNEW-2 (b): the bit plant reused
member `product` and went red only through the exactly-one-row clause).
Exit 0 green, 1 red.
"""
import os
import re
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))
import list_files  # population pins (D209 item 4)

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..')
HDR = os.path.join(ROOT, 'src/core/internal.h')
DEF = os.path.join(ROOT, 'src/core/harness_levers.def')
ROW_RE = re.compile(r'^PCREC_LEVER\((\w+),\s*(BIT|VALUE|AXIS),\s*"([^"]*)",\s*(\w+),\s*(\w+)\)', re.M)
AXES = os.path.join(ROOT, 'src/core/axes.def')
XROW_RE = re.compile(r'^PCREC_XAXIS\(\s*\d+\s*,\s*\w+\s*,\s*"([^"]*)"', re.M)
LEVER_PFX = '--harness='


def lever_cells(axestext):
    """The PCREC_XAXIS rows' lever cells, less the `--harness=` prefix."""
    return [c[len(LEVER_PFX):] if c.startswith(LEVER_PFX) else c
            for c in XROW_RE.findall(strip_comments(axestext))]
MEMBER_FLOOR = 9    # 8 bit + 3 valued at R3 (checkers.md (h)); 7 bit + 3 since (f) deleted product_emit (lane u2e2b6); 6 bit + 3 since U3 step 4c deleted product


def strip_comments(s):
    return re.sub(r'/\*.*?\*/', ' ', re.sub(r'//[^\n]*', ' ', s, flags=0), flags=re.S)


def struct_members(hdr):
    m = re.search(r'typedef struct \{([^{}]*)\} PcrecHarnessOptions;', strip_comments(hdr))
    if not m:
        return None
    out = []
    for decl in m.group(1).split(';'):
        decl = decl.strip()
        if not decl:
            continue
        mm = re.match(r'(.*?)(\w+)\s*(:\s*(\d+))?$', decl, re.S)
        kind = 'BIT' if mm.group(4) == '1' else (
            'AXIS' if re.search(r'\bPcrecXSet\b', mm.group(1)) else 'VALUE')
        out.append((mm.group(2), kind))
    return out


def check(hdr, deftext, sources, axestext=''):
    """Every failure line for one (header, .def, {path: text}, axes.def) set."""
    bad = []
    members = struct_members(hdr)
    if members is None:
        return ['PcrecHarnessOptions not found in src/core/internal.h']
    if len(members) < MEMBER_FLOOR:
        bad.append(f'{len(members)} PcrecHarnessOptions members, floor {MEMBER_FLOOR}')
    rows = ROW_RE.findall(strip_comments(deftext))
    by_field = {}
    for rid, kind, spell, field, parse in rows:
        by_field.setdefault(field, []).append((rid, kind, spell, parse))
    names = {n for n, _ in members}
    for name, mkind in members:
        r = by_field.get(name, [])
        if len(r) != 1:
            bad.append(f'member {name}: {len(r)} lever rows, want exactly 1')
            continue
        rid, kind, spell, parse = r[0]
        if mkind == 'BIT' and (kind != 'BIT' or parse != '0' or spell.endswith('=') or not spell):
            bad.append(f'member {name} is a bit field: row {rid} must be BIT, parser 0, no "="')
        if mkind == 'VALUE' and (kind != 'VALUE' or parse == '0' or not spell.endswith('=')):
            bad.append(f'member {name} is valued: row {rid} must be VALUE with a parser and "="')
        if mkind == 'AXIS' and (kind != 'AXIS' or parse != '0' or spell):
            bad.append(f'member {name} is a key set: row {rid} must be AXIS, parser 0, NO spelling '
                       f'(the axes.def lever cells are its spellings)')
    for field in by_field:
        if field not in names:
            bad.append(f'row field {field} is no PcrecHarnessOptions member')
    spells = [spell for _, kind, spell, _, _ in rows if kind != 'AXIS']
    cells = lever_cells(axestext)
    for i, a in enumerate(cells):
        if not a.startswith('no-'):
            bad.append(f'lever cell "{a}": not "no-<axis>"')
        for b in cells[i + 1:]:
            if a == b:
                bad.append(f'lever cell "{a}": two PCREC_XAXIS rows (the AXIS arm takes the first)')
        for _, kind, spell, _, _ in rows:
            if kind == 'BIT' and spell == a:
                bad.append(f'lever cell "{a}" equals BIT row spelling "{spell}" (the BIT row hides it)')
            if kind == 'VALUE' and a.startswith(spell):
                bad.append(f'lever cell "{a}": VALUE spelling "{spell}" is its prefix (hides it)')
    for i, a in enumerate(spells):
        for b in spells[i + 1:]:
            if a == b:
                bad.append(f'spelling "{a}": two lever rows (the first-match parser hides the later)')
            elif (a.endswith('=') and b.startswith(a)) or (b.endswith('=') and a.startswith(b)):
                bad.append(f'spellings "{a}" and "{b}": a valued spelling is a prefix of another')
    text = '\n'.join(strip_comments(t) for t in sources.values())
    ptrs = set(re.findall(r'PcrecHarnessOptions\s*\*\s*(\w+)\s*[,;=)]', text)) | {'harness'}
    via = r'(?:\b(?:' + '|'.join(sorted(ptrs)) + r')|pcrec_harness_of\s*\([^()]*\))\s*->\s*'
    calls = re.findall(r'pcrec_harness_lever_on\s*\(([^;]*?)\)\s*[;)&|]', text, re.S)
    for rid, kind, spell, field, parse in rows:
        if kind == 'BIT':
            read = any(re.search(r'\bLEVER_' + rid + r'\b', c) for c in calls)
            if not read:
                bad.append(f'dead lever: BIT row {rid} ("{spell}") has no pcrec_harness_lever_on reader under src/')
        elif not re.search(via + field + r'\b', text):
            bad.append(f'dead lever: {kind} row {rid} ("{spell}") field {field} is read through no harness pointer under src/')
    return bad




def main():
    hdr = open(HDR).read()
    deftext = open(DEF).read()
    axestext = open(AXES).read()
    if len(lever_cells(axestext)) < 1:
        print('FAIL: harness_levers: no PCREC_XAXIS lever cell parsed from src/core/axes.def')
        return 1
    sources = {}
    for d, _, fs in os.walk(os.path.join(ROOT, 'src')):
        for f in fs:
            p = os.path.join(d, f)
            if f.endswith(('.c', '.h')):
                sources[p] = open(p, errors='replace').read()
    m = list_files.mismatch("src_ch", len(sources))
    if m:
        print("FAIL: " + m)
        return 1
    # the self-test: each plant must go red ON ITS OWN CLAUSE (`want`, a
    # literal substring of the one failure line that clause prints)
    newbit = hdr.replace('} PcrecHarnessOptions;', '    unsigned planted : 1;\n} PcrecHarnessOptions;', 1)
    unread = {p: re.sub(r'\bharness\s*->\s*measures\b', 'harness_x', t) for p, t in sources.items()}
    plants = [
        ('a member without a row', 'member planted: 0 lever rows', newbit, deftext, sources),
        ('the measures row dropped', 'member measures: 0 lever rows', hdr,
         re.sub(r'^PCREC_LEVER\(MEASURES,[^\n]*\n', '', deftext, flags=re.M), sources),
        ('a new bit row with no reader', 'dead lever: BIT row PLANTED', newbit,
         deftext + '\nPCREC_LEVER(PLANTED, BIT, "planted", planted, 0)\n', sources),
        ('the harness read of measures removed', 'dead lever: VALUE row MEASURES', hdr,
         deftext, unread),
        # re-aimed at U3 step 4c (the `product` row it reused is deleted)
        ('a duplicate spelling', 'spelling "mfind": two lever rows', hdr,
         deftext.replace('"no-min-width"', '"mfind"', 1), sources),
    ]
    first = XROW_RE.search(strip_comments(axestext)).group(1)
    xplants = [
        ('a duplicate lever cell', 'two PCREC_XAXIS rows', axestext + '\nPCREC_XAXIS(99, PLANT, "'
         + first + '", PCREC_AXIS_DEFAULT_ON)\n', deftext),
        ('an AXIS row with a spelling', 'must be AXIS, parser 0, NO spelling', axestext,
         re.sub(r'(PCREC_LEVER\(XDENY,\s*AXIS,\s*)""', r'\1"no-planted"', deftext)),
        ('a lever cell equal to a BIT row', 'equals BIT row spelling "no-compound"',
         axestext + '\nPCREC_XAXIS(99, PLANT, "--harness=no-compound", PCREC_AXIS_DEFAULT_ON)\n',
         deftext),
    ]
    # a plant's lines are read RELATIVE to the tree's own (`bad`), so a red
    # tree does not also red every plant; a plant whose clause is already red
    # on the tree has nothing to add and is not re-reported
    bad = check(hdr, deftext, sources, axestext)
    rc = 0
    plants += [(n, w, hdr, d, sources, a) for n, w, a, d in xplants]
    for pl in plants:
        name, want, h, d, s = pl[:5]
        a = pl[5] if len(pl) > 5 else axestext
        added = [g for g in check(h, d, s, a) if g not in bad]
        if any(want in b for b in bad):
            continue
        if len(added) != 1 or want not in added[0]:
            print(f'FAIL: harness_levers self-test: the plant "{name}" was not caught by its '
                  f'own clause alone (want one line naming "{want}"; added {added or "none"})')
            rc = 1
    for b in bad:
        print('FAIL: harness_levers: ' + b)
    if bad:
        rc = 1
    if rc == 0:
        n = len(ROW_RE.findall(strip_comments(deftext)))
        print(f'PASS: harness_levers: {n} lever rows, one per PcrecHarnessOptions member, '
              f'each read under src/, spellings distinct ({len(plants)} self-test plants red, '
              f'each on its own clause)')
    return rc


if __name__ == '__main__':
    sys.exit(main())

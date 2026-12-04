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
     VALUE row's field is read (`->FIELD`) under src/, so a row whose last
     reader goes (`product-emit` at (f)) is red, not a procedure.

The independent control: the struct's member list is parsed from the C
declaration, not from the .def; a SELF-TEST plants, in memory, a member
without a row, a dropped `measures` row, and a bit row with no reader, and
each must fail before the real tree is judged (the check can go red).
Exit 0 green, 1 red.
"""
import os
import re
import sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..', '..')
HDR = os.path.join(ROOT, 'src/core/internal.h')
DEF = os.path.join(ROOT, 'src/core/harness_levers.def')
ROW_RE = re.compile(r'^PCREC_LEVER\((\w+),\s*(BIT|VALUE),\s*"([^"]+)",\s*(\w+),\s*(\w+)\)', re.M)
MEMBER_FLOOR = 11   # 8 bit + 3 valued at R3 (checkers.md (h))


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
        out.append((mm.group(2), mm.group(4) == '1'))
    return out


def check(hdr, deftext, sources):
    """Every failure line for one (header, .def, {path: text}) triple."""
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
    for name, isbit in members:
        r = by_field.get(name, [])
        if len(r) != 1:
            bad.append(f'member {name}: {len(r)} lever rows, want exactly 1')
            continue
        rid, kind, spell, parse = r[0]
        if isbit and (kind != 'BIT' or parse != '0' or spell.endswith('=')):
            bad.append(f'member {name} is a bit field: row {rid} must be BIT, parser 0, no "="')
        if not isbit and (kind != 'VALUE' or parse == '0' or not spell.endswith('=')):
            bad.append(f'member {name} is valued: row {rid} must be VALUE with a parser and "="')
    for field in by_field:
        if field not in names:
            bad.append(f'row field {field} is no PcrecHarnessOptions member')
    text = '\n'.join(strip_comments(t) for t in sources.values())
    calls = re.findall(r'pcrec_harness_lever_on\s*\(([^;]*?)\)\s*[;)&|]', text, re.S)
    for rid, kind, spell, field, parse in rows:
        if kind == 'BIT':
            if not any(re.search(r'\bLEVER_' + rid + r'\b', c) for c in calls):
                bad.append(f'dead lever: BIT row {rid} ("{spell}") has no pcrec_harness_lever_on reader under src/')
        elif not re.search(r'->\s*' + field + r'\b', text):
            bad.append(f'dead lever: VALUE row {rid} ("{spell}") field {field} is read nowhere under src/')
    return bad


def main():
    hdr = open(HDR).read()
    deftext = open(DEF).read()
    sources = {}
    for d, _, fs in os.walk(os.path.join(ROOT, 'src')):
        for f in fs:
            p = os.path.join(d, f)
            if f.endswith(('.c', '.h')):
                sources[p] = open(p, errors='replace').read()
    # the self-test: each plant must go red
    plants = [
        ('a member without a row',
         hdr.replace('} PcrecHarnessOptions;', '    unsigned planted : 1;\n} PcrecHarnessOptions;', 1),
         deftext, sources),
        ('the measures row dropped', hdr,
         re.sub(r'^PCREC_LEVER\(MEASURES,[^\n]*\n', '', deftext, flags=re.M), sources),
        ('a bit row with no reader', hdr,
         deftext + '\nPCREC_LEVER(PLANTED, BIT, "planted", product, 0)\n', sources),
    ]
    rc = 0
    for name, h, d, s in plants:
        if not check(h, d, s):
            print(f'FAIL: harness_levers self-test: the plant "{name}" was not caught')
            rc = 1
    bad = check(hdr, deftext, sources)
    for b in bad:
        print('FAIL: harness_levers: ' + b)
    if bad:
        rc = 1
    if rc == 0:
        n = len(ROW_RE.findall(strip_comments(deftext)))
        print(f'PASS: harness_levers: {n} lever rows, one per PcrecHarnessOptions member, '
              f'each read under src/ (3 self-test plants red)')
    return rc


if __name__ == '__main__':
    sys.exit(main())

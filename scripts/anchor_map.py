#!/usr/bin/env python3
"""anchor_map.py: which tests/mech sabotage rows have an anchor inside given code.

usage: anchor_map.py [--tree DIR] [TARGET...]
  TARGET is FILE:FUNC (a function; its range runs from its column-0 header
  line to the next column-0 `}`), FILE:START-END (a line range), or a bare
  FILE (the whole file).  No TARGET: every row.  --tree defaults to the
  repository this script lives in.

For each sabotage row and edit pair (SAB_FILE/SAB_BEFORE and the numbered
SAB_FILEn/SAB_BEFOREn) print, tab-separated:
  row  pair  file  count  first-line  enclosing-top-level-definition
count 0 = the anchor no longer occurs (stale); -1 = file unreadable.
The enclosing definition is a heuristic: the nearest preceding column-0 line
starting an identifier that is not a preprocessor line.  Use it over EVERY
function a change moves or splits, not only the ranges its note lists: a
binding check is found by anchor LOCATION, an identifier grep is a floor.
"""
import os, re, subprocess, sys, glob

SH = r'''. "$1" >/dev/null 2>&1; for s in "" 1 2 3 4 5 6 7 8 9; do eval f=\${SAB_FILE$s}; eval b=\${SAB_BEFORE$s}; [ -n "$f" ] && [ -n "$b" ] && printf '%s\0%s\0%s\0' "$s" "$f" "$b"; done'''
HDR = re.compile(r'^[A-Za-z_]')


def usage(rc):
    print(__doc__, file=sys.stderr if rc else sys.stdout)
    sys.exit(rc)


def read(tree, f, cache):
    p = os.path.join(tree, f)
    if p not in cache:
        try:
            cache[p] = open(p, errors='replace').read()
        except OSError:
            cache[p] = None
    return cache[p]


def is_prototype(lines, i):
    """True if the declaration starting at lines[i] ends in `;` before any `{`
    (a forward prototype, possibly with a multi-line parameter list)."""
    for L in lines[i:i + 60]:
        k = re.search(r'[;{]', L)
        if k:
            return k.group() == ';'
    return False


def resolve(tree, target, cache):
    """-> (file, lo, hi), 1-based inclusive; exits 2 on an unresolvable target."""
    f, _, spec = target.partition(':')
    txt = read(tree, f, cache)
    if txt is None:
        sys.exit(f"anchor_map: cannot read {f}")
    n = txt.count('\n') + 1
    if not spec:
        return f, 1, n
    m = re.fullmatch(r'(\d+)-(\d+)', spec)
    if m:
        return f, int(m.group(1)), int(m.group(2))
    lines = txt.split('\n')
    pat = re.compile(r'\b' + re.escape(spec) + r'\s*\(')
    for i, L in enumerate(lines):
        if HDR.match(L) and pat.search(L):
            if is_prototype(lines, i):
                continue
            for j in range(i, len(lines)):
                if lines[j].startswith('}'):
                    return f, i + 1, j + 1
            return f, i + 1, n
    sys.exit(f"anchor_map: no column-0 definition of {spec}( in {f}")


def main(argv):
    tree = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    args = argv[1:]
    if '-h' in args or '--help' in args:
        usage(0)
    if args[:1] == ['--tree']:
        if len(args) < 2:
            usage(2)
        tree, args = args[1], args[2:]
    if any(a.startswith('-') for a in args):
        usage(2)
    cache = {}
    ranges = [resolve(tree, t, cache) for t in args]
    for f in sorted(glob.glob(os.path.join(tree, 'tests/mech/sabotages/*.sh'))):
        out = subprocess.run(['bash', '-c', SH, '_', f], capture_output=True,
                             text=True, cwd=tree).stdout
        parts = out.split('\0')[:-1]
        row = os.path.basename(f)[:-3]
        for i in range(0, len(parts) - 2, 3):
            s, sf, before = parts[i:i + 3]
            txt = read(tree, sf, cache)
            if txt is None:
                line, count = -1, -1
            else:
                pos = txt.find(before)
                line = 0 if pos < 0 else txt.count('\n', 0, pos) + 1
                count = txt.count(before)
            if ranges and not any(sf == rf and lo <= line <= hi for rf, lo, hi in ranges):
                continue
            if line < 1:
                print(f"{row}\t{s or '0'}\t{sf}\t{count}\t-\t-")
                continue
            lines = txt.split('\n')
            enc = '-'
            for j in range(line - 1, -1, -1):
                L = lines[j]
                if HDR.match(L) and L.strip() not in ('}', '};'):
                    enc = L.strip()[:100]
                    break
            print(f"{row}\t{s or '0'}\t{sf}\t{count}\t{line}\t{enc}")


if __name__ == '__main__':
    main(sys.argv)

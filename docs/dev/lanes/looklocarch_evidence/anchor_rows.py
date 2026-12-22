#!/usr/bin/env python3
"""Which sabotage rows anchor inside the named functions: the checks that bind code a remodel moves.
usage: python3 -I anchor_rows.py REPO FILE FUNCTION...   (FILE relative to REPO)
A row binds a function when its SAB_BEFORE text starts between the function's own definition line and
the next line that begins with `}`; its SAB_BEFORE, read by bash, must occur in FILE.  Comments above a
function are counted to it.  Prints one line per function and the rows' count."""
import glob, os, re, subprocess, sys
repo, rel, funcs = sys.argv[1], sys.argv[2], sys.argv[3:]
text = open(os.path.join(repo, rel)).read()
span = {}
for f in funcs:
    m = re.search(r'^(?!\s|/|\*|#)[^\n;]*\b%s\([^;{]*\)\s*\{' % re.escape(f), text, re.M)
    if not m:
        sys.exit('no definition of %s in %s' % (f, rel))
    span[f] = (m.start(), text.index('\n}', m.end()))
hits = {f: [] for f in funcs}
for row in sorted(glob.glob(os.path.join(repo, 'tests/mech/sabotages/S*.sh'))):
    if rel not in open(row, errors='replace').read():
        continue
    out = subprocess.run(['bash', '-c', '. "$1" >/dev/null 2>&1; printf "%s\\0" "$SAB_FILE" "$SAB_BEFORE"', '_', row],
                         capture_output=True).stdout.decode(errors='replace').split('\0')
    if out[0] != rel or not out[1]:
        continue
    at = text.find(out[1])
    for f, (a, b) in span.items():
        if a <= at <= b:
            hits[f].append(os.path.basename(row).split('_')[0])
for f in funcs:
    print(f, len(hits[f]), ' '.join(hits[f]))

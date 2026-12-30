"""Lane r64u2p: by-section comparison of FAIL lines, tip against base 1c85db268.
Sections run serially (make -k, no -j), so a FAIL line belongs to the section whose recipe started last before it.
Normalized: numbers -> N, temp paths -> P, tree roots -> T.  Prints, per red section: tip-only and base-only lines."""
import re, sys, collections
S = '/var/tmp/pcrec-claude/scratch/r64u2p'
SEC = re.compile(r'touch "[^"]*/(test-[a-z0-9-]+)\.ran"|^make(?:\[\d\])?: \*\*\* \[(?:Makefile:\d+: )?(test-[a-z0-9-]+)\]')


def norm(l):
    l = re.sub(r'(/private)?(/Users/claude/pcrec/worktrees/r64u2p|' + re.escape(S) + r'/base)', 'T', l)
    l = re.sub(r'0x[0-9a-f]+', 'A', l)   # addresses (ASan reports)
    l = re.sub(r'/(private/)?var/folders/\S+|/var/tmp/\S+', 'P', l)
    l = re.sub(r'\b[0-9a-f]{7,40}\b', 'H', l)
    return re.sub(r'\d+(\.\d+)?', 'N', l)[:220]


def recipes(mk, secs):
    # each section's echoed recipe lines (not @-prefixed), as regexes; first line of a section's recipe starts it
    lines = open(mk).read().split('\n'); rx = []
    for i, l in enumerate(lines):
        m = re.match(r'^(test-[a-z0-9-]+):', l)
        if not m or m.group(1) not in secs: continue
        j = i + 1
        while j < len(lines) and lines[j].startswith('\t'):
            c = lines[j][1:].strip()
            if 'run_group.sh' in c:       # shared by many sections: key on the group's first script line
                c = lines[j + 1][1:].strip()
            if not c.startswith('@') and 'tests/' in c:
                c = c.replace('$$', '$').replace('$(CC)', 'gcc-16')
                pat = re.escape(c)
                pat = re.sub(r'\\\$\\\([^)]*\\\)', '.*', pat)
                rx.append((re.compile('^' + pat + '$'), m.group(1)))
                break
            j += 1
    return rx


RX = recipes('/Users/claude/pcrec/worktrees/r64u2p/Makefile', open(S + '/reds.txt').read().split())


def read(paths, makefile_sections):
    out = collections.defaultdict(collections.Counter); cur = '?'
    for p in paths:
        for l in open(p, errors='replace'):
            l = l.rstrip('\n')
            hit = next((s for r, s in RX if r.match(l.strip())), None)
            if hit:
                cur = hit; out[cur] = collections.Counter(); continue   # the latest run of a section wins
            if l.startswith('FAIL') or l.startswith('  FAIL') or 'DOES NOT COMPILE' in l or 'NO COMPILE RECIPE' in l:
                out[cur][norm(l.strip())] += 1
    return out


secs = open(S + '/reds.txt').read().split()
tip = read([S + '/maketest.log', S + '/mt_rest.log'], secs)
base = read([S + '/mt_base.log'], secs)
allsec = sorted(set(tip) | set(base))
bad = 0
for s in allsec:
    t, b = tip.get(s, collections.Counter()), base.get(s, collections.Counter())
    to = t - b; bo = b - t
    print(f'{s}: tip {sum(t.values())} fail lines, base {sum(b.values())}; tip-only {sum(to.values())}, base-only {sum(bo.values())}')
    for l in list(to)[:8]:
        print('   TIP ONLY:', l)
    for l in list(bo)[:4]:
        print('   BASE ONLY:', l)
    bad += sum(to.values())
print('TOTAL tip-only fail lines', bad)

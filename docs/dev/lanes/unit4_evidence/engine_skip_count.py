#!/usr/bin/env python3
"""Of unit 4's 555 population patterns, which have an engine scan of their own for a byte other than the landmark?

usage: engine_skip_count.py TIMINGDIR [TIMINGDIR..]     (timing.py OUTDIRs; a later one's keys replace an earlier's)

Reads pop.tsv and each timed key's arm-A rx.c. The engine's skip is the block its forward loop runs in the start
state with no match pending. A pattern whose two arms are the same bytes cannot differ and is only counted."""
import collections, re, sys

status, where = {}, {}
for d in sys.argv[1:]:
    for ln in open(d + '/pop.tsv').read().splitlines()[1:]:
        f = ln.split('\t')
        status[f[0]], where[f[0]] = f[3], d
kinds, named = collections.Counter(), collections.defaultdict(list)
for key, st in status.items():
    if st == 'SAME-BYTES':
        kinds['arms are the same bytes (no check rendered)'] += 1
        continue
    assert st == 'OK', (key, st)
    lines = open(f'{where[key]}/pop/{key}/A/rx.c', encoding='latin-1').read().split('\n')
    at = [i for i, x in enumerate(lines) if 'if (forward_state == 0 && last_accept_position == (size_t)-1) {' in x]
    if not at:
        kind = 'engine has no start-state skip'
    else:
        depth, block = 0, []
        for x in lines[at[0]:]:
            block.append(x)
            depth += x.count('{') - x.count('}')
            if depth <= 0:
                break
        block = '\n'.join(block)
        if 'landmark_position = ' in block:
            kind = 'engine re-finds the landmark itself'
        elif 'rx_ofsskip(' in block:
            body = '\n'.join(lines).split('size_t rx_ofsskip__body(', 1)[1].split('\n}', 1)[0]
            lit = re.findall(r'memcmp\([^,]+, ("\w+")', body)
            byte = re.findall(r'memchr\([^,]+, (\d+),', body)
            kind = f'engine scans for byte {byte[0]} then tests {lit[0]} (holds the landmark byte)'
        else:
            own = re.findall(r'memchr\(subject \+ scan_position, (\d+),', block)
            pre = [x for x in lines if 'handoff_position = ' in x][0]
            mark = re.findall(r'memchr\(subject \+ search_from, (\d+),', pre)
            assert own and mark, (key, block)
            kind = f'engine scans for byte {own[0]}, landmark is byte {mark[0]}'
    kinds[kind] += 1
    if 're-finds' not in kind:
        named[kind].append(key)
print(f'{len(status)} keys')
for k, n in kinds.most_common():
    print(f'{n:4d}  {k}  {" ".join(named[k])}')

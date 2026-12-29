#!/usr/bin/env python3
"""results.py RUN.. : one line a run from its DONE lines, a total, then for each switch set the patterns whose C it changed, then the skips the default and other matchers are stamped with"""
import glob, re, sys, collections
S = '/var/tmp/pcrec-pcrec/scratch/hunt3/out/'; T = collections.Counter(); own = collections.Counter(); st = collections.Counter(); give = collections.Counter()
print('run patterns at-O2 at-O3 answers on-a-matching-text find-alls WRONG ERROR SIGNAL giveup too-big processes')
for run in sys.argv[1:]:
    c = collections.Counter()
    for f in glob.glob(f'{S}{run}.[0-9].txt'):
        for l in open(f, errors='replace'):
            if l.startswith('DONE'):
                d = dict(re.findall(r'(\S+)=(-?\d+)', l)); o = re.search(r' O(\d) ', l)[1]; n = int(d['patterns']); c['p'] += n; c['O' + o] += n; c['proc'] += 1
                for k in ('answers', 'matched-texts', 'iterations', 'WRONG', 'error', 'signal', 'giveup', 'toobig'): c[k] += int(d[k])
            elif l.startswith('SET\t'): own[l.split('\t')[1]] += int(l.rsplit('=', 1)[1])
            elif l.startswith('STAMP\t'):
                k = l.rstrip('\n').split('\t'); st[k[1]] += int(k[2])
            elif l.startswith('GIVEUP'): give[l.split('\t')[0]] += 1
            elif l.startswith('INTERNAL'): c['int'] += 1
    print(run, c['p'], c['O2'], c['O3'], c['answers'], c['matched-texts'], c['iterations'], c['WRONG'], c['error'] + c['int'], c['signal'], c['giveup'], c['toobig'], c['proc']); T += c
c = T; print('ALL', c['p'], c['O2'], c['O3'], c['answers'], c['matched-texts'], c['iterations'], c['WRONG'], c['error'] + c['int'], c['signal'], c['giveup'], c['toobig'], c['proc'])
print('\ngive-ups by code:', dict(give)); print('\npatterns whose C the set changed:'); print('; '.join(f'{k} {v}' for k, v in sorted(own.items())))
print('\nstamps:'); print('; '.join(f'{k} {v}' for k, v in sorted(st.items()) if not re.search(r'REQ_HANDOFF "-?\d', k)))

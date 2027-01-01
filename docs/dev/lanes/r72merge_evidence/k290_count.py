"""r72merge k290_count.py NEW R71: over R-71's 684 timed rows, count K290's range-test line in NEW's and R71's forced
(--memfn=walk-rotated) texts, by the artifact's RX_ENGINE. Compile only. Result (Mac, 2027-01-01): k290_count.txt."""
import collections, csv, os, subprocess, sys
NEW, R71 = sys.argv[1:3]
POP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'r71_evidence', 'time', 'pop.tsv')
un = lambda s: s.encode('latin-1').decode('unicode_escape').encode('latin-1')
K = '    if (search_from > subject_length) return 0;'
c = collections.Counter()
for u in csv.DictReader(open(POP, encoding='latin-1'), delimiter='\t', quoting=3):
    fl = ['--no-captures'] * (u['set'] == 'nocap') + ['-i'] * (u['icase'] == '1') + ['-e', 'utf8'] * (u['enc'] == 'utf8')
    t = [subprocess.run([b, *fl, '--memfn=walk-rotated', '-p', 'rx', '--features', 'all', '-o', '-', '--pattern',
                         un(u['pattern_esc'])], capture_output=True, check=True).stdout.decode('latin-1') for b in (NEW, R71)]
    eng = next(l for l in t[0].split('\n') if l.startswith('#define RX_ENGINE '))
    c[(eng, t[0].count(K), t[1].count(K))] += 1
print('rows  (engine, K290 lines in NEW forced, K290 lines in R71 forced)')
for k, v in sorted(c.items()): print(v, k)

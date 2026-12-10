import json, sys, glob, statistics, collections
pat = sys.argv[1]; subj = sys.argv[2:] 
files = sorted(glob.glob('/home/pcrec/projects/pcrec-bench/store/records/capability@0.2/*/*ryzen7700x__20261019T*.jsonl') + glob.glob('/home/pcrec/projects/pcrec-bench/store/records/capability@0.2/*/*ryzen7700x__20261020T*.jsonl') + glob.glob('/home/pcrec/projects/pcrec-bench/store/records/capability@0.4/pcrec_6a59f8296*/*.jsonl') + glob.glob('/home/pcrec/projects/pcrec-bench/store/records/capability@0.2/vectorscan_5.4.11_block-som*/*.jsonl') + glob.glob('/home/pcrec/projects/pcrec-bench/store/records/capability@0.2/pcrec_7388f1c0*/*.jsonl'))
for f in files:
    if 'pcrec_6b2dbd3e' in f: continue
    rows = collections.defaultdict(list); info = {}
    with open(f) as fh:
        h = json.loads(fh.readline()); tid = h['testee']['testee_id']; mach = h['environment']['machine_id']
        for l in fh:
            r = json.loads(l)
            if r['kind'] != 'match' or r['pattern_id'] != pat or r['regime'] != 'large-subject-throughput': continue
            if subj and r['subject_id'] not in subj: continue
            if 'timing' in r: rows[r['subject_id']].append(r['timing']['elapsed_ns']/r['timing']['iterations'])
            info[r['subject_id']] = (r['match_outcome'], r.get('consumed_length'))
    for s in sorted(rows):
        print(f"{tid[:45]:45} {mach:14} {s:22} {statistics.median(rows[s]):12.1f} ns  {info[s]}")

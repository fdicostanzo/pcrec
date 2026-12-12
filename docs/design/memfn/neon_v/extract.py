import re, sys
outp, pre = sys.argv[1], sys.argv[2]
out = []
for path, k in zip(sys.argv[3::2], sys.argv[4::2]):
    t = open(path).read()
    m = re.search(r'static inline __attribute__\(\(always_inline, unused\)\) int (rx_mf1_vs0__body)\(.*?\n\}\n', t, re.S)
    out.append(m.group(0).replace('rx_mf1_vs0__body', pre + '_' + k))
open(outp, 'w').write('\n'.join(out))

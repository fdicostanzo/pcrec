import re, sys, os, shutil
src, out, var, ids = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
T = {
 # A: P1 with the outer step first: for (;; P++)
 'A': "{{ const unsigned char *P = {start}, *L = {lim}; for (;; P++) {{ while (P < L && !({stop})) P++; if (!(P < L)) break; C = (size_t)(P - S); if (!({bound})) break; if WT(S, N, C) {{ F = 1; break; }} }} }} ",
 # B: P1 without the stop-path bound (is the bound what moves gcc's layout?)
 'B': "{{ const unsigned char *P = {start}, *L = {lim}; for (;;) {{ while (P < L && !({stop})) P++; if (!(P < L)) break; C = (size_t)(P - S); if WT(S, N, C) {{ F = 1; break; }} P++; }} }} ",
 # C: the walk once, the stop block jumping back to it by goto (step shared only through the label)
 'C': "{{ const unsigned char *P = {start}, *L = {lim}; for (;;) {{ while (P < L && !({stop})) P++; if (!(P < L)) break; C = (size_t)(P - S); if (!({bound})) break; if WT(S, N, C) {{ F = 1; break; }} if (!(++P < L)) break; }} }} ",
 # D: do-while walk with the first test before it
 'D': "{{ const unsigned char *P = {start}, *L = {lim}; if (P < L) for (;;) {{ if (!({stop})) {{ if (++P < L) continue; break; }} C = (size_t)(P - S); if (!({bound})) break; if WT(S, N, C) {{ F = 1; break; }} if (!(++P < L)) break; }} }} ",
}
for i in ids:
    t = open(os.path.join(src, i + '.c'), encoding='latin-1').read()
    m = re.search(r'#define RX_MF1_WL\(rx_mf1_s, rx_mf1_n, rx_mf1_c, rx_mf1_f\) \{ const unsigned char \*rx_mf1_p = (.*?), \*rx_mf1_l = (.*?); for \(;;\) \{ while \(rx_mf1_p < rx_mf1_l && !\((.*)\)\) rx_mf1_p\+\+; if \(!\(rx_mf1_p < rx_mf1_l\)\) break; rx_mf1_c = \(size_t\)\(rx_mf1_p - rx_mf1_s\); if \(!\((.*?)\)\) break; if RX_MF1_WT', t)
    os.makedirs(os.path.join(out, 'c', var), exist_ok=True)
    if m:
        body = T[var].format(start=m.group(1).replace('rx_mf1_s','S').replace('rx_mf1_c','C').replace('rx_mf1_n','N'), lim=m.group(2).replace('rx_mf1_s','S').replace('rx_mf1_n','N'), stop=m.group(3).replace('rx_mf1_p','P'), bound=m.group(4).replace('rx_mf1_c','C').replace('rx_mf1_n','N'))
        body = re.sub(r'\bWT\(', 'RX_MF1_WT(', body)
        for a, b in (('P', 'rx_mf1_p'), ('L', 'rx_mf1_l'), ('S', 'rx_mf1_s'), ('N', 'rx_mf1_n'), ('C', 'rx_mf1_c'), ('F', 'rx_mf1_f')):
            body = re.sub(r'\b%s\b' % a, b, body)
        line = '#define RX_MF1_WL(rx_mf1_s, rx_mf1_n, rx_mf1_c, rx_mf1_f) ' + body
        t = t[:m.start()] + line + t[t.index('\n', m.start()):]
    open(os.path.join(out, 'c', var, i + '.c'), 'w', encoding='latin-1').write(t)
    shutil.copy(os.path.join(src, i + '.h'), os.path.join(out, 'c', var, i + '.h'))

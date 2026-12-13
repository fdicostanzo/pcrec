# route-stamp census over the pcrec capability record (plain form) + per-class loss mass from the bench's comp_cells.tsv
import json,glob,collections,csv,math
f=glob.glob('/home/pcrec/projects/pcrec-bench/store/records/capability@0.4/pcrec_8ebbb8813_auto-caps-simdna/*20261213T102225Z*')[0]
st={}
for l in open(f):
    d=json.loads(l)
    if d['kind']=='compile' and d.get('form') in (None,'plain') and d.get('engine_metadata'): st[d['pattern_id']]=d['engine_metadata']
sc=sorted(p for p,m in st.items() if m.get('dfa_prefilter') in ('byte-class','first-class-bounded','first-class') or m.get('vm_start_scan')=='first-class')
print(len(st),'patterns;',len(sc),'with a scalar class-table start scan:',' '.join(sc))
ow=sorted(p for p,m in st.items() if m.get('req_why')=='one-attempt'); print(len(ow),'one-attempt:',' '.join(ow))
cls={'C1':'high-byte-run quoted-delim-match','C2':'wild-codegrammar-json-constant wild-waf-crs-942140-dbnames wild-waf-crs-942270-union-select wild-semdiv-altorder-foo-foobar-rustregex file-ext-order keyword-prefix-order wild-secrets-github-pat wild-waf-crs-942160-sleep-benchmark router-prefix-order wild-secrets-slack-webhook-url',
'C3':'wild-datetime-moment-iso8601 wild-validator-email-owasp','C4':'logparse-atomic-removed logparse-atomic pwd-strength-chain','C5':'wild-datetime-datefinder-alternation','C6':'wild-waf-crs-942360-concat-sqli',
'C7':'utf8-lead-no-cont phone-list-nested-plus balanced-parens-rec base10num-near-miss wild-validator-us-zip-owasp wild-validator-ipv4-owasp numeric-id-nested-plus phone-palindrome-6'}
p2c={p:c for c,ps in cls.items() for p in ps.split()}
agg=collections.defaultdict(lambda:[0,0,0.0,0.0])
for x in csv.DictReader(open('/home/pcrec/projects/pcrec-bench/docs/dev/measurements/2026-12-13-b156read/comp_cells.tsv'),delimiter='\t'):
  ls=[float(x[e+'_ratio']) for e in ['pcre2-jit','re2','rust','vs-som'] if x[e+'_status']=='LOSS']
  if not ls: continue
  a=agg[p2c[x['pattern']]]; a[0]+=1; a[1]+=len(ls); a[2]=max(a[2],max(ls)); a[3]+=math.log2(max(ls))
for c in sorted(agg): print(c,'cells',agg[c][0],'engine-cells',agg[c][1],'worst x%.3f'%agg[c][2],'mass %.2f'%agg[c][3])

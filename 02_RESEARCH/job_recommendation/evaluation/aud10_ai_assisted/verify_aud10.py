import csv, json, hashlib, random, math, sys, zipfile, io
from pathlib import Path
from collections import Counter
P=Path(__file__).resolve().parent
def read(n):
    with (P/n).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def sha(b): return hashlib.sha256(b).hexdigest()
for x in read('SHA256_MANIFEST.csv'):
    b=(P/x['relative_path']).read_bytes(); assert len(b)==int(x['size_bytes']) and sha(b)==x['sha256'], x
m=json.loads((P/'AUD10_sampling_manifest.json').read_text()); s=json.loads((P/'AUD10_AI_ASSISTED_SUMMARY.json').read_text())
r=read('AUD10_AI_ASSISTED_REVIEW_100.csv'); e=read('AUD10_sample_evidence.csv'); c=read('ESCO_CONCEPT_REFERENCE_SUBSET.csv')
keys=lambda x:(x['job_id'],x['conceptUri'])
assert len(r)==len(e)==m['sample_size']==100
assert len({x['sample_id'] for x in r})==len({keys(x) for x in r})==100
assert {x['sample_id']:keys(x) for x in r}=={x['sample_id']:keys(x) for x in e}
assert {keys(x)[1] for x in r}=={x['conceptUri'] for x in c}
indices=set(random.Random(m['seed']).sample(range(1,m['population']+1),m['sample_size']))
assert indices=={int(x['source_row_1_based']) for x in e}
counts=Counter(x['ai_judgment'] for x in r); assert counts==s['counts']
assert Counter(x['error_category'] for x in r if x['ai_judgment']!='SUPPORTED')==s['error_categories']
for field,k,n in [('conservative_contextual_support_ai',counts['SUPPORTED'],100),('determinate_only_semantic_precision_ai',counts['SUPPORTED'],100-counts['UNCERTAIN']),('uncertain_fraction_ai',counts['UNCERTAIN'],100),('unsupported_fraction_ai',counts['UNSUPPORTED'],100)]:
    z=1.959963984540054; p=k/n; den=1+z*z/n; center=(p+z*z/(2*n))/den; half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den
    v=s[field]; assert (k,n)==(v['numerator'],v['denominator']); assert abs(p-v['estimate'])<1e-10; assert all(abs(a-b)<1e-8 for a,b in zip((center-half,center+half),v['nominal_wilson_95_ci']))
    print(field, k,n,p,center-half,center+half)
if len(sys.argv)>1:
    source=Path(sys.argv[1]); assert sha(source.read_bytes())==m['source_archive_sha256']
    expected={int(x['source_row_1_based']):keys(x) for x in e}
    with zipfile.ZipFile(source) as z, z.open(m['source_relationship_member']) as f:
        for i,x in enumerate(csv.DictReader(io.TextIOWrapper(f,encoding='utf-8-sig',newline='')),1):
            if i in expected: assert keys(x)==expected[i]
        assert i==m['population']
    print('Source relationship rows: PASS')
else: print('Original source archive not supplied; source row contents not rechecked.')
print('Frozen evidence, sample indices and statistics: PASS')

"""Read-only AUD-11 verification of original inputs; writes derived evidence only."""
from pathlib import Path
import hashlib, json
import pandas as pd
ROOT=Path(__file__).resolve().parent
S=ROOT/'original_sources'
def load(name): return pd.read_csv(S/name,dtype=str,keep_default_na=False)
def sha(name): return hashlib.sha256((S/name).read_bytes()).hexdigest()
def keys(d,cols): return set(d[cols].itertuples(index=False,name=None))
a=load('esco_course_mapping_approved.csv')
o=load('original_approved_mapping.csv')
r=load('review_decisions.csv')
c=load('review_candidates.csv')
p=load('operational_top5_missing_skill_priorities.csv')
catalog=load('course_catalog_prepared.csv')
e=load('clean_skills.csv')
m=load('FINAL_ALL_FILES_SHA256.csv')
inv=pd.read_csv(ROOT/'source_inventory.csv',dtype=str)
q=load('course_mapping_quality_report.csv').set_index('metric')['value'].astype(float)
ap=r[r.review_decision.eq('approved')]
k=['course_id','conceptUri']
pk=['resume_id','conceptUri']
ck=['candidate_id','course_id','conceptUri']
covered=p.conceptUri.isin(a.conceptUri)
checks={}
def check(name,ok):
    checks[name]=bool(ok)
    print(('PASS' if ok else 'FAIL')+' '+name)
def manifest_match(name):
    rows=m[m.relative_path.str.endswith('/'+name)]
    return len(rows)==1 and rows.iloc[0].sha256==sha(name) and int(rows.iloc[0].size_bytes)==(S/name).stat().st_size
check('All copied source bytes match recorded inventory',all(sha(x.copied_filename)==x.sha256 for x in inv.itertuples()))
check('Priority file matches historical root manifest',manifest_match('operational_top5_missing_skill_priorities.csv'))
check('Task5 mapping matches historical root manifest',manifest_match('esco_course_mapping_approved.csv'))
check('Candidate IDs unique in candidates and decisions',not c.candidate_id.duplicated().any() and not r.candidate_id.duplicated().any())
check('Candidate key alignment',keys(c,ck)==keys(r,ck))
check('Decision statuses valid',r.review_decision.isin(['approved','pending','rejected']).all())
check('Approved keys identical across both mappings and review register',keys(a,k)==keys(o,k)==keys(ap,k))
check('Approved candidate identities align',keys(a,ck)==keys(ap,ck))
check('No duplicate approved pair keys',not a.duplicated(k).any() and not o.duplicated(k).any() and not ap.duplicated(k).any())
check('All mapping rows approved',a.approved_for_recommendations.str.lower().eq('true').all() and a.human_review_status.eq('approved').all())
check('Approval metadata present',ap[['reviewer','reviewed_at','review_notes','review_confidence']].ne('').all().all())
check('Review confidence valid',pd.to_numeric(ap.review_confidence,errors='coerce').between(0.01,1).all())
check('Review dates parse',pd.to_datetime(ap.reviewed_at,errors='coerce').notna().all())
check('Approved course IDs in unique catalog',not catalog.course_id.duplicated().any() and a.course_id.isin(catalog.course_id).all())
check('Approved and priority URIs in unique ESCO reference',not e.conceptUri.duplicated().any() and a.conceptUri.isin(e.conceptUri).all() and p.conceptUri.isin(e.conceptUri).all())
check('No duplicate priority keys',not p.duplicated(pk).any())
check('Candidate source counts reconcile',len(c)==int(q['exact_lexical_mapping_rows'])+int(c.candidate_source.eq('ambiguous_alias').sum())+int(q['candidate_review_course_skill_rows']))
check('Saved course skill classification totals reconcile',q['unique_course_skill_rows']==q['exact_lexical_mapping_rows']+q['ambiguous_course_skill_rows']+q['unmatched_course_skill_rows'])
check('Coverage partitions all priorities',int(covered.sum())+int((~covered).sum())==len(p))
aa=a.sort_values(k).reset_index(drop=True); oo=o.sort_values(k).reset_index(drop=True)
different=[col for col in aa if not aa[col].equals(oo[col])]
check('Mapping versions equal except quality-score string formatting',set(different)<= {'course_data_quality_score'} and pd.to_numeric(aa.course_data_quality_score).eq(pd.to_numeric(oo.course_data_quality_score)).all())
# Compare numeric values independent of dtype

check('Approved quality scores equal catalog values',pd.to_numeric(a.course_data_quality_score).eq(pd.to_numeric(a.course_id.map(catalog.set_index('course_id').course_data_quality_score))).all())
result={'scope':'Historical Operational Option B; not v1.2', 'catalog_courses':len(catalog),'esco_reference_concepts':len(e),
'candidate_records':len(c),'candidate_sources':{k:int(v) for k,v in c.candidate_source.value_counts().items()},
'review_decisions':{k:int(v) for k,v in r.review_decision.value_counts().items()},
'approved_pairs':len(a),'approved_courses':a.course_id.nunique(),'approved_concepts':a.conceptUri.nunique(),
'approved_methods':{k:int(v) for k,v in a.match_method.value_counts().items()},
'priority_records':len(p),'priority_distinct_concepts':p.conceptUri.nunique(),
'covered_priority_records':int(covered.sum()),'uncovered_priority_records':int((~covered).sum()),
'covered_distinct_concepts':p.loc[covered,'conceptUri'].nunique(),'uncovered_distinct_concepts':p.loc[~covered,'conceptUri'].nunique(),
'priority_coverage_pct':float(covered.mean()*100),'distinct_concept_coverage_pct':float(p.loc[covered,'conceptUri'].nunique()/p.conceptUri.nunique()*100),
'checks_passed':sum(checks.values()),'checks_total':len(checks),'checks':checks}
print(json.dumps(result,indent=2))
(ROOT/'verification_summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
pd.DataFrame([{'check':k,'status':'PASS' if v else 'FAIL'} for k,v in checks.items()]).to_csv(ROOT/'verification_checks.csv',index=False)
per=p.groupby(['conceptUri','esco_skill'],dropna=False).size().rename('priority_records').reset_index()
per['approved_course_count']=per.conceptUri.map(a.groupby('conceptUri').course_id.nunique()).fillna(0).astype(int)
per['covered']=per.approved_course_count.gt(0)
per.sort_values(['covered','priority_records','conceptUri'],ascending=[True,False,True]).to_csv(ROOT/'coverage_by_esco_concept.csv',index=False)
# The two strict quality-score comparisons expose an actual source limitation.
if not all(checks.values()):
    raise SystemExit(1)

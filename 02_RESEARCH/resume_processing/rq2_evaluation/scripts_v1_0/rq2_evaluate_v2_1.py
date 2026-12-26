#!/usr/bin/env python3
"""RQ2 evaluation, Protocol v2.1. Scoring identical to rq2_evaluate_v2.py (rq2_shared_v2.py); the reference is the
Primary-Annotated Reference (adjudication_status = primary_annotated), not an adjudicated ground truth.
python rq2_evaluate_v2.py --ground-truth FINAL_GROUND_TRUTH_TEMPLATE_120.csv \
  --predictions FROZEN_SYSTEM_PREDICTIONS_DO_NOT_SHARE.csv \
  --freeze ORIGINAL_FREEZE_VERIFIED_v2.json --outdir results
"""
import csv,hashlib,json,argparse,sys
from pathlib import Path
from collections import Counter,defaultdict
from rq2_shared_v2 import FIELDS,UNJUDGEABLE,norm,validate_cell,compare_items,scores,split_items

def readcsv(p):
 with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def shafile(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--ground-truth',type=Path,required=True);ap.add_argument('--predictions',type=Path,required=True);ap.add_argument('--freeze',type=Path,required=True);ap.add_argument('--esco-reference',type=Path,default=Path(__file__).with_name('ESCO_PREFERRED_LABELS_REFERENCE.csv'));ap.add_argument('--outdir',type=Path,required=True);a=ap.parse_args()
 fm=json.loads(a.freeze.read_text(encoding='utf-8'))
 if shafile(a.predictions)!=fm['frozen_prediction_snapshot_sha256']:sys.exit('ERROR: Frozen prediction hash does not match freeze manifest. NO METRICS PRODUCED.')
 p=readcsv(a.predictions);g=readcsv(a.ground_truth)
 pid={x['resume_id'] for x in p};gid={x['resume_id'] for x in g}
 if len(p)!=120 or len(g)!=120 or len(pid)!=120 or pid!=gid:sys.exit('ERROR: expected identical sets of 120 IDs. NO METRICS PRODUCED.')
 pending=[x['resume_id'] for x in g if x['adjudication_status']!='primary_annotated']
 if pending:sys.exit(f'ERROR: {len(pending)} reference records not marked primary_annotated. NO METRICS PRODUCED.')
 reference_labels={norm(r['preferredLabel']) for r in readcsv(a.esco_reference)}
 errors=[]
 for r in g:
  for f in FIELDS:
   errors.extend(f'{r["resume_id"]}: '+e for e in validate_cell(f,r.get('status_'+f,''),r.get('gt_'+f,''),r.get('adjudication_notes','')))
   if r.get('status_'+f)=='NOT_REVIEWED':errors.append(f'{r["resume_id"]}: {f}: NOT_REVIEWED field in finalized case')
   if f=='skills' and r.get('status_skills')=='PRESENT':
    for label in split_items(r['gt_skills'],'skills'):
     if label not in reference_labels:errors.append(f'{r["resume_id"]}: skill GT not in locked ESCO preferred-label reference: {label!r}')
 if errors:sys.exit('ERROR: ground-truth validation failed; NO METRICS PRODUCED. First 20 issues:\n'+'\n'.join(errors[:20]))
 gmap={r['resume_id']:r for r in g};stats={f:{'tp':0,'fp':0,'fn':0,'tn':0,'n_judgeable':0,'exclusions':Counter(),'status_counts':Counter(),'category_counts':defaultdict(lambda:Counter())} for f in FIELDS}
 error_rows=[]
 for p0 in p:
  rid=p0['resume_id'];g0=gmap[rid];cat=p0.get('category_metadata','unavailable')
  for field in FIELDS:
   st=g0['status_'+field];s=stats[field];s['status_counts'][st]+=1
   if st in UNJUDGEABLE:
    s['exclusions'][st]+=1;continue
   assert st in ('PRESENT','ABSENT')
   s['n_judgeable']+=1
   tp,fp,fn,tn,fp_items,fn_items=compare_items(p0.get('pred_'+field,''),g0['gt_'+field],field)
   for key,v in [('tp',tp),('fp',fp),('fn',fn),('tn',tn)]:s[key]+=v;s['category_counts'][cat][key]+=v
   if fp or fn:error_rows.append({'resume_id':rid,'category_metadata':cat,'field':field,'gt_status':st,'false_positive_items':json.dumps(fp_items,ensure_ascii=False),'false_negative_items':json.dumps(fn_items,ensure_ascii=False)})
 a.outdir.mkdir(parents=True,exist_ok=True)
 result={'status':'PRIMARY-ANNOTATED REFERENCE (not adjudicated) - RQ2 v2.1 strict matching','n_resumes':120,'evaluation_policy':'ESCO preferred label strict; employment dates strict text; whole triplet records; education unknown = no prediction; summary true-positive detection; excluded unjudgeable fields reported', 'field_metrics':{}}
 for field,raw in stats.items():
  tp,fp,fn,tn=[raw[k] for k in ('tp','fp','fn','tn')]
  result['field_metrics'][field]={'n_judgeable':raw['n_judgeable'],'n_excluded':sum(raw['exclusions'].values()),'excluded_by_reason':dict(raw['exclusions']),'status_counts':dict(raw['status_counts']),'tp':tp,'fp':fp,'fn':fn,**({'tn':tn} if field=='summary_present' else {}),**scores(tp,fp,fn),'category_counts':{cat:dict(c) for cat,c in raw['category_counts'].items()}}
 if error_rows:
  with (a.outdir/'FIELD_ERRORS_BY_RESUME.csv').open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.DictWriter(f,fieldnames=list(error_rows[0]));w.writeheader();w.writerows(error_rows)
 (a.outdir/'RQ2_RESULTS_STRICT_v2.json').write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
 print(json.dumps({'status':result['status'],'field_metrics':{k:{kk:v[kk] for kk in ('n_judgeable','n_excluded','precision','recall','f1')} for k,v in result['field_metrics'].items()}},indent=2))
if __name__=='__main__':main()

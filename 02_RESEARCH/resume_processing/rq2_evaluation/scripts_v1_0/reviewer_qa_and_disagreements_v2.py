#!/usr/bin/env python3
"""Coordinator-only blinded review check. NEVER reads predictions or gives them to annotators."""
import csv,json,sys,argparse
from pathlib import Path
from collections import Counter,defaultdict
from rq2_shared_v2 import FIELDS,UNJUDGEABLE,norm,validate_cell,split_items

def load(p):
 with open(p,encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def writer(path,rows,cols):
 with open(path,'w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=cols);w.writeheader();w.writerows(rows)
def kappa(xy):
 n=len(xy)
 if n==0:return None
 obs=sum(x==y for x,y in xy)/n
 cx=Counter(x for x,_ in xy);cy=Counter(y for _,y in xy)
 p_exp=sum(cx[k]/n*cy[k]/n for k in set(cx)|set(cy))
 return ((obs-p_exp)/(1-p_exp)) if 1-p_exp>1e-12 else (1.0 if obs==1.0 else None)
def canonical_value(r,f):
 s=r.get('status_'+f,'');v=r.get('gt_'+f,'')
 if s=='PRESENT':return tuple(sorted(split_items(v,f)))
 if s=='ABSENT':return ('__NONE__',)
 return (norm(v),)
def main():
 ap=argparse.ArgumentParser()
 for flag in ['layan-first','layan-second','salma-first','salma-second','assignments','outdir']:ap.add_argument('--'+flag,required=True,type=Path)
 a=ap.parse_args();a.outdir.mkdir(parents=True,exist_ok=True)
 assign=load(a.assignments);amap={r['resume_id']:r for r in assign};assert len(amap)==120
 files={'Layan_first':a.layan_first,'Layan_second':a.layan_second,'Salma_first':a.salma_first,'Salma_second':a.salma_second};data={k:load(v) for k,v in files.items()};errors=[]
 for key,rows in data.items():
  reviewer,role=key.split('_');col='primary_reviewer' if role=='first' else 'secondary_reviewer';expected=60 if role=='first' else 18
  if len(rows)!=expected:errors.append(f'{key}: {len(rows)} rows, expected {expected}')
  ids={r['resume_id'] for r in rows}
  if len(ids)!=len(rows):errors.append(f'{key}: duplicate resume IDs')
  ids_expected={r['resume_id'] for r in assign if r[col]==reviewer}
  if ids!=ids_expected:errors.append(f'{key}: assigned IDs differ from manifest')
  for r in rows:
   rid=r['resume_id']
   if r.get('reviewer_id')!=reviewer:errors.append(f'{key}/{rid}: reviewer ID changed')
   finished=all(r.get('status_'+f)!='NOT_REVIEWED' for f in FIELDS)
   if r.get('annotation_status')=='completed' and not finished:errors.append(f'{key}/{rid}: completed despite unfinished fields')
   if r.get('annotation_status') not in ('pending','completed'):errors.append(f'{key}/{rid}: invalid annotation status')
   for f in FIELDS:
    for e in validate_cell(f,r.get('status_'+f,''),r.get('gt_'+f,''),r.get('review_notes','')):errors.append(f'{key}/{rid}: {e}')
  
 first={r['resume_id']:r for r in data['Layan_first']+data['Salma_first']}
 second={r['resume_id']:r for r in data['Layan_second']+data['Salma_second']}
 if len(first)!=120 or len(second)!=36:errors.append('Unexpected unique primary or double-reviewed resume count')
 d=[];agreed=Counter();eligible=Counter();cats={'education_level':[],'summary_present':[]}
 for rid,r2 in second.items():
  r1=first.get(rid)
  if r1 is None:errors.append(f'Secondary ID {rid} not in primaries');continue
  if r1['reviewer_id']==r2['reviewer_id']:errors.append(f'Same primary and secondary reviewer {rid}')
  if r1.get('annotation_status')!='completed' or r2.get('annotation_status')!='completed':continue
  for f in FIELDS:
   s1,s2=r1['status_'+f],r2['status_'+f]
   eq=(s1==s2 and canonical_value(r1,f)==canonical_value(r2,f))
   eligible[f]+=1;agreed[f]+=int(eq)
   if f in cats and s1 in ('PRESENT','ABSENT') and s2 in ('PRESENT','ABSENT'):
    cats[f].append((str(canonical_value(r1,f)),str(canonical_value(r2,f))))
   if not eq or s1 in UNJUDGEABLE or s2 in UNJUDGEABLE:
    d.append({'resume_id':rid,'field':f,'reviewer_1':r1['reviewer_id'],'status_1':s1,'value_1':r1['gt_'+f],'reviewer_2':r2['reviewer_id'],'status_2':s2,'value_2':r2['gt_'+f],'disagreement_reason':'different labels/statuses' if not eq else 'both/one unjudgeable - adjudicate', 'final_status':'','final_value':'','sereen_notes':''})
 cols=['resume_id','field','reviewer_1','status_1','value_1','reviewer_2','status_2','value_2','disagreement_reason','final_status','final_value','sereen_notes']
 writer(a.outdir/'DISAGREEMENTS_FOR_SEREEN_COORDINATOR_ONLY.csv',d,cols)
 status={'completed_primary_reviews':sum(r.get('annotation_status')=='completed' for r in first.values()),'completed_secondary_reviews':sum(r.get('annotation_status')=='completed' for r in second.values()),'field_exact_agreement':{f:agreed[f]/eligible[f] if eligible[f] else None for f in FIELDS},'cohen_kappa_categorical':{f:kappa(cats[f]) for f in cats},'n_adjudication_queue_fields':len(d),'validation_errors':errors,'warning':'These are reviewer agreement metrics only, never extraction Precision/Recall/F1. No predictions read.'}
 (a.outdir/'REVIEWER_QA_AND_AGREEMENT_v2.json').write_text(json.dumps(status,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(status,ensure_ascii=False,indent=2))
 if errors:sys.exit('Review sheet errors must be corrected before adjudication')
if __name__=='__main__':main()

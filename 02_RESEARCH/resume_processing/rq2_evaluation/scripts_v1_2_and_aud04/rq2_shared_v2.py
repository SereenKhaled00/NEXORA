"""RQ2 v2 annotation field statuses and strict scoring helpers. Evaluation policy only."""
from __future__ import annotations
from collections import Counter
import unicodedata,re
FIELDS=('skills','education_level','job_titles','dates','employment_records','summary_present')
STATUSES=('NOT_REVIEWED','PRESENT','ABSENT','AMBIGUOUS','UNREADABLE','UNKNOWN_EDUCATION')
UNJUDGEABLE=('AMBIGUOUS','UNREADABLE','UNKNOWN_EDUCATION')
EDU=('doctorate','master','bachelor','associate','diploma_or_school')
NONE='__NONE__'
def norm(s):
    return re.sub(r'\s+',' ',unicodedata.normalize('NFKC',str(s)).strip().casefold())
def split_items(raw,field):
    s=str(raw).strip()
    if not s or s==NONE: return []
    if field=='education_level':
        return [] if norm(s)=='unknown' else [norm(s)]
    if field=='summary_present':
        return ['true'] if norm(s)=='true' else []
    parts=[norm(t) for t in s.split(' | ') if norm(t)]
    return sorted(set(parts)) if field=='skills' else parts

def validate_cell(field,status,gt,notes=''):
    errors=[]
    if status not in STATUSES: return [f'{field}: unknown status {status!r}']
    value=str(gt).strip()
    if status=='NOT_REVIEWED':
        if value:errors.append(f'{field}: NOT_REVIEWED requires blank gt')
    elif status=='ABSENT':
        if value!=('false' if field=='summary_present' else NONE):errors.append(f'{field}: ABSENT requires {"false" if field=="summary_present" else NONE}')
    elif status=='PRESENT':
        if not value or value in (NONE,'unknown'): errors.append(f'{field}: PRESENT requires observed values')
        if field=='education_level' and value not in EDU:errors.append(f'{field}: invalid education degree {value!r}')
        if field=='summary_present' and norm(value)!='true':errors.append('summary_present: PRESENT requires true')
        if field=='employment_records':
            for item in value.split(' | '):
                if item.count('#')!=2:errors.append(f'employment_records: title#start#end required: {item[:80]}')
                if not any(norm(x) for x in item.split('#')):errors.append('employment_records: empty triplet invalid')
        if field in ('skills','job_titles','dates') and any(not norm(v) for v in value.split(' | ')):errors.append(f'{field}: empty list item')
    elif status=='UNKNOWN_EDUCATION':
        if field!='education_level':errors.append(f'{field}: UNKNOWN_EDUCATION is education only')
        if norm(value)!='unknown':errors.append(f'{field}: UNKNOWN_EDUCATION requires unknown')
        if not str(notes).strip():errors.append(f'{field}: explain unknown in review notes')
    elif status in ('AMBIGUOUS','UNREADABLE'):
        if value:errors.append(f'{field}: {status} requires blank gt')
        if not str(notes).strip():errors.append(f'{field}: {status} requires review note')
    return errors

def compare_items(pred,gt,field):
    p=Counter(split_items(pred,field));g=Counter(split_items(gt,field))
    m=p&g;fp=p-g;fn=g-p
    tp_n=sum(m.values()); fp_n=sum(fp.values()); fn_n=sum(fn.values())
    tn=1 if field=='summary_present' and not p and not g else 0
    return tp_n,fp_n,fn_n,tn,dict(fp),dict(fn)

def scores(tp,fp,fn):
    return {'precision':tp/(tp+fp) if (tp+fp)>0 else None,
            'recall':tp/(tp+fn) if (tp+fn)>0 else None,
            'f1':2*tp/(2*tp+fp+fn) if (2*tp+fp+fn)>0 else None}

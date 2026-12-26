"""AUD-10 automated evidence audit, not a reproduction of the original extractor."""
from pathlib import Path
from functools import lru_cache
from collections import Counter
import ast, hashlib, json, re, unicodedata, zipfile
import pandas as pd

ARCHIVE = 'NEXORA_Operational_V2_OPTION_B_FINAL_CORRECTED_HANDOFF.zip'
PREFIX = '05_Operational_V2_Release_Candidate/02_Inputs/'
REL = PREFIX + 'linkedin_esco_job_skill_relations_CONFIRMED.csv'
JOBS = PREFIX + 'job_profiles_with_esco_onet.csv'
HASHES = {
 'clean_skills.csv':'0d6375e04dda7c53f5596c1f8da434baebda66aa11e7ef6120b7af710b241d91',
 'skill_alias_lookup.csv':'1ba627973f69d42f42400b6dc4cb1794e9f4894bbc89b602a570f049f5bf3c0a',
 'job_esco_skill_excluded_relationships_audit.csv':'d3e983eae4447fd6da624342db5d7f7dbc625da70a5f04b67dced1008331c165'}

def sha(p):
    with open(p,'rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def norm(s):
    # Diagnostic policy only: Unicode NFKC, casefold, non-word separators.
    return ' '.join(re.sub(r'[\W_]+',' ',unicodedata.normalize('NFKC',s).casefold()).split())

@lru_cache(maxsize=100000)
def parse_aliases(s):
    try:
        v=ast.literal_eval(s)
        if not isinstance(v,list) or not v or any(not isinstance(x,str) or not norm(x) for x in v): return None
        return tuple(dict.fromkeys(norm(x) for x in v))
    except (SyntaxError, ValueError, TypeError): return None

def run(root):
    root=Path(root).resolve(); out=root/'evaluation/aud10_automated'; out.mkdir(parents=True,exist_ok=True)
    ref=root/'data/reference/aud10'; archive=root/'data/raw'/ARCHIVE
    assert sha(archive)=='18f837042540aaeee6a437711f87253c3a67b21c1ad69a9a8c13e11c010d84d7'
    for name,digest in HASHES.items(): assert sha(ref/name)==digest, name
    read=lambda p,**kw:pd.read_csv(p,dtype=str,keep_default_na=False,**kw)
    concepts=read(ref/'clean_skills.csv',usecols=['conceptUri','preferredLabel','skillType','reuseLevel'])
    aliases=read(ref/'skill_alias_lookup.csv',usecols=['conceptUri','alias','alias_type'])
    excluded=read(ref/'job_esco_skill_excluded_relationships_audit.csv',usecols=['job_id','conceptUri'])
    assert concepts.conceptUri.is_unique
    ref_labels=dict(zip(concepts.conceptUri,concepts.preferredLabel))
    alias_types={}; alias_owners={}
    for uri,alias,kind in aliases.itertuples(index=False,name=None):
        a=norm(alias)
        if a:
            alias_types.setdefault((uri,a),set()).add(kind)
            alias_owners.setdefault(a,set()).add(uri)
    excluded_pairs=set(excluded.itertuples(index=False,name=None))
    with zipfile.ZipFile(archive) as z:
        rel=read(z.open(REL))
        uri_values=rel.conceptUri.to_numpy(); alias_values=rel.matched_aliases.to_numpy()
        job_groups=rel.groupby('job_id',sort=False).indices
        job_ids=set(); seen=0; records=[]
        for chunk in read(z.open(JOBS),usecols=['job_id','title','description','required_skills'],chunksize=3000):
            for jid,title,description,requirements in chunk.itertuples(index=False,name=None):
                assert jid not in job_ids
                job_ids.add(jid)
                if jid not in job_groups: continue
                fields=tuple(' '+norm(t)+' ' for t in (title,description,requirements))
                for i in job_groups[jid]:
                    # use preloaded arrays for speed
                    uri=uri_values[i]; parsed=parse_aliases(alias_values[i]); seen+=1
                    if parsed is None:
                        records.append((int(i),)+ (False,)*10); continue
                    types=[alias_types.get((uri,a),set()) for a in parsed]
                    found=[any(' '+a+' ' in field for a in parsed) for field in fields]
                    records.append((int(i),True,all(bool(t) for t in types),any(bool(t) for t in types),any('preferred' in t for t in types),any('alternative' in t or 'alt' in t for t in types),any(len(alias_owners.get(a,set()))>1 for a in parsed),*found,any(found)))
            if len(job_ids)%30000==0: print('Scanned jobs:',len(job_ids))
    # Each record is one original relationship; preserve source ordering.
    evidence=pd.DataFrame(records,columns=['row_index','alias_list_valid','all_aliases_in_reference','any_alias_in_reference','has_preferred_alias','has_alternative_alias','has_ambiguous_reference_alias','found_in_title','found_in_description','found_in_required_skills','found_in_any_field']).sort_values('row_index').reset_index(drop=True)
    assert (evidence.row_index.to_numpy()==__import__("numpy").arange(len(rel))).all()
    del records
    evidence=pd.concat([rel.reset_index(drop=True),evidence],axis=1)
    print('Text scan complete:',seen)
    evidence['uri_in_reference']=evidence.conceptUri.isin(ref_labels)
    label_matches = { (u,s):norm(s)==norm(ref_labels.get(u,'')) for u,s in rel[['conceptUri','esco_skill']].drop_duplicates().itertuples(index=False,name=None)}
    evidence['label_matches_reference']=[label_matches[(u,s)] for u,s in zip(evidence.conceptUri,evidence.esco_skill)]
    evidence['excluded_for_skill_gap']=[(j,u) in excluded_pairs for j,u in zip(evidence.job_id,evidence.conceptUri)]
    generic=evidence.skillType.eq('digital competence area')
    observed_exclusions=set(evidence.loc[generic,['job_id','conceptUri']].itertuples(index=False,name=None))
    checks=[('Source rows',len(rel),878724),('Unique relationship pairs',int(rel.duplicated(['job_id','conceptUri']).sum()),0),('Reference concepts',len(concepts),13939),('Unknown ESCO URIs',int((~evidence.uri_in_reference).sum()),0),('Job universe',len(job_ids),123842),('Unknown relationship job IDs',len(set(rel.job_id)-job_ids),0),('Jobs with links',rel.job_id.nunique(),119626),('Scanned relationships',seen,len(rel)),('Generic digital area rows',int(generic.sum()),84),('Exact exclusion set agreement',observed_exclusions==excluded_pairs,True),('Skill-gap accepted relations',len(rel)-len(excluded_pairs),878640),('Evidence rows',len(evidence),len(rel))]
    qa=pd.DataFrame(checks,columns=['check','actual','expected']);qa['status']=['PASS' if a==b else 'FAIL' for a,b in zip(qa.actual,qa.expected)];qa.to_csv(out/'qa.csv',index=False)
    diagnostic_cols=['alias_list_valid','all_aliases_in_reference','any_alias_in_reference','has_preferred_alias','has_alternative_alias','has_ambiguous_reference_alias','found_in_title','found_in_description','found_in_required_skills','found_in_any_field','label_matches_reference']
    summary=pd.DataFrame([{'metric':c,'count':int(evidence[c].sum()),'denominator':len(evidence),'percentage':100*evidence[c].mean()} for c in diagnostic_cols]);summary.to_csv(out/'diagnostic_summary.csv',index=False)
    print('Writing evidence and diagnostics')
    evidence.to_csv(out/'relationship_textual_evidence.csv.gz',index=False,compression={'method':'gzip','mtime':0,'compresslevel':1})
    flagged=evidence.loc[~(evidence.alias_list_valid & evidence.all_aliases_in_reference & evidence.found_in_any_field & evidence.label_matches_reference)]
    flagged.to_csv(out/'diagnostic_flags.csv.gz',index=False,compression={'method':'gzip','mtime':0,'compresslevel':1})
    metadata={'source_archive_sha256':sha(archive),'reference_sha256':HASHES,'qa_passed':int(qa.status.eq('PASS').sum()),'qa_total':len(qa),'population':len(rel),'distinct_concepts':rel.conceptUri.nunique(),'flagged_relationships':len(flagged),'manual_semantic_review':'NOT_CONDUCTED','semantic_precision':None,'original_extraction_code':'NOT_RECOVERED','audit_status':'PARTIAL_PENDING_SUPERVISOR_ACCEPTANCE','ranking_inputs_changed':False,'text_rule':'NFKC + casefold + nonword-to-space + collapsed whitespace; whole normalized token sequence in title, description or required_skills; any recorded alias qualifies','limitation':'Textual/reference consistency only; not independent semantic relevance, original extraction reproduction, precision or recall.'}
    (out/'summary.json').write_text(json.dumps(metadata,indent=2),encoding='utf-8')
    manifest=pd.DataFrame([{'file':p.name,'sha256':sha(p),'size_bytes':p.stat().st_size} for p in sorted(out.iterdir()) if p.is_file() and p.name!='run_manifest.csv']);manifest.to_csv(out/'run_manifest.csv',index=False)
    print(qa.to_string(index=False));print(summary.to_string(index=False));print(json.dumps(metadata,indent=2));assert qa.status.eq('PASS').all();print('AUD-10 AUTOMATED VALIDATION: PASS');return metadata

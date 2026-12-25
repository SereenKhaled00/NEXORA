"""Independent-algorithm, not independent ground truth. Read only prior AUD09 archive."""
import argparse, hashlib, io, json, re, sys, zipfile, platform
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize
from threadpoolctl import threadpool_limits

def sha(b): return hashlib.sha256(b).hexdigest()
def run(archive, dest):
    dest.mkdir(parents=True,exist_ok=True)
    z=zipfile.ZipFile(archive)
    def csv(n): return pd.read_csv(z.open(n),dtype=str,keep_default_na=False)
    manifest=csv("SHA256_MANIFEST.csv")
    checks=[]
    def check(name, result, detail=""):
        checks.append(dict(check=name,status="PASS" if result else "FAIL",detail=str(detail)))
        if not result: raise AssertionError(name)
    for row in manifest.itertuples(index=False):
        b=z.read(row.relative_path)
        check("archive:"+row.relative_path,sha(b)==row.sha256 and len(b)==int(row.size_bytes))
    sample=csv("frozen_raw_sample_200.csv")
    results=csv("normalization_results_200.csv")
    candidates=csv("candidate_reference_details.csv")
    ref=csv("original_sources/02_FINAL_DATA/Task1_ESCO_Skills_Intelligence/Input_References/clean_skills.csv").sort_values("conceptUri").reset_index(drop=True)
    check("frozen sample exact alignment",sample.equals(results[sample.columns]))
    check("sample count and IDs",len(sample)==200 and sample.sample_id.is_unique)
    check("original status counts",results.mapping_status.value_counts().to_dict()=={"Unmapped":171,"Accepted":24,"Ambiguous":5})
    check("reference URI unique",len(ref)==13939 and ref.conceptUri.is_unique)
    check("all original candidates in reference",candidates.candidate_uri.isin(ref.conceptUri).all())
    expected={(x.sample_id,u) for x in results.itertuples() for u in json.loads(x.candidate_uris)}
    check("candidate completeness",expected==set(zip(candidates.sample_id,candidates.candidate_uri)) and len(expected)==len(candidates)==34)
    rr=ref.set_index("conceptUri")
    check("candidate preferred labels agree",all(rr.loc[x.candidate_uri,"preferredLabel"]==x.preferred_label for x in candidates.itertuples()))
    check("candidate description agreement",all(rr.loc[x.candidate_uri,"description"]==x.description and rr.loc[x.candidate_uri,"definition"]==x.definition and rr.loc[x.candidate_uri,"scopeNote"]==x.scope_note for x in candidates.itertuples()))
    text=ref[["description","definition","scopeNote"]].agg(" ".join,axis=1)
    q=sample.raw_phrase.tolist()
    with threadpool_limits(limits=1):
        v=TfidfVectorizer(lowercase=True,strip_accents="unicode",ngram_range=(1,2),token_pattern=r"(?u)\b\w+\b",stop_words="english",min_df=2,sublinear_tf=True,dtype=np.float64)
        x=v.fit_transform(text)
        qx=v.transform(q)
        svd=TruncatedSVD(n_components=100,n_iter=7,random_state=42)
        d=normalize(svd.fit_transform(x))
        e=normalize(svd.transform(qx))
        sim=np.clip(e@d.T,-1,1)
        char=TfidfVectorizer(analyzer="char_wb",ngram_range=(3,5),lowercase=True,strip_accents="unicode",sublinear_tf=True,dtype=np.float64)
        lab=char.fit_transform(ref.preferredLabel)
        qlab=char.transform(q)
        lexical=(qlab@lab.T).toarray()
    valid=(qx.getnnz(axis=1)>0)&(np.linalg.norm(e,axis=1)>1e-12)
    lvalid=qlab.getnnz(axis=1)>0
    check("finite similarity matrices",np.isfinite(sim).all() and np.isfinite(lexical).all())
    uri=ref.conceptUri.to_numpy(); labels=ref.preferredLabel.to_numpy()
    index={u:i for i,u in enumerate(uri)}
    # Stable sort; reference already ordered by URI. Never rank all-zero/OOV queries.
    rows=[]; cr=[]; top=[]; unm=[]
    for i,x in enumerate(results.itertuples(index=False)):
        cand=json.loads(x.candidate_uris)
        rank=np.argsort(-sim[i],kind="stable") if valid[i] else np.array([],dtype=int)
        lr=np.argsort(-lexical[i],kind="stable") if lvalid[i] and lexical[i].max()>0 else np.array([],dtype=int)
        positions={int(j):k+1 for k,j in enumerate(rank)}
        row=dict(sample_id=x.sample_id,raw_phrase=x.raw_phrase,mapping_status=x.mapping_status,original_uri=x.conceptUri,original_candidate_count=len(cand),lsa_status="Scored" if valid[i] else "Out_of_vocabulary",in_vocabulary_features=int(qx[i].nnz),lsa_top1_uri=uri[rank[0]] if len(rank) else "",lsa_top1_label=labels[rank[0]] if len(rank) else "",lsa_top1_score=float(sim[i,rank[0]]) if len(rank) else np.nan,lsa_top1_top2_margin=float(sim[i,rank[0]]-sim[i,rank[1]]) if len(rank) else np.nan,lexical_top1_uri=uri[lr[0]] if len(lr) else "",lexical_top1_label=labels[lr[0]] if len(lr) else "",lexical_top1_score=float(lexical[i,lr[0]]) if len(lr) else np.nan)
        if cand and valid[i]:
            ranks=[positions[index[u]] for u in cand]
            row.update(best_original_candidate_rank=min(ranks),any_original_candidate_top1=int(min(ranks)==1),any_original_candidate_top5=int(min(ranks)<=5),best_original_candidate_score=max(float(sim[i,index[u]]) for u in cand))
        else:
            row.update(best_original_candidate_rank=np.nan,any_original_candidate_top1=np.nan,any_original_candidate_top5=np.nan,best_original_candidate_score=np.nan)
        rows.append(row)
        for method,order,scores in [("description_lsa",rank,sim),("preferred_label_char_tfidf",lr,lexical)]:
            for k,j in enumerate(order[:5],1):
                top.append(dict(sample_id=x.sample_id,method=method,rank=k,conceptUri=uri[j],preferred_label=labels[j],score=float(scores[i,j]),original_candidate=int(uri[j] in cand)))
        for u in cand:
            j=index[u]
            cr.append(dict(sample_id=x.sample_id,raw_phrase=x.raw_phrase,mapping_status=x.mapping_status,candidate_uri=u,preferred_label=labels[j],description=rr.loc[u,"description"],lsa_score=float(sim[i,j]) if valid[i] else np.nan,lsa_global_rank=positions.get(j,np.nan),lexical_score=float(lexical[i,j]) if lvalid[i] else np.nan))
        if x.mapping_status=="Unmapped":
            phrase=x.raw_phrase
            words=re.findall(r"\b\w+\b",phrase)
            # Observable, exclusive surface patterns, not confirmed error causes.
            if not re.search(r"[A-Za-z]",phrase): flag="No ASCII letters"
            elif re.search(r"\b(?:and|or)\b|[/;]",phrase,re.I): flag="Coordination or slash"
            elif len(words)>6: flag="Long phrase (>6 tokens)"
            elif len(words)==1 and phrase.isupper(): flag="Uppercase single token"
            elif len(words)==1: flag="Other single token"
            else: flag="Other multi-token phrase"
            unm.append(dict(sample_id=x.sample_id,raw_phrase=phrase,surface_pattern=flag,word_tokens=len(words),lsa_status=row["lsa_status"],lsa_top1_label=row["lsa_top1_label"],lsa_top1_score=row["lsa_top1_score"],lexical_top1_label=row["lexical_top1_label"],lexical_top1_score=row["lexical_top1_score"]))
    df=pd.DataFrame(rows); cd=pd.DataFrame(cr); ud=pd.DataFrame(unm); td=pd.DataFrame(top)
    check("one diagnostic per frozen sample",len(df)==200 and df.sample_id.is_unique)
    check("all original candidates scored or abstained",len(cd)==34 and not cd.duplicated(["sample_id","candidate_uri"]).any())
    check("unmapped analysis complete",len(ud)==171)
    check("top retrieval ranks unique",not td.duplicated(["sample_id","method","rank"]).any())
    metrics=[]
    for status,group in df.groupby("mapping_status",sort=True):
        scored=group[group.lsa_status=="Scored"]; n=len(group)
        metrics.append(dict(mapping_status=status,total=n,scored=len(scored),abstained=n-len(scored),any_candidate_top1=int(scored.any_original_candidate_top1.sum()) if status!="Unmapped" else "",any_candidate_top5=int(scored.any_original_candidate_top5.sum()) if status!="Unmapped" else "",median_top1_score=scored.lsa_top1_score.median()))
    sens=[]
    for status,group in df.groupby("mapping_status",sort=True):
        scored=group[group.lsa_status=="Scored"]
        for t in [0.2,0.4,0.6,0.8]:
            sens.append(dict(mapping_status=status,threshold=t,total=len(group),scored=len(scored),top1_at_or_above=int((scored.lsa_top1_score>=t).sum()),original_candidate_at_or_above=int((scored.best_original_candidate_score>=t).sum()) if status!="Unmapped" else "",original_candidate_top1_and_at_or_above=int(((scored.any_original_candidate_top1==1)&(scored.best_original_candidate_score>=t)).sum()) if status!="Unmapped" else ""))
    # Ambiguity: score separation only, never resolves mapping.
    amb=[]
    for sid,g in cd[cd.mapping_status=="Ambiguous"].groupby("sample_id"):
        s=g.sort_values(["lsa_score","candidate_uri"],ascending=[False,True])
        amb.append(dict(sample_id=sid,raw_phrase=s.raw_phrase.iloc[0],candidate_count=len(s),highest_scored_original_candidate=s.preferred_label.iloc[0] if s.lsa_score.notna().all() else "",highest_score=s.lsa_score.iloc[0],second_score=s.lsa_score.iloc[1],margin=s.lsa_score.iloc[0]-s.lsa_score.iloc[1],operational_decision="Unchanged: Ambiguous"))
    check("all ambiguous cases retained",len(amb)==5)
    files={"phrase_diagnostics_200.csv":df,"original_candidate_diagnostics_34.csv":cd,"top5_retrieval.csv":td,"unmapped_diagnostics_171.csv":ud,"unmapped_surface_patterns.csv":ud.surface_pattern.value_counts().rename_axis("surface_pattern").reset_index(name="count"),"status_agreement_summary.csv":pd.DataFrame(metrics),"threshold_sensitivity.csv":pd.DataFrame(sens),"ambiguity_diagnostics.csv":pd.DataFrame(amb),"qa_checks.csv":pd.DataFrame(checks)}
    for n,f in files.items(): f.to_csv(dest/n,index=False,float_format="%.10f",lineterminator="\n")
    cfg=dict(archive_sha256=sha(Path(archive).read_bytes()),python=platform.python_version(),pandas=pd.__version__,numpy=np.__version__,scikit_learn=sklearn.__version__,model="Description-only LSA; word TF-IDF 1-2 grams, English stopwords, min_df=2, sublinear TF, SVD 100 dimensions, 7 iterations, random_state=42, cosine similarity",lexical_baseline="Preferred labels only, char_wb 3-5 grams TF-IDF cosine",reference_concepts=len(ref),vocabulary_size=len(v.vocabulary_),lsa_explained_variance=float(svd.explained_variance_ratio_.sum()),thresholds=[0.2,0.4,0.6,0.8],note="Same ESCO reference; not independent semantic ground truth. No human labels, no pretrained model, no mapping changes.")
    (dest/"configuration.json").write_text(json.dumps(cfg,indent=2)+"\n",encoding="utf-8")
    print(pd.DataFrame(metrics).to_string(index=False));print(ud.surface_pattern.value_counts().to_string()); print("QA",len(checks),"/",len(checks))
if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("archive",type=Path);ap.add_argument("output",type=Path);a=ap.parse_args();run(a.archive,a.output)

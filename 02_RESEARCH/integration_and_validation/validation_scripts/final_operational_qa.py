import argparse, hashlib, json, zipfile
from pathlib import Path
import pandas as pd

NAMES = [['job_profiles_runtime.csv', 'direct_recommendations.csv', 'career_opportunities.csv', 'accepted_onet_mappings.csv', 'resume_status.csv', 'resume_esco_skill_profiles.csv'], ['resume_profiles.csv', 'resume_jobs.csv', 'resume_esco_skills.csv'], ['direct_recommendations_runtime.csv', 'operational_top5_pair_skill_gap_summary.csv', 'operational_top5_skill_evidence_details.csv', 'operational_top5_missing_skill_priorities.csv', 'operational_top5_course_recommendations.csv', 'operational_top5_course_skill_explanations.csv', 'operational_top5_course_to_job_traceability.csv', 'job_esco_skill_profiles.csv']]
EXPECTED = {'job_profiles_runtime.csv': 123842, 'direct_recommendations.csv': 12355, 'career_opportunities.csv': 2105, 'accepted_onet_mappings.csv': 12288, 'resume_status.csv': 2476, 'resume_esco_skill_profiles.csv': 32099, 'resume_profiles.csv': 2481, 'resume_jobs.csv': 11733, 'resume_esco_skills.csv': 32099, 'direct_recommendations_runtime.csv': 12355, 'operational_top5_pair_skill_gap_summary.csv': 12355, 'operational_top5_skill_evidence_details.csv': 89825, 'operational_top5_missing_skill_priorities.csv': 56805, 'operational_top5_course_recommendations.csv': 22653, 'operational_top5_course_skill_explanations.csv': 22670, 'operational_top5_course_to_job_traceability.csv': 44780, 'job_esco_skill_profiles.csv': 123849}
def audit(paths):
    checks=[]
    def check(name, actual, expected):
        checks.append(dict(check=name,actual=actual,expected=expected,passed=bool(actual==expected)))
    data={}
    sources=[]
    for path, names in zip(paths,NAMES):
        with zipfile.ZipFile(path) as z:
            check(path.name+" CRC",z.testzip(),None)
            members=[i for i in z.infolist() if not i.is_dir()]
            check(path.name+" unique paths",len(set(i.filename for i in members)),len(members))
            for i in members:
                with z.open(i) as f:
                    digest=hashlib.file_digest(f,"sha256").hexdigest()
                sources.append(dict(archive=path.name,member=i.filename,bytes=i.file_size,sha256=digest))
            for n in names:
                matches=[i.filename for i in members if i.filename.endswith("/"+n)]
                if len(matches)!=1: raise ValueError(n)
                data[n]=pd.read_csv(z.open(matches[0]),low_memory=False)
                check(n+" rows",len(data[n]),EXPECTED[n])
    def d(n): return data[n+".csv"]
    def keys(df,cols): return set(df[cols].astype(str).itertuples(index=False,name=None))
    def unique(name,df,cols): check(name,int(df.duplicated(cols).sum()),0)
    def subset(name,left,right): check(name,len(left-right),0)
    r=d("resume_profiles"); j=d("job_profiles_runtime"); direct=d("direct_recommendations"); career=d("career_opportunities"); runtime=d("direct_recommendations_runtime")
    gap=d("operational_top5_pair_skill_gap_summary"); ev=d("operational_top5_skill_evidence_details"); pri=d("operational_top5_missing_skill_priorities"); course=d("operational_top5_course_recommendations"); exp=d("operational_top5_course_skill_explanations"); trace=d("operational_top5_course_to_job_traceability")
    pair=["resume_id","job_id"]; triple=pair+["rank"]
    for name,df,cols in [("resume",r,["ID"]),("job",j,["job_id"]),("direct",direct,pair),("career",career,pair),("runtime",runtime,pair),("gap",gap,pair),("evidence",ev,pair+["conceptUri"]),("priority",pri,["resume_id","conceptUri"]),("course",course,["resume_id","course_id"])]:
        unique(name+" unique",df,cols)
    for name,df in [("direct",direct),("career",career),("runtime",runtime),("gap",gap),("evidence",ev),("trace",trace)]:
        subset(name+" resume FK",keys(df,["resume_id"]),keys(r,["ID"]))
        subset(name+" job FK",keys(df,["job_id"]),keys(j,["job_id"]))
    check("direct career overlap",len(keys(direct,pair)&keys(career,pair)),0)
    check("runtime ranked pairs symmetric difference",len(keys(direct,triple)^keys(runtime,triple)),0)
    check("gap ranked pairs symmetric difference",len(keys(direct,triple)^keys(gap,triple)),0)
    merged=direct.merge(runtime,on=triple,suffixes=("_a","_b"))
    check("scores within 1e-10",bool((merged.recommendation_score_a-merged.recommendation_score_b).abs().le(1e-10).all()),True)
    subset("evidence ranked pair FK",keys(ev,triple),keys(gap,triple))
    subset("trace ranked pair FK",keys(trace,triple),keys(gap,triple))
    subset("explanation course FK",keys(exp,["resume_id","course_id"]),keys(course,["resume_id","course_id"]))
    subset("trace explanation FK",keys(trace,["resume_id","course_id","conceptUri"]),keys(exp,["resume_id","course_id","conceptUri"]))
    check("resume skill relationship equality",len(keys(d("resume_esco_skills"),["ID","conceptUri"])^keys(d("resume_esco_skill_profiles"),["resume_id","final_concept_uri"])),0)
    check("gap status counts",gap.policy_evidence_status.value_counts().to_dict(),{"observed_partial":11990,"unknown_job_skill_evidence":365})
    check("evidence status counts",ev.skill_evidence_status.value_counts().to_dict(),{"matched":17476,"not_evidenced":72308,"requires_verification":41})
    check("mapping status counts",d("accepted_onet_mappings").gp2_mapping_status.value_counts().to_dict(),{"accepted_exact":12223,"accepted_manual":65})
    check("direct resumes",int(direct.resume_id.nunique()),2472)
    check("career resumes",int(career.resume_id.nunique()),421)
    check("course resumes",int(course.resume_id.nunique()),2464)
    return checks,sources
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("archives",nargs=3,type=Path,help="LAYAN, MAYMONA, SALMA ZIPs in that order")
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    checks,sources=audit(args.archives)
    args.output.write_text(json.dumps({"checks":checks,"source_manifest":sources},indent=2),encoding="utf-8")
    raise SystemExit(0 if all(c["passed"] for c in checks) else 1)

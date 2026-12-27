"""Read-only verification of historical course record cardinalities."""
import csv, hashlib, json
from pathlib import Path
from collections import Counter, defaultdict
P = Path(__file__).resolve().parent
def read(n):
    with (P/n).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))
def key(r): return (r["resume_id"], r["course_id"])
for r in read("original_manifest_comparison.csv"):
    assert hashlib.sha256((P/r["filename"]).read_bytes()).hexdigest() == r["original_manifest_sha256"]
c=read("operational_top5_course_recommendations.csv")
e=read("operational_top5_course_skill_explanations.csv")
p=read("operational_top5_missing_skill_priorities.csv")
a=read("esco_course_mapping_approved.csv")
cm={key(r):r for r in c}
ec=Counter(key(r) for r in e)
assert len(cm)==len(c)==22669
assert len(e)==len({(*key(r),r["conceptUri"]) for r in e})==22687
assert set(cm)==set(ec)
assert Counter(ec.values())=={1:22651,2:18}
priority={(r["resume_id"],r["conceptUri"]) for r in p}
approved={(r["course_id"],r["conceptUri"]) for r in a
          if r["approved_for_recommendations"].lower() in {"true","1","yes"}
          and r["human_review_status"].lower()=="approved" and r["match_status"].lower()=="matched"}
uris=defaultdict(set)
for r in e:
    assert r["course_recommendation_rank"]==cm[key(r)]["course_recommendation_rank"]
    assert (r["resume_id"],r["conceptUri"]) in priority
    assert (r["course_id"],r["conceptUri"]) in approved
    uris[key(r)].add(r["conceptUri"])
for k,r in cm.items():
    assert int(r["covered_missing_skill_count"])==ec[k]
    assert set(r["covered_concept_uris"].split(" | "))==uris[k]
assert len({k[0] for k in ec if ec[k]==2})==18
print("PASS: 3 original SHA-256 matches; 22,669 recommendations; 22,687 explanations; 18 two-skill recommendations; no duplicate or orphan keys; ranks and skill links consistent.")

"""Refresh only Official Task 5 closeout add-on hashes after an intentional edit."""
from pathlib import Path
import hashlib
import csv
root=next((x for x in Path(__file__).resolve().parents if x.name=='FINAL_MEMBER_PACKAGE'),None)
if root is None:raise RuntimeError('FINAL_MEMBER_PACKAGE missing')
data=root/'02_FINAL_DATA/Task5_Course_Recommendations'
manifest=data/'Manifests/task5_closeout_manifest.csv'
tracked=[
 '01_FINAL_CODE/Task5_Course_Recommendations/course_recommendation_component.py',
 '01_FINAL_CODE/Task5_Course_Recommendations/run_task5_closeout.py',
 '01_FINAL_CODE/Task5_Course_Recommendations/02_Task5_Course_Recommendations_Validation.ipynb',
 '01_FINAL_CODE/Task5_Course_Recommendations/README_TASK5_OFFICIAL.md',
 '01_FINAL_CODE/Task5_Course_Recommendations/EXPLANATION_TASK5_AR.md',
 '01_FINAL_CODE/Task5_Course_Recommendations/refresh_task5_closeout_manifest.py',
 '03_TESTS/Task5_Course_Recommendations/Task5_Official_Closeout/test_course_recommendation_component.py',
 '03_TESTS/Task5_Course_Recommendations/Task5_Official_Closeout/task5_closeout_validation_report.csv',
]
for folder in [
 '02_FINAL_DATA/Task5_Course_Recommendations/Sample_Inputs',
 '02_FINAL_DATA/Task5_Course_Recommendations/Expected_Outputs',
 '02_FINAL_DATA/Task5_Course_Recommendations/Data_Dictionary',
 '04_EXPERIMENTS/Task5_Course_Recommendations/Task5_Official_Closeout'
]:
 tracked.extend(str(p.relative_to(root)).replace('\\','/') for p in (root/folder).rglob('*') if p.is_file())
tracked=sorted(set(tracked))
records=[]
for rel in tracked:
 path=root/rel
 if not path.is_file():raise FileNotFoundError(path)
 h=hashlib.sha256()
 with path.open('rb') as f:
  for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
 records.append({'relative_path':rel,'size_bytes':path.stat().st_size,'sha256':h.hexdigest()})
manifest.parent.mkdir(parents=True,exist_ok=True)
with manifest.open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['relative_path','size_bytes','sha256']);w.writeheader();w.writerows(records)
print('Task 5 add-on manifest:',len(records),'files hashed:',manifest)

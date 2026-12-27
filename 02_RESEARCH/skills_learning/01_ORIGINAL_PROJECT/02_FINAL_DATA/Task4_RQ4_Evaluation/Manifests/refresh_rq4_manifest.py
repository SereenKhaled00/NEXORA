"""Refresh RQ4 hash manifests without touching Task3 or other Tasks.

Run only AFTER final notebook execution/saving, since notebook files change on save.
"""
import csv
import hashlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACKAGE = HERE.parent.parent.parent
TASK = "Task4_RQ4_Evaluation"
TARGET_FOLDERS = [
    PACKAGE / "01_FINAL_CODE" / TASK,
    PACKAGE / "02_FINAL_DATA" / TASK,
    PACKAGE / "03_TESTS" / TASK,
    PACKAGE / "04_EXPERIMENTS" / TASK,
]
MANIFEST = HERE / "rq4_output_inventory.csv"
INPUT_MANIFEST = HERE / "rq4_input_inventory.csv"
INPUTS = PACKAGE / "02_FINAL_DATA" / TASK / "Input_References"


def sha(path):
    dig=hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            dig.update(chunk)
    return dig.hexdigest()


def write_inventory(path, files):
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["relative_path","bytes","sha256","status"])
        w.writeheader()
        for p in files:
            w.writerow({"relative_path":p.relative_to(PACKAGE).as_posix(),
                        "bytes":p.stat().st_size,"sha256":sha(p),"status":"VERIFIED"})


def main():
    included=[]
    for folder in TARGET_FOLDERS:
        if not folder.is_dir():
            raise FileNotFoundError(folder)
        included += [x for x in folder.rglob("*") if x.is_file() and x.suffix.lower() not in {".pyc",".pyo"} and "__pycache__" not in x.parts]
    included=[x for x in included if x.resolve() not in {MANIFEST.resolve(), INPUT_MANIFEST.resolve()}]
    included=sorted(set(included),key=lambda p:p.as_posix())
    inputs=sorted(INPUTS.glob("*.csv"),key=lambda p:p.name)
    if len(inputs)!=6:
        raise AssertionError("Six frozen Task3 CSV inputs expected")
    write_inventory(INPUT_MANIFEST, inputs)
    write_inventory(MANIFEST, included)
    print(f"RQ4 input inventory: {len(inputs)}/{len(inputs)} SHA256 computed")
    print(f"RQ4 file inventory: {len(included)}/{len(included)} SHA256 computed")

if __name__=="__main__":
    main()

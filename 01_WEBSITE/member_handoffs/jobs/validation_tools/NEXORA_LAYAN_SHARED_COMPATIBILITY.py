"""Replay the 11 recorded NEXORA compatibility cases, using the approved handoff.
Run in the local Python 3.12.4 environment. No ranking/data updates or Git actions.
Private outputs are written only to a new independent validation directory.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import time
import traceback
import uuid
import zipfile
from datetime import datetime

EXPECTED_HANDOFF = "23a264fc70a7d8e648408d280c88c6da303558fa24da4c9d0b13a779e0871c14"
EXPECTED_SUPPLEMENT = "e96a4218d6ac17b8316a75bae383f7a2205595abc4713e80f837c09e66dac9d5"
ROOT = "NEXORA_LAYAN_FINAL_HANDOFF/"
COMPONENT = ROOT + "01_WEBSITE_COMPONENT/"
REFERENCE = ROOT + "04_REFERENCE_DATA_PRIVATE/reference/corrected_source/"
EXPECTED_VERSIONS = {'blinker': '1.9.0', 'click': '8.5.1', 'cloudpickle': '3.1.3', 'Flask': '3.1.3', 'itsdangerous': '2.2.0', 'Jinja2': '3.1.6', 'joblib': '1.6.0', 'MarkupSafe': '3.0.4', 'numpy': '1.26.4', 'pandas': '2.2.2', 'python-dateutil': '4.0.0', 'pytz': '2026.6', 'scikit-learn': '1.4.2', 'scipy': '1.13.1', 'threadpoolctl': '3.8.0', 'tzdata': '2026.6', 'Werkzeug': '3.1.9'}
CASES = (
    "data_analyst", "eligibility_false", "no_skills", "changed_title",
    "empty_title", "out_of_vocab", "arabic_title", "alias",
    "false_flag_and_code", "below_threshold", "without_title_source",
)
ABS_TOL = 1e-12
REL_TOL = 1e-10


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def verify_manifest(root, manifest_name="SHA256_MANIFEST.csv"):
    with (root / manifest_name).open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    seen = set()
    for row in rows:
        name = row["relative_path"]
        item = PurePosixPath(name)
        require(not item.is_absolute() and ".." not in item.parts and "\\" not in name,
                "Unsafe manifest path")
        require(name not in seen, "Duplicate manifest path")
        seen.add(name)
        path = root.joinpath(*item.parts)
        require(path.is_file() and path.stat().st_size == int(row["size_bytes"]),
                "Missing source or size mismatch: " + name)
        require(digest(path) == row["sha256"].lower(), "Hash mismatch: " + name)
    return len(rows)


def verify_supplement(z):
    rows = list(csv.DictReader(z.read("SUPPLEMENT_MANIFEST.csv").decode("utf-8-sig").splitlines()))
    seen = set()
    for row in rows:
        name = row["relative_path"]
        require(name not in seen, "Duplicate supplement path")
        seen.add(name)
        data = z.read(name)
        require(len(data) == int(row["size_bytes"]), "Supplement size mismatch: " + name)
        require(hashlib.sha256(data).hexdigest() == row["sha256"].lower(),
                "Supplement hash mismatch: " + name)
    require(seen == {n for n in z.namelist() if not n.endswith("/") and n != "SUPPLEMENT_MANIFEST.csv"},
            "Supplement manifest coverage differs from archived members")
    return len(rows)


def extract_snapshot(z, target):
    """Extract verified component/reference members only into new private workspace."""
    manifest = {}
    counts = {"component": 0, "reference": 0}
    for info in z.infolist():
        if info.is_dir():
            continue
        if info.filename.startswith(COMPONENT):
            category = "component"
        elif info.filename.startswith(REFERENCE):
            category = "reference"
        else:
            continue
        item = PurePosixPath(info.filename)
        require(not item.is_absolute() and ".." not in item.parts and "\\" not in info.filename,
                "Unsafe archive path")
        path = target.joinpath(*item.parts)
        require(not path.exists(), "Duplicate or colliding archive member")
        path.parent.mkdir(parents=True, exist_ok=True)
        with z.open(info) as src, path.open("xb") as dst:
            shutil.copyfileobj(src, dst, 1024 * 1024)
        require(path.stat().st_size == info.file_size, "Extracted file size mismatch")
        manifest[path] = digest(path)
        counts[category] += 1
    require(counts == {"component": 34, "reference": 200},
            "Unexpected component/reference file counts: " + str(counts))
    return manifest, counts


def compare(a, b, path="$"):
    """Compare every field; preserve dictionary keys, list order, IDs, ranks and nulls."""
    if type(a) is not type(b):
        return [path + ": type difference"]
    if isinstance(a, dict):
        if set(a) != set(b):
            return [path + ": field-set difference"]
        return [d for k in a for d in compare(a[k], b[k], path + "." + k)]
    if isinstance(a, list):
        if len(a) != len(b):
            return [path + ": list-length difference"]
        return [d for i, (x, y) in enumerate(zip(a, b)) for d in compare(x, y, f"{path}[{i}]")]
    if isinstance(a, float):
        return [] if math.isclose(a, b, rel_tol=REL_TOL, abs_tol=ABS_TOL) else [path + ": numeric difference"]
    return [] if a == b else [path + ": value difference"]


def structural(bundle, profile):
    jobs, careers = bundle["jobs"], bundle["careers"]
    rid = profile["resume_id"]
    direct, evidence, career = jobs["direct_recommendations"], jobs["skill_evidence"], careers["career_opportunities"]
    key = lambda r: (r["resume_id"], r["job_id"], r["rank"])
    dk, ek = [key(r) for r in direct], [key(r) for r in evidence]
    okay = (
        jobs["resume_id"] == careers["resume_id"] == rid
        and jobs["mode"] == careers["mode"] == "external"
        and jobs["resume_processing_version"] == careers["resume_processing_version"] == "v1.2"
        and dk == ek and len(dk) == len(set(dk))
        and all(r["resume_id"] == rid for r in direct + evidence + career)
        and len(direct) <= 5 and len(career) <= 5
        and [r["rank"] for r in direct] == list(range(1, len(direct) + 1))
        and len({r["job_id"] for r in direct}) == len(direct)
        and len({r["job_id"] for r in career}) == len(career)
        and not ({r["job_id"] for r in direct} & {r["job_id"] for r in career})
    )
    return okay


def json_file(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--handoff", type=Path, default=Path(r"D:\NEXORA_WEB_LAYAN\delivery\NEXORA_LAYAN_FINAL_HANDOFF.zip"))
    parser.add_argument("--supplement", type=Path, default=Path.home()/"Downloads"/"NEXORA_LAYAN_COMPATIBILITY_EVIDENCE.zip")
    parser.add_argument("--output-root", type=Path, default=Path(r"D:\NEXORA_LAYAN_SHARED_ENV_CHECK\validation_runs"))
    args = parser.parse_args()
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:8]
    out = args.output_root / run_id
    out.mkdir(parents=True, exist_ok=False)
    private = out / "PRIVATE_RUNTIME_OUTPUTS"
    private.mkdir()
    log = out / "COMPATIBILITY_RUN.log"
    summary = {"scope": "Shared-platform candidate environment; 11 prior recorded synthetic external profile cases; not integrated PDF journey or new research experiment",
               "run_id": run_id, "cases": [], "checks": {},
               "numeric_tolerance": {"relative": REL_TOL, "absolute": ABS_TOL},
               "status": "FAIL", "private_outputs_excluded_from_git": True}
    def report(msg):
        print(msg, flush=True)
        with log.open("a", encoding="utf-8") as f:
            f.write(str(msg)+"\n")
    t0 = time.perf_counter()
    try:
        sys.dont_write_bytecode = True
        summary["python_version"] = ".".join(map(str, sys.version_info[:3]))
        summary["packages"] = {p: importlib.metadata.version(p) for p in EXPECTED_VERSIONS}
        require(summary["python_version"] == "3.12.4", "Expected Python 3.12.4")
        require(summary["packages"] == EXPECTED_VERSIONS, "Shared platform dependency mismatch")
        pip = subprocess.run([sys.executable, "-m", "pip", "check"], capture_output=True, text=True)
        require(pip.returncode == 0 and "No broken requirements found." in pip.stdout,
                "pip check did not pass")
        summary["checks"]["shared_candidate_environment"] = True
        report("SHARED CANDIDATE ENVIRONMENT: PASS (Python 3.12.4, platform requirement pins, pip check)")
        before = {"handoff": digest(args.handoff), "supplement": digest(args.supplement)}
        summary["sha256_before"] = before
        require(before == {"handoff": EXPECTED_HANDOFF, "supplement": EXPECTED_SUPPLEMENT},
                "Archive SHA-256 differs from the verified source")
        report("SOURCE ARCHIVES SHA-256: PASS (2/2)")
        with zipfile.ZipFile(args.handoff) as main_zip:
            snapshot, counts = extract_snapshot(main_zip, out)
        summary["extracted_counts"] = counts
        component = out.joinpath(*PurePosixPath(COMPONENT).parts)
        reference = out.joinpath(*PurePosixPath(REFERENCE).parts)
        count = verify_manifest(reference)
        require(count == 199, f"Expected 199 reference manifest entries, got {count}")
        summary["checks"]["reference_manifest_before"] = f"{count}/199"
        report("PRIVATE SNAPSHOT: PASS (34 component + 200 reference files; 199/199 manifest)")
        sys.path.insert(0, str(component))
        from app.jobs.runtime import JobCareerRuntime
        import app.jobs.runtime as runtime_module
        require(Path(runtime_module.__file__).resolve().is_relative_to(component.resolve()),
                "Runtime import did not come from the verified extracted component")
        rt = JobCareerRuntime(reference)
        with zipfile.ZipFile(args.supplement) as evidence:
            count_s = verify_supplement(evidence)
            summary["checks"]["supplement_manifest"] = f"{count_s}/{count_s}"
            report(f"SUPPLEMENT MANIFEST: PASS ({count_s}/{count_s})")
            actual_cases = set(n.rsplit("/",1)[1][:-5] for n in evidence.namelist()
                               if n.startswith("02_TEST_INPUTS/") and n.endswith(".json"))
            require(actual_cases == set(CASES), "Unexpected compatibility input cases")
            results = {}
            for name in CASES:
                start = time.perf_counter()
                try:
                    profile = json.loads(evidence.read("02_TEST_INPUTS/"+name+".json"))
                    expected = json.loads(evidence.read("03_TEST_OUTPUTS/"+name+".json"))
                    actual = rt.external(profile)
                    results[name] = actual
                    json_file(private/(name+".json"), actual)
                    diffs = compare(expected, actual)
                    structure = structural(actual, profile)
                    absent = profile["resume_id"] not in rt.recommendations._profile_ids
                    ok = not diffs and structure and absent
                    record = {"case": name, "pass": ok, "exact_equality": expected == actual,
                              "numeric_tolerance_comparison": not diffs, "structural_checks": structure,
                              "synthetic_id_absent_in_reference": absent,
                              "direct_count": len(actual["jobs"]["direct_recommendations"]),
                              "career_count": len(actual["careers"]["career_opportunities"]),
                              "difference_paths": diffs[:50], "difference_count": len(diffs),
                              "seconds": round(time.perf_counter()-start, 3)}
                    if name == "below_threshold":
                        retr = rt.recommendations._adapter.engine.retriever
                        vec = retr.vectorizer.transform([profile["professional_title"]])
                        maximum = float((retr.matrix @ vec.T).max())
                        threshold = float(retr.config["min_title_similarity"])
                        verified = int(vec.nnz) > 0 and 0 < maximum < threshold and threshold == 0.15
                        record.update({"nonzero_query_below_threshold": verified, "query_nnz": int(vec.nnz),
                                       "maximum_similarity": maximum, "threshold": threshold})
                        record["pass"] = bool(record["pass"] and verified)
                except Exception as exc:
                    record = {"case": name, "pass": False, "error_type": type(exc).__name__,
                              "seconds": round(time.perf_counter()-start, 3)}
                    (private/(name+"_ERROR.txt")).write_text(traceback.format_exc(), encoding="utf-8")
                summary["cases"].append(record)
                report(f"{name}: {'PASS' if record['pass'] else 'FAIL'}")
            def direct_ids(name):
                return {r["job_id"] for r in results[name]["jobs"]["direct_recommendations"]}
            separate = ("data_analyst" in results and "changed_title" in results
                        and len(direct_ids("data_analyst")) == len(direct_ids("changed_title")) == 5
                        and direct_ids("data_analyst").isdisjoint(direct_ids("changed_title")))
            metadata = ("data_analyst" in results and "without_title_source" in results
                        and not compare(results["data_analyst"], results["without_title_source"]))
            summary["checks"]["changed_title_disjoint"] = separate
            summary["checks"]["omitted_title_source_equivalence"] = metadata
        unchanged = all(path.is_file() and digest(path) == h for path, h in snapshot.items())
        after = {"handoff": digest(args.handoff), "supplement": digest(args.supplement)}
        summary["sha256_after"] = after
        summary["checks"]["original_archives_unchanged"] = before == after
        summary["checks"]["extracted_snapshot_unchanged"] = unchanged
        after_count = verify_manifest(reference)
        summary["checks"]["reference_manifest_after"] = f"{after_count}/199"
        report(f"EXTRACTED SOURCE UNCHANGED: {'PASS' if unchanged else 'FAIL'} ({len(snapshot)} files)")
        report(f"ORIGINAL ARCHIVES UNCHANGED: {'PASS' if before == after else 'FAIL'}")
        require(after_count == 199, "Reference manifest count changed")
        passed = sum(x["pass"] for x in summary["cases"])
        summary["passed"] = passed
        summary["failed"] = len(CASES) - passed
        summary["status"] = "PASS" if passed == len(CASES) and separate and metadata and unchanged and before == after else "FAIL"
    except Exception as exc:
        summary["error_type"] = type(exc).__name__
        summary["error_message"] = str(exc)
        (private/"VALIDATION_ERROR.txt").write_text(traceback.format_exc(), encoding="utf-8")
        report(f"PRECONDITION/EXECUTION FAILURE: {type(exc).__name__}: {exc}")
    finally:
        summary["passed"] = sum(bool(x.get("pass")) for x in summary["cases"])
        summary["failed"] = sum(not bool(x.get("pass")) for x in summary["cases"])
        summary["not_executed"] = len(CASES) - len(summary["cases"])
        summary["elapsed_seconds"] = round(time.perf_counter()-t0, 3)
        json_file(out/"COMPATIBILITY_SUMMARY.json", summary)
        report(f"CASES: {summary['passed']}/11 PASS; {summary['failed']} FAIL; {summary['not_executed']} NOT EXECUTED")
        report("FINAL STATUS: " + summary["status"])
        report("EVIDENCE FOLDER: " + str(out))
        report("SAFE REVIEW FILE: COMPATIBILITY_SUMMARY.json; PRIVATE_RUNTIME_OUTPUTS AND EXTRACTED REFERENCE MUST STAY OFF GITHUB.")
    return 0 if summary["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())

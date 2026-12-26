from pathlib import Path
import hashlib
import shutil

RELEASE = Path(__file__).resolve().parents[1]

WORKSPACE = (
    RELEASE.parent
    / "06_Reproduction_Check"
    / "03_V2_Operational_Run"
)

source_files = [
    (
        RELEASE / "01_Code"
        / "Nexora_V2_Conservative_Integration.ipynb"
    ),
    (
        RELEASE / "02_Inputs"
        / "resume_profiles_final.csv"
    ),
    (
        RELEASE / "02_Inputs"
        / "job_profiles_with_esco_onet.csv"
    ),
    (
        RELEASE / "02_Inputs"
        / "linkedin_esco_job_skill_relations_CONFIRMED.csv"
    ),
    (
        RELEASE / "02_Inputs"
        / "nexora_career_transitions_diversified.csv"
    ),
    (
        RELEASE / "02_Inputs"
        / "nexora_related_occupation_job_opportunities_edit.csv"
    )
]

def sha256_file(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(
            lambda: f.read(1024 * 1024), b""
        ):
            h.update(chunk)
    return h.hexdigest()

if WORKSPACE.exists():
    raise FileExistsError(
        f"Workspace already exists: {WORKSPACE}"
    )

for src in source_files:
    if not src.is_file():
        raise FileNotFoundError(src)

WORKSPACE.mkdir(parents=True)

for src in source_files:
    dst = WORKSPACE / src.name
    shutil.copy2(src, dst)

    assert sha256_file(src) == sha256_file(dst), (
        f"Copy verification failed: {src.name}"
    )

print("=" * 65)
print("NEXORA V2 — REPRODUCTION WORKSPACE READY")
print("=" * 65)
print("Workspace:", WORKSPACE)
print("Verified copied files:", len(source_files))

print("\nNEXT STEPS:")
print("1. Open the copied V2 notebook.")
print("2. Set Jupyter working directory to workspace.")
print("3. Execute cells sequentially through")
print("   'Export ONLY final deliverables'.")
print("4. Do NOT execute Additional Career Audit.")
print("5. Validate newly generated outputs.")

print("\nModel was NOT executed.")
print("Archived release outputs were NOT modified.")

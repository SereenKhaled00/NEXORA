"""Load manifest-verified runtime inputs, independently of notebook state."""
from pathlib import Path
import hashlib
import json
import zipfile
import pandas as pd


def sha256(path):
    with open(path,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def load_runtime(root):
    root = Path(root).resolve()
    manifest = pd.read_csv(root/'validation/runtime_input_manifest.csv', dtype=str, keep_default_na=False)
    assert manifest['role'].is_unique
    paths = {}
    for row in manifest.itertuples(index=False):
        p = root/row.relative_path
        assert p.is_file() and p.stat().st_size == int(row.size_bytes) and sha256(p)==row.sha256, f'Invalid runtime input: {row.role}'
        paths[row.role] = p
    config = json.loads(paths['project_configuration'].read_text(encoding='utf-8'))
    registry = json.loads(paths['source_registry'].read_text(encoding='utf-8'))
    def read(role):
        return pd.read_csv(paths[role], dtype=str, keep_default_na=False)
    jobs, historical, corrected = (read(role) for role in ('job_profiles','historical_resume_profiles','corrected_resume_profiles'))
    assert (len(jobs),len(historical),len(corrected)) == (123842,2481,2481)
    with zipfile.ZipFile(paths['original_operational_archive']) as z:
        with z.open(registry['job_skill_relationships']['file']) as f:
            labels = pd.read_csv(f, dtype=str, keep_default_na=False, usecols=['conceptUri','esco_skill'])
    labels = labels.apply(lambda s:s.str.strip())
    labels = labels.loc[labels['conceptUri'].ne('') & labels['esco_skill'].ne('')]
    assert labels.groupby('conceptUri')['esco_skill'].nunique().le(1).all()
    label_map = dict(zip(labels['conceptUri'],labels['esco_skill']))
    return config,paths,jobs,historical,corrected,label_map


def load_reference(archive):
    prefix = '05_Operational_V2_Release_Candidate/03_Outputs/'
    with zipfile.ZipFile(archive) as z:
        return {name:pd.read_csv(z.open(prefix+name+'.csv'),dtype=str,keep_default_na=False)
                for name in ('direct_recommendations','skill_evidence','resume_status')}

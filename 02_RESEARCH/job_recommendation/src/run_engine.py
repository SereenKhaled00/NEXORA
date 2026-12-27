"""Run module 01 with a full historical reproduction gate before v1.2 generation."""
import json
from pathlib import Path
from importlib.metadata import version
from datetime import datetime, timezone
import pandas as pd
from .data_loader import sha256, load_runtime, load_reference
from .recommendation_engine import RecommendationEngine
from .engine_validation import baseline_qa, structural_qa


def initialize(root):
    config, paths, jobs, historical, corrected, label_map = load_runtime(root)
    engine = RecommendationEngine(jobs, config['ranking'], label_map)
    reference = load_reference(paths['original_operational_archive'])
    print('Runtime input verification: PASS')
    print('Job index shape:', engine.retriever.matrix.shape)
    print('Job profiles:', len(jobs))
    print('Historical / corrected resumes:', len(historical), '/', len(corrected))
    print('Release status:', config['release_status'])
    return config, paths, jobs, historical, corrected, engine, reference


def run_baseline(root, config, jobs, historical, engine, reference):
    root = Path(root)
    destination = root/'validation'/'engine_baseline'
    destination.mkdir(parents=True, exist_ok=True)
    generated = engine.run(historical)
    qa = baseline_qa(generated, reference, config['reproducibility']['numerical_tolerance'])
    structure = structural_qa(generated, historical, jobs, config['ranking'])
    qa.to_csv(destination/'baseline_comparison_qa.csv', index=False)
    structure.to_csv(destination/'baseline_structural_qa.csv', index=False)
    print(qa.to_string(index=False))
    print(structure.to_string(index=False))
    print(f"Historical comparison: {qa.status.eq('PASS').sum()}/{len(qa)}")
    print(f"Historical structural QA: {structure.status.eq('PASS').sum()}/{len(structure)}")
    if not qa.status.eq('PASS').all() or not structure.status.eq('PASS').all():
        raise AssertionError('Historical reproduction failed. Corrected generation blocked.')
    for name, frame in generated.items():
        frame.to_csv(destination/(name+'.csv'), index=False)
    print('FULL HISTORICAL BASELINE: PASS')
    return generated, qa, structure


def run_corrected(root, config, paths, jobs, corrected, engine, baseline_qa_result, baseline_structure):
    root = Path(root)
    assert len(baseline_qa_result)==37 and baseline_qa_result.status.eq('PASS').all()
    assert len(baseline_structure)==13 and baseline_structure.status.eq('PASS').all()
    destination = root/'outputs'/'direct_recommendations'/'v1_2'
    destination.mkdir(parents=True, exist_ok=True)
    result = engine.run(corrected)
    qa = structural_qa(result, corrected, jobs, config['ranking'])
    qa.to_csv(root/'validation'/'corrected_engine_structural_qa.csv', index=False)
    print(qa.to_string(index=False))
    print(f"Corrected structural QA: {qa.status.eq('PASS').sum()}/{len(qa)}")
    assert qa.status.eq('PASS').all(), 'Corrected engine structural QA failed.'
    for name, frame in result.items():
        frame.to_csv(destination/(name+'.csv'), index=False)
    d,e,s = (result[n] for n in ('direct_recommendations','skill_evidence','resume_status'))
    summary = {
        'resume_processing_version': 'v1.2',
        'release_status': config['release_status'],
        'job_universe':len(jobs), 'eligible_resumes':len(s),
        'direct_pairs':len(d), 'skill_evidence_rows':len(e),
        'resumes_receiving_recommendations':int(d.resume_id.nunique()),
        'coverage_percent':float(d.resume_id.nunique()/len(s)*100),
        'recommendation_count_distribution': {str(k):int(v) for k,v in s.recommendation_count.value_counts().sort_index().items()},
        'baseline_qa_passed':int(baseline_qa_result.status.eq('PASS').sum()),
        'baseline_structural_qa_passed':int(baseline_structure.status.eq('PASS').sum()),
        'corrected_qa_passed':int(qa.status.eq('PASS').sum()),
        'corrected_qa_total':len(qa),
        'runtime_manifest_sha256':sha256(root/'validation'/'runtime_input_manifest.csv'),
        'configuration_sha256':sha256(paths['project_configuration']),
        'run_utc':datetime.now(timezone.utc).isoformat(),
        'software':{p:version(p) for p in ('numpy','pandas','scipy','scikit-learn','joblib','threadpoolctl')},
        'notes':'Operational two-class skill evidence only; not the separate three-class skill-gap evaluation.'
    }
    (destination/'output_statistics.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    evidence_files = [destination/(name+'.csv') for name in result] + [destination/'output_statistics.json',root/'validation'/'corrected_engine_structural_qa.csv']
    evidence_files += sorted((root/'validation'/'engine_baseline').glob('*.csv'))
    evidence_files += sorted((root/'src').glob('*.py'))
    pd.DataFrame([{'relative_path':p.relative_to(root).as_posix(),'size_bytes':p.stat().st_size,'sha256':sha256(p)} for p in evidence_files]).to_csv(destination/'run_manifest.csv',index=False)
    print(json.dumps(summary,indent=2))
    print('CORRECTED RECOMMENDATION ENGINE: PASS')
    print('OFFICIAL ADOPTION:',config['release_status'])
    return result, qa, summary

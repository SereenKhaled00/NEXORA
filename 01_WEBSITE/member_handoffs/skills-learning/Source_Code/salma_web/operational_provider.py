"""Read-only, candidate-scoped access to the verified v1.2 frozen outputs.
No matching, normalization, reranking, or course generation is performed.
Use a server-authorized resume_id at integration; never expose a public ID selector.
"""
from collections import Counter, defaultdict
from copy import deepcopy
from decimal import Decimal
from pathlib import Path
import csv
import hashlib
import io
import json

DEFAULT_ROOT = Path(__file__).resolve().parents[2] / 'Runtime_Data' / 'Operational_v1_2'
EXPECTED_HASHES = {'direct_recommendations_runtime.csv': 'c835211d37f21e2826688de1ca91a989d5502b2adae80ea04b72508b0e1d392b', 'operational_top5_course_coverage.csv': 'df5bb148e4965178e5f46ff4bca33ab1dae8e3dc8a224db6d523cfc886848230', 'operational_top5_course_recommendations.csv': '42602114c620c24a0e70f9521229889a114b0d52b8758dd1c6952e01e70e169e', 'operational_top5_course_skill_explanations.csv': 'f15d8361e59f631930414da273e887f5a307865864aa4b5b6368bccbe0ccaaf1', 'operational_top5_course_to_job_traceability.csv': '3f714f5b770c445275013234181d8a1ecf0758107a06871cab41398a2d5fbd9c', 'operational_top5_missing_skill_priorities.csv': '61a69866694a841131eca8bef0d821a70a8122070e95e9579f3dacc21b9f7d17', 'operational_top5_pair_skill_gap_summary.csv': 'bbf642506db23e2dc6b48502b33a0ad4a65321189c4512922ba410b2ebfba334', 'operational_top5_skill_evidence_details.csv': '492d5382d4283b47ab812236fd61ea49e29bb75cd761632324baeb832630c493', 'resume_index.csv': 'c4509d0bbdddad6278c381286d19e93857845b96d643496fbe1edb69bba7de97'}
FILES = {
    'index': ('resume_index.csv', 2481),
    'recommendations': ('direct_recommendations_runtime.csv', 12355),
    'pair_summaries': ('operational_top5_pair_skill_gap_summary.csv', 12355),
    'skill_details': ('operational_top5_skill_evidence_details.csv', 89825),
    'priorities': ('operational_top5_missing_skill_priorities.csv', 56805),
    'courses': ('operational_top5_course_recommendations.csv', 22653),
    'skill_explanations': ('operational_top5_course_skill_explanations.csv', 22670),
    'skill_coverage': ('operational_top5_course_coverage.csv', 56805),
    'course_to_job_traceability': ('operational_top5_course_to_job_traceability.csv', 44780),
}
INTS = set('rank recommendation_count candidate_esco_skill_count job_accepted_esco_skill_count matched_skill_count not_evidenced_skill_count requires_verification_skill_count eligible_not_evidenced_count recommended_jobs_requiring_skill best_recommendation_rank skill_priority_rank course_recommendation_rank covered_missing_skill_count best_skill_priority_rank'.split())
FLOATS = set('job_skill_coverage_pct candidate_skill_coverage_pct jaccard_similarity f1_skill_score_pct skill_gap_score_pct average_recommendation_rank average_job_coverage_score average_f1_skill_score course_data_quality_score match_score'.split())


def _typed(row):
    result = dict(row)
    for key, value in row.items():
        if key in INTS:
            if value == '':
                result[key] = None
            else:
                number = Decimal(value)
                if not number.is_finite() or number != number.to_integral_value():
                    raise ValueError(f'Invalid integer in {key}')
                result[key] = int(number)
        elif key in FLOATS:
            result[key] = None if value == '' else float(value)
        elif key == 'eligible_for_course_priority':
            if value not in ('True', 'False'):
                raise ValueError('Invalid course eligibility flag')
            result[key] = value == 'True'
    # IDs, titles and the original recommendation score stay exact strings.
    return result


def _pair(row):
    return row['job_id'], row['rank']


class OperationalProvider:
    def __init__(self, root=DEFAULT_ROOT):
        self.root = Path(root)
        manifest = json.loads((self.root / 'RUNTIME_SOURCE_MANIFEST.json').read_text(encoding='utf-8-sig'))
        if manifest.get('snapshot') != 'v1.2' or manifest.get('staged_sha256') != EXPECTED_HASHES:
            raise ValueError('Runtime manifest differs from the approved snapshot')
        grouped = {}
        for key, (name, count) in FILES.items():
            blob = (self.root / name).read_bytes()
            if hashlib.sha256(blob).hexdigest() != EXPECTED_HASHES[name]:
                raise ValueError(f'Runtime SHA-256 mismatch: {name}')
            table = defaultdict(list)
            rows = csv.DictReader(io.StringIO(blob.decode('utf-8-sig'), newline=''))
            n = 0
            for row in rows:
                if None in row or None in row.values() or not row.get('resume_id'):
                    raise ValueError(f'Invalid row: {name}')
                table[row['resume_id']].append(_typed(row))
                n += 1
            if n != count:
                raise ValueError(f'Runtime row count mismatch: {name}')
            grouped[key] = dict(table)
        self._tables = grouped
        self._validate()

    def _validate(self):
        index = self._tables['index']
        if len(index) != 2481 or any(len(v) != 1 for v in index.values()):
            raise ValueError('Invalid index')
        if Counter(v[0]['runtime_status'] for v in index.values()) != {'has_recommendations':2472, 'eligible_no_recommendations':4, 'not_eligible':5}:
            raise ValueError('Invalid index statuses')
        for name, table in self._tables.items():
            if not set(table) <= set(index):
                raise ValueError(f'Unknown candidate in {name}')
        for rid, records in index.items():
            rec = self._tables['recommendations'].get(rid, [])
            pairs = self._tables['pair_summaries'].get(rid, [])
            keys = {_pair(r) for r in rec}
            if len(rec) != records[0]['recommendation_count'] or len(rec) > 5 or len(keys) != len(rec) or keys != {_pair(r) for r in pairs} or len(pairs) != len(rec):
                raise ValueError('Recommendation/pair mismatch')
            if bool(rec) != (records[0]['runtime_status'] == 'has_recommendations'):
                raise ValueError('Candidate status mismatch')
            if not rec and any(self._tables[k].get(rid) for k in FILES if k != 'index'):
                raise ValueError('Unexpected output for candidate without recommendations')
            if any(_pair(r) not in keys for r in self._tables['skill_details'].get(rid, [])):
                raise ValueError('Orphan skill detail')

    def get_candidate(self, resume_id):
        """One candidate only. Unknown ID fails closed; never falls back to demo."""
        if not isinstance(resume_id, str) or not resume_id or resume_id != resume_id.strip():
            raise ValueError('Expected an exact nonempty string resume_id')
        if resume_id not in self._tables['index']:
            raise KeyError('Resume ID not in approved snapshot')
        rows = {k:deepcopy(v.get(resume_id, [])) for k,v in self._tables.items()}
        pairs = sorted(rows['pair_summaries'], key=lambda r:r['rank'])
        rec = sorted(rows['recommendations'], key=lambda r:r['rank'])
        state = ('no_recommendations' if not pairs else 'unknown_evidence'
                 if not any(r['policy_evidence_status']=='observed_partial' for r in pairs) else 'partial_evidence'
                 if any(r['policy_evidence_status']!='observed_partial' for r in pairs) else 'observed_evidence')
        learning = {k:rows[k] for k in ('priorities','courses','skill_explanations','skill_coverage','course_to_job_traceability')}
        learning['uncovered_skills'] = [dict(r) for r in learning['skill_coverage'] if r['evidence_status'] != 'ConfirmedCourseAvailable']
        learning['evidence_status'] = state
        return {'resume_id':resume_id, 'data_snapshot':'v1.2', 'runtime_status':rows['index'][0]['runtime_status'],
                'recommendations':rec, 'pair_summaries':pairs, 'skill_details':rows['skill_details'],
                'frozen_learning':learning}

    def bind(self, resume_id):
        """Fixed candidate for a local preview process. Shared app must authorize per request."""
        if not isinstance(resume_id,str) or resume_id not in self._tables['index']:
            raise KeyError('Resume ID not in approved snapshot')
        return lambda: self.get_candidate(resume_id)

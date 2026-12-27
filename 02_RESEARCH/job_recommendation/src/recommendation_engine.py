"""Direct recommendations and original two-class operational skill evidence.
This evidence is not Salma's separate three-class skill-gap evaluation.
"""
import json
import numpy as np
import pandas as pd
from .candidate_retrieval import TitleRetriever
from .hybrid_scoring import score_candidates


def parse_uris(value):
    if pd.isna(value):
        return set()
    data = json.loads(str(value))
    if not isinstance(data, list):
        raise ValueError('Expected JSON ESCO URI list')
    return {str(uri).strip() for uri in data if isinstance(uri, str) and uri.strip()}


class RecommendationEngine:
    def __init__(self, jobs, config, label_map):
        self.config = dict(config)
        self.retriever = TitleRetriever(jobs, config)
        self.job_skill_sets = [parse_uris(v) for v in jobs['esco_skill_uris']]
        self.job_lookup = dict(zip(self.retriever.job_ids, self.job_skill_sets))
        self.label_map = label_map
        assert jobs['job_id'].is_unique

    def run(self, resumes, config=None, diversity=True, progress_every=500):
        config = self.config if config is None else config
        # Retrieval settings are fixed in the fitted index; only ranking weights/k may vary.
        for key in ('tfidf','min_title_similarity','max_candidates','max_same_normalized_title','title_aliases'):
            assert config[key] == self.config[key], f'Index configuration differs: {key}'
        assert resumes['resume_id'].is_unique
        usable = resumes.loc[resumes['usable_for_matching_final'].astype('string').str.lower().isin(['true','1','yes'])]
        rsets = dict(zip(resumes['resume_id'], map(parse_uris, resumes['esco_skill_uris'])))
        rows, statuses, evidence = [], [], []
        for count, (_, r) in enumerate(usable.iterrows(), 1):
            rid = str(r['resume_id']); rskills = rsets[rid]
            text, source, scores = self.retriever.select_query(r)
            if scores is None:
                selected = []
                status = 'insufficient_evidence'
            else:
                candidates = self.retriever.candidates(scores, diversity)
                selected = score_candidates(r, rskills, self.job_skill_sets, self.retriever,
                    candidates, scores, text, source, config, diversity)
                status = 'five_recommendations' if len(selected) == config['top_k'] else 'partial_recommendations'
            rows.extend(selected)
            statuses.append(dict(resume_id=rid, query_source=source, query_used=text,
                                 recommendation_count=len(selected), status=status))
            for row in selected:
                jskills = self.job_lookup[row['job_id']]
                matched, missing = sorted(rskills & jskills), sorted(jskills-rskills)
                comparable = bool(rskills and jskills)
                if comparable and any(u not in self.label_map for u in matched+missing):
                    raise ValueError('Unresolved ESCO labels')
                evidence.append(dict(resume_id=rid, job_id=row['job_id'], rank=row['rank'],
                    matched_skill_count=len(matched), not_evidenced_skill_count=len(missing) if comparable else pd.NA,
                    skill_coverage=len(matched)/len(jskills) if comparable else np.nan,
                    matched_skill_uris=json.dumps(matched), not_evidenced_skill_uris=json.dumps(missing if comparable else []),
                    matched_skill_names=json.dumps([self.label_map.get(u) for u in matched]),
                    not_evidenced_skill_names=json.dumps([self.label_map.get(u) for u in missing] if comparable else []),
                    comparison_available=comparable))
            if progress_every and count % progress_every == 0:
                print(f'Processed {count}/{len(usable)} resumes', flush=True)
        return {'direct_recommendations':pd.DataFrame(rows), 'skill_evidence':pd.DataFrame(evidence),
                'resume_status':pd.DataFrame(statuses)}

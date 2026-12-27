"""Original V2 skill signal and deterministic ranking."""
from collections import Counter
import json
import numpy as np
from .candidate_retrieval import normalized_title, clean_value


def score_candidates(resume, rskills, job_skill_sets, retriever, candidates, scores,
                     query_text, query_source, config, diversity=True):
    ranked = []
    for idx in candidates:
        jskills = job_skill_sets[idx]
        matched = rskills & jskills
        comparable = bool(rskills and jskills)
        coverage = len(matched)/len(jskills) if comparable else np.nan
        signal = len(matched)/(len(jskills)+config['skill_smoothing_constant']) if comparable else 0.0
        title_score = float(scores[idx])
        score = config['title_weight']*title_score + config['esco_weight']*signal
        ranked.append(dict(resume_id=str(resume['resume_id']), job_id=str(retriever.job_ids[idx]),
            resume_title=clean_value(resume.get('professional_title')), job_title=str(retriever.job_titles[idx]),
            recommendation_score=float(score), title_similarity=title_score, skill_coverage=coverage,
            smoothed_skill_signal=signal, matched_skill_count=len(matched), resume_skill_count=len(rskills),
            job_skill_count=len(jskills), matched_skill_uris=json.dumps(sorted(matched)),
            skill_evidence_status='available' if comparable else 'unknown', query_used=query_text,
            query_source=query_source))
    ranked.sort(key=lambda x: (-x['recommendation_score'], -x['title_similarity'],
                               -x['matched_skill_count'], x['job_id']))
    selected, counts = [], Counter()
    for item in ranked:
        key = normalized_title(item['job_title'])
        if diversity and counts[key] >= config['max_same_normalized_title']:
            continue
        selected.append(item)
        counts[key] += 1
        if len(selected) == config['top_k']:
            break
    for rank, item in enumerate(selected, 1):
        item['rank'] = rank
    return selected

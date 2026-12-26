"""Original conservative title retrieval, refactored into reusable functions."""
from collections import Counter
import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer


def normalized_title(value):
    return '' if pd.isna(value) else ' '.join(str(value).lower().split())


def clean_value(value):
    if pd.isna(value):
        return ''
    value = str(value).strip()
    return '' if value.lower() in ('nan', 'none', '<na>') else value


class TitleRetriever:
    def __init__(self, jobs, config):
        self.config = config
        self.job_ids = jobs['job_id'].astype(str).to_numpy()
        self.job_titles = jobs['title_normalized'].fillna('').astype(str).to_numpy()
        tf = config['tfidf']
        self.vectorizer = TfidfVectorizer(lowercase=True, ngram_range=tuple(tf['ngram_range']),
            min_df=tf['min_df'], max_features=tf['max_features'], sublinear_tf=tf['sublinear_tf'],
            dtype=np.dtype(tf['dtype']).type)
        self.matrix = self.vectorizer.fit_transform(self.job_titles)

    def select_query(self, resume):
        title = clean_value(resume.get('professional_title'))
        options = [('professional_title', title)]
        alias = self.config['title_aliases'].get(title.lower())
        if alias:
            options.append(('controlled_alias', alias))
        if (clean_value(resume.get('occupation_source')) == 'latest_job' and
            clean_value(resume.get('has_current_job')).lower() in ('true', '1', 'yes')):
            latest = clean_value(resume.get('latest_title_norm'))
            if latest and latest.lower() != title.lower():
                options.append(('latest_job_title', latest))
        for source, text in options:
            if not text:
                continue
            query = self.vectorizer.transform([text])
            if query.nnz == 0:
                continue
            scores = (self.matrix @ query.T).toarray().ravel()
            if not np.isfinite(scores).all() or scores.min() < -1e-6 or scores.max() > 1+1e-6:
                raise ValueError('Invalid TF-IDF scores')
            scores = np.clip(scores, 0, 1)
            if (scores >= self.config['min_title_similarity']).any():
                return text, source, scores
        return '', 'insufficient_title_evidence', None

    def candidates(self, scores, diversity=True):
        eligible = np.flatnonzero(scores >= self.config['min_title_similarity'])
        ordered = eligible[np.lexsort((self.job_ids[eligible], -scores[eligible]))]
        counts = Counter()
        selected = []
        for idx in ordered:
            key = normalized_title(self.job_titles[idx])
            if diversity and counts[key] >= self.config['max_same_normalized_title']:
                continue
            selected.append(int(idx))
            counts[key] += 1
            if len(selected) == self.config['max_candidates']:
                break
        return selected

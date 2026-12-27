"""Web adapter for the original ESCO 1.2.1 exact-alias mapper."""
from importlib.util import module_from_spec, spec_from_file_location
from functools import lru_cache
from pathlib import Path
import pandas as pd

PACKAGE_ROOT = Path(__file__).resolve().parents[1] / 'FINAL_MEMBER_PACKAGE'

@lru_cache(maxsize=1)
def _resources():
    path = PACKAGE_ROOT / '01_FINAL_CODE/Task1_ESCO_Skills_Intelligence/esco_skill_mapper.py'
    spec = spec_from_file_location('_salma_original_esco_mapper', path)
    if spec is None or spec.loader is None:
        raise ImportError(f'Cannot load ESCO mapper: {path}')
    mapper = module_from_spec(spec)
    spec.loader.exec_module(mapper)
    aliases = mapper.load_skill_aliases()
    lookup = mapper.build_alias_lookup(aliases)
    ref = pd.read_csv(PACKAGE_ROOT / '02_FINAL_DATA/Task1_ESCO_Skills_Intelligence/Input_References/clean_skills.csv', usecols=['conceptUri','preferredLabel'], dtype=str)
    if ref.conceptUri.isna().any() or ref.conceptUri.duplicated().any():
        raise ValueError('Invalid ESCO reference identifiers')
    labels = ref.set_index('conceptUri').preferredLabel.to_dict()
    if any(uri not in labels for uris in lookup.values() for uri in uris):
        raise ValueError('Alias references an unknown ESCO URI')
    return mapper, lookup, labels

@lru_cache(maxsize=1)
def _alias_types():
    """Read provenance only; never use label types to choose a concept."""
    path = PACKAGE_ROOT / '02_FINAL_DATA/Task1_ESCO_Skills_Intelligence/Input_References/skill_alias_lookup.csv'
    aliases = pd.read_csv(path, usecols=['normalized_alias', 'conceptUri', 'alias_type'], dtype=str)
    provenance = {}
    for row in aliases.dropna().itertuples(index=False):
        provenance.setdefault((row.normalized_alias, row.conceptUri), set()).add(row.alias_type)
    return {key: tuple(sorted(types)) for key, types in provenance.items()}


def normalize_skills(raw_skills):
    """Return per-input evidence and deduplicated accepted URIs; never guess ambiguous mappings."""
    if not isinstance(raw_skills, (list, tuple)):
        raise TypeError('raw_skills must be a list or tuple of strings or None')
    mapper, lookup, labels = _resources()
    alias_types = _alias_types()
    results = []
    accepted = set()
    for skill in raw_skills:
        if skill is not None and not isinstance(skill, str):
            raise TypeError('Each input skill must be a string or None')
        row = mapper.map_skill(skill, lookup)
        if pd.isna(row['normalized_skill']):
            row['normalized_skill'] = None
        uri = row['conceptUri']
        row['esco_preferred_label'] = labels[uri] if uri is not None else None
        candidates = row['candidate_uris']
        row['mapping_method'] = 'exact_normalized_alias' if candidates else None
        row['matched_alias_types'] = list(alias_types.get((row['normalized_skill'], uri), ())) if uri is not None else []
        row['candidate_concepts'] = [
            {'esco_uri': candidate,
             'esco_preferred_label': labels[candidate],
             'alias_types': list(alias_types.get((row['normalized_skill'], candidate), ()))}
            for candidate in candidates
        ]
        row['evidence_reference'] = 'skill_alias_lookup.csv' if candidates else None
        # Raw phrases are not candidate-specific human verification records.
        row['verification_information'] = None
        if row['mapping_status'] == 'Accepted':
            accepted.add(uri)
        results.append(row)
    return {'skill_mappings': results, 'accepted_esco_skill_uris': sorted(accepted)}

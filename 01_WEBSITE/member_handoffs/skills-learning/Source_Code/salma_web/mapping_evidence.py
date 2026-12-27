"""Read-only provenance lookup, never a course selection or ranking engine."""
import csv
import hashlib
import io
import re
from decimal import Decimal, InvalidOperation
from functools import lru_cache
from pathlib import Path
from types import MappingProxyType

MAPPING_FILE = (Path(__file__).resolve().parents[1] / 'FINAL_MEMBER_PACKAGE' /
                '02_FINAL_DATA/Task5_Course_Recommendations/Input_References/esco_course_mapping_approved.csv')
MAPPING_SHA256 = 'e4979d4d4b58e24cf7c7e461518406c325bfc33dabf8f331f66ab49757ab59a0'
ESCO_URI = re.compile(r'http://data\.europa\.eu/esco/skill/[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}')
FIELDS = {'course_id','conceptUri','course_url','match_status','human_review_status',
          'approved_for_recommendations','match_method','alias_type','matched_esco_alias',
          'course_skill','match_score','candidate_id'}

class MappingEvidenceError(ValueError):
    """Source integrity or missing evidence: never fabricate mapping provenance."""

def read_mapping_registry(path=MAPPING_FILE):
    try:
        blob = Path(path).read_bytes()
    except OSError as exc:
        raise MappingEvidenceError('Approved mapping registry unavailable') from exc
    if hashlib.sha256(blob).hexdigest() != MAPPING_SHA256:
        raise MappingEvidenceError('Approved mapping SHA-256 mismatch')
    reader = csv.DictReader(io.StringIO(blob.decode('utf-8-sig'),newline=''))
    if not FIELDS <= set(reader.fieldnames or []):
        raise MappingEvidenceError('Invalid approved mapping schema')
    registry = {}
    for r in reader:
        if (None in r or None in r.values() or
                r['approved_for_recommendations'].strip().lower() not in {'true','1','yes'} or
                r['match_status'].strip().lower() != 'matched' or
                r['human_review_status'].strip().lower() != 'approved' or
                not ESCO_URI.fullmatch(r['conceptUri']) or not r['course_id'] or
                not r['course_url'].startswith('https://') or not r['match_method'] or not r['candidate_id']):
            raise MappingEvidenceError('Invalid approved mapping row')
        try:
            score = Decimal(r['match_score'])
            if not score.is_finite() or not 0 <= score <= 1:
                raise MappingEvidenceError('Invalid source mapping score')
        except InvalidOperation as exc:
            raise MappingEvidenceError('Invalid source mapping score') from exc
        key = (r['course_id'],r['conceptUri'])
        if key in registry:
            raise MappingEvidenceError('Duplicate approved course–ESCO pair')
        registry[key] = MappingProxyType({
            'mapping_method': r['match_method'], 'alias_type': r['alias_type'],
            'matched_esco_alias': r['matched_esco_alias'], 'course_skill': r['course_skill'],
            'mapping_score': r['match_score'], 'mapping_reference': r['candidate_id'],
            'mapping_source': MAPPING_FILE.name,
            'mapping_approval': 'source_approved_metadata',
        })
    if len(registry) != 161:
        raise MappingEvidenceError('Unexpected approved mapping row count')
    return MappingProxyType(registry)

@lru_cache(maxsize=1)
def approved_mapping_registry():
    return read_mapping_registry()

def mapping_evidence(course_id, concept_uri):
    evidence = approved_mapping_registry().get((course_id,concept_uri))
    if evidence is None:
        raise MappingEvidenceError('No approved source mapping for course–ESCO pair')
    # Return a separate presentation record; cached source records are immutable.
    return dict(evidence)

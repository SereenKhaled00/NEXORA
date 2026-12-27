"""Audit 12.5.1: additive provenance; no changes to mapping decisions."""
import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Source_Code'))
from salma_services.normalization import normalize_skills, _resources, _alias_types

class TestNormalizationMetadata(unittest.TestCase):
    def test_preferred(self):
        row = normalize_skills(['manage musical staff'])['skill_mappings'][0]
        self.assertEqual(row['mapping_method'], 'exact_normalized_alias')
        self.assertIn('preferred', row['matched_alias_types'])
        self.assertEqual(row['evidence_reference'], 'skill_alias_lookup.csv')
        self.assertIsNone(row['verification_information'])
    def test_alternative(self):
        row = normalize_skills(['manage music staff'])['skill_mappings'][0]
        self.assertIn('alternative', row['matched_alias_types'])
        self.assertEqual(row['esco_preferred_label'], 'manage musical staff')
    def test_hidden(self):
        _, lookup, _ = _resources()
        key, uri = next((k,u) for (k,u), types in _alias_types().items()
                        if 'hidden' in types and lookup.get(k)==(u,))
        row = normalize_skills([key])['skill_mappings'][0]
        self.assertEqual(row['conceptUri'], uri)
        self.assertIn('hidden', row['matched_alias_types'])
    def test_ambiguity_not_resolved(self):
        r = normalize_skills(['abrade gemstones'])
        row = r['skill_mappings'][0]
        self.assertEqual(row['mapping_status'], 'Ambiguous')
        self.assertIsNone(row['conceptUri'])
        self.assertEqual(r['accepted_esco_skill_uris'], [])
        self.assertEqual([x['esco_uri'] for x in row['candidate_concepts']], row['candidate_uris'])
        self.assertEqual(len(row['candidate_concepts']),3)
        self.assertEqual(row['matched_alias_types'], [])
        self.assertIsNone(row['verification_information'])
    def test_no_fabricated_evidence(self):
        rows = normalize_skills([None,' ','zz_nexora_nonexistent_test_skill_99182'])['skill_mappings']
        for row in rows:
            for field in ('mapping_method','evidence_reference','verification_information'):
                self.assertIsNone(row[field])
            self.assertEqual(row['candidate_concepts'],[])
            self.assertEqual(row['matched_alias_types'],[])
    def test_all_candidate_provenance(self):
        mapper, lookup, labels = _resources()
        types = _alias_types()
        output = normalize_skills(list(lookup))
        accepted = set()
        for key, row in zip(lookup, output['skill_mappings']):
            expected = mapper.map_skill(key,lookup)
            for field in ('input_skill','normalized_skill','mapping_status','conceptUri','candidate_count','candidate_uris'):
                self.assertEqual(row[field],expected[field])
            self.assertEqual(row['candidate_concepts'], [dict(esco_uri=u,esco_preferred_label=labels[u],alias_types=list(types.get((key,u),()))) for u in expected['candidate_uris']])
            self.assertIsNone(row['verification_information'])
            if expected['mapping_status']=='Accepted': accepted.add(expected['conceptUri'])
        self.assertEqual(output['accepted_esco_skill_uris'],sorted(accepted))
        json.dumps(output,allow_nan=False)

if __name__ == '__main__':
    unittest.main(verbosity=2)

import json
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'Source_Code'))
from salma_services.normalization import normalize_skills, _resources

class TestWebNormalization(unittest.TestCase):
    def test_accepted(self):
        r = normalize_skills(['manage musical staff'])
        self.assertEqual(r['skill_mappings'][0]['mapping_status'], 'Accepted')
        self.assertEqual(len(r['accepted_esco_skill_uris']), 1)
    def test_ambiguous(self):
        r = normalize_skills(['abrade gemstones'])
        self.assertEqual(r['skill_mappings'][0]['mapping_status'], 'Ambiguous')
        self.assertEqual(r['skill_mappings'][0]['candidate_count'], 3)
        self.assertEqual(r['accepted_esco_skill_uris'], [])
    def test_unmapped(self):
        r = normalize_skills(['zz_nexora_nonexistent_test_skill_99182'])
        self.assertEqual(r['skill_mappings'][0]['mapping_status'], 'Unmapped')
        self.assertEqual(r['accepted_esco_skill_uris'], [])
    def test_unknown(self):
        r = normalize_skills([None, ' ', ''])
        self.assertTrue(all(x['mapping_status']=='Unknown' for x in r['skill_mappings']))
        self.assertEqual(r['accepted_esco_skill_uris'], [])
    def test_deduplication(self):
        r = normalize_skills(['manage musical staff', '  MANAGE MUSICAL STAFF ', 'manage music staff'])
        self.assertEqual(len(r['skill_mappings']), 3)
        self.assertEqual(len(r['accepted_esco_skill_uris']), 1)
    def test_empty(self):
        self.assertEqual(normalize_skills([]), {'skill_mappings': [], 'accepted_esco_skill_uris': []})
    def test_json_and_invalid_types(self):
        json.dumps(normalize_skills([None,'manage musical staff']), allow_nan=False)
        with self.assertRaises(TypeError): normalize_skills('Python')
        with self.assertRaises(TypeError): normalize_skills([123])
    def test_full_lookup_parity(self):
        mapper, lookup, _ = _resources()
        keys = list(lookup)
        output = normalize_skills(keys)
        for key, actual in zip(keys, output['skill_mappings']):
            expected = mapper.map_skill(key, lookup)
            for field in ('mapping_status','conceptUri','candidate_count','candidate_uris'):
                self.assertEqual(actual[field], expected[field])

if __name__ == '__main__':
    unittest.main(verbosity=2)

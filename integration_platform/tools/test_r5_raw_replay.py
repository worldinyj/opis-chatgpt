"""Unit tests for r5_raw_replay.py: synthetic error-path checks plus one
real, full-corpus execution against the actual pinned Git objects in this
repository (not a fixture). The full-corpus test is the executable record
that C10-PRE-R5-E2B's raw replay was actually run, not merely claimed."""
import json
import unittest
from pathlib import Path

from r5_raw_replay import read_pinned, run

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_PATH = REPO_ROOT / 'integration_platform/acceptance/c10_pre_r5/RAW_JSON_REPLAY_MANIFEST_V1.json'


class ReadPinnedSyntheticTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))
        self.real_pin = self.manifest['pins']['base']

    def test_reads_real_pinned_blob(self):
        doc = read_pinned(REPO_ROOT, self.real_pin)
        self.assertEqual(len(doc['records']), 38)

    def test_rejects_wrong_blob(self):
        bad = dict(self.real_pin, blob='0' * 40)
        with self.assertRaises(ValueError):
            read_pinned(REPO_ROOT, bad)

    def test_rejects_non_hex_ref(self):
        bad = dict(self.real_pin, ref='not-a-sha')
        with self.assertRaises(ValueError):
            read_pinned(REPO_ROOT, bad)

    def test_rejects_path_traversal(self):
        bad = dict(self.real_pin, path='../../../etc/passwd.json')
        with self.assertRaises(ValueError):
            read_pinned(REPO_ROOT, bad)

    def test_rejects_absolute_path(self):
        bad = dict(self.real_pin, path='/etc/passwd.json')
        with self.assertRaises(ValueError):
            read_pinned(REPO_ROOT, bad)

    def test_rejects_non_json_path(self):
        bad = dict(self.real_pin, path=self.real_pin['path'][:-5])
        with self.assertRaises(ValueError):
            read_pinned(REPO_ROOT, bad)


class ManifestCoverageTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))

    def test_incomplete_manifest_rejected(self):
        truncated = dict(self.manifest, inputs=self.manifest['inputs'][:-1])
        with self.assertRaises(ValueError):
            run(REPO_ROOT, truncated)

    def test_duplicate_key_manifest_rejected(self):
        dup = dict(self.manifest, inputs=self.manifest['inputs'][:-1] + [self.manifest['inputs'][0]])
        with self.assertRaises(ValueError):
            run(REPO_ROOT, dup)


class FullCorpusExecutionTests(unittest.TestCase):
    """Real execution against all 114 pinned submissions. No fixtures."""

    def setUp(self):
        self.manifest = json.loads(MANIFEST_PATH.read_text(encoding='utf-8'))

    def test_full_corpus_replay_executes_and_counts_match(self):
        result = run(REPO_ROOT, self.manifest)
        self.assertEqual(result['status'], 'REPLAY_EXECUTED_COUNTS_MATCH')
        self.assertEqual(result['cases'], 114)
        self.assertEqual(result['refs'], 4635)
        self.assertEqual(result['overlays'], 124)
        self.assertFalse(result['approved'])
        self.assertFalse(result['eligible'])
        self.assertFalse(result['can_ship'])
        self.assertFalse(result['actual_data_import'])
        models = {}
        for r in result['records']:
            models[r['model']] = models.get(r['model'], 0) + 1
        self.assertEqual(models, {'CHATGPT': 38, 'GEMINI': 38, 'CLAUDE': 38})


if __name__ == '__main__':
    unittest.main()

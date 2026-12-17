import unittest

from scripts.generate_official_agenda import _valid_empty


class EmptyCoverageTests(unittest.TestCase):
    def test_partial_coverage_is_not_empty(self):
        for state in ('ERROR', 'DEFERRED_BUDGET', 'NO_SUPPORTED_FIXTURES', 'CACHE_STALE'):
            with self.subTest(state=state):
                self.assertFalse(_valid_empty({'sources': [
                    {'state': 'OK', 'fixturesToday': 0},
                    {'state': state, 'fixturesToday': 0}]}))

    def test_filtered_cache_is_not_empty(self):
        self.assertFalse(_valid_empty({'guides': [
            {'state': 'CACHE_HIT', 'fixtures': 0, 'parsedFixtures': 2}]}))

    def test_explicit_empty_coverage(self):
        self.assertTrue(_valid_empty({'sources': [
            {'state': 'OK', 'fixturesToday': 0}], 'guides': [
            {'state': 'NO_MATCHES', 'fixtures': 0, 'parsedFixtures': 0}]}))

    def test_missing_evidence(self):
        self.assertFalse(_valid_empty({}))
        self.assertFalse(_valid_empty({'sources': [{'state': 'OK'}]}))

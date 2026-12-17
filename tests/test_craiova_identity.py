import json
import unittest
from datetime import date
from pathlib import Path
from scripts.prioritized_agendas import merge_rows, team_key


class CraiovaIdentity(unittest.TestCase):
    def test_scope_and_identity(self):
        config = json.loads((Path(__file__).resolve().parents[1] /
                             'sports_agenda_guides.json').read_text(encoding='utf8'))
        cup = 'UEFA Conference League'
        self.assertEqual(team_key('København', cup, config), team_key('Copenhagen', cup, config))
        wrong = dict(competition=cup, guideId='futbol-en-vivo-ar',
                     homeTeam='FCU Craiova 1948', awayTeam='København',
                     startTime='2026-12-17T17:00:00-03:00', sourceUrl='https://example.org/')
        correct = dict(wrong, guideId='ole-agenda', homeTeam='Universitatea Craiova',
                       awayTeam='Copenhagen')
        self.assertNotEqual(team_key(wrong['homeTeam'], cup, config),
                            team_key(correct['homeTeam'], cup, config))

        def merge(records):
            return merge_rows([], records, date.fromisoformat(records[0]['startTime'][:10]),
                              {'sources': []}, config)

        rows, conflicts = merge([wrong, correct])
        self.assertEqual([correct['homeTeam']], [row['homeTeam'] for row in rows])
        self.assertEqual('TEAM_IDENTITY_REVIEW', conflicts[0]['reason'])
        self.assertEqual(merge([correct])[0], rows)
        self.assertEqual(1, len(merge([dict(wrong, startTime='2027-01-12T17:00:00-03:00')])[0]))

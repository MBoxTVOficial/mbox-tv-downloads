import json
import unittest
from datetime import date
from pathlib import Path
from scripts.prioritized_agendas import merge_rows, team_key, guide_conflict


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

        second = dict(correct, guideId='tyc-agenda', awayTeam='FC Copenhague')
        records = [wrong, correct, second]
        rows, conflicts = merge(records)
        self.assertTrue(guide_conflict(rows[0], records, config))
        self.assertEqual(1, len(merge([wrong])[0]))
        self.assertEqual(merge([wrong, correct]), merge([wrong, wrong, correct]))
        self.assertTrue(guide_conflict(merge([wrong, correct])[0][0], [wrong, correct], config))
        self.assertEqual(team_key('Nordsjælland', cup, config), team_key('Nordsjaelland', cup, config))
        self.assertEqual([correct['homeTeam']], [row['homeTeam'] for row in rows])
        self.assertEqual('TEAM_IDENTITY_REVIEW', conflicts[0]['reason'])
        self.assertEqual(merge([correct])[0], rows)
        self.assertEqual(1, len(merge([dict(wrong, startTime='2027-01-12T17:00:00-03:00')])[0]))

        for day in ('2028-02-29', '2029-12-31', '2030-01-01'):
            with self.subTest(day=day):
                a = dict(wrong, homeTeam='Club Norte', awayTeam='Club Sur',
                         startTime=day + 'T23:45:00-03:00', competition='Bundesliga')
                b = dict(a, homeTeam='Club Este', guideId='ole-agenda')
                c = dict(b, guideId='tyc-agenda')
                chosen, issues = merge([a, b, c])
                self.assertEqual(['Club Este'], [x['homeTeam'] for x in chosen])
                self.assertTrue(guide_conflict(chosen[0], [a, b, c], config))
                self.assertEqual('TEAM_IDENTITY_REVIEW', issues[0]['reason'])
                moved = dict(b, startTime=day + 'T21:30:00-03:00')
                self.assertEqual(merge([b])[0][0]['providerFixtureId'],
                                 merge([moved])[0][0]['providerFixtureId'])
                self.assertEqual('KICKOFF_CONFLICT', merge([b, moved])[1][0]['reason'])
                self.assertTrue(guide_conflict(chosen[0], [b, moved], config))

    def test_scoped_labels_do_not_cross_competitions(self):
        config = json.loads((Path(__file__).resolve().parents[1] /
                             'sports_agenda_guides.json').read_text(encoding='utf8'))
        for league, first, second in [('Premier League', 'Newcastle United', 'Newcastle'),
                                      ('Premier League', 'Leeds United', 'Leeds Utd'),
                                      ('Bundesliga', 'SC Paderborn 07', 'Paderborn 07')]:
            self.assertEqual(team_key(first, league, config), team_key(second, league, config))
            self.assertNotEqual(team_key(first, 'LaLiga', config), team_key(second, 'LaLiga', config))
            self.assertNotEqual(team_key(first + ' U19', league, config), team_key(second, league, config))

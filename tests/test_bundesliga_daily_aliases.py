import unittest
import json
from pathlib import Path
from scripts.prioritized_agendas import team_key, exact_key

CONFIG = json.loads((Path(__file__).resolve().parents[1] / 'sports_agenda_guides.json').read_text(encoding='utf8'))

class BundesligaDailyAliases(unittest.TestCase):
    def test_aliases_are_date_independent_and_scoped(self):
        for a, b in [('Mainz', 'Mainz 05'), ('Colonia', 'FC Köln'),
                     ('Elversberg', 'SV Elversberg'), ('Hamburgo SV', 'Hamburger SV')]:
            self.assertEqual(team_key(a, 'Bundesliga', CONFIG), team_key(b, 'Bundesliga', CONFIG))
            self.assertNotEqual(team_key(a, 'LaLiga', CONFIG), team_key(b, 'LaLiga', CONFIG))

    def test_fixture_keys_keep_date_time_and_distinct_clubs(self):
        for day in ['2026-12-19', '2027-02-06']:
            for home, away, alias_home, alias_away in [
                ('Mainz 05', 'FC Köln', 'Mainz', 'Colonia'),
                ('SV Elversberg', 'Hamburger SV', 'Elversberg', 'Hamburgo SV')]:
                row = dict(competition='Bundesliga', homeTeam=home, awayTeam=away,
                           startTime=day+'T11:30:00-03:00')
                alias = dict(row, homeTeam=alias_home, awayTeam=alias_away)
                self.assertEqual(exact_key(row, CONFIG), exact_key(alias, CONFIG))
                self.assertNotEqual(exact_key(row, CONFIG), exact_key(dict(alias, startTime=day+'T12:30:00-03:00'), CONFIG))
                self.assertNotEqual(exact_key(row, CONFIG), exact_key(dict(alias, awayTeam='Unknown FC'), CONFIG))

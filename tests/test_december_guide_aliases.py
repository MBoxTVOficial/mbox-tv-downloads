import unittest
import json
from pathlib import Path
from scripts.prioritized_agendas import team_key

CONFIG = json.loads((Path(__file__).resolve().parents[1] / 'sports_agenda_guides.json').read_text(encoding='utf8'))

class DecemberGuideAliases(unittest.TestCase):
    def test_exact_scoped_aliases(self):
        for competition, pairs in {"Copa del Rey":{"castellon":"cd castellon","reddis":"reus fc reddis","arosa":"arosa sc","atletico de madrid":"at madrid","deportivo de a coruna":"deportivo","valencia":"valencia cf","cadiz":"cadiz cf","sporting de gijon":"sporting gijon","tenerife":"cd tenerife","granada":"granada cf"},"UEFA Conference League":{"borac banjaluka":"borac banja luka","riga":"riga fc","inter escaldes":"inter club d escaldes","inter d escaldes":"inter club d escaldes","aarhus":"agf aarhus","jablonec":"fkb jablonec","fc iberia":"fc iberia 1999","iberia":"fc iberia 1999","kaa gent":"gent","brann":"sk brann","midtjylland":"fc midtjylland","hnk hajduk split":"hajduk split","copenhagen":"kobenhavn","fc copenhague":"kobenhavn","fc twente":"twente","kairat almaty":"fc kairat","kups kuopio":"kups","monaco":"as monaco","estrella roja":"crvena zvezda","thun":"fc thun","stvv":"sint truiden vv","pafos":"pafos fc","brighton and hove":"brighton","kf egnatia":"klubi sportiv egnatia","zalgiris":"kauno zalgiris","friburgo":"freiburg"},"Bundesliga":{"bayern munchen":"fc bayern","bayern munich":"fc bayern"}}.items():
            for alias, canonical in pairs.items():
                with self.subTest(competition=competition, alias=alias):
                    self.assertEqual(team_key(alias, competition, CONFIG), team_key(canonical, competition, CONFIG))
                    self.assertNotEqual(team_key(alias, 'CONMEBOL Libertadores', CONFIG), team_key(canonical, 'CONMEBOL Libertadores', CONFIG))

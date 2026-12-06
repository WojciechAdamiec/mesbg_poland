import unittest

from location_stats import (
    LOCATION_CITY_GROUPS,
    LOCATION_EVENT_COUNTS,
    build_location_player_counts,
)


class LocationStatsTests(unittest.TestCase):
    def test_map_locations_and_event_counts_match_the_provided_list(self):
        expected = {
            "Warszawa": 16,
            "Wrocław": 15,
            "Bielsko-Biała": 16,
            "Kraków": 15,
            "Poznań": 13,
            "Trójmiasto": 13,
            "Rzeszów": 13,
            "Katowice": 13,
            "Łódź": 11,
            "Kielce": 10,
            "Bydgoszcz": 11,
            "ONLINE": 8,
            "Białystok": 3,
            "Rybnik": 4,
            "Lublin": 5,
            "Szczecin": 2,
        }
        self.assertEqual(LOCATION_EVENT_COUNTS, expected)
        self.assertEqual(set(LOCATION_CITY_GROUPS), set(expected))

    def test_counts_unique_local_and_online_players_in_2026_season(self):
        tournaments = [
            {
                "date": "2025-12-05",
                "tournament_type": "LOKAL",
                "city": {"name": "Warszawa"},
                "player_ids": ["one", "two"],
            },
            {
                "date": "2026-03-10",
                "tournament_type": "LOKAL",
                "city": {"name": "Warszawa"},
                "player_ids": ["two", "three"],
            },
            {
                "date": "2026-03-10",
                "tournament_type": "ONLINE",
                "city": {"name": "ONLINE"},
                "player_ids": ["three", "four"],
            },
            {
                "date": "2026-03-10",
                "tournament_type": "MASTER",
                "city": {"name": "Warszawa"},
                "player_ids": ["not-counted"],
            },
            {
                "date": "2025-12-04",
                "tournament_type": "LOKAL",
                "city": {"name": "Warszawa"},
                "player_ids": ["before-season"],
            },
            {
                "date": "2026-11-24",
                "tournament_type": "LOKAL",
                "city": {"name": "Warszawa"},
                "player_ids": ["next-season"],
            },
        ]

        result = build_location_player_counts(tournaments)
        self.assertEqual(result["Warszawa"], 3)
        self.assertEqual(result["ONLINE"], 2)
        self.assertEqual(result["Bielsko-Biała"], 0)

    def test_maps_nearby_tournament_city_to_its_location(self):
        result = build_location_player_counts([
            {
                "date": "2026-06-01",
                "tournament_type": "LOKAL",
                "city": {"name": "Toruń"},
                "player_ids": ["one", "two"],
            },
        ])
        self.assertEqual(result["Bydgoszcz"], 2)

    def test_unmapped_2026_tournament_city_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "has no map location"):
            build_location_player_counts([
                {
                    "date": "2026-06-01",
                    "tournament_type": "LOKAL",
                    "city": {"name": "Unknown town"},
                    "player_ids": ["one"],
                },
            ])


if __name__ == "__main__":
    unittest.main()

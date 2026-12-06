import math
import unittest

import app
import dash_mantine_components as dmc
from pages import locations


class LocationsMapTests(unittest.TestCase):
    def test_marker_sizes_use_event_and_player_counts(self):
        sizes = locations.INITIAL_MAP_FIGURE.data[1].marker.size
        for size, (_, location) in zip(sizes, locations.centers.iterrows()):
            expected = 12 + 6.75 * math.sqrt(location["events"] + location["players"])
            self.assertAlmostEqual(size, expected)

        self.assertEqual(locations.get_size(0, 0), 12)
        self.assertEqual(locations.get_size(4, 5), 32.25)
        self.assertGreater(locations.get_size(5, 5), locations.get_size(4, 5))
        self.assertGreater(locations.get_size(4, 6), locations.get_size(4, 5))

    def test_selection_only_enlarges_selected_marker(self):
        names = locations.centers["name"].tolist()
        original = locations.get_marker_style()["sizes"]
        selected = locations.get_marker_style(names[0])["sizes"]
        self.assertEqual(selected[0], original[0] + 5)
        self.assertEqual(selected[1:], original[1:])

    def test_map_colors_and_cards_use_requested_size_categories(self):
        groups = {
            "Large": {"Kraków", "Warszawa", "Bielsko-Biała", "Katowice", "Wrocław", "Poznań", "Trójmiasto", "Bydgoszcz"},
            "Medium": {"Rzeszów", "ONLINE", "Kielce", "Łódź"},
            "Small": {"Rybnik", "Szczecin", "Lublin", "Białystok"},
        }
        colors = dict(zip(locations.centers["name"], locations.get_marker_style()["colors"]))
        self.assertEqual(set(colors), set().union(*groups.values()))
        for category, names in groups.items():
            for name in names:
                with self.subTest(location=name):
                    self.assertEqual(colors[name], locations.SIZE_COLORS[category])
                    card = locations.create_center_card(name)
                    header = next(section for section in card.children if isinstance(section, dmc.Group))
                    self.assertEqual(header.children[-1].children.children, f"{category} Community")

    def test_locations_callback_outputs_are_page_scoped(self):
        app.app._setup_server()

        self.assertIn(
            "..locations-map.figure...locations-center-card-container.children"
            "...locations-selected-center-store.data..",
            app.app.callback_map,
        )
        self.assertNotIn(
            "..centers-map.figure...center-card-container.children"
            "...selected-center-store.data..",
            app.app.callback_map,
        )


if __name__ == "__main__":
    unittest.main()

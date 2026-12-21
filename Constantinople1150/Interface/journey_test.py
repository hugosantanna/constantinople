"""A journey only offers filters backed by its actual screen selection."""
from unittest import TestCase

from publish import journey_filters


class JourneyFilters(TestCase):
    def setUp(self):
        self.system = {"families": [{"id": key} for key in ("city", "combat", "collection")],
                       "pieces": ["buckler", "sword", "kite"]}

    def test_combat_only(self):
        view = journey_filters(self.system, [{"area": "combat"}] * 2)
        self.assertEqual(view["families"], [{"id": "combat"}])
        self.assertEqual(view["pieces"], [])
        self.assertEqual(len(self.system["families"]), 3)
        self.assertEqual(len(self.system["pieces"]), 3)

    def test_only_selected_equipment_in_native_order(self):
        rows = [{"area": "collection", "piece": {"id": key}} for key in ("kite", "buckler")]
        view = journey_filters(self.system, rows + [{"area": "city"}])
        self.assertEqual([family["id"] for family in view["families"]], ["city", "collection"])
        self.assertEqual(view["pieces"], ["buckler", "kite"])

    def test_system_without_collection(self):
        no_collection = {"families": self.system["families"][:1]}
        self.assertEqual(journey_filters(no_collection, [{"area": "city"}]), no_collection)

import unittest

from schema_mapper import SchemaMappingAgent


class TestSchemaMappingAgent(unittest.TestCase):
    def setUp(self):
        self.agent = SchemaMappingAgent({
            "nitrogen": ["n", "soil_n"],
            "rainfall": ["rain", "precipitation"],
        })

    def test_exact_alias(self):
        result = self.agent.map_column("Soil_N")
        self.assertEqual(result["suggested_column"], "nitrogen")
        self.assertEqual(result["match_type"], "exact")

    def test_partial_match_requires_review(self):
        result = self.agent.map_column("rainfall_total")
        self.assertEqual(result["suggested_column"], "rainfall")
        self.assertTrue(result["review_required"])

    def test_unknown_column(self):
        result = self.agent.map_column("soil_moisture")
        self.assertEqual(result["match_type"], "unknown")
        self.assertTrue(result["review_required"])

    def test_ambiguous_match(self):
        agent = SchemaMappingAgent({
            "rainfall": ["rain"],
            "drainage": ["rain"],
        })
        result = agent.map_column("rain")
        self.assertEqual(result["match_type"], "ambiguous")
        self.assertIsNone(result["suggested_column"])


if __name__ == "__main__":
    unittest.main()

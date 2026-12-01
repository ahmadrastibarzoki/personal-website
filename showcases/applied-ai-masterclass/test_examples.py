import unittest
from examples import InputError, task_contract, review_claims, route_request, lookup_inventory, demo, CATALOG

class TaskTests(unittest.TestCase):
    def test_contract(self):
        self.assertEqual(task_contract(" goal ", "table", "check")["goal"], "goal")
    def test_empty_goal(self):
        with self.assertRaisesRegex(InputError, "invalid_goal"):
            task_contract(" ", "table", "check")
    def test_no_deliverable(self):
        with self.assertRaisesRegex(InputError, "invalid_deliverable"):
            task_contract("goal", None, "check")
    def test_no_verification(self):
        with self.assertRaisesRegex(InputError, "invalid_verification"):
            task_contract("goal", "table", "")
    def test_overlong_input(self):
        with self.assertRaises(InputError):
            task_contract("a"*501, "table", "check")

class EvidenceTests(unittest.TestCase):
    def test_known_source(self):
        out = review_claims([{"claim":"sample","source_id":"A"}], {"A"})
        self.assertEqual(out["results"][0]["status"], "SOURCE_REFERENCE_FOUND")
        self.assertIs(out["fact_checked"], False)
    def test_unknown_source(self):
        self.assertEqual(review_claims([{"claim":"x","source_id":"B"}], {"A"})["results"][0]["status"], "REVIEW_REQUIRED")
    def test_missing_source(self):
        self.assertEqual(review_claims([{"claim":"x","source_id":None}], {"A"})["results"][0]["status"], "REVIEW_REQUIRED")
    def test_invalid_claim_shape(self):
        with self.assertRaises(InputError):
            review_claims([{"claim":"x"}], {"A"})
    def test_invalid_source_registry(self):
        with self.assertRaises(InputError):
            review_claims([{"claim":"x","source_id":"A"}], ["A"])
    def test_invalid_batch(self):
        with self.assertRaises(InputError):
            review_claims([], {"A"})
    def test_invalid_source_id(self):
        with self.assertRaises(InputError):
            review_claims([{"claim":"x","source_id":123}], {"A"})

class RoutingTests(unittest.TestCase):
    def r(self, category, human=False):
        return route_request({"request_id":"R-01","category":category,"requires_human":human})
    def test_finance_always_review(self):
        self.assertEqual(self.r("FINANCE")["route"],"HUMAN_REVIEW")
    def test_unknown_always_review(self):
        self.assertEqual(self.r("OTHER")["route"],"HUMAN_REVIEW")
    def test_explicit_human(self):
        self.assertEqual(self.r("PRODUCT",True)["route"],"HUMAN_REVIEW")
    def test_safe_category_draft_only(self):
        self.assertEqual(self.r(" general ")["route"],"DRAFT_ONLY")
    def test_never_authorize(self):
        for c in ["FINANCE","PRODUCT","GENERAL","OTHER"]:
            out = self.r(c)
            self.assertIs(out["send_authorized"], False)
            self.assertIs(out["write_enabled"], False)
    def test_string_boolean_rejected(self):
        with self.assertRaises(InputError):
            self.r("GENERAL","false")
    def test_extra_field_rejected(self):
        with self.assertRaises(InputError):
            route_request({"request_id":"X","category":"GENERAL","requires_human":False,"write_enabled":True})

class InventoryTests(unittest.TestCase):
    def test_code_and_name(self):
        self.assertEqual(lookup_inventory("EX-02"), lookup_inventory(" desk lamp "))
    def test_zero_not_unknown(self):
        self.assertEqual(lookup_inventory("Notebook")["product"]["quantity"],0)
        self.assertIsNone(lookup_inventory("missing")["product"])
    def test_unknown(self):
        self.assertEqual(lookup_inventory("missing")["status"],"NOT_FOUND")
    def test_invalid(self):
        with self.assertRaises(InputError):
            lookup_inventory("")
    def test_no_mutation(self):
        before = tuple(CATALOG)
        out = lookup_inventory("Notebook")
        out["product"]["quantity"] = 100
        self.assertEqual(tuple(CATALOG),before)
        self.assertEqual(lookup_inventory("Notebook")["product"]["quantity"],0)
    def test_read_only(self):
        self.assertIs(lookup_inventory("Pen")["write_enabled"],False)
        self.assertIs(lookup_inventory("missing")["write_enabled"],False)

class DemoTests(unittest.TestCase):
    def test_demo_outputs(self):
        out = demo()
        self.assertEqual(set(out),{"task","evidence","routing","inventory"})
        self.assertEqual(out["routing"]["route"],"HUMAN_REVIEW")
        self.assertIs(out["evidence"]["fact_checked"],False)

if __name__ == "__main__":
    unittest.main()

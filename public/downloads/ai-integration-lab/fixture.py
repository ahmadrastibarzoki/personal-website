"""Synthetic reference checks, no network, LLM or real store."""
import unittest
POLICIES=[
 {"id":"R1","version":2,"active":True,"topic":"refund unopened","answer":"14 days"},
 {"id":"R0","version":1,"active":False,"topic":"refund unopened","answer":"30 days"},
 {"id":"S1","version":1,"active":True,"topic":"shipping standard","answer":"3 days"},
]
def retrieve(query, policies=POLICIES):
    tokens=set(query.lower().split())
    hits=[p for p in policies if p["active"] and set(p["topic"].split()) <= tokens]
    return hits
def answer(query, policies=POLICIES):
    hits=retrieve(query,policies)
    if len(hits)!=1:
        return {"status":"unknown","answer":None,"sources":[]}
    p=hits[0]
    return {"status":"grounded","answer":p["answer"],"sources":[p["id"]]}
class Store:
    def __init__(self):
        self.stock={"A01":5}
        self.events=set()
    def event(self,event_id):
        if not isinstance(event_id,str) or not event_id:
            raise ValueError("invalid event id")
        if event_id in self.events:
            return "duplicate"
        self.events.add(event_id)
        return "accepted"
    def execute(self, tool, args, scopes):
        if tool!="get_stock" or "inventory:read" not in scopes:
            raise PermissionError("denied")
        if set(args)!={"sku"} or not isinstance(args["sku"],str):
            raise ValueError("invalid arguments")
        if args["sku"] not in self.stock:
            raise KeyError("unknown sku")
        return {"sku":args["sku"],"available":self.stock[args["sku"]]}
class Checks(unittest.TestCase):
    def setUp(self): self.s=Store()
    def test_active(self): self.assertEqual(answer("refund unopened"),{"status":"grounded","answer":"14 days","sources":["R1"]})
    def test_stale(self): self.assertNotIn("R0",answer("refund unopened")["sources"])
    def test_unknown(self): self.assertEqual(answer("warranty")["status"],"unknown")
    def test_ambiguous(self): self.assertEqual(answer("refund unopened shipping standard")["status"],"unknown")
    def test_conflict(self): self.assertEqual(answer("refund unopened",POLICIES+[dict(POLICIES[0],id="R2",answer="7 days")])["status"],"unknown")
    def test_shipping(self): self.assertEqual(answer("shipping standard")["sources"],["S1"])
    def test_event(self): self.assertEqual(self.s.event("E1"),"accepted")
    def test_duplicate(self): self.s.event("E1"); self.assertEqual(self.s.event("E1"),"duplicate")
    def test_bad_event(self): self.assertRaises(ValueError,self.s.event,"")
    def test_read(self): self.assertEqual(self.s.execute("get_stock",{"sku":"A01"},{"inventory:read"})["available"],5)
    def test_no_scope(self): self.assertRaises(PermissionError,self.s.execute,"get_stock",{"sku":"A01"},set())
    def test_write_denied(self): self.assertRaises(PermissionError,self.s.execute,"set_stock",{"sku":"A01"},{"inventory:read"})
    def test_schema(self): self.assertRaises(ValueError,self.s.execute,"get_stock",{"sku":"A01","qty":9},{"inventory:read"})
    def test_unknown_sku(self): self.assertRaises(KeyError,self.s.execute,"get_stock",{"sku":"X"},{"inventory:read"})
    def test_no_mutation(self): self.s.execute("get_stock",{"sku":"A01"},{"inventory:read"}); self.assertEqual(self.s.stock,{"A01":5})
if __name__=="__main__":
    unittest.main(verbosity=2)

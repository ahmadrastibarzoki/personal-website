"""Send synthetic HTTP requests to a running tutorial n8n webhook."""
import json
import sys
import urllib.request
import urllib.error
import unittest

URL = sys.argv.pop(1) if len(sys.argv) > 1 and sys.argv[1].startswith("http") else "http://127.0.0.1:5678/webhook/tutorial-ai-intake"

def request(payload):
    req = urllib.request.Request(URL, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=20) as res:
            return res.status, json.load(res)
    except urllib.error.HTTPError as err:
        with err:
            return err.code, json.load(err)

class WorkflowAcceptance(unittest.TestCase):
    def model(self, message, code, route, status):
        got, body = request({"request_id":"DEMO-01","message":message})
        self.assertEqual(got, code, body)
        self.assertEqual(body["request_id"], "DEMO-01")
        self.assertEqual(body["status"], status)
        self.assertEqual(body["route"], route)
        self.assertIs(body["send_authorized"], False)
    def test_product(self):
        self.model("Synthetic product question",200,"DRAFT_ONLY","VALIDATED")
    def test_billing(self):
        self.model("Synthetic billing question",200,"HUMAN_REVIEW","VALIDATED")
    def test_unclear(self):
        self.model("Synthetic unclear question",200,"HUMAN_REVIEW","VALIDATED")
    def test_explicit_review(self):
        self.model("FIXTURE_REVIEW",200,"HUMAN_REVIEW","VALIDATED")
    def test_invalid_input(self):
        for payload in [{}, {"request_id":"!","message":"x"}, {"request_id":"D","message":" "}, {"request_id":"D","message":"x"*1001}, {"request_id":"D","message":"x","send_authorized":True}]:
            with self.subTest(payload=payload):
                code, body = request(payload)
                self.assertEqual(code,400,body)
                self.assertEqual(body,{"status":"INVALID_INPUT","send_authorized":False})
    def test_bad_json(self):
        self.model("FIXTURE_BAD_JSON",502,"HUMAN_REVIEW","MODEL_ERROR")
    def test_extra_field(self):
        self.model("FIXTURE_EXTRA_FIELD",502,"HUMAN_REVIEW","MODEL_ERROR")
    def test_wrong_type(self):
        self.model("FIXTURE_WRONG_TYPE",502,"HUMAN_REVIEW","MODEL_ERROR")
    def test_unknown_category(self):
        self.model("FIXTURE_UNKNOWN_CATEGORY",502,"HUMAN_REVIEW","MODEL_ERROR")
    def test_http_error(self):
        self.model("FIXTURE_HTTP_ERROR",502,"HUMAN_REVIEW","MODEL_ERROR")

if __name__ == "__main__":
    unittest.main(verbosity=2)

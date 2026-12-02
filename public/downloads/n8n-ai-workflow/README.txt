Independent tutorial — n8n AI workflow, 2026-12-02
All data are fictional. No credentials. No action authorization. Keep on localhost.
1. Start Python 3: python mock_model.py
2. Import workflow.json into a local n8n 2.x instance running directly on the same host.
3. For editor test: Listen for Test Event, POST to http://127.0.0.1:5678/webhook-test/tutorial-ai-intake with {"request_id":"DEMO-01","message":"Synthetic product question"}. Listen again before each test request.
4. For repeatable acceptance tests, publish the workflow in an isolated local instance. Run python acceptance.py
5. The fixture listens on 127.0.0.1:8766. If n8n runs inside a container, its localhost is not your host; adapt networking or use an isolated Linux host-network test as in CI.
6. For a live model, change the Model HTTP node endpoint, model name and credentials to a provider with compatible chat-completions response shape. This is not a tested live integration. Review privacy, authentication, rate limiting, timeouts, idempotency, logging and human approval before real use.
No real model, course material, customer information or secret is included.

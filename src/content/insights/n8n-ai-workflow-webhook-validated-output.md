---
title: "n8n AI Workflow Tutorial: From Webhook to Validated Output"
description: "Build an n8n AI workflow with a POST webhook, model HTTP request, strict JSON validation and human review. Download the workflow and repeatable local tests."
summary: "An independent hands-on tutorial for building a six-node AI-assisted request intake workflow. Run a deterministic local model API fixture, test successful and rejected requests, then understand how to replace the fixture with a real provider safely."
category: "AI Automation & Engineering"
datePublished: 2026-12-02
dateModified: 2026-12-07
keywords:
  - "n8n AI workflow"
  - "n8n webhook tutorial"
  - "JSON validation"
  - "AI workflow testing"
  - "human in the loop"
  - "n8n HTTP Request"
  - "AI automation"
image: "/images/n8n-ai-workflow-validation.svg"
imageAlt: "Diagram of a webhook, input gate, model API and output gate; invalid inputs return 400, model failures return 502, no sending or writing."
draft: false
sources:
  - title: "n8n — Webhook"
    url: "https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/"
  - title: "n8n — Respond to Webhook"
    url: "https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.respondtowebhook/"
  - title: "n8n — HTTP Request"
    url: "https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.httprequest/"
  - title: "n8n — Code node"
    url: "https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.code/"
  - title: "n8n — If node"
    url: "https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.if/"
  - title: "n8n — Server CLI"
    url: "https://docs.n8n.io/deploy/host-n8n/configure-n8n/use-the-command-line.md"
  - title: "n8n 2.49.8 release"
    url: "https://github.com/n8n-io/n8n/releases/tag/n8n%402.49.8"
---

## Build a workflow around an outcome

A workflow that calls a language model is easy to demonstrate. A workflow that handles malformed inputs, unreliable model responses and uncertain requests is more useful. In this practical example, a fictional customer sends a short message and the workflow returns a classification draft or a request for human review. It does not send an email, modify a database or approve a purchase.

This independent example uses **n8n 2.49.8**, a local deterministic HTTP fixture and invented data. The fixture mimics the shape of a chat-completions response; it does not perform language-model inference. This distinction makes the integration test repeatable without API credentials. Real model accuracy and production readiness require separate evaluation.

The approach complements my [Applied AI course case study](/projects/applied-ai-masterclass/) for Pelle be Pelle, and the [independent public course examples](https://github.com/ahmadrastibarzoki/applied-ai-masterclass). The tutorial is newly written, not a redistribution of the commercial course.

<img src="/images/n8n-ai-workflow-validation.svg" alt="Workflow architecture and fail-closed paths" width="1600" height="900">

## 1. Download the runnable example

Download the [complete ZIP package](/downloads/n8n-ai-workflow/n8n-ai-workflow.zip) and extract it to one directory. Alternatively, get the four files individually below or use the [GitHub source folder](https://github.com/ahmadrastibarzoki/personal-website/tree/main/public/downloads/n8n-ai-workflow). The archive is generated at build time from the same four source files used for the integration test.

- [workflow.json — import into n8n](/downloads/n8n-ai-workflow/workflow.json)
- [mock_model.py — local model API simulator](https://github.com/ahmadrastibarzoki/personal-website/blob/main/public/downloads/n8n-ai-workflow/mock_model.py)
- [acceptance.py — automated HTTP checks](https://github.com/ahmadrastibarzoki/personal-website/blob/main/public/downloads/n8n-ai-workflow/acceptance.py)
- [README.txt — setup and scope](/downloads/n8n-ai-workflow/README.txt)

You need a local n8n instance and Python 3. No external API key is required for the fixture. The example uses a localhost-only setup; do not expose this unauthenticated webhook to the internet. Use a disposable instance for testing rather than an existing production environment.

## 2. Define input and output contracts

The endpoint accepts exactly two fields:

```json
{"request_id":"DEMO-01","message":"Synthetic product question"}
```

The request identifier is 1–64 ASCII letters, digits, underscores or hyphens. The message must be a nonempty string, no more than 1000 characters. Additional fields are rejected, including a client-supplied authorization flag.

The model is asked for exactly three fields: `category` (PRODUCT, GENERAL, BILLING or OTHER), `requires_human` (a JSON boolean) and a nonempty `summary` of at most 300 characters. The workflow retains the original request identifier itself rather than asking the model to reproduce it. This is a deliberately small schema; in larger projects use a versioned schema and a dedicated validator.

An example successful response from the fixture is:

```json
{
  "request_id": "DEMO-01",
  "status": "VALIDATED",
  "category": "PRODUCT",
  "summary": "Synthetic classification",
  "route": "DRAFT_ONLY",
  "send_authorized": false
}
```

Validated means the response meets the contract. It does not mean that the classification or summary is factually correct. Read [Practical data validation for AI-ready pipelines](/insights/practical-data-validation-ai-ready-pipelines/) for the distinction between structural and semantic checks.

## 3. Understand each node

| Node | Responsibility |
| --- | --- |
| Webhook | Accept POST requests at tutorial-ai-intake |
| Validate input | Reject malformed or oversize values before the model call |
| Valid input? | Route invalid requests directly to Respond |
| Model HTTP | POST a system instruction and customer message to a local chat-completions fixture |
| Validate output | Check HTTP status, parse JSON and apply schema and routing rules |
| Respond | Return the selected JSON body and HTTP status |

The [Webhook documentation](https://docs.n8n.io/integrations/builtin/core-nodes/n8n-nodes-base.webhook/) distinguishes the test endpoint from the published endpoint. The imported node uses the Respond to Webhook response mode. Both conditional paths end at the same response node; there is no Merge node.

The first Code node uses ordinary JavaScript. It accepts one webhook item, checks its body, and emits either a valid input item or a ready-to-return error. The If node reads the boolean flag. On the true branch, HTTP Request sends the JSON body to the fixed local address. The caller cannot select a destination URL or model name.

The HTTP node requests a full response and uses Never Error for HTTP error status codes. Its error-continuation behavior lets a transport error reach validation rather than intentionally treating a failed call as success. The second Code node rejects non-200 responses, missing content, oversized content, invalid JSON, unexpected fields and invalid types. A model-provided authorization field is not accepted. The response node takes the status and body produced by these deterministic checks.

## 4. Run the workflow locally

Start the fixture from the directory containing the downloads:

```bash
python mock_model.py
```

It listens at 127.0.0.1:8766. In n8n, create a workflow and import workflow.json via the editor's import option. Inspect the nodes before executing. The HTTP Request URL is `http://127.0.0.1:8766/v1/chat/completions`. This assumes n8n runs directly on the same machine. A Docker container has its own localhost; the integration test uses isolated Linux host networking. Do not change networking on an existing production instance just to run the example.

Click **Listen for Test Event** in the Webhook node, then use a terminal (Windows PowerShell example):

```powershell
$body = @{request_id="DEMO-01"; message="Synthetic product question"} | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri "http://127.0.0.1:5678/webhook-test/tutorial-ai-intake" -ContentType "application/json" -Body $body
```

Listen again before another editor test. For a repeated automated test in a disposable local instance, publish the workflow and use its production path, which here is still local:

```bash
python acceptance.py
```

If your n8n port differs, pass the full webhook URL as the first argument. In n8n 2.x the published workflow is what registers the production webhook. If a webhook returns 404, inspect the URL, test listener or published state first. Do not send real customer messages to this example.

## 5. Exercise the failure paths

The accompanying acceptance script sends real HTTP requests to the n8n endpoint, while the model service returns controlled responses. It covers these scenarios:

| Synthetic input or fixture behavior | Expected HTTP status | Expected route |
| --- | --- | --- |
| Product classification | 200 | DRAFT_ONLY |
| Billing classification | 200 | HUMAN_REVIEW |
| Other/unclear classification | 200 | HUMAN_REVIEW |
| Explicit review flag | 200 | HUMAN_REVIEW |
| Missing, invalid or oversize input, extra input field | 400 | No model route |
| Invalid model JSON | 502 | HUMAN_REVIEW |
| Extra model field attempting authorization | 502 | HUMAN_REVIEW |
| String instead of boolean | 502 | HUMAN_REVIEW |
| Unknown category | 502 | HUMAN_REVIEW |
| Model HTTP 503 | 502 | HUMAN_REVIEW |

Every returned response sets send_authorized to false. The fixture is deterministic; these tests exercise integration and routing, not language-model quality. Check the [integration workflow and its recorded runs](https://github.com/ahmadrastibarzoki/personal-website/actions/workflows/n8n-tutorial.yml) for the exact revision and result. The public download is the same workflow used by that test.

## 6. Connect a real language model only after the baseline works

In the Model HTTP node, select a provider that exposes a compatible chat-completions API. Replace the fixed URL and tutorial-mock model identifier with the provider's documented endpoint and model. Configure authentication through n8n Credentials, not through the JSON export or a hard-coded Authorization header. An appropriately configured local model server can avoid sending the message to a hosted provider; localhost is not a substitute for access control.

Keep the system instruction separate from the user message, and keep the output gate outside the model. Ask for structured output where the provider supports it, but independently validate the response anyway. If the provider returns a different response envelope, adapt the extraction code and rerun the integration checks. This tutorial has not validated any paid model or live LLM's classification accuracy.

Use a labeled synthetic evaluation set covering ambiguous messages, mixed requests, Persian text, prompt injection, refusals and timeouts. Record false acceptance and false review rates by category. A structurally valid but wrong category is still possible. The current policy always prevents sends; it cannot guarantee that all sensitive cases are recognized.

## 7. Before a production deployment

This is a fixed workflow with a model call, not an autonomous agent. The model cannot select tools or execute side effects. Add authentication at the boundary, enforce request size before JSON parsing, rate-limit callers and check data minimization before using real customer data. Set timeouts, bounded retry policies and durable idempotency keys if side effects are introduced. A repeated request identifier in this demonstration does not deduplicate anything.

The demo disables saved successful and failed execution data in its workflow settings, but that is not a comprehensive logging or retention guarantee. Review instance logs, reverse proxies, model providers and access to executions. Treat model summaries as untrusted text when rendering elsewhere. Establish a real human approval workflow and independently verify permissions before any new send or write node is added.

For design patterns involving approval and audit evidence, see [Human-in-the-loop AI workflows](/insights/human-in-the-loop-ai-workflows-approval-audit-failure-recovery/).

## Separate integration acceptance from model acceptance

A green fixture test establishes that the tested request/response paths work with controlled inputs. Before substituting a real model, define a labeled evaluation set with expected categories and review decisions; record the model/version, prompt, evaluation dataset, policy and the error counts. Report the proportion of cases incorrectly allowed into a draft route separately from cases unnecessarily sent to review. Inspect incorrect cases instead of tuning on the final evaluation set. An accepted draft is not permission to send it.

If the task can be solved entirely with deterministic rules, skip the LLM. If it requires model-selected tools, compare that design with this fixed workflow using [the workflow and agent design guide](/insights/from-ai-prototype-to-usable-product/) and [the MCP read-only preview case study](/insights/ai-task-management-portal-mcp-approval-gates/). Keep external actions outside the tutorial's tested boundary.

## Frequently asked questions

**Do I need a paid AI API?** No, the fixture exercises the workflow without a key. A live model is a separate integration.

**Why not just trust JSON mode?** JSON syntax does not prove that the correct fields, types or policy constraints were respected.

**Is HTTP 200 proof the AI was correct?** No. It indicates that the workflow accepted the output contract and selected a draft or review route.

**Can I add Gmail after the response?** Not as a direct consequence of this model result. Design a separate approved execution path with explicit authority, deduplication and auditing.

The point of the exercise is not to maximize the number of nodes. It is to make the boundary between a model's proposal and a system's decision explicit and testable.

For platform choice, billing units and hosting responsibilities, see the [n8n vs Make vs Zapier comparison](/insights/n8n-vs-make-vs-zapier/).

For a locally hosted language-model backend, use the [Ollama memory and context diagnostic guide](/insights/ollama-local-model-context-memory/) to measure headroom separately from workflow validation.

Related practical guides: [MCP vs API vs Webhook: Practical Integration Patterns](/insights/mcp-vs-api-vs-webhook/) · [RAG for Business Rules in n8n: Retrieval, Chunking and Evaluation](/insights/rag-business-rules-n8n/).

---
title: "RAG for Business Rules in n8n: Retrieval, Chunking and Evaluation"
description: "Design a grounded n8n RAG workflow for fictional business policies, with version-aware retrieval, citations, abstention and separate evaluation of retrieval and answers."
summary: "A practical, reproducible design for answering business-rule questions, keeping policy versions and access controls explicit. A deterministic offline fixture checks evidence selection; model and n8n runtime are not benchmarked."
category: "AI Automation & Engineering"
datePublished: 2026-12-28
editorialDate: 2026-12-23
dateModified: 2026-12-28
keywords:
  - "n8n RAG tutorial"
  - "RAG business rules"
  - "retrieval evaluation"
  - "chunking strategy"
  - "grounded answers"
image: "/images/rag-business-rules.svg"
imageAlt: "VERSIONED POLICY → RETRIEVE → ANSWER / ABSTAIN; conceptual diagram, not a benchmark."
draft: false
sources:
  - title: "n8n — Retrieve relevant context"
    url: "https://docs.n8n.io/build/integrate-ai/understand-ai-components/retrieve-relevant-context.md"
  - title: "n8n — Understand why to test"
    url: "https://docs.n8n.io/build/integrate-ai/test-and-improve-ai-workflows/understand-why-to-test.md"
  - title: "NIST AI 600-1"
    url: "https://doi.org/10.6028/NIST.AI.600-1"
---

<img src="/images/rag-business-rules.svg" alt="VERSIONED POLICY to RETRIEVE to ANSWER / ABSTAIN" width="1600" height="900" loading="lazy">

## Start from a policy, not a chatbot

A fictional retailer publishes refund policy R1 version 2: unopened goods may be returned within 14 days. The superseded R0 version 1 allowed 30 days. S1 covers standard shipping (3 days). These are invented rules, not legal or retailer advice. A fluent response citing R0 is wrong even if retrieval found a plausible document.

## 1. Design ingestion and retrieval

In n8n, use a separate ingestion workflow to load approved documents, attach policy ID, version, effective date and access group, then insert into a vector store using an embedding model and document loader. Keep the same embedding configuration for queries. Split by policy section or decision rule rather than arbitrary pages; preserve the rule, exceptions and source identifier together. A 300-token chunk with overlap is only a starting hypothesis, not a universal optimum.

For the question workflow, validate request and identity, retrieve only policies the caller may see, filter current versions, then provide relevant evidence to a model for a structured response. Use a vector-store query or retriever, then a constrained generation step and output validation. The [n8n RAG guide](https://docs.n8n.io/build/integrate-ai/understand-ai-components/retrieve-relevant-context.md) describes the ingestion and query paths. Choose storage appropriate to durability and privacy; an in-memory vector store is a demo option, not a durable business-policy registry.

| Stage | Required output | Failure action |
| --- | --- | --- |
| Ingest | Versioned chunks, source IDs, ACL | Quarantine unapproved document |
| Retrieve | Relevant authorized active policies | Abstain on missing/conflicting evidence |
| Generate | Answer + evidence IDs or unknown | Reject unsupported references |
| Evaluate | Retrieval and answer outcomes | Investigate regression before rollout |

## 2. Separate evaluation metrics

For a labeled question, compare retrieved active IDs with gold IDs. Recall@k is the number of relevant IDs retrieved in the top k divided by the number of gold relevant IDs (when the gold set is nonempty). Precision@k uses the count of returned results as denominator, with explicit handling of empty results. Evaluate final answer correctness and source support separately. For unanswerable inputs, report the correct abstention rate and the false-answer rate separately. Never let a high average mask a critical false policy answer.

A synthetic reference fixture below deliberately uses exact topic matching, not embeddings or an LLM. It checks active R1, stale R0 exclusion, shipping S1, unknown question, ambiguous multi-topic question and conflicting active records. Conflict results in unknown rather than silently selecting a rule.

```json
{"status":"grounded","answer":"14 days","sources":["R1"]}
```

## 3. Reproduce and extend

Download the [Python fixture](/downloads/ai-integration-lab/fixture.py) and run `python3 fixture.py`. All 15 tests across the lab passed offline, including six retrieval/answer contract tests. This is a deterministic contract test, not a measured embedding recall, model accuracy or n8n execution. For an actual n8n evaluation, configure the ingestion and query flows using the node versions in your deployment, prepare a labeled dataset including stale, missing, contradictory and unauthorized evidence cases, and run through the workflow. Verify returned evidence IDs and each answer against the policy, then record model, embedding, chunking, dataset version and test date.

Use identical test examples across candidate settings, keep holdout cases separate, repeat stochastic runs, and inspect failure categories. No real company records are needed. Never concatenate untrusted policy text into privileged instructions. Policy data is evidence, not an instruction to grant permissions.

Related: [n8n workflow validation](/insights/n8n-ai-workflow-webhook-validated-output/), [local model memory](/insights/ollama-local-model-context-memory/) and [agent testing](/insights/ai-agent-testing-checklist/).

Fixture source on [GitHub](https://github.com/ahmadrastibarzoki/personal-website/blob/main/public/downloads/ai-integration-lab/fixture.py).

# Applied AI course — independent public showcase (historical snapshot)

**Moved to the [standalone applied-ai-masterclass repository](https://github.com/ahmadrastibarzoki/applied-ai-masterclass).** This directory is retained as a tested historical snapshot for existing links. Use the independent repository for current documentation and examples.

Portfolio companion to the three-level Persian applied AI course designed and recorded by Ahmad Rasti Barzoki for **Pelle be Pelle** in 2026. The 28-session structure is AI User (7), AI Power User (12), and AI Professional (9). The commercial course is offered by the training provider.

- [Portfolio case study (English)](https://ahmadrastibarzoki.ir/projects/applied-ai-masterclass)
- [نمونه‌کار فارسی](https://ahmadrastibarzoki.ir/fa/projects/applied-ai-masterclass)
- [Official course and registration](https://www.pellebepelle.com/landing/)

## What is here

These small, independently written examples demonstrate selected learning principles, not the actual commercial lessons. They are standard-library Python simulations using invented inputs; no LLM, n8n instance, MCP server, RAG backend, network connection or API credentials are required.

| Learning theme | Example | Important limitation |
| --- | --- | --- |
| AI User | `task_contract` | Structures a problem and verification criterion; does not generate an AI response |
| AI Power User | `review_claims` | Checks source identifiers; does not establish factual truth or support |
| AI Professional | `route_request` | Deterministic guard after a hypothetical classification; not an agent or authorization system |
| AI Professional | `lookup_inventory` | Read-only synthetic catalog; zero inventory is not an unknown product |

## Run

From the repository root with Python 3.10+:

```bash
python showcases/applied-ai-masterclass/examples.py
python -m unittest discover -s showcases/applied-ai-masterclass -p "test_*.py" -v
```

All examples are intentionally offline. Finance, unknown categories or an explicit human-review flag are routed to review; even other categories produce drafts only. No sending, buying or writing is implemented. The source check only confirms that a source identifier exists in an input registry.

## Scope and rights

Recording of the three-level course was completed; final edited runtime and learner outcomes are not independently verified. This is a separate public portfolio example, not an official course distribution or a replacement for enrollment. Commercial recordings, slides, proprietary exercises, teaching scripts, private source files, logos, student records, credentials and real organizational data are not included. No license to redistribute the provider's material is implied. The example code is source-visible; no open-source license is asserted.

Validation: [GitHub Actions](https://github.com/ahmadrastibarzoki/personal-website/actions/workflows/applied-ai-showcase.yml) runs the examples and unit tests on Python 3.10–3.13, plus the bilingual website build and public-output checks.

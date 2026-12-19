# Enterprise Policy Q&A Agent
**AI Engineering Portfolio | Version-Aware RAG Pipeline**

A version-aware policy retrieval and question-answering system for enterprise documents. Routes questions to the correct policy domain (HR, Technical, Compliance), filters by effective date and access scope, and generates grounded answers with source citations.

---

## Architecture

```
Employee Question
      │
      ▼
  [Domain Router]         ← keyword classification
      │                      hr / technical / compliance / general
      │
      ▼
  [Policy Store]          ← version-aware document retrieval
      │                      filters by: effective_date, scope, domain
      │
      ▼
  [BM25 Retriever]       ← term-frequency ranking over eligible policies
      │                      stopword removal + normalization
      │
      ▼
  [Evidence Grader]       ← relevance scoring with confidence bands
      │
      ├── No relevant evidence → "No applicable policy found"
      │
      ▼
  [Answer Generator]      ← grounded response with policy citations
      │                      source ID + section + effective date
      ▼
   Answer + Policy References
```

---

## Tech Stack

| Component | Implementation | Purpose |
|---|---|---|
| Routing | Keyword classifier | Domain detection (HR, Tech, Compliance) |
| Retrieval | BM25 with version filtering | Date-aware policy lookup |
| Policy Store | Versioned JSON records | Effective dates, scopes, sections |
| Answer Generation | Extractive with citations | Source-bound policy answers |
| Evaluation | Fixture harness | Expected-outcome matching |

---

## Key Features

- **Version-aware retrieval** — Policies have effective dates; queries are answered against the version valid at the query date
- **Scope filtering** — Staff vs. manager vs. executive access levels control which policies are visible
- **Domain routing** — HR questions don't search compliance docs, reducing noise
- **Source citations** — Every answer includes the policy ID, section, and effective date

---

## Project Structure

```
enterprise-policy-qa-agent/
│
├── policy_qa.py                ← Main pipeline: router, store, retriever, generator
│
├── data/
│   ├── policies.json           ← Enterprise policies with versions and scopes
│   └── evaluation.json         ← Evaluation cases with expected answers
│
├── tests/                       ← Unit tests and release safety
├── tools/                       ← Release scanning and offline checks
├── validation/                  ← Results and logs
├── .github/workflows/           ← CI pipeline
├── requirements.txt
├── LICENSE                      ← MIT
└── README.md
```

---

## Setup & Usage

```bash
# Ask a policy question
python -B policy_qa.py ask "What is the travel expense limit?" --scope staff

# Run evaluation
python -B policy_qa.py evaluate

# Run all tests
python -B -m unittest discover -s tests -v
```

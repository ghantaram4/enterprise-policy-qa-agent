# Development checklist — Enterprise Policy Q&A Agent

Status: tested original offline MVP. The detailed checklist below remains the broader release plan; unchecked live-provider and production work is not claimed complete.

Reference: [The Gen Academy / 2A-Enterprise-QandA-Bot](https://github.com/The-Gen-Academy/2A-Enterprise-QandA-Bot), revision `4b2103dcc2ed2c8b09544d84ab396f1ce5e239b0`; local read-only source `D:\AI-Portfolio\reference-repos\2A`. No reuse license was found in the audited tracked files. Implement independently; preserve reference attribution and obtain permission before reusing source, documents or diagrams.

## 1. Original data and behavior contracts — offline

- [ ] Write original synthetic HR, technical and compliance policies, with at least two effective-dated versions and an intentional conflict.
- [ ] Define a policy record: `policy_id`, `version`, `effective_from`, `effective_to`, `namespace`, `access_scope`, `content_hash`, and original text. Define a stable chunk ID independent of ingestion order.
- [ ] Define query input with requested date and authorized scopes; authorization must constrain retrieval before evidence enters the model context.
- [ ] Define output as `answered`, `abstained`, or `failed`, with answer text, validated citation IDs, effective policy versions and an explicit reason. Do not classify verification failure as grounded.
- [ ] Define separate retrieval and grounding retry counters, wall-clock/request budgets and terminal outcomes.
- [ ] Define interfaces for document store, embeddings, model generation, grading and grounding verification; start with deterministic fakes that require no keys or downloads.

## 2. Deterministic retrieval and provenance — offline

- [ ] Implement parser/schema validation and hash-based, idempotent ingestion; rerunning ingestion must not multiply chunks.
- [ ] Implement version/date filtering and explicit conflict handling; a newer policy must not answer an earlier-date query.
- [ ] Implement namespace routing with an explicit general route and a bounded broad-search fallback.
- [ ] Carry document/chunk IDs through retrieval, generation and display; validate each returned citation against retrieved, authorized evidence.
- [ ] Add a CLI dry-run path that reads original fixtures and returns structured results using fake providers.

## 3. Safety and failure handling — offline

- [ ] Abstain when no authorized or current evidence exists. Make insufficient evidence a first-class result rather than a successful grounding verdict.
- [ ] Reject malformed grader/checker output; provider exceptions, missing verdicts and exhausted budgets must produce an explicit conservative outcome.
- [ ] Keep retrieved text separate from trusted instructions; test a document containing malicious instructions without granting tools or changing system rules.
- [ ] Redact credential-like content from logs and sanitize exceptions; record provider names, latency, retry counts and terminal reason without storing secrets.
- [ ] Test cancellation, empty corpus and partial provider failures without silent fallback to unrestricted retrieval.

## 4. Dependency and provider integration — later, opt-in

- [ ] Select and lock compatible Python/package versions in a separate virtual environment. Candidate packages: LangGraph, LangChain core, Pydantic, pytest; optional Streamlit UI.
- [ ] For local embeddings, add sentence-transformers/HuggingFace integration and an explicit model revision/cache contract. Model downloads remain a separate approved setup step.
- [ ] If choosing Pinecone, add its current compatible SDK/integration; configure `PINECONE_API_KEY`, index name, dimension and isolated project namespace. Validate an existing index before any upsert; never delete unrelated data.
- [ ] Select one generation provider: `GROQ_API_KEY` with a verified supported Groq model, or `OPENAI_API_KEY` with a verified supported OpenAI model. Provider credentials are unnecessary for offline milestones.
- [ ] Add bounded timeout/backoff and rate-limit handling. Source README model strings and unbounded minimum package versions are references, not a verified deployment contract.
- [ ] Enable live ingestion/evaluation only through explicit commands after dependencies, credentials, data disclosure and costs are reviewed.

## 5. Meaningful acceptance suite

- [ ] Maintain at least 15 original labeled questions spanning all namespaces, a true cross-policy query, out-of-scope requests, an expired policy, conflicting active versions, unauthorized content and a question with insufficient evidence.
- [ ] Assert expected answer facts, policy version and citation IDs; a nonempty answer alone must not count as a pass.
- [ ] Add regression cases for malformed grade, checker exception, exhausted retries, provider timeout, duplicated ingestion and stale document removal.
- [ ] Demonstrate zero returned unauthorized chunks, zero accepted unknown citations, and abstention on every designated insufficient-evidence case in the deterministic suite.
- [ ] Report routing, factual correctness, citation validity and abstention separately. Record dataset hash, model/provider revision, configuration, latency and failure counts for any later live evaluation.

## 6. Release gate

- [ ] Original implementation, fixtures, README and architecture explanation exist; no copied Academy assets or unlicensed source are included.
- [ ] Offline suite passes from a clean documented environment; live-provider results are clearly separated and reproducible when claimed.
- [ ] Package/model/data license review and reference attribution are complete; secrets and generated data are excluded from Git.
- [ ] README accurately states limitations and measured results. Remove `NOT_READY_FOR_PUBLICATION` only after these gates are reviewed; publishing is a separate future action.


## Verified offline delivery

- [x] Original `policy_qa.py` application and synthetic fixtures implemented.
- [x] 17 automated tests pass; 15/15 labeled synthetic cases match.
- [x] README, empty .env.example, .gitignore and offline evidence are present.
- [x] No source copying, package installation or paid/provider call.
- [ ] Live dependencies, real-provider quality and publication gates remain pending.


## Offline publication preparation

The broad integration checklist above remains a development plan. Publishing an honestly labeled offline MVP is a narrower release scope. See [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md) for concrete local checks, pending owner sign-off and hosted-CI verification. Real models/providers remain incomplete and are not prerequisites for calling this specific release an offline simulation.

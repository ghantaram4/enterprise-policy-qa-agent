# Enterprise Policy QA Agent

**Original offline MVP. Not yet published. Real model/provider integrations remain incomplete.**

A version-aware enterprise policy assistant that returns validated source excerpts or an explicit abstention. It supports HR, technical and compliance policies, historical dates, caller-supplied scopes and multi-policy questions.

## Run locally

Requires Python 3.11+ (verified 3.11.9); the offline application and tests use only the Python standard library. No installation, model download, API key or account is needed. From this project directory:

```powershell
python -B policy_qa.py ask "How many annual leave days?" --as-of 2026-12-01 --scope staff
python -B policy_qa.py evaluate
python -B -m unittest discover -s tests -v
```

The CLI locates bundled data relative to its own file. Input is bounded local JSON; invalid input returns a sanitized failure and a nonzero exit code. Evaluation returns nonzero if an expected fixture result fails. Nothing sends messages, submits tickets, modifies remote data or installs packages.

## Architecture and features

1. Validate and deduplicate dated policy records; hash all content/metadata into stable chunk IDs.
2. Select authorized, effective-dated evidence before routing/retrieval.
3. Route by explicit domain terms, rank lexically, and permit one bounded broad-search attempt.
4. Reject overlapping active versions and malformed relevance judgments.
5. Generate deterministic exact excerpts (or scripted fake responses), validate every citation and quote, and allow at most two generation attempts.
6. Return answered/abstained/failed plus sanitized decision traces and separate counters.

Data flow: validated input -> bounded deterministic workflow -> evidence/decision checks -> structured JSON. Source text is data and has no execution or tool authority. Synthetic examples are fictional and reproducible; no Academy documents or datasets are bundled. `data/` contains original fixtures and independently specified expected outcomes. No live model is used to produce the saved measurements.

## Demonstrated results

- Implementation-baseline automated tests: **17 run, 0 failures, 0 errors, 0 skips**.
- Evaluation: **15/15 original synthetic cases matched expected outcomes**.
- Guarded run: source files unchanged; zero network, child-process, outside-write or secret-file events.
- Interpreter: `3.11.9`. Exact corpus/dataset hashes, outcomes and backend labels are in [validation/results.json](validation/results.json); individual test names are in [validation/tests.log](validation/tests.log).

These are mechanical and fixture-level results for the named offline backend, not measured live AI accuracy, a security guarantee or a production reliability estimate. Test-case facts/versions/citations or decision outcomes are asserted; a nonempty answer alone is not a passing evaluation.

## Dependencies, safety and limitations

Retrieval is deterministic lexical matching, not neural semantic search. Generation is extractive, not an LLM. The fake-provider controls simulate completed errors/timeouts without real blocking I/O; no live timeout or grounding-model quality is claimed. Caller scopes illustrate pre-retrieval authorization and do not authenticate a user. The instruction-like evidence check is a conservative heuristic, not a general injection detector. No Pinecone, Groq/OpenAI, UI or LangGraph dependency is required or implemented in this MVP. Those live adapters, supported models, index isolation and provider evaluation need separately approved dependencies/credentials. The tiny fictional corpus cannot establish enterprise answer accuracy.

`.env.example` lists empty future configuration names. The offline app does not load `.env` or read credentials. `.gitignore` excludes private configuration, caches and generated local databases. The `NOT_READY_FOR_PUBLICATION` file is retained as an owner publication hold. An honestly labeled offline MVP can be published after [RELEASE_CHECKLIST.md](RELEASE_CHECKLIST.md) review; this does not complete the broader real-model integration plan. There is no supported live mode that silently falls back to fixtures.

## Attribution

See [PROJECT_BRIEF.md](PROJECT_BRIEF.md) and [REFERENCE_PROVENANCE.md](REFERENCE_PROVENANCE.md) for The Gen Academy reference and exact inspected revision. The reference was studied read-only for architectural context. Application code, tests and synthetic data here were independently developed; no Academy source, datasets, diagrams or saved outputs were copied. Public reference access is not a reuse license.

## Release verification and demonstration

Run the same application checks configured in GitHub Actions:

```powershell
python -I -S -B tools/release_scan.py
python -I -S -B tools/offline_check.py
```

The first command scans current publishable files and every reachable Git blob for credential patterns, private/generated paths and unsafe file modes. Findings expose paths/rule names, never secret values. It is a bounded custom scan, not gitleaks or a guarantee of secret absence.

The second command runs the implementation tests plus release-safety tests, the labeled fixture evaluation, and the README demo under Python process guards. It denies network/child execution and limits test writes to disposable storage. Its generated `artifacts/` output is ignored. Fresh local evidence is in [validation/release_results.json](validation/release_results.json); the actual synthetic demo output is in [examples/demo-output.json](examples/demo-output.json). Historical implementation evidence remains unchanged in `validation/results.json`.

GitHub Actions is configured for Python 3.11 on Ubuntu and Windows, with read-only repository permissions, no application secrets, full history scanning and immutable action SHAs. Actions checkout/Python provisioning uses GitHub infrastructure; the guarded application tests themselves need no provider/network access. Hosted jobs have **not run** and no passing CI badge is claimed. Windows/Python 3.11 is the locally verified environment; Linux compatibility awaits the first hosted run.

## License, data and authorship

[LICENSE](LICENSE) prepares an MIT license for the independently developed code, tests, synthetic fixtures and documentation. Review this choice before first publication. It grants no rights over external Academy repositories or future third-party models/data. [AUTHORS.md](AUTHORS.md) records AI-assisted development and shared original portfolio code; [DATA_PROVENANCE.md](DATA_PROVENANCE.md) identifies the synthetic inputs and their hashes. No third-party package/model code or real customer dataset is bundled. Future dependencies/models need their own license review.

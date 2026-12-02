# AI-FORGE — RAG, ML Intelligence, Security, GitHub & Testing Architecture

**Status:** Phase 1 Baseline

---

## 1. Permission-Aware Project RAG (`pgvector`)

- **Pipeline:** Upload -> Safe file validation -> Text extraction -> Deterministic chunking (with section/artifact metadata) -> Embedding generation -> Stored in `document_chunks` with `organization_id`, `project_id`, `artifact_id`, `required_permission`.
- **Mandatory SQL Pre-Filter:** Every vector similarity query executes inside a `WHERE organization_id = :org AND project_id = :proj AND status = 'APPROVED'` (plus user role/ACL check) predicate **before** top-k ranking. Vector search can never leak cross-tenant or unauthorized draft data.
- **Prompt-Injection Defense:** Retrieved chunks are wrapped in explicit untrusted-data delimiters (`<retrieved_context source="artifact:ID:vN">`) with system instructions prohibiting execution of commands found inside documents.

---

## 2. Traditional ML Engineering Intelligence (Separate from LLMs)

Three independent Scikit-learn/Pandas/NumPy pipelines:
1. **Effort Estimation (Regression):** Linear/Ridge, Random Forest, SVR, XGBoost -> evaluated with MAE, RMSE, MAPE, R².
2. **Risk Assessment (Classification):** Logistic Regression, Random Forest, SVM, XGBoost -> evaluated with Accuracy, Precision, Recall, F1, ROC-AUC.
3. **Defect Prediction (Classification):** Logistic Regression, Random Forest, SVM, XGBoost -> evaluated with Accuracy, Precision, Recall, F1, ROC-AUC.

*Rule:* When labeled historical project data is insufficient, the API and UI explicitly return `status: "INSUFFICIENT_DATA"` / `"NOT_TRAINED"` rather than synthetic metrics.

---

## 3. Custom SDLC LLM (Phase 5 Plan)

- Fine-tune an open-weights base model (license verified) using **PEFT + LoRA/QLoRA** on deduplicated, PII-scrubbed SDLC datasets (Requirement->Story, Story->Test Case, Requirement Quality Analysis).
- Evaluated identically against GPT and Ollama baselines using reproducible test splits (correctness, schema validity, hallucination rate, latency, resource usage).

---

## 4. Security Architecture

- **Auth:** Argon2id password hashing, short-lived JWT access tokens, rotating refresh tokens stored hashed in PostgreSQL.
- **API Hardening:** Parameterized SQLAlchemy queries, Pydantic input validation, rate limiting, strict CORS, upload MIME/size limits, non-leaky error responses.
- **Secrets:** Environment variables locally / Secret Manager in cloud; encrypted external tokens at rest; never logged or sent to frontend.
- **AI & Execution Safety:** No unrestricted shell or raw SQL tool access for agents; sandboxed execution for any code verification.

---

## 5. GitHub Integration & Testing Strategy

- **GitHub:** Least-privilege GitHub App/OAuth, HMAC-SHA256 webhook signature verification, deduplication via `github_webhook_events(delivery_id)`, branch/commit/PR traceability to tasks.
- **Testing:**
  - **Backend:** `pytest` + `pytest-asyncio` (unit tests for RBAC, OCC conflicts, state machines; integration tests against real PostgreSQL + Redis containers).
  - **Frontend:** Vitest/Testing Library + Playwright E2E tests (including full Bookstore 7-day-to-14-day Change Impact flow).
  - **Quality & Security Gates:** `ruff`, `mypy`/`pyright`, `eslint`, `tsc`, `semgrep`, dependency & secret scanning in GitHub Actions.

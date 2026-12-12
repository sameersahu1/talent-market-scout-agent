# Technical Write-Up: Talent Market Scout Agent

## 1. Architecture

The **Talent Market Scout Agent** is modeled as an explicit, deterministic state machine using LangGraph’s `StateGraph` rather than an open-ended autonomous loop. This separation gives predictable control over external API calls, human pauses, and retry limits.

* **Typed State (`ScoutState`):** A centralized `TypedDict` acts as shared memory across the workflow. It tracks normalized user inputs (`role`, `location`, `seniority`, `currency`), clarification state (`clarification_questions`, `clarification_answers`, `clarification_complete`), search execution (`search_titles`, `postings`, `search_attempts`, `target_postings`), deterministic metrics (`analysis_results`), and final artifacts (`brief_json`, `brief_markdown`, `run_notes`, `errors`).
* **Modular Nodes:** Each node performs a single, auditable responsibility:
  * `validate` $\rightarrow$ `clarify`: Checks whether the role and location are specific enough to query and pauses if ambiguous.
  * `plan` $\rightarrow$ `fetch` $\rightarrow$ `check` $\rightarrow$ `broaden`: Generates title variants via the LLM, invokes the LangChain `@tool` wrapper (`search_jobs`) against the Adzuna API, deduplicates listings, and verifies whether posting volume meets the target threshold.
  * `analyse` $\rightarrow$ `brief`: Separates quantitative computation from narrative synthesis. Python (`services/analysis.py`) computes exact counts, salary medians, and interquartile ranges, while the LLM (`openai/gpt-oss-120b` on Groq) maps those verified numbers into a strict Pydantic schema (`MarketBrief`) rendered as both JSON and Markdown.
* **Conditional Routing:** Two conditional edges govern control flow:
  1. `route_request`: Routes ambiguous inputs (e.g., *"Engineer, Texas"*) to `clarify`, while sending specific inputs (e.g., *"Data Analyst, Bangalore"*) directly to `plan`.
  2. `route_postings`: Routes low-volume searches to `broaden` for up to two expansion retries (`search_attempts < 3`), then forces progression to `analyse` so niche searches terminate gracefully with explicit low-confidence caveats.

---

## 2. Human-in-the-Loop (HITL)

Ambiguous hiring requests produce noisy market benchmarks if left unclarified. Rather than restarting execution from scratch after gathering user input, the graph uses LangGraph’s native checkpointing and interrupt primitives:

1. **Checkpointing (`MemorySaver`):** The compiled graph attaches a `MemorySaver` checkpointer, and every run in `main.py` and `app.py` is scoped to a unique `thread_id` (via `uuid4()` in Streamlit).
2. **Pausing (`interrupt()`):** When `validate` flags missing or overly broad parameters, `route_request` directs execution to `clarify`. Inside `clarification_node`, calling `interrupt({"questions": ...})` serializes the exact graph state to the checkpointer and halts execution, returning control to the CLI or Streamlit UI.
3. **Resuming (`Command(resume=...)`):** Once the user answers the targeted questions, the client re-invokes `graph.invoke(Command(resume=answers), config={"configurable": {"thread_id": thread_id}})`. LangGraph restores the checkpointed state, injects the user’s answers directly as the return value of `interrupt()`, updates `role` and `location`, and transitions cleanly to `plan`.

---

## 3. Failure Modes & Mitigations

* **API Rate Limits & Timeouts:** Free-tier Adzuna and Groq endpoints enforce strict request quotas and can time out. `fetch_jobs` enforces a 20-second request timeout, and `fetch_postings_node` catches per-query exceptions into `state["errors"]` so partial results from earlier title variants still produce a usable brief.
* **Missing & Inconsistent Salary Data:** Many job postings omit compensation or mix hourly and annual figures. The analysis engine excludes `None` or zero salaries from percentile calculations, reports the exact `salary_disclosure_percentage`, and documents in `run_notes` that median and middle-50% figures reflect midpoints of disclosed ranges rather than verified payroll data.
* **Duplicate Postings:** Multi-title searches frequently return overlapping listings. Postings are deduplicated in `fetch_postings_node` using a composite fallback key (`id`, `url`, or `(title, company, location)`).
* **Ambiguous Requests & Vague Clarifications:** Broad inputs like *"Engineer"* or *"Texas"* trigger `clarify`. In Streamlit, question-to-field inference maps answers back to `role` or `location` while preserving full Q&A transcripts in `run_notes` for auditability.
* **LLM Hallucinations:** To prevent fabricated salaries or employer counts, arithmetic is performed deterministically in Python/Pandas, and the final LLM call is constrained via `.with_structured_output(MarketBrief)` to cite only the verified JSON metrics passed in context.
* **Incomplete Job Descriptions:** Adzuna search snippets often truncate full job descriptions, which can undercount niche technical skills and bias keyword extraction toward common terms; this limitation is surfaced via confidence tags (`High`, `Medium`, `Low`) tied to sample size.

---

## 4. What’s Next

With additional development time, four targeted upgrades would move this prototype toward production readiness:

1. **Parallel Batch Analysis (`Send` API):** For high-volume roles returning $>200$ postings, use LangGraph’s `Send` API to fan out chunks across parallel worker nodes for concurrent LLM-assisted skill extraction, followed by a deterministic reducer node that merges counts and salary distributions.
2. **Hybrid Skill Normalization:** Replace static regex/alias matching (`SKILL_ALIASES`) with a two-stage pipeline: batch LLM extraction of raw skill mentions mapped against an embedding or canonical taxonomy (e.g., merging *"Postgres"*, *"PostgreSQL"*, and *"PG"* automatically across any domain).
3. **Second Human Approval Gate:** Add an optional `interrupt()` after `plan_search_node` allowing a Customer Success Manager to review, edit, or approve generated title variants and target locations before spending API calls.
4. **Persistent Long-Term Memory (`LangGraph Store`):** Replace in-memory checkpointing with a persistent database backend and a `LangGraph Store` namespace per recruiter to remember default currency, preferred regions, and seniority conventions across sessions.

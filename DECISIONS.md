# Decisions

A short, honest record of how I approached the assessment.

## Assumptions

The brief is deliberately under-specified. These are the assumptions I made:

- The user is a Lumen Audio customer asking support and policy questions.
- "Grounded" means every answer must be supported by retrieved knowledge base content, with the relevant source article returned.
- If the knowledge base does not clearly answer the question, the system should refuse rather than infer. For support policies, precision is more important than completeness because an incorrect answer could create customer or compliance issues.
- The provided knowledge base contains only six short Markdown articles, so an in-memory index is sufficient for this assessment and simpler than introducing external infrastructure.

---

## What I Built and Prioritized

I focused on delivering a complete, working retrieval pipeline before adding extra features.

The implementation includes:

- A `POST /ask` endpoint that validates requests in the form:

  ```json
  { "question": "..." }
  ```

  and returns:

  ```json
  {
    "answer": "...",
    "sources": [...]
  }
  ```

- Startup ingestion of every Markdown file in the `data/` directory.
- One article per chunk. Since each article is short and focused on a single topic, this preserves context and keeps citations straightforward.
- An in-memory lexical cosine similarity retriever as the default retrieval mechanism.
- Optional embedding-based retrieval when `LLM_API_KEY` is configured. Embeddings are generated during startup and cosine similarity is used at query time.
- A retrieval confidence threshold. If no document scores highly enough, the endpoint returns:

  > I don't have enough information in the knowledge base to answer that.

  with an empty `sources` array.

- A generation guardrail. Hosted LLM prompts explicitly instruct the model to answer only from the retrieved context and return `INSUFFICIENT_CONTEXT` when appropriate. That marker is converted into the required refusal response.
- A local extractive fallback so the project remains runnable without hosted model credentials. In fallback mode, the matched policy article is returned directly instead of attempting answer synthesis.

---

## What I Cut, and Why

Given the approximately two-hour timebox, I intentionally left out several production features.

- A persistent vector database. With only six documents, an in-memory index is easier to understand and adds no meaningful trade-offs.
- Frameworks such as LangChain or LlamaIndex. The retrieval pipeline is small enough that explicit implementation is simpler and easier to explain.
- Hybrid retrieval, reranking, streaming responses, authentication, rate limiting, and advanced observability. These are valuable production features but were outside the scope of delivering a complete grounded QA flow.
- Fine-grained chunking. If the documentation grows, I would split documents by Markdown sections. For the current knowledge base, article-level chunks provide simpler and more reliable source attribution.
- Polished local answer generation. Without an LLM, I preferred returning the relevant policy text instead of implementing a brittle sentence extraction heuristic that might omit important conditions.

---

## How I'd Know It Works

Beyond verifying that the application runs, I would evaluate it using both functional tests and retrieval quality.

- Verify the required scenarios:
  - A covered question about the 30-day return policy should return an answer citing `refunds.md`.
  - An unsupported question, such as student discounts, should return the refusal response with no sources.
- Build a small evaluation dataset containing:
  - Covered questions
  - Uncovered questions
  - Paraphrased questions
  - Ambiguous questions
  - Multi-document questions
  - Adversarial prompts
- Measure retrieval quality independently from generation quality:
  - Was the correct source retrieved?
  - Were irrelevant sources cited?
  - Were unsupported questions correctly refused?
- Review groundedness by confirming that every factual statement in each answer is directly supported by the cited source.

---

## With More Time / Taking It to Production

For a production system serving multiple customers and larger knowledge bases, I would focus on the following improvements:

- Replace the in-memory index with a managed vector database or Azure AI Search once knowledge base size, update frequency, or multi-tenancy justify it.
- Add authentication, tenant isolation, structured request logging, rate limiting, and PII-aware logging.
- Build an automated evaluation pipeline that runs on every prompt or knowledge base update, including hallucination detection and refusal-rate tracking.
- Add operational monitoring for:
  - Latency
  - LLM failures
  - Retrieval confidence
  - Refusal rate
  - Source coverage
  - Cost
- Implement asynchronous document ingestion, versioned knowledge base snapshots, and rollback support.
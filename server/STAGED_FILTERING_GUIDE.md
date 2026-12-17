# Retrieval and metadata filtering

The current query flow in `rag.py` uses LlamaIndex to retrieve vector matches from Pinecone, applies metadata filters to the retrieved candidates, reranks candidates with lightweight metadata/text heuristics, and passes the selected context to Groq.

## What is implemented

- Repository chunks store metadata such as file type, language, directory depth, and code-feature flags.
- `QueryProcessor` extracts filter hints from the user's query and selects candidate filters.
- `StagedHybridRetriever` retrieves semantic matches and applies metadata constraints to those matches.
- `HybridRetriever.rerank_by_relevance` adjusts candidate ordering using file type, path, and exact-query text matches.

## Current limitations

- The current `StagedHybridRetriever` does **not** send metadata filters to Pinecone before vector search. It applies the requested "pre-filters" to the retrieved candidates after the vector search, so the current implementation does not reduce Pinecone's search space.
- The standalone `keyword_search` and reciprocal-rank-fusion helpers are not called by the active `RAGQueryEngine` flow. The active path should not be described as BM25/RRF hybrid retrieval.
- Selectivity and recall values are heuristics, not measurements. `benchmark_filters.py` calls the live query engine (including the LLM) and its `filters_used` field is not populated from actual filter telemetry. Its output is not a controlled retrieval-quality benchmark.
- If a metadata constraint removes every candidate, the retriever can retry without that constraint. This fallback does not run when later post-filters remove every candidate.

Do not use the former latency, recall, or search-space figures as measured performance claims. To validate a future Pinecone pre-filter implementation, add deterministic fixtures, compare filtered and unfiltered relevant-result recall, and measure retrieval separately from embedding and LLM latency.

## Configuration model

`StagedFilterConfig` is currently created internally from the query text. The public `/chat` endpoint does not accept a custom filter configuration. Metadata fields are generated during ingestion in `ingestion.py`; re-index repositories after changing that metadata schema.

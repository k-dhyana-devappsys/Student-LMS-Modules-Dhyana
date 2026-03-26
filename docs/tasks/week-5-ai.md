# Week 5 — AI & Intelligence

> **Goal**: AI agents are functional — tutor answers questions, content gets auto-generated, code/essays get AI-graded.
> **Demo**: Learner chats with AI tutor → instructor generates quiz → AI grades code submission → learning path recommended.

---

## Day 1: LLM Infrastructure

### T5.01 — LLM client abstraction
- **Module**: `src/modules/ai/llm/`
- **Priority**: P0
- [ ] Implement unified `LLMClient` in `client.py`:
  - `async generate(prompt, model, temperature, max_tokens, stream)` → text
  - `async generate_structured(prompt, model, response_schema)` → parsed JSON
  - `async stream(prompt, model)` → AsyncIterator of chunks
  - Automatic retry with exponential backoff
  - Token counting per request
- [ ] Implement provider adapters in `providers/`:
  - `openai.py` — OpenAI async adapter (GPT-4o, GPT-4o-mini)
  - `anthropic.py` — Claude adapter (extended thinking support)
  - `azure.py` — Azure OpenAI adapter
  - `ollama.py` — Local model fallback (llama, mistral)
- [ ] Each adapter: async, streaming, token tracking, error handling
- **Test**: Unit — mock httpx, verify request format per provider; Integration — call Ollama if available

### T5.02 — LLM router
- **Module**: `src/modules/ai/llm/router.py`
- **Priority**: P0
- [ ] `LLMRouter.route(task_type, requirements)` → select best provider:
  - Capability check: does task need vision / code exec / long context?
  - Cost threshold: use cheap model if confidence is high
  - Latency SLA: streaming routes to fastest available
  - Fallback chain: OpenAI → Anthropic → Azure → Ollama
- [ ] Task type routing rules (configurable):
  - `chat` → fast model (GPT-4o-mini or Claude Haiku)
  - `grading` → capable model (GPT-4o or Claude Sonnet)
  - `content_generation` → best model (GPT-4o or Claude Opus)
  - `code_review` → code-specialized model
- **Test**: Unit — verify routing logic for each task type, fallback on provider failure

### T5.03 — Cost tracking
- **Module**: `src/modules/ai/llm/cost_tracker.py`
- **Priority**: P1
- [ ] Track token usage per request: model, input_tokens, output_tokens, cost_usd
- [ ] Aggregate per user, per agent, per org
- [ ] Quota enforcement: reject if user/org exceeds monthly quota
- [ ] `GET /api/v1/ai/usage?period=monthly` — usage stats
- **Test**: Unit — cost calculation per model, quota enforcement

### T5.04 — Prompt caching
- **Module**: `src/modules/ai/llm/cache.py`
- **Priority**: P2
- [ ] Semantic prompt caching via Redis:
  - Hash prompt + model + temperature → cache key
  - Store response with TTL
  - Skip cache for streaming or low-temperature creative tasks
- [ ] Metrics: cache hit rate, cost savings
- **Test**: Unit — cache hit, cache miss, TTL expiry

---

## Day 1-2: RAG Pipeline

### T5.05 — Document chunker
- **Module**: `src/modules/ai/rag/chunker.py`
- **Priority**: P0
- [ ] `SemanticChunker.chunk(text, max_chunk_size, overlap)`:
  - Recursive text splitting (by headers → paragraphs → sentences)
  - Respect markdown structure (don't split mid-code-block)
  - Sliding window with overlap for context continuity
  - Return list of chunks with metadata (source_id, position, heading)
- **Test**: Unit — chunk a markdown document, verify boundaries, overlap

### T5.06 — Embedding service
- **Module**: `src/modules/ai/rag/embedder.py`
- **Priority**: P0
- [ ] `Embedder.embed(texts)` → list of float vectors
- [ ] Provider adapters:
  - OpenAI text-embedding-3-small (default)
  - Sentence-transformers local fallback
- [ ] Batch embedding (process chunks in batches of 100)
- **Test**: Unit — mock API, verify vector dimensions; Integration — embed a real sentence

### T5.07 — Qdrant indexer
- **Module**: `src/modules/ai/rag/indexer.py`
- **Priority**: P0
- [ ] `Indexer.create_collection(name, vector_size)` — idempotent
- [ ] `Indexer.index_course(course_id)`:
  - Fetch all lesson content for the course
  - Chunk each lesson
  - Embed all chunks
  - Upsert to Qdrant with metadata (course_id, lesson_id, module_id, chunk_index)
- [ ] `Indexer.delete_course(course_id)` — remove all course vectors
- [ ] `Indexer.reindex_all()` — full rebuild
- [ ] Wire to CoursePublished event → auto-index on publish
- **Test**: Integration — index a course → verify vectors in Qdrant

### T5.08 — Hybrid retriever
- **Module**: `src/modules/ai/rag/retriever.py`
- **Priority**: P0
- [ ] `Retriever.search(query, filters, top_k)`:
  - Dense search: embed query → Qdrant cosine similarity
  - Filter by course_id, module_id if specified
  - Return top-k results with scores and metadata
- [ ] Metadata filtering (only return content from enrolled courses)
- **Test**: Integration — index content → search → verify relevant results returned

### T5.09 — Query transformer
- **Module**: `src/modules/ai/rag/query_transformer.py`
- **Priority**: P2
- [ ] `transform_query(query, method)`:
  - HyDE: generate hypothetical answer, embed that instead
  - Multi-query: expand one question into 3 variations
  - Query expansion: add related terms
- **Test**: Unit — mock LLM, verify transformed queries

### T5.10 — RAG pipeline orchestrator
- **Module**: `src/modules/ai/rag/pipeline.py`
- **Priority**: P0
- [ ] `RAGPipeline.query(question, context)`:
  - Transform query (optional)
  - Retrieve relevant chunks
  - Inject context into prompt template
  - Generate response via LLM
  - Return answer + source references
- **Test**: Integration — full pipeline: index → query → verify grounded answer

---

## Day 2-3: Tutor Agent

### T5.11 — Tutor agent LangGraph
- **Module**: `src/modules/ai/agents/tutor/`
- **Priority**: P0
- [ ] Define state: `TutorState(messages, retrieved_chunks, hints_given, lesson_context, learner_level)`
- [ ] Build LangGraph flow:
  - `understand_question` — classify intent (concept question, debugging help, clarification)
  - `retrieve_context` — RAG search scoped to learner's course/lesson
  - `craft_response` — Socratic approach: give hints, not direct answers
  - `validate` — check response is grounded in retrieved content
- [ ] Prompt templates (Jinja2):
  - System prompt: "You are a Socratic tutor. Guide with hints, not answers."
  - Include learner's current level and course context
  - Include retrieved chunks as reference
- [ ] Streaming support (yield tokens as they generate)
- [ ] Conversation memory (store in Redis, keyed by conversation_id)
- **Test**: Unit — mock LLM, verify graph flow; verify Socratic behavior (no direct answers)

### T5.12 — Tutor chat API
- **Module**: `src/modules/ai/api.py`
- **Priority**: P0
- [ ] `POST /api/v1/ai/chat` — SSE streaming endpoint:
  - Accept: message, lesson_id, course_id, conversation_id
  - Stream response chunks as SSE events
  - Return source references at end
  - Store conversation in Redis
- [ ] `GET /api/v1/ai/conversations` — list past conversations
- [ ] `GET /api/v1/ai/conversations/{id}` — get full conversation
- [ ] `DELETE /api/v1/ai/conversations/{id}` — delete
- **Test**: e2e — send question → receive streaming response → verify sources → continue conversation

---

## Day 3-4: Content Generator + Evaluator Agents

### T5.13 — Content generator agent
- **Module**: `src/modules/ai/agents/content_generator/`
- **Priority**: P0
- [ ] LangGraph flow:
  - `create_outline` — generate lesson/quiz outline from topic + context
  - `draft_content` — write full content following outline
  - `quality_check` — LLM-as-judge: accuracy, reading level, completeness
  - `revise` — fix issues found in quality check (loop max 2 times)
  - `finalize` — format output
- [ ] Content types supported:
  - Lesson text (markdown)
  - Quiz questions (MCQ, true/false, short answer with correct answers)
  - Summary (of existing lesson content)
  - Flashcards (term + definition pairs)
- [ ] API endpoints:
  - `POST /api/v1/ai/generate/lesson` → async (returns task_id)
  - `POST /api/v1/ai/generate/questions` → sync (returns questions)
  - `GET /api/v1/ai/generate/{task_id}` → poll result
- **Test**: Integration — generate 5 quiz questions for a topic, verify format + answers present

### T5.14 — Evaluator agent (AI grading)
- **Module**: `src/modules/ai/agents/evaluator/`
- **Priority**: P0
- [ ] LangGraph flow:
  - `parse_submission` — extract code/essay content
  - `rubric_align` — map rubric criteria to scoring prompts
  - `score` — LLM scores each criterion with justification
  - `generate_feedback` — personalized, actionable feedback
- [ ] Code evaluation:
  - Run test cases in sandbox (reuse lab sandbox_manager for isolated execution)
  - Static analysis: check compilation, basic quality
  - LLM review: code style, approach, edge cases
  - Combine: test results (60%) + LLM review (40%) = final score
- [ ] Essay evaluation:
  - Rubric-based scoring (each criterion scored 1-5)
  - Feedback per criterion
  - Overall feedback with strengths and improvement areas
- [ ] Plug into assessment grading pipeline:
  - When submission has code/essay questions → call evaluator agent
  - Store AI grades in Grade records
  - Update submission score and mark as graded
- **Test**: Unit — mock LLM, verify rubric scoring logic; Integration — grade a code submission end-to-end

---

## Day 4-5: Learning Path Agent + Integration

### T5.15 — Learning path recommendation agent
- **Module**: `src/modules/ai/agents/learning_path/`
- **Priority**: P1
- [ ] LangGraph flow:
  - `analyze_profile` — gather learner's completed courses, scores, skills
  - `detect_gaps` — compare current skills vs target skills
  - `generate_path` — recommend course sequence with reasoning
  - `validate` — check courses exist, prerequisites met
- [ ] API endpoints:
  - `GET /api/v1/ai/recommend/path` — get recommendation for self
  - `POST /api/v1/ai/recommend/path` — with target skills + time budget
- **Test**: Integration — learner with partial skills → verify recommended path fills gaps

### T5.16 — RAG auto-indexing on events
- **Module**: `src/shared/events/handlers.py`, `src/modules/ai/tasks.py`
- **Priority**: P1
- [ ] On CoursePublished event → queue `reindex_course(course_id)` Celery task
- [ ] On LessonUpdated event → queue `reindex_lesson(lesson_id)` task
- [ ] Celery task calls RAG indexer
- **Test**: Publish course → verify vectors appear in Qdrant

### T5.17 — AI module seed and integration testing
- **Module**: `scripts/seed_db.py`, `tests/ai/`
- **Priority**: P1
- [ ] Index seeded courses into Qdrant during seed
- [ ] Create sample conversations in Redis
- [ ] Write integration tests:
  - Tutor: ask question about seeded course → verify RAG-grounded answer
  - Generator: generate quiz for seeded course topic → verify questions valid
  - Evaluator: grade a code submission → verify score + feedback
  - Path: recommend path for learner with gaps → verify course sequence

---

## Week 5 Definition of Done

- [ ] LLM client works with at least 2 providers (OpenAI + Ollama for local dev)
- [ ] LLM router selects appropriate model per task type
- [ ] Token costs tracked per user and per agent
- [ ] RAG pipeline: course content indexed in Qdrant, queries return relevant chunks
- [ ] Auto-indexing: publishing a course triggers RAG indexing
- [ ] Tutor agent: learner asks question → gets Socratic response with sources (SSE streaming)
- [ ] Content generator: instructor generates quiz questions from topic
- [ ] Evaluator agent: code/essay submissions get AI-graded with rubric feedback
- [ ] Learning path: learner gets personalized course recommendations
- [ ] AI grading plugged into assessment submission pipeline
- [ ] Conversation history stored and retrievable
- [ ] All AI endpoints tested
- [ ] CI green

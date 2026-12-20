# OpsPilot development plan

Build one Python project from the existing `create_agent` support assistant into a deployable agent with live progress and replies. Each stage starts with a defect or operational limitation in OpsPilot, adds a small working change, and ends with evidence that the change solves the problem. Allow roughly one to two hours per stage.

## Sequence

| Stage | Problem in OpsPilot | Change and proof |
|---|---|---|
| 0 · Foundations | Support answers need fixture data and follow-ups need conversation history. | Register order and ticket tools with `create_agent`. Show matching tool call and result IDs, missing-ticket handling, and separate thread histories with `InMemorySaver`. Verified in the learner's trace. |
| 1 · Middleware anatomy | A message transcript can't show which hook ran or how long each lookup took. | Add tracing and timing. Use all six hooks, class and decorator forms, and two middleware entries to prove nesting and before/after order. Cover `dynamic_prompt` as a decorator convenience and revisit prompt changes in Stage 6. |
| 2 · Limits and reliability | A model can loop or hit a transient outage. | Exercise model and tool call limits, model and tool retries, and model fallback. Force repeated calls and a provider failure. Show the limit stops the run and fallback recovers as configured. |
| 3 · Context management | Long support chats and large tool menus degrade the next model call. | Add summarization, context editing, and LLM tool selection. Compare retained context and tool visibility under a long history and a crowded menu. |
| 4 · Privacy and approvals | A support turn can expose sensitive fields or request a refund without approval. | Use synthetic PII to test redact, mask, block, and hash modes. Add an approval interrupt for refund actions and resume through approve, edit, and reject paths with a checkpointer. |
| 5 · Planning and scoped tools | Multi-step investigations lose track of work and need local fixtures. | Exercise todo planning, file search, shell tooling in an isolated scratch workspace, and an LLM tool emulator. Review the current prebuilt catalog and account for each entry with a use case and exercise or a provider-specific explanation. |
| 6 · Stateless custom middleware | Prompt, model, and tool availability need to vary by request. | Build role-aware prompting, request overrides, permission-based tool filtering, model routing, and a cache with scoped keys. Show what reaches the model for two request roles. |
| 7 · Stateful middleware and control flow | OpsPilot needs run state and consistent handling of tool failures. | Add state and runtime context, jumps, short-circuiting, tool injection, tool retries, friendly error messages, and audit logging. Verify the route and state on success and failure. |
| 8 · Memory | Process restarts lose threads, and new threads forget user preferences. | Compare in-memory, SQLite, and Postgres checkpointing. Use a Store for cross-thread facts, add memory-loading and saving hooks, and compare with summarization. Verify restart recovery and user-scoped recall. |
| 9 · Backends | Investigations need scratch files and a separate durable area. | Build a small backend exercise using State, Filesystem, Store, and Composite backends. Route scratch and durable paths separately and demonstrate filesystem scope. The main OpsPilot agent stays on `create_agent` for this stage. |
| 10 · Deep Agents and delegation | Research competes with the main support conversation for context. | Compare the harness with the middleware OpsPilot already uses, including planning, filesystem, subagents, summarization, prompt caching, and approval. Give a research subagent isolated context and verify what its report returns to OpsPilot. |
| 11 · Observability and evaluation | Regressions in tool routing, policy, and ordering are hard to diagnose. | Add offline fake-model pytest coverage, a small golden set, LangSmith traces, and token/cost measurements. Reproduce and detect a known regression. |
| 12 · Production and capstone | Operators need live progress, reliable recovery, and an observable deployment. | Add async middleware, streaming, per-environment configuration, prompt caching and performance checks, and an authenticated deployment. Verify progress delivery, disconnect/recovery behavior, permissions, and failure handling. The learner designs the capstone and receives a review. |

## How each stage works

1. Start with an OpsPilot scenario and an architecture image that shows the relevant components or execution path.
2. Explain the concept in ten lines or fewer, then show a minimal runnable demo with visible output.
3. Give an exercise with acceptance checks and wait for the learner's attempt.
4. Trigger a deliberate failure. Review the learner's code for correctness, hook choice, ordering, and Python idioms, then show the reference diff.
5. Give three checkpoint questions, including one tricky case. Wait for the checkpoint before moving on, unless the learner explicitly waives a question.
6. Identify the commit and the capability it adds. Record only skills the learner has demonstrated.

Verify current official documentation before using an API. Use full paths and show small diffs from the working project. Reuse existing tools and fixtures. Keep live calls optional where a fake can verify graph behavior locally. Provide one-page cheat sheets after Stages 1, 5, 8, and 12. Finish with ten interview questions and five practice projects.

## Skills demonstrated so far

- [x] Route order and ticket prompts to their matching tools.
- [x] Follow a tool request and result using the call ID.
- [x] Demonstrate same-thread recall and separate thread histories.
- [x] Return a clear tool result for an unknown ticket.
- [ ] Predict and verify middleware hook order.
- [ ] Measure model and tool calls through wrappers.

## Project and production target

Keep `agent.py` as the assembly point. Grow `tools/`, `middleware/`, `backends/`, `tests/`, `evals/`, and `.env.example` as their stages need them. Production readiness is demonstrated by isolated and recoverable threads, bounded tool and model calls, approval for sensitive actions, client-safe streaming, and passing offline tests and deployment smoke checks.

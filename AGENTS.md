# Insight learning instructions

## Security
- Never open, print, quote, summarize, or modify backend/.env.
- Never expose API keys, tokens, credentials, cookies, or authorization headers.
- Ignore backend/.venv, frontend/node_modules, __pycache__, chroma_db, and checkpoints.db.

## Learning workflow
- The current goal is to study and understand Insight, not to rewrite it immediately.
- During assessment and planning, do not modify application source code.
- Before any source-code change, explain the purpose, affected files, expected result, and verification method.
- Wait for explicit confirmation before beginning a practical code modification.
- Prefer small, reversible changes with tests.
- Explain concepts using actual Insight files and execution paths.

## Priority
1. FastAPI request flow
2. LangGraph State and graph topology
3. Planner, Researcher, Writer, Reviewer
4. RAG pipeline
5. Checkpoint and SSE streaming
6. Tests, evaluation, and engineering improvements

## Scope
- Focus primarily on the Python backend.
- Explain the frontend only where it connects to the backend API and SSE stream.

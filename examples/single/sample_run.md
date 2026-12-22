# Sample run: Single agent

*Recorded 2026-12-22 with `google:gemini-3.1-flash-lite` · 1 step · 335 tokens · $0.0003 · 1.2 s.*
*Model output varies between runs. Regenerate with `uv run python scripts/record_example.py single`.*

## Input

> Hello, what can you do?

## Steps

### 1. `single`
*335 tokens · $0.0003*

**Prompt**
> Hello, what can you do?

**Output**
```json
{
  "result": "I am a helpful, accurate, and concise AI assistant. I can help you with a wide range of tasks, including:\n\n*   **Answering questions:** Providing information on a vast array of topics.\n*   **Writing and editing:** Drafting emails, essays, stories, reports, or refining your existing text.\n*   **Summarization:** Condensing long articles, documents, or conversations into key points.\n*   **Coding and technical help:** Writing, debugging, and explaining code in various programming languages.\n*   **Analysis and brainstorming:** Helping you organize ideas, solve problems, or think through complex topics.\n*   **Data and calculations:** Assisting with math, logic, or data-related tasks.\n\nIs there anything specific I can help you with today?",
  "confidence": 1.0
}
```

## Result

`run_agent(...).output`

```json
{
  "result": "I am a helpful, accurate, and concise AI assistant. I can help you with a wide range of tasks, including:\n\n*   **Answering questions:** Providing information on a vast array of topics.\n*   **Writing and editing:** Drafting emails, essays, stories, reports, or refining your existing text.\n*   **Summarization:** Condensing long articles, documents, or conversations into key points.\n*   **Coding and technical help:** Writing, debugging, and explaining code in various programming languages.\n*   **Analysis and brainstorming:** Helping you organize ideas, solve problems, or think through complex topics.\n*   **Data and calculations:** Assisting with math, logic, or data-related tasks.\n\nIs there anything specific I can help you with today?",
  "confidence": 1.0
}
```

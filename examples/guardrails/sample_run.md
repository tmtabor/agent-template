# Sample run: Guardrails

*Recorded 2026-12-22 with `google:gemini-3.1-flash-lite` · 2 steps · 353 tokens · $0.0002 · 1.7 s.*
*Model output varies between runs. Regenerate with `uv run python scripts/record_example.py guardrails`.*

## Input

> How long should I boil an egg for a runny yolk?

## Steps

### 1. `guardrails.guard`
*210 tokens · $0.0001*

**Prompt**
> How long should I boil an egg for a runny yolk?

**Output**
```json
{
  "allowed": true,
  "reason": "I can help you with instructions for boiling eggs to achieve your preferred yolk consistency."
}
```

### 2. `guardrails.cooking`
*143 tokens · $0.0001*

**Prompt**
> How long should I boil an egg for a runny yolk?

**Output**
```json
{
  "result": "For a runny yolk with set whites, boil large eggs for **6 to 7 minutes**. \n\n**Pro tip:** Immediately transfer the eggs to an ice water bath after boiling to stop the cooking process and make them easier to peel."
}
```

## Result

`run_guarded(...).output`

```json
{
  "result": "For a runny yolk with set whites, boil large eggs for **6 to 7 minutes**. \n\n**Pro tip:** Immediately transfer the eggs to an ice water bath after boiling to stop the cooking process and make them easier to peel.",
  "blocked": false,
  "blocked_by": null
}
```

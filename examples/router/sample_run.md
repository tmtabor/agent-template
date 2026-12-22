# Sample run: Router

*Recorded 2026-12-22 with `google:gemini-3.1-flash-lite` · 2 steps · 353 tokens · $0.0003 · 1.5 s.*
*Model output varies between runs. Regenerate with `uv run python scripts/record_example.py router`.*

## Input

> I was charged twice for my subscription this month.

## Steps

### 1. `router.classifier`
*141 tokens · $0.0001*

**Prompt**
> I was charged twice for my subscription this month.

**Output**
```json
{
  "category": "billing"
}
```

### 2. `router.billing`
*212 tokens · $0.0002*

**Prompt**
> I was charged twice for my subscription this month.

**Output**
```json
{
  "result": "I am sorry to hear that you were double-charged for your subscription. I can certainly help you look into this.\n\nTo investigate this, please provide the following information:\n\n1.  **The email address** associated with the account.\n2.  **The dates and amounts** of the two charges.\n3.  **The last four digits** of the payment method used (or the transaction IDs, if you have them).\n\nOnce I have these details, I will be able to review your billing history and process a refund for the duplicate charge if applicable. Please do not share your full credit card number or any sensitive passwords."
}
```

## Result

`run_router(...).output`

```json
{
  "result": "I am sorry to hear that you were double-charged for your subscription. I can certainly help you look into this.\n\nTo investigate this, please provide the following information:\n\n1.  **The email address** associated with the account.\n2.  **The dates and amounts** of the two charges.\n3.  **The last four digits** of the payment method used (or the transaction IDs, if you have them).\n\nOnce I have these details, I will be able to review your billing history and process a refund for the duplicate charge if applicable. Please do not share your full credit card number or any sensitive passwords.",
  "category": "billing"
}
```

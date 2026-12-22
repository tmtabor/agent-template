# Sample run: Code mode

*Recorded 2026-12-22 with `google:gemini-3.1-flash-lite` · 1 step · 3,205 tokens · $0.0011 · 1.7 s.*
*Model output varies between runs. Regenerate with `uv run python scripts/record_example.py code_mode`.*

## Input

> What is the total of Maya's travel expenses, in US dollars?

## Steps

### 1. `code_mode`
*3,205 tokens · $0.0011*

**Prompt**
> What is the total of Maya's travel expenses, in US dollars?

**What happened**
- ran this code in the sandbox:

    ```python
    employees = await list_employees()
    maya_id = ""
    for emp in employees:
        if emp['name'] == "Maya":
            maya_id = emp['id']
            break

    expense_ids = await list_expense_ids(employee_id=maya_id)

    total_travel_usd = 0.0
    for expense_id in expense_ids:
        expense = await get_expense(expense_id=expense_id)
        if expense['category'] == 'travel':
            rate = await get_exchange_rate(currency=expense['currency'])
            amount_usd = expense['amount'] * rate
            total_travel_usd += amount_usd

    print(total_travel_usd)
    print(maya_id)
    ```
- `run_code` returned: {"output": "1520.116\nE2\n"}

**Output**
```json
{
  "result": "The total of Maya's travel expenses is $1520.12.",
  "amount_usd": 1520.12,
  "subject": "E2"
}
```

## Result

`run_expenses(...).output`

```json
{
  "result": "The total of Maya's travel expenses is $1520.12.",
  "amount_usd": 1520.12,
  "subject": "E2"
}
```

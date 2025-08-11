# FastAPI + PostgreSQL JSONB

## Quick Start

1. Create and activate a virtualenv, then install deps:

```bash
pip install -r requirements.txt
```

2. Set your database URL (PostgreSQL recommended):

```bash
export DATABASE_URL="postgresql+psycopg2://user:pass@localhost:5432/rulesdb"
```

3. Run the migration:

```bash
psql "$DATABASE_URL" -f migrations/001_init.sql
```

4. Start the API:

```bash
uvicorn app.main:app --reload
```

5. Explore the docs at `/docs`.

### Example Rule JSON

```json
{
  "name": "basic_tax_residency",
  "country": "US",
  "meta": { "description": "Days-of-presence test" },
  "condition_tree": {
    "op": "AND",
    "children": [
      { "leaf": { "fn": "gte", "args": [{ "var": "days_in_us" }, 183] } },
      {
        "leaf": {
          "fn": "not_in_list",
          "args": [{ "var": "visa_type" }, ["A", "G", "F1"]]
        }
      }
    ]
  },
  "chain": [
    { "fn": "rate", "args": [{ "var": "taxable_income" }, 0.22] },
    {
      "fn": "deduct",
      "args": [{ "var": "deductions" }, { "var": "filing_status" }]
    }
  ]
}
```

This says: if someone spends ≥183 days in the US and their visa is not exempt, then compute tax by applying a rate then a deduction function.

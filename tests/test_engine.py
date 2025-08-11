from app.engine import RuleEngine

def test_condition_and_chain():
    eng = RuleEngine()
    payload = {
        "name": "basic_tax_residency",
        "country": "US",
        "meta": {},
        "condition_tree": {
            "op": "AND",
            "children": [
                {"leaf": {"fn": "gte", "args": [{"var": "days_in_us"}, 183]}},
                {"leaf": {"fn": "not_in_list", "args": [{"var": "visa_type"}, ["A", "G", "F1"]]}},
            ],
        },
        "chain": [
            {"fn": "rate", "args": [{"var": "taxable_income"}, 0.22]},
            {"fn": "deduct", "args": [{"var": "filing_status"}]},
        ],
    }

    facts = {
        "days_in_us": 200,
        "visa_type": "H1B",
        "taxable_income": 100000,
        "filing_status": "single",
        "deductions": 12000,
    }

    trace = []
    cond = eng.eval_condition(payload["condition_tree"], facts, trace)
    assert cond is True
    out = eng.execute_chain(payload["chain"], facts, trace)
    assert out >= 0
    assert any(step.get("type") == "chain" for step in trace)

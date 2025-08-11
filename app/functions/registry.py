from __future__ import annotations
from typing import Any, Dict, List

def gte(a, b): return (a >= b)
def lte(a, b): return (a <= b)
def eq(a, b): return (a == b)
def in_list(a, seq): return (a in seq)
def not_in_list(a, seq): return (a not in seq)

def rate(amount, pct):
    return float(amount) * float(pct)

def deduct(amount, filing_status):
    # toy deduction table
    table = {
        "single": 13850,
        "married_joint": 27700,
        "hoh": 20800
    }
    base = table.get(str(filing_status), 0)
    out = max(0.0, float(amount) - float(base))
    return out

# For grabbing variables from facts
def resolve(value, facts):
    if isinstance(value, dict) and "var" in value:
        return facts.get(value["var"])
    return value

WHITELIST = {
    "gte": gte,
    "lte": lte,
    "eq": eq,
    "in_list": in_list,
    "not_in_list": not_in_list,
    "rate": rate,
    "deduct": deduct,
}

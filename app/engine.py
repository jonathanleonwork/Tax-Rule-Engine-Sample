from __future__ import annotations
import hashlib
from typing import Any, Dict, List
from .schemas import ConditionTree, RulePayload
from .functions.registry import WHITELIST, resolve

class RuleEngine:
    def __init__(self):
        pass

    def sha_payload(self, payload: Dict[str, Any]) -> str:
        m = hashlib.sha256()
        m.update(str(payload).encode("utf-8"))
        return m.hexdigest()

    def eval_condition(self, node: Dict[str, Any], facts: Dict[str, Any], trace: List[Dict[str, Any]]) -> bool:
        # node is serialized ConditionTree-like dict
        if "leaf" in node and node["leaf"]:
            fn_name = node["leaf"]["fn"]
            fn = WHITELIST.get(fn_name)
            if not fn:
                raise ValueError(f"Unknown function: {fn_name}")
            args = [resolve(arg, facts) for arg in node["leaf"].get("args", [])]
            value = fn(*args)
            trace.append({"type": "leaf", "fn": fn_name, "args": args, "value": value})
            return bool(value)

        op = node.get("op")
        children = node.get("children", [])

        if op == "NOT":
            assert len(children) == 1, "NOT expects one child"
            res = not self.eval_condition(children[0], facts, trace)
            trace.append({"type": "op", "op": "NOT", "value": res})
            return res

        elif op in ("AND", "OR"):
            child_results = [self.eval_condition(c, facts, trace) for c in children]
            res = all(child_results) if op == "AND" else any(child_results)
            trace.append({"type": "op", "op": op, "children": child_results, "value": res})
            return res

        else:
            raise ValueError("Invalid condition node")

    def execute_chain(self, chain: List[Dict[str, Any]], facts: Dict[str, Any], trace: List[Dict[str, Any]]):
        value = None
        for step in chain:
            fn_name = step["fn"]
            fn = WHITELIST.get(fn_name)
            if not fn:
                raise ValueError(f"Unknown function: {fn_name}")
            args = [resolve(arg, facts) for arg in step.get("args", [])]
            # first step can reference facts directly; if value exists, prepend it
            if value is not None:
                args = [value] + args
            value = fn(*args)
            trace.append({"type": "chain", "fn": fn_name, "args": args, "value": value})
        return value

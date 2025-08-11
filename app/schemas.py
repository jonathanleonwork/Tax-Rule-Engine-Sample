from __future__ import annotations
from typing import Any, Dict, List, Optional, Literal
from pydantic import BaseModel, Field

class LeafRef(BaseModel):
    var: str

class LeafNode(BaseModel):
    fn: str
    args: List[Any] = Field(default_factory=list)

class ConditionLeaf(BaseModel):
    leaf: LeafNode

class ConditionTree(BaseModel):
    op: Optional[Literal["AND", "OR", "NOT"]] = None
    children: Optional[List["ConditionTree"]] = None
    leaf: Optional[LeafNode] = None

ConditionTree.model_rebuild()

class ChainStep(BaseModel):
    fn: str
    args: List[Any] = Field(default_factory=list)

class RulePayload(BaseModel):
    name: str
    country: Optional[str] = None
    meta: Dict[str, Any] = Field(default_factory=dict)
    condition_tree: ConditionTree
    chain: List[ChainStep]

class RuleCreate(BaseModel):
    payload: RulePayload
    created_by: Optional[str] = None

class EvaluateRequest(BaseModel):
    rule_name: str
    facts: Dict[str, Any]
    correlation_id: Optional[str] = None

class EvaluateResponse(BaseModel):
    result: Any
    trace: Dict[str, Any]
    rule_sha: str

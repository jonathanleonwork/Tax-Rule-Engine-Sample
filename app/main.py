from __future__ import annotations

from fastapi import FastAPI, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from .db import SessionLocal, engine
from .models import Base, Rule, RuleVersion, ExecutionLog
from .schemas import RuleCreate, EvaluateRequest, EvaluateResponse
from .engine import RuleEngine

app = FastAPI(title="Tax Rule Engine Sample", version="0.1.0")
Base.metadata.create_all(bind=engine)
engine_rt = RuleEngine()

@app.post("/rules/upsert")
def upsert_rule(rc: RuleCreate):
    payload = rc.payload.model_dump()
    sha = engine_rt.sha_payload(payload)
    with Session(SessionLocal.bind) as db:
        # find or create rule by name
        rule = db.scalar(select(Rule).where(Rule.name == payload["name"]))
        if not rule:
            rule = Rule(name=payload["name"], country=payload.get("country"))
            db.add(rule)
            db.flush()

        rv = RuleVersion(rule_id=rule.id, sha=sha, payload=payload, created_by=rc.created_by)
        db.add(rv)
        db.flush()

        rule.current_version_id = rv.id
        db.add(rule)
        db.commit()
        return {"rule_id": rule.id, "version_id": rv.id, "sha": sha}

@app.post("/evaluate", response_model=EvaluateResponse)
def evaluate(req: EvaluateRequest):
    with Session(SessionLocal.bind) as db:
        rule = db.scalar(select(Rule).where(Rule.name == req.rule_name))
        if not rule or not rule.current_version:
            raise HTTPException(status_code=404, detail="Rule not found")

        payload = rule.current_version.payload
        facts = req.facts
        trace = []

        try:
            cond = engine_rt.eval_condition(payload["condition_tree"], facts, trace)
            result = None
            if cond:
                result = engine_rt.execute_chain(payload["chain"], facts, trace)
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))

        elog = ExecutionLog(
            rule_id=rule.id,
            rule_version_id=rule.current_version_id,
            rule_sha=rule.current_version.sha,
            input_facts=facts,
            trace=trace,
            result=result,
            correlation_id=req.correlation_id,
        )
        db.add(elog)
        db.commit()
        return EvaluateResponse(result=result, trace={"steps": trace, "condition_met": bool(result is not None)}, rule_sha=rule.current_version.sha)

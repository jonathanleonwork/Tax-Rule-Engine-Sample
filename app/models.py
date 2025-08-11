from __future__ import annotations

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text
from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.types import JSON

Base = declarative_base()

# Use JSONB when on Postgres, else JSON fallback (sqlite)
try:
    JSONType = JSONB
except Exception:
    JSONType = JSON

class Rule(Base):
    __tablename__ = "rules"
    id = Column(Integer, primary_key=True)
    name = Column(String(128), nullable=False, unique=True)
    country = Column(String(32), nullable=True)
    current_version_id = Column(Integer, ForeignKey("rule_versions.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    current_version = relationship("RuleVersion", foreign_keys=[current_version_id])

class RuleVersion(Base):
    __tablename__ = "rule_versions"
    id = Column(Integer, primary_key=True)
    rule_id = Column(Integer, ForeignKey("rules.id"), nullable=False, index=True)
    sha = Column(String(64), nullable=False, index=True)
    payload = Column(JSONType, nullable=False)  # full rule JSON: condition_tree, chain, meta, etc.
    created_by = Column(String(64), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    rule = relationship("Rule", backref="versions")

class ExecutionLog(Base):
    __tablename__ = "execution_logs"
    id = Column(Integer, primary_key=True)
    rule_id = Column(Integer, ForeignKey("rules.id"), nullable=False, index=True)
    rule_version_id = Column(Integer, ForeignKey("rule_versions.id"), nullable=False, index=True)
    rule_sha = Column(String(64), nullable=False)
    input_facts = Column(JSONType, nullable=False)
    trace = Column(JSONType, nullable=False)
    result = Column(JSONType, nullable=True)
    correlation_id = Column(String(64), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    rule = relationship("Rule")
    version = relationship("RuleVersion")

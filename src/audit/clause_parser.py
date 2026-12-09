"""Contract clause parser and Missing-Clause Checker."""

from dataclasses import dataclass
import json
from pathlib import Path
import re
from typing import Dict, List

from src.config import settings

CONTRACT_CLAUSE_PATTERN = re.compile(r"(?m)^\s*(Điều\s+\d+[\.:]?\s*[^\n]*)")


@dataclass
class ContractClause:
    clause_id: str
    heading: str
    text: str


@dataclass
class MissingClauseAlert:
    rule_id: str
    name: str
    legal_ref: str
    severity: str


def parse_contract_clauses(text: str) -> List[ContractClause]:
    """Split a contract into Điều-based clauses, falling back to non-empty paragraphs."""
    normalized = text.replace("\r\n", "\n").strip()
    if not normalized:
        return []

    matches = list(CONTRACT_CLAUSE_PATTERN.finditer(normalized))
    if matches:
        clauses: List[ContractClause] = []
        for idx, match in enumerate(matches):
            start = match.start()
            end = matches[idx + 1].start() if idx + 1 < len(matches) else len(normalized)
            block = normalized[start:end].strip()
            heading = match.group(1).strip()
            clauses.append(ContractClause(clause_id=f"C{idx + 1}", heading=heading, text=block))
        return clauses

    paragraphs = [p.strip() for p in re.split(r"\n\s*\n+", normalized) if p.strip()]
    return [
        ContractClause(clause_id=f"P{idx + 1}", heading=p.splitlines()[0][:80], text=p)
        for idx, p in enumerate(paragraphs)
    ]


def check_missing_clauses(
    contract_text: str,
    contract_type: str = "thue_tro",
    checklist_path: Path = settings.processed_dir / "mandatory_clauses.json",
) -> List[MissingClauseAlert]:
    """Detect mandatory clauses absent from the contract text."""
    checklist: Dict[str, List[Dict]] = json.loads(checklist_path.read_text(encoding="utf-8"))
    rules = checklist.get(contract_type, [])
    lowered = contract_text.lower()

    alerts: List[MissingClauseAlert] = []
    for rule in rules:
        keywords = [kw.lower() for kw in rule.get("keywords", [])]
        if not any(kw in lowered for kw in keywords):
            alerts.append(
                MissingClauseAlert(
                    rule_id=rule["id"],
                    name=rule["name"],
                    legal_ref=rule["legal_ref"],
                    severity=rule["severity_if_missing"],
                )
            )
    return alerts

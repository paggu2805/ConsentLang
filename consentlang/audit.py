"""Local, in-memory audit log for ConsentLang evaluations."""

import csv
import io
import json
from datetime import datetime, timezone

from consentlang.models import EvaluationResult


class AuditLog:
    def __init__(self):
        self.entries: list[dict] = []

    def record(self, result: EvaluationResult) -> dict:
        entry = result.to_dict()
        entry["logged_at"] = datetime.now(timezone.utc).isoformat()
        self.entries.append(entry)
        return entry

    def record_all(self, results: list[EvaluationResult]) -> list[dict]:
        return [self.record(r) for r in results]

    def to_json(self) -> str:
        return json.dumps(self.entries, indent=2)

    def to_csv(self) -> str:
        if not self.entries:
            return "request,purpose,at,decision,reason\n"
        buf = io.StringIO()
        fields = ["data", "purpose", "at", "decision", "reason", "policy", "logged_at"]
        writer = csv.DictWriter(buf, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for entry in self.entries:
            writer.writerow({
                "data": entry["request"]["data"],
                "purpose": entry["request"]["purpose"],
                "at": entry["request"]["at"],
                "decision": entry["decision"],
                "reason": entry["reason"],
                "policy": entry["policy"],
                "logged_at": entry["logged_at"],
            })
        return buf.getvalue()

    def clear(self):
        self.entries.clear()

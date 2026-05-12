from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence

from .schemas import AuditResult, Pair, audit_result_from_dict, pair_from_dict, to_dict


def ensure_parent(path: str | Path) -> Path:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    return output_path


def read_jsonl(path: str | Path) -> List[Dict[str, Any]]:
    input_path = Path(path)
    if not input_path.exists():
        return []
    rows: List[Dict[str, Any]] = []
    with input_path.open("r", encoding="utf-8") as handle:
        for line in handle:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def write_jsonl(records: Iterable[Any], path: str | Path, append: bool = False) -> None:
    output_path = ensure_parent(path)
    mode = "a" if append else "w"
    with output_path.open(mode, encoding="utf-8") as handle:
        for record in records:
            payload = to_dict(record) if not isinstance(record, dict) else record
            handle.write(json.dumps(payload, ensure_ascii=True, sort_keys=True) + "\n")


def read_pairs_jsonl(path: str | Path) -> List[Pair]:
    return [pair_from_dict(row) for row in read_jsonl(path)]


def write_pairs_jsonl(pairs: Sequence[Pair], path: str | Path, append: bool = False) -> None:
    write_jsonl(pairs, path, append=append)


def read_audit_results_jsonl(path: str | Path) -> List[AuditResult]:
    return [audit_result_from_dict(row) for row in read_jsonl(path)]


def read_json(path: str | Path, default: Any | None = None) -> Any:
    input_path = Path(path)
    if not input_path.exists():
        return default
    with input_path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def write_json(data: Any, path: str | Path) -> None:
    output_path = ensure_parent(path)
    with output_path.open("w", encoding="utf-8") as handle:
        json.dump(data, handle, ensure_ascii=True, indent=2, sort_keys=True)
        handle.write("\n")


def write_csv(rows: Sequence[Dict[str, Any]], path: str | Path, fieldnames: Sequence[str] | None = None) -> None:
    output_path = ensure_parent(path)
    if fieldnames is None:
        keys = []
        for row in rows:
            for key in row.keys():
                if key not in keys:
                    keys.append(key)
        fieldnames = keys
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(fieldnames))
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def existing_pair_ids(path: str | Path) -> set[str]:
    return {row.get("pair_id", "") for row in read_jsonl(path)}


def append_run_log(event: Dict[str, Any], path: str | Path = "data/stage1/reports/run_log.jsonl") -> None:
    payload = dict(event)
    payload.setdefault("timestamp", datetime.now(timezone.utc).isoformat())
    write_jsonl([payload], path, append=True)

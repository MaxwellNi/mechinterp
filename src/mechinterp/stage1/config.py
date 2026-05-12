from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any, Dict, Iterable, List

import yaml


def load_config(path: str | Path) -> Dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def write_yaml(data: Dict[str, Any], path: str | Path) -> None:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as handle:
        yaml.safe_dump(data, handle, sort_keys=False, allow_unicode=False)


def copy_config_snapshot(config_path: str | Path, output_dir: str | Path) -> Path:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    snapshot_path = output_path / "config_snapshot.yaml"
    shutil.copyfile(config_path, snapshot_path)
    return snapshot_path


def flatten_forbidden_lexicon(config: Dict[str, Any]) -> List[str]:
    terms: List[str] = []
    for key, value in config.get("forbidden_lexicon", {}).items():
        if key == "notes":
            continue
        if isinstance(value, list):
            terms.extend(str(item).strip() for item in value if str(item).strip())
    return terms


def failure_mode_ids(config: Dict[str, Any]) -> List[str]:
    return [item["id"] for item in config.get("failure_modes", [])]


def template_ids(config: Dict[str, Any], label_group: str) -> List[str]:
    return [item["id"] for item in config.get("templates", {}).get(label_group, [])]


def require_keys(mapping: Dict[str, Any], keys: Iterable[str], context: str) -> None:
    missing = [key for key in keys if key not in mapping]
    if missing:
        raise KeyError(f"Missing required {context} keys: {', '.join(missing)}")

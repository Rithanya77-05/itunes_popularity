"""Configuration loading and path resolution utilities using pathlib."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


def find_project_root(start: Path | None = None) -> Path:
    """Locate the project root by searching upward for configs/config.yaml."""
    current = (start or Path(__file__)).resolve()
    if current.is_file():
        current = current.parent

    for candidate in (current, *current.parents):
        if (candidate / "configs" / "config.yaml").is_file():
            return candidate

    raise FileNotFoundError(
        "Could not locate project root containing 'configs/config.yaml'."
    )


def load_config(config_path: Path | str | None = None) -> dict[str, Any]:
    """Load YAML configuration and attach resolved '_project_root'."""
    root = find_project_root()
    resolved_path = Path(config_path) if config_path else root / "configs" / "config.yaml"
    if not resolved_path.is_absolute():
        resolved_path = (root / resolved_path).resolve()

    if not resolved_path.is_file():
        raise FileNotFoundError(f"Configuration file not found: {resolved_path}")

    with resolved_path.open("r", encoding="utf-8") as handle:
        config: dict[str, Any] = yaml.safe_load(handle) or {}

    config["_project_root"] = str(root)
    return config


def load_genre_labels(config_path: Path | str = "configs/genres_v1.yaml") -> tuple[str, ...]:
    """Load and validate the configurable genre labels for a v1 experiment."""
    config = load_config(config_path)
    labels = config.get("genres")
    if not isinstance(labels, list) or not labels:
        raise ValueError("Genre configuration must contain a non-empty 'genres' list.")
    if any(not isinstance(label, str) or not label.strip() for label in labels):
        raise ValueError("Genre labels must be non-empty strings.")
    if len(set(labels)) != len(labels):
        raise ValueError("Genre labels must be unique.")
    return tuple(labels)


def resolve_path(config: dict[str, Any], key: str) -> Path:
    """Resolve a path key from config['paths'] relative to the project root."""
    paths = config.get("paths", {})
    if key not in paths:
        raise KeyError(f"Path key '{key}' not found in configuration['paths'].")

    root = Path(config.get("_project_root") or find_project_root())
    target = Path(paths[key])
    return target if target.is_absolute() else (root / target).resolve()

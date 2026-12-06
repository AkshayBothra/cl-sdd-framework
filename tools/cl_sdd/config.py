"""Load and validate cl-sdd.config.toml."""
from __future__ import annotations

import math
import re
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

CONFIG_NAME = "cl-sdd.config.toml"
PROFILES = ("solo-lite", "team", "regulated", "exploratory", "oss")
SUITES = ("fast", "integration", "e2e")


class ConfigError(Exception):
    """Raised when the config file is missing, unparsable or invalid."""


@dataclass(frozen=True)
class AgentRole:
    adapter: str
    model: str
    max_budget_usd: float
    timeout_s: int


@dataclass(frozen=True)
class Config:
    root: Path
    profile: str
    test_commands: dict[str, str]
    deliverable: list[str]
    app_start: str
    app_health_path: str
    agents: dict[str, AgentRole]
    adapters: dict[str, list[str]]
    mutate_max: int
    mutate_test_command: str
    raw: dict = field(default_factory=dict)


def _table(raw: dict, key: str) -> dict:
    value = raw.get(key, {})
    if not isinstance(value, dict):
        raise ConfigError(f"[{key}] in {CONFIG_NAME} must be a table")
    return value


def _num(table: dict, owner: str, key: str, kind: str, default=None):
    """kind: 'int' (positive integer) or 'float' (finite positive number)."""
    if key not in table:
        if default is None:
            raise ConfigError(f"{owner} is missing key {key!r}")
        return default
    value = table[key]
    ok = not isinstance(value, bool)
    if kind == "int":
        ok = ok and isinstance(value, int) and value > 0
        what = "a positive integer"
    else:
        ok = (ok and isinstance(value, (int, float))
              and math.isfinite(value) and value > 0)
        what = "a finite positive number"
    if not ok:
        raise ConfigError(f"{owner}.{key} must be {what}, got {value!r}")
    return float(value) if kind == "float" else value


def _str(table: dict, owner: str, key: str) -> str:
    value = table.get(key)
    if not isinstance(value, str) or not value:
        raise ConfigError(f"{owner}.{key} must be a non-empty string, got {value!r}")
    return value


_DRIVE_RE = re.compile(r"^[A-Za-z]:")


def _deliverable(value) -> list[str]:
    """Repo-relative deliverable paths. '.', empty, absolute and '..' entries are rejected:
    they would hash the whole repo (or outside it) and disable the Gate-3 binding."""
    if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
        raise ConfigError("verify.deliverable must be a list of strings")
    if not value:
        raise ConfigError("verify.deliverable must name at least one path")
    out = []
    for entry in value:
        p = entry.replace("\\", "/")
        if p.startswith("/") or _DRIVE_RE.match(p):
            raise ConfigError(f"verify.deliverable entry {entry!r} must be relative to the repo root")
        parts = [s for s in p.split("/") if s not in ("", ".")]
        if ".." in parts:
            raise ConfigError(f"verify.deliverable entry {entry!r} must not contain '..'")
        if not parts:
            raise ConfigError(f"verify.deliverable entry {entry!r} must name a sub-directory "
                              "or file, not the repo root")
        out.append("/".join(parts))
    return out


def load_config(root: Path) -> Config:
    root = Path(root)
    path = root / CONFIG_NAME
    if not path.is_file():
        raise ConfigError(f"{CONFIG_NAME} not found in {root}")
    try:
        with open(path, "rb") as fh:
            raw = tomllib.load(fh)
    except tomllib.TOMLDecodeError as exc:
        raise ConfigError(f"{CONFIG_NAME} is not valid TOML: {exc}") from exc

    profile = _table(raw, "framework").get("profile", "team")
    if profile not in PROFILES:
        raise ConfigError(
            f"unknown profile {profile!r} in {CONFIG_NAME}; "
            f"allowed: {', '.join(PROFILES)}"
        )

    test_bed = _table(raw, "test_bed")
    test_commands = {
        s: test_bed[f"{s}_command"] for s in SUITES if f"{s}_command" in test_bed
    }

    adapters: dict[str, list[str]] = {}
    for k, v in _table(raw, "adapters").items():
        if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
            raise ConfigError(f"adapters.{k} must be a list of strings")
        adapters[k] = list(v)

    agents: dict[str, AgentRole] = {}
    for name, a in _table(raw, "agents").items():
        if not isinstance(a, dict):
            raise ConfigError(f"agents.{name} must be a table")
        owner = f"agents.{name}"
        adapter = _str(a, owner, "adapter")
        if adapter not in adapters:
            raise ConfigError(
                f"agents.{name}.adapter {adapter!r} has no matching "
                f"[adapters] entry in {CONFIG_NAME}"
            )
        agents[name] = AgentRole(
            adapter=adapter,
            model=_str(a, owner, "model"),
            max_budget_usd=_num(a, owner, "max_budget_usd", "float"),
            timeout_s=_num(a, owner, "timeout_s", "int"),
        )

    deliverable = _deliverable(_table(raw, "verify").get("deliverable", ["src"]))

    app = _table(raw, "app")
    mutate = _table(raw, "mutate")
    return Config(
        root=root,
        profile=profile,
        test_commands=test_commands,
        deliverable=deliverable,
        app_start=app.get("start", ""),
        app_health_path=app.get("health_path", "/health"),
        agents=agents,
        adapters=adapters,
        mutate_max=_num(mutate, "mutate", "max_mutants", "int", 50),
        mutate_test_command=mutate.get("test_command", ""),
        raw=raw,
    )

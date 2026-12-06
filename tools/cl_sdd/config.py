"""Load and validate cl-sdd.config.toml."""
from __future__ import annotations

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

    profile = raw.get("framework", {}).get("profile", "team")
    if profile not in PROFILES:
        raise ConfigError(
            f"unknown profile {profile!r} in {CONFIG_NAME}; "
            f"allowed: {', '.join(PROFILES)}"
        )

    test_bed = raw.get("test_bed", {})
    test_commands = {
        s: test_bed[f"{s}_command"] for s in SUITES if f"{s}_command" in test_bed
    }

    adapters = {k: list(v) for k, v in raw.get("adapters", {}).items()}

    agents: dict[str, AgentRole] = {}
    for name, a in raw.get("agents", {}).items():
        adapter = a.get("adapter", "")
        if adapter not in adapters:
            raise ConfigError(
                f"agents.{name}.adapter {adapter!r} has no matching "
                f"[adapters] entry in {CONFIG_NAME}"
            )
        try:
            agents[name] = AgentRole(
                adapter=adapter,
                model=str(a["model"]),
                max_budget_usd=float(a["max_budget_usd"]),
                timeout_s=int(a["timeout_s"]),
            )
        except KeyError as exc:
            raise ConfigError(f"agents.{name} is missing key {exc.args[0]!r}") from exc

    app = raw.get("app", {})
    mutate = raw.get("mutate", {})
    return Config(
        root=root,
        profile=profile,
        test_commands=test_commands,
        deliverable=list(raw.get("verify", {}).get("deliverable", ["src"])),
        app_start=app.get("start", ""),
        app_health_path=app.get("health_path", "/health"),
        agents=agents,
        adapters=adapters,
        mutate_max=int(mutate.get("max_mutants", 50)),
        mutate_test_command=mutate.get("test_command", ""),
        raw=raw,
    )

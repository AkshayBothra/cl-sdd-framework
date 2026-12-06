"""Entry point: python -m cl_sdd <command> [args]. Exit codes: 0 ok, 1 check failed, 2 usage/config error."""
from __future__ import annotations

import sys
from typing import Callable

from . import __version__
from .ci import cmd_ci
from .gates import cmd_gates
from .mutate import cmd_mutate
from .newspec import cmd_new_spec
from .rules import cmd_sync_rules
from .trace import cmd_trace
from .verify import cmd_verify

# Later tasks register subcommands here: name -> callable(argv) -> int.
COMMANDS: dict[str, Callable[[list[str]], int]] = {"trace": cmd_trace, "verify": cmd_verify,
                                                     "mutate": cmd_mutate,
                                                     "sync-rules": cmd_sync_rules,
                                                     "gates": cmd_gates,
                                                     "ci": cmd_ci,
                                                     "new-spec": cmd_new_spec}


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] in ("--version", "-V"):
        print(__version__)
        return 0
    if not args or args[0] in ("-h", "--help"):
        names = ", ".join(sorted(COMMANDS)) or "(none yet)"
        print(f"usage: cl-sdd <command> [args]\ncommands: {names}")
        return 0 if args else 2
    command = COMMANDS.get(args[0])
    if command is None:
        print(f"cl-sdd: unknown command {args[0]!r}", file=sys.stderr)
        return 2
    return command(args[1:])


if __name__ == "__main__":
    sys.exit(main())

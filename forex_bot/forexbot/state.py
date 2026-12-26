"""Persistent bot state, so a restart resumes with the same risk bookkeeping."""
from __future__ import annotations

import json
import os
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone
from pathlib import Path


@dataclass
class State:
    peak_equity: float = 0.0
    day: str = ""
    day_start_equity: float = 0.0
    halted: bool = False
    halt_reason: str = ""
    last_bar: dict[str, str] = field(default_factory=dict)  # instrument -> ISO time


class StateStore:
    """JSON state file plus an append-only journal of everything the bot did."""

    def __init__(self, directory: str | Path | None):
        self.dir = Path(directory) if directory else None
        if self.dir:
            self.dir.mkdir(parents=True, exist_ok=True)

    def load(self) -> State:
        if self.dir and (self.dir / "state.json").exists():
            return State(**json.loads((self.dir / "state.json").read_text()))
        return State()

    def save(self, state: State) -> None:
        if not self.dir:
            return
        tmp = self.dir / "state.json.tmp"
        tmp.write_text(json.dumps(asdict(state), indent=2))
        os.replace(tmp, self.dir / "state.json")  # atomic: never a half-written file

    def journal(self, event: str, when: datetime | None = None, **data) -> None:
        if not self.dir:
            return
        record = {"time": (when or datetime.now(timezone.utc)).isoformat(),
                  "event": event, **data}
        with open(self.dir / "journal.jsonl", "a") as fh:
            fh.write(json.dumps(record) + "\n")

    def heartbeat(self) -> None:
        if self.dir:
            (self.dir / "heartbeat").write_text(datetime.now(timezone.utc).isoformat())

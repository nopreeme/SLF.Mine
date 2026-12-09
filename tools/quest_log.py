"""Reads the quest log (data_pack/.../quest/log.mcfunction, hand-written) into a table, for the quest window and the
quest tracker (tools/gen_menu.py, tools/gen_ui.py). The log stays the one place to write a quest's steps:

    execute <conditions> run tellraw @s ["",{"text":" <Quest name>: ","color":"gold"}, <the step: text and scores>]

A step whose text is just "complete" marks the quest done. Lines that don't follow the pattern (the "no quests yet"
line, the [Back] button, titles without a step) are skipped.
"""
from __future__ import annotations

import json, re
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOG = ROOT / "data_pack" / "data" / "slf" / "function" / "quest" / "log.mcfunction"


@dataclass
class Step:
    conds: str                    # the execute conditions, e.g. "if score @s slf.q.herd matches 1"
    parts: list                   # text components of the step (text and score)
    complete: bool


@dataclass
class Quest:
    key: str                      # from its score (slf.q.<key>) or tag (slf.<key>)
    name: str
    index: int                    # 1.. (stable: order of first appearance in the log)
    steps: list[Step] = field(default_factory=list)

    @property
    def active_steps(self) -> list[Step]:
        return [s for s in self.steps if not s.complete]

    @property
    def done_steps(self) -> list[Step]:
        return [s for s in self.steps if s.complete]


def _key(conds: str) -> str | None:
    m = re.search(r"slf\.q\.([a-z_]+) matches", conds) or re.search(r"@s\[tag=slf\.([a-z_]+)\]", conds)
    return m.group(1) if m else None


def quests(path: Path = LOG) -> list[Quest]:
    out: dict[str, Quest] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^execute (.+?) run tellraw @s (\[.+\])$", line)
        if not m:
            continue
        comp = json.loads(m.group(2))
        if len(comp) < 3 or not isinstance(comp[1], dict) or not comp[1].get("text", "").rstrip().endswith(":"):
            continue                                                   # not "<name>: <step>"
        key = _key(m.group(1))
        if key is None:
            continue
        name = comp[1]["text"].strip().rstrip(":")
        parts = [c if isinstance(c, dict) else {"text": c} for c in comp[2:]]
        complete = len(parts) == 1 and parts[0].get("text", "").strip() == "complete"
        q = out.setdefault(key, Quest(key, name, len(out) + 1))
        q.steps.append(Step(m.group(1), parts, complete))
    return list(out.values())


def plain(parts: list, score_as: str = "#") -> str:
    """The step as plain text, scores shown as score_as."""
    return "".join(score_as if "score" in p else p.get("text", "") for p in parts)

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.grand.grand import Grand


def issue_battle_retreat(self: Grand, battle, team):
    for unit in battle.all_team_ally[team]:
        unit.broken = True


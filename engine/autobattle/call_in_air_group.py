from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.autobattle.autobattle import AutoBattle


def call_in_air_group(self: AutoBattle, team: int, groups: (tuple, list, set)):
    for group_index in groups:
        group = self.all_team_state[team]["air_group"][group_index]
        group.air_enter_stage(1)
        self.all_team_state[team]["unit"].append(group)

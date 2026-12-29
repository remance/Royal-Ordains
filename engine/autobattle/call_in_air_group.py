from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.autobattle.autobattle import AutoBattle


def call_in_air_group(self: AutoBattle, team: int, groups: tuple | list | set):
    all_team_state = self.all_team_state
    for group_index in groups:
        group = all_team_state[team]["air_group"][group_index]
        group.delayed_enter_stage(1)
        self.all_team_state[team]["unit"].append(group)
        for enemy_team in all_team_state:
            if enemy_team != team:
                self.all_team_air_enemy_collision_grids[enemy_team][0][0].append(group)

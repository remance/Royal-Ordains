from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.autobattle.autobattle import AutoBattle

from engine.autounitgroup.autounitgroup import AirAutoUnitGroup


def create_auto_air_group(self: AutoBattle, character_id: str, team: int):
    # air group not add to unit in team state  until it is called
    number = self.character_list[character_id]["Arrive Per Call"]
    self.all_team_state[team]["deployed"] += number
    this_group = AirAutoUnitGroup(self, self.last_char_game_id, self.character_list[character_id] |
                               {"ID": character_id, "Team": team, "base_pos": (-10000, 0)})
    self.all_team_state[team]["air_group"].append(this_group)

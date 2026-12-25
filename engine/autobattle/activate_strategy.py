from __future__ import annotations

from uuid import uuid4
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.autobattle.autobattle import AutoBattle

from math import ceil, floor
from random import randint, uniform

from engine.constants import Default_Battle_Ground_Pos


def activate_strategy(self: AutoBattle, team: int, strategy_id: str, base_pos_x: int | float):
    stat = self.strategy_list[strategy_id]
    range_check = stat["Range"]
    stat_property = stat["Property"]
    commander = self.team_commander[team]
    team_state = self.all_team_state[team]
    if (team_state["strategy_resource"] > stat["Resource Cost"] and (
            not commander or not stat["Activate Range"] or
            abs(commander.base_pos[0] - base_pos_x) < stat["Activate Range"])):
        team_state["strategy_resource"] -= stat["Resource Cost"]
        tactical_map_ui = self.grand.tactical_map_ui
        if tactical_map_ui.auto_battle == self:
            self.grand.tactical_map_ui.warn_strategy(base_pos_x, strategy_id)

        this_strategy_cooldown = team_state["strategy_cooldown"][strategy_id]
        for index, value in enumerate(this_strategy_cooldown):
            if not value:  # replace cooldown 0 with strategy cooldown
                this_strategy_cooldown[index] = stat["Cooldown"]
                break
        if stat_property:
            if "weather" in stat_property:  # strategy that change weather
                self.current_weather.__init__(self, stat_property["weather"], randint(120, 250),
                                              randint(0, 2))

        if stat["Summon"]:
            if "chaos_summon" in stat_property:  # chaos summon enemy with neutral team
                team = 0
            for spawn_name, spawn_number in stat["Summon"].items():
                unit_id = uuid4()
                for _ in range(spawn_number):
                    start_x = base_pos_x
                    if "random_summon_pos" in stat_property:
                        # put summon to random pos
                        start_x = base_pos_x + uniform(-range_check, range_check)
                    if start_x < 0:
                        start_x = 0
                    elif start_x > self.base_stage_end:
                        start_x = self.base_stage_end
                    start_pos = (start_x, Default_Battle_Ground_Pos)

                    self.add_auto_character(team, self.character_list[spawn_name] |
                                            {"ID": spawn_name, "Team": team, "base_pos": start_pos, "unit_id": unit_id}, is_summon=True,
                                            specific_number=spawn_number)

        if stat["Damage Effects"]:
            multi_penalty = 1 / len(stat["Damage Effects"])  # to make thing simpler just add penalty for strategy that deal multiple effect
            low_offence = floor(stat["Offence"] * 0.5 * multi_penalty)
            offence = ceil(stat["Offence"] * multi_penalty)
            if "air" not in stat["AI Condition"]:
                for enemy_unit in self.all_team_ground_enemy_collision_grids[team][0][0]:
                    if abs(enemy_unit.base_pos[0] - base_pos_x) < range_check:
                        commander.cal_damage_and_loss(stat, enemy_unit, low_offence, offence)
            else:
                for enemy_unit in self.all_team_air_enemy_collision_grids[team][0][0]:
                    if abs(enemy_unit.base_pos[0] - base_pos_x) < range_check:
                        commander.cal_damage_and_loss(stat, enemy_unit, low_offence, offence)

            for effect_stat in stat["Damage Effects"]:
                effect_property = self.effect_list[effect_stat[0]]["Property"]
                if "summon" in effect_property:
                    spawn_name = effect_property["summon"]
                    start_x = base_pos_x
                    if start_x < 0:
                        start_x = 0
                    elif start_x > self.base_stage_end:
                        start_x = self.base_stage_end
                    start_pos = (start_x, Default_Battle_Ground_Pos)

                    self.add_auto_character(team, self.character_list[spawn_name] |
                                            {"ID": spawn_name, "Team": team, "base_pos": start_pos, "unit_id": uuid4()}, 
                                            is_summon=True, specific_number=1)

        if stat["Enemy Status"]:
            for enemy_unit in self.all_team_ground_enemy_collision_grids[team][0][0]:
                if abs(enemy_unit.base_pos[0] - base_pos_x) < range_check:
                    for effect in stat["Enemy Status"]:
                        enemy_unit.apply_status(effect)
            for enemy_unit in self.all_team_air_enemy_collision_grids[team][0][0]:
                if abs(enemy_unit.base_pos[0] - base_pos_x) < range_check:
                    for effect in stat["Enemy Status"]:
                        enemy_unit.apply_status(effect)

        if stat["Status"]:
            for ally in [key for key in self.all_team_ally[team] if abs(key.base_pos[0] - base_pos_x) < range_check]:
                for effect in stat["Status"]:
                    ally.apply_status(effect)
        return True

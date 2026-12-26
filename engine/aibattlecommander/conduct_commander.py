from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.battle.battle import AIBattleCommander

from random import uniform

from engine.character.ai_prepare import find_grid_range


def conduct_commander(self: AIBattleCommander):
    commander_character = self.commander_character
    commander_base_posx = commander_character.base_pos[0]
    enemy_commander_character = self.enemy_commander_character
    current_info = self.current_info

    # plan for commander, overall, strategy related
    victory_chance = self.own_team_state["supply_resource"]
    if current_info and current_info["available_strategy"] and self.clever > uniform(
            0, 120 - self.own_team_state["strategy_resource"]):
        for strategy in current_info["available_strategy"]:
            # shuffle strategy list so that
            strategy_stat = self.strategy_list[strategy]
            character_in_range = []
            strategy_range = strategy_stat["Range"]
            activate_range = strategy_stat["Activate Range"]
            if strategy in self.own_strategy_type["enemy"] or strategy in self.own_strategy_type["summon"]:
                if "density" in current_info:  # use density information
                    grid_range = find_grid_range(commander_base_posx, strategy_stat["Activate Range"] +
                                                 strategy_range, self.last_grid)
                    if "air" in strategy_stat["AI Condition"]:
                        character_in_range = [enemy.base_pos[0] for grid in grid_range for enemy in
                                              self.air_enemy_collision_grids[-1][grid] if
                                              not enemy.invisible and not enemy.no_target]
                    else:
                        character_in_range = [enemy.base_pos[0] for grid in grid_range for enemy in
                                              self.ground_enemy_collision_grids[-1][grid] if
                                              not enemy.invisible and not enemy.no_target]
                        if "enemy_commander_pos_x" in current_info:
                            # add more weight for enemy commander position into this list based on their health
                            weight = int((1 - current_info["enemy_commander_health"]) * 20)
                            character_in_range += [current_info["enemy_commander_pos_x"]] * weight
                else:  # use the closest enemy for strategy consideration
                    if commander_character.nearest_enemy:
                        if commander_character.nearest_enemy_distance <= strategy_stat["Activate Range"]:
                            character_in_range = [commander_character.nearest_enemy_pos[0]]

            if strategy in self.own_strategy_type["ally"]:
                if "density" in current_info:
                    grid_range = find_grid_range(commander_base_posx, strategy_stat["Activate Range"] +
                                                 strategy_stat["Range"], self.last_grid)
                    character_in_range += [ally.base_pos[0] for grid in grid_range for ally in
                                           self.ground_ally_collision_grids[-1][grid]]
                elif commander_character.nearest_ally:
                    character_in_range += [commander_character.nearest_ally_pos[0]]

            if "can_cure" in current_info and strategy in self.own_strategy_type["cure"]:
                # should already have density info with this info
                grid_range = find_grid_range(commander_base_posx, strategy_stat["Activate Range"] +
                                             strategy_stat["Range"], self.last_grid)
                character_in_range += [ally.base_pos[0] for grid in grid_range for ally in
                                       self.ground_ally_collision_grids[-1][grid] if ally in current_info["can_cure"]]

            if "can_clarity" in current_info and strategy in self.own_strategy_type["clarity"]:
                # should already have density info with this info
                grid_range = find_grid_range(commander_base_posx, strategy_stat["Activate Range"] +
                                             strategy_stat["Range"], self.last_grid)
                character_in_range += [ally.base_pos[0] for grid in grid_range for ally in
                                       self.ground_ally_collision_grids[-1][grid] if
                                       ally in current_info["can_clarity"]]
            character_in_range = [item for item in character_in_range if abs(commander_base_posx - item) <= activate_range + strategy_range]
            test = uniform(self.low_strategy_character_number_check,
                                                                   self.high_strategy_character_number_check)
            if len(character_in_range) >= strategy_range / test:
                # consider using strategy if possible number of characters is worth using based on range
                if strategy in self.own_strategy_type["summon"]:
                    self.activate_strategy(self.team, strategy, commander_base_posx)
                else:
                    character_in_range = sorted(character_in_range)
                    radius = strategy_stat["Range"]
                    best_pos = None
                    best_number = 0
                    for i, this_target in enumerate(character_in_range[:-1]):
                        # search for best position using character as center
                        if abs(this_target - commander_base_posx) < activate_range:
                            cover_number = 0
                            for x in character_in_range:
                                if abs(this_target - x) < radius:
                                    cover_number += 1
                            if cover_number > best_number:
                                best_number = cover_number
                                best_pos = this_target

                        if character_in_range[i + 1] != this_target:
                            if abs(this_target - commander_base_posx) < activate_range:
                                cover_number = 0
                                this_target = (this_target + character_in_range[i + 1]) / 2
                                for x in character_in_range:
                                    if abs(this_target - x) < radius:
                                        cover_number += 1
                                if cover_number > best_number:
                                    best_number = cover_number
                                    best_pos = this_target
                    if best_pos:
                        self.activate_strategy(self.team, strategy, best_pos)
                        break

            if "weather" in strategy_stat["Property"]:  # weather changing strategy
                if "weather" in current_info:
                    if (strategy_stat["Property"]["weather"] != self.current_weather.weather_type and
                            uniform(0, 100) > 80):
                        # no waste using strategy for weather that already the same
                        self.activate_strategy(self.team, strategy, commander_base_posx)
                        break
                else:
                    if uniform(0, 100) > 98:
                        # randomly use weather strategy
                        self.activate_strategy(self.team, strategy, commander_base_posx)
                        break

    safety_first = 10
    if current_info:  # clever 1
        safety_first = current_info["commander_health"] * 10

        if "total_power_comparison" in current_info:  # clever 2
            own_power_scale = current_info["total_power_comparison"]
            victory_chance += safety_first / own_power_scale + (self.battle.battle_time / 10)
            if "enemy_commander_health" in current_info:
                victory_chance += current_info["enemy_commander_health"]
                if "future_supply" in current_info:
                    ((self.own_team_state["supply_resource"] + self.current_info["future_supply"]) / sum(
                        self.current_info["enemy_supply"]))

            if "available_enemy_strategy" in current_info:
                for strategy in current_info["available_enemy_strategy"]:
                    strategy_stat = self.strategy_list[strategy]
                    if ((strategy_stat["Damage Effects"] or strategy_stat["Enemy Status"]) and abs(
                            commander_base_posx - current_info["enemy_commander_pos_x"]) <=
                            strategy_stat["Activate Range"] + strategy_stat["Range"]):
                        safety_first -= uniform(1, 2)
                        break

    commander_what_to_do = "aggressive"
    if self.defensive >= safety_first * 0.7:
        commander_what_to_do = "support"
        if self.defensive >= safety_first * 0.2:
            commander_what_to_do = "far_support"
            if self.defensive >= safety_first:
                commander_what_to_do = "observe"
    if commander_what_to_do == "observe":
        start_pos = commander_character.start_pos
        if abs(commander_base_posx - start_pos) > 200:
            commander_character.issue_commander_order(("move", commander_character.start_pos))
    elif commander_what_to_do == "aggressive":
        if enemy_commander_character and enemy_commander_character.alive:  # put attack on enemy commander
            commander_character.issue_commander_order(("attack", enemy_commander_character.base_pos[0]))
        else:  # put attack on enemy spawn point
            commander_character.issue_commander_order(("attack", self.enemy_team_state["start_pos"]))
    elif "support" in commander_what_to_do:
        # move to support from distance
        start_pos = commander_character.start_pos
        closest_enemy_distance_to_camp = 0
        closet_enemy_pos = 0
        if "closest_enemy_distance_to_camp" in current_info:
            closet_enemy_pos = current_info["closest_enemy_distance_to_camp"][0]
            closest_enemy_distance_to_camp = current_info["closest_enemy_distance_to_camp"][1]
        optimal_ai_commander_range = commander_character.optimal_ai_commander_range
        if closest_enemy_distance_to_camp < optimal_ai_commander_range:
            # enemy closer to camp, find position based on that instead
            if "far_" in commander_what_to_do:
                if abs(commander_base_posx - start_pos) > 200:
                    commander_character.issue_commander_order(("move", start_pos))
            else:
                commander_character.issue_commander_order(("attack", start_pos))
        else:
            # position based on optimal maximum range of commander
            move_type = "attack"
            move_distance = optimal_ai_commander_range / 2
            if "far_" in commander_what_to_do:
                move_type = "move"
                move_distance = optimal_ai_commander_range
            if closet_enemy_pos > start_pos:
                target = closet_enemy_pos - move_distance
            else:
                target = closet_enemy_pos + move_distance

            commander_character.issue_commander_order((move_type, target))

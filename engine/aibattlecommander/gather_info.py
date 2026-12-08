from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.battle.battle import AIBattleCommander

from operator import itemgetter
from random import sample

"""Battle commander AI act and plan depend on their personality stat
Cleverness 0 = does nothing
Cleverness 1 = add own commander, closest enemy position, strategy cooldown info
Cleverness 2 = add power scale, useful for retreat planning
Cleverness 3 = add density info, useful for strategy placement calculation
Cleverness 4 = add enemy commander position and health, useful for consider focus strategy on it for kill
Cleverness 5 = add supply consideration, useful for long term plan
Cleverness 6 = check for negative statuses of troops and self, useful for using strategy that can cure them
Cleverness 7 = add weather info, useful for choosing weather strategy
Cleverness 8 = add air group type info, useful for counter air
Cleverness 9 = add enemy strategy info, useful for distancing placement
"""


def clever0_gather_info(self: AIBattleCommander):
    pass


def clever1_gather_info(self: AIBattleCommander):
    return gather_info_basic(self)


def clever2_gather_info(self: AIBattleCommander):
    info_dict = clever1_gather_info(self)
    return info_dict | gather_info_enemy_air(self)


def clever3_gather_info(self: AIBattleCommander):
    info_dict = clever2_gather_info(self)
    return info_dict | gather_info_power(self)


def clever4_gather_info(self: AIBattleCommander):
    info_dict = clever3_gather_info(self)
    return info_dict | gather_info_density(self)


def clever5_gather_info(self: AIBattleCommander):
    info_dict = clever4_gather_info(self)
    return info_dict | gather_info_enemy_commander(self)


def clever6_gather_info(self: AIBattleCommander):
    info_dict = clever5_gather_info(self)
    return info_dict | gather_info_status(self)


def clever7_gather_info(self: AIBattleCommander):
    info_dict = clever6_gather_info(self)
    return info_dict | gather_info_weather(self)


def clever8_gather_info(self: AIBattleCommander):
    info_dict = clever7_gather_info(self)
    return info_dict | gather_info_enemy_strategy(self)


def clever9_gather_info(self: AIBattleCommander):
    info_dict = clever8_gather_info(self)
    return info_dict | gather_info_supply(self)


clever_gather_info_level = {0: clever0_gather_info, 1: clever1_gather_info, 2: clever2_gather_info,
                            3: clever3_gather_info, 4: clever4_gather_info, 5: clever5_gather_info,
                            6: clever6_gather_info, 7: clever7_gather_info, 8: clever8_gather_info,
                            9: clever9_gather_info, 10: clever8_gather_info}


def gather_info_basic(self: AIBattleCommander):  # clever 1
    """Gather basic information of their own commander
    Shuffle strategy list so available strategies are given random priority to be used"""
    start_pos = self.commander_character.start_pos
    strategy_list = [strategy for strategy in self.own_strategy if
                     not min(self.own_team_state["strategy_cooldown"][strategy]) and
                     self.strategy_list[strategy]["Resource Cost"] <= self.own_team_state["strategy_resource"]]
    info = {"commander_health": self.commander_character.health / self.commander_character.base_health,
            "available_strategy": sample(strategy_list, len(strategy_list)),
            }

    if self.battle.all_team_enemy[self.team]:
        near_camp_enemy = sorted({enemy.base_pos[0]: abs(start_pos - enemy.base_pos[0]) for enemy in
                                  self.battle.all_team_enemy[self.team]}.items(), key=itemgetter(1))
        info["closest_enemy_distance_to_camp"] = near_camp_enemy[0]

    if self.air_group:
        info["own_air_group"] = check_air_group(self)
    return info


def gather_info_enemy_air(self: AIBattleCommander):  # clever 2
    air_group = check_air_group(self, enemy_team=True)
    if air_group:
        return {"enemy_air_group": air_group}
    return {}


def gather_info_power(self: AIBattleCommander):  # clever 3
    # battle_scale = self.battle.battle_scale[self.team] / sum(self.battle.battle_scale)

    # offence_power_comparison = [1, 1]
    # defence_power_comparison = [1, 1]
    # range_power_comparison = [1, 1]
    total_power_comparison = [1, 1]
    # total_enemy = 0

    if self.enemy_commander_character and self.enemy_commander_character.alive:
        # offence_power_comparison[1] += self.enemy_commander.total_offence_power_score
        # defence_power_comparison[1] += self.enemy_commander.total_defence_power_score
        # range_power_comparison[1] += self.enemy_commander.total_range_power_score
        total_power_comparison[1] += self.enemy_commander_character.total_power_score

    if self.commander_character and self.commander_character.alive:
        # offence_power_comparison[0] += self.commander.total_offence_power_score
        # defence_power_comparison[1] += self.commander.total_defence_power_score
        # range_power_comparison[0] += self.commander.total_range_power_score
        total_power_comparison[0] += self.commander_character.total_power_score

    # offence_power_comparison = offence_power_comparison[0] / offence_power_comparison[1]
    # defence_power_comparison = defence_power_comparison[0] / defence_power_comparison[1]
    # range_power_comparison = range_power_comparison[0] / range_power_comparison[1]

    # "melee_power_comparison": offence_power_comparison,
    # "defence_power_comparison": defence_power_comparison,
    # "range_power_comparison": range_power_comparison,

    return {"total_power_comparison": total_power_comparison[0] / total_power_comparison[1] * 100}


def gather_info_density(self: AIBattleCommander):  # clever 4
    # enemy_ground_density = [len(value) for value in self.ground_enemy_collision_grids[-1]]
    # enemy_air_density = [len(value) for value in self.air_enemy_collision_grids]
    #
    # # below roughly work only with 2 teams, will also count team 0 neutral as ally = enemy of enemy
    # own_density = [len(value) for value in self.ground_ally_collision_grids[-1]]
    # own_density = [value + len(self.air_ally_collision_grids[key]) for key, value in enumerate(own_density)]
    # both_density = [value + own_density[key] for key, value in enumerate(enemy_ground_density)]
    # both_density = [value + enemy_air_density[key] for key, value in enumerate(both_density)]

    # density check is done in conduct_commander instead
    return {"density": True}


def gather_info_enemy_commander(self: AIBattleCommander):  # clever 5
    if self.enemy_commander_character.alive:
        return {"enemy_commander_pos_x": self.enemy_commander_character.base_pos[0],
                "enemy_commander_health": self.enemy_commander_character.health / self.enemy_commander_character.base_health}
    return {"enemy_commander_pos_x": 100000000000000,
            "enemy_commander_health": 0}


def gather_info_status(self: AIBattleCommander):  # clever 6
    can_cure = []
    can_clarity = []
    if self.has_cure_strategy and self.has_clarity_strategy:
        for ally in self.battle.all_team_ally[self.team]:
            for status in ally.status_duration:
                if status in self.can_cure_status_list and self.has_cure_strategy:
                    can_cure.append(ally)
                if status in self.can_clarity_status_list and self.has_clarity_strategy:
                    can_clarity.append(ally)

    return {"can_cure": can_cure, "can_clarity": can_clarity}


def gather_info_supply(self: AIBattleCommander):  # clever 7
    return {"future_supply": self.own_team_state["supply_reserve"],
            "enemy_supply": (self.enemy_team_state["supply_resource"], self.enemy_team_state["supply_reserve"])}


def gather_info_weather(self: AIBattleCommander):  # clever 8
    return {"weather": self.battle.current_weather.weather_type}


def gather_info_enemy_strategy(self: AIBattleCommander):  # clever 9
    return {"available_enemy_strategy": [strategy for strategy in self.enemy_strategy if
                                         not min(self.enemy_team_state["strategy_cooldown"][strategy]) and
                                         self.strategy_list[strategy]["Resource Cost"] <=
                                         self.enemy_team_state["strategy_resource"]]}


def check_air_group(self: AIBattleCommander, enemy_team: bool = False):
    air_group = {True: {"interceptor": {}, "fighter": {}, "bomber": {}},
                 False: {"interceptor": {}, "fighter": {}, "bomber": {}}}

    if not enemy_team:
        team_state = self.own_team_state
    else:
        team_state = self.enemy_team_state
    for index, group in enumerate(team_state["air_group"]):
        if group:
            if type(group) is list:
                air_group[group[0].active][group[0].ai_behaviour] = {
                    index: (len(group), sum([character.power_score for character in group]), group)}
            else:  # auto air unit group for auto battle
                air_group[group.active][group.ai_behaviour] = {
                    index: (len(group), len(group) * group.power, group)}
    air_group[True]["interceptor"]["power"] = sum([value[1] for value in air_group[True]["interceptor"].values()] +
                                                  [value[1] for value in air_group[True]["fighter"].values()])
    return air_group

# def gather_info_reinforcement(self):  # clever
#     return {"enemy_reinforcement": self.enemy_team_stat["leader_call_list"] + self.enemy_team_stat["troop_call_list"]}
#


# def gather_info_enemy_type_density(self):  # clever 10
#     enemy_ground_type_density = {key: [character for character in value] for key, value in
#                                  self.battle.all_team_ground_enemy_collision_grids[self.team].items()}
#     for key, value in enemy_ground_type_density.items():
#         melee = [character for character in value if character.ai_behaviour == "melee"]
#         enemy_ground_type_density[key] = [melee, tuple(set(value).difference(melee))]
#     return {"enemy_ground_type_density": enemy_ground_type_density}

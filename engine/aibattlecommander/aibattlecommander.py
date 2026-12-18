from random import uniform
from types import MethodType

from engine.aibattlecommander.change_strategy import change_strategy
from engine.aibattlecommander.conduct_commander import conduct_commander
from engine.aibattlecommander.conduct_troop_call import conduct_troop_call
from engine.aibattlecommander.gather_info import clever_gather_info_level
from engine.aibattlecommander.reset_commander_variables import reset_commander_variables
from engine.utils.common import clean_object


class AIBattleCommander:
    """AI action depend on their personality stat where:
    aggressiveness determine their combat tactic,
    cleverness determine what and how they think on gathered information,
    swiftness determine how fast they can act on the given information
    """
    change_strategy = change_strategy
    conduct_troop_call = conduct_troop_call
    conduct_commander = conduct_commander
    reset_commander_variables = reset_commander_variables

    def __init__(self, battle, team, can_retreat: bool = True, auto_battle_commander: bool = True):
        self.battle = battle
        self.team = team
        if auto_battle_commander:
            self.low_strategy_character_number_check = 2000
            self.high_strategy_character_number_check = 6000
        else:
            self.low_strategy_character_number_check = 50
            self.high_strategy_character_number_check = 200
        self.enemy_team = 1
        if self.team == 1:
            self.enemy_team = 2
        self.can_retreat = can_retreat
        self.call_reinforcement_to_battle = battle.call_reinforcement_to_battle
        self.call_in_air_group = battle.call_in_air_group
        self.current_weather = battle.current_weather
        self.activate_strategy = battle.activate_strategy
        self.character_list = battle.character_list
        self.commander_character = battle.team_commander[team]
        self.enemy_commander_character = battle.team_commander[self.enemy_team]
        self.own_team_state = battle.all_team_state[team]
        self.enemy_team_state = battle.all_team_state[self.enemy_team]
        self.enemy_strategy = ()
        self.own_strategy_type = {"weather": set(), "ally": set(), "enemy": set(), "summon": set(),
                                  "cure": set(), "clarity": set()}
        self.has_cure_strategy = False
        self.has_clarity_strategy = False

        self.ground_enemy_collision_grids = battle.all_team_ground_enemy_collision_grids[self.team]
        self.air_enemy_collision_grids = battle.all_team_air_enemy_collision_grids[self.team]

        self.ground_ally_collision_grids = battle.all_team_ground_enemy_collision_grids[self.enemy_team]
        self.air_ally_collision_grids = battle.all_team_air_enemy_collision_grids[self.enemy_team]
        self.can_cure_status_list = battle.can_cure_status_list
        self.can_clarity_status_list = battle.can_clarity_status_list
        self.strategy_list = battle.strategy_list
        self.last_grid = battle.last_grid

        self.aggressive = 0  # determine how aggressive the AI commander is
        self.defensive = 0
        self.clever = 0  # determine how precise AI act
        self.swift = 0  # determine how often and many actions AI can take
        self.commander_attack_melee_prefer = 1
        self.commander_defend_melee_prefer = 1
        self.commander_attack_cavalry_prefer = 1
        self.commander_defend_cavalry_prefer = 1
        self.commander_attack_range_prefer = 1
        self.commander_defend_range_prefer = 1
        self.commander_air_prefer = 1
        self.commander_leader_prefer = 1
        self.rush_plan_score = 0
        if self.commander_character:
            commander_stat = self.character_list[self.commander_character.char_id]
            self.aggressive = commander_stat["Commander AI Aggressiveness"]
            self.defensive = 10 - self.aggressive
            self.clever = commander_stat["Commander AI Cleverness"]
            self.swift = commander_stat["Commander AI Swiftness"]
            self.commander_attack_melee_prefer = commander_stat["Commander Melee Like"] * self.aggressive
            self.commander_defend_melee_prefer = commander_stat["Commander Melee Like"] * self.defensive
            self.commander_attack_cavalry_prefer = commander_stat["Commander Cavalry Like"] * self.aggressive
            self.commander_defend_cavalry_prefer = commander_stat["Commander Cavalry Like"] * self.defensive
            self.commander_attack_range_prefer = commander_stat["Commander Range Like"] * self.aggressive
            self.commander_defend_range_prefer = commander_stat["Commander Range Like"] * self.defensive
            self.commander_air_prefer = commander_stat["Commander Air Like"]
            self.commander_leader_prefer = commander_stat["Commander Leader Like"]

        self.act_timer = 0
        self.act_time = 0
        self.think_time = 0
        self.think_timer = 0
        self.current_info = {}
        self.recommended_troop_call_plan_score = {}

        self.gather_info = MethodType(clever_gather_info_level[self.clever], self)

        if self.clever:
            self.lower_think_time = 5 / self.clever
            self.higher_think_time = 10 / self.clever
            self.think_time = uniform(self.lower_think_time, self.higher_think_time)
            self.think_timer = self.think_time
        if self.swift:  # 0 swiftness will do nothing
            self.lower_act_time = 1 / self.swift
            self.higher_act_time = 30 / self.swift
            self.act_time = uniform(self.lower_act_time, self.higher_act_time)

        self.air_group = ()
        self.own_strategy = ()
        self.reinforcement = ()
        self.enemy_reinforcement = ()
        self.start_pos = 0
        if self.own_team_state:
            # print(self.own_team_state["air_group"])
            self.air_group = self.own_team_state["air_group"]
            self.own_strategy = tuple(self.own_team_state["strategy_cooldown"].keys())
            self.reinforcement = self.own_team_state["later_reinforcement"]
            self.enemy_reinforcement = self.enemy_team_state["later_reinforcement"]
            self.start_pos = self.own_team_state["start_pos"]

            self.change_strategy()

    def update(self, dt):
        if self.commander_character.alive and not self.commander_character.broken:
            self.think_timer += dt
            if self.think_timer >= self.think_time:
                self.think_timer -= self.think_time
                self.reset_commander_variables()
                self.current_info = self.gather_info()
                self.think_time = uniform(self.lower_think_time, self.higher_think_time)
                self.conduct_troop_call()

            self.act_timer += dt
            if self.act_timer >= self.act_time:
                self.act_timer -= self.act_time
                self.act_time = uniform(self.lower_act_time, self.higher_act_time)
                self.conduct_commander()

    def kill(self): pass  # does nothing when kill via end battle

    def clear(self):
        clean_object(self)

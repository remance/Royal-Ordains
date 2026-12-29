from __future__ import annotations

from copy import deepcopy
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.autobattle.autobattle import AutoBattle

from types import MethodType

from pygame import Vector2
from pygame.sprite import Sprite

from engine.autounitgroup.ai_combat import auto_ai_combat_dict, perform_moveset, find_sub_character_move_to_attack
from engine.autounitgroup.ai_logic import auto_ai_logic
from engine.autounitgroup.ai_move import auto_move_to_target_order, auto_ai_move_dict, auto_move_away_from_enemy
from engine.autounitgroup.ai_retreat import auto_ai_retreat_dict
from engine.character.ai_prepare import get_near_enemy
from engine.character.ai_combat import check_ai_condition
from engine.character.apply_status import apply_status
from engine.character.health_resource_logic import health_resource_logic, air_health_resource_logic
from engine.autounitgroup.ai_prepare import auto_ai_prepare_dict
from engine.autounitgroup.cal_damage_and_loss import cal_damage_and_loss
from engine.autounitgroup.character_die import character_die
from engine.autounitgroup.group_die import group_die, air_group_die
from engine.autounitgroup.remove_from_battle import remove_from_battle
from engine.character.character import BaseCharacter
from engine.character.enter_stage import enter_stage, battle_character_enter_stage, delayed_enter_stage
from engine.utils.common import empty_method
from engine.constants import Battle_Second_In_Round


class AutoUnitGroup(Sprite, BaseCharacter):
    ai_logic = auto_ai_logic
    apply_status = apply_status
    battle_character_enter_stage = battle_character_enter_stage
    cal_damage_and_loss = cal_damage_and_loss
    character_die = character_die
    check_ai_condition = check_ai_condition
    delayed_enter_stage = delayed_enter_stage
    enter_stage = enter_stage
    health_resource_logic = health_resource_logic
    group_die = group_die
    pick_animation = empty_method
    move_away_from_enemy = auto_move_away_from_enemy
    move_to_target_order = auto_move_to_target_order
    remove_from_battle = remove_from_battle
    reset_sprite = empty_method
    perform_moveset = perform_moveset
    find_sub_character_move_to_attack = find_sub_character_move_to_attack
    get_near_enemy = get_near_enemy

    # static variable
    sprite_width = 0  # auto unit has no sprite width for collision or distance check

    def __init__(self, auto_battle: AutoBattle, game_id: int, character_data: dict, is_commander: bool = False, is_summon: bool = False,
                 load_current_state: None | dict = None, specific_number: int = 0):
        """This represent a group or swarm of one unit call in battle to reduce the workload of individual calculation,
        for example entire group receive status rather than individual and perform action together per round"""
        Sprite.__init__(self)
        BaseCharacter.__init__(self, game_id, character_data, is_commander, is_summon)
        self.battle = auto_battle

        self.animation_load_index = auto_battle.animation_load_index["character_animation_effect"][self.char_id]

        self.sub_animation_load_index = {}
        self.sub_moveset = {}
        if character_data["Sub Characters"]:
            for sub_character in character_data["Sub Characters"]:
                sub_character_id = sub_character[0]
                sub_character_data = self.character_list[sub_character_id]
                self.sub_animation_load_index[sub_character_id] = auto_battle.animation_load_index[
                    "character_animation_effect"][sub_character_id]
                sub_character_data_moveset = sub_character_data["Move"]
                for index, move in enumerate(sub_character_data_moveset):
                    self.sub_moveset[move + str(index)] = sub_character_data_moveset[move]

                # add subchar stat to main character with 20% modifier
                self.offence += sub_character_data["Offence"]
                self.defence += sub_character_data["Defence"]
                self.base_resource += 20  # (100 * 0.2)
                self.base_resource_regen += 0.2

        self.team = character_data["Team"]
        self.enemy_team = 1
        if self.team == 1:
            self.enemy_team = 2

        self.own_team_state = auto_battle.all_team_state[self.team]
        self.start_pos = self.own_team_state["start_pos"]
        self.enemy_start_pos = auto_battle.all_team_state[self.enemy_team]["start_pos"]

        if not self.start_pos:
            self.retreat_pos = -10000
        else:
            self.retreat_pos = self.start_pos * 2

        self.base_stage_end = auto_battle.base_stage_end

        self.nearest_enemy = None
        self.nearest_enemy_distance = None
        self.nearest_enemy_pos = None
        self.furthest_enemy = None
        self.furthest_enemy_distance = None
        self.furthest_enemy_pos = None
        self.nearest_ally = None
        self.nearest_ally_pos = None
        self.nearest_ally_distance = None

        if self.ai_behaviour in auto_ai_prepare_dict:
            self.ai_prepare = MethodType(auto_ai_prepare_dict[self.ai_behaviour], self)
        else:
            self.ai_prepare = MethodType(auto_ai_prepare_dict["default"], self)

        self.all_team_enemy = auto_battle.all_team_enemy
        self.all_ground_enemy = auto_battle.all_team_ground_enemy_collision_grids[self.team][0][0]
        self.all_air_enemy = auto_battle.all_team_air_enemy_collision_grids[self.team][0][0]
        self.ally_list = auto_battle.all_team_ally[self.team]
        self.near_ally = []
        self.near_enemy = []

        self.movesets = character_data["Move"]
        self.die_moveset = character_data["Die Move"]

        self.timer = Battle_Second_In_Round

        self.ai_min_attack_range = character_data["ai_min_attack_range"]
        self.ai_max_attack_range = character_data["ai_max_attack_range"]
        self.max_enemy_range_check = character_data["max_enemy_range_check"]
        self.ai_skirmish_range = character_data["ai_skirmish_range"]
        self.min_resource_move = character_data["min_resource_move"]
        self.ai_min_effect_range = character_data["ai_min_effect_range"]
        self.ai_enemy_max_effect_range = character_data["ai_enemy_max_effect_range"]
        self.ai_ally_max_effect_range = character_data["ai_ally_max_effect_range"]

        self.ai_move = MethodType(auto_ai_move_dict["default"], self)
        if self.is_commander:  # commander use behaviour that move based on player/ ai commander order
            self.ai_move = MethodType(auto_ai_move_dict["commander"], self)
        elif self.ai_behaviour in auto_ai_move_dict:
            self.ai_move = MethodType(auto_ai_move_dict[self.ai_behaviour], self)

        self.ai_retreat = MethodType(auto_ai_retreat_dict["default"], self)
        if self.ai_behaviour in auto_ai_retreat_dict:
            self.ai_retreat = MethodType(auto_ai_retreat_dict[self.ai_behaviour], self)

        self.ai_combat = MethodType(auto_ai_combat_dict["default"], self)
        if self.is_commander:
            self.ai_combat = MethodType(auto_ai_combat_dict["leader"], self)
        elif self.ai_behaviour in auto_ai_combat_dict:
            self.ai_combat = MethodType(auto_ai_combat_dict[self.ai_behaviour], self)

        if not load_current_state:
            self.active = False
            self.base_pos = Vector2(character_data["base_pos"])
            self.resource = self.base_resource
            self.sub_moveset_cooldown = {}
            if not specific_number:
                specific_number = character_data["Arrive Per Call"]
            if not is_summon:
                self.group_character = [{"health": self.health, "group_pos": index * character_data["Respond Time"] * 200}
                                        for index, unit in enumerate(range(specific_number))]
            else:
                self.group_character = [{"health": self.health, "group_pos": 0}]
            
        else:  # assign value from loaded state to variable
            self.from_dict(load_current_state)
            self.status_update(specific_dt=0)
        
        self.direction = "right"
        if self.base_pos[0] > self.base_stage_end / 2:
            self.direction = "left"
        
        self.total_power_score = 0
        max_ai_commander_range = self.ai_max_attack_range
        for strategy in self.own_team_state["strategy_cooldown"]:
            strategy_stat = auto_battle.strategy_list[strategy]
            if strategy_stat["Activate Range"] > max_ai_commander_range:
                max_ai_commander_range = strategy_stat["Activate Range"]
        self.optimal_ai_commander_range = max_ai_commander_range * 0.75

        if self.character_type == "ground" or self.active:
            self.battle_character_enter_stage()

            
        for team in auto_battle.all_team_enemy:
            if team != self.team and not self.no_target:
                if self.character_type == "ground":
                    auto_battle.all_team_ground_enemy_collision_grids[team][0][0].append(self)
                elif self.active:
                    auto_battle.all_team_air_enemy_collision_grids[team][0][0].append(self)
                    
        if character_data["ID"] in auto_battle.character_portraits:
            self.icon = auto_battle.character_portraits[character_data["ID"]]["small"]
            self.command_icon = auto_battle.character_portraits[character_data["ID"]]["mini"]["right"]

    def to_dict(self) -> dict:
        base_pos = tuple(self.base_pos)
        return {"game_id": self.game_id, "group_character": self.group_character, "direction": self.direction,
                "resource": self.resource, "status_duration": self.status_duration,
                "moveset_cooldown": self.moveset_cooldown, "submoveset_cooldown": self.sub_moveset_cooldown, 
                "commander_order": self.commander_order,
                "POS": base_pos, "base_pos": base_pos, "active": self.active,
                }
        
    def character_to_dict(self, character_state_dict) -> dict:
        group_pos = character_state_dict["group_pos"]
        if self.direction == "right":
            group_pos = -group_pos
        return {"unit_id": self.game_id,
                "health": character_state_dict["health"], "direction": self.direction,
                "resource": self.resource, "status_duration": self.status_duration,
                "moveset_cooldown": self.moveset_cooldown, "submoveset_cooldown": self.sub_moveset_cooldown, 
                "commander_order": self.commander_order,
                "POS": (self.base_pos[0] + group_pos, self.base_pos[1]), 
                "active": self.active,}

    def from_dict(self, load_current_state: dict):
        self.group_character = load_current_state["group_character"]
        self.direction = load_current_state["direction"]
        self.resource = load_current_state["resource"]
        self.status_duration = load_current_state["status_duration"]
        self.moveset_cooldown = load_current_state["moveset_cooldown"]
        self.sub_moveset_cooldown = load_current_state["sub_moveset_cooldown"]
        self.commander_order = load_current_state["commander_order"]
        self.base_pos = Vector2(load_current_state["base_pos"])
        self.active = load_current_state["active"]

class AirAutoUnitGroup(AutoUnitGroup):
    health_resource_logic = air_health_resource_logic
    group_die = air_group_die

    def __init__(self, battle: AutoBattle, game_id: int, character_data: dict,
                 load_current_state: None | dict = None, specific_number: int = 0):
        AutoUnitGroup.__init__(self, battle, game_id, character_data, load_current_state=load_current_state,
                               specific_number=specific_number)
        self.enter_delay = 0

    def __len__(self):
        return len(self.group_character)

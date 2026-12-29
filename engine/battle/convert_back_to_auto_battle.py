from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.battle.battle import Battle


from random import choice

from engine.autounitgroup.autounitgroup import AutoUnitGroup, AirAutoUnitGroup
from engine.character.character import NonCombatCharacter
from engine.constants import Phase_In_Turn


def convert_back_to_auto_battle(self: Battle, return_state):
    self.auto_battle.in_manual = False 
    self.grand.current_campaign_state["player_manual_battle_delay"] = Phase_In_Turn
    if not return_state:  # player leave while battle still ongoing
        for team, team_state in self.all_team_state.items():
            # remove all previous unit before enter manual battle
            for unit in tuple(team_state["unit"]):
                unit.remove_from_battle()
            
            if team in self.awaiting_armies:
                for army in self.awaiting_armies[team]:  # add awaiting armies to battle without waiting for sprite load
                    if self.add_active_leader(team_state, army) and not strategy_change:
                        strategy_change = True
                    
                    self.auto_battle.add_new_reinforcement_army_to_team_state(team_state, army)
            team_state["air_group"].clear()
            
        exist_unit_id = {team: {"ground": {}, "air": {}} for team in range(3)}
        for character in self.all_battle_characters:
            if not character.is_sub_character and type(character) is not NonCombatCharacter:  # exclude sub characters and non combat
                unit_id = character.unit_id
                team = character.team
                
                if character.is_commander:
                    commander_unit = self.all_team_state[team]["commander_unit"]
                    character_data = self.character_list[character.char_id] | character.to_dict()
                    character_data["group_character"] = [{"health": character_data["health"], "group_pos": 0}]
                    commander_unit.__init__(self.auto_battle, 
                                            commander_unit.game_id, character_data, is_commander=True, 
                                            load_current_state=character_data)
                    self.auto_battle.all_team_enemy[team].add(commander_unit)
                else:
                    if unit_id not in exist_unit_id[team][character.character_type]:
                        exist_unit_id[team][character.character_type][unit_id] = []
                    exist_unit_id[team][character.character_type][unit_id].append(character.to_dict())
        
        # recreate autounit based on average stat of character in it
        for team, team_unit_state in exist_unit_id.items():
            for unit_type, unit_type_state in team_unit_state.items():
                for unit_id, unit_state in unit_type_state.items():
                    main_character_data = self.character_list[unit_state[0]["char_id"]] | choice(unit_state)  # just randomly pick 1 character as main one to use stat
                    
                    unit_state_data  = {
                        "game_id": unit_id, "group_character": 
                            [{"health": character_data["health"], "group_pos": index * main_character_data["Respond Time"] * 200} for 
                             index, character_data in enumerate(unit_state)],
                        
                        "health": main_character_data["health"],
                        "resource": main_character_data["resource"], 
                        "status_duration": main_character_data["status_duration"],
                        "moveset_cooldown": main_character_data["moveset_cooldown"], 
                        "sub_moveset_cooldown": {}, 
                        "commander_order": main_character_data["commander_order"],
                        "base_pos": main_character_data["base_pos"], 
                        "active": main_character_data["active"]}
                    
                    if unit_type == "ground":
                        unit = AutoUnitGroup(self.auto_battle, unit_id, main_character_data, load_current_state=unit_state_data)
                    else:
                        unit = AirAutoUnitGroup(self.auto_battle, unit_id, main_character_data, load_current_state=unit_state_data)
                        team_state["air_group"].append(unit)
                        
                    if unit.active:
                        self.auto_battle.all_team_enemy[team].add(unit)
                        self.all_team_state[team]["unit"].append(unit)
                    
        self.auto_battle.battle_ai_commander1.change_strategy()
        self.auto_battle.battle_ai_commander2.change_strategy()
    else:
        for team, team_state in self.all_team_state.items():
            # remove all previous unit before enter manual battle
            for unit in tuple(team_state["unit"]):
                unit.remove_from_battle()
            team_state["air_group"].clear()
            
        self.auto_battle.end_battle(self.winning_team, distribute_supply=False)
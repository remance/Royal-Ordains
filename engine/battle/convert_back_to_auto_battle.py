from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.battle.battle import Battle


from random import choice

from engine.autounitgroup.autounitgroup import AutoUnitGroup, AirAutoUnitGroup
from engine.character.character import Character
from engine.constants import Phase_In_Turn


def convert_back_to_auto_battle(self: Battle, return_state):
    auto_battle = self.auto_battle
    auto_battle.in_manual = False 
    self.grand.current_campaign_state["player_manual_battle_delay"] = Phase_In_Turn
    
    # all exist damage effects deal damage right away to prevent player abuse
    effect_update_dt = 30
    while effect_update_dt and len(self.battle_effect_updater):  # update all effects for 30 seconds or until no effect left
        for effect in self.battle_effect_updater:
            print(effect.effect_name, effect.base_pos)
            effect.update(0.1)
        effect_update_dt -= 0.1
    
    for team, team_state in self.all_team_state.items():
        # remove all previous unit before enter manual battle
        for unit in tuple(team_state["unit"]):
            unit.remove_from_battle()
        team_state["air_group"].clear()
    
    if not return_state:  # player leave while battle still ongoing
        for team, team_state in self.all_team_state.items():
            # remove all previous unit before enter manual battle

            if team in self.awaiting_armies:
                for army in self.awaiting_armies[team]:  # add awaiting armies to battle without waiting for sprite load
                    if self.add_active_leader(team_state, army) and not strategy_change:
                        strategy_change = True
                    auto_battle.add_new_reinforcement_army_to_team_state(team_state, army)
            
        exist_unit_id = {team: {"ground": {}, "air": {}} for team in range(3)}
        for character in self.all_battle_characters:
            if not character.is_sub_character and type(character) is not Character:  # exclude sub characters and non combat
                unit_id = character.unit_id
                team = character.team
                
                if character.is_commander:
                    commander_unit = self.all_team_state[team]["commander_unit"]
                    old_game_id = commander_unit.game_id
                    character_data = self.character_list[character.char_id] | character.to_dict()
                    character_data["group_character"] = [{"health": character_data["health"], "group_pos": 0}]
                    commander_unit.remove_from_battle()  # remove old unit from battle first
                    auto_battle.create_commander_auto_unit(team, old_game_id, character_data, load_current_state=character_data)
                else:  # collect list of characters belonging to same unit to create later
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
                        "direction": main_character_data["direction"],
                        "health": main_character_data["health"],
                        "resource": main_character_data["resource"], 
                        "status_duration": main_character_data["status_duration"],
                        "moveset_cooldown": main_character_data["moveset_cooldown"], 
                        "sub_moveset_cooldown": {}, 
                        "commander_order": main_character_data["commander_order"],
                        "base_pos": main_character_data["base_pos"], 
                        "active": main_character_data["active"]}
                    
                    if unit_type == "ground":
                        auto_battle.create_auto_unit(team, unit_id, main_character_data, 
                                                     is_summon=main_character_data["is_summon"], 
                                                     specific_number=None, load_current_state=unit_state_data)
                    else:
                        unit = AirAutoUnitGroup(auto_battle, unit_id, main_character_data, 
                                                load_current_state=unit_state_data)
                        self.all_team_state[team]["air_group"].append(unit)
                        if unit.active:
                            self.all_team_state[team]["unit"].append(unit)
                            
        auto_battle.battle_ai_commander1.change_strategy()
        auto_battle.battle_ai_commander2.change_strategy()
    else:            
        auto_battle.end_battle(self.winning_team, distribute_supply=False)
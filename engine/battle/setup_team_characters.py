from __future__ import annotations

from engine.character.character import AirCombatCharacter
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.battle.battle import Battle

from engine.character.character import NonCombatCharacter, CombatCharacter, CommanderCombatCharacter
from engine.constants import Default_Battle_Ground_Pos, Default_Battle_Float_Pos, Default_Battle_Air_Pos, \
    Team_Start_x_Distance


def setup_team_characters(self: Battle, stage_data: dict):
    """Setup all characters at the start of battle, not used for character spawn during battle"""
    for team, team_state in self.all_team_state.items():
        if "unit" in team_state:  # start from auto battle
            # only auto battle has unit key in team state
            commander_unit = team_state["commander_unit"]
            if commander_unit:
                data = commander_unit.character_to_dict(commander_unit.group_character[0])
                
                data["Team"] = team
                add_battle_char = CommanderCombatCharacter(self.last_char_game_id, data | self.character_list[commander_unit.char_id], 
                                                           load_current_state=data)
                add_battle_char.enter_stage()
                commander_char = add_battle_char
                self.team_commander[team] = commander_char
                if team == self.player_team:
                    self.player_commander = commander_char
                    self.character_command_indicator.setup(add_battle_char)

                self.last_char_game_id += 1
                
            for unit in team_state["unit"]:
                if unit.character_type == "ground":
                    for character in unit.group_character:
                        data = unit.character_to_dict(character)
                        data["Team"] = team
                        add_battle_char = CombatCharacter(self.last_char_game_id, data | self.character_list[unit.char_id],
                                                        load_current_state=data)
                        add_battle_char.enter_stage()
                        self.last_char_game_id += 1
            
            team_state_air_group = self.all_team_state[team]["air_group"]
            for index, unit in enumerate(team_state_air_group):
                air_group = []
                team_state_air_group[index] = air_group
                for character in unit.group_character:
                    data = unit.character_to_dict(character)
                    data["Team"] = team
                    add_battle_char = AirCombatCharacter(self.last_char_game_id, data | self.character_list[unit.char_id],
                                                    load_current_state=data)
                    air_group.append(add_battle_char)
                    add_battle_char.enter_stage()
                    self.last_char_game_id += 1
            
        elif team_state["main_army"]:  # start from custom battle
            data = {}
            if self.all_team_state[team]["start_pos"] == 0:
                start_x = Team_Start_x_Distance
            else:
                start_x = self.base_stage_end - Team_Start_x_Distance
            data["Team"] = team
            if "POS" not in data:
                data["POS"] = (start_x, Default_Battle_Ground_Pos)

            add_battle_char = CommanderCombatCharacter(self.last_char_game_id,
                                                       data | self.character_list[team_state["main_army"].commander_id])
            add_battle_char.enter_stage()
            commander_char = add_battle_char
            self.team_commander[team] = commander_char
            if team == self.player_team:
                self.player_commander = commander_char
                self.character_command_indicator.setup(add_battle_char)

            self.last_char_game_id += 1
            for air_group in team_state["main_army"].army_followers["air"]:
                if air_group and air_group[1]:
                    self.create_air_group(air_group[0], team)

    for data in stage_data["character"]:
        if not data["Arrive Condition"]:  # neutral character with arrive condition got added via check_reinforcement
            add_neutral_stage_character(self, data)


def add_neutral_stage_character(self, input_data):
    data = input_data.copy()
    character_data = self.character_list[data["ID"]]
    if "fly" in character_data["Property"]:
        data["POS"] = (data["POS"], Default_Battle_Air_Pos)
        data["Ground Y POS"] = Default_Battle_Air_Pos
    elif "float" in character_data["Property"]:
        data["POS"] = (data["POS"], Default_Battle_Float_Pos)
        data["Ground Y POS"] = Default_Battle_Float_Pos
    else:
        data["POS"] = (data["POS"], Default_Battle_Ground_Pos)
    if "no_battle" in data["Stage Property"] or "no_battle" in character_data["Property"]:
        add_battle_char = NonCombatCharacter(self.last_char_game_id,
                                             data | self.character_list[data["ID"]])
        add_battle_char.enter_stage()
        self.last_char_game_id += 1
    else:
        add_battle_char = CombatCharacter(self.last_char_game_id, data | self.character_list[data["ID"]])
        add_battle_char.enter_stage()
        self.last_char_game_id += 1

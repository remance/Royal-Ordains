from engine.autounitgroup.autounitgroup import AutoUnitGroup, AirAutoUnitGroup


def add_auto_unit(self, team: int, character_data: dict, is_commander: bool = False, is_summon: bool = False,
                       specific_number: int = 0):
    if is_commander:
        self.create_commander_auto_unit(team, self.last_char_game_id, character_data)
    else:
        self.create_auto_unit(team, self.last_char_game_id, character_data, is_summon, specific_number)
    self.last_char_game_id += 1


def create_commander_auto_unit(self, team,  game_id, character_data, load_current_state=None):
    unit = AutoUnitGroup(self, game_id, character_data, is_commander=True, load_current_state=load_current_state)
    self.all_team_state[team]["commander_unit"] = unit
    self.team_commander[team] = unit


def create_auto_unit(self,team, game_id, character_data, is_summon: bool, specific_number: int, 
                         load_current_state=None):
    unit = AutoUnitGroup(self, game_id, character_data, is_summon=is_summon,
                            specific_number=specific_number)
    self.all_team_state[team]["unit"].append(unit)

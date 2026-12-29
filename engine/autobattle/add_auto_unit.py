from engine.autounitgroup.autounitgroup import AutoUnitGroup, AirAutoUnitGroup


def add_auto_unit(self, team: int, character_data: dict, is_commander: bool = False, is_summon: bool = False,
                       specific_number: int = 0):
    if is_commander:
        unit = AutoUnitGroup(self, self.last_char_game_id, character_data, is_commander=True)
        self.all_team_state[team]["commander_unit"] = unit
        self.team_commander[team] = unit
    else:
        unit = AutoUnitGroup(self, self.last_char_game_id, character_data, is_summon=is_summon,
                                    specific_number=specific_number)
        self.all_team_state[team]["unit"].append(unit)
    self.all_team_enemy[team].add(unit)
    self.last_char_game_id += 1

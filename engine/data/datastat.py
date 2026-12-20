import csv
import os

from engine.constants import Phase_In_Turn
from engine.data.data import GameData
from engine.utils.data_loading import stat_convert

infinity = float("infinity")


class DataStat(GameData):
    def __init__(self):
        """
        For keeping all data related to character.
        """
        GameData.__init__(self)
        self.culture_list = {}
        with open(os.path.join(self.data_dir, "character", "culture.csv"),
                  encoding="utf-8", mode="r") as edit_file:
            rd = tuple(csv.reader(edit_file, quoting=csv.QUOTE_ALL))
            header = rd[0]
            dict_column = ("Coexistence Modifier", "Property",)
            dict_column = [index for index, item in enumerate(header) if item in dict_column]
            for index, row in enumerate(rd[1:]):
                for n, i in enumerate(row):
                    row = stat_convert(row, n, i, dict_column=dict_column)
                self.culture_list[row[0]] = {header[index + 1]: stuff for index, stuff in enumerate(row[1:])}
        edit_file.close()

        self.race_list = {}
        with open(os.path.join(self.data_dir, "character", "race.csv"),
                  encoding="utf-8", mode="r") as edit_file:
            rd = tuple(csv.reader(edit_file, quoting=csv.QUOTE_ALL))
            header = rd[0]
            for index, row in enumerate(rd[1:]):
                for n, i in enumerate(row):
                    row = stat_convert(row, n, i)
                self.race_list[row[0]] = {header[index + 1]: stuff for index, stuff in enumerate(row[1:])}
        edit_file.close()

        # Character status effect dict
        self.status_list = {}
        self.can_cure_status_list = []
        self.can_clarity_status_list = []
        with open(os.path.join(self.data_dir, "character", "status.csv"),
                  encoding="utf-8", mode="r") as edit_file:
            rd = tuple(csv.reader(edit_file, quoting=csv.QUOTE_ALL))
            header = rd[0]
            dict_column = ("Property",)
            percent_column = ("Offence Modifier", "Defence Modifier", "Speed Modifier", "Animation Time Modifier",)
            float_column = ("Slash Resistance Bonus", "Crush Resistance Bonus", "Stab Resistance Bonus",
                            "Fire Resistance Bonus", "Water Resistance Bonus", "Air Resistance Bonus",
                            "Earth Resistance Bonus",
                            "Magic Resistance Bonus", "Poison Resistance Bonus", "Magic Resistance Bonus")
            tuple_column = ("Remove By", "Exclude Race Type")  # value in tuple only
            dict_column = [index for index, item in enumerate(header) if item in dict_column]
            percent_column = [index for index, item in enumerate(header) if item in percent_column]
            float_column = [index for index, item in enumerate(header) if item in float_column]
            tuple_column = [index for index, item in enumerate(header) if item in tuple_column]
            for index, row in enumerate(rd[1:]):
                for n, i in enumerate(row):
                    row = stat_convert(row, n, i, percent_column=percent_column,
                                       tuple_column=tuple_column, float_column=float_column,
                                       dict_column=dict_column)
                self.status_list[row[0]] = {header[index + 1]: stuff for index, stuff in enumerate(row[1:])}
                if "Cure" in self.status_list[row[0]]["Remove By"]:
                    self.can_cure_status_list.append(row[0])
                if "Clarity" in self.status_list[row[0]]["Remove By"]:
                    self.can_clarity_status_list.append(row[0])
        edit_file.close()

        self.status_apply_funcs = create_status_apply_function_dict(self.status_list)

        self.strategy_list = {}
        with open(os.path.join(self.data_dir, "character", "strategy.csv"),
                  encoding="utf-8", mode="r") as edit_file:
            rd = tuple(csv.reader(edit_file, quoting=csv.QUOTE_ALL))
            header = rd[0]
            dict_column = ("Summon", "AI Condition", "Property",)
            tuple_column = ("Effects", "Damage Effects", "Status", "Enemy Status", "Effect Enemy Status")  # value in tuple only
            dict_column = [index for index, item in enumerate(header) if item in dict_column]
            tuple_column = [index for index, item in enumerate(header) if item in tuple_column]
            for index, row in enumerate(rd[1:]):
                for n, i in enumerate(row):
                    row = stat_convert(row, n, i, tuple_column=tuple_column, dict_column=dict_column)
                strategy_id = row[0]
                self.strategy_list[strategy_id] = {header[index + 1]: stuff for index, stuff in enumerate(row[1:])}
                self.strategy_list[strategy_id]["owner data"] = {
                    "offence": self.strategy_list[strategy_id]["Offence"],
                    "low_offence": self.strategy_list[strategy_id]["Offence"] * 0.5,
                    "impact": (self.strategy_list[strategy_id]["Impact X"], self.strategy_list[strategy_id]["Impact Y"]),
                    "impact_sum": abs(self.strategy_list[strategy_id]["Impact X"]) + abs(
                        self.strategy_list[strategy_id]["Impact Y"]),
                    "critical_chance": self.strategy_list[strategy_id]["Critical Chance"]}
        edit_file.close()

        # Character dict
        self.character_list = {}
        with open(os.path.join(self.data_dir, "character", "character.csv"),
                  encoding="utf-8", mode="r") as edit_file:
            rd = tuple(csv.reader(edit_file, quoting=csv.QUOTE_ALL))
            header = rd[0]
            tuple_column = ("Status Immunity", "Sub Characters", "Character Tag")
            tuple_column = [index for index, item in enumerate(header) if item in tuple_column]
            dict_column = ("Spawns", "Items", "Property",)
            dict_column = [index for index, item in enumerate(header) if item in dict_column]
            for index, row in enumerate(rd[1:]):
                for n, i in enumerate(row):
                    row = stat_convert(row, n, i, tuple_column=tuple_column, dict_column=dict_column)
                character_id = row[0]
                self.character_list[character_id] = {header[index + 1]: stuff for index, stuff in enumerate(row[1:])}
                item_row = self.character_list[character_id]
                item_row["Move"] = {}
                item_row["Behaviour Class"] = str(item_row["AI Behaviour"]) + "_" + str(item_row["Class"])
                race_stat = self.race_list[item_row["Race"]]
                item_row["Race Type"] = race_stat["Type"]
                item_row["Slash Resistance"] = race_stat["Slash Resistance"] + item_row["Slash Resistance Bonus"]
                item_row["Crush Resistance"] = race_stat["Crush Resistance"] + item_row["Crush Resistance Bonus"]
                item_row["Stab Resistance"] = race_stat["Stab Resistance"] + item_row["Stab Resistance Bonus"]
                item_row["Fire Resistance"] = race_stat["Fire Resistance"] + item_row["Fire Resistance Bonus"]
                item_row["Water Resistance"] = race_stat["Water Resistance"] + item_row["Water Resistance Bonus"]
                item_row["Air Resistance"] = race_stat["Air Resistance"] + item_row["Air Resistance Bonus"]
                item_row["Earth Resistance"] = race_stat["Earth Resistance"] + item_row["Earth Resistance Bonus"]
                item_row["Magic Resistance"] = race_stat["Magic Resistance"] + item_row["Magic Resistance Bonus"]
                item_row["Poison Resistance"] = race_stat["Poison Resistance"] + item_row["Poison Resistance Bonus"]

                item_row["ai_min_attack_range"] = infinity
                item_row["ai_skirmish_range"] = 0
                item_row["ai_max_attack_range"] = 0
                item_row["ai_min_effect_range"] = infinity
                item_row["ai_enemy_max_effect_range"] = 0
                item_row["ai_ally_max_effect_range"] = 0
                item_row["max_enemy_range_check"] = 0
                item_row["min_resource_move"] = infinity
                if "Spawns" in header:
                    item_row["Summon List"] = tuple(row[header.index("Spawns")].keys())
                item_row["Supply Drop"] = item_row["Supply"]
                if item_row["Arrive Per Call"]:
                    item_row["Supply Drop"] = item_row["Supply"] / item_row["Arrive Per Call"]
                summon_list = []
                item_row["Die Move"] = {}
                item_row["Recruit From"] = None
                # Add character move data
                if os.path.exists(
                        os.path.join(self.data_dir, "character", "moveset", str(character_id) + ".csv")):
                    with open(os.path.join(self.data_dir, "character", "moveset", str(character_id) + ".csv"),
                              encoding="utf-8", mode="r") as edit_file2:
                        rd2 = tuple(csv.reader(edit_file2, quoting=csv.QUOTE_ALL))
                        header2 = rd2[0]
                        tuple_column2 = ("Status", "Enemy Status", "Effect Enemy Status")  # value in tuple only
                        tuple_column2 = [index for index, item in enumerate(header2) if item in tuple_column2]
                        dict_column2 = ("Prepare Animation", "After Animation", "AI Condition", "Property",)
                        dict_column2 = [index for index, item in enumerate(header2) if item in dict_column2]
                        moveset_dict = {}
                        for row_index2, row2 in enumerate(rd2[1:]):
                            for n2, i2 in enumerate(row2):
                                row2 = stat_convert(row2, n2, i2, tuple_column=tuple_column2,
                                                    dict_column=dict_column2)

                            move_data = {header2[index]: stuff for index, stuff in enumerate(row2)}
                            move_data["Owner"] = character_id
                            if "self" in move_data["AI Condition"] and "die" in move_data["AI Condition"]["self"]:
                                # add moveset that automatically got used when character die for in battle check
                                item_row["Die Move"] = move_data
                            else:
                                moveset_dict[row2[0]] = move_data

                            if "summon" in move_data["Property"]:
                                if type(move_data["Property"]["summon"]) is str:
                                    summon_list.append(move_data["Property"]["summon"])
                                else:
                                    summon_list += move_data["Property"]["summon"]

                        item_row["Move"] = moveset_dict

                    item_row["Summon List"] = tuple(summon_list)
                    edit_file2.close()

            # Find max and min AI range for each character
            for character, item_row in self.character_list.items():
                for moveset_dict in [item_row["Move"]] + [self.character_list[sub_character[0]]["Move"] for sub_character in item_row["Sub Characters"]]:
                    for move in moveset_dict.values():
                        if "no_ai_range_check_setup" not in move["Property"] and move["AI Range"]:
                            # skip moveset with no AI Range value
                            if item_row["ai_min_attack_range"] > move["AI Range"]:
                                item_row["ai_min_attack_range"] = move["AI Range"]
                            if item_row["ai_max_attack_range"] < move["AI Range"]:
                                item_row["ai_max_attack_range"] = move["AI Range"]
                        if item_row["ai_min_effect_range"] > move["Range"] and (
                                move["Status"] or move["Enemy Status"]):
                            item_row["ai_min_effect_range"] = move["Range"]
                        if item_row["ai_ally_max_effect_range"] < move["Range"] and move["Status"]:
                            item_row["ai_ally_max_effect_range"] = move["Range"]
                        if item_row["ai_enemy_max_effect_range"] < move["Range"] and move["Enemy Status"]:
                            item_row["ai_enemy_max_effect_range"] = move["Range"]
                        if item_row["min_resource_move"] > move["Resource Cost"]:
                            item_row["min_resource_move"] = move["Resource Cost"]
                    item_row["max_enemy_range_check"] = item_row["ai_enemy_max_effect_range"]
                    if item_row["ai_max_attack_range"] > item_row["max_enemy_range_check"]:
                        item_row["max_enemy_range_check"] = item_row["ai_max_attack_range"]

                    item_row["ai_skirmish_range"] = item_row["ai_min_attack_range"] * 0.75
        edit_file.close()

        self.custom_character_setup = {}
        self.all_main_exist_characters = {}
        for character, character_data in self.character_list.items():
            if character_data["Culture"]:
                if character_data["Culture"] not in self.custom_character_setup:
                    self.all_main_exist_characters[character_data["Culture"]] = []
                    self.custom_character_setup[character_data["Culture"]] = {
                        "air": [], "leader": {"unique": [], "generic": []}, "troop": []}
                if character_data["Class"] != "sub" and os.path.exists(
                        os.path.join(self.data_dir, "ui", "character_ui", character + ".png")):
                    self.all_main_exist_characters[character_data["Culture"]].append(character)
                if character_data["Can Custom"]:
                    if character_data["Type"] == "ground":
                        if character_data["Is Leader"]:
                            if character_data["Is Unique"]:
                                self.custom_character_setup[character_data["Culture"]]["leader"]["unique"].append(character)
                            else:
                                self.custom_character_setup[character_data["Culture"]]["leader"]["generic"].append(character)
                        else:
                            self.custom_character_setup[character_data["Culture"]]["troop"].append(character)
                    else:
                        self.custom_character_setup[character_data["Culture"]][character_data["Type"]].append(character)

        # Effect that can exist as its own sprite in battle
        self.effect_list = {}
        with open(os.path.join(self.data_dir, "character", "effect.csv"),
                  encoding="utf-8", mode="r") as edit_file:
            rd = tuple(csv.reader(edit_file, quoting=csv.QUOTE_ALL))
            header = rd[0]
            dict_column = ("Property",)
            dict_column = [index for index, item in enumerate(header) if item in dict_column]
            for index, row in enumerate(rd[1:]):
                for n, i in enumerate(row):
                    row = stat_convert(row, n, i, dict_column=dict_column)
                self.effect_list[row[0]] = {header[index + 1]: stuff for index, stuff in enumerate(row[1:])}
        edit_file.close()

        self.custom_army_preset_list = {}
        with open(os.path.join(self.data_dir, "character", "preset.csv"),
                  encoding="utf-8", mode="r") as edit_file:
            rd = tuple(csv.reader(edit_file, quoting=csv.QUOTE_ALL))
            header = rd[0]
            for index, row in enumerate(rd[1:]):
                for n, i in enumerate(row):
                    row = stat_convert(row, n, i)
                if row[0]:  # keep preset using culture as dict key
                    if row[header.index("Culture")] not in self.custom_army_preset_list:
                        self.custom_army_preset_list[row[header.index("Culture")]] = {}
                    self.custom_army_preset_list[row[header.index("Culture")]][row[0]] = {
                        header[index + 1]: stuff for index, stuff in enumerate(row[1:])}
        edit_file.close()

        self.building_list = {}
        self.building_upgrade_list = {}
        self.building_path_for_requirement_check = {}
        self.building_requirement_check_list = {}
        self.character_recruit_building_list = {}
        with open(os.path.join(self.data_dir, "character", "building.csv"),
                  encoding="utf-8", mode="r") as edit_file:
            rd = tuple(csv.reader(edit_file, quoting=csv.QUOTE_ALL))
            header = rd[0]
            tuple_column = ("Settlement Root", "Leader Reinforcement", "Troop Reinforcement",
                            "Air Reinforcement", "Leader Recruit", "Troop Recruit", "Air Recruit", "Technology",
                            "Requirement")
            tuple_column = [index for index, item in enumerate(header) if item in tuple_column]
            dict_column = ("Income Boost",)
            dict_column = [index for index, item in enumerate(header) if item in dict_column]
            for index, row in enumerate(rd[1:]):
                for n, i in enumerate(row):
                    row = stat_convert(row, n, i, tuple_column=tuple_column, dict_column=dict_column)
                building_id = row[0]
                self.building_list[building_id] = {header[index + 1]: stuff for index, stuff in enumerate(row[1:])}
                building_stat = self.building_list[building_id]
                building_stat["Real Build Time"] = building_stat["Build Time"] * Phase_In_Turn  # convert build time to phase

                for recruit_list in (building_stat["Leader Recruit"], building_stat["Troop Recruit"], building_stat["Air Recruit"]):
                    for character in recruit_list:
                        # ready state of building, (building_id, active_state, progress_value, requirement_state)
                        if character not in self.character_recruit_building_list:
                            self.character_recruit_building_list[character] = []
                        self.character_list[character]["Recruit From"] = building_id
                        self.character_recruit_building_list[character].append([building_id, True, 0, True])

            requirement_check = {}
            for building, building_data in self.building_list.items():
                # create a list of upgrade version of the building,
                # also used for checking requirement satisfaction of higher upgrade version of the building
                if building_data["Settlement Root"]:
                    # remake to include all settlement upgrade
                    new_list = []
                    self.recursive_check_building_upgrade_path(building_data["Settlement Root"][0], new_list)
                    building_data["Settlement Root"] = tuple(list(building_data["Settlement Root"]) + new_list)

                self.building_path_for_requirement_check[building] = []
                self.recursive_check_building_upgrade_path(building, self.building_path_for_requirement_check[building])
                requirement_check[building] = [building] + self.building_path_for_requirement_check[building]
                self.building_path_for_requirement_check[building] = [[building, True, 0, True]] + [
                    [item, True, 0, True] for item in self.building_path_for_requirement_check[building]]

            for building, building_data in self.building_list.items():
                self.building_upgrade_list[building] = {}  # list of possible upgrade and requirement check
                for building2, building_data2 in self.building_list.items():
                    if building_data2["Precede"] == building:  # found upgrade
                        self.building_upgrade_list[building][building2] = []
                        for requirement_building in building_data2["Requirement"]:
                            self.building_upgrade_list[building][building2].append(
                                requirement_check[requirement_building])
        edit_file.close()

        self.cosmic_event_list = {}
        with open(os.path.join(self.data_dir, "character", "cosmic_event.csv"),
                  encoding="utf-8", mode="r") as edit_file:
            rd = tuple(csv.reader(edit_file, quoting=csv.QUOTE_ALL))
            header = rd[0]
            tuple_column = ("Colour",)
            tuple_column = [index for index, item in enumerate(header) if item in tuple_column]
            dict_column = ("Cosmic Replace", "Effect", "Event Scene", "Event Actor")
            dict_column = [index for index, item in enumerate(header) if item in dict_column]
            for index, row in enumerate(rd[1:]):
                for n, i in enumerate(row):
                    row = stat_convert(row, n, i, tuple_column=tuple_column, dict_column=dict_column)
                self.cosmic_event_list[row[0]] = {header[index + 1]: stuff for index, stuff in enumerate(row[1:])}
        edit_file.close()

    def recursive_check_building_upgrade_path(self, building_to_check, result):
        for building, building_data in self.building_list.items():
            if building_data["Precede"] == building_to_check:
                if building not in result:
                    result.append(building)
                    self.recursive_check_building_upgrade_path(building, result)


def create_status_apply_function_dict(status_list):
    status_apply_funcs = {}
    for status_name, data in status_list.items():
        k = status_name
        func_code = f'''
def {status_name}(self):'''

        if data["Offence Modifier"] != 1:
            func_code += f'''
    self.offence *= {data["Offence Modifier"]}'''

        if data["Defence Modifier"] != 1:
            func_code += f'''
    self.defence *= {data["Defence Modifier"]}'''

        if data["Speed Modifier"] != 1:
            func_code += f'''
    self.speed *= {data["Speed Modifier"]}'''

        if data["HP Regeneration Bonus"]:
            func_code += f'''
    self.health_regen += {data["HP Regeneration Bonus"]}'''

        if data["Resource Regeneration Bonus"]:
            func_code += f'''
    self.resource_regen += {data["Resource Regeneration Bonus"]}'''

        if data["Animation Time Modifier"] != 1:
            func_code += f'''
    self.animation_frame_play_time *= {data["Animation Time Modifier"]}'''

        # element resistant
        if data["Slash Resistance Bonus"]:
            func_code += f'''
    self.element_resistance["slash"] += {data["Slash Resistance Bonus"]}'''

        if data["Crush Resistance Bonus"]:
            func_code += f'''
    self.element_resistance["crush"] += {data["Crush Resistance Bonus"]}'''

        if data["Stab Resistance Bonus"]:
            func_code += f'''
    self.element_resistance["stab"] += {data["Stab Resistance Bonus"]}'''

        if data["Fire Resistance Bonus"]:
            func_code += f'''
    self.element_resistance["fire"] += {data["Fire Resistance Bonus"]}'''

        if data["Water Resistance Bonus"]:
            func_code += f'''
    self.element_resistance["water"] += {data["Water Resistance Bonus"]}'''

        if data["Air Resistance Bonus"]:
            func_code += f'''
    self.element_resistance["air"] += {data["Air Resistance Bonus"]}'''

        if data["Earth Resistance Bonus"]:
            func_code += f'''
    self.element_resistance["earth"] += {data["Earth Resistance Bonus"]}'''

        if data["Magic Resistance Bonus"]:
            func_code += f'''
    self.element_resistance["magic"] += {data["Magic Resistance Bonus"]}'''

        if data["Poison Resistance Bonus"]:
            func_code += f'''
    self.element_resistance["poison"] += {data["Poison Resistance Bonus"]}'''

        for status_property, value in data["Property"].items():
            if type(value) is str:
                value = "'" + value + "'"
            func_code += f'''
    self.{status_property} = {value}'''

        func_code += f'''
    return'''
        func_code += f'''
status_apply_funcs["{k}"] = {status_name}'''
        exec(func_code)
    return status_apply_funcs

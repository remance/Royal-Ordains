from random import randint
from engine.constants import Default_Screen_Width


def setup_battle_start(self, campaign: str, battle_state: dict, custom_stage_data: dict):
    """setup battle used for both auto and custom battle"""
    
    team_1_army = battle_state["team"][1]["main_army"]
    current_region = team_1_army.current_region
    if "stage" in custom_stage_data:  # manual custom battle
        stage = custom_stage_data["stage"]
        self.map_data.read_map_data(campaign, stage)
        battle_name = self.grab_text(("ui", "info_text_custom_battle"))
        stage_len = len(
            [value for value in self.game.preset_map_data[stage]["data"].values() if "scene" in value["Type"]])
    elif team_1_army.base_pos != self.grand.region_list[current_region]["Settlement POS"]:
        # fight outside of settlement, used random generated template
        stage = self.grand.region_list[current_region]["Route Stage Template"]
        self.map_data.read_map_data(campaign, stage)
        stage_len = randint(stage[1], stage[2])

        battle_name = self.grab_text(("ui", "info_text_battle_of")) + self.grab_text(("region", current_region, "Name"))
    else:  # use specific stage preset
        stage = current_region
        self.map_data.read_map_data(campaign, stage)
        stage_len = len(
            [value for value in self.game.preset_map_data[stage]["data"].values() if "scene" in value["Type"]])

        battle_name = self.grab_text(("ui", "info_text_siege_of")) + self.grab_text(("region", current_region, "Name"))
    
    base_stage_end = stage_len * Default_Screen_Width
    
    all_team_state = battle_state["team"]
    battle_state["base_stage_end"] = base_stage_end
    battle_state["stage_len"] = stage_len
    battle_state["stage"] = stage
    battle_state["name"] = battle_name

    for team, team_state in all_team_state.items():
        team_state["leader_call_list"] = []
        team_state["troop_call_list"] = []
        team_state["supply_resource"] = 0
        team_state["supply_reserve"] = 0
        team_state["total_supply"] = 0
        team_state["leadership"] = 0
        team_state["start_pos"] *= base_stage_end
        team_state["active_leader"] = 0
        team_state["later_reinforcement"] = {}
        team_state["active_leader"] = 0
        team_state["deployed"] = 0
        team_state["loss"] = 0

        # add available strategies to team stat
        if team_state["main_army"] and team_state["main_army"].commander_id:  # army exist
            main_army = team_state["main_army"]
            team_state["supply_resource"] = main_army.supply * 0.1
            team_state["supply_reserve"] = main_army.supply * 0.9
            team_state["total_supply"] = main_army.supply
            team_state["leader_call_list"] = [
                [item[0], self.character_list[item[0]]["Capacity"], self.character_list[item[0]]["Supply"]] for
                item in main_army.army_followers["leader"] if item and item[1]]
            team_state["troop_call_list"] = [
                [item[0], self.character_list[item[0]]["Capacity"], self.character_list[item[0]]["Supply"]] for
                item in main_army.army_followers["troop"] if item and item[1]]
            self.add_active_leader(main_army, team_state)

        team_state["strategy_resource"] = team_state["leadership"]

        for army in team_state["reinforcement_army"]:
            if army.commander_id:
                self.add_new_reinforcement_army_to_team_state(team_state, army)

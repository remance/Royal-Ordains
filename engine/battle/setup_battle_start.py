from typing import Any
from engine.constants import Default_Screen_Width


def setup_battle_start(self, campaign, stage, all_team_state, battle_state=None):
    """setup battle used for both auto and manual"""
    if not battle_state:
        # not already loaded battle stage
        self.map_data.read_map_data(campaign, stage)
        stage_len: int = len(
            [value for value in self.game.preset_map_data[stage]["data"].values() if "scene" in value["Type"]])
    else:
        stage_len = battle_state["stage_size"]
    base_stage_end: int | Any = stage_len * Default_Screen_Width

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

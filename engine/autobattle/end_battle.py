from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.autobattle.autobattle import AutoBattle

from engine.constants import Opposite_Team
from engine.utils.common import clean_object


def end_battle(self: AutoBattle, winning_team: int):
    battle_state = self.battle_state
    all_team_state = self.all_team_state
    losing_team = Opposite_Team[winning_team]
    winning_team_state = all_team_state[winning_team]
    losing_team_state = all_team_state[losing_team]
    grand = self.grand
    grab_text = grand.grab_text
    current_campaign_state = grand.current_campaign_state
    if winning_team_state["faction"] == grand.player_faction:
        grand.event_notification_ui.add_new_event(
            ("event_good", grab_text(("ui", "info_text_victory_at")) + battle_state["name"][0] + battle_state["name"][1],
            str(current_campaign_state["turn"]) + "." + str(current_campaign_state["phase"]), battle_state["base_pos"]))
    elif losing_team_state["faction"] == grand.player_faction:
        grand.event_notification_ui.add_new_event(
            ("event_bad", grab_text(("ui", "info_text_defeat_at")) + battle_state["name"][0] + battle_state["name"][1],
            str(current_campaign_state["turn"]) + "." + str(current_campaign_state["phase"]), battle_state["base_pos"]))

    self.distribute_end_battle_supply(winning_team)

    base_pos = battle_state["base_pos"]
    current_campaign_state["battle"]["faction"].pop(base_pos)
    current_campaign_state["battle"]["dot"].remove(base_pos)
    current_campaign_state["battle"]["battles"].pop(base_pos)

    all_losing_armies = [losing_team_state["main_army"]] + losing_team_state["reinforcement_army"]
    all_involving_armies = [winning_team_state["main_army"]] + winning_team_state["reinforcement_army"] + all_losing_armies

    grand.issue_army_retreat(all_losing_armies)
    campaign_battle_army = current_campaign_state["battle"]["army"]

    for army in all_involving_armies:
        if army.belong_to_player_faction and not army.is_garrison:
            grand.army_list_ui.reset_card(army)
        campaign_battle_army.remove(army.game_id)

    if grand.tactical_map_ui in grand.outer_ui_updater and grand.tactical_map_ui.battle == self:
        grand.remove_from_outer_ui_updater(grand.tactical_map_uis)

    clean_object(self)

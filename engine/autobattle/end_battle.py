from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.autobattle.autobattle import AutoBattle

from engine.constants import Opposite_Team
from engine.utils.common import clean_object


def end_battle(self: AutoBattle, winning_team: int, distribute_supply: bool = True):
    battle_state = self.battle_state
    all_team_state = self.all_team_state
    losing_team = Opposite_Team[winning_team]
    winning_team_state = all_team_state[winning_team]
    losing_team_state = all_team_state[losing_team]
    grand = self.grand
    grab_text = grand.grab_text
    current_campaign_state = grand.current_campaign_state
    if winning_team_state["faction"] == grand.player_faction:
        grand.grand_notification_ui.modify_notification_list(
            ("event_good", grab_text(("ui", "info_text_victory_at")) + battle_state["name"],
             grand.turn_text, battle_state["base_pos"]),
            "add", "eventlog")
    elif losing_team_state["faction"] == grand.player_faction:
        grand.grand_notification_ui.modify_notification_list(
            ("event_bad", grab_text(("ui", "info_text_defeat_at")) + battle_state["name"],
             grand.turn_text, battle_state["base_pos"]),
            "add", "eventlog")
    if distribute_supply:
        self.distribute_end_battle_supply(winning_team)
        
    destroyed_armies = []
    loser_team = Opposite_Team[winning_team]
    armies = [all_team_state[loser_team]["main_army"]] + all_team_state[loser_team]["reinforcement_army"]
    armies = [this_army for this_army in armies if this_army and this_army.commander_id and
            not this_army.is_garrison]
    for this_army in armies:
        if not this_army.max_supply or this_army.supply / this_army.max_supply < 0.1:
            # losing armies with less than 10% of supply after battle is finished is considered destroyed
            destroyed_armies.append(this_army)
        
    if destroyed_armies:
        print(destroyed_armies)
        for army in destroyed_armies:
            army.remove_army_from_active(destroyed=True)

    base_pos = battle_state["base_pos"]
    current_campaign_state["battle"]["faction"].pop(base_pos)
    current_campaign_state["battle"]["dot"].remove(base_pos)
    current_campaign_state["battle"]["battles"].pop(base_pos)

    all_losing_armies = [army for army in [losing_team_state["main_army"]] + losing_team_state["reinforcement_army"] if
                         army not in destroyed_armies]  # not included destroy armies
    all_involving_armies = [winning_team_state["main_army"]] + winning_team_state["reinforcement_army"] + all_losing_armies

    grand.issue_army_retreat(all_losing_armies)

    campaign_battle_army = current_campaign_state["battle"]["army"]

    for army in all_involving_armies:
        if army.belong_to_player_faction and not army.is_garrison:
            grand.army_list_ui.reset_card(army)
        campaign_battle_army.remove(army.game_id)

    if grand.tactical_map_ui in grand.outer_ui_updater and grand.tactical_map_ui.auto_battle == self:
        grand.remove_from_outer_ui_updater(grand.tactical_map_uis)

    clean_object(self)

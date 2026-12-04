from engine.constants import Opposite_Team
from engine.utils.common import clean_object


def end_battle(self, winning_team):
    battle_state = self.battle_state
    all_team_state = self.all_team_state
    grand = self.grand
    grab_text = grand.grab_text
    current_campaign_state = grand.current_campaign_state
    losing_team = Opposite_Team[winning_team]
    if all_team_state[winning_team]["faction"] == grand.player_faction:
        grand.event_notification_ui.add_new_event(
            ("event_good", grab_text(("ui", "info_text_victory_at")) + battle_state["name"][0] + battle_state["name"][1],
            str(current_campaign_state["turn"]) + "." + str(current_campaign_state["phase"]), battle_state["base_pos"]))
    elif all_team_state[losing_team]["faction"] == grand.player_faction:
        grand.event_notification_ui.add_new_event(
            ("event_bad", grab_text(("ui", "info_text_defeat_at")) + battle_state["name"][0] + battle_state["name"][1],
            str(current_campaign_state["turn"]) + "." + str(current_campaign_state["phase"]), battle_state["base_pos"]))

    base_pos = battle_state["base_pos"]
    current_campaign_state["battle"]["faction"].remove(base_pos)
    current_campaign_state["battle"]["dot"].remove(base_pos)
    current_campaign_state["battle"]["battles"].remove(base_pos)

    for army in [all_team_state[losing_team]["main_armmy"]] + all_team_state[losing_team]["reinforcement_army"]:
        army.issue_army_retreat()
    campaign_battle_army = current_campaign_state["battle"]["army"]

    for army in self.battle_state["armies"]:
        campaign_battle_army.remove(army)

    if grand.tactical_map_ui in grand.outer_ui_updater and grand.tactical_map_ui.battle == self:
        grand.remove_from_outer_ui_updater(grand.tactical_map_uis)

    clean_object(self)

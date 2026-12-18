from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.grand.grand import Grand


def apply_event(self: Grand, event_id: str, event_data: dict, apply_faction):
    current_campaign_state = self.current_campaign_state
    if apply_faction != "all":
        apply_faction = (apply_faction, )
    else:
        apply_faction = [faction for faction in current_campaign_state["faction"]]
    for faction_id in apply_faction:
        campaign_faction_state = current_campaign_state["faction"][faction_id]
        if faction_id != self.player_faction:
            if event_data["Choice"]:
                # AI faction make choice right away, no wait # TODO add this when make grand ai
                # self.apply_event_choice
                pass

        elif faction_id == self.player_faction:
            self.grand_notification_ui.modify_notification_list((
                event_data["Icon"], self.grab_text(("event", event_id, "Header")), self.turn_text, (), event_id), "add", "decision")

        if event_data["Effect"]:
            campaign_faction_state["event"].append([event_data, event_data["Duration"]])
        campaign_faction_state["past_event"][event_id] = None

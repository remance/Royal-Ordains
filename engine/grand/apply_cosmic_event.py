from engine.constants import Phase_In_Turn


def apply_cosmic_event(self, events):  # TODO add its effect for battle
    current_campaign_state = self.current_campaign_state
    # remove cosmic events that no longer active

    current_cosmic_events = current_campaign_state["cosmic_event"]
    for event in events:
        event_data = self.cosmic_event_list[event]
        if event not in current_cosmic_events:  # play event notification for new cosmic event
            if self.player_faction and event_data["Notification"]:
                self.grand_notification_ui.modify_notification_list((
                    "event_cosmos", self.grab_text(("ui", "cosmos_" + event)),
                    self.grand.turn_text, ()),
                    "add", "eventlog")

        current_campaign_state["cosmic_event"][event] = Phase_In_Turn * event_data["Duration"]
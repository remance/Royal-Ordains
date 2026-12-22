def remove_army_from_active(self, destroyed: bool =False):
    """remove army and put it in reserved instead"""

    grand = self.grand
    faction = self.faction
    current_campaign_state = grand.current_campaign_state
    faction_state = current_campaign_state["faction"][faction]
    if destroyed:
        if self.belong_to_player_faction:
            grab_text = self.grand.grab_text
            grand.grand_notification_ui.modify_notification_list((
                "event_army_destroyed", grab_text(("character", self.commander_id, "Name")) +
                grab_text(("ui", "info_text_army_destroyed")) + grab_text(("region", self.current_region, "Name")),
                grand.turn_text, ()), "add", "eventlog")

    elif not destroyed and self.current_region:  # return supply to reserve
        faction_state["supply"] += self.supply
        self.supply = 0

    self.current_region = None

    faction_state["army"].remove(self)
    if faction != "free":  # free faction has no reserve
        faction_state["reserve"].append(self)

    grand.dots_army_occupation[self.base_pos].remove(self)
    grand.sort_dot_army_occupation(self.base_pos)

    # remove actor and actor circle from updater
    grand.grand_object_updater.remove(self.commander_actor)
    grand.grand_camera_object_drawer.remove(self.commander_actor)

    self.commander_actor.clean_object()

    if self.belong_to_player_faction:  # reset ui
        grand.army_list_ui.reset()

    grand.cal_faction_income_recruit(self.faction)

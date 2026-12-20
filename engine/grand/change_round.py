from engine.constants import Game_Second_In_Round


def change_round(self):
    current_campaign_state = self.current_campaign_state
    for battle in tuple(current_campaign_state["battle"]["battles"].values()):  # process all auto battle
        battle.change_round()

    if self.tactical_map_ui in self.outer_ui_updater:
        self.tactical_map_ui.update_timer = Game_Second_In_Round
        self.tactical_map_ui.update(0)

    if self.reserve_army_setup_ui in self.outer_ui_updater:
        self.grand_character_selector_ui
        self.reserve_army_setup_ui.reset()
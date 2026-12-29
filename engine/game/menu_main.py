from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.game.game import Game

from engine.constants import Custom_Default_Culture


def menu_main(self: Game):
    if self.custom_battle_button.event_press:
        self.menu_mode = "custom"
        self.background = self.background_image["empty_background"]
        for index in range(0, 4):
            self.custom_battle_team_setup[1].change_culture_preset(None, index)
            self.custom_battle_team_setup[2].change_culture_preset(None, index)
        self.remove_from_ui_updater(self.main_menu_buttons, self.main_menu_actors)
        self.add_to_ui_updater(self.custom_battle_menu_uis)

    # elif self.mission_button.event_press:
    #     self.menu_state = "mission"
    #     self.background = self.background_image["empty_background"]
    #     self.remove_from_ui_updater(self.main_menu_buttons, self.main_menu_actor)
    #     self.add_to_ui_updater(self.mission_menu_uis)

    elif self.lorebook_button.event_press:
        self.menu_mode = "beast"
        self.custom_preset_culture_selector.change_culture_preset(Custom_Default_Culture)
        self.background = self.background_image["empty_background"]

        self.lorebook_showcase_character_selector.add(self.lorebook_faction_selector.selected_culture, None)
        self.remove_from_ui_updater(self.main_menu_buttons, self.main_menu_actors)
        self.add_to_ui_updater(self.lorebook_menu_uis)

    elif self.grand_button.event_press:
        self.menu_mode = "grand"
        self.load_grand_campaign(self.campaign)
        self.custom_preset_culture_selector.change_culture_preset(self.map_data.default_grand_faction)
        self.background = self.background_image["empty_background"]
        self.remove_from_ui_updater(self.main_menu_buttons, self.main_menu_actors)
        self.add_to_ui_updater(self.grand_menu_uis)

    elif self.test_battle_button.event_press:
        self.custom_team_army[1][0].__init__("", "small", "small", "leader_bigta",
                                             {"leader": [["leader_adaqua", True], ["small_rabbit_leader_shaman", True],
                                                         ["small_rabbit_leader_banner", True], ],
                                              "troop": [["small_rabbit_rifle", True], ["small_snail_sword", True],
                                                        ["small_rabbit_trebuchet", True], ],
                                              "air": []}, supply=10000)
        self.custom_team_army[1][1].__init__("", "small", "small", "leader_amgarn",
                                             {"leader": [["small_rabbit_leader_knight", True],
                                                         ["small_rabbit_leader_knight", True]],
                                              "troop": [["small_rabbit_sling", True], ["small_rabbit_spear", True],
                                                        ["small_rabbit_spear", True], ],
                                              "air": [["castle_human_air_flying_monk", True],
                                                      ["castle_cat_air_rocket_bomb", True]]}, supply=10000)
        self.custom_team_army[2][0].__init__("", "castle", "castle", "small_rabbit_leader_banner",
                                             {"leader": [["small_rabbit_leader_banner", True], ],
                                              "troop": [],
                                              "air": []}, supply=10000)
        self.custom_team_army[2][1].__init__("", "castle", "castle", "small_rabbit_leader_banner",
                                             {"leader": [], "troop": [["small_rabbit_leader_banner", True], ], "air": []},
                                             supply=700)

        for army in self.custom_team_army[1][2:]:
            army.__init__("", "", "", None, {"leader": [[], [], []], "troop": [[], [], [], [], []],
                                             "air": [[], [], [], [], []]})
        for army in self.custom_team_army[2][2:]:
            army.__init__("", "", "", None, {"leader": [[], [], []], "troop": [[], [], [], [], []],
                                             "air": [[], [], [], [], []]})

        stage_stat = {}
        battle_state = {"team":{
            0: {"faction": "free", "culture": "free", "strategy_resource": 0, "start_pos": 0.5, "air_group": [],
                "active_leader": 0,
                "strategy": [], "strategy_cooldown": {},
                "main_army": None,
                "reinforcement_army": []},
            1: {"faction": self.custom_team_army[1][0].faction,
                "culture": self.custom_team_army[1][0].culture,
                "strategy_resource": 0, "start_pos": 0, "air_group": [], "active_leader": 0,
                "strategy": [], "strategy_cooldown": {},
                "main_army": self.custom_team_army[1][0],
                "reinforcement_army": self.custom_team_army[1][1:2]},
            2: {"faction": self.custom_team_army[2][0].faction,
                "culture": self.custom_team_army[2][0].culture,
                "strategy_resource": 0, "start_pos": 1, "air_group": [],
                "active_leader": 0, "strategy": [], "strategy_cooldown": {},
                "main_army": self.custom_team_army[2][0],
                "reinforcement_army": self.custom_team_army[2][1:2]}}, "battle_time": 0.0}

        self.start_battle(None, "main", battle_state, 1, setup_battle=True, 
                          custom_stage_data={"stage": "stage_custom1", "mode": "test"})

    elif self.option_button.event_press:  # change main menu to option menu
        self.menu_mode = "option"
        self.remove_from_ui_updater(self.main_menu_buttons, self.main_menu_actors)
        self.background = self.background_image["empty_background"]
        self.add_to_ui_updater(self.option_menu_buttons, self.option_menu_sliders.values(),
                               self.value_boxes.values(),
                               self.option_text_list)

    elif self.quit_button.event_press or self.esc_press:  # open quit game confirmation input
        self.activate_input_popup(("confirm_input", "quit"), self.grab_text(("ui", "input_quit_game")),
                                  self.confirm_popup_uis)

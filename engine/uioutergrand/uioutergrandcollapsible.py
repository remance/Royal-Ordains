from copy import deepcopy
from math import ceil, floor
from uuid import uuid4
from typing import Literal
from types import MethodType

from pygame import Vector2, Surface, SRCALPHA, draw, Rect
from pygame.transform import flip

from engine.army.army import Army
from engine.constants import Culture_Policy_Integration, Phase_In_Turn, Opposite_Team
from engine.uimenu.uimenu import PresetArmySetupUI, CharacterSelector, SliderMenu
from engine.uiouterbattle.uiouterbattle import UIOuterBattle, TacticalMap
from engine.uioutergrand.uioutergrand import (GrandListUI, UIOuterGrand, ToggleButton, FactionCultureList)
from engine.utils.text_making import (add_plus_to_number, text_render_with_bg, convert_modifier_number_to_percent_text,
                                      make_long_text, minimise_number_text)


class CourtManagement(GrandListUI, UIOuterGrand):
    def __init__(self):
        self._layer = 5
        UIOuterGrand.__init__(self)
        self.image = Surface((2000 * self.screen_scale_width, 1700 * self.screen_scale_height))
        self.image.fill((170, 170, 170))

        self.info_button_rect = self.grand_ui_images["info"].get_rect(topright=(
            self.image.get_width() - (100 * self.screen_scale_width), 0))
        self.image.blit(self.grand_ui_images["info"], self.info_button_rect)

        self.base_image = self.image.copy()
        self.rect = self.image.get_rect(center=self.screen_center)
        GrandListUI.__init__(self)

        self.font = self.game.large_generic_ui_font
        self.selected_character = None

        self.max_row = 3
        self.max_col = 4
        self.max_character_show = self.max_col * self.max_row
        self.max_row_show = 1  # trick the scroller to use additional row instead of total

        self.character_selected_slot = Surface((300 * self.screen_scale_width, 300 * self.screen_scale_height),
                                               SRCALPHA)
        draw.circle(self.character_selected_slot, (189, 148, 217),
                    self.character_selected_slot.get_rect().center,
                    (self.character_selected_slot.get_width() / 2) - (3 * self.screen_scale_width))

        self.character_slot_rects = [self.character_portraits["default"]["medium"]["right"].get_rect(center=pos) for
                                     pos in [(self.image.get_width() / 2, 200 * self.screen_scale_height)] + [
                                         ((250 + (500 * col)) * self.screen_scale_width,
                                          (600 + (400 * row)) * self.screen_scale_height) for
                                         row in range(self.max_row) for col in range(self.max_col)]]

        self.fire_button = self.grand_ui_images["court_fire"]
        self.fire_button_rect = self.fire_button.get_rect()
        self.create_cards_surface = self.draw_card_list_to_ui  # court management ui use specific method for drawing ui

    def draw_card_list_to_ui(self, *args):
        self.image = self.base_image.copy()
        image = self.image

        player_faction_state = self.grand.current_campaign_state["faction"][self.grand.player_faction]
        character_state_list = player_faction_state["character"]

        self.total_row = ceil(len(character_state_list) / ((self.max_row * 3) + 1))
        if self.total_row == 1:
            self.total_row = 0
        self.scroll_total_row = self.total_row + 1

        court_limit_text = text_render_with_bg \
            (self.grab_text(("ui", "info_header_court_limit")) + str
            (len(character_state_list)) + "/" + str(len(player_faction_state["region"])), self.font)
        image.blit(court_limit_text, court_limit_text.get_rect())

        first_to_show = (self.current_row * self.max_col) + 1
        last_to_show = first_to_show + self.max_character_show
        for index, character in enumerate(character_state_list):
            if not index or (first_to_show <= index < last_to_show):
                character_state = character_state_list[character]
                showing_index = 0
                if index:
                    showing_index = index - (self.current_row * self.max_col)
                    role_image = self.grand_ui_images["court_" + character_state[1]]
                else:  # first character always ruler
                    role_image = self.grand_ui_images["court_ruler"]

                role_rect = role_image.get_rect(center=self.character_slot_rects[showing_index].center)

                if character == self.selected_character:
                    image.blit(self.character_selected_slot,
                               self.character_selected_slot.get_rect(center=self.character_slot_rects[showing_index].center))

                    if character_state[1] != "commander":  # cannot dismiss commander
                        self.fire_button_rect.midright = role_rect.midleft
                        image.blit(self.fire_button, self.fire_button_rect)

                image.blit(self.character_portraits[character]["medium"]["right"],
                                self.character_slot_rects[showing_index])

                image.blit(role_image, role_rect)

                text_surface = text_render_with_bg(self.grab_text(("character", character, "Name")), self.font)
                image.blit(text_surface, text_surface.get_rect(midtop=role_rect.midbottom))

                if character_state[0]:  # in army, add current army detail
                    pass

    def update(self, dt):
        grand = self.grand
        if self.ui_update(dt):
            cursor = self.cursor
            if cursor.scroll_up:
                if self.current_row > 0:
                    self.current_row -= 1
                    self.scroll.change_image(self.current_row, self.scroll_total_row)
                    self.draw_card_list_to_ui()
            elif cursor.scroll_down:
                if self.current_row < self.total_row:
                    self.current_row += 1
                    self.scroll.change_image(self.current_row, self.scroll_total_row)
                    self.draw_card_list_to_ui()
            else:
                grab_text = self.grab_text
                text_popup = self.text_popup
                inside_mouse_pos = Vector2(
                    (cursor.pos[0] - self.rect.topleft[0]),
                    (cursor.pos[1] - self.rect.topleft[1]))
                if self.selected_character is not None and self.fire_button_rect.collidepoint(inside_mouse_pos):
                    if self.event_press:
                        grand.activate_input_popup(("confirm_input", "dismiss", self.selected_character),
                                                   grab_text(("ui", "info_text_dismiss")) +
                                                   grab_text
                                                   (("character", self.selected_character, "Name")) + "?",
                                                   grand.confirm_popup_uis)
                    else:
                        text_popup.popup(cursor.rect, grab_text(("ui", "info_text_court_fire")))
                        self.add_to_outer_ui_updater(text_popup)
                elif self.info_button_rect.collidepoint(inside_mouse_pos):
                    text_popup.popup(cursor.rect,
                                     (grab_text(("ui", "info_text_court_management")), "",
                                      grab_text(("ui", "info_text_court_management_description"))),
                                     width_text_wrapper=self.max_description_box_width)
                    self.add_to_outer_ui_updater(text_popup)
                else:
                    for rect_index, rect in enumerate(self.character_slot_rects):
                        if rect.collidepoint(inside_mouse_pos):
                            faction_state = grand.current_campaign_state["faction"][grand.player_faction]
                            character_state_list = faction_state["character"]
                            index = 0
                            if rect_index:  # non-ruler rect
                                index = rect_index + (self.current_row * self.max_col)
                            if index < len(character_state_list):
                                character = tuple(character_state_list.keys())[index]
                                character_state = character_state_list[character]
                                if self.event_press:
                                    if index:  # click at non-ruler character, show character management button
                                        self.selected_character = character
                                        self.draw_card_list_to_ui()
                                else:
                                    character_name_text = [grab_text(("character", character, "Name")), "", ]

                                    role_text = ""
                                    if character_state[1]:
                                        role_text += grab_text(("ui", "info_text_" + character_state[1]))
                                        if character_state[0]:
                                            if character_state[0] in faction_state["army"]:  # in active army
                                                role_text += (grab_text(("ui", "info_text_in_description")) +
                                                              grab_text(("character", character_state[0].commander_id,
                                                                         "Name")) +
                                                              grab_text(("ui", "info_text_army_description")) +
                                                              grab_text(("ui", "info_text_at_description")) +
                                                              grab_text(("region", character_state[0].current_region,
                                                                         "Name")))
                                            else:
                                                role_text += (grab_text(("ui", "info_text_in_description")) +
                                                              grab_text(("character", character_state[0].commander_id,
                                                                         "Name")) +
                                                              grab_text(("ui", "info_text_reserve_army_description")))

                                    else:
                                        if index:
                                            role_text += grab_text(("ui", "info_text_courtier"))
                                        else:
                                            role_text += grab_text(("ui", "info_text_ruler"))
                                    character_name_text.append(role_text)

                                    text_popup.popup(cursor.rect, character_name_text,
                                                     width_text_wrapper=self.max_description_box_width)
                                    self.add_to_outer_ui_updater(text_popup)
                            break
        elif self.cursor.event and not grand.menu_bar_ui.mouse_over and not grand.time_setting_ui.mouse_over:
            self.remove_from_outer_ui_updater(grand.court_management_uis)


class DiplomacyManagement(GrandListUI, UIOuterGrand):
    def __init__(self):
        self._layer = 5
        UIOuterGrand.__init__(self)
        self.image = Surface((1800 * self.screen_scale_width, 1500 * self.screen_scale_height))
        self.rect = self.image.get_rect(center=self.screen_center)

        GrandListUI.__init__(self)
        self.font = self.game.large_generic_ui_font

        self.image.fill((170, 170, 170))
        self.info_button_rect = self.grand_ui_images["info"].get_rect(topright=(
            self.image.get_width() - (100 * self.screen_scale_width), 0))
        self.image.blit(self.grand_ui_images["info"], self.info_button_rect)

        self.base_image = self.image.copy()

        self.empty_card_image = Surface((1800 * self.screen_scale_width, 300 * self.screen_scale_height), SRCALPHA)

        draw.rect(self.empty_card_image, (0, 0, 0), self.empty_card_image.get_rect(),
                  width=int(10 * self.screen_scale_height))

        # card war/alliance, gift button
        gift_gold_button = self.grand_ui_images["diplomacy_gift_gold"]
        gift_supply_button = self.grand_ui_images["diplomacy_gift_supply"]
        diplomacy_value_button = self.grand_ui_images["diplomacy_value_good"]
        diplomacy_status_button = self.grand_ui_images["diplomacy_status"]

        card_image_center_y = self.empty_card_image.get_height() / 2

        self.diplomacy_ai_hand_rect = self.grand_ui_images["diplomacy_offer_castle"].get_rect(center=(
            self.grand_ui_images["diplomacy_status"].get_width() * 0.3,
            self.grand_ui_images["diplomacy_status"].get_height() * 0.5))
        self.diplomacy_player_hand_rect = self.grand_ui_images["diplomacy_offer_castle"].get_rect(center=(
            self.grand_ui_images["diplomacy_status"].get_width() * 0.7,
            self.grand_ui_images["diplomacy_status"].get_height() * 0.5))

        self.card_button_rects = {"portrait": self.character_portraits["default"]["medium"]["right"].get_rect(midleft=(
            50 * self.screen_scale_width, card_image_center_y)),
            "diplomacy_value": diplomacy_value_button.get_rect(
                center=(400 * self.screen_scale_width, card_image_center_y)),
            "diplomacy_status": diplomacy_status_button.get_rect
            (center=(800 * self.screen_scale_width, card_image_center_y)),
            "gift_gold": gift_gold_button.get_rect(center=(1300 * self.screen_scale_width, card_image_center_y)),
            "gift_supply": gift_supply_button.get_rect(center=(1600 * self.screen_scale_width, card_image_center_y))}

        for button, button_rect in self.card_button_rects.items():
            if button in ("gold", "supply"):
                self.empty_card_image.blit(self.grand_ui_images["diplomacy_" + button], button_rect)

        self.max_row = 4
        self.max_row_show = 1  # trick the scroller to use additional row instead of total

        self.card_rects = [self.empty_card_image.get_rect(midleft=(0, (400 + (310 * y)) * self.screen_scale_height)) for
                           y in range(self.max_row)]

        self.card_list = {}
        self.faction_diplomacy_value = {}

    def create_cards_surface(self):
        self.card_list = {}
        campaign_faction_state = self.grand.current_campaign_state["faction"]
        faction_list = [faction for faction in campaign_faction_state if
                        faction not in ("free", self.grand.player_faction)]
        self.total_row = ceil(len(faction_list) / (len(self.card_rects) - 1))
        if self.total_row == 1:
            self.total_row = 0
        self.scroll_total_row = self.total_row + 1
        if self.current_row > self.total_row:
            self.current_row = self.total_row

        for faction in faction_list:
            self.create_faction_card(faction, campaign_faction_state[faction])
        self.draw_card_list_to_ui()

    def create_faction_card(self, faction, faction_state):
        """Create card image for new faction"""
        self.faction_diplomacy_value[faction] = None

        card_image = Surface(self.empty_card_image.get_size())
        card_image.fill(self.grand.faction_list[faction]["Colour"])  # add faction colour to card background
        # card_image.blit(self.grand_ui_images["diplomacy_status"], self.card_button_rects["diplomacy_status"])
        card_image.blit(self.empty_card_image, (0, 0))

        card_image.blit(self.grand_ui_images["diplomacy_gift_gold"], self.card_button_rects["gift_gold"])
        card_image.blit(self.grand_ui_images["diplomacy_gift_supply"], self.card_button_rects["gift_supply"])

        ruler = tuple(faction_state["character"].keys())[0]
        card_image.blit(self.character_portraits[ruler]["medium"]["right"], self.card_button_rects["portrait"])

        self.card_list[faction] = (card_image, card_image)

        self.update_card(faction, change_ally_status=True)

    def update_card(self, ai_faction, change_ally_status=None):
        """Update diplomacy value and ally status on card"""
        card_image = self.card_list[ai_faction][0]
        grand = self.grand
        player_faction = grand.player_faction
        player_faction_state = grand.current_campaign_state["faction"][player_faction]
        ai_faction_state = grand.current_campaign_state["faction"][ai_faction]
        player_faction_diplomacy_state = player_faction_state["diplomacy"]
        ai_faction_diplomacy_state = ai_faction_state["diplomacy"]

        new_diplomacy_value = ai_faction_diplomacy_state[player_faction]["value"]
        if new_diplomacy_value > 0:
            new_diplomacy_value = "diplomacy_value_good"
        else:
            new_diplomacy_value = "diplomacy_value_bad"
        if self.faction_diplomacy_value[ai_faction] != new_diplomacy_value:
            self.faction_diplomacy_value[ai_faction] = new_diplomacy_value
            card_image.blit(self.grand_ui_images[new_diplomacy_value],
                            self.card_button_rects["diplomacy_value"])

        if change_ally_status is not None:
            diplomacy_status_image = self.grand_ui_images["diplomacy_status"].copy()
            if ai_faction_diplomacy_state[player_faction]["offer"]:
                # show ai hand offer alliance to player
                # use faction main culture
                diplomacy_status_image.blit(self.grand_ui_images["diplomacy_offer_" +
                                                                 tuple(ai_faction_state["culture"].keys())[0]],
                                            self.diplomacy_ai_hand_rect)

            if player_faction_diplomacy_state[ai_faction]["offer"]:
                # show player hand offer alliance to this ai
                diplomacy_status_image.blit(flip(self.grand_ui_images["diplomacy_offer_" +
                                                                      tuple(player_faction_state[
                                                                                "culture"].keys())
                                                                      [0]], True, False),
                                            self.diplomacy_player_hand_rect)

            card_image.blit(diplomacy_status_image, self.card_button_rects["diplomacy_status"])

    def update(self, dt):
        cursor = self.cursor
        grand = self.grand
        if self.ui_update(dt):
            current_campaign_state = grand.current_campaign_state
            campaign_faction_state = current_campaign_state["faction"]
            player_faction = grand.player_faction
            if cursor.scroll_up:
                if self.current_row > 0:
                    self.current_row -= 1
                    self.scroll.change_image(self.current_row, self.scroll_total_row)
                    self.draw_card_list_to_ui()
            elif cursor.scroll_down:
                if self.current_row < self.total_row:
                    self.current_row += 1
                    self.scroll.change_image(self.current_row, self.scroll_total_row)
                    self.draw_card_list_to_ui()
            else:
                inside_mouse_pos = Vector2(
                    (cursor.pos[0] - self.rect.topleft[0]),
                    (cursor.pos[1] - self.rect.topleft[1]))

                if self.info_button_rect.collidepoint(inside_mouse_pos):
                    text_popup = self.text_popup
                    grab_text = self.grab_text
                    text_popup.popup(cursor.rect,
                                     (grab_text(("ui", "info_text_diplomacy_management")), "",
                                      grab_text(("ui", "info_text_diplomacy_management_description"))),
                                     width_text_wrapper=self.max_description_box_width)
                    self.add_to_outer_ui_updater(text_popup)

                else:
                    for rect_index, rect in enumerate(self.card_rects):
                        if rect.collidepoint(inside_mouse_pos) and rect_index + self.current_row < len(self.card_list):
                            index = rect_index + self.current_row
                            inside_card_mouse_pos = Vector2(
                                (inside_mouse_pos[0] - rect.topleft[0]),
                                (inside_mouse_pos[1] - rect.topleft[1]))
                            for button_key, button_rect in self.card_button_rects.items():
                                if button_rect.collidepoint(inside_card_mouse_pos):
                                    if self.event_press:
                                        faction = [item for item in campaign_faction_state if
                                                   item not in ("free", player_faction)][index]
                                        if button_key == "gift_gold":
                                            if campaign_faction_state[player_faction]["gold"] >= 100:
                                                self.grand.give_faction_gift(player_faction, faction, "gold")
                                        elif button_key == "gift_supply":
                                            if campaign_faction_state[player_faction]["supply"] >= 100:
                                                self.grand.give_faction_gift(player_faction, faction, "supply")
                                        elif button_key == "diplomacy_status":
                                            offer = True
                                            if campaign_faction_state[player_faction]["diplomacy"][faction]["offer"]:
                                                # remove ally offer
                                                offer = False
                                            self.grand.offer_faction_ally(player_faction, faction, offer)
                                        self.draw_card_list_to_ui()
                                    else:
                                        text_popup = self.text_popup
                                        grab_text = self.grab_text
                                        if button_key == "gift_gold":
                                            text_popup.popup(cursor.rect,
                                                             (grab_text(("ui", "info_text_gift_gold")), "",
                                                              grab_text(("ui", "info_text_gift_gold_description"))),
                                                             width_text_wrapper=self.max_description_box_width)
                                            self.add_to_outer_ui_updater(text_popup)
                                        elif button_key == "gift_supply":
                                            text_popup.popup(cursor.rect,
                                                             (grab_text(("ui", "info_text_gift_supply")), "",
                                                              grab_text(("ui", "info_text_gift_supply_description"))),
                                                             width_text_wrapper=self.max_description_box_width)
                                            self.add_to_outer_ui_updater(text_popup)
                                        elif button_key == "diplomacy_status":
                                            text_popup.popup(cursor.rect,
                                                             (grab_text(("ui", "info_text_offer_ally")), "",
                                                              grab_text(("ui", "info_text_offer_ally_description"))),
                                                             width_text_wrapper=self.max_description_box_width)
                                            self.add_to_outer_ui_updater(text_popup)
                                        elif button_key == "diplomacy_value":
                                            faction = [item for item in campaign_faction_state if
                                                       item not in ("free", player_faction)][index]

                                            value_text = [grab_text(("ui", "info_text_diplomacy_value")), "",
                                                          grab_text(("ui", "info_header_diplomacy_value")) +
                                                          str(campaign_faction_state[faction]["diplomacy"][
                                                                  player_faction]["value"]), "",
                                                          ]
                                            # merge same event type together for show
                                            history_value = {}
                                            for history in campaign_faction_state[faction]["diplomacy"][
                                                player_faction]["history"]:
                                                if history[0] not in history_value:
                                                    history_value[history[0]] = history[1]
                                                else:
                                                    history_value[history[0]] += history[1]
                                            for history, history_value in history_value.items():
                                                value_text.append(" -" + grab_text(("diplomacy_event", history,
                                                                                    "Name")) + ": " + str(
                                                    history_value))

                                            text_popup.popup(cursor.rect, value_text,
                                                             width_text_wrapper=self.max_description_box_width)
                                            self.add_to_outer_ui_updater(text_popup)
                                        elif button_key == "portrait":
                                            text_popup.popup(cursor.rect,
                                                             grab_text(("faction", tuple(self.card_list.keys())[index],
                                                                        "Name")))
                                            self.add_to_outer_ui_updater(text_popup)
                                    break
                            break
        elif cursor.event and not grand.menu_bar_ui.mouse_over and not grand.time_setting_ui.mouse_over:
            self.remove_from_outer_ui_updater(grand.diplomacy_management_uis)


class PresetArmyReserveList(GrandListUI, UIOuterGrand):
    def __init__(self, pos):
        self._layer = 10
        UIOuterGrand.__init__(self)
        self.character_list = self.grand.character_list
        self.image = Surface((700 * self.screen_scale_width, 1080 * self.screen_scale_height))
        self.rect = self.image.get_rect(topleft=pos)
        GrandListUI.__init__(self)
        self.font = self.game.large_generic_ui_font
        self.image.fill((240, 240, 240))
        self.base_image = self.image.copy()

        self.empty_card_image = Surface((700 * self.screen_scale_width, 200 * self.screen_scale_height))
        self.empty_card_image.fill((150, 150, 150))
        draw.rect(self.empty_card_image, (0, 0, 0), self.empty_card_image.get_rect(),
                  width=int(10 * self.screen_scale_height))

        self.new_preset_card_image = self.empty_card_image.copy()
        self.new_preset_card_image.blit(self.grand_ui_images["reserve_preset_new"],
                                        self.grand_ui_images["reserve_preset_new"].get_rect(
                                            center=self.new_preset_card_image.get_rect().center))

        delete_button = self.grand_ui_images["reserve_preset_delete"]
        copy_button = self.grand_ui_images["reserve_preset_copy"]

        card_image_center_y = self.empty_card_image.get_height() / 2

        default_portrait = self.character_portraits["default"]["mini"]["right"]
        self.card_button_rects = {
            "commander": default_portrait.get_rect(midleft=(30 * self.screen_scale_width, card_image_center_y)),
            "leader1": default_portrait.get_rect(
                midleft=(130 * self.screen_scale_width, card_image_center_y)),
            "leader2": default_portrait.get_rect(
                midleft=(230 * self.screen_scale_width, card_image_center_y)),
            "leader3": default_portrait.get_rect(
                midleft=(330 * self.screen_scale_width, card_image_center_y)),
            "delete": delete_button.get_rect(center=(480 * self.screen_scale_width,
                                                     card_image_center_y)),
            "copy": copy_button.get_rect(center=(600 * self.screen_scale_width,
                                                 card_image_center_y))}
        for button, button_rect in self.card_button_rects.items():
            if button in ("delete", "copy"):
                self.empty_card_image.blit(self.grand_ui_images["reserve_preset_" + button], button_rect)
            else:
                self.empty_card_image.blit(self.character_portraits["empty"]["mini"]["right"], button_rect)

        self.max_row = 6
        self.max_row_show = 1  # trick the scroller to use additional row instead of total

        self.card_rects = [self.empty_card_image.get_rect(midleft=(0, (100 + (200 * y)) * self.screen_scale_height)) for
                           y in range(self.max_row)]

        self.card_list = {}
        self.showing_army_game_id = None

    def create_cards_surface(self):
        self.card_list = {}
        campaign_faction_state = self.grand.current_campaign_state["faction"]
        player_reserve_army_list = ["new"] + campaign_faction_state[self.grand.player_faction]["reserve"]
        self.total_row = ceil((len(player_reserve_army_list) + 1) / (len(self.card_rects) - 1))
        if self.total_row == 1:
            self.total_row = 0
        self.scroll_total_row = self.total_row + 1
        if self.current_row > self.total_row:
            self.current_row = self.total_row

        for army in player_reserve_army_list:
            self.create_army_card(army)

        self.draw_card_list_to_ui((self.showing_army_game_id,))

    def create_army_card(self, army):
        """Create card image for new faction"""
        if army == "new":
            card_id = army
            card_image = self.new_preset_card_image
        else:
            card_id = army.game_id
            character_rect = {}
            for character_header in ("commander", "leader1", "leader2", "leader3"):
                if character_header == "commander":
                    character = army.commander_id
                else:
                    char_index = int(character_header[-1]) - 1
                    character = None
                    if char_index < len(army.army_followers["leader"]) and army.army_followers["leader"][char_index]:
                        character = army.army_followers["leader"][char_index][0]

                if character:
                    character_rect[character_header] = character

            card_image = self.empty_card_image.copy()

            for character_header, character in character_rect.items():
                if not character:
                    character = "empty"
                card_image.blit(self.character_portraits[character]["mini"]["right"],
                                self.card_button_rects[character_header])

        selected_card = card_image.copy()
        draw.rect(selected_card, (250, 250, 180), selected_card.get_rect(),
                  width=int(20 * self.screen_scale_height))

        self.card_list[card_id] = (card_image, selected_card)

    def reset(self):
        GrandListUI.reset(self)
        self.showing_army_game_id = None

    def update(self, dt):
        grand = self.grand
        cursor = self.cursor
        if self.ui_update(dt):
            player_reserve_army_list = grand.current_campaign_state["faction"][grand.player_faction]["reserve"]
            if cursor.scroll_up:
                if self.current_row > 0:
                    self.current_row -= 1
                    self.scroll.change_image(self.current_row, self.scroll_total_row)
                    self.draw_card_list_to_ui((self.showing_army_game_id,))
            elif cursor.scroll_down:
                if self.current_row < self.total_row:
                    self.current_row += 1
                    self.scroll.change_image(self.current_row, self.scroll_total_row)
                    self.draw_card_list_to_ui((self.showing_army_game_id,))
            else:
                text_popup = self.text_popup
                grab_text = self.grab_text
                inside_mouse_pos = Vector2(
                    (cursor.pos[0] - self.rect.topleft[0]),
                    (cursor.pos[1] - self.rect.topleft[1]))

                for rect_index, rect in enumerate(self.card_rects):
                    if rect.collidepoint(inside_mouse_pos) and rect_index + self.current_row < len(self.card_list):
                        index = rect_index + self.current_row
                        inside_card_mouse_pos = Vector2(
                            (inside_mouse_pos[0] - rect.topleft[0]),
                            (inside_mouse_pos[1] - rect.topleft[1]))
                        if index:
                            hover_over_army = player_reserve_army_list[index - 1]
                            for button_key, button_rect in self.card_button_rects.items():
                                if button_rect.collidepoint(inside_card_mouse_pos):
                                    if self.event_press:
                                        if button_key == "delete":
                                            if hover_over_army.game_id == self.showing_army_game_id:
                                                army_setup_ui = grand.reserve_army_setup_ui
                                                army_setup_ui.showing_army_game_id = None
                                                self.showing_army_game_id = None
                                                army_setup_ui.reset(active=False)
                                                grand.grand_character_selector_ui.add(None)
                                                grand.reserve_army_title.change_text("")
                                                grand.army_deploy_management_ui.reset(None)
                                            hover_over_army.remove_army_from_reserve()
                                            self.create_cards_surface()
                                            return
                                        elif button_key == "copy":
                                            copy_commander = hover_over_army.commander_id
                                            if not copy_commander or self.character_list[copy_commander]["Is Unique"]:
                                                copy_commander = ""
                                            copy_army_followers = deepcopy(hover_over_army.army_followers)
                                            for index, leader in enumerate(copy_army_followers["leader"]):
                                                if leader:
                                                    if self.character_list[leader[0]]["Is Unique"]:
                                                        copy_army_followers["leader"][index] = []
                                            hover_over_army = Army(str(uuid4()), grand.player_faction,
                                                                   hover_over_army.culture,
                                                                   copy_commander, copy_army_followers)
                                            player_reserve_army_list.insert(0, hover_over_army)
                                            self.create_cards_surface()
                                            return
                                    else:
                                        if index:
                                            if button_key == "delete":
                                                text_popup.popup(cursor.rect,
                                                                 (grab_text(("ui", "info_text_delete_reserve")), "",
                                                                  grab_text(
                                                                      ("ui", "info_text_delete_reserve_description"))),
                                                                 width_text_wrapper=self.max_description_box_width)
                                                self.add_to_outer_ui_updater(text_popup)
                                            elif button_key == "copy":
                                                text_popup.popup(cursor.rect,
                                                                 (grab_text(("ui", "info_text_copy_reserve")), "",
                                                                  grab_text(
                                                                      ("ui", "info_text_copy_reserve_description"))),
                                                                 width_text_wrapper=self.max_description_box_width)
                                                self.add_to_outer_ui_updater(text_popup)
                                            elif button_key == "commander":
                                                if hover_over_army.commander_id:
                                                    text_popup.popup(cursor.rect,
                                                                     (grab_text(("ui", "info_header_commander")) +
                                                                      grab_text(("character",
                                                                                 hover_over_army.commander_id,
                                                                                 "Name"))),
                                                                     width_text_wrapper=self.max_description_box_width)
                                                    self.add_to_outer_ui_updater(text_popup)
                                            else:
                                                index = int(button_key[-1]) - 1
                                                if hover_over_army.army_followers["leader"][index]:
                                                    text_popup.popup(cursor.rect,
                                                                     (grab_text(("ui", "info_header_leader")) +
                                                                      grab_text(("character",
                                                                                 hover_over_army.army_followers[
                                                                                     "leader"][index][0], "Name"))),
                                                                     width_text_wrapper=self.max_description_box_width)
                                                    self.add_to_outer_ui_updater(text_popup)

                            if self.event_press:
                                # click at card itself
                                army_setup_ui = grand.reserve_army_setup_ui
                                army_setup_ui.showing_army_game_id = hover_over_army.game_id
                                self.showing_army_game_id = hover_over_army.game_id
                                self.create_cards_surface()
                                army_setup_ui.reset(active=True)
                                army_setup_ui.popup("", hover_over_army)
                                grand.reserve_army_title.change_text("", hover_over_army.cost,
                                                                     hover_over_army.total_supply_usage,
                                                                     hover_over_army.leadership,
                                                                     hover_over_army.upkeep)
                                grand.grand_character_selector_ui.add(None)
                        else:
                            if self.event_press:  # click at first new army card, create new reserve army
                                army_setup_ui = grand.reserve_army_setup_ui
                                hover_over_army = Army(str(uuid4()), grand.player_faction, "", "",
                                                       {"leader": [[], [], []],
                                                        "troop": [[], [], [], [], []],
                                                        "air": [[], [], [], [], []]})
                                player_reserve_army_list.insert(0, hover_over_army)

                                self.create_cards_surface()
                                army_setup_ui.showing_army_game_id = hover_over_army.game_id
                                self.showing_army_game_id = hover_over_army.game_id
                                army_setup_ui.reset(active=True)
                                army_setup_ui.popup("", hover_over_army)
                                grand.reserve_army_title.change_text("")
                                self.scroll.change_image(self.current_row, self.scroll_total_row)
                            else:
                                text_popup.popup(cursor.rect,
                                                 (grab_text(("ui", "info_text_new_reserve"))),
                                                 width_text_wrapper=self.max_description_box_width)
                                self.add_to_outer_ui_updater(text_popup)

                        self.draw_card_list_to_ui((self.showing_army_game_id,))
                        return
        elif (cursor.event and not any(item in grand.outer_ui_updater and item.rect.collidepoint(cursor.pos) for
                                       item in grand.army_deploy_uis) and
              not grand.menu_bar_ui.mouse_over and not grand.time_setting_ui.mouse_over):
            # this also cover for reserve army related uis mouse check
            self.remove_from_outer_ui_updater(grand.army_deploy_uis)


class PresetArmyReserveSetup(PresetArmySetupUI, UIOuterGrand):
    # disable player keyboard input for grand

    def __init__(self, pos, layer=10):
        """UI for setting up reserve preset army setup"""
        self._layer = layer
        UIOuterGrand.__init__(self)
        PresetArmySetupUI.__init__(self, pos, True)
        self.rect = self.image.get_rect(topleft=pos)  # reset rect
        self.showing_army_game_id = None

    def change_portrait_selection(self, character_type, new_index):
        self.selected_portrait_index = (character_type, new_index)
        self.reset()
        self.grand.grand_character_selector_ui.add(character_type)

    def change_character(self, slot, character_id, change_selector=False, reset_now=False):
        grand = self.grand
        player_faction_state = grand.current_campaign_state["faction"][grand.player_faction]
        for army in player_faction_state["reserve"]:
            if army.game_id == self.showing_army_game_id:
                if "Commander" in slot:
                    slot = "Commander"
                if "Commander" in slot:
                    follower_type = "commander"
                    army.change_follower(follower_type, 0, character_id, reset_stat=False)
                else:
                    follower_type = slot.lower().split(" ")[0]
                    index = int(slot.split(" ")[-1]) - 1
                    army.change_follower(follower_type, index, character_id, reset_stat=False)

                self.army_preset[slot] = character_id

                if follower_type in ("commander", "leader"):  # redraw reserve army list
                    grand.reserve_army_list_ui.create_cards_surface()

                army.reset_stat(for_reserve_info=True)
                grand.reserve_army_title.change_text("", army.cost, army.total_supply_usage,
                                                     army.leadership, army.upkeep)
                if reset_now:
                    self.reset()
                else:
                    index = 0
                    if "Commander" not in slot:
                        index = int(slot.split(" ")[1]) - 1
                    if character_id:
                        self.image.blit(self.character_portraits[character_id]["setup_ui"],
                                        self.portrait_type_rects[slot.split(" ")[0].lower()][index])
                break

        grand.army_deploy_management_ui.reset(self.showing_army_game_id)

    def reset(self, active=True):
        image = self.image
        image.fill((100, 100, 100))
        if active:
            self.pause = False
            for header in self.army_header:
                character_type = header.split(" ")[0].lower()
                index = 0
                if header != "Commander":
                    index = int(header.split(" ")[1]) - 1
                character = self.army_preset[header]
                rect = self.portrait_type_rects[character_type][index]
                image.blit(self.circle, self.portrait_type_rects[character_type][index])

                if self.selected_portrait_index and self.selected_portrait_index == (character_type, index):
                    image.blit(self.selected_circle, rect)
                if character:
                    image.blit(self.character_portraits[character]["setup_ui"], rect)

            self.grand.army_deploy_management_ui.reset(self.showing_army_game_id)
        else:
            self.pause = True

        self.preset_cost = self.game.showcase_army.cost
        self.preset_supply = self.game.showcase_army.total_supply_usage
        self.preset_leadership = self.game.showcase_army.leadership

    def update(self, dt):
        grand = self.grand
        cursor = self.cursor
        if not self.input_delay:
            if not self.pause:
                for key, pressed in grand.player_key_hold.items():
                    if pressed and key in self.key_hold_method:
                        self.key_hold_method[key]()
                        self.input_delay = 0.15
        else:
            self.input_delay -= dt
            if self.input_delay < 0:
                self.input_delay = 0

        if self.ui_update(dt):
            if not self.pause:
                inside_mouse_pos = Vector2(
                    (cursor.pos[0] - self.rect.topleft[0]),
                    (cursor.pos[1] - self.rect.topleft[1]))
                for character_type in ("commander", "leader", "troop", "air"):
                    for index, rect in enumerate(self.portrait_type_rects[character_type]):
                        if rect.collidepoint(inside_mouse_pos):
                            if self.event_press:
                                self.change_portrait_selection(character_type, index)
                            elif self.event_alt_press:
                                self.change_portrait_selection(character_type, index)
                                self.change_character(character_type.capitalize() + " " +
                                                      str(index + 1),
                                                      None)
                                if character_type in ("commander", "leader"):
                                    grand.reserve_army_list_ui.create_cards_surface()
                                self.change_portrait_selection(character_type, index)
                            else:
                                if character_type == "commander":
                                    character = self.army_preset[character_type.capitalize()]
                                else:
                                    character = self.army_preset[character_type.capitalize() + " " + str(index + 1)]

                                if character:
                                    character_name_text = self.grab_text(("character", character, "Name"))
                                else:
                                    character_name_text = self.grab_text(("ui", "info_text_empty_" + character_type))
                                    if character_type == "commander":
                                        character_name_text = (character_name_text,
                                                               self.grab_text(("ui", "warn_grand_no_commander")))
                                    else:
                                        character_name_text = (character_name_text,
                                                               self.grab_text(("ui", "warn_empty_slot")))

                                self.text_popup.popup(cursor.rect, character_name_text)
                                self.add_to_outer_ui_updater(self.text_popup)
                            return


class PresetArmyGrandCharacterSelector(CharacterSelector, UIOuterGrand):
    def __init__(self, pos, layer=10):
        """UI for setting up reserve preset army setup"""
        self._layer = layer
        UIOuterGrand.__init__(self)
        CharacterSelector.__init__(self, pos)
        self.rect = self.image.get_rect(topleft=pos)  # reset rect
        self.scroll.rect.topright = self.rect.topright  # reset scroll rect position

    def add(self, character_type):
        grand = self.grand
        true_selector_character_list = ()
        player_faction_state = grand.current_campaign_state["faction"][grand.player_faction]
        if character_type in ("commander", "leader"):
            selector_character_list = player_faction_state["recruit"]["leader"].copy()
            # add unique hero
            selector_character_list += [character for character, character_state in
                                        player_faction_state["character"].items() if not character_state[0] and
                                        self.character_list[character]["Is Leader"]]
            if character_type == "commander":  # exclude leader that cannot be commander
                selector_character_list = [value for value in selector_character_list
                                           if not self.character_list[value]["No Commander"]]

            # sort characters, based on unique leader, common leader
            true_selector_character_list = [item for item in selector_character_list if
                                            self.character_list[item]["Is Unique"]]
            true_selector_character_list += [item for item in selector_character_list if
                                             self.character_list[item][
                                                 "Is Leader"] and item not in true_selector_character_list]
        elif character_type:  # ground or air troop
            true_selector_character_list = player_faction_state["recruit"][character_type].copy()

        self.selector_character_list = true_selector_character_list

        additional_character = len(self.selector_character_list) - self.max_total_character_show
        if additional_character < 0:
            additional_character = 0
        self.total_row = ceil(additional_character / 6)
        self.scroll_total_row = self.total_row + 1
        self.current_row = 0  # reset showing row
        self.scroll.change_image(self.current_row, self.scroll_total_row)
        self.draw_card_list_to_ui()

    def update(self, dt):
        grand = self.grand
        cursor = self.cursor
        if self.ui_update(dt):
            if cursor.scroll_up:
                if self.current_row > 0:
                    self.current_row -= 1
                    self.scroll.change_image(self.current_row, self.scroll_total_row)
                    self.draw_card_list_to_ui()
            elif cursor.scroll_down:
                if self.current_row < self.total_row:
                    self.current_row += 1
                    self.scroll.change_image(self.current_row, self.scroll_total_row)
                    self.draw_card_list_to_ui()

            inside_mouse_pos = Vector2(
                (cursor.pos[0] - self.rect.topleft[0]),
                (cursor.pos[1] - self.rect.topleft[1]))
            start_index = (self.current_row * 6)
            for index, rect in enumerate(self.portrait_rects):
                if rect.collidepoint(inside_mouse_pos):
                    shown_index = index + start_index
                    if shown_index < len(self.selector_character_list):
                        character_id = self.selector_character_list[shown_index]
                        character_data = self.character_list[character_id]
                        if self.event_press:
                            army_setup_ui = grand.reserve_army_setup_ui
                            selected_portrait = army_setup_ui.selected_portrait_index
                            if selected_portrait:
                                army_setup_ui.change_character(selected_portrait[0].capitalize() + " " +
                                                               str(selected_portrait[1] + 1),
                                                               character_id)
                                if selected_portrait[0] in ("leader", "commander"):
                                    self.add(selected_portrait[0])  # reset character list to update hero adding if any
                        elif self.event_alt_press:
                            pass
                        elif self.event_middle_mouse_press:
                            grand.pin_text_popup()
                        else:
                            char_stat = self.grab_character_stat_text(character_id, character_data,
                                                                      grand.race_list[character_data["Race"]],
                                                                      culture_state=grand.current_campaign_state["faction"][grand.player_faction]["culture"],
                                                                      include_recruit_building=True)

                            self.text_popup.popup(cursor.rect, char_stat,
                                                  width_text_wrapper=int(1000 * self.screen_scale_width),
                                                  pinnable=True)

                            self.add_to_outer_ui_updater(self.text_popup)

                    return


class TechnologyManagement(UIOuterGrand):
    def __init__(self):
        self._layer = 5
        UIOuterGrand.__init__(self)
        self.image = Surface((600 * self.screen_scale_width, 80 * self.screen_scale_height), SRCALPHA)
        self.font = self.game.generic_ui_font

    def update(self, dt):
        pass


class CultureManagement(GrandListUI, UIOuterGrand):
    add_culture_portrait = FactionCultureList.add_culture_portrait
    get_culture_stat = FactionCultureList.get_culture_stat

    def __init__(self):
        self._layer = 5

        UIOuterGrand.__init__(self)
        self.font = self.game.medium_generic_ui_font
        self.cache_value_text_font = self.game.cache_font_text[self.font]
        self.culture_icons = self.grand.culture_icons
        self.image = Surface((1800 * self.screen_scale_width, 1500 * self.screen_scale_height))
        self.image.fill((150, 150, 150))

        self.info_button_rect = self.grand_ui_images["info"].get_rect(topright=(
            self.image.get_width() - (100 * self.screen_scale_width), 0))
        self.image.blit(self.grand_ui_images["info"], self.info_button_rect)

        self.base_image = self.image.copy()
        self.rect = self.image.get_rect(center=self.screen_center)
        GrandListUI.__init__(self)
        self.empty_card_image = Surface((2000 * self.screen_scale_width, 250 * self.screen_scale_height))
        self.empty_card_image.fill((200, 200, 200))
        draw.rect(self.empty_card_image, (110, 0, 0), self.empty_card_image.get_rect(),
                  width=int(10 * self.screen_scale_height))
        card_center_y = self.empty_card_image.get_rect().centery

        self.card_button_rects = {"portrait": self.culture_icons["default"]["tiny"].get_rect(
            midleft=(100 * self.screen_scale_width, card_center_y))}
        self.card_button_rects |= {
            policy: self.grand_ui_images["policy_" + policy].get_rect(center=(
                ((200 * (index + 1)) + 600) * self.screen_scale_width, card_center_y))
            for index, policy in enumerate(Culture_Policy_Integration.keys())}
        selected_policy_size = self.card_button_rects[tuple(self.card_button_rects.keys())[-1]].size
        self.selected_policy_image = Surface((selected_policy_size[0] * 1.2, selected_policy_size[1] * 1.2), SRCALPHA)
        draw.circle(self.selected_policy_image, (255, 255, 255), self.selected_policy_image.get_rect().center,
                    self.selected_policy_image.get_width() / 2)

        self.max_row = 5
        self.max_row_show = 1  # trick the scroller to use additional row instead of total

        self.card_rects = [self.empty_card_image.get_rect(topleft=(0, (250 + (250 * y)) * self.screen_scale_height)) for
                           y in range(self.max_row)]

    def create_cards_surface(self):
        self.card_list = {}
        faction_culture_state = self.grand.current_campaign_state["faction"][self.grand.player_faction]["culture"]
        self.total_row = ceil(len(faction_culture_state) / (len(self.card_rects) - 1))
        if self.total_row == 1:
            self.total_row = 0
        self.scroll_total_row = self.total_row + 1
        if self.current_row > self.total_row:
            self.current_row = self.total_row

        for culture, culture_state in faction_culture_state.items():
            self.create_culture_card(culture, culture_state)
        self.draw_card_list_to_ui()

    def create_culture_card(self, culture, culture_state):
        """Create card image for culture"""
        card_image = self.empty_card_image.copy()

        for key, rect in self.card_button_rects.items():
            if key == "portrait":
                culture_value = self.get_culture_stat(culture, self.grand.current_campaign_state["faction"][
                    self.grand.player_faction])
                self.add_culture_portrait(card_image, culture, culture_value, rect.topleft)
                # card_image.blit(self.culture_icons[culture]["culture_ui"], rect)
            else:
                if culture_state["policy"] == key:  # add selected image
                    card_image.blit(self.selected_policy_image, self.selected_policy_image.get_rect(center=rect.center))
                card_image.blit(self.grand_ui_images["policy_" + key], rect)

        self.card_list[culture] = (card_image, card_image)

    def update(self, dt):
        grand = self.grand
        if self.ui_update(dt):
            cursor = self.cursor
            if cursor.scroll_up:
                if self.current_row > 0:
                    self.current_row -= 1
                    self.scroll.change_image(self.current_row, self.scroll_total_row)
                    self.draw_card_list_to_ui()
            elif cursor.scroll_down:
                if self.current_row < self.total_row:
                    self.current_row += 1
                    self.scroll.change_image(self.current_row, self.scroll_total_row)
                    self.draw_card_list_to_ui()
            else:
                inside_mouse_pos = Vector2(
                    (cursor.pos[0] - self.rect.topleft[0]),
                    (cursor.pos[1] - self.rect.topleft[1]))
                if self.info_button_rect.collidepoint(inside_mouse_pos):
                    text_popup = self.text_popup
                    grab_text = self.grab_text
                    text_popup.popup(cursor.rect,
                                     (grab_text(("ui", "info_text_culture_management")), "",
                                      grab_text(("ui", "info_text_culture_management_description")), "",
                                      grab_text(("ui", "info_text_culture_management_description2"))),
                                     width_text_wrapper=self.max_description_box_width)
                    self.add_to_outer_ui_updater(text_popup)
                else:
                    for rect_index, rect in enumerate(self.card_rects):
                        if rect.collidepoint(inside_mouse_pos):
                            index = rect_index + self.current_row
                            inside_card_mouse_pos = Vector2(
                                (inside_mouse_pos[0] - rect.topleft[0]),
                                (inside_mouse_pos[1] - rect.topleft[1]))
                            player_state_culture = \
                                grand.current_campaign_state["faction"][grand.player_faction]["culture"]
                            if index < len(player_state_culture):
                                for button_key, button_rect in self.card_button_rects.items():
                                    if button_rect.collidepoint(inside_card_mouse_pos):
                                        if self.event_press:
                                            if button_key not in ("portrait", "info"):
                                                culture = tuple(player_state_culture.keys())[index]
                                                if player_state_culture[culture]["policy"] != button_key:
                                                    player_state_culture[culture]["policy"] = button_key
                                                    grand.faction_culture_list_ui.culture_change()
                                                    self.create_culture_card(culture, player_state_culture[culture])
                                                    self.draw_card_list_to_ui()
                                        elif self.event_middle_mouse_press:
                                            grand.pin_text_popup()
                                        else:
                                            text_popup = self.text_popup
                                            grab_text = self.grab_text
                                            if button_key == "portrait":
                                                player_state_culture = \
                                                    grand.current_campaign_state["faction"][grand.player_faction]["culture"]
                                                culture = tuple(player_state_culture.keys())[index]
                                                text = [grab_text(("culture", culture, "Name")), "",
                                                        grab_text(("culture", culture, "Description"))]

                                                this_culture_coexistence_modifier = grand.culture_list[culture][
                                                    "Coexistence Modifier"]
                                                like_list = []
                                                hate_list = []
                                                if this_culture_coexistence_modifier:
                                                    text.append("")
                                                    for key, value in this_culture_coexistence_modifier.items():
                                                        if value < 0:
                                                            hate_list.append(key)
                                                        else:
                                                            like_list.append(key)
                                                if like_list:
                                                    text.append([grab_text(("ui", "info_header_coexist_like"))] + [
                                                        {grab_text(("culture", item, "Name")):
                                                             grand.sprite_data.culture_icons[item]["text"]} for item in like_list])
                                                if hate_list:
                                                    text.append([grab_text(("ui", "info_header_coexist_hate"))] + [
                                                        {grab_text(("culture", item, "Name")): grand.sprite_data.culture_icons[item]["text"]} for item in hate_list])
                                                text_popup.popup(cursor.rect, text,
                                                                 width_text_wrapper=self.max_description_box_width,
                                                                 pinnable=True)
                                                self.add_to_outer_ui_updater(text_popup)
                                            else:
                                                text = [grab_text(("ui", "info_text_culture_" + button_key)), "",
                                                        grab_text(
                                                            ("ui", "info_text_culture_" + button_key + "_description")),
                                                        "",
                                                        grab_text(("ui", "info_header_integration_capacity")) +
                                                        str(convert_modifier_number_to_percent_text(
                                                            Culture_Policy_Integration[button_key]) + "%")]
                                                text_popup.popup(cursor.rect, text,
                                                                 width_text_wrapper=self.max_description_box_width)

                                                self.add_to_outer_ui_updater(text_popup)
                                        return
                            return

        elif self.cursor.event and not grand.faction_culture_list_ui.mouse_over and not grand.time_setting_ui.mouse_over:
            self.remove_from_outer_ui_updater(grand.culture_management_uis)


class ArmyDeployManagement(UIOuterGrand):
    def __init__(self, pos):
        self._layer = 9
        UIOuterGrand.__init__(self)
        self.font = self.game.generic_ui_font
        self.header_font = self.game.large_generic_ui_font
        self.image = Surface((int(self.screen_width * 0.72), int(280 * self.screen_scale_height)), SRCALPHA)
        self.image.fill((150, 150, 150))
        self.image_center_x = self.image.get_width() / 2
        self.showing_army_game_id = None

        self.rect = self.image.get_rect(bottomleft=pos)
        self.player_selected_region = None
        self.button_rects = {"deploy": self.grand_ui_images["deploy_button"].get_rect(
            bottomright=(self.image.get_width(), self.image.get_height()))}

        self.portrait_button_rects = []
        self.portrait_button_showing = [None] * 14
        for portrait_button_index in range(14):
            self.portrait_button_rects.append(self.character_portraits["default"]["tiny"]["right"].get_rect(
                topleft=(
                (50 + (180 * portrait_button_index)) * self.screen_scale_width, 100 * self.screen_scale_height)))

        for index, rect in enumerate(self.portrait_button_rects):
            self.button_rects[index] = rect

        self.base_image = self.image.copy()

    def reset(self, army_game_id):
        grand = self.grand
        self.showing_army_game_id = army_game_id

        self.image = self.base_image.copy()
        image = self.image

        self.player_selected_region = grand.region_management_ui.player_selected_region

        region_name_surface = text_render_with_bg(self.grab_text(("region", self.player_selected_region, "Name")),
                                                  self.header_font)
        region_name_rect = region_name_surface.get_rect(topleft=(20 * self.screen_scale_width,
                                                                 20 * self.screen_scale_height))
        image.blit(region_name_surface, region_name_rect)

        self.portrait_button_showing = [None] * 14

        if army_game_id:
            for army in grand.current_campaign_state["faction"][grand.player_faction]["reserve"]:
                if army.game_id == army_game_id:
                    army.current_region = self.player_selected_region
                    army.check_assemble()
                    army.reset_stat(for_reserve_info=True)
                    if army.commander_id:
                        image.blit(self.character_portraits[army.commander_id]["tiny"]["right"],
                                   self.portrait_button_rects[0])
                        number_text = make_long_text(("0", self.grand_ui_images["turn"]), self.header_font,
                                                     with_texture=(None, ((20, 20, 20), (255, 255, 255), 2)))
                        image.blit(number_text, number_text.get_rect(
                            midtop=self.portrait_button_rects[0].center))
                        self.portrait_button_showing[0] = (army.commander_id, self.player_selected_region)

                    if army.can_assemble:
                        text_surface = text_render_with_bg(" (" +
                            self.grab_text(("ui", "info_header_assemble_complete_time")) + str(
                                max(army.can_assemble.values())) + " " + self.grab_text(
                                ("ui", "info_text_phases")) + ")", self.header_font)
                        image.blit(text_surface, text_surface.get_rect(topleft=region_name_rect.topright))
                    else:
                        text_surface = text_render_with_bg(" (" +
                                                           self.grab_text(("ui",
                                                                           "info_header_assemble_complete_time")) + "0 " + self.grab_text(
                            ("ui", "info_text_phases")) + ")", self.header_font)
                        image.blit(text_surface, text_surface.get_rect(topleft=region_name_rect.topright))

                    follower_index = 1
                    for header in army.army_followers:
                        for index, follower in enumerate(army.army_followers[header]):
                            if follower and follower[0]:
                                image.blit(self.character_portraits[follower[0]]["tiny"]["right"],
                                           self.portrait_button_rects[follower_index])

                                found_assemble = False
                                for assemble_follower, assemble_time in army.can_assemble.items():
                                    # get assemble number for follower than can be assembled
                                    if assemble_follower[0] == header and assemble_follower[1] == index:
                                        self.portrait_button_showing[follower_index] = (
                                            follower[0], self.grab_text(("region", assemble_follower[2], "Name")))
                                        found_assemble = True
                                        number_text = make_long_text((self.grab_text(str(int(assemble_time / Phase_In_Turn))),
                                                                      self.grand_ui_images["turn"]), self.header_font,
                                                                     with_texture=(None, ((20, 20, 20), (255, 255, 255), 2)))
                                        image.blit(number_text, number_text.get_rect(
                                            midtop=self.portrait_button_rects[follower_index].center))
                                        break
                                if not found_assemble:
                                    self.portrait_button_showing[follower_index] = (
                                        follower[0], self.grab_text(("ui", "info_text_cannot_assemble")))
                                    image.blit(self.character_portraits["uncallable"]["tiny"]["right"],
                                               self.portrait_button_rects[follower_index])

                                follower_index += 1
                    break

            image.blit(self.grand_ui_images["deploy_button"], self.button_rects["deploy"])

    def update(self, dt):
        cursor = self.cursor
        grand = self.grand
        current_campaign_state = grand.current_campaign_state
        player_faction_state = current_campaign_state["faction"][grand.player_faction]
        army_setup_ui = grand.reserve_army_setup_ui

        if self.ui_update(dt):
            inside_mouse_pos = Vector2(
                (cursor.pos[0] - self.rect.topleft[0]),
                (cursor.pos[1] - self.rect.topleft[1]))
            for button_key, rect in self.button_rects.items():
                if rect.collidepoint(inside_mouse_pos):
                    if self.event_press:
                        if button_key == "deploy":
                            reserve_list_ui = grand.reserve_army_list_ui
                            for army in player_faction_state["reserve"]:
                                if army.game_id == army_setup_ui.showing_army_game_id:
                                    if army.commander_id:  # can only deploy if army has commander
                                        army.deploy_from_reserve(self.player_selected_region,
                                                                 grand.deploy_supply_value_box.value)
                                        army_setup_ui.showing_army_game_id = None
                                        reserve_list_ui.showing_army_game_id = None
                                        army_setup_ui.reset(active=False)
                                        grand.grand_character_selector_ui.add(None)
                                        self.reset(None)
                                        grand.reserve_army_title.change_text("")
                                        reserve_list_ui.create_cards_surface()
                                        grand.region_management_ui.change_selected_region(None)
                                    return
                    elif self.event_middle_mouse_press:
                        if type(button_key) is int:
                            grand.pin_text_popup()
                    else:
                        text_popup = self.text_popup
                        grab_text = self.grab_text
                        if button_key == "deploy":
                            text_popup.popup(cursor.rect,
                                             grab_text(("ui", "info_text_deploy_army")),
                                             width_text_wrapper=self.max_description_box_width)
                            self.add_to_outer_ui_updater(text_popup)
                        elif type(button_key) is int:  # portrait
                            character_deploy_info = self.portrait_button_showing[button_key]
                            if character_deploy_info:
                                text_popup.popup(cursor.rect,
                                                 (grab_text(("character", character_deploy_info[0], "Name")),
                                                  grab_text(("ui", "info_header_recruit_from")) +
                                                  character_deploy_info[1]),
                                                 width_text_wrapper=self.max_description_box_width)
                                self.add_to_outer_ui_updater(text_popup)
                    return


class DeploySupplySliderMenu(SliderMenu, UIOuterGrand):
    def __init__(self, bar_images, button_images, pos, value):
        UIOuterGrand.__init__(self)
        SliderMenu.__init__(self, bar_images, button_images, pos, value, layer=11)

    def update(self, dt):
        SliderMenu.update(self, dt)
        self.grand.deploy_supply_value_box.change_value(self.value * 100)


class RegionManagement(UIOuterGrand):
    def __init__(self):
        self._layer = 7
        UIOuterGrand.__init__(self)
        self.culture_icons = self.grand.sprite_data.culture_icons
        self.building_list = self.grand.stat_data.building_list
        self.strategy_icons = self.grand.strategy_icons
        self.font = self.game.large_generic_ui_font
        self.header_font = self.game.battle_timer_font
        self.player_selected_region = None
        self.selected_building_index = None
        self.appear_repair_button = False
        self.appear_raze_button = False
        self.appear_pillage_button = False
        self.image = Surface((1500 * self.screen_scale_width, 1000 * self.screen_scale_height))
        self.image.fill((150, 150, 150))

        self.unavailable_building_icon = self.building_portraits["unavailable"]["building_ui"]
        default_build_image_slot = self.building_portraits["default"]["building_ui"]
        self.building_slot_rects = ([default_build_image_slot.get_rect(
            center=(1000 * self.screen_scale_width, 500 * self.screen_scale_height))] +
                                    [default_build_image_slot.get_rect(center=(pos[0] * self.screen_scale_width,
                                                                               pos[1] * self.screen_scale_height))
                                     for pos in ((700, 200), (1000, 200), (1300, 200),
                                                 (700, 500), (1300, 500),
                                                 (700, 800), (1000, 800), (1300, 800))])

        self.resource_text_pos = {"gold_income": (150 * self.screen_scale_width, 150 * self.screen_scale_height),
                                  "supply_income": (150 * self.screen_scale_width, 250 * self.screen_scale_height),
                                  "happiness": (150 * self.screen_scale_width, 350 * self.screen_scale_height)}
        for key, pos in self.resource_text_pos.items():
            icon = self.grand_ui_images[key.replace("_income", "")]
            self.image.blit(icon, icon.get_rect(center=(50 * self.screen_scale_width, pos[1])))

        region_influence_surface = text_render_with_bg(self.grab_text(("ui", "info_header_influence_region")),
                                                       self.header_font)
        self.image.blit(region_influence_surface, region_influence_surface.get_rect(center=(
            250 * self.screen_scale_width, 450 * self.screen_scale_height)))

        culture_coa = self.culture_icons["default"]["tiny"]
        self.culture_coa_rects = [culture_coa.get_rect(topleft=(
            (50 + (250 * col)) * self.screen_scale_width, (500 + (200 * row)) * self.screen_scale_height)) for row in
            range(3) for
            col in range(2)]

        self.building_button_rects = {}

        self.rect = self.image.get_rect(bottomleft=(0, self.screen_height))

        self.repair_button = self.grand_ui_images["building_repair"]
        self.raze_button_rect = self.grand_ui_images["building_raze"]

        self.repair_button_rect = self.repair_button.get_rect()

        self.base_image = self.image.copy()
        self.before_selected_image = self.base_image.copy()

    def add_building_icon(self, index, building_state):
        image = self.image
        building_portraits = self.building_portraits
        if building_state[0] in building_portraits:
            building_icon = building_portraits[building_state[0]]["building_ui"]
        else:
            building_icon = building_portraits["default"]["building_ui"]

        image.blit(building_icon, self.building_slot_rects[index])
        additional_building_type_file_head = ""
        if self.building_list[building_state[0]]["Type"] == "unique":
            additional_building_type_file_head = "unique_"

        if not building_state[1]:  # damaged building
            image.blit(building_portraits[additional_building_type_file_head + "damaged"]["building_ui"],
                       self.building_slot_rects[index])
        if not building_state[3]:  # building not satisfy requirement
            image.blit(building_portraits[additional_building_type_file_head + "unavailable"]["building_ui"],
                       self.building_slot_rects[index])
        if building_state[2]:  # building on progress with something
            image.blit(building_portraits[additional_building_type_file_head + "progress"]["building_ui"],
                       self.building_slot_rects[index])
            if building_state[1] == "raze":
                image.blit(building_portraits["unavailable_raze"]["building_ui"],
                           self.building_slot_rects[index])
            elif building_state[1] == "pillage":
                image.blit(building_portraits["unavailable_pillage"]["building_ui"],
                           self.building_slot_rects[index])
            else:  # repair
                image.blit(building_portraits["unavailable_repair"]["building_ui"],
                           self.building_slot_rects[index])

            turn_left = self.header_font.render(str(building_state[2]), True, (255, 255, 255))
            image.blit(turn_left, turn_left.get_rect(midbottom=self.building_slot_rects[index].midbottom))

    def change_selected_region(self, region, reset=False):
        if self.player_selected_region != region or reset:
            grand = self.grand
            self.selected_building_index = None
            self.player_selected_region = region
            if not grand.region_management_tab_button.selected:
                grand.region_management_tab_button.selected = True
                grand.region_management_tab_button.activate_toggle()
            self.remove_from_outer_ui_updater(self.grand.building_management_ui)

        self.building_button_rects = {}
        self.appear_repair_button = False
        self.appear_raze_button = False
        self.appear_pillage_button = False

        if region:
            self.image = self.base_image.copy()
            for index, building in enumerate(self.grand.current_campaign_state["region"][region]["building"]):
                self.add_building_icon(index, building)

            region_name_surface = text_render_with_bg(self.grab_text(("region", region, "Name")), self.header_font)
            self.image.blit(region_name_surface, region_name_surface.get_rect(midtop=(
                300 * self.screen_scale_width, 10 * self.screen_scale_height)))

            self.before_selected_image = self.image.copy()
            self.update_region_stat()
            if self.selected_building_index is not None:
                self.change_selected_building(self.selected_building_index)
            self.add_to_outer_ui_updater(self.grand.region_management_uis)
        else:
            self.remove_from_outer_ui_updater(self.grand.all_region_management_uis)

    def update_region_stat(self):
        region = self.player_selected_region
        campaign_region_state = self.grand.current_campaign_state["region"]
        resource = campaign_region_state[region]["income"]
        culture = campaign_region_state[region]["culture"]
        for key, pos in self.resource_text_pos.items():
            text_surface = text_render_with_bg(add_plus_to_number(int(resource[key])), self.font)
            self.image.blit(text_surface, text_surface.get_rect(midleft=pos))

        for index, culture_id in enumerate(culture):
            self.image.blit(self.culture_icons[culture_id]["tiny"], self.culture_coa_rects[index])
            text_surface = text_render_with_bg(add_plus_to_number(int(culture[culture_id])), self.font)
            self.image.blit(text_surface, text_surface.get_rect(bottomright=self.culture_coa_rects[index].bottomright))

    def change_selected_building(self, building_index):
        self.image = self.before_selected_image.copy()
        self.update_region_stat()
        self.building_button_rects = {}
        self.appear_repair_button = False
        self.appear_raze_button = False
        self.appear_pillage_button = False
        if self.selected_building_index is not None:
            # reset previous selected building icon
            self.add_building_icon(self.selected_building_index,
                                   self.grand.current_campaign_state["region"][self.player_selected_region]["building"][
                                       self.selected_building_index])
        self.remove_from_outer_ui_updater(self.grand.building_management_ui)
        building_state = self.grand.current_campaign_state["region"][self.player_selected_region]["building"][
            building_index]

        if building_state[1] is True and not building_state[2]:
            building = building_state[0]
            building_stat = self.building_list[building]
            self.grand.building_management_ui.player_selected_region = self.player_selected_region
            if building_state[3]:
                self.grand.building_management_ui.change_selected_building(building_index)
            if building_stat["Cost"]:
                # building has cost, add pillage button
                self.building_button_rects["pillage"] = self.grand_ui_images["building_repair"].get_rect(
                    midbottom=self.building_slot_rects[building_index].midtop)
                self.image.blit(self.grand_ui_images["building_pillage"], self.building_button_rects["pillage"])
                self.appear_pillage_button = True

            if building_stat["Precede"]:
                # add raze button if building can be downgrade
                self.building_button_rects["raze"] = self.grand_ui_images["building_repair"].get_rect(
                    midbottom=self.building_slot_rects[building_index].topright)
                self.image.blit(self.grand_ui_images["building_raze"], self.building_button_rects["raze"])
                self.appear_raze_button = True
        else:
            if not building_state[1]:  # add repair button
                self.building_button_rects["repair"] = self.grand_ui_images["building_repair"].get_rect(
                    midbottom=self.building_slot_rects[building_index].topleft)
                self.image.blit(self.grand_ui_images["building_repair"], self.building_button_rects["repair"])
                self.appear_repair_button = True

        selected_icon = self.building_portraits["selected"]["building_ui"]
        self.image.blit(selected_icon, self.building_slot_rects[building_index])

        self.selected_building_index = building_index

    def popup_building_info(self, building, building_state=(), can_build=True):
        building_stat = self.building_list[building]
        grab_text = self.grab_text
        building_info_text = [grab_text(("building", building, "Name")), "", ]

        if not can_build:
            building_info_text.append((grab_text(("ui", "info_text_cannot_build"))))

        if building_state:
            add_empty_line_at_the_end = False
            if building_state[2]:
                add_empty_line_at_the_end = True
                building_info_text.append((grab_text(("ui", "info_text_building_change"))))
            if not building_state[1]:
                add_empty_line_at_the_end = True
                building_info_text.append((grab_text(("ui", "info_text_building_damaged"))))
            if not building_state[3]:
                add_empty_line_at_the_end = True
                building_info_text.append((grab_text(("ui", "info_text_building_inactive"))))
            if add_empty_line_at_the_end:
                building_info_text.append("")

        building_info_text += [(grab_text(("ui", "info_header_cost")) + str(building_stat["Cost"]),
                                self.grand_ui_images["gold"]),
                               (grab_text(("ui", "info_header_build_time")) + str(building_stat["Build Time"]),
                                self.grand_ui_images["turn"])]

        precede_building = building_stat["Precede"]
        if precede_building:
            building_info_text += [(grab_text(("ui", "info_header_precede")),
                                    {self.grab_text(("building", precede_building, "Name")):
                                         self.building_portraits[precede_building]["tiny"]} if
                                    precede_building in self.building_portraits else
                                    {self.grab_text(("building", precede_building, "Name")):
                                         self.building_portraits["default"]["tiny"]})]

        if building_stat["Requirement"]:
            require_text = [grab_text(("ui", "info_header_requirement"))]
            for require_building in building_stat["Requirement"]:
                require_text.append({grab_text(("building", require_building, "Name")):
                                         self.building_portraits[require_building]["tiny"] if
                                         require_building in self.building_portraits else
                                         self.building_portraits["default"]["tiny"]})
            building_info_text.append(require_text)

        for other_stat in ("Gold Income", "Supply Income", "Happiness"):
            if building_stat[other_stat]:
                building_info_text.append((grab_text(("ui", "info_header_" + other_stat.lower().replace(" ", "_"))) +
                             add_plus_to_number(str(building_stat[other_stat])),
                             self.grand_ui_images[other_stat.lower().split(" ")[0]]))

        if building_stat["Income Boost"]:
            boost_text = [grab_text(("ui", "info_header_income_boost"))]
            for boost_stat, value in building_stat["Income Boost"].items():
                boost_text.append((add_plus_to_number(convert_modifier_number_to_percent_text(value))) + "%")
                boost_text.append(self.grand_ui_images[boost_stat])
                boost_text.append(" ")
            building_info_text.append(boost_text)

        if building_stat["Influence"]:
            building_info_text.append((grab_text(("ui", "info_header_influence")) +
                         add_plus_to_number(str(building_stat["Influence"])),
                         self.culture_icons[building_stat["Culture"]]["text"]))

        garrison = False
        garrison_text = [grab_text(("ui", "info_header_garrison"))]
        garrison_count = {}

        for garrison_stat in ("Leader Garrison", "Troop Garrison", "Air Garrison"):
            for item in building_stat[garrison_stat]:
                garrison_count[item] = garrison_count.get(item, 0) + 1

        for key, value in garrison_count.items():
            garrison_text.append("x" + str(value))
            garrison_text.append({grab_text(("character", key, "Name")):
                                      self.character_portraits[key]["small"]["right"]})
            garrison = True

        if garrison:
            building_info_text.append(garrison_text)

        if building_stat["Garrison Strategy"]:
            building_info_text += [grab_text(("ui", "info_header_garrison_strategy")),
                                   {grab_text(("strategy", building_stat["Garrison Strategy"], "Name")):
                                        self.strategy_icons[building_stat["Garrison Strategy"]]}]

        recruit = False
        recruit_text = [grab_text(("ui", "info_header_recruit"))]
        for recruit_stat in ("Leader Recruit", "Troop Recruit", "Air Recruit"):
            for item in building_stat[recruit_stat]:
                recruit_text.append({grab_text(("character", item, "Name")):
                                         self.character_portraits[item]["small"]["right"]})
                recruit = True
        if recruit:
            building_info_text.append(recruit_text)

        self.text_popup.popup(self.cursor.rect, building_info_text,
                              width_text_wrapper=self.max_description_box_width, pinnable=True)
        self.add_to_outer_ui_updater(self.text_popup)

    def update(self, dt):
        grand = self.grand
        if self.ui_update(dt):
            current_campaign_state = grand.current_campaign_state
            player_faction = grand.player_faction
            cursor = self.cursor
            inside_mouse_pos = Vector2(
                (cursor.pos[0] - self.rect.topleft[0]),
                (cursor.pos[1] - self.rect.topleft[1]))
            if self.appear_repair_button and self.building_button_rects["repair"].collidepoint(inside_mouse_pos):
                if self.event_press:
                    building_state = current_campaign_state["region"][self.player_selected_region]["building"][
                        self.selected_building_index]
                    building = building_state[0]
                    building_stat = self.building_list[building]
                    if (building_stat["Cost"] <=
                            current_campaign_state["faction"][player_faction]["gold"]):
                        grand.start_building_construction_or_repair(player_faction,
                                                                    self.player_selected_region,
                                                                    self.selected_building_index,
                                                                    building)
                else:
                    self.text_popup.popup(cursor.rect.bottomright,
                                          (self.grab_text(("ui", "info_text_repair")), "",
                                           self.grab_text(("ui", "info_text_repair_description"))),
                                          width_text_wrapper=self.max_description_box_width)
                    self.add_to_outer_ui_updater(self.text_popup)
                return
            elif self.appear_raze_button and self.building_button_rects["raze"].collidepoint(inside_mouse_pos):
                if self.event_press:
                    grand.start_building_raze_or_pillage(player_faction,
                                                         self.player_selected_region,
                                                         self.selected_building_index,
                                                         current_campaign_state["region"][
                                                             self.player_selected_region]["building"][
                                                             self.selected_building_index][0])
                else:
                    self.text_popup.popup(cursor.rect.bottomright,
                                          (self.grab_text(("ui", "info_text_raze")), "",
                                           self.grab_text(("ui", "info_text_raze_description"))),
                                          width_text_wrapper=self.max_description_box_width)
                    self.add_to_outer_ui_updater(self.text_popup)
                return
            elif self.appear_pillage_button and self.building_button_rects["pillage"].collidepoint(inside_mouse_pos):
                if self.event_press:
                    grand.start_building_raze_or_pillage(player_faction, self.player_selected_region,
                                                         self.selected_building_index,
                                                         current_campaign_state["region"][
                                                             self.player_selected_region]
                                                         ["building"][
                                                             self.selected_building_index][0],
                                                         pillage=True)
                else:
                    self.text_popup.popup(cursor.rect.bottomright,
                                          (self.grab_text(("ui", "info_text_pillage")), "",
                                           self.grab_text(("ui", "info_text_pillage_description"))),
                                          width_text_wrapper=self.max_description_box_width)
                    self.add_to_outer_ui_updater(self.text_popup)
                return

            if self.player_selected_region:
                region_buildings = current_campaign_state["region"][self.player_selected_region]["building"]
                for building_index, rect in enumerate(self.building_slot_rects):
                    if rect.collidepoint(inside_mouse_pos) and building_index < len(region_buildings):
                        region_building_state = region_buildings[building_index]
                        if self.event_press:
                            self.change_selected_building(building_index)
                        elif self.event_middle_mouse_press:
                            grand.pin_text_popup()
                        elif self.event_alt_press:
                            if region_building_state[1] is False or (
                                    region_building_state[1] is True and region_building_state[2]):
                                # stop construction or repair on damaged building
                                grand.cancel_building_construction_or_repair(player_faction,
                                                                             self.player_selected_region,
                                                                             building_index,
                                                                             region_building_state[0])
                            elif region_building_state[1] is not True:  # stop pillaging or razing
                                grand.cancel_building_raze_or_pillage(player_faction,
                                                                      self.player_selected_region,
                                                                      building_index)
                            self.change_selected_building(building_index)
                        else:
                            self.popup_building_info(region_buildings[building_index][0], region_building_state)
                        break
        elif (self.cursor.event and not grand.building_management_ui.mouse_over and
              not grand.army_deploy_tab_button.mouse_over and not grand.region_management_tab_button.mouse_over and
              not grand.time_setting_ui.mouse_over):
            self.remove_from_outer_ui_updater(grand.all_region_management_uis)


class RegionManagementToggleButton(ToggleButton):
    def __init__(self, images, text, pos):
        ToggleButton.__init__(self, images, text, pos, layer=12)
        self.rect = self.image.get_rect(bottomleft=pos)

    def activate_toggle(self):
        grand = self.grand
        army_deploy_tab_button = grand.army_deploy_tab_button
        if army_deploy_tab_button.selected:
            army_deploy_tab_button.change_selection()
        grand.region_management_ui.change_selected_region(grand.region_management_ui.player_selected_region, reset=True)
        grand.remove_from_outer_ui_updater(grand.army_deploy_uis)
        grand.add_to_outer_ui_updater(grand.region_management_uis)


class ArmyDeployToggleButton(ToggleButton):
    def __init__(self, images, text, pos):
        ToggleButton.__init__(self, images, text, pos, layer=12)
        self.rect = self.image.get_rect(bottomleft=pos)

    def activate_toggle(self):
        grand = self.grand
        region_management_tab_button = grand.region_management_tab_button
        if region_management_tab_button.selected:
            region_management_tab_button.change_selection()

        grand.reserve_army_setup_ui.reset(active=False)
        grand.grand_character_selector_ui.add(None)
        grand.reserve_army_list_ui.reset()
        grand.army_deploy_management_ui.reset(None)
        grand.reserve_army_title.change_text("")

        grand.remove_from_outer_ui_updater((grand.region_management_ui, grand.building_management_ui))
        grand.add_to_outer_ui_updater(grand.army_deploy_uis)


class BuildingManagement(UIOuterGrand):
    building_type_bar_colouring = {"barrack": (200, 100, 100), "faith": (0, 100, 200), "food": (0, 127, 40),
                                   "fun": (200, 100, 200), "guard": (0, 152, 122), "money": (180, 169, 0),
                                   "tech": (0, 200, 200), "unique": (150, 0, 200), "settlement": (200, 127, 40)}

    def __init__(self):
        self._layer = 5
        UIOuterGrand.__init__(self)
        self.font = self.game.generic_ui_font
        self.header_font = self.game.large_generic_ui_font
        self.culture_icons = self.grand.sprite_data.culture_icons
        self.building_portraits = self.grand.building_portraits
        self.building_list = self.grand.stat_data.building_list
        self.player_selected_region = None
        self.selected_building_index = None
        self.all_available_building_upgrade = {}
        self.unavailable_building_icon = self.building_portraits["unavailable"]["building_ui"]
        self.image = Surface((0, 0))
        self.building_slot_rects = []
        self.rect = self.image.get_rect(center=self.screen_center)

    def change_selected_building(self, building_index):
        grand = self.grand
        player_faction = grand.player_faction
        self.selected_building_index = building_index
        self.building_slot_rects = []
        building_list = self.building_list
        region_buildings = grand.current_campaign_state["region"][self.player_selected_region]["building"]
        # building is active if it is not damaged, in progress, all requirement buildings are active
        selected_building_state = region_buildings[building_index]

        # show building management for active building
        available_building_upgrade_by_type, self.all_available_building_upgrade = (
            grand.check_region_building_available_upgrade(player_faction, self.player_selected_region,
                                                          selected_building_state[0]))
        if available_building_upgrade_by_type:
            # show building management ui only for building with upgradable stuffs
            self.add_to_outer_ui_updater(self)

            self.image = Surface((1400 * self.screen_scale_width, sum([
                ceil(len(available_building_list) / 5) for available_building_list in
                available_building_upgrade_by_type.values()]) * 240 * self.screen_scale_height))
            self.rect = self.image.get_rect(bottomleft=grand.region_management_ui.rect.bottomright)
            image_width = self.image.get_width()
            building_portraits = self.building_portraits
            culture_icons = self.culture_icons
            prev_bar_rect = None
            for building_type, available_building_list in available_building_upgrade_by_type.items():
                building_bar_image = Surface(
                    (image_width, ceil(len(available_building_list) / 5) * 240 * self.screen_scale_height))
                building_bar_image.fill(self.building_type_bar_colouring[building_type])
                slot_rects = {}
                for building_index, building in enumerate(available_building_list):
                    if building in building_portraits:
                        building_icon = building_portraits[building]["building_ui"]
                    else:
                        building_icon = building_portraits["default"]["building_ui"]
                    col = floor(building_index / 5)
                    row = building_index - (5 * col)
                    rect = building_icon.get_rect(topleft=((20 + (220 * row)) * self.screen_scale_width,
                                                           (20 + (250 * col)) * self.screen_scale_height))
                    slot_rects[building] = rect
                    building_bar_image.blit(building_icon, rect)

                    if building not in self.all_available_building_upgrade:
                        building_bar_image.blit(building_portraits["unavailable"]["building_ui"], rect)

                    if not available_building_upgrade_by_type[building_type][building]:
                        building_bar_image.blit(self.unavailable_building_icon, rect)
                    if building_list[building]["Culture"] in culture_icons:
                        culture_coa = culture_icons[building_list[building]["Culture"]]["mini"]
                    else:
                        culture_coa = culture_icons["default"]["mini"]
                    building_bar_image.blit(culture_coa, culture_coa.get_rect(topleft=rect.topleft))
                if not prev_bar_rect:
                    new_bar_rect = building_bar_image.get_rect()
                else:
                    new_bar_rect = building_bar_image.get_rect(topleft=(0, prev_bar_rect.bottomleft[1]))
                self.image.blit(building_bar_image, new_bar_rect)
                self.building_slot_rects.append((new_bar_rect, slot_rects))
                prev_bar_rect = new_bar_rect

            return
        # no building construction found, remove from updater
        self.remove_from_outer_ui_updater(self)

    def update(self, dt):
        if self.ui_update(dt):
            inside_mouse_pos = Vector2(
                (self.cursor.pos[0] - self.rect.topleft[0]),
                (self.cursor.pos[1] - self.rect.topleft[1]))

            for bar_rect, building_slot_list in self.building_slot_rects:
                if bar_rect.collidepoint(inside_mouse_pos):
                    grand = self.grand
                    bar_inside_mouse_pos = Vector2((inside_mouse_pos[0] - bar_rect.topleft[0]),
                                                   (inside_mouse_pos[1] - bar_rect.topleft[1]))
                    for building, rect in building_slot_list.items():
                        if rect.collidepoint(bar_inside_mouse_pos):
                            if self.event_press and building in self.all_available_building_upgrade:
                                grand.start_building_construction_or_repair(
                                    grand.player_faction, self.player_selected_region,
                                    grand.region_management_ui.selected_building_index, building)
                                grand.region_management_ui.change_selected_region(self.player_selected_region)
                            elif self.event_middle_mouse_press:
                                grand.pin_text_popup()
                            else:
                                if building not in self.all_available_building_upgrade:
                                    self.popup_building_info(building, can_build=False)
                                else:
                                    self.popup_building_info(building)
                                grand.region_management_ui.popup_building_info(building)
                            return
                    return


class ArmySetup(PresetArmySetupUI, UIOuterGrand):
    # disable player keyboard input for grand

    def __init__(self, pos, layer=10):
        """UI for setting up deployed army"""
        self._layer = layer
        UIOuterGrand.__init__(self)
        PresetArmySetupUI.__init__(self, pos, True)
        self.rect = self.image.get_rect(topleft=pos)  # reset rect
        self.showing_army_game_id = None

    def reset(self, army):
        image = self.image
        image.fill((100, 100, 100))
        self.showing_army_game_id = army.game_id
        for header in self.army_header:
            character_type = header.split(" ")[0].lower()
            index = 0
            if header != "Commander":
                index = int(header.split(" ")[1]) - 1
                character = army.army_followers[character_type][index]
            else:
                character = (army.commander_id, True)

            rect = self.portrait_type_rects[character_type][index]
            image.blit(self.circle, self.portrait_type_rects[character_type][index])

            if character:
                character_id = character[0]
                image.blit(self.character_portraits[character_id]["setup_ui"], rect)
                if not character[1]:  # not yet assembled
                    image.blit(self.character_portraits["unavailable"]["setup_ui"],
                               self.portrait_type_rects[character_type][index])

    def update(self, dt):
        grand = self.grand
        cursor = self.cursor

        if self.ui_update(dt):
            inside_mouse_pos = Vector2(
                (cursor.pos[0] - self.rect.topleft[0]),
                (cursor.pos[1] - self.rect.topleft[1]))
            for character_type in ("commander", "leader", "troop", "air"):
                for index, rect in enumerate(self.portrait_type_rects[character_type]):
                    if rect.collidepoint(inside_mouse_pos):
                        for army in grand.current_campaign_state["faction"][grand.player_faction]["army"]:
                            if army.game_id == self.showing_army_game_id:
                                if self.event_alt_press:  # remove follower with right click
                                    if army.game_id not in grand.current_campaign_state["battle"]["army"]:
                                        # prevent player dismiss character or army for army in battle
                                        if character_type == "commander":
                                            army.remove_army_from_active()
                                            self.remove_from_outer_ui_updater(grand.army_management_uis)
                                        else:
                                            army.change_follower(character_type, index, None)
                                            self.reset(army)
                                            grand.army_management_ui.reset(army)
                                            
                                if character_type == "commander":
                                    character = (army.commander_id, True)
                                else:
                                    character = army.army_followers[character_type][index]

                                if character:
                                    if army.game_id in grand.current_campaign_state["battle"]["army"]:
                                        character_text = [self.grab_text(("ui", "info_text_army_unable_dismiss")), ""]
                                    else:
                                        if character_type == "commander":
                                            character_text = [self.grab_text(("ui", "info_text_army_commander_dismiss")), ""]
                                        else:
                                            character_text = [self.grab_text(("ui", "info_text_army_follower_dismiss")), ""]

                                    if not character[1]:  # still not assembled
                                        for follower, assemble_time in army.can_assemble.items():
                                            if follower[0] == character_type and follower[1] == index:
                                                character_text += [self.grab_text(
                                                    ("ui", "info_header_assemble_complete_time")) +
                                                    str(assemble_time) + " " + self.grab_text(("ui", "info_text_phases")), ""]
                                                break

                                    character_data = self.character_list[character[0]]
                                    character_text += grand.grand_character_selector_ui.grab_character_stat_text(
                                        character[0], character_data, grand.race_list[character_data["Race"]],
                                        culture_state=grand.current_campaign_state["faction"][grand.player_faction]["culture"],
                                        include_recruit_building=True)

                                else:
                                    character_text = self.grab_text(
                                        ("ui", "info_text_empty_" + character_type))

                                self.text_popup.popup(cursor.rect, character_text, width_text_wrapper=self.max_description_box_width)
                                self.add_to_outer_ui_updater(self.text_popup)
                                return
                        return
        elif self.cursor.event and not grand.army_management_ui.mouse_over and not grand.time_setting_ui.mouse_over:
            self.remove_from_outer_ui_updater(grand.army_management_uis)


class ArmyManagement(UIOuterGrand):
    def __init__(self, pos):
        self._layer = 9
        UIOuterGrand.__init__(self)
        self.font = self.game.generic_ui_font
        self.header_font = self.game.large_generic_ui_font
        self.image = Surface((int(800 * self.screen_scale_width), int(1080 * self.screen_scale_height)), SRCALPHA)
        self.image.fill((150, 150, 150))
        self.image_center_x = self.image.get_width() / 2
        self.showing_army_game_id = None

        self.rect = self.image.get_rect(topright=pos)

        self.base_image = self.image.copy()

    def reset(self, showing_army):
        self.image.fill((150, 150, 150))


class GrandTacticalMap(TacticalMap, UIOuterGrand):
    def __init__(self, tactic_alert_image):
        self._layer = 10
        UIOuterGrand.__init__(self)
        TacticalMap.__init__(self, tactic_alert_image)
        self.strategy_icons = self.grand.strategy_icons
        self.player_interact = False
        self.auto_battle = None
        self.rect = self.image.get_rect(midtop=(self.screen_width / 2, self.screen_height * 0.15))

    def setup(self):
        self.commander_health_state = {1: None, 2: None}
        self.commander_icon = {1: None, 2: None}
        self.strategy_status = []
        self.player_team = self.auto_battle.player_team
        self.map_scale_width = self.auto_battle.base_stage_end / self.image_width

    def update(self, dt):
        grand = self.grand
        if self.update_timer:
            self.draw_battle()
            self.update_timer = 0
            grand.battle_detail_ui.reset_detail()

    def warn_strategy(self, strategy_base_posx, strategy):
        self.strategy_status.append([strategy_base_posx / self.map_scale_width, strategy, 3])

    def draw_battle(self):
        auto_battle = self.auto_battle
        image = self.image
        image.fill(self.background_colour)
        commander_icon = self.commander_icon
        icon_height = self.icon_height
        map_scale_width = self.map_scale_width

        # draw commander
        team_commander = auto_battle.team_commander
        for team, character in team_commander.items():
            if character:
                # still show player character when invisible on map
                scaled_pos = (character.base_pos[0] / map_scale_width, self.ground_commander_icon_pos_y)
                health_state = round(character.health / character.base_health, 1)
                if health_state != self.commander_health_state[team]:
                    # circle also indicate health
                    back_icon = self.commander_icon_border[character.team].subsurface((
                        0, icon_height - (icon_height * health_state),
                        self.icon_width, icon_height - (icon_height * (1 - health_state))))
                    back_command_icon = self.empty_command_icon.copy()
                    back_command_icon.blit(back_icon, back_icon.get_rect(bottomleft=(0, icon_height)))
                    character_icon = character.icon[character.direction]
                    back_command_icon.blit(character_icon, character_icon.get_rect(center=self.icon_center))
                    commander_icon[team] = back_command_icon
                image.blit(commander_icon[team], commander_icon[team].get_rect(midbottom=scaled_pos))

        # Draw character dots
        air_icon_pos_y = self.air_icon_pos_y
        ground_icon_pos_y = self.ground_icon_pos_y
        for team, character_team in self.auto_battle.all_team_ally.items():
            dot_image = self.troop_dot_images[team]
            for unit in character_team:
                for character in unit.group_character:
                    character_pos_x = unit.base_pos[0]
                    if unit.direction == "right":
                        character_pos_x -= character["group_pos"]
                    else:
                        character_pos_x += character["group_pos"]
                    if unit.character_type == "air":
                        image.blit(dot_image, dot_image.get_rect(midbottom=(
                            character_pos_x / map_scale_width, air_icon_pos_y)))
                    elif not unit.is_commander:
                        image.blit(dot_image, dot_image.get_rect(midbottom=(
                            character_pos_x / map_scale_width, ground_icon_pos_y)))

        if self.strategy_status:
            for status in self.strategy_status:
                strategy_icon = self.strategy_icons[status[1]]
                status[2] -= self.update_timer
                image.blit(strategy_icon, strategy_icon.get_rect(center=(status[0], self.strategy_alert_pos_y)))

                if status[2] <= 0:
                    self.strategy_status.remove(status)


class BattleDetail(UIOuterGrand):
    background_colour = (220, 220, 220)

    def __init__(self, pos):
        self._layer = 12
        UIOuterGrand.__init__(self, player_cursor_interact=True)
        self.header_font = self.game.preset_name_font
        self.font = self.game.large_generic_ui_font
        self.base_image = Surface((self.grand.tactical_map_ui.image.get_width(), 300 * self.screen_scale_height))
        self.base_image.fill(self.background_colour)
        self.auto_battle = None
        self.rect = self.base_image.get_rect(midtop=pos)
        self.battle_detail = ()
        self.button_rects = {"manual": self.grand_ui_images["battle_manual"].get_rect(bottomright=(self.base_image.get_width() * 0.45, self.base_image.get_height())),
                             "retreat": self.grand_ui_images["battle_retreat"].get_rect(bottomleft=(self.base_image.get_width() * 0.55, self.base_image.get_height()))}
        
        # TODO add player_manual_battle_delay check
        self.base_image.blit(self.grand_ui_images["battle_manual"], self.button_rects["manual"])
        self.base_image.blit(self.grand_ui_images["battle_retreat"], self.button_rects["retreat"])
        self.image = self.base_image.copy()

    def reset_detail(self):
        grand = self.grand
        battle_state = self.auto_battle.battle_state
        team_1_state = battle_state["team"][1]
        team_2_state = battle_state["team"][2]
        banner_info_value_list = grand.dots_army_info_banners[battle_state["base_pos"]].previous_state_value_list
        battle_detail = ((len(team_1_state["reinforcement_army"]), minimise_number_text(team_1_state["supply_resource"]),
                          minimise_number_text(team_1_state["supply_reserve"]),
                          banner_info_value_list[0],
                          minimise_number_text(team_1_state["loss"])),
                         (len(team_2_state["reinforcement_army"]), minimise_number_text(team_2_state["supply_resource"]),
                          minimise_number_text(team_2_state["supply_reserve"]),
                          banner_info_value_list[1],
                          minimise_number_text(team_2_state["loss"])))
        if self.battle_detail != battle_detail:
            self.battle_detail = battle_detail
            self.image = self.base_image.copy()

            image = self.image
            image_width = image.get_width()
            image_height = image.get_height()
            grand_ui_images = self.grand_ui_images
            font = self.font

            team_1_commander_icon = self.character_portraits[team_1_state["main_army"].commander_id]["mini"]["right"]
            team_1_commander_rect = team_1_commander_icon.get_rect(midright=(image_width * 0.4, image_height / 2))
            image.blit(team_1_commander_icon, team_1_commander_rect)

            team_2_commander_icon = self.character_portraits[team_2_state["main_army"].commander_id]["mini"]["left"]
            team_2_commander_rect = team_2_commander_icon.get_rect(midleft=(image_width * 0.6, image_height / 2))
            image.blit(team_2_commander_icon, team_2_commander_rect)

            reinforce_plus_text = text_render_with_bg(str(battle_detail[0][0]) + "+", font)
            reinforce_plus_text_rect = reinforce_plus_text.get_rect(midright=team_1_commander_rect.midleft)
            image.blit(reinforce_plus_text, reinforce_plus_text_rect)

            reinforce_plus_text = text_render_with_bg("+" + str(battle_detail[1][0]), font)
            reinforce_plus_text_rect = reinforce_plus_text.get_rect(midleft=team_2_commander_rect.midright)
            image.blit(reinforce_plus_text, reinforce_plus_text_rect)

            number_text = make_long_text((grand_ui_images["number_death"], battle_detail[0][4],
                                          grand_ui_images["number"], battle_detail[0][3]), font)
            number_text_rect = number_text.get_rect(midleft=(image_width * 0.05, image_height * 0.3))
            image.blit(number_text, number_text_rect)

            number_text = make_long_text((battle_detail[1][3], grand_ui_images["number"],
                                          battle_detail[1][4], grand_ui_images["number_death"]), font)
            number_text_rect = number_text.get_rect(midright=(image_width * 0.95, image_height * 0.3))
            image.blit(number_text, number_text_rect)

            supply_text = make_long_text((grand_ui_images["supply_reserve"], battle_detail[0][2],
                                          grand_ui_images["supply"], battle_detail[0][1]), font)
            supply_text_rect = supply_text.get_rect(midleft=(image_width * 0.05, image_height * 0.7))
            image.blit(supply_text, supply_text_rect)

            supply_text = make_long_text((battle_detail[1][1], grand_ui_images["supply"],
                                          battle_detail[1][2], grand_ui_images["supply_reserve"]), font)
            supply_text_rect = supply_text.get_rect(midright=(image_width * 0.95, image_height * 0.7))
            image.blit(supply_text, supply_text_rect)

            battle_name = battle_state["name"]
            battle_header_name_text = make_long_text(battle_name, self.header_font, 
                                                     with_texture=(None, ((20, 20, 20), (255, 255, 255), 2)), 
                                                     specific_width=400 * self.screen_scale_width, alignment="center")
            battle_header_name_text_rect = battle_header_name_text.get_rect(midtop=(image_width / 2, 0))
            image.blit(battle_header_name_text, battle_header_name_text_rect)

            # battle_name_text = text_render_with_bg(battle_name[1], self.header_font)
            # image.blit(battle_name_text, battle_name_text.get_rect(midtop=battle_header_name_text_rect.midbottom))

    def update(self, dt):
        grand = self.grand
        cursor = self.cursor
        auto_battle = self.auto_battle
        if self.ui_update(dt):
            if self.event_press:
                inside_mouse_pos = Vector2(
                    (cursor.pos[0] - self.rect.topleft[0]),
                    (cursor.pos[1] - self.rect.topleft[1]))
                for key, rect in self.button_rects.items():
                    if rect.collidepoint(inside_mouse_pos):
                        if key == "manual":
                            player_team = auto_battle.player_team
                            team_commander_list = auto_battle.team_commander
                            if team_commander_list[player_team] and team_commander_list[player_team].alive and team_commander_list[Opposite_Team[player_team]].alive:
                                grand.enter_manual_battle(auto_battle)
                        elif key == "retreat":
                            player_team = auto_battle.player_team
                            if auto_battle.team_commander[player_team] and auto_battle.team_commander[player_team].alive:
                                grand.activate_input_popup(("confirm_input", "retreat", auto_battle),
                                                           self.grab_text(
                                                               ("ui", "warn_input_retreat")),
                                                           grand.confirm_popup_uis)
                        break
        elif self.cursor.event and not grand.time_setting_ui.mouse_over and not grand.tactical_map_ui.mouse_over:
            self.remove_from_outer_ui_updater(grand.tactical_map_uis)


class GrandNotification(UIOuterBattle, UIOuterGrand, GrandListUI):
    def __init__(self, pos):
        self._layer = 3
        UIOuterBattle.__init__(self, player_cursor_interact=True)
        UIOuterGrand.__init__(self, player_cursor_interact=True)

        self.image = Surface((1000 * self.screen_scale_width, 1100 * self.screen_scale_height))
        self.rect = self.image.get_rect(topleft=pos)

        GrandListUI.__init__(self)

        self.font = self.game.large_generic_ui_font

        self.card_height = 120 * self.screen_scale_height
        self.card_height_center = self.card_height / 2
        self.base_image = self.image.copy()
        self.before_hover_image = self.image
        self.card_rects = tuple([Rect(0, index * self.card_height,
                                1000 * self.screen_scale_width, self.card_height) for
                           index in range(int(self.image.get_height() / self.card_height))])
        self.max_item = len(self.card_rects)

        self.card_list = {}
        self.current_hover_index = None
        self.current_tab: Literal[None, "eventlog", "decision"] = None

    def setup(self):
        self.current_tab = None
        self.change_tab("eventlog")
        if self not in self.grand.outer_ui_updater:
            # revert back to none so when player click tab it reset properly
            self.current_tab = None

    def change_tab(self, new_tab: Literal["eventlog", "decision"]):
        if self.current_tab != new_tab:
            self.current_hover_index = None
            self.current_tab = new_tab
            self.current_row = 0
            event_list = self.grand.current_campaign_state[self.current_tab]
            if event_list:
                self.current_row = len(event_list) - len(self.card_rects)
                if self.current_row < 0:
                    self.current_row = 0
            self.create_cards_surface()
            self.draw_card_list_to_ui()

    def draw_card(self, event):
        card_image = Surface((1000 * self.screen_scale_width, self.card_height))
        hover_card_image = card_image.copy()
        card_image.fill((200, 100, 200))
        hover_card_image.fill((200, 200, 200))
        event_icon = self.grand_ui_images[event[0]]
        for card in (card_image, hover_card_image):
            card.blit(event_icon, event_icon.get_rect(midleft=(0, self.card_height_center)))

            event_text = make_long_text((self.grand_ui_images["turn"], event[2], event[1]),
                                        self.font, with_texture=(None, ((20, 20, 20), (255, 255, 255), 2)),
                                        specific_width=700 * self.screen_scale_width)
            card.blit(event_text, event_text.get_rect(topleft=(100 * self.screen_scale_width, 0)))
        return card_image, hover_card_image

    def draw_card_list_to_ui(self, *args):
        """Include create_cards_surface function Reset entire card list, draw card for showing event only"""
        grand = self.grand
        all_events = grand.current_campaign_state[self.current_tab]
        to_show_events = all_events[self.current_row:self.current_row + self.max_item]

        self.card_list = {}

        self.total_row = len(all_events) - len(self.card_rects)
        if self.total_row < 0:
            self.total_row = 0
        self.scroll_total_row = self.total_row + 1
        if self.current_row > self.total_row:
            self.current_row = self.total_row

        self.scroll.change_image(self.current_row, self.scroll_total_row)

        self.image = self.base_image.copy()
        
        new_card_list = {}
        for index, event in enumerate(to_show_events):
            check_event = tuple(event)
            if check_event not in self.card_list:  # create new card
                new_card_list[check_event] = self.draw_card(event)
            else:
                new_card_list[check_event] = self.card_list[event]

            self.image.blit(new_card_list[event][0],
                            new_card_list[event][0].get_rect(topleft=(0, index * self.card_height)))

        self.card_list = new_card_list
        self.before_hover_image = self.image.copy()

    def modify_notification_list(self, event, how: Literal["add", "remove"], specific_tab: Literal["eventlog", "decision"]):
        grand = self.grand
        player_log = grand.current_campaign_state[specific_tab]
        self.current_hover_index = None
        if how == "add":
            player_log.append(event)
        else:
            event_index = player_log.index(event)
            if event_index >= self.current_row:
                self.current_row -= 1
                if self.current_row < 0:
                    self.current_row = 0
            player_log.remove(event)

        if specific_tab == "eventlog":
            grand.eventlog_notification_number.change_text_number(len(player_log))
            if how == "add":
                grand.eventlog_notification_number.alert_beep = 3
        elif specific_tab == "decision":
            grand.decision_notification_number.change_text_number(len(player_log))
            if how == "add":
                grand.decision_notification_number.alert_beep = 3

        if self.current_tab == specific_tab and self in self.grand.outer_ui_updater:
            self.draw_card_list_to_ui()

    def update(self, dt):
        cursor_pos = self.cursor.pos
        rect = self.rect
        if self.card_list and self.ui_update(dt):
            inside_mouse_pos = Vector2((cursor_pos[0] - rect.topleft[0]), (cursor_pos[1] - rect.topleft[1]))
            grand = self.grand
            current_tab = self.current_tab
            if self.cursor.scroll_up:
                if self.current_row > 0:
                    self.current_row -= 1
                    self.draw_card_list_to_ui()
            elif self.cursor.scroll_down:
                last_row = len(grand.current_campaign_state[current_tab]) - self.max_item
                if last_row < 0:
                    last_row = 0
                if self.current_row < last_row:
                    self.current_row += 1
                    self.draw_card_list_to_ui()
            for index, card_rect in enumerate(self.card_rects):
                if card_rect.collidepoint(inside_mouse_pos):
                    showing_events = grand.current_campaign_state[current_tab][
                                     self.current_row:self.current_row + self.max_item]
                    if index < len(showing_events):
                        if self.event_press:
                            if current_tab == "eventlog":
                                # remove event
                                self.modify_notification_list(showing_events[index], "remove", current_tab)
                            elif current_tab == "decision":
                                grand.grand_event_detail.popup(showing_events[index])
                        elif self.event_alt_press:  # go to event
                            event = showing_events[index]
                            if event[3]:
                                grand.camera_topleft_pos = Vector2(
                                    (event[3][0] * grand.map_shown_to_base_scale_width) - self.half_screen_width,
                                    (event[3][1] * grand.map_shown_to_base_scale_height) - self.half_screen_height)
                                grand.fix_camera()
                        else:
                            if self.current_hover_index != index:
                                self.image = self.before_hover_image.copy()
                                event = showing_events[index]
                                self.image.blit(self.card_list[event][1],
                                                self.card_list[event][0].get_rect(
                                                    topleft=(0, index * self.card_height)))
                                self.current_hover_index = index
                    break


class GrandEventDetail(UIOuterBattle, UIOuterGrand):
    def __init__(self):
        self._layer = 20
        UIOuterBattle.__init__(self, player_cursor_interact=True)
        UIOuterGrand.__init__(self, player_cursor_interact=True)
        self.header_font = self.game.drama_font
        self.font = self.game.large_generic_ui_font
        self.event_ui_images = self.grand.event_ui_images
        self.grand_actor_animation_pool = self.grand.grand_actor_animation_pool

        self.decision_image = Surface((2000 * self.screen_scale_width, 1800 * self.screen_scale_height))
        self.event_image = self.decision_image.copy()
        self.decision_image.fill((255, 255, 255))
        self.event_image.fill((255, 180, 255))

        image_width, image_height = self.decision_image.get_size()
        self.image_center_x = image_width / 2
        self.image_center_y = image_height / 2
        self.event_image_center_y_pos = image_height * 0.6

        self.nodecision_button_rects = {"yes": self.grand_ui_images["yes"].get_rect(center=(image_width * 0.5, image_height * 0.9)),
                                        "hide": self.grand_ui_images["hide"].get_rect(center=(image_width * 0.9, image_height * 0.1))}

        self.decision_button_rects = {"yes": self.grand_ui_images["yes"].get_rect(center=(image_width * 0.3, image_height * 0.9)),
                                      "no": self.grand_ui_images["no"].get_rect(center=(image_width * 0.7, image_height * 0.9)),
                                      "hide": self.grand_ui_images["hide"].get_rect(center=(image_width * 0.9, image_height * 0.1))}

        for button, rect in self.nodecision_button_rects.items():
            self.event_image.blit(self.grand_ui_images[button], rect)

        for button, rect in self.decision_button_rects.items():
            self.decision_image.blit(self.grand_ui_images[button], rect)
        self.popup_type = "nodecision"
        self.image = self.decision_image
        self.rect = self.image.get_rect(center=self.screen_center)
        self.event_frame_rect = None
        self.showing_event = None

        self.button_funcs = {"yes": self.yes_button_func, "no": self.no_button_func, "hide": self.hide_button_func}

    def popup(self, event_data):
        if self.showing_event != event_data:
            self.showing_event = event_data
            event_id = event_data[4]

            event_stat = self.grand.campaign_event_list[event_id]
            if event_stat["Choice"]:
                self.image = self.decision_image.copy()
                self.popup_type = "decision"
            else:
                self.image = self.event_image.copy()
                self.popup_type = "nodecision"

            screen_scale_width = self.screen_scale_width
            screen_scale_height = self.screen_scale_height

            scene_image = Surface((1600 * screen_scale_width, 700 * screen_scale_height), SRCALPHA)
            event_scene_offset_x, event_scene_offset_y = scene_image.get_width() * 0.5, scene_image.get_height()

            if event_stat["Event Scene"]:
                event_scene = self.event_ui_images[event_stat["Event Scene"]]
                scene_image.blit(event_scene, event_scene.get_rect(topleft=(0, 0)))

            if event_stat["Event Actor"]:
                for actor_data in event_stat["Event Actor"]:
                    actor_surface = self.grand_actor_animation_pool[actor_data[0]][actor_data[1]][0][actor_data[4]]["sprite"]
                    scene_image.blit(actor_surface, actor_surface.get_rect(midbottom=(
                        (actor_data[2] * screen_scale_width) + event_scene_offset_x,
                        (actor_data[3] * screen_scale_height) + event_scene_offset_y)))

            self.image.blit(scene_image, scene_image.get_rect(midbottom=(
                self.image_center_x, self.event_image_center_y_pos)))

            header_text = text_render_with_bg(self.grab_text(("event", event_id, "Header")), self.header_font)
            self.image.blit(header_text, header_text.get_rect(center=(self.image_center_x, self.image.get_height() * 0.1)))

            event_text = make_long_text(self.grab_text(("event", event_id, "Text")), self.font,
                                        specific_width=1600 * screen_scale_width)
            self.image.blit(event_text, event_text.get_rect(center=(self.image_center_x, self.image.get_height() * 0.7)))

        self.battle.add_to_outer_ui_updater(self)
        self.grand.add_to_outer_ui_updater(self)

    def yes_button_func(self):
        self.hide_button_func()
        grand = self.grand
        if self.popup_type == "decision":
            grand.apply_event_choice(self.showing_event[4], grand.player_faction, 0)
        grand.grand_notification_ui.modify_notification_list(self.showing_event, "remove", "decision")

    def no_button_func(self):
        self.hide_button_func()
        grand = self.grand
        grand.apply_event_choice(self.showing_event[4], grand.player_faction, 1)
        grand.grand_notification_ui.modify_notification_list(self.showing_event, "remove", "decision")

    def hide_button_func(self):
        self.battle.remove_from_outer_ui_updater(self)
        self.grand.remove_from_outer_ui_updater(self)

    def update(self, dt):
        if self.ui_update(dt):
            cursor = self.cursor
            inside_mouse_pos = Vector2(
                (cursor.pos[0] - self.rect.topleft[0]),
                (cursor.pos[1] - self.rect.topleft[1]))
            if self.popup_type == "nodecision":
                button_rects = self.nodecision_button_rects
            else:
                button_rects = self.decision_button_rects
            for button, rect in button_rects.items():
                if rect.collidepoint(inside_mouse_pos):
                    if self.event_press:
                        self.button_funcs[button]()
                    else:
                        self.text_popup.popup(cursor.rect, self.grab_text(("ui", "info_text_" + button)))
                        self.battle.add_to_outer_ui_updater(self.text_popup)
                        self.grand.add_to_outer_ui_updater(self.text_popup)
                    break
        elif self.cursor.event:
            self.hide_button_func()


class TechManagement(UIOuterGrand):
    def __init__(self):
        self._layer = 5
        UIOuterGrand.__init__(self)

        self.image = Surface((3044 * self.screen_scale_width, 432 * self.screen_scale_height), SRCALPHA)
        self.rect = self.image.get_rect(center=self.screen_center)

    def update(self, dt):
        if self.ui_update(dt):
            inside_mouse_pos = Vector2(
                (self.cursor.pos[0] - self.rect.topleft[0]),
                (self.cursor.pos[1] - self.rect.topleft[1]))


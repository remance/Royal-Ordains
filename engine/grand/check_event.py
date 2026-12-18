from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.grand.grand import Grand

from random import uniform


def check_faction_region_number(self: Grand, value: int, faction_id: str):
    if len(self.current_campaign_state["faction"][faction_id]["region"]) < value:
        return False
    return True


def check_faction_building_build(self: Grand, value: dict, faction_id: str):
    building_check = {key: value2 for key, value2 in value.items()}
    for region in self.current_campaign_state["faction"][faction_id]["region"]:  # check owned region
        for build_slot in self.current_campaign_state["region"][region]["building"]:  # check each building slot
            for building in tuple(building_check.keys()):
                # this slot has match building
                if building in build_slot and build_slot[1]:  # found active building
                    building_check[building] -= 1
                    if not building_check[building]:
                        building_check.pop(building)
                    if not building_check:  # condition pass
                        return True
                break

    return False


def check_faction_culture_higher(self: Grand, value: dict, faction_id: str):
    faction_culture_state = self.current_campaign_state["faction"][faction_id]["culture"]
    for culture, culture_value in value.items():
        if culture not in faction_culture_state or faction_culture_state[culture]["influence"] < value:
            # influence not higher than condition
            return False
    return True


def check_faction_culture_lower(self: Grand, value: dict, faction_id: str):
    faction_culture_state = self.current_campaign_state["faction"][faction_id]["culture"]
    for culture, culture_value in value.items():
        if culture in faction_culture_state and faction_culture_state[culture]["influence"] > value:
            # influence not lower than condition
            return False
    return True


def check_faction_control_region(self: Grand, value: (list, tuple), faction_id: str):
    # check if region is controlled by this faction
    for region in value:
        if region not in self.current_campaign_state["faction"][faction_id]["region"]:
            return False


def check_faction_character_exist(self: Grand, value: str, faction_id: str):
    # check if character is employed in this faction
    if value not in self.current_campaign_state["faction"][faction_id]["character"]:
        return False


def check_faction_gold_higher(self: Grand, value: int, faction_id: str):
    if self.current_campaign_state["faction"][faction_id]["gold"] < value:
        return False


def check_faction_gold_lower(self: Grand, value: int, faction_id: str):
    if self.current_campaign_state["faction"][faction_id]["gold"] > value:
        return False


def check_faction_happiness_higher(self: Grand, value: int, faction_id: str):
    if self.current_campaign_state["faction"][faction_id]["happiness"] < value:
        return False


def check_faction_happiness_lower(self: Grand, value: int, faction_id):
    if self.current_campaign_state["faction"][faction_id]["happiness"] > value:
        return False


check_specific_faction_condition = {"region_number": check_faction_region_number,
                                    "building_build": check_faction_building_build,
                                    "culture>": check_faction_culture_higher,
                                    "culture<": check_faction_culture_lower,
                                    "control_region": check_faction_control_region,
                                    "character_exist": check_faction_character_exist,
                                    "gold>": check_faction_gold_higher,
                                    "gold<": check_faction_gold_lower,
                                    "happiness>": check_faction_happiness_higher,
                                    "happiness<": check_faction_happiness_lower}


def check_event(self: Grand):
    current_campaign_state = self.current_campaign_state
    still_possible_events = current_campaign_state["possible_events"]
    current_turn = current_campaign_state["turn"]

    for event in tuple(still_possible_events.keys()):
        event_data = still_possible_events[event]
        event_faction = event_data["Faction"]
        event_occur = event_data["Faction"]
        if event_occur == "any":
            event_occur = [faction for faction in current_campaign_state["faction"]]
        for condition, value in event_data["Condition"].items():
            if condition == "turn":
                if value != current_turn:
                    event_occur = False
                    break
            elif condition == "random":
                if int(uniform(0, value)) != value:
                    event_occur = False
                    break
            else:  # conditions that require faction state check
                if event_faction != "any":  # specific faction
                    if not check_specific_faction_condition[condition](self, value, event_faction):
                        event_occur = False
                        break
                else:  # event that can happen to any faction that satisfy the condition
                    for faction in tuple(event_occur):
                        if not check_specific_faction_condition[condition](self, value, faction):
                            event_occur.remove(faction)
                    if not event_occur:
                        break

        if event_occur:
            if event_data["One Time Event"]:
                still_possible_events.pop(event)
            self.apply_event(event, event_data, event_occur)

from __future__ import annotations

from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    from engine.grand.grand import Grand


def leader_unlock(self, result, faction_id):
    self.current_campaign_state["faction"][faction_id]["character"][result] = (None, "courtier")


def leader_free(self, result, *args):
    """Put character to free pool"""
    self.current_campaign_state["free_character"].append(result)


def leader_upgrade(self, result, faction_id):
    """Upgrade existing character to new version"""
    faction_character_state = self.current_campaign_state["faction"][faction_id]["character"]
    result = result.spilt("=")
    new_character = result[0]
    old_character = result[1]
    faction_character_state[new_character] = faction_character_state.pop(old_character)
    army = faction_character_state[new_character][0]
    if army:
        army_position = faction_character_state[new_character][1]
        if army_position == "commander":
            army.commander_id = new_character
        else:
            for leader in army.army_followers["leader"]:
                if old_character in leader:
                    leader[0] = new_character
                    break


def trigger_event(self, result, faction_id):
    """trigger another event"""
    campaign_faction_state = self.current_campaign_state["faction"][faction_id]
    self.apply_event_choice()


apply_choice_func = {"leader_unlock": leader_unlock, "leader_free": leader_free, "leader_upgrade": leader_upgrade,
                     "trigger_event": trigger_event}


def apply_event_choice(self: Grand, event_data: dict, faction_id: str, pick_choice: Literal[0, 1]):
    campaign_faction_state = self.current_campaign_state["faction"][faction_id]

    choice, result = event_data["Choice"][pick_choice]
    apply_choice_func[choice](self, result)
    # break

    if event_data["Effect"]:
        campaign_faction_state["event"] = [event_data, event_data["Duration"]]
    campaign_faction_state["past_event"][event_data["ID"]] = pick_choice





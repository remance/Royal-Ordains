from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.grand.grand import Grand

from engine.constants import Route_Travel_Modifier, Phase_In_Turn

infinity = float("infinity")


def issue_army_retreat(self: Grand, armies):
    faction_retreat_destination = {}
    current_campaign_state = self.current_campaign_state
    route_list = self.route_list
    for army in armies:
        if not army.is_garrison:  # garrison cannot retreat
            army_faction = army.faction
            retreat_faction_region = None
            if army_faction != "free":  # only non-free faction army can retreat
                nearest_faction_region_difficulty = infinity
                if army_faction not in faction_retreat_destination:
                    current_region = army.current_region
                    for target_destination in current_campaign_state["faction"][army_faction]["region"]:
                        if target_destination != current_region:
                            if (current_region, target_destination) in army.pathfinding_array:
                                new_travel_route_id = list(
                                    army.pathfinding_array[(current_region, target_destination)])

                                # recreate list of ids into ids pair for each route to pass
                                new_travel_route_id = [(item, new_travel_route_id[index + 1]) if
                                                       (item, new_travel_route_id[index + 1]) in route_list else
                                                       (new_travel_route_id[index + 1], item) for
                                                       index, item in enumerate(new_travel_route_id) if
                                                       index + 1 < len(new_travel_route_id)]

                                dot_routes = []
                                for index, item in enumerate(new_travel_route_id):
                                    dots = list(route_list[item]["Dots"])
                                    dot_routes.append(dots)

                                route_difficulty = sum([Route_Travel_Modifier[route_list[new_travel_route_id[index]]["Type"]] for
                                                        index, dots in enumerate(dot_routes)])
                                if route_difficulty < nearest_faction_region_difficulty:
                                    nearest_faction_region_difficulty = route_difficulty
                                    retreat_faction_region = target_destination

                    faction_retreat_destination[army_faction] = retreat_faction_region
                else:
                    retreat_faction_region = faction_retreat_destination[army_faction]

            if retreat_faction_region:
                retreat_region_id = faction_retreat_destination[army_faction]
                army.issue_move_command(retreat_region_id, retreat=True)
            else:  # nowhere to retreat, army got destroyed
                army.remove_army_from_active(destroyed=True)
        else:
            army.disable_timer = Phase_In_Turn  # garrison army that lose battle got disable for 1 turn

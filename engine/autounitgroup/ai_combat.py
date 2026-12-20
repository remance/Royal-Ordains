from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.autounitgroup.autounitgroup import AutoUnitGroup

from random import choice
from engine.character.ai_combat import find_move_to_attack
from engine.utils.common import empty_method


def find_sub_character_move_to_attack(self: AutoUnitGroup):
    # has enemy to attack and within max range attack
    # blind cause random direction melee attack but will not allow ranged attack
    resource = self.resource
    nearest_enemy_distance = self.nearest_enemy_distance
    furthest_enemy_distance = self.furthest_enemy_distance
    moveset_cooldown = self.sub_moveset_cooldown
    possible_attacks = [value for move, value in self.sub_moveset.items() if
                        move not in moveset_cooldown and value["Resource Cost"] <= resource and
                        ((not self.blind and (not value["AI Range"] or
                                              ("far_target" not in value["Property"] and
                                               value["AI Range"] >= nearest_enemy_distance) or
                                              ("far_target" in value["Property"] and furthest_enemy_distance and
                                               value["AI Range"] >= furthest_enemy_distance))) or
                         (self.blind and not value["Range"])) and
                        (not value["AI Condition"] or self.check_ai_condition(value["AI Condition"]))]

    if possible_attacks:
        return choice(possible_attacks)  # randomly select move to attack
    return None


def auto_common_ai(self: AutoUnitGroup):
    """Common combat AI"""
    if find_move_to_attack(self):
        self.direction = "left"
        if not self.blind:
            if self.nearest_enemy_pos[0] >= self.base_pos[0]:
                self.direction = "right"
        else:
            # blind cause random direction attack
            self.direction = choice(("left", "right"))

        current_moveset = self.current_moveset
        status = current_moveset["Status"]
        move_range = current_moveset["Range"]
        enemy_status = current_moveset["Enemy Status"]
        if "far_target" not in current_moveset["Property"]:
            enemy_unit = self.nearest_enemy
        else:
            enemy_unit = self.furthest_enemy

        self.cal_damage_and_loss(self.current_moveset, enemy_unit, self.low_offence, self.offence)

        if status:  # apply status to nearby allies
            for ally_group, distance in self.near_ally:
                for this_status in status:
                    ally_group.apply_status(this_status)
                if distance > move_range:
                    break

        if move_range and enemy_status:  # apply status to all enemies within range if moveset has range
            for enemy_group, distance in self.near_enemy:
                if move_range > distance:
                    for this_status in enemy_status:
                        enemy_group.apply_status(this_status)
                else:
                    break

    if self.sub_moveset:
        current_moveset = find_sub_character_move_to_attack(self)
        if current_moveset:
            status = current_moveset["Status"]
            move_range = current_moveset["Range"]
            enemy_status = current_moveset["Enemy Status"]
            if "far_target" not in current_moveset["Property"]:
                enemy_unit = self.nearest_enemy
            else:
                enemy_unit = self.furthest_enemy

            self.cal_damage_and_loss(current_moveset, enemy_unit, self.low_offence, self.offence,
                                     perform_by_sub_character=True)

            if status:  # apply status to nearby allies
                for ally_group, distance in self.near_ally:
                    for this_status in status:
                        ally_group.apply_status(this_status)
                    if distance > move_range:
                        break

            if move_range and enemy_status:  # apply status to all enemies within range if moveset has range
                for enemy_group, distance in self.near_enemy:
                    if move_range > distance:
                        for this_status in enemy_status:
                            enemy_group.apply_status(this_status)
                    else:
                        break


auto_ai_combat_dict = {"default": empty_method, "melee": auto_common_ai, "range": auto_common_ai, "mix": auto_common_ai,
                       "flank": auto_common_ai, "nice": auto_common_ai, "curious": auto_common_ai,
                       "territorial": auto_common_ai, "trap": auto_common_ai, "leader": auto_common_ai,
                       "interceptor": auto_common_ai, "fighter": auto_common_ai, "bomber": auto_common_ai}

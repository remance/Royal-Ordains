from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.autounitgroup.autounitgroup import AutoUnitGroup


def auto_common_ai(self: AutoUnitGroup, *args):
    if not self.no_move:
        if self.retreat_pos <= 0:
            self.base_pos[0] -= self.run_speed
            self.direction = "left"
        else:
            self.direction = "right"
            self.base_pos[0] += self.run_speed

        if self.base_pos[0] > self.battle.base_stage_end or self.base_pos[0] < 0:
            for character in self.group_character:
                self.character_die(character, retreat=True)
            self.group_die()


auto_ai_retreat_dict = {"default": auto_common_ai}

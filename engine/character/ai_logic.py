from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.character.character import CombatCharacter, GrandAutoNonCombatCharacter

from engine.constants import Round_In_Phase, Battle_Second_In_Round

Tick_to_Second = Battle_Second_In_Round / Round_In_Phase


def ai_logic(self: CombatCharacter, dt: float):
    if self.ai_timer:
        self.ai_timer -= dt
        if self.ai_timer < 0:
            self.ai_timer = 0
    if not self.broken and "broken" not in self.commander_order:
        self.ai_combat()
        if not self.ai_movement_timer:
            self.ai_move()
        else:
            self.ai_movement_timer -= dt
            if self.ai_movement_timer < 0:
                self.ai_movement_timer = 0
    else:
        self.ai_retreat()

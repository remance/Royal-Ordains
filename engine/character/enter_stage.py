from pygame import Vector2


def enter_stage(self):
    self.active = True
    self.pick_animation()
    self.reset_sprite()


def battle_character_enter_stage(self):
    """run once when scene start or character just get created"""
    self.active = True
    self.status_update()
    # Add character to list
    self.ally_list.add(self)
    if not self.invincible:  # not add to list if can't take damage
        for team in self.battle.all_team_enemy:
            if team != self.team and not self.no_target:
                self.battle.all_team_enemy[team].add(self)
    if not self.is_commander:
        self.issue_commander_order(("attack", self.battle.all_team_state[self.enemy_team]["start_pos"]))
    self.enemy_commander_character = self.battle.team_commander[self.enemy_team]
    self.pick_animation()
    self.reset_sprite()


def delayed_enter_stage(self, dt):
    self.enter_delay -= dt

    if self.enter_delay <= 0:
        self.enter_delay = 0
        self.active = True
        if self.character_type == "air":
            self.invisible = False
            self.base_pos = Vector2(self.start_pos, self.Default_Battle_Air_Pos)
        else:
            self.base_pos = Vector2(self.start_pos, self.Default_Battle_Ground_Pos)
        battle_character_enter_stage(self)


def battle_air_character_enter_stage(self):
    """air character enter stage is only used when the group get created, not when it become active"""
    if self.active:
        self.pick_animation()


def showcase_enter_stage(self):
    self.pick_animation()

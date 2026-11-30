def status_update(self, specific_dt=0.1):
    """Calculate stat with effect from weather, skill, and status"""
    self.status_duration = {key: value - specific_dt for key, value in self.status_duration.items() if value > specific_dt}
    self.moveset_cooldown = {key: value - specific_dt for key, value in self.moveset_cooldown.items() if
                             value > specific_dt}

    current_weather = self.battle.current_weather
    if self.old_status_key != self.status_duration.keys() or (not self.immune_weather and (
            self.weather != current_weather.weather_now or current_weather.new_weather_reset)):
        # status or weather got changed from previous update
        # reset to base stat for new status update
        self.old_status_key = self.status_duration.keys()
        self.offence = self.base_offence
        self.defence = self.base_defence
        self.speed = self.base_speed
        self.animation_frame_play_time = self.Base_Animation_Frame_Play_Time
        self.health_regen = self.base_health_regen
        self.resource_regen = self.base_resource_regen
        self.element_resistance = {element: value for
                                   element, value in self.base_element_resistance.items()}
        self.resource_cost_modifier = self.base_resource_cost_modifier

        self.invisible = False
        self.blind = False
        self.false_order = False

        self.weather = current_weather.weather_now
        if not self.immune_weather and current_weather.has_stat_effect:  # apply weather effect
            if self.character_type == "air":
                self.offence *= current_weather.air_offence_modifier
                self.defence *= current_weather.air_defence_modifier
                self.speed *= current_weather.air_speed_modifier
            else:
                self.offence *= current_weather.offence_modifier
                self.defence *= current_weather.defence_modifier
                self.speed *= current_weather.speed_modifier
            if current_weather.status_effect:
                for status in current_weather.status_effect:
                    self.apply_status(status)

        if self.status_duration:  # Apply the modifier from status effect
            for status in self.status_duration:
                self.status_apply_funcs[status](self)

        if not self.false_order:
            self.commander_order = self.true_commander_order

        if self.defence < 0:  # seem like using if is faster than min()
            self.defence = 0

        self.low_offence = self.offence * 0.5
        self.dodge_chance = self.speed * 0.75
        if self.dodge_chance > 90:
            self.dodge_chance = 90

    self.run_speed = 9 * self.speed
    self.walk_speed = 4 * self.speed

    if self.no_run:
        self.run_speed = self.walk_speed

    if self.nearest_enemy_distance and self.nearest_enemy_distance < self.sprite_width:
        # enemy collide with this character, make it have trouble moving around because of traffic congestion
        if (self.base_pos[0] >= self.nearest_enemy_pos[0] and self.direction == "left") or (
                self.base_pos[0] < self.nearest_enemy_pos[0] and self.direction == "right"):  # running toward enemy
            self.run_speed *= 0.25
            self.walk_speed *= 0.25
        else:  # running from enemy, less penalty
            self.run_speed *= 0.5
            self.walk_speed *= 0.5

    if self.run_speed < 0:
        self.run_speed = 0
    if self.walk_speed < 0:
        self.walk_speed = 0

    self.health_resource_logic()

    if self.is_summon:  # summon reduce hp based on time, 1 per second
        self.health -= specific_dt
        if self.health < 0:
            self.health = 0

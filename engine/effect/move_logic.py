from pygame import Vector2

from engine.utils.rotation import set_rotate


def move_logic(self, dt: float, done: bool):
    """
    Sprite movement logic
    @param self: Effect object
    @param dt: game time
    @param done: animation done playing
    @return: True if sprite reach target and is killed
    """

    speed = self.speed
    if self.travel_wind_direction:
        new_wind_direction = self.battle.current_weather.wind_drection
        if self.current_wind_travel_direction != new_wind_direction:
            self.current_wind_travel_direction = new_wind_direction
            if new_wind_direction != "idle":
                self.travel_distance *= -1  # go opposite way
            else:  # idle wind for effect that travel with wind means it stop moving
                speed = 0

    if self.travel_distance:  # sprite that can move
        base_pos = self.base_pos
        if self.direct_shot:
            new_pos = Vector2(base_pos[0] - (speed * self.sin_angle),
                              base_pos[1] - (speed * self.cos_angle))
        else:
            move_x = self.travel_distance / (speed * dt)
            x = self.travel_progress + move_x
            y = (x * self.sin_angle - 0.5 * (x ** 2) /
                 (self.velocity ** 2 * self.cos_angle ** 2))

            new_pos = Vector2(base_pos[0] + move_x, self.start_pos[1] - y)
        move = new_pos - base_pos
        if move.length():  # sprite move
            move.normalize_ip()
            move *= speed * dt
            new_pos = base_pos + move
            if not self.travel_spin:
                new_angle = set_rotate(base_pos, new_pos)
                if abs(self.angle - new_angle) > 10:
                    self.renew_sprite = True
                    self.angle = new_angle
            else:  # spin while travel instead of angle to front direction
                new_angle = self.angle + (dt * 1000)
                if new_angle >= 360:
                    new_angle = 0
                self.renew_sprite = True
                self.angle = new_angle
            self.base_pos = new_pos
            self.travel_progress += move[0]
            self.pos = Vector2(new_pos[0] * self.screen_scale_width, new_pos[1] * self.screen_scale_height)
            
            if self.ignore_ground:
                self.travel_distance -= move.length()
                if new_pos.distance_to(self.base_target_pos) < 100:
                    self.travel_distance = 0

            if not self.random_move and (not self.travel_distance or
                                         new_pos[0] <= self.effect_base_stage_start or new_pos[
                                             0] > self.effect_base_stage_end or
                                         (not self.ignore_ground and new_pos[1] >= self.base_ground_pos) or new_pos[
                                             1] < -10000):
                # pass outside of stage or no longer move
                if new_pos[1] >= self.base_ground_pos:
                    # reach ground
                    self.travel_distance = 0
                    if self.after_reach:  # change to base image for after reach like bounce from impact
                        self.current_animation = self.animation_pool["base"][self.sprite_flip][self.width_scale][
                            self.height_scale]  # change image to base
                        self.base_image = self.current_animation[self.show_frame]
                        self.adjust_sprite()
                    self.reach_target("ground")
                    return True
                else:
                    self.reach_target("border")
                    return True

            self.adjust_sprite()

    elif done:
        self.reach_target()
        return True

    return None

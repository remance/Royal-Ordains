from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.character.character import CombatCharacter


from math import radians, cos, sin
from random import choice, uniform

from pygame import Vector2
from pygame.mixer import find_channel
from pygame.sprite import Sprite, collide_mask

from engine.character.apply_status import apply_status
from engine.constants import *
from engine.constants import Weak_To_Element
from engine.effect.adjust_sprite import adjust_sprite, damage_effect_adjust_sprite
from engine.effect.cal_damage import cal_damage
from engine.effect.check_draw import check_draw
from engine.effect.find_random_direction import find_random_direction
from engine.effect.hit_collide_check import hit_collide_check
from engine.effect.hit_register import hit_register
from engine.effect.move_logic import move_logic
from engine.effect.play_animation import play_animation
from engine.effect.reach_target import reach_target, showcase_reach_target
from engine.effect.remain_logic import remain_logic
from engine.utils.common import calculate_projectile_velocity, clean_object, compensate_distance
from engine.utils.rotation import set_rotate, convert_projectile_degree_angle


class Effect(Sprite):
    apply_status = apply_status
    clean_object = clean_object

    character_list: dict = None
    containers = None
    effect_animation_pool: dict = None
    effect_list: dict = None
    sound_effect_pool: dict = {}
    battle = None
    screen_scale = (1, 1)
    screen_scale_width = screen_scale[0]
    screen_scale_height = screen_scale[1]
    collision_grid_height = 0
    collision_grid_width = 0

    adjust_sprite = adjust_sprite
    cal_damage = cal_damage
    check_draw = check_draw
    find_random_direction = find_random_direction
    hit_collide_check = hit_collide_check
    hit_register = hit_register
    move_logic = move_logic
    play_animation = play_animation
    reach_target = reach_target
    remain_logic = remain_logic

    Base_Animation_Frame_Play_Time = Base_Animation_Frame_Play_Time
    Default_Ground_Pos = Default_Battle_Ground_Pos

    def __init__(self, owner: dict | CombatCharacter,
                 part_stat: list | tuple, moveset=None, base_target_pos=None, from_owner=True):
        """Effect sprite that does not affect character on its own but can travel and
        create other Effect when reach target"""

        self._layer = 999999999999999999999997

        Sprite.__init__(self, self.containers)

        self.current_moveset = moveset

        self.enemy_status_effect = ()
        self.power = 0
        self.element = None
        self.penetrate = 0
        self.no_defence = False
        self.no_dodge = False

        self.camera = self.battle.camera
        self.battle_camera_drawer = self.battle.battle_camera_object_drawer
        self.battle_camera_drawer.add(self)
        self.last_grid = self.battle.last_grid
        self.show_frame = 0
        self.frame_timer = 0
        self.renew_sprite = True
        self.repeat_animation = False
        self.effect_base_stage_start = -10000
        self.effect_base_stage_end = self.battle.effect_base_stage_end
        self.is_effect_type = True
        self.remain_check = False
        self.one_hit_per_enemy = False
        self.travel_spin = False
        self.ignore_ground = False
        self.reverse_animation = False
        self.travel_distance = 0
        self.travel_progress = 0
        self.travel = False
        self.direct_shot = True  # determine what method to use for sprite movement
        self.sound_effect = None
        self.sound_timer = 0
        self.sound_duration = 0
        self.shake_value = 0
        self.duration = 0
        self.duration_hit_reset = 0
        self.max_duration = 0
        self.x_momentum = 0  # only use for reach bouncing off
        self.y_momentum = 0
        self.random_move = False
        self.travel_wind_direction = False
        self.current_wind_travel_direction = None
        self.speed = 0
        self.start_move_delay = 0
        self.base_target_pos = base_target_pos

        self.owner = owner
        self.part_stat = part_stat
        self.effect_name = self.part_stat[0]
        self.part_name = self.part_stat[1]
        if self.part_name.split("_")[-1].isdigit():
            self.part_name = " ".join(self.part_name.split("_")[:-1])

        self.angle = self.part_stat[4]
        self.sprite_flip = self.part_stat[5]
        self.width_scale = self.part_stat[7]
        self.height_scale = self.part_stat[8]
        self.animation_pool = self.effect_animation_pool[self.effect_name]
        self.current_animation = self.animation_pool[self.part_name][self.sprite_flip][self.width_scale][
            self.height_scale]
        self.len_current_animation = len(self.current_animation)

        self.max_show_frame = self.len_current_animation - 1

        self.base_image = self.current_animation[self.show_frame]
        self.image = None

        self.owner_data = {}
        if self.owner:
            # any change made here for effect stat must be adjusted in
            # battle.activate_strategy, datastat.strategy_list, and below
            if type(self.owner) is not dict:
                self.offence = self.owner.offence
                self.low_offence = self.owner.low_offence
                self.impact = self.owner.impact
                self.impact_sum = self.owner.impact_sum
                self.critical_chance = self.owner.critical_chance
                self.team = self.owner.team
                self.direction = self.owner.direction
                self.enemy_collision_grids = self.owner.ground_enemy_collision_grids
            else:  # "owner" as dict data, typically for after effect or strategy
                self.offence = self.owner["offence"]
                self.low_offence = self.owner["low_offence"]
                self.impact = self.owner["impact"]
                self.impact_sum = self.owner["impact_sum"]
                self.critical_chance = self.owner["critical_chance"]
                self.team = self.owner["team"]
                self.direction = self.owner["direction"]
                self.enemy_collision_grids = self.battle.all_team_ground_enemy_collision_grids[self.team]

            self.owner_data = {"offence": self.offence, "low_offence": self.low_offence,
                               "impact": self.impact, "impact_sum": self.impact_sum,
                               "critical_chance": self.critical_chance,
                               "team": self.team, "direction": self.direction}

        # it is required that independent effect must exist in effect stat data
        effect_stat = self.effect_list[self.effect_name]
        self.effect_stat = effect_stat
        effect_stat_property = effect_stat["Property"]
        self.speed = effect_stat["Travel Speed"]
        self.after_reach_effect = effect_stat["After Reach Effect"]
        self.after_reach = effect_stat["After Reach"]
        self.duration = effect_stat["Duration"]
        self.shake_value = effect_stat["Shake Value"]
        self.max_duration = self.duration
        if self.max_duration:
            self.repeat_animation = True
        if effect_stat["Sound Effect"] and effect_stat["Sound Effect"] in self.sound_effect_pool:
            self.sound_distance = effect_stat["Sound Distance"]
            self.sound_effect = choice(self.sound_effect_pool[effect_stat["Sound Effect"]])
            self.sound_duration = self.sound_effect.get_length()
            self.sound_timer = self.sound_duration
        if "travel_spin" in effect_stat_property:
            self.travel_spin = True
        if "ignore_ground" in effect_stat_property:
            self.ignore_ground = True
        if "start_move_delay" in effect_stat_property:
            self.start_move_delay = effect_stat_property["start_move_delay"]

        if from_owner:
            self.pos = Vector2(self.owner.pos[0] + (self.part_stat[2] * self.screen_scale_width),
                               self.owner.pos[1] + (self.part_stat[3] * self.screen_scale_height))
            self.base_ground_pos = self.owner.base_ground_pos
        else:
            self.pos = Vector2(self.part_stat[2], self.part_stat[3])
            self.base_ground_pos = self.Default_Ground_Pos

        self.grid_range_x = []
        self.grid_range_y = []
        self.base_pos = Vector2(self.pos[0] / self.screen_scale_width, self.pos[1] / self.screen_scale_height)
        self.start_pos = Vector2(self.base_pos)

        moveset_property = {}

        if moveset:
            moveset_property = moveset["Property"]

            self.power = moveset["Power"]
            self.element = moveset["Element"]
            self.penetrate = moveset["Penetrate"]

            self.enemy_status_effect = moveset["Effect Enemy Status"]
            if "no_defence" in moveset_property:
                self.no_defence = True
            if "no_dodge" in moveset_property:
                self.no_dodge = True
            if "reverse_animation" in moveset_property:
                self.reverse_animation = True
                self.show_frame = self.max_show_frame

            if "effect_target_placement" in moveset:
                # effect moveset that place effect at target right away
                self.pos = Vector2(self.base_target_pos[0] * self.screen_scale_width,
                                   self.base_target_pos[1] * self.screen_scale_height)
                self.base_ground_pos = self.owner.base_ground_pos
            elif "override_target" in moveset_property:  # effect has specific target
                if self.base_target_pos:
                    self.base_target_pos = list(self.base_target_pos)
                else:
                    self.base_target_pos = list(self.base_pos)

                if "ground" in moveset_property["override_target"]:  # target is to reach ground
                    self.base_target_pos[1] = self.base_ground_pos
                elif "self_height" in moveset_property["override_target"]:
                    # target is at the same height as self, used for direct moving effect like bullet
                    self.base_target_pos[1] = self.base_pos[1]

                if "bottom" in moveset_property["override_target"]:  # target is based on bottom of image rather center
                    self.base_target_pos[1] = self.base_target_pos[1] - (
                            self.base_image["sprite"][0].get_height() / 2) / self.screen_scale_height

                if "use_range" in moveset_property["override_target"]:
                    if self.angle < 0:  # angle facing right direction
                        self.base_target_pos[0] += moveset["Range"]
                    else:
                        self.base_target_pos[0] -= moveset["Range"]
                self.base_target_pos = tuple(self.base_target_pos)
            if moveset["Range"] and self.speed:
                # effect in moveset with range mean the effect can move on its own
                self.travel = True
                self.travel_distance = moveset["Range"]
            if "random_move" in moveset_property:
                self.random_move = True
            if "travel_wind_direction" in moveset_property:
                self.travel_wind_direction = True
            if "one_hit_per_enemy" in moveset_property:
                self.one_hit_per_enemy = True
            if "ignore_ground" in moveset_property:
                self.ignore_ground = True
            if ("enemy" in moveset["AI Condition"] and
                    "target_type" in moveset["AI Condition"]["enemy"] and
                    moveset["AI Condition"]["enemy"]["target_type"] == "air"):
                # effect intend to hit air enemy only
                self.enemy_collision_grids = self.battle.all_team_air_enemy_collision_grids[self.team]

        self.current_moveset_property = moveset_property

        if self.base_target_pos and "no_travel" not in effect_stat_property and effect_stat["Travel Speed"]:
            if "direct" in moveset_property:  # direct shot, not use projectile movement with velocity
                self.angle = set_rotate(self.base_pos, self.base_target_pos)
            else:
                self.direct_shot = False
                if "arc" in moveset_property:
                    target_distance = self.base_target_pos[0] - self.base_pos[0]
                    self.travel_distance = target_distance
                    if abs(self.travel_distance) > moveset["Range"]:  # can not travel more than range
                        if self.travel_distance < 0:
                            self.travel_distance = -moveset["Range"]
                        else:
                            self.travel_distance = moveset["Range"]

                    # arc effect destination is enemy target rather than as far as it can travel
                    if moveset_property["arc"] == "high":  # change angle for arc projectile effect
                        self.angle = uniform(60, 85)
                    elif moveset_property["arc"] == "low":
                        self.angle = uniform(10, 30)
                    else:
                        self.angle = uniform(30, 60)
                    if self.owner.direction == "left":
                        self.angle *= -1
                else:
                    # convert from data angle to projectile calculable
                    self.travel_distance = moveset["Range"]
                    if self.base_target_pos[0] - self.base_pos[0] < 0:
                        self.travel_distance *= -1
                    self.angle = convert_projectile_degree_angle(self.angle)
                # apply inaccuracy using offence
                offence_mistake = self.offence
                if offence_mistake > 100:
                    offence_mistake = 100
                offence_mistake = 1 - (offence_mistake / 110)
                if offence_mistake <= 0:
                    offence_mistake = 0
                else:
                    offence_mistake = self.travel_distance / 2 * offence_mistake
                self.travel_distance = uniform(self.travel_distance - offence_mistake,
                                               self.travel_distance + offence_mistake)

        if not self.angle:  # somehow angle 0 doesn't seem to work correctly?
            self.angle = 360

        self.sin_angle = sin(radians(self.angle))
        self.cos_angle = cos(radians(self.angle))
        self.velocity = 0
        if self.travel_distance:
            self.velocity = calculate_projectile_velocity(abs(self.angle), abs(self.travel_distance))
            self.velocity = calculate_projectile_velocity(abs(self.angle),
                                                          compensate_distance(self.velocity, self.cos_angle,
                                                                              abs(self.travel_distance)))
        if not self.speed:  # reset travel distance for effect with no speed
            self.travel_distance = 0

        self.animation_frame_play_time = self.Base_Animation_Frame_Play_Time
        if self.len_current_animation == 1:  # effect with no animation play a bit longer
            self.animation_frame_play_time = 0.2
        if "play_time_mod" in effect_stat_property:
            self.animation_frame_play_time *= effect_stat_property["play_time_mod"]

        self.adjust_sprite()

    def update(self, dt):
        if self.remain_check:  # already reach target and now remain in some way like bouncing off
            if self.remain_logic(dt):
                return

        else:
            if self.sound_effect:
                if self.sound_timer < self.sound_duration:
                    self.sound_timer += dt
                elif self.sound_distance > self.base_pos.distance_to(self.battle.base_camera_center_pos):  # play sound
                    self.battle.add_sound_effect_queue(self.sound_effect, self.base_pos,
                                                       self.sound_distance, self.shake_value)
                    if self.travel:  # remove sound for moving effect
                        self.sound_effect = None
                    self.sound_timer = 0

            if self.duration:  # only clear for sprite with duration
                current_weather = self.battle.current_weather
                self.duration -= dt
                if current_weather.element == Weak_To_Element[self.element]:
                    # effect with weak element against weather receive duration penalty based on weather strength
                    self.duration -= dt * current_weather.cal_level
                if self.duration <= 0:
                    self.reach_target()
                    return

            done, just_start = self.play_animation(self.animation_frame_play_time, dt, False)

            if not self.start_move_delay:
                if self.move_logic(dt, done):
                    return
            else:
                self.start_move_delay -= dt
                if self.start_move_delay < 0:
                    self.start_move_delay = 0

        self.check_draw()

    def cutscene_update(self, dt):
        """All type of effect update the same during cutscene"""
        self.update(dt)


class DamageEffect(Effect):
    adjust_sprite = damage_effect_adjust_sprite

    def __init__(self, owner, stat, moveset, base_target_pos=None, from_owner=True):
        Effect.__init__(self, owner, stat, moveset=moveset, base_target_pos=base_target_pos,
                        from_owner=from_owner)
        self.already_hit = []  # list of character already got hit with time by sprite for sprite with no duration

    def update(self, dt):
        if self.remain_check:  # already reach target and now either sticking or bouncing off
            if self.remain_logic(dt):
                return
        else:
            if self.sound_effect:
                if self.sound_timer < self.sound_duration:
                    self.sound_timer += dt
                elif self.sound_distance > self.base_pos.distance_to(self.battle.base_camera_center_pos):  # play sound
                    print('test')
                    self.battle.add_sound_effect_queue(self.sound_effect, self.base_pos,
                                                       self.sound_distance, self.shake_value)
                    if self.travel:  # remove sound for moving effect
                        self.sound_effect = None
                    self.sound_timer = 0
            if not self.hit_collide_check():
                if self.duration:  # only clear for sprite with duration
                    current_weather = self.battle.current_weather
                    if not self.one_hit_per_enemy:
                        # reset already hit every 1 second for effect with duration and not with one hit condition
                        self.duration_hit_reset += dt
                        if self.duration_hit_reset >= 1:
                            self.duration_hit_reset -= 1
                            self.already_hit = []
                    self.duration -= dt
                    if current_weather.element == Weak_To_Element[self.element]:
                        # effect with weak element against weather receive duration penalty based on weather strength
                        self.duration -= dt * current_weather.cal_level
                    if self.duration <= 0:
                        self.reach_target()
                        return

                done, just_start = self.play_animation(self.animation_frame_play_time, dt, False)
                if not self.start_move_delay:
                    if self.move_logic(dt, done):
                        return
                else:
                    self.start_move_delay -= dt
                    if self.start_move_delay < 0:
                        self.start_move_delay = 0
            else:
                return
        self.check_draw()


class TrapEffect(DamageEffect):
    adjust_sprite = damage_effect_adjust_sprite

    def __init__(self, owner, stat, moveset, from_owner=True):
        """Trap sprite generated from moveset rather than its own character that can trigger when character come near,
        the trap sprite itself does no damage"""
        DamageEffect.__init__(self, owner, stat, moveset=moveset, from_owner=from_owner)
        self.activate = False
        self.moveset = moveset

    def update(self, dt):
        if self.sound_effect and self.sound_timer < self.sound_duration:
            self.sound_timer += dt

        done, just_start = self.play_animation(self.animation_frame_play_time, dt)

        if self.activate and done:
            if self.sound_effect and self.sound_distance > self.base_pos.distance_to(
                    self.battle.base_camera_center_pos):
                # play sound, check for distance here to avoid timer reset when not on screen
                self.battle.add_sound_effect_queue(self.sound_effect, self.base_pos,
                                                   self.sound_distance, 0)
                self.sound_timer = 0
            self.reach_target()
            return

        if self.duration > 0:
            self.duration -= dt
            if self.duration <= 0:  # activate when trap duration run out
                self.activate_trap()

        for grid_x in self.grid_range_x:
            for grid_y in self.grid_range_y:
                for enemy in self.enemy_collision_grids[grid_y][grid_x]:
                    if enemy.alive and collide_mask(self, enemy):
                        # activate when enemy collide
                        self.activate_trap()
        self.check_draw()

    def activate_trap(self):
        # change image to activate
        self.current_animation = self.animation_pool["activate"][self.sprite_flip][self.width_scale][self.height_scale]
        self.animation_frame_play_time = self.Base_Animation_Frame_Play_Time  # reset animation play speed
        if self.len_current_animation == 1:  # effect with no animation play a bit longer
            self.animation_frame_play_time = 0.2
        self.base_image = self.current_animation[self.show_frame]
        self.renew_sprite = True
        self.adjust_sprite()
        self.activate = True
        self.repeat_animation = False


class StatusEffect(Effect):
    def __init__(self, owner, stat):
        Effect.__init__(self, owner, stat, None)
        self.pos = self.owner.pos
        self.rect.midbottom = self.owner.pos

    def update(self, dt):
        done, just_start = self.play_animation(self.animation_frame_play_time, dt)
        if self.owner.alive:
            self.pos = self.owner.pos
            self.rect.midbottom = self.owner.pos

        if self.sound_effect and self.sound_timer < self.sound_duration:
            self.sound_timer += dt

        if (self.sound_effect and self.sound_timer >= self.sound_duration and
                self.sound_distance > self.base_pos.distance_to(self.battle.base_camera_center_pos)):
            # play sound, check for distance here to avoid timer reset when not on screen
            self.battle.add_sound_effect_queue(self.sound_effect, self.base_pos,
                                               self.sound_distance, 0)
            self.sound_effect = None
            self.sound_timer = 0

        if done:  # no duration, kill effect when animation end
            self.clean_object()
            return

        self.check_draw()


class ShowcaseEffect(Effect):
    reach_target = showcase_reach_target

    Default_Ground_Pos = Default_Showcase_Character_POS[1]

    def __init__(self, owner: dict | CombatCharacter,
                 part_stat: list | tuple, base_target_pos=None, from_owner=True):
        """Effect sprite that does not affect character on its own but can travel and
        create other Effect when reach target"""
        self._layer = 999999999999999999999997

        Sprite.__init__(self, self.containers)
        self.battle.game.add_to_ui_updater(self)
        self.show_frame = 0
        self.frame_timer = 0
        self.renew_sprite = True
        self.repeat_animation = False
        self.effect_base_stage_start = -1000
        self.effect_base_stage_end = 5000
        self.base_target_pos = base_target_pos

        self.owner = owner
        self.part_stat = part_stat
        self.effect_name = self.part_stat[0]
        self.part_name = self.part_stat[1]
        if self.part_name.split("_")[-1].isdigit():
            self.part_name = " ".join(self.part_name.split("_")[:-1])

        self.direction = "right"
        self.owner_data = {"direction": self.direction}

        if from_owner:
            self.pos = Vector2(self.owner.pos[0] + (self.part_stat[2] * self.screen_scale_width),
                               self.owner.pos[1] + (self.part_stat[3] * self.screen_scale_height))
            self.base_ground_pos = self.owner.base_ground_pos
        else:
            self.pos = Vector2(self.part_stat[2], self.part_stat[3])
        self.base_ground_pos = self.Default_Ground_Pos

        self.base_pos = Vector2(self.pos[0] / self.screen_scale_width, self.pos[1] / self.screen_scale_height)
        self.start_pos = Vector2(self.base_pos)
        self.angle = self.part_stat[4]
        self.sprite_flip = self.part_stat[5]
        self.width_scale = self.part_stat[7]
        self.height_scale = self.part_stat[8]
        self.remain_check = False
        self.one_hit_per_enemy = False
        self.travel_spin = False
        self.ignore_ground = False
        self.travel_distance = 0
        self.travel_progress = 0
        self.travel = False
        self.direct_shot = False  # determine what method to use for sprite movement
        self.reverse_animation = False
        self.sound_effect = None
        self.sound_timer = 0
        self.sound_duration = 0
        self.shake_value = 0
        self.duration = 0
        self.duration_hit_reset = 0
        self.max_duration = 0
        self.x_momentum = 0  # only use for reach bouncing off
        self.y_momentum = 0

        self.travel_wind_direction = False
        self.random_move = False

        self.speed = 0

        # it is required that independent effect must exist in effect stat data
        effect_stat = self.effect_list[self.effect_name]
        self.effect_stat = effect_stat
        effect_stat_property = effect_stat["Property"]
        self.speed = effect_stat["Travel Speed"]
        self.after_reach_effect = effect_stat["After Reach Effect"]
        self.after_reach = effect_stat["After Reach"]
        self.duration = effect_stat["Duration"]
        if self.duration:  # reset duration to only 2 seconds for showcase effects
            self.duration = 2
        self.max_duration = self.duration
        if self.max_duration:
            self.repeat_animation = True
        if effect_stat["Sound Effect"] and effect_stat["Sound Effect"] in self.sound_effect_pool:
            self.sound_distance = effect_stat["Sound Distance"]
            self.sound_effect = choice(self.sound_effect_pool[effect_stat["Sound Effect"]])
            self.sound_duration = self.sound_effect.get_length()
            self.sound_timer = self.sound_duration
            if self.sound_duration > 2 and self.travel_distance:
                self.sound_timer = self.sound_duration / 0.5
        if "travel_spin" in effect_stat_property:
            self.travel_spin = True
        if self.base_target_pos and "no_travel" not in effect_stat_property and effect_stat["Travel Speed"]:
            target_distance = self.base_target_pos[0] - self.base_pos[0]
            self.travel_distance = target_distance
            self.angle = set_rotate(self.base_pos, self.base_target_pos)
            self.direct_shot = True
            if self.owner.direction == "left":
                self.angle *= -1

        self.velocity = 0
        if self.travel_distance:
            self.velocity = calculate_projectile_velocity(self.angle, self.travel_distance)
            if type(self.velocity) is complex:
                self.velocity = 10000

        self.sin_angle = sin(radians(self.angle))
        self.cos_angle = cos(radians(self.angle))

        if not self.speed:  # reset travel distance for effect with no speed
            self.travel_distance = 0
        self.animation_pool = self.effect_animation_pool[self.effect_name]
        self.current_animation = self.animation_pool[self.part_name][self.sprite_flip][self.width_scale][
            self.height_scale]
        self.len_current_animation = len(self.current_animation)
        self.max_show_frame = self.len_current_animation - 1
        self.animation_frame_play_time = self.Base_Animation_Frame_Play_Time
        if self.len_current_animation == 1:  # effect with no animation play a bit longer
            self.animation_frame_play_time = 0.2
        self.base_image = self.current_animation[self.show_frame]
        self.image = None
        self.adjust_sprite()

    def update(self, dt):
        if self.sound_effect:
            if self.sound_timer < self.sound_duration:
                self.sound_timer += dt
            else:  # play sound
                sound_effect_channel = find_channel()
                if sound_effect_channel:
                    sound_effect_channel.set_volume(self.battle.play_effect_volume)
                    sound_effect_channel.play(self.sound_effect)
                self.battle.add_sound_effect_queue(self.sound_effect, self.base_pos,
                                                   self.sound_distance, self.shake_value)
                if self.travel:
                    self.sound_effect = None
                self.sound_timer = 0

        done, just_start = self.play_animation(self.animation_frame_play_time, dt, False)
        if self.duration:  # only clear for sprite with duration
            self.duration -= dt
            if self.duration <= 0:
                self.reach_target()
                return

        self.move_logic(dt, done)

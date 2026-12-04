from functools import lru_cache
from operator import itemgetter

from engine.constants import Default_Screen_Width, Collision_Grid_X_Per_Battle_Scene
from engine.utils.common import empty_method

grid_width = Default_Screen_Width / Collision_Grid_X_Per_Battle_Scene


@lru_cache(maxsize=8192)
def find_grid_range(base_pos_x, max_range_check, last_grid):
    grid_left = int((base_pos_x - max_range_check) / grid_width)
    if grid_left < 0:
        grid_left = 0
    elif grid_left >= last_grid:
        grid_left = last_grid - 1
    grid_right = int((base_pos_x + max_range_check) / grid_width) + 1
    if grid_right > last_grid:
        grid_right = last_grid
    return range(grid_left, grid_right)


def get_near_enemy(self, near_enemy):
    base_pos = self.base_pos
    near_enemy = sorted(
        {key: abs(key.base_pos.distance_to(base_pos) - key.sprite_width) for key in near_enemy}.items(),
        key=itemgetter(1))  # sort the closest enemy
    if near_enemy:
        self.nearest_enemy = near_enemy[0][0]
        self.nearest_enemy_distance = near_enemy[0][1]
        self.nearest_enemy_pos = self.nearest_enemy.base_pos
        ai_max_attack_range = self.ai_max_attack_range
        ai_enemy_max_effect_range = self.ai_enemy_max_effect_range
        furthest_attack_enemy = [key for key in near_enemy if key[1] <= ai_max_attack_range]
        if furthest_attack_enemy:
            self.furthest_enemy = furthest_attack_enemy[-1][0]
            self.furthest_enemy_distance = furthest_attack_enemy[-1][1]
            self.furthest_enemy_pos = self.furthest_enemy.base_pos
        # keep self.near_enemy for status effect apply check
        if self.ai_enemy_max_effect_range:
            self.near_enemy = [key for key in near_enemy if key[1] <= ai_enemy_max_effect_range]
        else:
            self.near_enemy = []


def base_ai_prepare(self):
    self.nearest_enemy = None
    self.nearest_enemy_distance = None
    self.nearest_enemy_pos = None
    self.furthest_enemy = None
    self.furthest_enemy_distance = None
    self.furthest_enemy_pos = None
    self.nearest_ally = None
    self.nearest_ally_pos = None
    self.nearest_ally_distance = None
    return find_grid_range(int(self.base_pos[0]), self.max_enemy_range_check, self.last_grid)


def ground_ai_prepare(self):
    """find distance of enemies and allies within range"""
    grid_range = base_ai_prepare(self)
    all_ground_enemy_collision_grid = self.ground_enemy_collision_grids[-1]
    near_enemy = [enemy for grid in grid_range for enemy in all_ground_enemy_collision_grid[grid] if
                  not enemy.invisible and not enemy.no_target]
    self.get_near_enemy(near_enemy)

    if self.ai_ally_max_effect_range:
        base_pos = self.base_pos
        ai_ally_max_effect_range = self.ai_ally_max_effect_range
        self.near_ally = sorted({key: key.base_pos.distance_to(base_pos) for key in self.ally_list}.items(),
                                key=itemgetter(1))  # sort the closest friend
        self.near_ally = [key for key in self.near_ally if key[1] <= ai_ally_max_effect_range and key[0] is not self]
        if self.near_ally:
            self.nearest_ally = self.near_ally[0][0]
            self.nearest_ally_pos = self.near_ally[0][0].base_pos
            self.nearest_ally_distance = self.near_ally[0][1]


def sub_character_ai_prepare(self):
    """Use distance of enemies and allies within range from the main character"""
    if self.main_character:
        main_character = self.main_character
        self.nearest_enemy = main_character.nearest_enemy
        self.nearest_enemy_distance = main_character.nearest_enemy_distance
        self.nearest_enemy_pos = main_character.nearest_enemy_pos
        self.nearest_ally = main_character.nearest_ally
        self.nearest_ally_pos = main_character.nearest_ally_pos
        self.nearest_ally_distance = main_character.nearest_ally_distance
        self.near_enemy = main_character.near_enemy
        self.near_ally = main_character.near_ally  # sort the closest friend
        self.furthest_enemy = main_character.furthest_enemy
        self.furthest_enemy_distance = main_character.furthest_enemy_distance
        self.furthest_enemy_pos = main_character.furthest_enemy_pos


def interceptor_ai_prepare(self):
    """Check only for air enemy"""
    grid_range = base_ai_prepare(self)
    near_enemy = [enemy for grid in grid_range for enemy in self.air_enemy_collision_grids[-1][grid] if
                  not enemy.invisible and not enemy.no_target]
    self.get_near_enemy(near_enemy)


def bomber_ai_prepare(self):
    """Check only for ground enemy"""
    grid_range = base_ai_prepare(self)
    all_ground_enemy_collision_grid = self.ground_enemy_collision_grids[-1]
    near_enemy = [enemy for grid in grid_range for enemy in all_ground_enemy_collision_grid[grid] if
                  not enemy.invisible and not enemy.no_target]
    self.get_near_enemy(near_enemy)


def fighter_ai_prepare(self):
    """Check for both ground and air enemy"""
    grid_range = base_ai_prepare(self)
    all_ground_enemy_collision_grid = self.ground_enemy_collision_grids[-1]
    all_air_enemy_collision_grid = self.air_enemy_collision_grids[-1]
    near_enemy = [enemy for grid in grid_range for enemy in all_ground_enemy_collision_grid[grid] if
                  not enemy.invisible and not enemy.no_target] + [enemy for grid in grid_range for enemy in
                                                                  all_air_enemy_collision_grid[grid] if
                                                                  not enemy.invisible and not enemy.no_target]
    self.get_near_enemy(near_enemy)


ai_prepare_dict = {"default": ground_ai_prepare, "melee": ground_ai_prepare, "range": ground_ai_prepare,
                   "mix": ground_ai_prepare, "flank": ground_ai_prepare, "nice": ground_ai_prepare,
                   "curious": ground_ai_prepare, "territorial": ground_ai_prepare, "trap": ground_ai_prepare,
                   "interceptor": interceptor_ai_prepare, "fighter": fighter_ai_prepare,
                   "bomber": bomber_ai_prepare, "sub_character": sub_character_ai_prepare}
from collections.abc import Iterable
from math import radians, sin

import pygame
import pygame.freetype

from engine.updater.updater import ReversedLayeredUpdates


def empty_method(*args):
    pass


def cutscene_update(self, *args, **kwargs):
    """call cutscene update method of every member sprite instead of update

    Group.update(*args, **kwargs): return None

    Calls the update method of every member sprite. All arguments that
    were passed to this method are passed to the Sprite cutscene_update function.

    """
    for sprite in self.sprites():
        if hasattr(sprite, "cutscene_update"):
            sprite.cutscene_update(*args, **kwargs)
        else:
            sprite.update(*args, **kwargs)


def change_group(item, group, change):
    """Change group of the item, use for multiple change in loop"""
    if change == "add":
        group.add(item)
    elif change == "remove":
        group.remove(item)


def keyboard_mouse_press_check(button_type, button, is_button_just_down, is_button_down, is_button_just_up):
    """
    Check for button just press, holding, and release for keyboard or mouse
    :param button_type: pygame.key, pygame.mouse, or pygame.
    :param button: button index
    :param is_button_just_down: button is just press last update
    :param is_button_down: button is pressing after first update
    :param is_button_just_up: button is just release last update
    :return: new state of is_button_just_down, is_button_down, is_button_just_up
    """
    if button_type.get_pressed()[button]:
        # press button
        if not is_button_just_down:
            if not is_button_down:  # fresh press
                is_button_just_down = True
        else:  # already press in previous frame, now hold until release
            is_button_just_down = False
            is_button_down = True
    else:  # no longer press
        is_button_just_down = False
        if is_button_just_down or is_button_down:
            is_button_just_up = True
            is_button_just_down = False
            is_button_down = False
        elif is_button_just_up:
            is_button_just_up = False

    return is_button_just_down, is_button_down, is_button_just_up


def edit_config(section, option, value, filename, config):
    """
    Edit config file at specific section
    :param section: Section name
    :param option: Part that will be changed
    :param value: Changed value in string text
    :param filename: Config file name
    :param config: Config object
    :return:
    """
    config.set(section, option, str(value))
    with open(filename, "w") as configfile:
        config.write(configfile)
    configfile.close()


def compensate_distance(velocity, cos_angle, distance):
    """For some reason the calculate_projectile_velocity function below is not correct, need to compensate distance
    to find more accurate result"""
    compens = velocity ** 2 * cos_angle ** 2
    if compens < distance:
        if cos_angle > 0.5:
            return distance * (distance / compens) ** 0.5
        else:
            return distance * (distance / compens) / 2
    return distance


def calculate_projectile_target(velocity, angle):
    return velocity ** 2 * sin(2 * radians(angle))


def calculate_projectile_velocity(angle, distance):
    """Velocity required for object to reach give distance and angle"""
    if angle:
        if angle in (0, -90, 90, -180, 180, -360, 360):
            return distance / 10
        elif angle > 90:
            return (distance / (sin(2 * radians(-angle)))) ** 0.5
        else:
            return (distance / (sin(2 * radians(angle)))) ** 0.5
    else:
        return distance / 100


def float_check(value):
    try:
        float(value)
        return True
    except ValueError:
        return


def clean_group_object(groups):
    """Clean all attributes of every object in group in list"""
    for group in groups:
        if len(group) > 0:
            if type(group) in (pygame.sprite.Group, list, tuple, ReversedLayeredUpdates,
                               pygame.sprite.LayeredUpdates):
                for stuff in group:
                    clean_object(stuff)
                group.empty()
            elif type(group) is dict:
                for stuff in group.values():
                    if isinstance(stuff, Iterable):
                        for item in stuff:
                            clean_object(item)
                    else:
                        clean_object(stuff)
            else:
                group.kill()
                group.delete()
                del group


def clean_object(this_object):
    """Clean all attributes of the object and delete it"""
    this_object.kill()
    for attribute in tuple(this_object.__dict__.keys()):
        this_object.__delattr__(attribute)
    del this_object

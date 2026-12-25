import csv

from os import sep, listdir
from os.path import join, split, normpath
from pathlib import Path

from engine.data.datastat import stat_convert
from engine.utils.data_loading import load_image, load_images

def read_anim_data(art_style_dir, anim_column_header):
    pool = {}
    part_folder = Path(join(art_style_dir))
    files = [split(x)[-1].replace(".csv", "") for x in part_folder.iterdir() if
             ".csv" in split(x)[-1] and
             "lock." not in split(x)[-1]]
    for file in files:
        with open(join(art_style_dir, file + ".csv"), encoding="utf-8",
                  mode="r") as edit_file:
            rd = csv.reader(edit_file, quoting=csv.QUOTE_MINIMAL)
            rd = [row for row in rd]
            part_name_header = rd[0]
            list_column = anim_column_header  # value in list only
            list_exclude = ["Name"]
            str_column = [item for item in list_column if
                          item not in list_exclude and any(ext in item for ext in list_exclude)]
            str_column = [index for index, item in enumerate(part_name_header) if item in str_column]
            list_column = [item for item in list_column if
                           item not in list_exclude and any(ext in item for ext in list_exclude) is False]
            list_column = [index for index, item in enumerate(part_name_header) if item in list_column]
            part_name_header = part_name_header[1:]  # keep only part name for list ref later
            animation_pool = {}
            for row_index, row in enumerate(rd):
                if row_index > 0:
                    key = row[0].split("/")[0]
                    for n, i in enumerate(row):
                        row = stat_convert(row, n, i, list_column=list_column, str_column=str_column)
                    row = row[1:]
                    if key in animation_pool:
                        animation_pool[key].append(
                            {part_name_header[item_index]: item for item_index, item in enumerate(row)})
                    else:
                        animation_pool[key] = [
                            {part_name_header[item_index]: item for item_index, item in enumerate(row)}]
            pool[file] = animation_pool
            part_name_header = [item for item in part_name_header if item != "sound_effect" and
                                "property" not in item]
            edit_file.close()
    return pool, part_name_header


def anim_to_pool(animation_name, pool, char, activate_list, new=False, replace=None, duplicate=None):
    """Add animation to animation pool data"""
    if replace is not None:  # rename animation
        pool[animation_name] = pool.pop(replace)
    elif duplicate is not None:
        pool[animation_name] = [
            {key: [small_value for small_value in value] if type(value) == list else value for key, value in
             this_frame.items()} for this_frame in pool[duplicate]]
    else:
        if animation_name not in pool:
            pool[animation_name] = []
        if new:
            pool[animation_name] = [frame for index, frame in enumerate(char.frame_list) if
                                    frame != {} and activate_list[index]]
        else:
            pool[animation_name] = [frame for index, frame in enumerate(char.frame_list) if
                                    frame != {} and activate_list[index]]


def anim_save_pool(main_dir, pool, race_name, anim_column_header):
    """Save animation pool data"""
    with open(join(main_dir, "data", "animation", race_name + ".csv"),
              mode="w",
              encoding='utf-8', newline="") as edit_file:
        filewriter = csv.writer(edit_file, delimiter=",", quotechar='"', quoting=csv.QUOTE_MINIMAL)
        save_list = pool
        final_save = [[item for item in anim_column_header]]
        for item in list(save_list.items()):
            for frame_num, frame in enumerate(item[1]):
                subitem = [tiny_item for tiny_item in list(frame.values())]
                for item_index, min_item in enumerate(subitem):
                    if type(min_item) == list:
                        min_item = [this_item if type(this_item) != float else round(this_item, 1) for this_item in
                                    min_item]
                        min_item = [int(this_item) if type(this_item) == float and int(this_item) == this_item else
                                    this_item for this_item in min_item]
                        new_item = str(min_item)
                        for character in "'[]":
                            new_item = new_item.replace(character, "")
                        new_item = new_item.replace(", ", ",")
                        subitem[item_index] = new_item
                new_item = [item[0] + "/" + str(frame_num)] + subitem
                final_save.append(new_item)
        for row in final_save:
            filewriter.writerow(row)
        edit_file.close()


def anim_del_pool(pool, animation_name):
    """Delete animation from animation pool data"""
    if animation_name in pool:
        del pool[animation_name]


def prepare_sprite_pool(animation_dir, char_list):
    exist_body_sprite = {}
    exist_effect_sprite = {}
    for char in char_list:
        if char != "":
            exist_body_sprite[char] = {}
            part_folder = Path(join(animation_dir, "sprite", "character", char))
            sub1_directories = [split(
                sep.join(
                    normpath(x).split(sep)[normpath(x).split(sep).index(char):]))
                for x in part_folder.iterdir() if x.is_dir()]

            for folder1 in sub1_directories:
                sub_part_folder = Path(join(animation_dir, "sprite", "character", char, folder1[-1]))
                file_list = sorted(list(set([item.split(".")[0] for item in listdir(sub_part_folder)])))
                exist_body_sprite[char][folder1[-1]] = file_list

    part_folder = Path(join(animation_dir, "sprite", "effect"))
    subdirectories = [split(
        sep.join(normpath(x).split(sep)[normpath(x).split(sep).index("animation"):])) for x
        in part_folder.iterdir() if x.is_dir()]
    for folder in subdirectories:
        sub_part_folder = Path(join(animation_dir, "sprite", "effect", folder[-1]))

        file_list = sorted(list(set([item.split("_")[0].split(".")[0] for item in listdir(sub_part_folder)])))
        exist_effect_sprite[folder[-1]] = list(set(file_list))
    return exist_body_sprite, exist_effect_sprite


def load_body_sprite_data(current_data_dir, animation_dir, part_character, part_type, part_name, sprite_pool):
    if part_character not in sprite_pool:
        sprite_pool[part_character] = {}
    if part_type not in sprite_pool[part_character]:
        sprite_pool[part_character][part_type] = {}
    if part_name not in sprite_pool[part_character][part_type]:
        sprite_pool[part_character][part_type][part_name] = load_image(
            current_data_dir, part_name + ".png", (1, 1),
            (animation_dir, "sprite", "character", part_character, part_type))


def load_effect_sprite_data(current_data_dir, part_type, part_name, sprite_pool):
    if part_type not in sprite_pool:
        sprite_pool[part_type] = {}
    if part_name not in sprite_pool[part_type]:
        sprite_pool[part_type][part_name] = {}

        images = {}

        file_list = [item for item in listdir(Path(join(current_data_dir, "animation", "sprite", "effect", part_type)))]

        for file_name in file_list:
            if part_name in file_name:
                images[part_name] = load_image(current_data_dir, file_name, (1, 1),
                                               ("animation", "sprite", "effect", part_type))

        true_name_list = []
        for key, value in images.items():
            if key.split("_")[-1].isdigit():
                true_name = " ".join([string for string in key.split("_")[:-1]]) + "#"
            else:
                true_name = key
            if true_name not in true_name_list:
                true_name_list.append(true_name)

        for true_name in sorted(set(true_name_list)):  # create effect animation list
            final_name = true_name
            if "#" in true_name:  # has animation to play
                final_name = true_name[:-1]
                sprite_animation_list = [value for key, value in images.items() if final_name ==
                                         " ".join([string for string in key.split("_")[:-1]])]
            else:  # single frame animation
                sprite_animation_list = [value for key, value in images.items() if
                                         final_name == key]

            sprite_pool[part_type][part_name] = sprite_animation_list

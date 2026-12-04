import datetime
import os

from PIL import Image
from pygame import Color, Surface, image, SRCALPHA

infinity = float("inf")


def shorten_number(number):
    """Change number more than a thousand to K digit e.g. 1k = 1000"""
    if number >= 1000000:
        return str(round(number / 1000000, 1)) + "m"
    elif number >= 1000:
        return str(round(number / 1000, 1)) + "k"
    return str(number)


def add_comma_number(number):
    return "{:,}".format(number)


def convert_modifier_number_to_percent_text(number):
    return str(int(number * 100))


def add_plus_to_number(number):
    number_text = number
    if type(number_text) is str and "," in number_text:
        number_text = number_text.replace(",", "")
    if float(number_text) >= 0:
        return "+" + str(number)
    return str(number)


def sort_list_dir_with_str(dir_list, str_list):
    sorted_dir = []
    for index in range(len(str_list)):
        for x in dir_list:
            if os.path.normpath(x).split(os.sep)[-1:][0] == str_list[index]:
                sorted_dir.append(x)
    for item in dir_list:  # add item not in already sorted to the end of list
        if item not in sorted_dir:
            sorted_dir.append(item)
    return sorted_dir


def recursive_convert_line_item(result, item, first_run):
    line = result
    if first_run:
        line = []
        result.append(line)
    if type(item) in (tuple, list):
        for index, item2 in enumerate(item):
            if first_run and type(item2) in (tuple, list) and index:
                # new line
                line = []
                result.append(line)
            recursive_convert_line_item(line, item2, False)
    else:
        if type(item) in (Surface, dict):
            line.append(item)
        else:
            line_split = [[item2 for item2 in word.split(" ")] for word in str(item).splitlines()]
            if line_split:
                line += [x for x in line_split[0]]
            else:
                line += [""]


def make_long_text(text, font, indent_pos=(0, 0), color=(30, 30, 30), with_texture=(),
                   specific_width=None, alignment="left"):
    """
    Blit long text into separate row of text by blitting text word by word
    :param text: Text in either list or string format
    :param indent_pos: Starting indent position
    :param font: Pygame Font
    :param color: Text colour
    :param with_texture: List array with value for argument of text_render_with_texture (texture, (gf_colour, o_colour, opx))
    :param specific_width: Specific width size of text
    :param alignment: text alignment "left", "right", "center"
    """
    # TODO Add sizing and colouring for highlight and maybe URL system
    font_render = font.render
    x, y = indent_pos
    hoverable_rect = {}

    max_width = infinity
    if specific_width:
        max_width = specific_width
    space = font.size(" ")[0]  # the width of a space
    line_surfaces = {}
    new_text = []
    recursive_convert_line_item(new_text, text, True)
    for line in new_text:  # create surface for each line
        this_line_word_surface_list = {}
        max_height_this_text_line = []
        max_width_this_text_line = []

        inline_y = 0
        start_line_y = y
        for index, word in enumerate(line):
            key = None
            if type(word) is dict:  # assuming dict is only 1 item
                (key, word), = word.items()
            if type(word) is Surface:  # image, not text
                word_surface = word
                word_width = word_surface.get_width() + space
            else:  # text
                if not with_texture:
                    word_surface = font_render(word, True, color)
                else:  # add texture
                    word_surface = text_render_with_texture(word, font, with_texture[0], with_bg=with_texture[1])
                word_width = word_surface.get_width() + space

            word_height = word_surface.get_height()
            if x + word_width >= max_width:  # this word exceed max_width, start new line
                x = 0  # reset x
                inline_y += word_height
                y += word_height
                max_height_this_text_line.append(word_height)

            if inline_y not in this_line_word_surface_list:
                this_line_word_surface_list[inline_y] = {}
            if not key:
                this_line_word_surface_list[inline_y][x] = word_surface
            else:
                this_line_word_surface_list[inline_y][x] = (key, word_surface)
            x += word_width
            max_width_this_text_line.append(x)
        max_height_this_text_line.append(word_height)

        line_surface = Surface((max(max_width_this_text_line), sum(max_height_this_text_line)), SRCALPHA)
        for w_y, y_list in this_line_word_surface_list.items():
            for w_x, w_surface in y_list.items():
                if type(w_surface) is tuple:  # add hoverable rect
                    hoverable_rect[w_surface[0]] = w_surface[1].get_rect(topleft=(w_x, w_y + start_line_y))
                    w_surface = w_surface[1]
                line_surface.blit(w_surface, (w_x, w_y))

        line_surfaces[start_line_y] = line_surface
        y += sum(max_height_this_text_line)
        x = 0  # reset x
    if specific_width:
        surface_width = specific_width
    else:
        surface_width = max([line_surface.get_width() for line_surface in line_surfaces.values()])

    surface_height = sum([line_surface.get_height() for line_surface in line_surfaces.values()])
    surface = Surface((surface_width, surface_height), SRCALPHA)
    for y, line_surface in line_surfaces.items():
        if alignment == "left":
            surface.blit(line_surface, (indent_pos[0], y))
        elif alignment == "right":
            surface.blit(line_surface, line_surface.get_rect(topright=(surface.get_width() - indent_pos[0], y)))
        else:
            surface.blit(line_surface, line_surface.get_rect(midtop=(surface.get_rect().center[0], y)))
    if hoverable_rect:
        return surface, hoverable_rect
    else:
        return surface


def text_render_with_texture(text, font, texture, with_bg=None):
    """
    Render text with custom texture
    :param text: Text strings
    :param font: Pygame font
    :param texture: Texture for font
    :param with_bg: array value for bg argument (gf_colour, o_colour, opx)
    :return: Text surface
    """
    if not with_bg:
        text_surface = font.render(text, True, (0, 0, 0))
    else:
        text_surface = text_render_with_bg(text, font, gf_colour=with_bg[0], o_colour=with_bg[1], opx=with_bg[2])

    if texture:
        size = text_surface.get_size()
        data = image.tobytes(text_surface, "RGBA")  # convert image to string data for filtering effect
        text_surface = Image.frombytes("RGBA", size, data)  # use PIL to get image data
        surface = Image.new("RGBA", size, (0, 0, 0, 0))
        texture_size = texture.size
        new_texture = texture.crop((texture_size[0] - size[0], texture_size[1] - size[1],
                                    texture_size[0], texture_size[1]))
        surface.paste(new_texture, box=(0, 0), mask=text_surface)
        size = surface.size
        surface = surface.tobytes()
        surface = image.frombytes(surface, size, "RGBA").convert_alpha()  # convert image back to a pygame surface
    else:  # no assigned texture
        surface = text_surface

    return surface


def text_render_with_bg(text, font, gf_colour=(20, 20, 20), o_colour=(230, 230, 230), opx=2):
    """
    Render text with background border
    :param text: Text strings
    :param font: Pygame font
    :param gf_colour: Text colour
    :param o_colour: Background colour
    :param opx: Background colour thickness
    :return: Text surface
    """
    text_surface = font.render(text, True, gf_colour)
    osurf = Surface((text_surface.get_width() + 2 * opx,
                     font.get_height() + 2 * opx), SRCALPHA)
    # osurf.fill((0, 0, 0, 50))

    surface = osurf.copy()

    osurf.blit(font.render(text, True, o_colour), (0, 0))

    for dx, dy in circle_points(opx):
        surface.blit(osurf, (dx + opx, dy + opx))

    surface.blit(text_surface, (opx, opx))

    return surface


def circle_points(r):
    """Calculate text point to add background"""
    r = int(round(r))
    x, y, e = r, 0, 1 - r
    points = []
    while x >= y:
        points.append((x, y))
        y += 1
        if e < 0:
            e += 2 * y - 1
        else:
            x -= 1
            e += 2 * (y - x) - 1
    points += [(y, x) for x, y in points if x > y]
    points += [(-x, y) for x, y in points if x]
    points += [(x, -y) for x, y in points if y]
    points.sort()
    return points


def convert_str_time(event):
    """
    Convert text string of time to datetime
    :param event: Event must be in string format
    """
    for index, item in enumerate(event):
        new_time = datetime.datetime.strptime(item[1], "%H:%M:%S").time()
        new_time = datetime.timedelta(hours=new_time.hour, minutes=new_time.minute, seconds=new_time.second)
        event[index][1] = new_time
        event[index] = tuple(event[index])


def minimise_number_text(text: (str, int)):
    num_text = int(text)
    if num_text >= 1000000000000000:
        return str(round(num_text / 1000000000000000, 1)) + "Q"
    elif num_text >= 1000000000000:
        return str(round(num_text / 1000000000000, 1)) + "T"
    elif num_text >= 1000000000:
        return str(round(num_text / 1000000000, 1)) + "B"
    elif num_text >= 1000000:
        return str(round(num_text / 1000000, 1)) + "M"
    elif num_text >= 1000:
        return str(round(num_text / 1000, 1)) + "K"
    return str(num_text)

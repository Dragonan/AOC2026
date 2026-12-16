from enum import IntEnum

def get_input_filename(day):
    return f'inputs/day_{day}.input'

def get_input(day):
    with open(get_input_filename(day)) as f:
        return f.read()

def get_input_lines(day):
    with open(get_input_filename(day)) as f:
        return [line.rstrip() for line in f]

def dict_get_with_add(dict: dict, key, default):
    if key not in dict.keys():
        dict[key] = default
    return dict[key]
    
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __str__(self):
        return f"{self.x},{self.y}"

    __repr__ = __str__

    def __eq__(self, value):
        return self.x == value.x and self.y == value.y

    def __ne__(self, value):
        return self.x != value.x or self.y != value.y

    def __hash__(self):
        return hash((self.x, self.y))

    def is_opposite(self, value) -> bool:
        return self.x == -value.x and self.y == -value.y

    def in_bounds(self, max) -> bool:
        return 0 <= self.x and self.x <= max and 0 <= self.y and self.y <= max


def move_point(point: Point, offset: Point) -> Point:
    return Point(point.x + offset.x, point.y + offset.y)


def draw(items: list, override = False):
    line_up = "\033[A"

    if override:
        for n in range(len(items)):
            print(line_up, end='')

    if isinstance(items[0], str):
        for line in items:
            print(line)
    else:
        for line in items:
            for c in line:
                print(c, end='')
            print()

class Dir(IntEnum):
    UP = -1
    DOWN = 1
    LEFT = -2
    RIGHT = 2

dir_strs ={Dir.UP: 'U',
           Dir.DOWN: 'D',
           Dir.LEFT: 'L',
           Dir.RIGHT: 'R'}

dir_points = {Dir.DOWN: Point(0,1),
              Dir.RIGHT: Point(1,0),
              Dir.UP: Point(0,-1),
              Dir.LEFT: Point(-1,0)}
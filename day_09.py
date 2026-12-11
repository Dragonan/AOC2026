import sys
from time import time
from enum import Enum

from helpers import get_input_lines, Point


class TileType(Enum):
    OBSTRUCTION = '#'
    DAMAGED = '.'
    LEFT_RIGHT = '-'
    UP_DOWN = '|'
    UP_LEFT = 'J'
    UP_RIGHT = 'L'
    DOWN_LEFT = '7'
    DOWN_RIGHT = 'F'

class Tile:
    def __init__(self, type: TileType):
        self.type = type
        match type:
            case TileType.OBSTRUCTION:
                self.up = self.down = self.left = self.right = False
            case TileType.DAMAGED:
                self.up = self.down = self.left = self.right = True
            case TileType.UP_DOWN:
                self.up = self.down = True
                self.left = self.right = False
            case TileType.LEFT_RIGHT:
                self.up = self.down = False
                self.left = self.right = True
            case TileType.UP_LEFT:
                self.up = self.left = True
                self.down = self.right = False
            case TileType.UP_RIGHT:
                self.up = self.right = True
                self.down = self.left = False
            case TileType.DOWN_LEFT:
                self.down = self.left = True
                self.up = self.right = False
            case TileType.DOWN_RIGHT:
                self.down = self.right = True
                self.up = self.left = False

    def clear(self):
        self.type = TileType.DAMAGED
        self.up = self.down = self.left = self.right = True

    def str_full(self):
        return f"{self.type.value}: up: {self.up}, down: {self.down}, left: {self.left}, right: {self.right}"

    def __str__(self):
        return self.type.value

    __repr__ = __str__
            
costs: dict[TileType, int] = {
    TileType.UP_DOWN: 2,    # |
    TileType.LEFT_RIGHT: 3, # -
    TileType.DOWN_RIGHT: 5, # F
    TileType.DOWN_LEFT: 7,  # 7
    TileType.UP_RIGHT: 11,  # L
    TileType.UP_LEFT: 13}   # J

def get_motherboard() -> list[list[Tile]]:
    input = get_input_lines('09')
    motherboard = []

    for i, line in enumerate(input):
        motherboard.append([])
        for c in line:
            motherboard[i].append(Tile(TileType(c)))

    return motherboard

def fill_obvious_tiles(motherboard: list[list[Tile]]):
    max_x = len(motherboard) - 1
    max_y = len(motherboard[0]) - 1

    updated = True
    while(updated):
        updated = False
        for y, row in enumerate(motherboard):
            for x, tile in enumerate(row):
                if tile.type is not TileType.DAMAGED:
                    continue

                has_up = motherboard[y-1][x].down if y > 0 else False
                has_down = motherboard[y+1][x].up if y < max_y else False
                has_left = motherboard[y][x-1].right if x > 0 else False
                has_right = motherboard[y][x+1].left if x < max_x else False

                up_mandatory = motherboard[y-1][x].type is not TileType.DAMAGED if y > 0 else False
                down_mandatory = motherboard[y+1][x].type is not TileType.DAMAGED if y < max_y else False
                left_mandatory = motherboard[y][x-1].type is not TileType.DAMAGED if x > 0 else False
                right_mandatory = motherboard[y][x+1].type is not TileType.DAMAGED if x < max_x else False

                if has_up and has_down and ((not has_left and not has_right) or (up_mandatory and down_mandatory)):
                    tile.type = TileType.UP_DOWN
                    tile.left = tile.right = False
                elif has_left and has_right and ((not has_up and not has_down) or (left_mandatory and right_mandatory)):
                    tile.type = TileType.LEFT_RIGHT
                    tile.up = tile.down = False
                elif has_up and has_left and ((not has_down and not has_right) or (up_mandatory and left_mandatory)):
                    tile.type = TileType.UP_LEFT
                    tile.down = tile.right = False
                elif has_up and has_right and ((not has_down and not has_left) or (up_mandatory and right_mandatory)):
                    tile.type = TileType.UP_RIGHT
                    tile.down = tile.left = False
                elif has_down and has_left and ((not has_up and not has_right) or (down_mandatory and left_mandatory)):
                    tile.type = TileType.DOWN_LEFT
                    tile.up = tile.right = False
                elif has_down and has_right and ((not has_up and not has_left) or (down_mandatory and right_mandatory)):
                    tile.type = TileType.DOWN_RIGHT
                    tile.up = tile.left = False

                if tile.type is not TileType.DAMAGED:
                    updated = True

def calculate_costs(motherboard: list[list[Tile]]) -> int:
    row_factor = 1
    column_factor = 1000

    sum = 0

    for y, row in enumerate(motherboard):
        for x, tile in enumerate(row):
            if tile.type in costs.keys():
                sum += costs[tile.type] * (1 + y * row_factor + x * column_factor)

    return sum

def solve_part1():
    motherboard = get_motherboard()
    fill_obvious_tiles(motherboard)
    return calculate_costs(motherboard)

class TileChange:
    def __init__(self, coords: Point):
        self.coords = coords
        self.tried: list[TileType] = []

def has_loop(motherboard: list[list[Tile]], start: Point) -> bool:
    test_c = start
    test_t = motherboard[test_c.y][test_c.x]
    first = test_c
    last = first
    while(test_t.type is not TileType.DAMAGED):
        up_c = Point(test_c.x, test_c.y-1)
        down_c = Point(test_c.x, test_c.y+1)
        left_c = Point(test_c.x-1, test_c.y)
        right_c = Point(test_c.x+1, test_c.y)
        current = test_c

        if test_t.up and up_c != first and up_c != last:
            test_c = up_c
        elif test_t.down and down_c != first and down_c != last:
            test_c = down_c
        elif test_t.left and left_c != first and left_c != last:
            test_c = left_c
        elif test_t.right and right_c != first and right_c != last:
            test_c = right_c
        else:
            return True

        last = current
        test_t = motherboard[test_c.y][test_c.x]

    return False

def solve_part2():
    motherboard = get_motherboard()
    fill_obvious_tiles(motherboard)

    damaged_coords = []
    for y, row in enumerate(motherboard):
        for x, tile in enumerate(row):
            if tile.type is not TileType.DAMAGED:
                continue

            damaged_coords.append(Point(x,y))

    max_x = len(motherboard) - 1
    max_y = len(motherboard[0]) - 1

    changes: list[TileChange] = []

    i = 0
    total = len(damaged_coords)
    while i < total:
        if len(changes) == i:
            changes.append(TileChange(damaged_coords[i]))

        change_info = changes[-1]

        c = damaged_coords[i]
        tile = motherboard[c.y][c.x]
        tile.clear()

        if len(change_info.tried) == 6:
            changes.pop()
            i -= 1
            continue

        has_up = motherboard[c.y-1][c.x].down if c.y > 0 else False
        has_down = motherboard[c.y+1][c.x].up if c.y < max_y else False
        has_left = motherboard[c.y][c.x-1].right if c.x > 0 else False
        has_right = motherboard[c.y][c.x+1].left if c.x < max_x else False

        up_mandatory = motherboard[c.y-1][c.x].type is not TileType.DAMAGED and has_up if c.y > 0 else False
        down_mandatory = motherboard[c.y+1][c.x].type is not TileType.DAMAGED and has_down if c.y < max_y else False
        left_mandatory = motherboard[c.y][c.x-1].type is not TileType.DAMAGED and has_left if c.x > 0 else False
        right_mandatory = motherboard[c.y][c.x+1].type is not TileType.DAMAGED and has_right if c.x < max_x else False

        has_count = len(list(filter(None, [has_up, has_down, has_left, has_right])))
        mandatory_count = len(list(filter(None, [up_mandatory, down_mandatory, left_mandatory, right_mandatory])))

        if has_count < 2 or mandatory_count > 2:
            changes.pop()
            i -= 1
            continue


        if TileType.UP_DOWN not in change_info.tried and has_up and has_down and not left_mandatory and not right_mandatory:
            tile.type = TileType.UP_DOWN
            tile.left = tile.right = False
        elif TileType.LEFT_RIGHT not in change_info.tried and has_left and has_right and not up_mandatory and not down_mandatory:
            tile.type = TileType.LEFT_RIGHT
            tile.up = tile.down = False
        elif TileType.UP_LEFT not in change_info.tried and has_up and has_left and not down_mandatory and not right_mandatory:
            tile.type = TileType.UP_LEFT
            tile.down = tile.right = False
        elif TileType.UP_RIGHT not in change_info.tried and has_up and has_right and not down_mandatory and not left_mandatory:
            tile.type = TileType.UP_RIGHT
            tile.down = tile.left = False
        elif TileType.DOWN_LEFT not in change_info.tried and has_down and has_left and not up_mandatory and not right_mandatory:
            tile.type = TileType.DOWN_LEFT
            tile.up = tile.right = False
        elif TileType.DOWN_RIGHT not in change_info.tried and has_down and has_right and not up_mandatory and not left_mandatory:
            tile.type = TileType.DOWN_RIGHT
            tile.up = tile.left = False
        else:
            changes.pop()
            i -= 1
            continue

        change_info.tried.append(tile.type)

        if c != damaged_coords[-1]:
            if has_loop(motherboard, c):
                continue

        i += 1

    return calculate_costs(motherboard)


part = sys.argv[1] if len(sys.argv) > 1 else '1'
start_time = time()
if part == '1':
    print(solve_part1())
else:
    print(solve_part2())
print(f"Execution time: {(time() - start_time):.8f} seconds")
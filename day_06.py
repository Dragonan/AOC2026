import sys
from time import time

from helpers import get_input_lines, Point

class Light:
    def __init__(self, n: int):
        self.n = n
        self.connections: set[Light] = set()
        self.mapped = False

    def __str__(self):
        return f"{self.n}"

    __repr__ = __str__

    def __eq__(self, value):
        return self.n == value.n

    def __ne__(self, value):
        return self.n != value.n

    def __hash__(self):
        return hash(self.n)

def get_lights_from_input() -> list[Light]:
    lines = get_input_lines('06')
    lights: list[Light]  = []
    for line in lines:
        new_n, new_c = line.split('-')
        new_n = int(new_n)
        new_c = [int(x) for x in new_c.split(',')]
        
        light = next((l for l in lights if l.n == new_n), None)
        if (light is None):
            light = Light(new_n)
            lights.append(light)

        lights_to_link = [l for l in lights if l.n in new_c]
        light_to_link_n = [l.n for l in lights_to_link]
        lights_to_add = [c_n for c_n in new_c if c_n not in light_to_link_n]
        for l_to_add in lights_to_add:
            new_l = Light(l_to_add)
            lights.append(new_l)
            lights_to_link.append(new_l)

        for l_to_link in lights_to_link:
            light.connections.add(l_to_link)
            l_to_link.connections.add(light)

    return lights

def solve_part1():
    lights = get_lights_from_input()
    border_lights = [l for l in lights if len(l.connections) == 3]
    lights = [l for l in lights if len(l.connections) > 3]
    while (len(lights) > 1):
        new_border_lights = [l for l in lights if l.connections.intersection(border_lights)]
        lights = [l for l in lights if l not in new_border_lights]
        if (len(new_border_lights) == 0):
            print("error")
            break

        border_lights = new_border_lights
    return lights[0].n

def map_node(grid: list[list], important_nodes: dict, node: Light, x, y):
    grid[x][y] = node
    node.mapped = True
    if node.n in important_nodes.keys():
        important_nodes[node.n].x = x
        important_nodes[node.n].y = y

def rotate_node(point: Point, width: int):
    new_x1 = width - 1 - point.y
    point.y = point.x
    point.x = new_x1

def flip_node(point: Point, width: int):
    point.x = width - 1 - point.x


def solve_part2():
    reference_coords = dict([
        (1, Point(47,30)),
        (2, Point(29,59)),
        (3, Point(56,35))])
    
    important_nodes = dict([
        (1, Point(0,0)),
        (2, Point(0,0)),
        (3, Point(0,0)),
        (2026, Point(0,0))])
    
    lights = get_lights_from_input()
    corners = [l for l in lights if len(l.connections) == 2]
    border = [l for l in lights if len(l.connections) == 3]
    width = len(border) // 4 + 2

    
    grid = [[]] * width
    grid[0] = [None] * width
    map_node(grid, important_nodes, corners[0], 0, 0)
    map_node(grid, important_nodes, next(iter(corners[0].connections)), 0, 1)

    for i in range(2, width-1):
        for neighbour in grid[0][i-1].connections:
            if (len(neighbour.connections) == 3 and not neighbour.mapped):
                map_node(grid, important_nodes, neighbour, 0, i)
                break
    
    for neighbour in grid[0][width-2].connections:
        if len(neighbour.connections) == 2:
            map_node(grid, important_nodes, neighbour, 0, width-1)
            break

    for x in range(1, width):
        grid[x] = [None] * width
        for y in range(width):
            for neighbour in grid[x-1][y].connections:
                if not neighbour.mapped:
                    map_node(grid, important_nodes, neighbour, x, y)
                    break

    ref_distance_x = reference_coords[1].x - reference_coords[2].x
    ref_distance_y = reference_coords[1].y - reference_coords[2].y
    node1 = important_nodes[1]
    node2 = important_nodes[2]
    final_node = important_nodes[2026]
    distance_x = node1.x - node2.x
    distance_y = node1.y - node2.y
    rotations = 0
    while (ref_distance_x != distance_x or ref_distance_y != distance_y):
        if rotations == 3:
            flip_node(node1, width)
            flip_node(node2, width)
            flip_node(final_node, width)
            rotations = 0
        else:
            rotate_node(node1, width)
            rotate_node(node2, width)
            rotate_node(final_node, width)
            rotations += 1

        distance_x = node1.x - node2.x
        distance_y = node1.y - node2.y

    offset_x = reference_coords[1].x - node1.x
    offset_y = reference_coords[1].y - node1.y

    return f"{final_node.x + offset_x},{final_node.y + offset_y}"


part = sys.argv[1] if len(sys.argv) > 1 else '1'
start_time = time()
if part == '1':
    print(solve_part1())
else:
    print(solve_part2())
print(f"Execution time: {(time() - start_time):.8f} seconds")
import enum
import sys
from time import time
from operator import indexOf
from enum import IntEnum

from helpers import get_input_lines, move_point, Point

START = '@'
END = 'S'
PATH = '.'
WALL = '#'

class Dir(IntEnum):
    UP = -1
    DOWN = 1
    LEFT = -2
    RIGHT = 2

class Node:
    def __init__(self, coords: Point):
        self.coords = coords
        self.connections: dict[Point, NodeConnection] = dict()
        self.shortest_distance = None

    def __eq__(self, value):
        return self.coords == value.coords

    def __ne__(self, value):
        return self.coords != value.coords

    def __str__(self):
        return f"({self.coords})"

    __repr__ = __str__


class NodeConnection:
    def __init__(self, a: Node, b: Node, l: int):
        self.a = a
        self.b = b
        self.length = l

    def update_length(self, new_length: int):
        self.length = min(self.length, new_length)

    def __str__(self):
        return f"({self.a}-{self.length}-({self.b}))"

    __repr__ = __str__

def connect_nodes(a: Node, b: Node, l: int):
    conn = NodeConnection(a, b, l)
    a.connections[b.coords] = conn
    b.connections[a.coords] = conn


class Path:
    def __init__(self, start: Node, step: Point, last = Point(-1,-1), d = 0):
        self.start = start
        self.step = step
        self.last = last
        self.distance = d


def get_regions() -> list[list[list[str]]]:
    raw_mazes = get_input_lines('10')
    maze_sets = [[]]
    i = 0
    for line in raw_mazes:
        if line == '':
            maze_sets.append([])
            i+=1
        else:
            maze_sets[i].append((line))

    regions: list[list[list[str]]] = []
    for maze_set in maze_sets:
        maze_width = indexOf(maze_set[1][2:], START) + 1
        maze_count = (len(maze_set[0])-1) // maze_width

        mazes: list[list[str]] = []
        for i in range(maze_count):
            mazes.append([])
            for row in maze_set:
                mazes[i].append(row[i*maze_width:(i+1)*maze_width+1])

        regions.append(mazes)

    return regions


def map_maze(maze: list[str]) -> tuple[Node, Node]:
    start_node = Node(Point(1, 1))
    end_node = Node(Point(len(maze[0])-2, len(maze)-2))
    nodes = { start_node.coords: start_node, end_node.coords: end_node }

    paths = [Path(start_node, start_node.coords)]
    while any(paths):
        to_continue = []
        for path in paths:

            # end found, log distance and discontinue path
            if path.step == end_node.coords:
                if path.step in path.start.connections: path.start.connections[path.step].update_length(path.distance)
                else: connect_nodes(path.start, end_node, path.distance)
                continue

            neighbours = [Point(path.step.x, path.step.y-1),
                            Point(path.step.x, path.step.y+1),
                            Point(path.step.x-1, path.step.y),
                            Point(path.step.x+1, path.step.y)]
            neighbours = [n for n in neighbours if n != path.last and maze[n.y][n.x] != WALL]
            n_count = len(neighbours)

            # dead end, do not continue path
            if n_count == 0: continue

            # path continues
            elif n_count == 1:
                path.last = path.step
                path.step = neighbours[0]
                path.distance += 1
                to_continue.append(path)

            # path has reached a new node
            elif path.step not in nodes.keys():
                new_node = Node(path.step)
                connect_nodes(path.start, new_node, path.distance)
                nodes[path.step] = new_node
                to_continue.append(Path(new_node, path.step, path.last))

            # initial split at starting node
            elif path.distance == 0: to_continue += [Path(path.start, n, path.step, 1) for n in neighbours]

            # looped back to the start of the path, treat it as a dead end
            elif path.step == path.start.coords: continue

            # path is an alternative route to an already connected node, update length if shorter
            elif path.step in path.start.connections.keys(): path.start.connections[path.step].update_length(path.distance)

            # path leads to an existing unconnected node, add connection
            else: connect_nodes(path.start, nodes[path.step], path.distance)
        
        paths = to_continue

    return (start_node, end_node)


def calculate_shortest_distance(start: Node, end: Node) -> int:
    start.shortest_distance = 0
    checked: list[Point] = []
    to_check = [start]
    while any(to_check):
        next_to_check: list[Node] = []
        for node in to_check:
            conns = [node.connections[c] for c in node.connections if c not in checked]
            for conn in conns:
                neighbour = conn.a if conn.a is not node else conn.b
                new_distance = node.shortest_distance + conn.length
                neighbour.shortest_distance = new_distance if neighbour.shortest_distance == None else min(neighbour.shortest_distance, new_distance)
                if neighbour not in next_to_check and neighbour is not end:
                    next_to_check.append(neighbour)

            checked.append(node.coords)

        to_check = sorted(next_to_check, key=lambda n: n.shortest_distance)

    return end.shortest_distance


def solve_maze(maze: list[str]) -> int:
    start, end = map_maze(maze)
    return calculate_shortest_distance(start, end)


def solve_part1():
    regions = get_regions()

    product = 1

    for region in regions:
        sum = 0
        for maze in region:
            sum += solve_maze(maze)
        product *= sum

    return product

dir_str ={Dir.UP: 'U',
        Dir.DOWN: 'D',
        Dir.LEFT: 'L',
        Dir.RIGHT: 'R'}


dirs = {Dir.DOWN: Point(0,1),
    Dir.RIGHT: Point(1,0),
    Dir.UP: Point(0,-1),
    Dir.LEFT: Point(-1,0)}

class WeightedNode:
    def __init__(self, coords: Point, weight: int):
        self.coords = coords
        self.weight = weight
        self.neighbours: dict[Dir, WeightedNode] = dict()

    def __eq__(self, value):
        return self.coords == value.coords

    def __ne__(self, value):
        return self.coords != value.coords

class RobotState:
    def __init__(self, robots: list[WeightedNode], steps: int = 0):
        self.robots = robots
        self.coords = [r.coords for r in robots]
        self.steps = steps
        self.weight = max([r.weight for r in robots]) + steps

def get_maze_weights(maze: list[str]) -> WeightedNode:
    start_node = WeightedNode(Point(len(maze[0])-2, len(maze)-2), 0)
    nodes = { start_node.coords: start_node }
    to_check = [start_node]
    checked = []
    
    while any(to_check):
        next_to_check = []
        for node in to_check:
            for dir in dirs:
                coords = move_point(node.coords, dirs[dir])

                if (dir in node.neighbours or
                    maze[coords.y][coords.x] == WALL):
                    continue

                if coords not in nodes:
                    n_node = WeightedNode(coords, node.weight+1)
                    nodes[coords] = n_node
                    next_to_check.append(n_node)
                else:
                    n_node = nodes[coords]
                    n_node.weight = min(n_node.weight, node.weight+1)

                node.neighbours[dir] = n_node
                n_node.neighbours[-dir] = node

            checked.append(node)

        to_check = sorted(next_to_check, key=lambda n: n.weight)

    return nodes[Point(1,1)]

def solve_region(start_nodes: list[WeightedNode], maze_width: int) -> int:
    end_coords = Point(maze_width-2,maze_width-2)
    to_check = [RobotState(start_nodes)]
    history = {tuple(to_check[0].coords): 0}
    while any(to_check):
        state = to_check.pop(0)
        for dir in dirs:
            new_robots = [r.neighbours.get(dir, r) for r in state.robots]
            new_state = RobotState(new_robots, state.steps+1)

            if all(c == end_coords for c in new_state.coords):
                return new_state.steps


            prev_key = tuple(state.coords)
            history_key = tuple(new_state.coords)

            if state.coords == new_state.coords:
                continue

            historic_steps = history.get(history_key, 1e9)
            if history[prev_key] + 1 >= historic_steps:
                continue

            if historic_steps < new_state.steps:
                continue

            history[history_key] = new_state.steps

            to_check.append(new_state)
            to_check.sort(key=lambda s: s.weight)
    
                
def solve_part2():
    regions = get_regions()

    product = 1

    for region in regions:
        mazes = [get_maze_weights(maze) for maze in region]
        steps = solve_region(mazes, len(region[0]))
        product *= steps

    return product


part = sys.argv[1] if len(sys.argv) > 1 else '1'
start_time = time()
if part == '1':
    print(solve_part1())
else:
    print(solve_part2())
print(f"Execution time: {(time() - start_time):.8f} seconds")
import sys
from time import time

from helpers import get_input, move_point, Point, Dir, dir_points


WALL = '#'
PATH = '.'

class Room:
    def __init__(self):
        self.steps: list[dict[str, int]] = [dict()]
        self.recursive_paths: dict[str, list[tuple[str, str]]] = dict()
        self.mundane_exits: set[Dir] = set()
        self.recursive_exits: set[Dir] = set()

    def add_steps(self, r: int, a: Dir, b: Dir, l: int):
        if r == 0:
            self.mundane_exits.add(a)
            self.mundane_exits.add(b)
        self.add_steps_with_key(r, self.__get_key(a, b), l)

    def add_steps_with_key(self, r: int, k: str, l: int):
        if len(self.steps) == r:
            self.steps.append(dict())
        self.steps[r][k] = l

    def add_recursive(self, a: Dir, b: Dir, path: list[tuple[str, Dir, Dir]]):
            correct_path = [(p[0], self.__get_key(p[1], p[2])) for p in path]
            self.recursive_paths[self.__get_key(a,b)] = correct_path
            self.recursive_exits.add(a)
            self.recursive_exits.add(b)

    def is_move_possible(self, a: Dir, b: Dir) -> bool:
        return self.__get_key(a,b) in self.steps[0]

    def can_enter(self, a: Dir):
        return a in self.mundane_exits

    def __get_key(self, a: Dir, b: Dir) -> str:
        match (a, b):
            case (Dir.UP, Dir.DOWN) | (Dir.DOWN, Dir.UP):
                return 'UD'
            case (Dir.LEFT, Dir.RIGHT) | (Dir.RIGHT, Dir.LEFT):
                return 'LR'
            case (Dir.LEFT, Dir.UP) | (Dir.UP, Dir.LEFT):
                return 'LU'
            case (Dir.LEFT, Dir.DOWN) | (Dir.DOWN, Dir.LEFT):
                return 'LD'
            case (Dir.UP, Dir.RIGHT) | (Dir.RIGHT, Dir.UP):
                return 'UR'
            case (Dir.DOWN, Dir.RIGHT) | (Dir.RIGHT, Dir.DOWN):
                return 'DR'

def solve_mundane_maze(maze) -> Room:
    max = len(maze) - 1
    middle = max // 2
    exits = {Dir.UP: Point(middle, 0),
             Dir.DOWN: Point(middle, max),
             Dir.LEFT: Point(0, middle),
             Dir.RIGHT: Point(max, middle)}
    exits_by_step: dict[Point, Dir] = dict()
    pathfinders: dict[Dir, list[Point]] = dict()
    steps: dict[Point, dict[Dir, int]] = dict()
    for y, row in enumerate(maze):
        for x, c in enumerate(row):
            if c == PATH:
                steps[Point(x,y)] = dict()
    for exit in exits:
        pathfinders[exit] = [exits[exit]]
        steps[exits[exit]][exit] = 1
        exits_by_step[exits[exit]] = exit

    while any(pathfinders):
        new_pathfinders: dict[Dir, list[Point]] = dict()
        for entry in pathfinders:
            new_paths: list[Point] = []
            for current in pathfinders[entry]:
                    for dir in dir_points:
                        next = move_point(current, dir_points[dir])
                        if next in steps:
                            if entry not in steps[next]:
                                steps[next][entry] = steps[current][entry] + 1
                                new_paths.append(next)
            if any(new_paths):
                new_pathfinders[entry] = new_paths
        pathfinders = new_pathfinders

    room = Room()
    to_skip: list[tuple[Dir, Dir]] = []
    for entry in exits:
        distances = steps[exits[entry]]
        for dest in distances:
            if dest == entry or (dest, entry) in to_skip:
                continue
            room.add_steps(0, entry, dest, distances[dest])
            to_skip.append((entry, dest))

    return room

def solve_recursive_mazes(mazes: dict[str, list[str]], rooms: dict[str, Room]):
    max = len(list(mazes.values())[0]) - 1
    middle = max // 2
    exits = {Dir.UP: Point(middle, 0),
                Dir.DOWN: Point(middle, max),
                Dir.LEFT: Point(0, middle),
                Dir.RIGHT: Point(max, middle)}
    exits_by_step: dict[Point, Dir] = dict()
    for exit in exits:
        exits_by_step[exits[exit]] = exit
    
    for name in mazes:
        maze = mazes[name]
        pathfinders: dict[Dir, list[tuple[Point, Dir]]] = dict()
        steps: dict[Point, tuple[str, dict[Dir, list[tuple[Dir, Dir]]]]] = dict()
        for y, row in enumerate(maze):
            for x, c in enumerate(row):
                steps[Point(x,y)] = (c, dict())
        for exit in exits:
            exit_point = exits[exit]
            pathfinders[exit] = [(exit_point,exit)]
            steps[exit_point][1][exit] = []
            exits_by_step[exit_point] = exit

        while any(pathfinders):
            new_pathfinders: dict[Dir, list[tuple[Point, Dir]]] = dict()
            for entry in pathfinders:
                new_paths: list[tuple[Point, Dir]] = []
                for (current, coming) in pathfinders[entry]:
                        (current_name, current_ways) = steps[current]
                        for going in Dir:
                            if going == coming:
                                continue
                            next_point = move_point(current, dir_points[going])
                            if next_point.in_bounds(max) and rooms[current_name].is_move_possible(coming, going):
                                next_name, next_ways = steps[next_point]
                                if entry in next_ways:
                                    if any(w[0] == -going for w in next_ways[entry]):
                                        continue
                                if rooms[next_name].can_enter(-going):
                                    if entry not in current_ways:
                                        current_ways[entry] = []    
                                    current_ways[entry].append((coming, going))
                                    if next_point in exits_by_step:
                                        if rooms[next_name].is_move_possible(-going, exits_by_step[next_point]):
                                            next_ways[entry] = [(-going, exits_by_step[next_point])]
                                        continue
                                    new_paths.append((next_point, -going))
                if any(new_paths):
                    new_pathfinders[entry] = new_paths
            pathfinders = new_pathfinders

        room = rooms[name]
        to_skip: list[tuple[Dir, Dir]] = []
        for exit in exits:
            (_, exit_ways) = steps[exits[exit]]
            for entry in exit_ways:
                if entry == exit or (exit, entry) in to_skip:
                    continue

                prev = exits[exit]
                going = exit
                path: list[tuple[str, Dir, Dir]] = []
                while prev.in_bounds(max):
                    (prev_name, prev_ways) = steps[prev]
                    coming = next((w[0] for w in prev_ways[entry] if w[1] == going), None)
                    path.append((prev_name, coming, going))
                    prev = move_point(prev, dir_points[coming])
                    going = -coming

                path.reverse()


                room.add_recursive(entry, exit, path)
                to_skip.append((entry, exit))


def get_rooms() -> dict[str, Room]:
    input_rooms = get_input('12').split('\n\n\n')
    r_mazes: dict[str, list[str]] = dict()
    rooms: dict[str, Room] = dict()
    for i_room in input_rooms:
        i_room = i_room.split('\n\n')
        name = i_room[0][6]
        r_mazes[name] = i_room[1].split('\n')
        m_maze = i_room[2].split('\n')
        rooms[name] = solve_mundane_maze(m_maze)
    
    solve_recursive_mazes(r_mazes, rooms)
    return rooms


def solve_part1():
    rooms = get_rooms()
    main = 'T'
    recursions = 8
    for r in range(recursions+1):
        for big in rooms:
            for path in rooms[big].recursive_paths:
                sum = 0
                for small, way in rooms[big].recursive_paths[path]:
                    sum += rooms[small].steps[r][way]
                rooms[big].add_steps_with_key(r+1, path, sum)

    return rooms[main].steps[-1]['LR'] - 1
            


             




def solve_part2():
    return ''


part = sys.argv[1] if len(sys.argv) > 1 else '1'
start_time = time()
if part == '1':
    print(solve_part1())
else:
    print(solve_part2())
print(f"Execution time: {(time() - start_time):.8f} seconds")
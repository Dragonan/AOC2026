import sys
from time import time

from helpers import get_input_lines

class Light:
    def __init__(self, n: int, connections: set[int]):
        self.n = n
        self.connections = connections

    def __str__(self):
        return f"Light({self.n}, {self.connections})"

    __repr__ = __str__


def solve_part1():
    lines = get_input_lines('06')
    lights: list[Light]  = []
    for line in lines:
        new_n, new_c = line.split('-')
        new_n = int(new_n)
        new_c = [int(x) for x in new_c.split(',')]
        
        # add light if not in list
        light = next((l for l in lights if l.n == new_n), None)
        if (light is None):
            light = Light(new_n, set(new_c))
            lights.append(light)
        # merge connections
        else:
            light.connections = set(list(light.connections) + new_c)

        # get lights to connect back to this one
        c_to_add = [l.n for l in lights if new_n in l.connections and l.n not in new_c]
        
        # add connected lights if they don't exist
        for c_n in new_c:
            if next((l for l in lights if l.n == c_n), None) is None:
                lights.append(Light(c_n, set([new_n])))

        # add this light as a connection to connected lights
        for l in lights:
            if (l.n in new_c and new_n not in l.connections):
                l.connections.add(new_n)

        # add back-connections to this light
        for c in c_to_add:
            light.connections.add(c)


        
    lights = sorted(lights, key = lambda x: len(x.connections))
    border_lights = [l.n for l in lights if len(l.connections) == 3]
    lights = [l for l in lights if len(l.connections) > 3]
    while (len(lights) > 1):
        new_border_lights = [l.n for l in lights if l.connections.intersection(border_lights)]
        lights = [l for l in lights if l.n not in new_border_lights]
        if (len(new_border_lights) == 0):
            print("error")
            break

        border_lights = new_border_lights
    return lights[0].n


def solve_part2():
    return ''


part = sys.argv[1] if len(sys.argv) > 1 else '1'
start_time = time()
if part == '1':
    print(solve_part1())
else:
    print(solve_part2())
print(f"Execution time: {(time() - start_time):.8f} seconds")
import sys
from time import time
from helpers import get_input

step_order = "roygbv"

def solve_part1():
    steps = dict()
    for a in step_order:
        for b in step_order:
            if a == b:
                steps[a+b] = len(step_order)
            else:
                posA = step_order.index(a)
                posB = step_order.index(b)
                steps[a+b] = posB - posA if posA < posB else len(step_order) - (posA - posB)

    robot_program = 'r' + get_input('02').rstrip()
    last_step = len(robot_program) - 2
    distance = 0
    for i, a in enumerate(robot_program):
        distance += steps[a+robot_program[i+1]]
        if (i == last_step):
            return distance


def solve_part2():
    robot_program = 'r' + get_input('02').rstrip()
    pattern_len = len(step_order)
    letter_count = [robot_program.count(l) - 1 for l in step_order]
    distance = letter_count[0] * pattern_len
    distance += sum([5 + lc * pattern_len if lc >= 0 else 0 for lc in letter_count[:0:-1]])
    distance -= letter_count[:1:-1][:-1].count(-1)
    return distance

part = sys.argv[1] if len(sys.argv) > 1 else '1'
start_time = time()
if part == '1':
    print(solve_part1())
else:
    print(solve_part2())
print(f"Execution time: {(time() - start_time):.8f} seconds")
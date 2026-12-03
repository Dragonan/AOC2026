import sys
from time import time
from helpers import get_input_lines

forest = get_input_lines('03')
maxX = len(forest[0]) - 1
maxY = len(forest) - 1

def solve_part1():
    squares = 0;
    for y1, top in enumerate(forest[:-1]):
        for x1, a in enumerate(top[:-1]):
            if a != '#':
                continue
            for right, b in enumerate(top[x1+1:]):
                x2 = right + x1 + 1
                y2 = y1 + (x2 - x1)
                if b != '#' or y2 > maxY:
                    continue
                
                c = forest[y2][x1]
                d = forest[y2][x2]
                if (c == '#' and d == '#'):
                    squares += 1

    return squares


def solve_part2():
    squares = solve_part1();
    for y1, top in enumerate(forest[:-2]):
            for xTop, a in enumerate(top[1:-1]):
                if a != '#':
                    continue
                x1 = xTop + 1
                for yLeft, left in enumerate(forest[y1+1:]):
                    for x2, b in enumerate(left[:x1]):
                        if (b) != '#':
                            continue
                        y2 = yLeft + y1 + 1
                        x3 = x1 + (y2 - y1)
                        y3 = y1 + (x1 - x2)
                        x4 = x2 + (y2 - y1)
                        y4 = y2 + (x1 - x2)
                        if (x3 > maxX or y3 > maxY or x4 < 0 or x4 > maxX or y4 > maxY):
                            continue 
                        c = forest[y3][x3]
                        d = forest[y4][x4]
                        if (c == '#' and d == '#'):
                            squares += 1

    return squares


part = sys.argv[1] if len(sys.argv) > 1 else '1'
start_time = time()
if part == '1':
    print(solve_part1())
else:
    print(solve_part2())
print(f"Execution time: {(time() - start_time):.8f} seconds")
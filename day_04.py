import sys
from time import time
from helpers import get_input, get_input_lines

bonus = '?'

def find_shortest_pattern(barcode):
    for length in range(1, len(barcode) + 1):
        pattern = barcode[:length]
        pattern_works = True
        for step in range(length, len(barcode), length):
            if not pattern_works:
                break
            barcode_segment = barcode[step:][:length]
            for i in range(len(barcode_segment)):
                if (barcode_segment[i] != pattern[i] and
                    barcode_segment[i] != bonus and
                    pattern[i] != bonus):
                    pattern_works = False
                    break

                if (pattern[i] == bonus and barcode_segment[i] != bonus):
                    pattern = pattern[:i] + barcode_segment[i] + pattern[i+1:]
                
        if pattern_works:
            return length

    return len(barcode)

def solve_part1():
    barcodes = get_input_lines('04')
    instructions = 0
    for barcode in barcodes:
        instructions += find_shortest_pattern(barcode)
    return instructions


def solve_part2():
    barcode = get_input('04').replace('\n', '').replace('\r', '')
    return find_shortest_pattern(barcode)


part = sys.argv[1] if len(sys.argv) > 1 else '1'
start_time = time()
if part == '1':
    print(solve_part1())
else:
    print(solve_part2())
print(f"Execution time: {(time() - start_time):.8f} seconds")
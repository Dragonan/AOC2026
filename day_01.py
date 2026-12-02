import sys
from time import time
from helpers import get_input_lines


def solve(most):
    numbers = get_input_lines('01')
    number_count = dict()
    for n in numbers:
        if n in number_count:
            number_count[n] += 1
        else:
            number_count[n] = 1
    sorted_numbers = dict(sorted(number_count.items(), key=lambda item: item[1], reverse=most))
    sorted_numbers = [int(n) for n in sorted_numbers]
    return sorted_numbers[0] * sorted_numbers[1] * sorted_numbers[2]


part = sys.argv[1] if len(sys.argv) > 1 else '1'
start_time = time()
print(solve(part == '1'))
print(f"Execution time: {(time() - start_time):.8f} seconds")
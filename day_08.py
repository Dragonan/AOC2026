import sys
from time import time

from helpers import get_input_lines


def solve_part1():
    input = get_input_lines('08')
    password = input[0].split(':')[1][1:]
    start = int(input[1].split(':')[1][1:])
    length = int(input[2].split(':')[1][1:])

    i = 1
    while (len(password) < start+length):
        segment = password[:i]
        password = password[1:] + segment[::-1]
        start -= 1
        i+=1

    real_password = password[start-1:start-1+length]
    return real_password

def solve_part2():
    input = get_input_lines('08')
    password = input[0].split(':')[1][1:]
    start = 100000000000000 + int(input[1].split(':')[1][1:])
    length = int(input[2].split(':')[1][1:])

    last_index = start + length - len(password) - 1
    max_i = start
    n = 1
    while (n * (n+1) // 2) < last_index:
        n+=1
        max_i = n

    i = 1
    while (len(password) < max_i * 2):
        segment = password[i-1:i-1+i]
        password += segment[::-1]
        i+=1

    segment1 = password[max_i-2:max_i-3+max_i]
    segment2 = password[max_i-1:max_i-1+max_i]
    end_password = segment1[::-1] + segment2[::-1]

    to_trim = (max_i * (max_i+1) // 2) - last_index
    real_password = end_password[-length-to_trim:-to_trim]
    return real_password


part = sys.argv[1] if len(sys.argv) > 1 else '1'
start_time = time()
if part == '1':
    print(solve_part1())
else:
    print(solve_part2())
print(f"Execution time: {(time() - start_time):.8f} seconds")
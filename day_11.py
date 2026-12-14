import sys
from time import time
from enum import Enum
from typing import Callable

from colorama import init

from helpers import get_input_lines



def acc_add(acc: int, v: int, reverse: bool = False) -> int:
    return acc + v if not reverse else acc - v

def acc_sub(acc: int, v: int, reverse: bool = False) -> int:
    return v - acc

def acc_lt(acc: int, c: int) -> bool:
    return acc < c

def acc_gt(acc: int, c: int) -> bool:
    return acc > c

class Range:
    def __init__(self, a: int, b: int):
        if a < b:
            self.min, self.max = a, b
        else:
            self.min, self.max = b, a

    def __str__(self):
        return f"{self.min}-{self.max}"

    __repr__ = __str__


class Instruction:
    def __init__(self, f: Callable[[int, int, bool], int], v: int, c: Callable[[int, int], bool] = None, cv: int = None):
        self.operation = f
        self.value = v
        self.condition = c
        self.c_value = cv

    def execute(self, acc: int) -> int:
        if self.condition:
            if not self.condition(acc, self.c_value):
                return acc
        return self.operation(acc, self.value)

    def reverse(self, result: Range) -> list[Range]:
        is_single = result.min == result.max
        min_acc = self.operation(result.min, self.value, True)
        max_acc = min_acc if is_single else self.operation(result.max, self.value, True)
        acc = Range(min_acc, max_acc)
        if self.condition is None:
            return [acc]

        valid = []
        r_min_meets = self.condition(result.min, self.c_value)
        r_max_meets = r_min_meets if is_single else self.condition(result.max, self.c_value)
        acc_min_meets = self.condition(acc.min, self.c_value)
        acc_max_meets = acc_min_meets if is_single else self.condition(acc.max, self.c_value)
        if not r_min_meets and not r_max_meets:
            valid.append(result)
        if acc_min_meets and acc_max_meets:
            valid.append(acc)
        if not is_single:
            if acc_min_meets and not acc_max_meets:
                valid.append(Range(acc.min, self.c_value - 1))
            elif not acc_min_meets and acc_max_meets:
                valid.append(Range(self.c_value + 1, acc.max))

            lower_half_meets = r_min_meets and not r_max_meets
            upper_half_meets = not r_min_meets and r_max_meets
            if lower_half_meets or upper_half_meets:
                r1 = Range(result.min, self.c_value)
                r2 = Range(self.c_value, result.max)
                if lower_half_meets:
                    r1.max -= 1
                    valid.append(r2)
                else:
                    r2.min += 1
                    valid.append(r1)
            
                a1 = Range(self.operation(r1.min, self.value, True),
                           self.operation(r1.max, self.value, True))
                a1_min_meets = self.condition(a1.min, self.c_value)
                a1_max_meets = self.condition(a1.max, self.c_value)

                a2 = Range(self.operation(r2.min, self.value, True),
                           self.operation(r2.max, self.value, True))
                a2_min_meets = self.condition(a2.min, self.c_value)
                a2_max_meets = self.condition(a2.max, self.c_value)

                if a1_min_meets and a1_max_meets:
                    valid.append(a1)
                elif a1_min_meets:
                    a1.max = self.c_value - 1
                    valid.append(a1)
                elif a1_max_meets:
                    a1.min = self.c_value + 1
                    valid.append(a1)

                if a2_min_meets and a2_max_meets:
                    valid.append(a2)
                elif a2_min_meets:
                    a2.max = self.c_value - 1
                    valid.append(a2)
                elif a2_max_meets:
                    a2.min = self.c_value + 1
                    valid.append(a2)

        return valid

    def __str__(self):
        return f"{self.operation}, {self.value}{', IF ' + self.c_value if self.condition else ''}"

    __repr__ = __str__


def parse_instruction(line: str) -> Instruction:
    parts = line.split(' ')
    a = parts[2]
    is_add = parts[3] == '+'
    b = parts[4]
    f = acc_add if is_add else acc_sub
    v = int(b if is_add else a)
    c, cv = None, None
    
    if len(parts) > 5:
        c = acc_lt if parts[7] == '<' else acc_gt
        cv = int(parts[8])

    return Instruction(f, v, c, cv)

def solve_part1():
    lines = get_input_lines('11')
    instructions = [parse_instruction(line) for line in lines]

    acc = 2026
    for instruction in instructions:
        acc = instruction.execute(acc)

    return acc

def sort_and_merge(ranges: list[Range]) -> list[Range]:
    ranges.sort(key=lambda r: (r.min, r.max))
    r1 = ranges[0]
    new_ranges = [r1]
    j, max = 0, len(ranges)-1
    while (j < max):
        j += 1
        r2 = ranges[j]
        if r1.max+1 >= r2.min:
            r1.max = r2.max
        elif r1.max < r2.min:
            r1 = r2
            new_ranges.append(r1)
    return new_ranges

def solve_part2():
    lines = get_input_lines('11')
    instructions = [parse_instruction(line) for line in lines]
    instructions.reverse()

    possible_ranges = [Range(2026, 2026)]
    for instruction in instructions:
        new_ranges: list[Range] = []
        for r in possible_ranges:
            new_ranges.extend(instruction.reverse(r))
        possible_ranges = sort_and_merge(new_ranges)

    sum = 0
    for r in possible_ranges:
        sum += r.max - r.min + 1
    return sum


part = sys.argv[1] if len(sys.argv) > 1 else '1'
start_time = time()
if part == '1':
    print(solve_part1())
else:
    print(solve_part2())
print(f"Execution time: {(time() - start_time):.8f} seconds")
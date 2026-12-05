import sys
import re
from time import time
from enum import Enum

from helpers import get_input

class Operation(Enum):
    APPEND = 'append'
    MULTIPLY = 'multiply'
    DIVIDE = 'divide'
    REPLACE = 'replace'
    OCT = 'oct'
    DEL = 'bksp'

class Button:
    def __init__ (self, operation: Operation, a: int, b: int = None):
        self.operation = operation
        self.a = a
        self.b = b

    def press(self, value: int) -> int:
        if self.operation == Operation.APPEND:
            return int(str(value) + str(self.a))
        elif self.operation == Operation.MULTIPLY:
            return value * self.a
        elif self.operation == Operation.DIVIDE:
            return value // self.a
        elif self.operation == Operation.REPLACE:
            return int(str(value).replace(str(self.a), str(self.b)))
        elif self.operation == Operation.OCT:
            return int(oct(value)[2:])
        elif self.operation == Operation.DEL:
            return int(str(value)[:-1]) if value > 9 else 0
        else:
            raise ValueError(f"Unknown operation: {self.operation}")

def get_buttons_from_input() -> list[Button]:
    buttons_input = get_input('05').rstrip().split(' ')
    buttons = []
    for b in buttons_input:
        if (len(b) == 3):
            buttons.append(Button(Operation.APPEND, int(b[1])))
        elif (len(b) == 4):
            if (b[1] == '*'):
                buttons.append(Button(Operation.MULTIPLY, int(b[2])))
            elif (b[1] == '/'):
                buttons.append(Button(Operation.DIVIDE, int(b[2])))
        elif(len(b) == 5):
            buttons.append(Button(Operation.OCT, 0))
        elif(len(b) == 6):
            if (b[3] == '>'):
                buttons.append(Button(Operation.REPLACE, int(b[1]), int(b[4])))
            elif (b[1] == 'b'):
                buttons.append(Button(Operation.DEL, 0))
    return buttons

def solve_part1():
    buttons = get_buttons_from_input()
    possible_values = set()
    for b1 in buttons:
        value1 = b1.press(0)
        possible_values.add(value1)
        for b2 in buttons:
            value2 = b2.press(value1)
            possible_values.add(value2)
            for b3 in buttons:
                value3 = b3.press(value2)
                possible_values.add(value3)
    return sum(possible_values)

def solve_part2():
    buttons = get_buttons_from_input()
    possible_values = set()
    next_values = set([0])
    while (len(next_values) > 0):
        values_to_check = next_values
        next_values = set()
        for value in values_to_check:
            for b in buttons:
                new_value = b.press(value)
                if new_value <= 9999 and new_value not in possible_values:
                    possible_values.add(new_value)
                    next_values.add(new_value)

    return sum(possible_values)


part = sys.argv[1] if len(sys.argv) > 1 else '1'
start_time = time()
if part == '1':
    print(solve_part1())
else:
    print(solve_part2())
print(f"Execution time: {(time() - start_time):.8f} seconds")
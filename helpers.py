def get_input_filename(day):
    return 'inputs/day_' + day + '.input'

def get_input(day):
    with open(get_input_filename(day)) as f:
        return f.read()

def get_input_lines(day):
    with open(get_input_filename(day)) as f:
        return [line.rstrip() for line in f]


    
class Point:
    def __init__(self, x, y):
        self.x = x
        self.y = y

    def __str__(self):
        return f"({self.x}, {self.y})"

    __repr__ = __str__
def get_input_filename(day):
    return 'inputs/day_' + day + '.input'

def get_input(day):
    with open(get_input_filename(day)) as f:
        return f.readlines()

def get_input_lines(day):
    with open(get_input_filename(day)) as f:
        return [line.rstrip() for line in f]


    

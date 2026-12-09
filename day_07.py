import sys
from time import time
from enum import Enum

from helpers import get_input_lines, dict_get_with_add, Point

class Relation(Enum):
    FROM = "from"
    TO = "to"
    BETWEEN = "between"
    AFTER = "after"
    NONE = "none"

class Location:
    def __init__(self, name: str):
        self.name = name
        self.relation = Relation.NONE
        self.a: Location = None
        self.b: Location = None
        self.coords: Point = None
        self.offset: Point = None

    def __str__(self):
        return self.name

def find_coords(location: Location) -> Point:
    if location.coords is not None:
        return location.coords
    elif location.relation is Relation.FROM:
        a_coords = find_coords(location.a)
        location.coords = Point(location.offset.x + a_coords.x, location.offset.y + a_coords.y)
    elif location.relation is Relation.BETWEEN:
        a_coords = find_coords(location.a)
        b_coords = find_coords(location.b)
        location.coords = Point((a_coords.x - b_coords.x)//2 + b_coords.x, (a_coords.y - b_coords.y)//2 + b_coords.y)

    return location.coords

def solve_part1():
    lines = get_input_lines('07')
    lines = [l.split(' ') for l in lines]
    locations: dict[str, Location] = dict()

    for l in lines:
        loc = dict_get_with_add(locations, l[0], Location(l[0]))
        a_name = None
        b_name = None

        if l[2] == 'at':
            coords = l[3].split(',')
            loc.coords = Point(int(coords[0]), int(coords[1]))
        elif l[2] == 'between':
            loc.relation = Relation.BETWEEN
            a_name = l[3]
            b_name = l[5]
        else:
            loc.relation = Relation.FROM
            a_name = l[4]
            coords = l[2].split(',')
            loc.offset = Point(int(coords[0]), int(coords[1]))

        if a_name is not None:
            loc.a = dict_get_with_add(locations, a_name, Location(a_name))

        if b_name is not None:
            loc.b = dict_get_with_add(locations, b_name, Location(b_name))

    shovel = locations['SHOVEL']
    shovel_coords = find_coords(shovel)
    return shovel_coords

class Instruction:
    def __init__(self):
        self.a: str = None
        self.b: str = None
        self.c: str = None
        self.relation: Relation = Relation.NONE
        self.offset: Point = None

    def __str__(self):
        if self.relation is Relation.BETWEEN:
            return f"{self.a} is between {self.b} and {self.c}"
        elif self.relation is Relation.FROM:
            return f"{self.a} is {self.offset} from {self.b}"
        else:
            return f"{self.a} is at {self.offset}"

    __repr__ = __str__

def merge_renames(to_rename: dict[str, list[str]], value_index: dict[str, str], new, old):
    to_rename[new] = to_rename[new].union(to_rename[old])
    to_rename[new].add(old)
    for v in to_rename[old]: value_index[v] = new
    value_index[old] = new
    del to_rename[old]

def solve_part2():
    lines = get_input_lines('07')
    lines = [l.split(' ') for l in lines]
    locations: dict[str, Location] = dict()
    instructions: list[Instruction] = []
    frm_instructions: list[Instruction] = []
    btw_instructions: list[Instruction] = []
    
    for l in lines:
        if l[2] == 'at':
            loc = Location(l[0])
            coords = l[3].split(',')
            loc.coords = Point(int(coords[0]), int(coords[1]))
            locations[l[0]] = loc
        elif l[2] == 'between':
            inst = Instruction()
            inst.a = l[0]
            inst.b = l[3]
            inst.c = l[5]
            inst.relation = Relation.BETWEEN
            instructions.append(inst)
            btw_instructions.append(inst)
        else:
            inst = Instruction()
            inst.a = l[0]
            inst.b = l[4]
            coords = l[2].split(',')
            inst.offset = Point(int(coords[0]), int(coords[1]))
            inst.relation = Relation.FROM
            instructions.append(inst)
            frm_instructions.append(inst)


    duplicates: list[list[str]] = []
    for i, inst1 in enumerate(frm_instructions):
        for inst2 in frm_instructions[i:]:
            if (inst1.offset == inst2.offset or
                inst1.offset.is_opposite(inst2.offset)):
                node_a = inst1.a
                node_b = inst1.b
                node_c = inst2.a
                node_d = inst2.b
                if (inst1.offset.is_opposite(inst2.offset)):
                    node_c = inst2.b
                    node_d = inst2.a

                new_a, new_b, coords = None, None, None
                # if there is a common node - the other node is a duplicate
                if node_a == node_c and node_b != node_d:
                    new_a = node_b
                    new_b = node_d
                elif node_a != node_c and node_b == node_d:
                    new_a = node_a
                    new_b = node_c
                # if there are 4 different nodes - check for a group between
                elif node_a != node_c and node_b != node_d:
                    btwn1, btwn2 = None, None
                    for inst3 in btw_instructions:
                        if ((inst3.b == node_a and inst3.c == node_c) or
                            (inst3.b == node_c and inst3.c == node_a)):
                            btwn1 = inst3
                            if btwn2 is not None:
                                break
                        elif ((inst3.b == node_b and inst3.c == node_d) or
                                (inst3.b == node_d and inst3.c == node_b)):
                            btwn2 = inst3
                            if btwn1 is not None:
                                break
                    if btwn1 is not None and btwn2 is not None:
                        new_a = btwn1.a
                        new_b = btwn2.a
                        coords = inst1.offset
                    

                if new_a is not None and new_b is not None:
                    if coords is not None:
                        new_inst = Instruction()
                        new_inst.a = new_a
                        new_inst.b = new_b
                        new_inst.offset = coords
                        new_inst.relation = Relation.FROM
                        instructions.append(new_inst)
                    else:
                        duplicates.append([new_a, new_b])
    
    for i, inst1 in enumerate(btw_instructions):
        for inst2 in btw_instructions[i:]:
            new_a, new_b = None, None
            if (inst1.a != inst2.a and 
            (inst1.b == inst2.b or inst1.b == inst2.c) and
            (inst1.c == inst2.c or inst1.c == inst2.b)):
                new_a = inst1.a
                new_b = inst2.a
            elif inst1.b != inst2.b and inst1.a == inst2.a and inst1.c == inst2.c:
                new_a = inst1.b
                new_b = inst2.b
            elif inst1.b != inst2.c and inst1.a == inst2.a and inst1.c == inst2.b:
                new_a = inst1.b
                new_b = inst2.c
            elif inst1.c != inst2.c and inst1.a == inst2.a and inst1.b == inst2.b:
                new_a = inst1.c
                new_b = inst2.c
            elif inst1.c != inst2.b and inst1.a == inst2.a and inst1.b == inst2.c:
                new_a = inst1.c
                new_b = inst2.b

            if new_a is not None and new_b is not None:
                duplicates.append([new_a, new_b])
    
    to_rename: dict[str, set[str]] = dict()
    value_index: dict[str, str] = dict()
    for d in duplicates:
        a = d[0]
        b = d[1]
        is_a_key = a in to_rename.keys()
        is_b_key = b in to_rename.keys()
        is_a_value = a in value_index.keys()
        is_b_value = b in value_index.keys()
        if is_a_key and is_b_key:
            merge_renames(to_rename, value_index, a, b)
        elif is_a_key:
            if is_b_value:
                merge_renames(to_rename, value_index, a, value_index[b])
            else:
                to_rename[a].add(b)
            value_index[b] = a
        elif is_b_key:
            if is_a_value:
                merge_renames(to_rename, value_index, b, value_index[a])
            else:
                to_rename[b].add(a)
            value_index[a] = b
        elif is_a_value and is_b_value:
            merge_renames(to_rename, value_index, value_index[a], value_index[b])
        elif is_a_value:
            to_rename[value_index[a]].add(b)
            value_index[b] = value_index[a]
        elif is_b_value:
            to_rename[value_index[b]].add(a)
            value_index[a] = value_index[b]
        else:
            to_rename[a] = set([b])
            value_index[b] = a

    x_name = 'X'
    for name in to_rename.keys():
        old = to_rename[name]
        if x_name in old:
            x_name = name

        for inst in instructions:
            if inst.a in old:
                inst.a = name
            if inst.b in old:
                inst.b = name
            if inst.c in old:
                inst.c = name

        all_keys = [k for k in locations.keys()]
        for loc in all_keys:
            if loc in old and name not in all_keys:
                locations[name] = locations[loc]
                break

    
    old_len = 0
    while (old_len != len(locations)):
        old_len = len(locations)
        new_instructions = []
        for inst in instructions:
            a_found = inst.a in locations.keys()
            b_found = inst.b in locations.keys()
            c_found = inst.c in locations.keys()
            if inst.relation == Relation.FROM:
                if a_found and b_found:
                    continue

                if b_found:
                    loc = Location(inst.a)
                    ref_coords = locations[inst.b].coords
                    loc.coords = Point(ref_coords.x + inst.offset.x, ref_coords.y + inst.offset.y)
                    locations[inst.a] = loc
                elif a_found:
                    loc = Location(inst.b)
                    ref_coords = locations[inst.a].coords
                    loc.coords = Point(ref_coords.x - inst.offset.x, ref_coords.y - inst.offset.y)
                    locations[inst.b] = loc
                else:
                    new_instructions.append(inst)

            elif inst.relation == Relation.BETWEEN:
                if a_found and b_found and c_found:
                    continue

                if a_found and b_found: # c = a+(a-b)
                    loc = Location(inst.c)
                    coords1 = locations[inst.a].coords
                    coords2 = locations[inst.b].coords
                    loc.coords = Point(coords1.x + (coords1.x - coords2.x), coords1.y + (coords1.y - coords2.y))
                    locations[inst.c] = loc
                elif b_found and c_found: # a = c+(b-c)/2
                    loc = Location(inst.a)
                    coords1 = locations[inst.b].coords
                    coords2 = locations[inst.c].coords
                    loc.coords = Point(coords2.x + (coords1.x - coords2.x)//2, coords2.y + (coords1.y - coords2.y)//2)
                    locations[inst.a] = loc
                elif a_found and c_found: # b = a+(a-c)
                    loc = Location(inst.b)
                    coords1 = locations[inst.a].coords
                    coords2 = locations[inst.c].coords
                    loc.coords = Point(coords1.x + (coords1.x - coords2.x), coords1.y + (coords1.y - coords2.y))
                    locations[inst.b] = loc
                else:
                    new_instructions.append(inst)

        instructions = new_instructions


    return locations[x_name].coords


part = sys.argv[1] if len(sys.argv) > 1 else '1'
start_time = time()
if part == '1':
    print(solve_part1())
else:
    print(solve_part2())
print(f"Execution time: {(time() - start_time):.8f} seconds")
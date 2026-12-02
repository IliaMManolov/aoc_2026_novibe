colour_ordering = ['r', 'o', 'y', 'g', 'b', 'v']
colour_to_index = {
    'r': 0,
    'o': 1,
    'y': 2,
    'g': 3,
    'b': 4,
    'v': 5,
}

curr_pos = 0

with open('input.txt') as f:
    for char in (c for line in f for c in line):
        if char not in colour_to_index:
            continue
        curr_colour_index = curr_pos % len(colour_ordering)
        if colour_to_index[char] <= curr_colour_index:
            curr_pos += len(colour_ordering) - curr_colour_index + colour_to_index[char]
        else:
            curr_pos += colour_to_index[char] - curr_colour_index

print(curr_pos)

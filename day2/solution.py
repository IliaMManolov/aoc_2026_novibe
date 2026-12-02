from collections.abc import Iterable

colour_ordering = ['r', 'o', 'y', 'g', 'b', 'v']
colour_to_index = {
    'r': 0,
    'o': 1,
    'y': 2,
    'g': 3,
    'b': 4,
    'v': 5,
}

def get_distance(it: Iterable[str]) -> int:
    curr_pos = 0
    for char in it:
        if char not in colour_to_index:
            continue
        curr_colour_index = curr_pos % len(colour_ordering)
        if colour_to_index[char] <= curr_colour_index:
            curr_pos += len(colour_ordering) - curr_colour_index + colour_to_index[char]
        else:
            curr_pos += colour_to_index[char] - curr_colour_index

    return curr_pos

def shuffle_iterator(it: Iterable[str]) -> Iterable[str]:
    colour_counts = {}

    for char in it:
        if char in colour_to_index:
            if char not in colour_counts:
                colour_counts[char] = 1
            else:
                colour_counts[char] += 1

    colour_reordering = colour_ordering[1:]
    colour_reordering.append(colour_ordering[0])
    colour_reordering.reverse()

    for s in colour_reordering:
        if s in colour_counts:
            for _ in range(colour_counts[s]):
                yield s

input_name = 'input.txt'

with open(input_name) as f:
    p1_answer = get_distance(c for line in f for c in line)

with open(input_name) as f:
    shuffled_it = shuffle_iterator(c for line in f for c in line)
    p2_answer = get_distance(shuffled_it)

print(p1_answer)
print(p2_answer)


input_file = "sample.txt"

with open(input_file) as f:
    grid = [[ch for ch in line.strip()] for line in f]


all_possibilities = {"|", "-", "F", "7", "L", "J"}

allowed_above = {"|", "7", "F", "."}
allowed_below = {"|", "L", "J", "."}
allowed_left = {"-", "F", "L", "."}
allowed_right = {"-", "7", "J", "."}


allowed: list[list[set[str]]] = [
    [all_possibilities.copy() if ch == "." else {ch} for ch in line] for line in grid
]

updated = set()

def update_allowed(i, j):
    if len(allowed[i][j]) == 1:
        return

    next_allowed = all_possibilities

    if i > 0 and allowed[i - 1][j].issubset(allowed_above):
        # if something wants to make a connection from above, we need to take it
        next_allowed = next_allowed.intersection(allowed_below)
    elif i == 0 or allowed[i - 1][j].issubset(all_possibilities.difference(allowed_above).union({'#'})):
        # conversely if nothing can, we must block as well
        next_allowed = next_allowed.difference(allowed_below)

    if i < len(grid) - 1 and allowed[i + 1][j].issubset(allowed_below):
        next_allowed = next_allowed.intersection(allowed_above)
    elif i == len(grid) - 1 or allowed[i + 1][j].issubset(all_possibilities.difference(allowed_below).union({'#'})):
        next_allowed = next_allowed.difference(allowed_above)

    if j > 0 and allowed[i][j - 1].issubset(allowed_left):
        next_allowed = next_allowed.intersection(allowed_right)
    elif j == 0 or allowed[i][j - 1].issubset(all_possibilities.difference(allowed_left).union({'#'})):
        next_allowed = next_allowed.difference(allowed_right)

    if j < len(grid[0]) - 1 and allowed[i][j + 1].issubset(allowed_right):
        next_allowed = next_allowed.intersection(allowed_left)
    elif j == len(grid[0]) - 1 or allowed[i][j + 1].issubset(all_possibilities.difference(allowed_right).union({'#'})):
        next_allowed = next_allowed.difference(allowed_left)

    if not (
        len(next_allowed.difference(allowed[i][j])) == 0
        and len(allowed[i][j].difference(next_allowed)) == 0
    ):
        updated.add((i, j))
        allowed[i][j] = next_allowed


def update_all():
    for i, line in enumerate(grid):
        for j, _ in enumerate(line):
            update_allowed(i, j)

def update_grid():
    for i, line in enumerate(allowed):
        for j, opt in enumerate(line):
            if len(opt) == 1:
                grid[i][j] = next(iter(opt))

def print_grid():
    for line in grid:
        for ch in line:
            print(ch, end="")
        print()

def calc_grid() -> int:
    result = 0
    cost_mapping = {
        '|': 2,
        '-': 3,
        'F': 5,
        '7': 7,
        'L': 11,
        'J': 13
    }

    for i, line in enumerate(grid):
        for j, ch in enumerate(line):
            if ch in cost_mapping:
                result += cost_mapping[ch] * (
                    1 + i + j * 1000
                )
    return result

update_all()
while len(updated) > 0:
    update_grid()

    updated.clear()
    update_all()

print_grid()

p1_answer = calc_grid()
print(p1_answer)

dot_options: list[list[list[str]]] = [
    [
        list(x) for x in line
    ] for line in allowed
]

for line in dot_options:
    for opt in line:
        print(opt, end = ', ')
    print()

path = [(0, 0, 0), (0, 1, 0)]
seen = {(0, 0, 0), (0, 1, 0)}
backtrack = False
totalNodes = len(grid) * len(grid[0])


def get_next_pos(prev: tuple[int, int, int], curr: tuple[int, int, int]) -> tuple[tuple[int, int], bool]:
    prev_i = prev[0]
    prev_j = prev[1]

    curr_i = curr[0]
    curr_j = curr[1]
    curr_ch = dot_options[curr_i][curr_j][curr[2]]

    if curr_ch == '|':
        if prev_i < curr_i:
            return ((curr_i + 1, curr_j), len(allowed[curr_i + 1][curr_j].intersection(allowed_below)) > 0)
        else:
            return ((curr_i - 1, curr_j), len(allowed[curr_i - 1][curr_j].intersection(allowed_above)) > 0)
    elif curr_ch == '-':
        if prev_j < curr_j:
            return ((curr_i, curr_j + 1), len(allowed[curr_i][curr_j + 1].intersection(allowed_right)) > 0)
        else:
            return ((curr_i, curr_j - 1), len(allowed[curr_i][curr_j - 1].intersection(allowed_left)) > 0)
    elif curr_ch == 'L':
        if prev_i < curr_i:
            return ((curr_i, curr_j + 1), len(allowed[curr_i][curr_j + 1].intersection(allowed_right)) > 0)
        else:
            return ((curr_i - 1, curr_j), len(allowed[curr_i - 1][curr_j].intersection(allowed_above)) > 0)
    elif curr_ch == '7':
        if prev_j < curr_j:
            return ((curr_i + 1, curr_j), len(allowed[curr_i + 1][curr_j].intersection(allowed_below)) > 0)
        else:
            return ((curr_i, curr_j - 1), len(allowed[curr_i][curr_j - 1].intersection(allowed_left)) > 0)
    elif curr_ch == 'F':
        if curr_i < prev_i:
            return ((curr_i, curr_j + 1), len(allowed[curr_i][curr_j + 1].intersection(allowed_right)) > 0)
        else:
            return ((curr_i + 1, curr_j), len(allowed[curr_i + 1][curr_j].intersection(allowed_below)) > 0)
    elif curr_ch == 'J':
        if prev_j < curr_j:
            return ((curr_i - 1, curr_j), len(allowed[curr_i - 1][curr_j].intersection(allowed_above)) > 0)
        else:
            return ((curr_i, curr_j - 1), len(allowed[curr_i][curr_j - 1].intersection(allowed_left)) > 0)

    assert False, f'found {curr_ch} in {curr_i}, {curr_j} somehow'

def find_next_valid_opt(prev: tuple[int, int, int], curr: tuple[int, int, int]) -> tuple[tuple[int, int, int], bool]:
    prev_i = prev[0]
    prev_j = prev[1]
    prev_ch = dot_options[prev_i][prev_j][prev[2]]

    curr_i = curr[0]
    curr_j = curr[1]

    for i in range(curr[2] + 1, len(dot_options[curr[0]][curr[1]])):
        curr_candidate = dot_options[curr[0]][curr[1]][i]

        if (curr_i, curr_j, i) in seen:
            continue

        if prev_ch == '|':
            if prev_i < curr_i and curr_candidate in allowed_below:
                return ((curr_i, curr_j, i), True)
            elif prev_i > curr_i and curr_candidate in allowed_above:
                return ((curr_i, curr_j, i), True)
        elif prev_ch == '-':
            if prev_j < curr_j and curr_candidate in allowed_right:
                return ((curr_i, curr_j, i), True)
            elif prev_j > curr_j and curr_candidate in allowed_left:
                return ((curr_i, curr_j, i), True)
        elif prev_ch == 'F':
            if prev_j < curr_j and curr_candidate in allowed_right:
                return ((curr_i, curr_j, i), True)
            elif prev_i < curr_i and curr_candidate in allowed_below:
                return ((curr_i, curr_j, i), True)
        elif prev_ch == 'L':
            if prev_j < curr_j and curr_candidate in allowed_right:
                return ((curr_i, curr_j, i), True)
            elif prev_i > curr_i and curr_candidate in allowed_above:
                return ((curr_i, curr_j, i), True)
        elif prev_ch == '7':
            if prev_j > curr_j and curr_candidate in allowed_left:
                return ((curr_i, curr_j, i), True)
            if prev_i < curr_i and curr_candidate in allowed_below:
                return ((curr_i, curr_j, i), True)
        elif prev_ch == 'J':
            if prev_j > curr_j and curr_candidate in allowed_left:
                return ((curr_i, curr_j, i), True)
            elif prev_i > curr_i and curr_candidate in allowed_above:
                return ((curr_i, curr_j, i), True)


    return ((0, 0, 0), False)


def print_grid_with_path():
    for i, line in enumerate(grid):
        for j, ch in enumerate(line):
            printed = False
            for step_i, step_j, opt_taken in path:
                if i == step_i and j == step_j:
                    print(dot_options[i][j][opt_taken], end='')
                    printed = True
            if not printed:
                print(ch, end='')
        print()
    print()




while len(path) < totalNodes:
    if not backtrack:
        next_pos, possible = get_next_pos(path[-2], path[-1])
        if not possible:
            print('backtracking1...')
            backtrack = True
            continue

        next_opt, possible2 = find_next_valid_opt(path[-1], (next_pos[0], next_pos[1], -1))
        if possible2 and not next_opt in seen:
            path.append(next_opt)
            seen.add(next_opt)
        else:
            print('backtracking2...')
            backtrack = True
    else:
        next_opt, possible = find_next_valid_opt(path[-2], path[-1])
        if possible:
            print('unbacktracking...')
            backtrack = False
            seen.remove(path[-1])
            path[-1] = next_opt
            seen.add(next_opt)
        else:
            removed = path.pop()
            seen.remove(removed)

    print_grid_with_path()
    print(path)
    # input()

print(dot_options)

for step_i, step_j, opt_taken in path:
    grid[step_i][step_j] = dot_options[step_i][step_j][opt_taken]

print_grid()


p2_answer = calc_grid()
print(p2_answer)

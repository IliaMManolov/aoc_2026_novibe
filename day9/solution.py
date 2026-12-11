input_file = "sample.txt"


with open(input_file) as f:
    grid = [[ch for ch in line.strip()] for line in f]

fill_options: list[list[set[str]]] = [
    [{"|", "-", "F", "7", "L", "J"} if ch == "." else set() for ch in line]
    for line in grid
]

print(fill_options)

invalid_when_above_occ = {"|", "L", "J"}
invalid_when_below_occ = {"|", "F", "7"}
invalid_when_left_occ = {"-", "7", "J"}
invalid_when_right_occ = {"-", "F", "L"}

block_above_ch = {"#", "F", "7", "-"}
block_below_ch = {"#", "-", "L", "J"}
block_left_ch = {"#", "|", "L", "F"}
block_right_ch = {"#", "|", "7", "J"}

fill_options[0] = [opt.difference(invalid_when_above_occ) for opt in fill_options[0]]

fill_options = [
    [line[0].difference(invalid_when_left_occ)] + line[1:] for line in fill_options
]

fill_options = [
    line[:-1] + [line[-1].difference(invalid_when_right_occ)] for line in fill_options
]

fill_options[-1] = [opt.difference(invalid_when_below_occ) for opt in fill_options[-1]]

print(fill_options)


def block_above(i, j):
    if i > 0 and grid[i - 1][j] == ".":
        fill_options[i - 1][j] = fill_options[i - 1][j].difference(
            invalid_when_below_occ
        )
        if len(fill_options[i - 1][j]) == 1:
            # lock it in and check from there
            grid[i - 1][j] = next(iter(fill_options[i - 1][j]))
            expand_from(i - 1, j)


def block_below(i, j):
    if i < len(grid) - 1 and grid[i + 1][j] == ".":
        fill_options[i + 1][j] = fill_options[i + 1][j].difference(
            invalid_when_above_occ
        )
        if len(fill_options[i + 1][j]) == 1:
            # lock it in and check from there
            grid[i + 1][j] = next(iter(fill_options[i + 1][j]))
            expand_from(i + 1, j)


def block_left(i, j):
    if j > 0 and grid[i][j - 1] == ".":
        fill_options[i][j - 1] = fill_options[i][j - 1].difference(
            invalid_when_right_occ
        )
        if len(fill_options[i][j - 1]) == 1:
            # lock it in and check from there
            grid[i][j - 1] = next(iter(fill_options[i][j - 1]))
            expand_from(i, j - 1)


def block_right(i, j):
    if j < len(grid[0]) - 1 and grid[i][j + 1] == ".":
        fill_options[i][j + 1] = fill_options[i][j + 1].difference(
            invalid_when_left_occ
        )
        if len(fill_options[i][j + 1]) == 1:
            # lock it in and check from there
            grid[i][j + 1] = next(iter(fill_options[i][j + 1]))
            expand_from(i, j + 1)

def enforce_above(i, j):
    if i > 0 and grid[i - 1][j] == ".":
        fill_options[i - 1][j] = fill_options[i - 1][j].intersection(
            invalid_when_below_occ
        )
        if len(fill_options[i - 1][j]) == 1:
            # lock it in and check from there
            grid[i - 1][j] = next(iter(fill_options[i - 1][j]))
            expand_from(i - 1, j)

def enforce_below(i, j):
    if i < len(grid) - 1 and grid[i + 1][j] == ".":
        fill_options[i + 1][j] = fill_options[i + 1][j].intersection(
            invalid_when_above_occ
        )
        if len(fill_options[i + 1][j]) == 1:
            # lock it in and check from there
            grid[i + 1][j] = next(iter(fill_options[i + 1][j]))
            expand_from(i + 1, j)

def enforce_left(i, j):
    if j > 0 and grid[i][j-1] == ".":
        fill_options[i][j-1] = fill_options[i][j-1].intersection(
            invalid_when_right_occ
        )
        if len(fill_options[i][j-1]) == 1:
            # lock it in and check from there
            grid[i][j-1] = next(iter(fill_options[i][j-1]))
            expand_from(i, j-1)

def enforce_right(i, j):
    if j < len(grid[0]) - 1 and grid[i][j+1] == ".":
        fill_options[i][j+1] = fill_options[i][j+1].intersection(
            invalid_when_left_occ
        )
        if len(fill_options[i][j+1]) == 1:
            # lock it in and check from there
            grid[i][j+1] = next(iter(fill_options[i][j+1]))
            expand_from(i, j+1)



def expand_from(i, j):
    if grid[i][j] in block_above_ch:
        block_above(i, j)
    if grid[i][j] in block_below_ch:
        block_below(i, j)
    if grid[i][j] in block_left_ch:
        block_left(i, j)
    if grid[i][j] in block_right_ch:
        block_right(i, j)

    if grid[i][j] in invalid_when_above_occ:
        enforce_above(i, j)
    if grid[i][j] in invalid_when_below_occ:
        enforce_below(i, j)
    if grid[i][j] in invalid_when_left_occ:
        enforce_left(i, j)
    if grid[i][j] in invalid_when_right_occ:
        enforce_right(i, j)


# Find every occupied cell and try to infer things from it
for i, line in enumerate(grid):
    for j, ch in enumerate(line):
        if ch != ".":
            expand_from(i, j)

# One last breakdown to catch cases like corners that haven't been collapsed

grid = [
    [
        next(iter(fill_options[i][j]))
        if ch == "." and len(fill_options[i][j]) == 1
        else ch
        for j, ch in enumerate(line)
    ]
    for i, line in enumerate(grid)
]


for line in grid:
    for ch in line:
        print(ch, end="")
    print()

p1_answer = 0

cost_mapping = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13
}

print(fill_options)

for i, line in enumerate(fill_options):
    for j, opt in enumerate(line):
        if grid[i][j] in cost_mapping:
            p1_answer += cost_mapping[grid[i][j]] * (
                1 + i + j * 1000
            )

print(p1_answer)

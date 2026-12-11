from enum import IntEnum

input_file = "input.txt"

with open(input_file) as f:
    grid = [[ch for ch in line.strip()] for line in f]

class Dir(IntEnum):
    Up = 1
    Down = 2
    Left = 3
    Right = 4

ch_to_dir: dict[str, set[Dir]] = {
    'F': {Dir.Right, Dir.Down},
    'L': {Dir.Up, Dir.Right},
    '7': {Dir.Left, Dir.Down},
    'J': {Dir.Left, Dir.Up},
    '-': {Dir.Left, Dir.Right},
    '|': {Dir.Up, Dir.Down},
    '.': {Dir.Up, Dir.Down, Dir.Left, Dir.Right},
    '#': set()
}

def get_other_dir(dir: Dir) -> Dir | None:
    if dir == Dir.Up:
        return Dir.Down
    elif dir == Dir.Down:
        return Dir.Left
    elif dir == Dir.Left:
        return Dir.Right
    elif dir == Dir.Right:
        return None


def dir_to_ch(dirs: set[Dir]) -> str:
    if len(dirs) >= 3:
        return '.'
    if len(dirs) <= 1:
        return '#'

    for ch, ds in ch_to_dir.items():
        if ds == dirs:
            return ch

    assert False, f'found impossible set of dirs {dirs}'

all_dirs = {Dir.Up, Dir.Down, Dir.Left, Dir.Right}

opposite_dir = {
    Dir.Up: Dir.Down,
    Dir.Down: Dir.Up,
    Dir.Left: Dir.Right,
    Dir.Right: Dir.Left
}

DGrid = list[list[set[tuple[Dir, bool]]]]
# Hold a grid where each cell is a list of directions and whether they are certain
dir_grid: DGrid = [
    [
        {(dir, True) if ch != '.' else (dir, False) for dir in ch_to_dir[ch]}
        for ch in line
    ]
    for line in grid
]

def get_next(i: int, j: int, dir: Dir) -> tuple[int, int] | None:
    if dir == Dir.Up:
        if i == 0:
            return None
        else:
            return (i-1, j)
    elif dir == Dir.Down:
        if i == len(grid) - 1:
            return None
        else:
            return (i+1, j)
    elif dir == Dir.Left:
        if j == 0:
            return None
        else:
            return (i, j-1)
    elif dir == Dir.Right:
        if j == len(grid[0]) - 1:
            return None
        else:
            return (i, j+1)

def print_grid(g: list[list[str]]) -> None:
    for line in g:
        for ch in line:
            print(ch, end='')
        print()


def refine_dgrid(dgrid: DGrid) -> tuple[DGrid, bool]:

    # Makes sure a cell can't have dirs to other cells that block it
    def refine_cell(i: int, j: int, dirs: set[tuple[Dir, bool]]) -> set[tuple[Dir, bool]]:
        result = set()
        for direction, certain in dirs:
            neighbor = get_next(i, j, direction)
            if not neighbor:
                continue

            ni, nj = neighbor
            neighbor_dirs = dgrid[ni][nj]
            reverse = opposite_dir[direction]
            reverse_certain = (reverse, True) in neighbor_dirs

            if reverse_certain or (reverse, False) in neighbor_dirs:
                result.add((direction, certain or reverse_certain))

        return result

    refined = [
        [refine_cell(i, j, dirs) for j, dirs in enumerate(line)]
        for i, line in enumerate(dgrid)
    ]

    # Promote cells with two uncertain connections
    to_promote = []
    for i, row in enumerate(refined):
        for j, dirs in enumerate(row):
            uncertain = [direction for direction, certain in dirs if not certain]
            if len(dirs) == 2:
                to_promote.extend((i, j, direction) for direction in uncertain)

    for i, j, direction in to_promote:
        dirs = refined[i][j]
        dirs.discard((direction, False))
        dirs.add((direction, True))

        if neighbor := get_next(i, j, direction):
            ni, nj = neighbor
            reverse = opposite_dir[direction]
            neighbor_dirs = refined[ni][nj]
            if (reverse, False) in neighbor_dirs:
                neighbor_dirs.remove((reverse, False))
                neighbor_dirs.add((reverse, True))

    # Then remove uncertain connections where certainty is set
    to_remove = [
        (i, j, direction)
        for i, row in enumerate(refined)
        for j, dirs in enumerate(row)
        if sum(certain for _, certain in dirs) == 2
        for direction, certain in dirs
        if not certain
    ]

    for i, j, direction in to_remove:
        refined[i][j].discard((direction, False))

        if neighbor := get_next(i, j, direction):
            ni, nj = neighbor
            reverse = opposite_dir[direction]
            refined[ni][nj].discard((reverse, False))
            refined[ni][nj].discard((reverse, True))

    return refined, refined != dgrid

# remove impossible dirs
changed = True
while changed:
    dir_grid, changed = refine_dgrid(dir_grid)


new_ch_grid = [
    [
        dir_to_ch({dir for dir, _ in dirs})
        for dirs in line
    ] for line in dir_grid
]

print_grid(new_ch_grid)

# Every non-obstruction tile must be visited exactly once.
trace_count = sum(ch != '#' for row in grid for ch in row)
start = next(
    (i, j)
    for i, row in enumerate(grid)
    for j, ch in enumerate(row)
    if ch != '#'
)


possible = [
    [{direction for direction, _ in dirs} for dirs in row]
    for row in dir_grid
]

ordered_possible = [
    [sorted(dirs) for dirs in row]
    for row in possible
]

def candidates(pos: tuple[int, int]) -> list[Dir]:
    i, j = pos
    return ordered_possible[i][j]

def has_connection(pos: tuple[int, int], direction: Dir) -> bool:
    i, j = pos
    return direction in possible[i][j]


def respects_certain(pos: tuple[int, int], used: set[Dir]) -> bool:
    i, j = pos
    certain = {direction for direction, is_certain in dir_grid[i][j] if is_certain}
    return certain <= used


def remaining_is_connected(
    endpoint: tuple[int, int],
    seen: set[tuple[int, int]],
) -> bool:
    # Can endpoint reach every unvisited trace tile via possible edges?
    reachable = {endpoint}
    stack = [endpoint]

    while stack:
        pos = stack.pop()

        for direction in candidates(pos):
            neighbor = get_next(*pos, direction)
            if neighbor is None:
                continue

            # Already-used path tiles cannot be crossed. The endpoint is
            # already in reachable, so it doesn't need special handling here.
            if neighbor in seen or neighbor in reachable:
                continue

            if not has_connection(neighbor, opposite_dir[direction]):
                continue

            reachable.add(neighbor)
            stack.append(neighbor)

    # reachable contains the endpoint plus any unvisited tiles reached.
    return len(reachable) - 1 == trace_count - len(seen)

trace_positions = {
    (i, j)
    for i, row in enumerate(grid)
    for j, ch in enumerate(row)
    if ch != '#'
}

def remaining_has_enough_neighbors(
    endpoint: tuple[int, int],
    seen: set[tuple[int, int]],
) -> bool:
    for pos in trace_positions - seen:
        available = 0

        for direction in candidates(pos):
            neighbor = get_next(*pos, direction)
            if neighbor is None:
                continue

            if neighbor in seen and neighbor != endpoint and neighbor != start:
                continue

            if has_connection(neighbor, opposite_dir[direction]):
                available += 1

        if available < 2:
            return False

    return True

neighbors: dict[tuple[int, int], dict[Dir, tuple[int, int]]] = {}

for pos in trace_positions:
    i, j = pos
    neighbors[pos] = {}

    for direction in possible[i][j]:
        neighbor = get_next(i, j, direction)
        if (
            neighbor is not None
            and neighbor in trace_positions
            and has_connection(neighbor, opposite_dir[direction])
        ):
            neighbors[pos][direction] = neighbor

def next_choices(
    endpoint: tuple[int, int],
    seen: set[tuple[int, int]],
) -> list[Dir]:
    """Return viable next directions; [] means this branch is impossible."""
    remaining = trace_positions - seen

    if not remaining:
        # The only possible final move is back to the start.
        return [
            direction
            for direction, neighbor in neighbors[endpoint].items()
            if neighbor == start
        ]

    # Find endpoint edges forced by an unvisited tile having exactly two
    # available neighbors. Such a tile must use both of those edges.
    forced_next: set[tuple[int, int]] = set()

    for pos in remaining:
        available = [
            neighbor
            for neighbor in neighbors[pos].values()
            if neighbor in remaining or neighbor == endpoint or neighbor == start
        ]

        if len(available) < 2:
            return []

        if len(available) == 2 and endpoint in available:
            forced_next.add(pos)

    choices = [
        (direction, neighbor)
        for direction, neighbor in neighbors[endpoint].items()
        if neighbor in remaining
    ]

    if endpoint == start:
        # At the initial position, start needs two edges, not one.
        if len(forced_next) > 2:
            return []
        if forced_next:
            choices = [
                (direction, pos)
                for direction, pos in choices
                if pos in forced_next
            ]
    else:
        # Every other endpoint already has an incoming path edge,
        # so only one outgoing edge remains.
        if len(forced_next) > 1:
            return []
        if forced_next:
            forced = next(iter(forced_next))
            choices = [
                (direction, pos)
                for direction, pos in choices
                if pos == forced
            ]

    # Try constrained tiles first.
    choices.sort(
        key=lambda item: sum(
            neighbor in remaining or neighbor == start
            for neighbor in neighbors[item[1]].values()
        )
    )
    return [direction for direction, _ in choices]

def search_choices(
    endpoint: tuple[int, int],
    seen: set[tuple[int, int]],
) -> list[Dir]:
    if endpoint != start and len(neighbors[endpoint]) <= 2:
        # The main DFS already rejects the incoming edge and checks
        # certain directions. It also handles closing back to start.
        return sorted(neighbors[endpoint])

    return next_choices(endpoint, seen)


# positions contains the current simple path; choices has one iterator per
# position. The closing edge back to start is handled separately.
positions = [start]
seen = {start}
choices = [iter(search_choices(start, seen))]
closing_dir: Dir | None = None

while choices:
    curr = positions[-1]

    try:
        direction = next(choices[-1])
    except StopIteration:
        choices.pop()
        removed = positions.pop()
        seen.remove(removed)
        continue

    neighbor = get_next(*curr, direction)
    if neighbor is None:
        continue

    reverse = opposite_dir[direction]
    if not has_connection(neighbor, reverse):
        continue

    # Check both directions used at the current tile before leaving it.
    if len(positions) > 1:
        previous = positions[-2]
        incoming = next(
            d for d in all_dirs if get_next(*curr, d) == previous
        )
        if direction == incoming or not respects_certain(curr, {incoming, direction}):
            continue

    if neighbor == start:
        if len(positions) != trace_count or len(positions) < 3:
            continue

        # The starting tile also needs to satisfy its fixed connections.
        first_dir = next(
            d for d in all_dirs if get_next(*start, d) == positions[1]
        )
        if reverse == first_dir or not respects_certain(start, {first_dir, reverse}):
            continue

        closing_dir = direction
        break

    if neighbor in seen:
        continue

    seen.add(neighbor)

    # A tile with two possible edges has only one exit after entry.
    # Run the expensive connectivity check at less-constrained tiles.
    if len(neighbors[neighbor]) > 2 and not remaining_is_connected(neighbor, seen):
        seen.remove(neighbor)
        continue

    positions.append(neighbor)
    choices.append(iter(search_choices(neighbor, seen)))


if closing_dir is None:
    raise ValueError("No single closed loop found")

# Reconstruct each trace from its two neighbors on the loop.
repaired = [row.copy() for row in grid]
for index, pos in enumerate(positions):
    previous = positions[index - 1]
    following = positions[(index + 1) % len(positions)]
    directions = {
        d for d in all_dirs
        if get_next(*pos, d) in (previous, following)
    }
    i, j = pos
    repaired[i][j] = dir_to_ch(directions)

print_grid(repaired)

print_times = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
total = sum(
    print_times[ch] * (1 + i + 1000 * j)
    for i, row in enumerate(repaired)
    for j, ch in enumerate(row)
    if ch != '#'
)
print(total)

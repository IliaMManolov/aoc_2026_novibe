import math

graph: dict[int, set[int]] = {}


def process_line(line: str) -> None:
    left, right = line.split("-")
    a = int(left)
    for b in (int(x) for x in right.split(",")):
        graph.setdefault(a, set()).add(b)
        graph.setdefault(b, set()).add(a)


def get_corners(graph: dict[int, set[int]]) -> list[int]:
    result = []

    for node, connections in graph.items():
        if len(connections) == 2:
            result.append(node)

    return result


def _fill_edge(grid, pos_map, graph, corner, place):
    """Walk from `corner` along one edge. `place(idx, node)` records each node."""
    curr, idx = corner, 1
    while True:
        edge = [n for n in graph[curr] if n not in pos_map and len(graph[n]) == 3]
        if not edge:
            break
        curr, idx = edge[0], idx + 1
        place(idx, curr)
    far = next(n for n in graph[curr] if len(graph[n]) == 2)
    place(idx, far)


# based on one corner (arbitrarily put in top left)
# fill the rest of the grid and return the grid itself and a mapping from node id to position
def fill_grid(
    corner: int, graph: dict[int, set[int]]
) -> tuple[list[list[int]], dict[int, tuple[int, int]]]:
    side = math.isqrt(len(graph))
    grid = [[-1] * side for _ in range(side)]
    pos_map = {}

    def put(node, x, y):
        grid[x][y], pos_map[node] = node, (x, y)

    put(corner, 0, 0)
    _fill_edge(grid, pos_map, graph, corner, lambda i, n: put(n, 0, i))  # top row
    _fill_edge(grid, pos_map, graph, corner, lambda i, n: put(n, i, 0))  # left col

    for i in range(1, side):
        for j in range(1, side):
            cand = graph[grid[i - 1][j]].intersection(graph[grid[i][j - 1]])
            put(next(c for c in cand if c not in pos_map), i, j)

    return grid, pos_map


input_filename = "input.txt"

with open(input_filename) as f:
    for line in f:
        process_line(line)


corners = get_corners(graph)

grid, pos_map = fill_grid(corners[0], graph)

for i in range(len(grid)):
    for j in range(len(grid[i])):
        print(grid[i][j], end=", ")
    print()

p1_answer = grid[len(grid) // 2][len(grid) // 2]
print(p1_answer)

real_pos: dict[int, tuple[float, float]] = {1: (47, 30), 2: (29, 59), 3: (56, 35)}


# Activating linear algebra mode
g1, g2, g3 = (pos_map[i] for i in (1, 2, 3))
p1, p2, p3 = (real_pos[i] for i in (1, 2, 3))

a, b = g2[0] - g1[0], g3[0] - g1[0]
c, d = g2[1] - g1[1], g3[1] - g1[1]
e, f = p2[0] - p1[0], p3[0] - p1[0]
g, h = p2[1] - p1[1], p3[1] - p1[1]

det = a * d - b * c
assert det, "lights 1,2,3 are collinear"

A00 = (e * d - f * c) / det
A01 = (f * a - e * b) / det
A10 = (g * d - h * c) / det
A11 = (h * a - g * b) / det

for nodeid, (gridx, gridy) in pos_map.items():
    dx, dy = gridx - g1[0], gridy - g1[1]
    real_pos[nodeid] = (p1[0] + A00 * dx + A01 * dy, p1[1] + A10 * dx + A11 * dy)

print(real_pos[2026])

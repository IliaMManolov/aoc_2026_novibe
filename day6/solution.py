graph: dict[int, set[int]] = {}

def process_line(line: str) -> None:
    left, right = line.split('-')
    left_node = int(left)
    right_nodes = [int(x) for x in right.split(',')]

    for rnode in right_nodes:
        if left_node not in graph:
            graph[left_node] = set()
        if rnode not in graph:
            graph[rnode] = set()
        graph[left_node].add(rnode)
        graph[rnode].add(left_node)

def get_corners(graph: dict[int, set[int]]) -> list[int]:
    result = []

    for node, connections in graph.items():
        if len(connections) == 2:
            result.append(node)

    return result

# based on one corner (arbitrarily put in top left)
# fill the rest of the grid and return the grid itself and a mapping from node id to position
def fill_grid(corner: int, graph: dict[int, set[int]]) -> tuple[list[list[int]], dict[int, tuple[int, int]]]:
    grid_side = int(len(graph) ** 0.5)

    grid = [[-1 for _ in range(grid_side)] for _ in range(grid_side)]
    pos_map = {}

    grid[0][0] = corner
    pos_map[corner] = (0, 0)

    # fill top row
    curr_node = corner
    idx = 1
    while any(candidate not in pos_map and len(graph[candidate]) == 3 for candidate in graph[curr_node]):
        candidate = next(x for x in graph[curr_node] if (x not in pos_map and len(graph[x]) == 3))
        grid[0][idx] = candidate
        pos_map[candidate] = (0, idx)
        curr_node = candidate
        idx += 1
    next_corner = next(x for x in graph[curr_node] if  len(graph[x]) == 2)
    grid[0][idx] = next_corner
    pos_map[next_corner] = (0, idx)


    # fill left column
    curr_node = corner
    idx = 1
    while any(candidate not in pos_map and len(graph[candidate]) == 3 for candidate in graph[curr_node]):
        candidate = next(x for x in graph[curr_node] if (x not in pos_map and len(graph[x]) == 3))
        grid[idx][0] = candidate
        pos_map[candidate] = (idx, 0)
        curr_node = candidate
        idx += 1
    next_corner = next(x for x in graph[curr_node] if  len(graph[x]) == 2)
    grid[idx][0] = next_corner
    pos_map[next_corner] = (idx, 0)


    # fill everything else
    for i in range(1, grid_side):
        for j in range(1, grid_side):
            above_neighbour = grid[i-1][j]
            left_neighbour = grid[i][j-1]
            current_candidates = graph[above_neighbour].intersection(graph[left_neighbour])
            current_node = next(candidate for candidate in current_candidates if candidate not in pos_map)

            grid[i][j] = current_node
            pos_map[current_node] = (i, j)

    return (grid, pos_map)

input_filename = 'input.txt'

with open(input_filename) as f:
    for line in f:
        process_line(line)


corners = get_corners(graph)

grid, pos_map = fill_grid(corners[0], graph)

for i in range(len(grid)):
    for j in range(len(grid[i])):
        print(grid[i][j], end=", ")
    print()

# corner_max_distances = {}
# for corner in corners:
#     distances = get_distances_to(corner, graph)
#     if len(corner_max_distances) == 0:
#         corner_max_distances = distances
#     else:
#         for (node, distance) in distances.items():
#             corner_max_distances[node] = max(corner_max_distances[node], distance)
#
#
# (best_node, best_distance) = get_min_corner_distance(corner_max_distances)

p1_answer = grid[len(grid)//2][len(grid)//2]
print(p1_answer)

real_pos: dict[int, tuple[float, float]] = {
    1: (47,30),
    2: (29,59),
    3: (56,35)
}


# Activating linear algebra mode
g1, g2, g3 = pos_map[1], pos_map[2], pos_map[3]
a, b = g2[0] - g1[0], g3[0] - g1[0]
c, d = g2[1] - g1[1], g3[1] - g1[1]
det = a * d - b * c

assert det != 0 # check for collinearity

p1, p2, p3 = real_pos[1], real_pos[2], real_pos[3]

e, f = p2[0] - p1[0], p3[0] - p1[0]
g, h = p2[1] - p1[1], p3[1] - p1[1]

A00 = (e * d - f * c) / det
A01 = (f * a - e * b) / det
A10 = (g * d - h * c) / det
A11 = (h * a - g * b) / det

for nodeid, (gridx, gridy) in pos_map.items():
    dx, dy = gridx - g1[0], gridy - g1[1]
    real_pos[nodeid] = (p1[0] + A00 * dx + A01 * dy, p1[1] + A10 * dx + A11 * dy)

print(real_pos)
print(real_pos[2026])

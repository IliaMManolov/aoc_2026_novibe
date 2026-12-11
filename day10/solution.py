from collections import deque
from collections.abc import Iterable
from heapq import heappop, heappush

input_file = "input.txt"

labyrinths = []

with open(input_file) as f:
    lab = []
    for l in f:
        line = l.strip()
        if line == "":
            labyrinths.append(lab)
            lab = []
        else:
            lab.append([x for x in line])

    if len(lab) > 0:
        labyrinths.append(lab)

Pos = tuple[int, int]
Graph = dict[Pos, set[Pos]]
Lab = list[list[str]]


def lab_to_graph(lab: Lab) -> Graph:
    graph = {}

    for i, line in enumerate(lab):
        for j, ch in enumerate(line):
            if ch != "#":
                graph[(i, j)] = set()
                if i > 0 and lab[i - 1][j] != "#":
                    graph[(i, j)].add((i - 1, j))
                if i < len(lab) - 1 and lab[i + 1][j] != "#":
                    graph[(i, j)].add((i + 1, j))
                if j > 0 and line[j - 1] != "#":
                    graph[(i, j)].add((i, j - 1))
                if j < len(line) - 1 and line[j + 1] != "#":
                    graph[(i, j)].add((i, j + 1))

    return graph


def find_in_lab(lab: Lab, target_ch: str) -> list[Pos]:
    result = []
    for i, line in enumerate(lab):
        for j, ch in enumerate(line):
            if ch == target_ch:
                result.append((i, j))

    return result


def dijkstra_from(
    graph: Graph, origin: Pos
) -> tuple[dict[Pos, int], dict[Pos, Pos | None]]:
    prev: dict[Pos, Pos | None] = {}
    dist: dict[Pos, int] = {}
    queue = []

    INFINITY = len(graph) + 1  # Can't ever travel more than the entire graph

    for vertex in graph:
        prev[vertex] = None
        dist[vertex] = INFINITY
        heappush(queue, (INFINITY, vertex))

    dist[origin] = 0
    queue.append((0, origin))

    while len(queue) > 0:
        curr_dist, curr_v = heappop(queue)

        if curr_dist > dist[curr_v]:
            continue

        for next_v in graph[curr_v]:
            alt = dist[curr_v] + 1
            if alt < dist[next_v]:
                prev[next_v] = curr_v
                dist[next_v] = alt
                heappush(queue, (alt, next_v))

    return (dist, prev)


from collections.abc import Iterator


def allocations(
    robots: set[Pos], shelters: set[Pos], reachability: dict[Pos, set[Pos]]
) -> Iterator[dict[Pos, Pos]]:

    options = {r: reachability[r] & shelters for r in robots}

    ordered_robots = sorted(robots, key=lambda r: len(options[r]))

    def backtrack(
        i: int, remaining: set[Pos], reachability: dict[Pos, Pos]
    ) -> Iterator[dict[Pos, Pos]]:

        if i == len(ordered_robots):
            yield reachability.copy()
            return

        robot = ordered_robots[i]

        for shelter in options[robot] & remaining:
            reachability[robot] = shelter

            yield from backtrack(i + 1, remaining - {shelter}, reachability)

            del reachability[robot]

    yield from backtrack(0, shelters, {})


def solve_lab(lab: Lab) -> int:
    graph = lab_to_graph(lab)

    print("Done graphing")

    robots = find_in_lab(lab, "@")
    shelters = find_in_lab(lab, "S")

    print("Done finding")

    robot_dijkstras = {loc: dijkstra_from(graph, loc) for loc in robots}

    print("Done dijkstring")

    # essentially infinity
    best_solution = len(robots) * len(graph) + 1

    # for each robot find reachable shelters
    reachable_shelters = {
        r_loc: {
            s_loc for s_loc in shelters if robot_dijkstras[r_loc][0][s_loc] < len(graph)
        }
        for r_loc in robots
    }

    for alloc in allocations(set(robots), set(shelters), reachable_shelters):
        curr_total = 0
        for robot, shelter in alloc.items():
            curr_total += robot_dijkstras[robot][0][shelter]
        best_solution = min(best_solution, curr_total)

    print("Done perming")

    return best_solution


def graph2(lab: Lab, robots: Iterable[Pos]) -> list[tuple]:
    movements = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    result = []

    for movement in movements:

        def out_of_bounds(pos):
            return (
                pos[0] < 0 or pos[1] < 0 or pos[0] >= len(lab) or pos[1] >= len(lab[0])
            )

        potential_positions = tuple(
            [
                new_pos
                if not out_of_bounds(
                    new_pos := (
                        robot[0] + movement[0],
                        robot[1] + movement[1],
                    )
                )
                and lab[new_pos[0]][new_pos[1]] != "#"
                else robot
                for robot in robots
            ]
        )

        if (
            not any(out_of_bounds(x) for x in potential_positions)
            and potential_positions != robots
        ):
            result.append(potential_positions)

    return result


def shelter_distances(
    lab: Lab, shelters: tuple[Pos, ...]
) -> tuple[dict[Pos, int], ...]:
    """Compute shortest path distances from each shelter to reachable tiles."""
    graph = lab_to_graph(lab)
    all_distances = []

    for shelter in shelters:
        distances = {shelter: 0}
        queue = deque([shelter])

        while queue:
            current = queue.popleft()

            for neighbor in graph[current]:
                if neighbor not in distances:
                    distances[neighbor] = distances[current] + 1
                    queue.append(neighbor)

        all_distances.append(distances)

    return tuple(all_distances)


def heuristic(
    robots: tuple[Pos, ...],
    distances: tuple[dict[Pos, int], ...],
) -> int:
    """Lower bound on shared moves needed to reach the assigned shelters."""
    return max(
        (
            distance_map[robot]
            for robot, distance_map in zip(robots, distances, strict=True)
        ),
        default=0,
    )



def a_star(lab: Lab, init_state: tuple, target_state: tuple) -> int:
    distances = shelter_distances(lab, target_state)

    # A robot cannot reach its assigned shelter even on its own.
    if any(
        robot not in distance_map
        for robot, distance_map in zip(init_state, distances, strict=True)
    ):
        raise ValueError("A robot cannot reach its assigned shelter")

    queue = [(heuristic(init_state, distances), 0, init_state)]
    g_score = {init_state: 0}

    while queue:
        _, curr_dist, curr_state = heappop(queue)

        if curr_dist != g_score[curr_state]:
            continue

        if curr_state == target_state:
            return curr_dist

        for opt in graph2(lab, curr_state):
            dist = curr_dist + 1

            if opt not in g_score or dist < g_score[opt]:
                g_score[opt] = dist
                total = dist + heuristic(opt, distances)
                heappush(queue, (total, dist, opt))

    raise ValueError("Couldn't find a path")



def solve_lab2(lab: Lab) -> int:

    robots = tuple(find_in_lab(lab, "@"))
    shelters = tuple(find_in_lab(lab, "S"))

    print("Done finding")

    return a_star(lab, robots, shelters)


p1_answer = 1
for lab in labyrinths:
    curr = solve_lab(lab)
    print(f"Solved: {curr}")
    p1_answer *= curr
print(p1_answer)

p2_answer = 1
for lab in labyrinths:
    curr = solve_lab2(lab)
    print(f"Solved2: {curr}")
    p2_answer *= curr
print(p2_answer)

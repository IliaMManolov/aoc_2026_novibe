from collections import defaultdict
from dataclasses import dataclass
from fractions import Fraction


@dataclass(eq=False)
class Dependency:
    pass


@dataclass(eq=False)
class RelativeDependency(Dependency):
    other: str
    rel_position: tuple[int, int]


@dataclass(eq=False)
class MidPointDependency(Dependency):
    left: str
    mid: str
    right: str


pointLocation: dict[str, tuple[int | Fraction, int | Fraction]] = {}
pointDependencies: dict[str, set[Dependency]] = defaultdict(set)


def process_line(line: str) -> None:
    if len(line) <= 1:
        return

    words = line.split()
    name = words[0]

    if "at" in words:
        coords = (int(words[3].split(",")[0]), int(words[3].split(",")[1]))
        pointLocation[name] = coords

    elif "from" in words:
        coords = (int(words[2].split(",")[0]), int(words[2].split(",")[1]))
        other = words[4]
        pointDependencies[name].add(RelativeDependency(other, coords))
        pointDependencies[other].add(RelativeDependency(name, (-coords[0], -coords[1])))

    elif "between" in words:
        pointA = words[3]
        pointB = words[5]
        dep = MidPointDependency(pointA, name, pointB)
        pointDependencies[name].add(dep)
        pointDependencies[pointA].add(dep)
        pointDependencies[pointB].add(dep)


Vector = tuple[Fraction, Fraction]


def expand_known() -> None:

    @dataclass(frozen=True)
    class Edge:
        # target = scale * source + offset
        target: str
        scale: Fraction
        offset: Vector

    @dataclass(frozen=True)
    class RootExpression:
        # point = scale * root + offset
        root: str
        scale: Fraction
        offset: Vector

    graph: dict[str, list[Edge]] = {point: [] for point in pointDependencies}
    midpoints: set[MidPointDependency] = set()
    known: dict[str, Vector] = {
        point: (Fraction(x), Fraction(y)) for point, (x, y) in pointLocation.items()
    }
    one = Fraction(1)
    zero = Fraction(0)

    for point, dependencies in pointDependencies.items():
        for dep in dependencies:
            if isinstance(dep, RelativeDependency):
                offset_x, offset_y = dep.rel_position
                offset = (Fraction(-offset_x), Fraction(-offset_y))
                graph[point].append(Edge(dep.other, one, offset))
            elif isinstance(dep, MidPointDependency):
                midpoints.add(dep)

    while True:
        expressions: dict[str, RootExpression] = {}

        # Walk each component and express every point in terms of its root.
        for root in graph:
            if root in expressions:
                continue

            expressions[root] = RootExpression(root, one, (zero, zero))
            stack: list[str] = [root]
            members: list[str] = []
            anchor: Vector | None = None

            while stack:
                point = stack.pop()
                members.append(point)
                current = expressions[point]
                dx, dy = current.offset

                if point in known:
                    x, y = known[point]
                    anchor = ((x - dx) / current.scale, (y - dy) / current.scale)

                for edge in graph[point]:
                    ex, ey = edge.offset
                    scale = edge.scale * current.scale
                    x = edge.scale * dx + ex
                    y = edge.scale * dy + ey
                    previous = expressions.get(edge.target)

                    if previous is None:
                        expressions[edge.target] = RootExpression(root, scale, (x, y))
                        stack.append(edge.target)
                    elif scale != previous.scale:
                        # Two expressions for the same point can fix the root.
                        px, py = previous.offset
                        difference = scale - previous.scale
                        anchor = ((px - x) / difference, (py - y) / difference)

            if anchor is not None:
                rx, ry = anchor
                for point in members:
                    expression = expressions[point]
                    dx, dy = expression.offset
                    known[point] = (
                        expression.scale * rx + dx,
                        expression.scale * ry + dy,
                    )

        # known holds absolute positions. expressions covers every graph point.
        new_coordinates: dict[str, Vector] = {}
        added_edge = False

        for dep in midpoints:
            coefficients: defaultdict[str, Fraction] = defaultdict(Fraction)
            rhs_x = rhs_y = zero

            # Substitute into 2 * mid - left - right = 0.
            for point, weight in ((dep.mid, 2), (dep.left, -1), (dep.right, -1)):
                if point in known:
                    x, y = known[point]
                else:
                    expression = expressions[point]
                    coefficients[expression.root] += weight * expression.scale
                    x, y = expression.offset

                rhs_x -= weight * x
                rhs_y -= weight * y

            terms = [(root, c) for root, c in coefficients.items() if c]

            if len(terms) == 1:
                ((root, c),) = terms
                new_coordinates[root] = (rhs_x / c, rhs_y / c)
            elif len(terms) == 2:
                (a, c), (b, d) = terms
                # c*a + d*b = rhs, so a = scale*b + offset.
                scale = -d / c
                dx, dy = rhs_x / c, rhs_y / c
                graph[b].append(Edge(a, scale, (dx, dy)))
                graph[a].append(Edge(b, one / scale, (-dx / scale, -dy / scale)))
                added_edge = True

        if not new_coordinates and not added_edge:
            pointLocation.update(known)
            return

        known.update(new_coordinates)


input_file = "input.txt"


with open(input_file) as f:
    for line in f:
        process_line(line)

expand_known()

assert "SHOVEL" in pointLocation
print(pointLocation["SHOVEL"])

assert "X" in pointLocation
print(pointLocation["X"])

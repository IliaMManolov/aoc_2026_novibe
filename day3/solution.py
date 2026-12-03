def count_squares(grid: list[str]) -> int:
    result = 0
    for line_ind, line in enumerate(grid):
        for char_ind, char in enumerate(line):
            if char != '#':
                continue
            max_side = min(len(grid) - line_ind, len(line) - char_ind) - 1
            for s in range(1, max_side + 1):
                if (line[char_ind + s] == '#'
                        and grid[line_ind + s][char_ind] == '#'
                        and grid[line_ind + s][char_ind + s] == '#'):
                    result += 1
    return result


def count_rotated_squares(grid: list[str]) -> int:
    def is_hash(r: int, c: int) -> bool:
        return 0 <= r < len(grid) and 0 <= c < len(grid[r]) and grid[r][c] == '#'

    result = 0
    for r1, row1 in enumerate(grid):
        for c1 in range(len(row1)):
            if row1[c1] != '#':
                continue
            for r2 in range(r1, len(grid)):
                for c2 in range(c1 + 1, len(grid[r2])):
                    if grid[r2][c2] != '#':
                        continue
                    dx, dy = r2 - r1, c2 - c1
                    if is_hash(r1 + dy, c1 - dx) and is_hash(r2 + dy, c2 - dx):
                        result += 1
    return result

input_name = 'input.txt'

grid = []

with open(input_name) as f:
    grid = list(f)

p1_answer = count_squares(grid)
print(p1_answer)

p2_answer = count_rotated_squares(grid)
print(p2_answer)

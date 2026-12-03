def count_squares(grid: list[str]) -> int:
    result = 0

    for line_ind, line in enumerate(grid):
        for char_ind, char in enumerate(line):
            # Check if line_ind, char_ind can be a top-left corner
            if char != '#':
                continue

            # Get the vertical bound of any potential square
            vert_bound = len(grid) - line_ind
            # and the horizontal bound
            hor_bound = len(line) - char_ind
            # then use it to get the end point of the search for top-right
            total_bound = min(vert_bound, hor_bound)

            # Look for top-right corner
            for tr_ind, tr_char in list(enumerate(line[:char_ind + total_bound]))[char_ind+1:]:
                if tr_char != '#':
                    continue

                # get line index of bottom
                bottom_line_ind = line_ind + tr_ind - char_ind

                # Check the two other corners
                if grid[bottom_line_ind][char_ind] == '#' \
                    and grid[bottom_line_ind][tr_ind] == '#':
                    result += 1

    return result

# Idea: Obtain every pair of '#'s. Filter out those where the second element
# is not to the bottom-right (direction chosen arbitrarily) of the first one.
# Use these as the top-right edge of a potential square. Calculate the other
# two vertex locations and check if they complete a square
def count_rotated_squares(grid: list[str]) -> int:
    result = 0

    for line_ind, line in enumerate(grid):
        for char_ind, char in enumerate(line):
            if char != '#':
                continue
            for sec_line_ind, sec_line in list(enumerate(grid))[line_ind:]:
                for sec_char_ind, sec_char in list(enumerate(sec_line))[char_ind + 1:]:
                    if sec_char != '#':
                        continue

                    delta_x = sec_line_ind - line_ind
                    delta_y = sec_char_ind - char_ind

                    third_line_ind = line_ind + delta_y
                    third_char_ind = char_ind - delta_x

                    if third_line_ind >= len(grid) or third_char_ind < 0:
                        continue

                    if grid[third_line_ind][third_char_ind] != '#':
                        continue

                    fourth_line_ind = sec_line_ind + delta_y
                    fourth_char_ind = sec_char_ind - delta_x

                    if fourth_line_ind >= len(grid) or fourth_char_ind < 0:
                        continue

                    if grid[fourth_line_ind][fourth_char_ind] != '#':
                        continue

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

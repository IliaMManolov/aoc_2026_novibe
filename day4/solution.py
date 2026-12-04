
def check_possible(line: str, length: int) -> bool:
    pattern = line[:length]

    for ind, sym in enumerate(line):
        pattern_sym = pattern[ind%length]

        if sym == pattern_sym:
            continue

        if sym == '?':
            continue

        if pattern_sym == '?':
            pattern = pattern[:ind%length] + sym + pattern[ind%length + 1:]
            continue

        return False

    return True

def find_min_pattern(line: str) -> int:

    for length in range(1, len(line) + 1):
        if check_possible(line, length):
            return length

    return -1

input_filename = 'input.txt'

p1_answer = 0
p2_answer = 0

with open(input_filename) as f:
    total_lines = ''
    for line in f:
        p1_answer += find_min_pattern(line[:-1])
        total_lines = total_lines + line[:-1]
    p2_answer = find_min_pattern(total_lines)

print(p1_answer)
print(p2_answer)

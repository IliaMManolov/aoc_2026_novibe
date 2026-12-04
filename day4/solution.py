
def check_possible(line: str, length: int) -> bool:
    pattern: list = [None] * length          # one slot per residue class
    for i, sym in enumerate(line):
        if sym == '?':
            continue                   # ? imposes no constraint
        j = i % length
        if pattern[j] is None:
            pattern[j] = sym
        elif pattern[j] != sym:
            return False
    return True

def find_min_pattern(line: str) -> int:

    for length in range(1, len(line) + 1):
        if check_possible(line, length):
            return length

    assert False, "unreachable"

input_filename = 'input.txt'

p1_answer = 0
p2_answer = 0

with open(input_filename) as f:
    total_lines = ''
    for line in f:
        p1_answer += find_min_pattern(line.strip())
        total_lines = total_lines + line.strip()
    p2_answer = find_min_pattern(total_lines)

print(p1_answer)
print(p2_answer)

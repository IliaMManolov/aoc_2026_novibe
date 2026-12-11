from dataclasses import dataclass

input_file = 'input.txt'

def execute_line(acc: int, line: str) -> int:
    tokens = line.strip().split(' ')

    if '+' in tokens and \
        ('if' not in tokens or \
            ('<' in tokens and acc < int(tokens[-1])) or \
            ('>' in tokens and acc > int(tokens[-1]))
        ):
        acc += int(tokens[4])
    elif '-' in tokens and \
        ('if' not in tokens or \
            ('<' in tokens and acc < int(tokens[-1])) or \
            ('>' in tokens and acc > int(tokens[-1]))
        ):
        acc = int(tokens[2]) - acc

    return acc

with open(input_file) as f:
    lines = f.readlines()

p1_acc = 2026
for line in lines:
    p1_acc = execute_line(p1_acc, line)

print(p1_acc)

@dataclass
class Op:
    type: str # + or -
    other_num: int
    cond_type: str | None # < or > or None
    cond_num: int

def process_lines(lines: list[str]) -> list[Op]:
    result = []
    for line in lines:
        tokens = line.strip().split(' ')
        op = Op(
            type = ('+' if '+' in tokens else '-'),
            other_num = (int(tokens[4]) if '+' in tokens else int(tokens[2])),
            cond_type = ('<' if '<' in tokens else ('>' if '>' in tokens else None)),
            cond_num = (int(tokens[-1]) if '<' in tokens or '>' in tokens else -1)
        )
        result.append(op)
    return result

def rev_apply_op(acc: int, op: Op) -> set[int]:
    result = set()

    # calculate the prev number if the condition was met
    candidate = op.other_num - acc if op.type == '-' else acc - op.other_num

    # check if cond exists and candidate fulfills the condition, in which case add it to results
    if not op.cond_type or \
        (op.cond_type == '>' and candidate > op.cond_num) or \
        (op.cond_type == '<' and candidate < op.cond_num):
        result.add(candidate)

    # check if cond exists and curr value doesn't meet the condition
    if (op.cond_type == '>' and acc <= op.cond_num) or \
        (op.cond_type == '<' and acc >= op.cond_num):
        result.add(acc)

    return result

def rev_apply_base_op(acc: int, op: Op) -> int:
    return op.other_num - acc if op.type == '-' else acc - op.other_num

def merge_found(found: list[tuple[int, int]]) -> list[tuple[int, int]]:
    result = []

    for left, right in sorted(found):
        if result and left <= result[-1][1] + 1:
            result[-1] = (result[-1][0], max(result[-1][1], right))
        else:
            result.append((left, right))

    return result

curr_ranges = [(2026, 2026)]
ops = process_lines(lines)

bound = 10 ** 30

for idx, op in enumerate(ops[::-1]):
    low_bound, high_bound = -bound, bound

    if op.cond_type == "<":
        high_bound = op.cond_num - 1
    elif op.cond_type == ">":
        low_bound = op.cond_num + 1

    found = []
    for (left, right) in curr_ranges:
        a = rev_apply_base_op(left, op)
        b = rev_apply_base_op(right, op)
        new_left, new_right = min(a, b), max(a, b)

        if max(low_bound, new_left) <= min(high_bound, new_right):
            found.append((max(low_bound, new_left), min(high_bound, new_right)))

        if op.cond_type == '<' and max(left, op.cond_num) <= right:
            found.append((max(left, op.cond_num), right))

        elif op.cond_type == '>' and left <= min(right, op.cond_num):
            found.append((left, min(right, op.cond_num)))

    curr_ranges = merge_found(found)
    print(f'Done with line {idx}')

p2_answer = 0
for left, right in curr_ranges:
    p2_answer += right - left + 1

print(p2_answer)

import math

input_file = 'input.txt'

with open(input_file) as f:
    seed = f.readline().split()[1]
    password_start = int(f.readline().split()[2])
    password_length = int(f.readline().split()[2])

password_start += 100000000000000

def get_char(id: int):
    # if not a copy return straight
    if id < len(seed):
        return seed[id]

    # index of character in the "copies"
    c_idx = id - len(seed)

    # Find which "copy group" the character belongs to
    n = math.floor(((8*c_idx + 1) ** 0.5 - 1) / 2)

    # Find what's the index of the first character of the copy group
    first_of_group_idx = int(n * (n+1) / 2)

    # Find what's the index inside the group of the character we care about
    delta = c_idx - first_of_group_idx

    # observation is that every copy group has the form
    # 2n, 2n-1, 2n-2, 2n-3, ..., n+1, n (inclusive)
    # where these values represent the index of where the characters were copied from
    # so obtain that for our character
    source_idx = 2 * n - delta

    # and look for it there
    return get_char(source_idx)


for i in range(password_start, password_start + password_length):
    print(get_char(i - 1), end='')
print()

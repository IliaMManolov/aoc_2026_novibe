# idea: keep a map from the ids to their frequencies
# Then do a scan into a sorted array for the top N frequencies

# reqorked idea: utilise Counter.most_common which uses a heap internally
# also use an iterator instead of reading the full list

from collections import Counter

with open('input.txt') as f:
    freqs = Counter(int(line.strip()) for line in f)

top3 = freqs.most_common(3)
bottom3 = freqs.most_common()[-3:]


print(top3[0][0] * top3[1][0] * top3[2][0])
print(bottom3[0][0] * bottom3[1][0] * bottom3[2][0])

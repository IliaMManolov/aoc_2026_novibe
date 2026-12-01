# idea: keep a map from the ids to their frequencies
# Also keep a map for the top N frequencies
# Keep both in sync s.t. at the end we don't have to do
# a full scan to get the results

with open('input.txt') as f:
    numbers = [int(line.strip()) for line in f]

number_freqs: dict[int, int] = {}

for number in numbers:
    if number not in number_freqs:
        number_freqs[number] = 1
    else:
        number_freqs[number] += 1

top3 = []
bottom3 = []

for (number, freq) in number_freqs.items():
    if len(top3) < 3:
        top3.append((number, freq))
        bottom3.append((number, freq))
    else:
        if top3[-1][1] < freq:
            top3[2] = (number, freq)
        if bottom3[-1][1] > freq:
            bottom3[2] = (number, freq)
    top3.sort(key=lambda x: x[1], reverse=True)
    bottom3.sort(key=lambda x: x[1])

print(top3[0][0] * top3[1][0] * top3[2][0])
print(bottom3[0][0] * bottom3[1][0] * bottom3[2][0])


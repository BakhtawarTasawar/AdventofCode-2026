from collections import Counter
from math import prod

# Read puzzle input
with open("input.txt", "r") as file:
    ids = list(map(int, file.read().split()))

# Count the frequency of each ID
frequencies = Counter(ids)

# Find the three most frequent IDs
top_three = frequencies.most_common(3)

# Multiply their IDs
answer = prod(id for id, frequency in top_three)

print(answer)
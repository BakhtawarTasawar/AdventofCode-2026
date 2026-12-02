from collections import Counter
from math import prod

# Read puzzle input
with open("input.txt", "r") as file:
    ids = list(map(int, file.read().split()))

# Count the frequency of each ID
frequencies = Counter(ids)

# Find the three least frequent IDs
least_three = frequencies.most_common()[-3:]

# Multiply their IDs
answer = prod(id for id, frequency in least_three)

print(answer)
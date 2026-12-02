with open("input.txt") as f:
    program = f.read().strip()

position = {"r": 0, "o": 1, "y": 2, "g": 3, "b": 4, "v": 5}

def total_distance(program):
    current = 0                      # robot starts on red
    total = 0
    for letter in program:
        target = position[letter]
        distance = (target - current) % 6   # steps forward around the circle
        if distance == 0:                   # already on that color: go a full lap
            distance = 6
        total += distance
        current = target
    return total

print(total_distance(program))
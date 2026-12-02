from collections import Counter

position = {"r": 0, "o": 1, "y": 2, "g": 3, "b": 4, "v": 5}

def distance(current, target):
    d = (target - current) % 6
    if d == 0:          # same color: the robot goes a full lap
        d = 6
    return d

def best_total(program):
    left = Counter(program)      # how many of each color are still unused
    current = 0                  # robot starts on red
    total = 0

    while sum(left.values()) > 0:
        # among colors that still have instructions left,
        # pick the one that makes the robot travel the furthest
        best_color = None
        best_dist = 0
        for color in left:
            if left[color] > 0:
                d = distance(current, position[color])
                if d > best_dist:
                    best_dist = d
                    best_color = color

        total += best_dist
        left[best_color] -= 1
        current = position[best_color]

    return total

# 1) Test on the puzzle examples first
print(best_total("rybryb"))                
print(best_total("vrvbvg"))                
print(best_total("groovyyoyo"))           
print(best_total("roygbvroygbvroygbv"))    
# 2) Then your real input
with open("input.txt") as f:
    program = f.read().strip()

print("Length:", len(program))             
print("Colors found:", sorted(set(program)))   
print("Answer:", best_total(program))
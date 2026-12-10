edges = []


while True:
    direction = input(f"edge {len(edges)} from to: ")
    if direction == "x":
        break
    edges.append(direction.split(" "))


with open("temp.txt", "w") as f:
    for i,d in enumerate(edges):
        f.write("edge[\n")
        f.write(f"\tsource {d[0]}\n")
        f.write(f"\ttarget {d[1]}\n")
        f.write("]\n")
    f.close()
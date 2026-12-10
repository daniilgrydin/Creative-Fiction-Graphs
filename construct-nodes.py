nodes = []

while True:
    label = input(f"node {len(nodes)} label: ")
    if label == "x":
        break
    nodes.append(label)

with open("temp.txt", "w") as f:
    for i,l in enumerate(nodes):
        f.write("node[\n")
        f.write(f"\tid {i}\n")
        f.write(f"\tlabel \"{l}\"\n")
        f.write("]\n")
    f.close()
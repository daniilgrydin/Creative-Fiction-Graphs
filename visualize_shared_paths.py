import csv
import networkx as nx
import matplotlib.pyplot as plt
from itertools import combinations


CSV_FILE = "shared_paths.csv"
OUTPUT_FILE = "shared_subgraphs.png"

works = [
    "breathing-stone.gml",
    "clock-bee-guy.gml",
    "eldritch-form.gml",
    "lenore.gml",
    "lighthouse.gml",
    "underground-bus.gml",
]

# Pairwise statistics
pair_stats = {}

with open(CSV_FILE, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)

    for row in reader:
        number_of_nodes = int(row["number_of_nodes"])

        # Longer paths contribute more.
        contribution = number_of_nodes - 1

        graph_files = [
            name.strip()
            for name in row["graph_files"].split(";")
        ]

        # Every pair of works sharing this path receives a contribution.
        for work_a, work_b in combinations(sorted(graph_files), 2):
            pair = (work_a, work_b)

            if pair not in pair_stats:
                pair_stats[pair] = {
                    "shared_paths": 0,
                    "weight": 0,
                }

            pair_stats[pair]["shared_paths"] += 1
            pair_stats[pair]["weight"] += contribution


# Build graph
G = nx.Graph()
G.add_nodes_from(works)

for (work_a, work_b), stats in pair_stats.items():
    G.add_edge(
        work_a,
        work_b,
        shared_paths=stats["shared_paths"],
        weight=stats["weight"],
    )


# Print pairwise statistics
print("\nPAIRWISE SHARED SUBGRAPHS")
print("-" * 65)

for a, b, data in sorted(
    G.edges(data=True),
    key=lambda x: x[2]["weight"],
    reverse=True,
):
    print(
        f"{a.replace('.gml', '')} -- "
        f"{b.replace('.gml', '')}: "
        f"{data['shared_paths']} paths, "
        f"weight {data['weight']}"
    )


import numpy as np

# One shell containing all works
rng = np.random.default_rng(42)

n = len(G.nodes())
angles = np.linspace(0, 2 * np.pi, n, endpoint=False)

# Randomly offset each node's angle
angles += rng.uniform(-0.2, 0.2, n)

pos = {
    node: np.array([
        2.5 * np.cos(angle),
        2.5 * np.sin(angle)
    ])
    for node, angle in zip(G.nodes(), angles)
}

plt.figure(figsize=(16, 16))

# Keep the rest of your existing drawing code unchanged.

weights = [G[u][v]["weight"] for u, v in G.edges()]
max_weight = max(weights, default=1)

edge_widths = [
    0.8 + 5 * weight / max_weight
    for weight in weights
]

node_colors = [
    "green" if node in ["clock-bee-guy.gml", "lenore.gml",
                        "lighthouse.gml"]
    else "purple"
    for node in G.nodes()
]

nx.draw_networkx_nodes(G, pos, node_size=3000, node_color=node_colors)

nx.draw_networkx_labels(
    G,
    pos,
    labels={
        node: node.replace(".gml", "").replace("-", "\n")
        for node in G.nodes()
    },
    font_size=16,
    font_weight="bold",
)

nx.draw_networkx_edges(
    G,
    pos,
    width=edge_widths,
    alpha=0.45,
)

nx.draw_networkx_edge_labels(
    G,
    pos,
    edge_labels={
        (u, v): f"{d['shared_paths']}"
        for u, v, d in G.edges(data=True)
    },
    font_size=16,
    rotate=False,
    label_pos=0.2,
)

plt.title(
    f"Shared Path Patterns — Circular Layout",
    fontsize=15,
)

plt.axis("off")
plt.tight_layout()
plt.savefig(OUTPUT_FILE, dpi=300, bbox_inches="tight")
plt.show()
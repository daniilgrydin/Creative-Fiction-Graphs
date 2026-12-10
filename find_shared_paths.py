import networkx as nx
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import os
import csv


GRAPH_FILES = [
    "graphs/breathing-stone.gml",
    "graphs/clock-bee-guy.gml",
    "graphs/eldritch-form.gml",
    "graphs/lenore.gml",
    "graphs/lighthouse.gml",
    "graphs/underground-bus.gml",
]

MIN_PATH_NODES = 2
MAX_PATH_NODES = None  # Set to an integer to limit path length.


def canonical_path(labels, directions):
    """
    Treat a path and its reverse as the same pattern.

    '>' means the edge points in the traversal direction.
    '<' means the edge points against the traversal direction.
    """
    forward = (tuple(labels), tuple(directions))

    reverse_labels = tuple(reversed(labels))
    reverse_directions = tuple(
        ">" if d == "<" else "<"
        for d in reversed(directions)
    )

    reverse = (reverse_labels, reverse_directions)

    return min(forward, reverse)


def get_node_label(G, node):
    return str(G.nodes[node].get("label", node))


def enumerate_paths(G):
    """
    Enumerate all simple paths of at least MIN_PATH_NODES nodes.
    Paths may traverse edges in either direction.
    """
    patterns = set()

    def dfs(current, visited, labels, directions):
        if len(visited) >= MIN_PATH_NODES:
            patterns.add(canonical_path(labels, directions))

        if MAX_PATH_NODES is not None:
            if len(visited) >= MAX_PATH_NODES:
                return

        # Treat the graph as undirected for path traversal,
        # while recording the original direction of each edge.
        neighbors = set(G.successors(current))
        neighbors.update(G.predecessors(current))

        for neighbor in neighbors:
            if neighbor in visited:
                continue

            # Determine which direction(s) the edge exists.
            possible_directions = []

            if G.has_edge(current, neighbor):
                possible_directions.append(">")

            if G.has_edge(neighbor, current):
                possible_directions.append("<")

            for direction in possible_directions:
                dfs(
                    neighbor,
                    visited | {neighbor},
                    labels + [get_node_label(G, neighbor)],
                    directions + [direction],
                )

    for start in G.nodes():
        dfs(
            start,
            {start},
            [get_node_label(G, start)],
            [],
        )

    return patterns


def process_graph(filepath):
    filepath = Path(filepath)

    print(f"Processing {filepath.name}...", flush=True)

    # label=None preserves GML node IDs and stores labels as attributes.
    G = nx.read_gml(filepath, label=None)

    patterns = enumerate_paths(G)

    print(
        f"Finished {filepath.name}: {len(patterns)} unique paths",
        flush=True,
    )

    return filepath.name, patterns


def format_path(pattern):
    labels, directions = pattern

    result = labels[0]

    for direction, label in zip(directions, labels[1:]):
        arrow = "→" if direction == ">" else "←"
        result += f" {arrow} {label}"

    return result


def main():
    graph_files = [
        filepath for filepath in GRAPH_FILES
        if Path(filepath).exists()
    ]

    if len(graph_files) < 2:
        raise ValueError("At least two GML files must be available.")

    results = {}

    workers = min(len(graph_files), os.cpu_count() or 1)

    with ProcessPoolExecutor(max_workers=workers) as executor:
        for filename, patterns in executor.map(
            process_graph, graph_files
        ):
            results[filename] = patterns

    # Collect the graph files in which each pattern occurs.
    occurrences = {}

    for filename, patterns in results.items():
        for pattern in patterns:
            occurrences.setdefault(pattern, []).append(filename)

    # Keep only patterns occurring in at least two distinct graphs.
    shared = [
        (pattern, filenames)
        for pattern, filenames in occurrences.items()
        if len(filenames) >= 2
    ]

    shared.sort(
        key=lambda item: (
            len(item[0][0]),
            item[0][0],
            item[0][1],
        )
    )

    print("\n--------------------------------")
    print(f"Shared path patterns: {len(shared)}")
    print("--------------------------------\n")

    for pattern, filenames in shared:
        print(format_path(pattern))
        print("  Found in:", ", ".join(sorted(filenames)))
        print()

    # Save results to CSV.
    with open("shared_paths.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)

        writer.writerow([
            "path",
            "number_of_nodes",
            "number_of_graphs",
            "graph_files",
        ])

        for pattern, filenames in shared:
            writer.writerow([
                format_path(pattern),
                len(pattern[0]),
                len(filenames),
                "; ".join(sorted(filenames)),
            ])

    print("Results saved to shared_paths.csv")


if __name__ == "__main__":
    main()
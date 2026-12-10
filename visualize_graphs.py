
import networkx as nx
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.font_manager import FontProperties
from matplotlib.patches import FancyArrowPatch
import matplotlib.cm as cm

# --------------------------------------------------
# CONFIGURATION
# --------------------------------------------------

GML_FILE = "graphs/lenore.gml"

# Change this to wherever you downloaded the font.
FONT_FILE = r"nishiki-teki-lili.ttf"

FIGURE_SIZE = (22, 16)
NODE_SIZE = 1500
GLYPH_SIZE = 23
ANNOTATION_SIZE = 8

# --------------------------------------------------
# LOAD GRAPH
# --------------------------------------------------

G = nx.read_gml(GML_FILE, label=None)

# Get the graph label from the GML metadata.
GRAPH_LABEL = G.graph.get("label", "Untitled Graph")

# Create a filename-safe version of the label.
GRAPH_FILENAME = "".join(
    c if c.isalnum() or c in ("-", "_") else "-"
    for c in GRAPH_LABEL.lower()
).strip("-")

# Delete nodes whose original label is "-"
remove_nodes = [
    node for node, data in G.nodes(data=True)
    if data.get("label") == "-"
]

G.remove_nodes_from(remove_nodes)

print(f"Removed {len(remove_nodes)} unwanted nodes")
print(f"Graph contains {G.number_of_nodes()} nodes")
print(f"Graph contains {G.number_of_edges()} edges")

# Original toki pona labels
labels = {
    node: data.get("label", str(node))
    for node, data in G.nodes(data=True)
}

# --------------------------------------------------
# LOAD SITELEN PONA FONT
# --------------------------------------------------

font_manager.fontManager.addfont(FONT_FILE)

sitelen_font = FontProperties(fname=FONT_FILE)

# --------------------------------------------------
# COMMUNITY DETECTION
# --------------------------------------------------

# Use an undirected copy for layout and community detection.
U = G.to_undirected()

communities = list(
    nx.community.greedy_modularity_communities(U)
)

community_of = {}

for i, community in enumerate(communities):
    for node in community:
        community_of[node] = i

# Assign a color to each community.
cmap = plt.colormaps["tab20"].resampled(max(len(communities), 1))
node_colors = [
    cmap(community_of[node])
    for node in G.nodes()
]

# --------------------------------------------------
# GRAPH LAYOUT
# --------------------------------------------------

pos = nx.spring_layout(
    U,
    k=2.2,
    iterations=500,
    seed=42,
    weight=None
)

# --------------------------------------------------
# DRAW GRAPH
# --------------------------------------------------

fig, ax = plt.subplots(figsize=FIGURE_SIZE)

# Draw directed, curved edges.
nx.draw_networkx_edges(
    G,
    pos,
    ax=ax,
    edge_color="#777777",
    alpha=0.45,
    width=1.3,
    arrows=True,
    arrowstyle="-|>",
    arrowsize=17,
    connectionstyle="arc3,rad=0.12",
    min_source_margin=18,
    min_target_margin=20
)

# Draw colored nodes.
nx.draw_networkx_nodes(
    G,
    pos,
    ax=ax,
    node_color=node_colors,
    node_size=NODE_SIZE,
    edgecolors="#333333",
    linewidths=1.2,
    alpha=0.95
)

# --------------------------------------------------
# SITELEN PONA GLYPHS + LATIN ANNOTATIONS
# --------------------------------------------------

for node, (x, y) in pos.items():

    word = labels[node]

    # Sitelen pona glyph.
    glyph = ax.text(
        x,
        y + 0.015,
        word,
        fontproperties=sitelen_font,
        fontsize=GLYPH_SIZE,
        ha="center",
        va="center",
        color="#222222",
        zorder=5
    )

    # Enable OpenType ligatures.
    glyph.set_fontfeatures(["liga"])

    # Latin-script annotation and unique node ID.
    ax.annotate(
        f"{word} · #{node}",
        xy=(x, y),
        xytext=(0, -25),
        textcoords="offset points",
        ha="center",
        va="top",
        fontsize=ANNOTATION_SIZE,
        color="#333333",
        zorder=6
    )

# --------------------------------------------------
# FINISH
# --------------------------------------------------

ax.set_title(
    f"{GRAPH_LABEL}\n"
    "sitelen pona character network",
    fontsize=20,
    pad=25
)

ax.axis("off")
fig.tight_layout()

plt.savefig(
    f"{GRAPH_FILENAME}.png",
    dpi=300,
    bbox_inches="tight",
    facecolor="white"
)

plt.show()

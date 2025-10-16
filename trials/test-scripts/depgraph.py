import json
import matplotlib.pyplot as plt

# Attempt to import networkx for graph construction & layout
try:
    import networkx as nx
except ModuleNotFoundError as e:
    raise RuntimeError(
        "The 'networkx' package is required for plotting the dependency graph but is "
        "not available in this environment."
    ) from e

# Load the dependency data from the uploaded JSON file
json_path = "dependencygraph.json"
with open(json_path, "r") as f:
    deps = json.load(f)

# Build a directed graph where an edge points from a package to each of its direct dependencies
G = nx.DiGraph()
for pkg, pkg_deps in deps.items():
    for dep in pkg_deps:
        if dep and dep != "None":
            G.add_edge(pkg, dep)

# Generate layout (spring layout provides an aesthetically‑pleasing force‑directed placement)
pos = nx.spring_layout(G, k=0.15, seed=42)

# Plot
plt.figure(figsize=(24, 24))
nx.draw_networkx_nodes(G, pos, node_size=20)  # small nodes to reduce visual clutter
nx.draw_networkx_edges(G, pos, arrows=False, width=0.3)
plt.title("Package Dependency Graph", fontsize=18)
plt.axis("off")
plt.tight_layout()
plt.show()

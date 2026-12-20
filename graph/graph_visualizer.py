import os
import tempfile

import networkx as nx
from pyvis.network import Network


# --------------------------------------------------
# CREATE INTERACTIVE DEPENDENCY GRAPH
# --------------------------------------------------

def create_dependency_visualization(graph):

    if graph.number_of_nodes() == 0:
        return None

    network = Network(
        height="600px",
        width="100%",
        directed=True,
        bgcolor="#111827",
        font_color="white"
    )

    network.barnes_hut(
        gravity=-30000,
        central_gravity=0.3,
        spring_length=150,
        spring_strength=0.05,
        damping=0.09
    )

    # Add nodes

    for node in graph.nodes:

        dependency_count = graph.out_degree(node)
        dependent_count = graph.in_degree(node)

        network.add_node(
            node,
            label=os.path.basename(node),
            title=(
                f"File: {node}\n"
                f"Dependencies: {dependency_count}\n"
                f"Dependents: {dependent_count}"
            ),
            color="#2563EB",
            size=25
        )

    # Add directed edges

    for source, target in graph.edges:

        network.add_edge(
            source,
            target,
            title=f"{source} depends on {target}",
            arrows="to",
            color="#94A3B8"
        )

    # Save visualization to temporary HTML

    temporary_file = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".html"
    )

    temporary_file.close()

    network.save_graph(temporary_file.name)

    return temporary_file.name
"""Generate and inspect synthetic networks for InfoDiff."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.graphs.synthetic import (
    directed_graph_diagnostics,
    generate_barabasi_albert_topology,
    generate_erdos_renyi_digraph,
    to_bidirectional_flow_graph,
    top_out_degree_nodes,
)


def describe(name, graph):
    print(f"\n{name}")
    for key, value in directed_graph_diagnostics(graph).items():
        print(f"{key:16s}: {value}")
    print("Top 5 by out-degree:", top_out_degree_nodes(graph, k=5))


def main():
    # Random directed network: every possible directed edge is sampled
    # independently with probability p.
    er_graph = generate_erdos_renyi_digraph(n=100, p=0.03, seed=42)
    describe("Erdos-Renyi directed network", er_graph)

    # Preferential-attachment topology is undirected in NetworkX.
    ba_topology = generate_barabasi_albert_topology(n=100, m=2, seed=42)

    # This explicit conversion allows information to flow in both directions.
    # Use it only when reciprocal flow is a valid modelling assumption.
    ba_flow_graph = to_bidirectional_flow_graph(ba_topology)
    describe("Barabasi-Albert topology converted to bidirectional flow", ba_flow_graph)


if __name__ == "__main__":
    main()

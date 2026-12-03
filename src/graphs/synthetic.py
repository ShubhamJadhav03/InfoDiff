"""Synthetic graph generators and inspection helpers for InfoDiff.

Synthetic graphs are useful for developing and testing graph-processing code.
They are not substitutes for real-world cascade datasets during final evaluation.
"""

from __future__ import annotations

from math import isfinite
from typing import Hashable

import networkx as nx


Node = Hashable


def generate_erdos_renyi_digraph(
    n: int,
    p: float,
    seed: int | None = None,
) -> nx.DiGraph:
    """Generate a directed Erdos-Renyi random graph.

    Each possible ordered pair of *different* nodes is considered independently
    and included as an edge with probability ``p``. The returned nodes are
    integers from 0 to n - 1.

    In a directed graph, u -> v and v -> u are separate possible edges.
    """
    if not isinstance(n, int) or isinstance(n, bool) or n < 0:
        raise ValueError("n must be a non-negative integer")
    if not isinstance(p, (int, float)) or isinstance(p, bool):
        raise ValueError("p must be a number between 0 and 1")
    if not isfinite(float(p)) or not 0 <= p <= 1:
        raise ValueError("p must be a finite number between 0 and 1")

    #The Erdős–Rényi model refers to two closely related random graph models used to generate and study random networks
    graph = nx.erdos_renyi_graph(n=n, p=float(p), directed=True, seed=seed)
    graph.graph["generator"] = "erdos_renyi_directed"
    graph.graph["seed"] = seed
    graph.graph["edge_probability"] = float(p)
    return graph

#Erdős–Rényi: test diffusion in randomly connected networks.
#Barabási–Albert: test diffusion in networks containing highly connected hubs.
#lets us investigate an interesting InfoDiff question:
#Does information spread differently in random networks compared with hub-dominated networks?

def generate_barabasi_albert_topology(
    n: int,
    m: int,
    seed: int | None = None,
) -> nx.Graph:
    """Generate an undirected Barabasi-Albert preferential-attachment graph.

    Each new node attaches to ``m`` existing nodes. Existing nodes with higher
    degree are more likely to receive new connections, producing hub-like
    topology. NetworkX returns an *undirected* graph from this generator.
    """
    if not isinstance(n, int) or isinstance(n, bool) or n < 2:
        raise ValueError("n must be an integer greater than or equal to 2")
    if not isinstance(m, int) or isinstance(m, bool) or not 1 <= m < n:
        raise ValueError("m must be an integer satisfying 1 <= m < n")

    graph = nx.barabasi_albert_graph(n=n, m=m, seed=seed)
    graph.graph["generator"] = "barabasi_albert_undirected"
    graph.graph["seed"] = seed
    graph.graph["attachment_parameter"] = m
    return graph


def to_bidirectional_flow_graph(topology: nx.Graph) -> nx.DiGraph:
    """Convert an undirected topology into a reciprocal directed flow graph.

    Every undirected edge {u, v} becomes both u -> v and v -> u. This is an
    explicit modelling assumption: information is allowed to flow both ways.
    Do not use this conversion for real data unless that assumption matches
    the dataset's semantics.
    """
    if not isinstance(topology, nx.Graph) or topology.is_directed():
        raise TypeError("topology must be an undirected NetworkX Graph")

    flow_graph = nx.DiGraph()
    flow_graph.graph.update(topology.graph)
    flow_graph.graph["edge_direction_policy"] = "bidirectional"
    flow_graph.add_nodes_from(topology.nodes(data=True))

    for source, target, attributes in topology.edges(data=True):
        flow_graph.add_edge(source, target, **attributes)
        flow_graph.add_edge(target, source, **attributes)

    return flow_graph


def top_out_degree_nodes(
    graph: nx.DiGraph,
    k: int = 5,
) -> list[tuple[Node, int]]:
    """Return up to k nodes ranked by outgoing degree, highest first."""
    if not isinstance(graph, nx.DiGraph):
        raise TypeError("graph must be a directed NetworkX graph")
    if not isinstance(k, int) or isinstance(k, bool) or k < 0:
        raise ValueError("k must be a non-negative integer")

    return sorted(graph.out_degree(), key=lambda item: item[1], reverse=True)[:k]


def directed_graph_diagnostics(graph: nx.DiGraph) -> dict[str, int | float]:
    """Return a small set of structural diagnostics for a directed graph."""
    if not isinstance(graph, nx.DiGraph):
        raise TypeError("graph must be a directed NetworkX graph")

    return {
        "nodes": graph.number_of_nodes(),
        "edges": graph.number_of_edges(),
        "density": nx.density(graph),
        "isolated_nodes": len(list(nx.isolates(graph))),
    }

"""Utilities for building InfoDiff information-flow graphs."""

from collections.abc import Iterable
import networkx as nx


def build_information_flow_graph(
    users: Iterable[str],
    edges: Iterable[tuple[str, str]],
) -> nx.DiGraph:
    """Build a directed graph where source -> target means information can flow.

    All users must be declared in ``users``. This explicit check catches misspelled
    IDs instead of letting NetworkX silently create unintended nodes from edges.
    """
    user_list = list(users)

    if len(user_list) != len(set(user_list)):
        raise ValueError("users contains duplicate IDs")

    graph = nx.DiGraph()
    graph.add_nodes_from(user_list)
    known_users = set(user_list)

    for source, target in edges:
        if source not in known_users:
            raise ValueError(f"Unknown source user: {source!r}")
        if target not in known_users:
            raise ValueError(f"Unknown target user: {target!r}")
        graph.add_edge(source, target)

    return graph

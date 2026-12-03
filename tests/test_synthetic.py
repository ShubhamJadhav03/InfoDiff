import networkx as nx
import pytest

from src.graphs.synthetic import (
    directed_graph_diagnostics,
    generate_barabasi_albert_topology,
    generate_erdos_renyi_digraph,
    to_bidirectional_flow_graph,
    top_out_degree_nodes,
)


def test_erdos_renyi_graph_is_directed_and_reproducible():
    first = generate_erdos_renyi_digraph(n=20, p=0.2, seed=7)
    second = generate_erdos_renyi_digraph(n=20, p=0.2, seed=7)

    assert isinstance(first, nx.DiGraph)
    assert first.number_of_nodes() == 20
    assert set(first.edges()) == set(second.edges())


def test_erdos_renyi_probability_boundaries():
    empty = generate_erdos_renyi_digraph(n=5, p=0, seed=1)
    complete = generate_erdos_renyi_digraph(n=5, p=1, seed=1)

    assert empty.number_of_edges() == 0
    assert complete.number_of_edges() == 5 * 4


@pytest.mark.parametrize("p", [-0.1, 1.1, float("nan"), float("inf")])
def test_erdos_renyi_rejects_invalid_probability(p):
    with pytest.raises(ValueError):
        generate_erdos_renyi_digraph(n=10, p=p)


def test_barabasi_albert_generator_returns_undirected_topology():
    graph = generate_barabasi_albert_topology(n=30, m=2, seed=5)

    assert isinstance(graph, nx.Graph)
    assert not graph.is_directed()
    assert graph.number_of_nodes() == 30


def test_barabasi_albert_rejects_invalid_parameters():
    with pytest.raises(ValueError):
        generate_barabasi_albert_topology(n=10, m=10)


def test_conversion_creates_two_directed_edges_per_undirected_edge():
    topology = nx.Graph()
    topology.add_nodes_from(["alice", "bob", "carol"])
    topology.add_edge("alice", "bob", strength=4)
    topology.add_edge("bob", "carol", strength=2)

    flow = to_bidirectional_flow_graph(topology)

    assert flow.is_directed()
    assert flow.number_of_nodes() == 3
    assert flow.number_of_edges() == 4
    assert flow.has_edge("alice", "bob")
    assert flow.has_edge("bob", "alice")
    assert flow.edges["alice", "bob"]["strength"] == 4
    assert flow.edges["bob", "alice"]["strength"] == 4


def test_conversion_preserves_isolated_nodes():
    topology = nx.Graph()
    topology.add_nodes_from(["alice", "isolated"])
    flow = to_bidirectional_flow_graph(topology)

    assert "isolated" in flow
    assert flow.degree("isolated") == 0


def test_conversion_rejects_directed_input():
    with pytest.raises(TypeError):
        to_bidirectional_flow_graph(nx.DiGraph())


def test_top_out_degree_nodes_and_diagnostics():
    graph = nx.DiGraph()
    graph.add_edges_from([("alice", "bob"), ("alice", "carol"), ("bob", "carol")])
    graph.add_node("isolated")

    assert top_out_degree_nodes(graph, k=1) == [("alice", 2)]
    diagnostics = directed_graph_diagnostics(graph)
    assert diagnostics["nodes"] == 4
    assert diagnostics["edges"] == 3
    assert diagnostics["isolated_nodes"] == 1


def test_top_out_degree_nodes_rejects_invalid_k():
    with pytest.raises(ValueError):
        top_out_degree_nodes(nx.DiGraph(), k=-1)

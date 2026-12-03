import pytest

from src.graphs.network import build_information_flow_graph


def test_builds_directed_graph_with_declared_users_and_edges():
    graph = build_information_flow_graph(
        users=["alice", "bob", "carol"],
        edges=[("alice", "bob"), ("bob", "carol")],
    )

    assert graph.is_directed()
    assert graph.number_of_nodes() == 3
    assert graph.number_of_edges() == 2
    assert graph.has_edge("alice", "bob")
    assert not graph.has_edge("bob", "alice")


def test_preserves_isolated_users():
    graph = build_information_flow_graph(
        users=["alice", "bob", "isolated"],
        edges=[("alice", "bob")],
    )

    assert "isolated" in graph
    assert graph.degree("isolated") == 0


def test_rejects_unknown_user_in_edge():
    with pytest.raises(ValueError, match="Unknown target user"):
        build_information_flow_graph(
            users=["alice", "bob"],
            edges=[("alice", "bbo")],
        )


def test_rejects_duplicate_user_ids():
    with pytest.raises(ValueError, match="duplicate"):
        build_information_flow_graph(
            users=["alice", "alice"],
            edges=[],
        )

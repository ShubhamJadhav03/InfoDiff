"""Milestone 1: build and inspect a small information-flow network."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.graphs.network import build_information_flow_graph

users = ["alice", "bob", "charlie", "diana", "erin", "frank"]

# Convention: (source, target) means source can pass information to target.
edges = [
    ("alice", "bob"),
    ("alice", "charlie"),
    ("bob", "diana"),
    ("charlie", "diana"),
    ("diana", "erin"),
    ("bob", "erin"),
    ("erin", "alice"),  
]

graph = build_information_flow_graph(users, edges)

print("Graph type:", type(graph).__name__)
print("Number of users:", graph.number_of_nodes())
print("Number of directed relationships:", graph.number_of_edges())

print("\nOutgoing neighbours of alice:", list(graph.successors("alice")))
print("\nIncoming neighbours of alice:", list(graph.predecessors("alice")))
print("Incoming neighbours of diana:", list(graph.predecessors("diana")))
print("\nOutgoing neighbours of bob:", list(graph.successors("bob")))

print("\nPer-user degree counts:")
for user in graph.nodes:
    print(
        f"{user:8s} "
        f"in={graph.in_degree(user)} "
        f"out={graph.out_degree(user)}"
    )

print("\nAdjacency list:")
for user, neighbours in graph.adjacency():
    print(f"{user} -> {list(neighbours)}")

# NetworkX supports metadata on nodes and edges.
graph.nodes["alice"]["activity_level"] = "high"
graph.edges["alice", "bob"]["interaction_count"] = 12
print("\nAlice metadata:", graph.nodes["alice"])
print("Alice -> Bob edge metadata:", graph.edges["alice", "bob"])

# Reachability: can information travel from alice to erin along directed edges?
print("\nIs there a directed path alice -> erin?", __import__("networkx").has_path(graph, "alice", "erin"))
print("Users reachable from alice:", __import__("networkx").descendants(graph, "alice"))

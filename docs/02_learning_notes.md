# Learning Notes: Building Graphs with Python and NetworkX

**Project:** InfoDiff — Information Diffusion Prediction Engine  
**Milestone:** 1 — Graph Fundamentals  
**Topic covered:** Constructing and inspecting graphs with NetworkX

## What NetworkX gives us

NetworkX is a Python library for creating graph objects and querying their structure. We will use it to represent users and the directed relationships through which information may travel.

Our convention is:

> An edge `source -> target` means information can potentially travel from `source` to `target`.

This is a modelling convention for InfoDiff. When we load a real dataset, we must inspect its schema and convert its relationship direction to this convention. For example, a record saying "B follows A" may need to become `A -> B` for an information-flow graph.

## The main NetworkX operations

```python
import networkx as nx

G = nx.DiGraph()                         # create a directed graph
G.add_nodes_from(["alice", "bob"])     # add users
G.add_edge("alice", "bob")             # add one directed edge
G.add_edges_from([("bob", "carol")])   # add several edges
```

Important distinction: `DiGraph` stores directed edges. Adding `("alice", "bob")` does not add `("bob", "alice")`.

### Inspecting the graph

```python
G.number_of_nodes()
G.number_of_edges()
G.has_edge("alice", "bob")
```

For a directed graph, use the direction-specific neighbour methods:

```python
list(G.successors("alice"))    # users alice points to (outgoing)
list(G.predecessors("bob"))    # users with edges pointing into bob (incoming)
```

`G.neighbors(user)` on a `DiGraph` also returns successors/outgoing neighbours. Prefer `successors` and `predecessors` in project code because their meaning is explicit.

### Degree queries

```python
G.in_degree("bob")
G.out_degree("alice")
```

For `DiGraph`, `G.degree(user)` is the sum of in-degree and out-degree. In diffusion work, keep in-degree and out-degree separate because they answer different questions.

### Adjacency-list view

```python
for user, neighbours in G.adjacency():
    print(user, list(neighbours))
```

This iterates over each node and its outgoing neighbours. It is a convenient way to inspect a directed graph without printing a dense adjacency matrix.

## Node and edge metadata

NetworkX lets us attach attributes to nodes and edges:

```python
G.nodes["alice"]["activity_level"] = "high"
G.edges["alice", "bob"]["interaction_count"] = 12
```

Later, node attributes could hold user features and edge attributes could hold observed interaction information. Do not automatically interpret an interaction count as a diffusion probability; those are different quantities and need a deliberate modelling step.

## A subtle but important behaviour

`DiGraph.add_edge("alice", "unknown")` automatically creates the missing node `"unknown"`. This is convenient for general graph work, but it can hide misspelled IDs when building a dataset. Our helper in `src/graphs/network.py` validates that both endpoints were declared in the user list before adding each edge. It also keeps isolated users, because they may be valid users with no observed connections.

## Reachability

```python
nx.has_path(G, "alice", "erin")
nx.descendants(G, "alice")
```

These answer whether a directed route exists from one user to another, and which nodes are reachable from a source. Reachability is not the same as a prediction that information will actually spread; it only describes possible paths in the graph.

## Practical example

Run:

```bash
python -m examples.01_networkx_basics
```

The example creates five users and six directed relationships, prints incoming/outgoing neighbours and degree counts, attaches metadata, and checks reachability.

## Exercises

1. Add a sixth user called `frank` with no edges. Confirm that the graph contains six nodes and that Frank's in-degree and out-degree are both zero.
2. Add the edge `("erin", "alice")`. What changes in Alice's in-degree? Does the graph become cyclic?
3. Print the outgoing neighbours of `bob` and the incoming neighbours of `diana`.
4. Add an edge whose target is misspelled, then run the helper. Confirm that it raises a `ValueError` instead of silently creating a node.

## Key takeaway

For InfoDiff, the central NetworkX workflow is: create a `DiGraph`, add the known users, add directed information-flow edges, attach optional metadata, and query neighbours/degrees/reachability. We have not implemented a diffusion model yet; this milestone only builds the graph representation those models will consume.

## NetworkX: Synthetic Network Generation

### Concepts learned
- Generating random directed graphs.
- Understanding n, p, directed and seed parameters.
- Inspecting nodes, edges and graph density.
- Calculating in-degree and out-degree.
- Finding isolated nodes.
- Computing in-degree and out-degree centrality.

### Functions explored
- nx.erdos_renyi_graph()
- G.number_of_nodes()
- G.number_of_edges()
- nx.density()
- G.in_degree()
- G.out_degree()
- nx.isolates()
- nx.in_degree_centrality()
- nx.out_degree_centrality()

### Application to InfoDiff
Synthetic networks allow us to test graph construction,
network analysis and diffusion algorithms before using
real-world social network datasets.
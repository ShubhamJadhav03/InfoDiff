# InfoDiff — NetworkX synthetic network generation

**Milestone:** 1 — Graph foundations  
**Topic:** Generating and inspecting synthetic network structures

This note documents the NetworkX operations now available in `src/graphs/synthetic.py`.
The intent is to give InfoDiff reusable graph-building utilities, not to build a separate
teaching exercise or make synthetic data part of the final evaluation dataset.

## 1. Erdos-Renyi random directed graph

```python
from src.graphs.synthetic import generate_erdos_renyi_digraph

G = generate_erdos_renyi_digraph(n=100, p=0.03, seed=42)
```

- `n` is the number of nodes/users.
- `p` is the independent probability of including each possible directed edge.
- `directed=True` is used internally, so `u -> v` and `v -> u` are separate possible edges.
- `seed` makes the generated graph reproducible.

This is useful for checking graph processing and diffusion code on simple random networks.
Changing `p` changes expected connectivity: a larger `p` generally produces more edges.

## 2. Barabasi-Albert preferential-attachment topology

```python
from src.graphs.synthetic import generate_barabasi_albert_topology

T = generate_barabasi_albert_topology(n=100, m=2, seed=42)
```

NetworkX returns an **undirected** `Graph` from this generator. Each new node attaches to
`m` existing nodes, with higher-degree existing nodes more likely to receive new links.
This tends to create a small number of high-degree hubs alongside many lower-degree nodes.

`m` controls how many existing nodes each new node attaches to. It must satisfy
`1 <= m < n`.

## 3. Converting an undirected topology to information flow

InfoDiff's convention is `source -> target` means information can potentially travel from
source to target. An undirected Barabasi-Albert edge has no such direction by itself.

```python
from src.graphs.synthetic import to_bidirectional_flow_graph

G = to_bidirectional_flow_graph(T)
```

This helper deliberately turns each undirected edge `{u, v}` into both `u -> v` and
`v -> u`. That is a **bidirectional-flow assumption**, not a fact supplied by the model.
For a real social dataset, edge direction must instead be derived from the dataset's
meaning (for example, follower/followee direction or observed interaction direction).
Do not blindly make real-world edges reciprocal.

## 4. Structural inspection helpers

```python
from src.graphs.synthetic import directed_graph_diagnostics, top_out_degree_nodes

print(directed_graph_diagnostics(G))
print(top_out_degree_nodes(G, k=5))
```

Diagnostics include:

- node count;
- directed edge count;
- graph density;
- number of isolated nodes.

`top_out_degree_nodes` returns `(node, out_degree)` pairs, highest first. This identifies
users with many outgoing links in the graph. It does **not** prove that those users will
spread information or that a cascade will be large.

NetworkX also provides `nx.in_degree_centrality(G)` and
`nx.out_degree_centrality(G)` for normalised directed degree measures. These can later be
used as candidate graph features, provided they are computed using only information
available at the prediction cutoff.

## 5. Run and test

From the repository root:

```bash
python -m examples.02_synthetic_networks
python -m pytest -q
```

The example generates a directed Erdos-Renyi graph and a Barabasi-Albert topology that is
converted using the explicit bidirectional policy. The tests verify graph types, seeded
reproducibility, input validation, conversion behaviour, isolated-node preservation, and
inspection helpers.

## 6. How this fits the InfoDiff workflow

Synthetic networks are for **development and controlled tests**: they let us validate
network construction, graph analysis, simulator behaviour, and edge cases without relying
on a third-party dataset.

They are not a replacement for real historical cascade data during final model training
and evaluation. Final predictive experiments will require a dataset whose schema and
recorded events genuinely support the target task, with chronological splits to prevent
future information leaking into predictions.

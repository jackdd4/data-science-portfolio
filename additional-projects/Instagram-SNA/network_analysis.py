"""Undirected account co-occurrence in manually collected posts."""

import re
from itertools import combinations

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd

HANDLE = re.compile(r"@([a-zA-Z0-9_.]+)")
COLORS = {"rso": "green", "photographer": "blue", "other": "crimson"}


def build_graph(posts: pd.DataFrame, roles: dict[str, str]) -> nx.Graph:
    graph = nx.Graph()
    for author, tags in (
        posts[["User ID", "Content tags"]].fillna("").itertuples(index=False, name=None)
    ):
        accounts = dict.fromkeys(
            name.lower().rstrip(".") for name in HANDLE.findall(f"{author} {tags}")
        )
        graph.add_edges_from(combinations(accounts, 2))
    nx.set_node_attributes(graph, {node: roles.get(node, "other") for node in graph}, "role")
    return graph


def account_metrics(graph: nx.Graph) -> pd.DataFrame:
    """The E-I index ranges from -1 (same role) to +1 (other roles)."""
    roles = nx.get_node_attributes(graph, "role")
    mixing = {}
    for node, neighbors in graph.adjacency():
        external = sum(roles[neighbor] != roles[node] for neighbor in neighbors)
        mixing[node] = (2 * external - len(neighbors)) / len(neighbors) if neighbors else 0
    return pd.DataFrame(
        {
            "role": roles,
            "degree": nx.degree_centrality(graph),
            "betweenness": nx.betweenness_centrality(graph),
            "closeness": nx.closeness_centrality(graph),
            "ei_idx": mixing,
        }
    )


def draw_graph(graph: nx.Graph, metrics: pd.DataFrame) -> None:
    nx.draw(
        graph,
        pos=nx.kamada_kawai_layout(graph),
        node_size=[metrics.at[node, "degree"] * 500 for node in graph],
        node_color=[COLORS[metrics.at[node, "role"]] for node in graph],
        with_labels=False,
    )
    plt.show()

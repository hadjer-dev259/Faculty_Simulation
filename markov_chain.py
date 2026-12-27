"""Markov chain of student movements (30-minute step).
States: C=classroom/session, L=library, B=break/cafeteria,
F=free-access lab, O=outside. P is an assumed default matrix (rows sum to 1);
it is NOT estimated from real observations yet."""
from math import gcd
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
from params import P, PI0, STATES

P = np.array(P, float)



def estimate_matrix(days):
    """Estimate transition probabilities from observed student paths."""

    if not days:
        raise ValueError("No observed paths provided")

    N = np.zeros((len(STATES), len(STATES)))
    state_index = {state: i for i, state in enumerate(STATES)}

    for day_number, path in enumerate(days, start=1):

        if not path:
            raise ValueError(f"Path {day_number} is empty")

        for state in path:
            if state not in state_index:
                raise ValueError(f"Unknown state: {state}")

        for a, b in zip(path, path[1:]):
            N[state_index[a], state_index[b]] += 1

    missing = [
        STATES[i] for i in range(len(STATES))
        if N[i].sum() == 0
    ]

    if missing:
        raise ValueError(
            f"No observed transitions from states: {missing}"
        )

    return N / N.sum(axis=1, keepdims=True)



def graph(P=P):
    G = nx.DiGraph()
    for i, a in enumerate(STATES):
        for j, b in enumerate(STATES):
            if P[i, j] > 0:
                G.add_edge(a, b, p=P[i, j])
    return G


def is_irreducible(P=P):
    return nx.is_strongly_connected(graph(P))


def period(P=P):
    """gcd of the possible return lengths n to the first state (irreducible chain)."""
    A = (P > 0).astype(int)
    R, d = A.copy(), 0
    for n in range(1, 2 * len(P) ** 2 + 1):
        if R[0, 0]:
            d = gcd(d, n)
        R = ((R @ A) > 0).astype(int)
    return d


def transient(t_max=8, pi0=PI0, P=P):
    out = [np.array(pi0, float)]
    for _ in range(t_max):
        out.append(out[-1] @ P)
    return np.array(out)


def stationary(P=P):
    """Solves pi (P - I) = 0 with sum(pi) = 1."""
    n = len(P)
    A = np.vstack([P.T - np.eye(n), np.ones(n)])
    b = np.r_[np.zeros(n), 1]
    return np.linalg.lstsq(A, b, rcond=None)[0]


def draw_graph(path="transition_graph.png", P=P):
    G = graph(P)
    pos = nx.circular_layout(G)
    fig, ax = plt.subplots(figsize=(9, 9))
    nx.draw_networkx_nodes(G, pos, node_size=1400, node_color="#cfe3ff", ax=ax)
    nx.draw_networkx_labels(G, pos, font_size=14, ax=ax)
    style = "arc3,rad=0.15"
    nx.draw_networkx_edges(G, pos, edgelist=[e for e in G.edges if e[0] != e[1]],
                           node_size=1400, connectionstyle=style, arrowsize=15, ax=ax)
    for a, b, d in G.edges(data=True):
        u, v = pos[a], pos[b]
        if a == b:   # self-loop labelled outside the node
            x, y = u * 1.22
            ax.text(x, y, f"↻ {d['p']:.2f}", ha="center", color="darkred")
        else:        # label placed on the curved arc
            w = v - u
            x, y = u + 0.35 * w + 0.065 * np.array([w[1], -w[0]])
            ax.text(x, y, f"{d['p']:.2f}", fontsize=8, ha="center",
                    bbox=dict(fc="white", ec="none", pad=0.5))
    ax.set_xlim(-1.4, 1.4); ax.set_ylim(-1.4, 1.4); ax.axis("off")
    fig.savefig(path, dpi=150, bbox_inches="tight")
    return fig


if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)
    print("Irreducible:", is_irreducible(), "| period:", period())
    for t, v in enumerate(transient()):
        print("t =", t, v)
    pi = stationary()
    print("Stationary:", dict(zip(STATES, pi.round(4))))
    print("Out of 900 students:", dict(zip(STATES, (900 * pi).round(1))))
    draw_graph()

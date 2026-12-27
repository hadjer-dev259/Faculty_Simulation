"""Allocation of ONE lab: Petri net, reachability, invariants, SPN -> CTMC.
Places hold tokens: Comp = free computers, Used = computers in free access,
Tech = teacher/lab available for a session, Session = session in progress.
Transitions: t1 session start (needs all N computers + Tech), t2 session end,
t3 free-access entry, t4 free-access exit. Booking variant adds Open/Requested."""
import networkx as nx
import numpy as np
from scipy.linalg import null_space
import params as p


def build(N, reservation=False):
    """t1 session start, t2 end, t3 free-access entry, t4 exit (+ t0 booking in the variant)."""
    places = ["Comp", "Used", "Tech", "Session"]
    T = {"t1_start": ({"Comp": N, "Tech": 1}, {"Session": 1}),
         "t2_end": ({"Session": 1}, {"Comp": N, "Tech": 1}),
         "t3_enter": ({"Comp": 1}, {"Used": 1}),
         "t4_leave": ({"Used": 1}, {"Comp": 1})}
    m0 = [N, 0, 1, 0]
    if reservation:
        places += ["Open", "Requested"]
        m0 += [1, 0]
        T = {"t0_request": ({"Open": 1}, {"Requested": 1}), **T}
        T["t1_start"][0]["Requested"] = 1
        T["t2_end"][1]["Open"] = 1
        T["t3_enter"][0]["Open"] = 1     # read arc
        T["t3_enter"][1]["Open"] = 1
    names = list(T)
    Pre = np.array([[T[t][0].get(x, 0) for t in names] for x in places])
    Post = np.array([[T[t][1].get(x, 0) for t in names] for x in places])
    return places, names, Pre, Post, tuple(m0)


def reachability(net):
    places, names, Pre, Post, m0 = net
    G, todo = nx.MultiDiGraph(), [m0]
    G.add_node(m0)
    while todo:
        m = todo.pop(0)
        for j, t in enumerate(names):
            if np.all(np.array(m) >= Pre[:, j]):
                m2 = tuple(int(x) for x in np.array(m) - Pre[:, j] + Post[:, j])
                if m2 not in G:
                    G.add_node(m2)
                    todo.append(m2)
                G.add_edge(m, m2, t=t)
    return G


def properties(net):
    G = reachability(net)
    names = net[1]
    # live: from every marking, each transition can still fire later
    live = all(
        {d["t"] for _, _, d in G.subgraph(nx.descendants(G, m) | {m}).edges(data=True)}
        == set(names) for m in G)
    return dict(markings=len(G), bound=max(max(m) for m in G),
                deadlocks=[m for m in G if G.out_degree(m) == 0],
                live=live, reversible=nx.is_strongly_connected(G))


def p_invariants_basis(net):
    """Numerical basis of ker(C^T)."""
    C = net[3] - net[2]
    return null_space(C.T)


def session_fraction(N, reservation=False, request_delay=p.SESSION_REQUEST_DELAY):
    net = build(N, reservation)
    places = net[0]
    G = reachability(net)
    states = list(G)
    idx = {m: i for i, m in enumerate(states)}
    Q = np.zeros((len(states), len(states)))
    for m, m2, d in G.edges(data=True):
        t = d["t"]
        rate = {"t0_request": 1 / request_delay,
                # in the variant, the start is almost immediate once the lab is empty
                "t1_start": 1.0 if reservation else 1 / request_delay,
                "t2_end": 1 / p.SESSION_MEAN,
                "t3_enter": p.LAB_LAMBDA / p.N_LABS,
                "t4_leave": m[places.index("Used")] * p.LAB_MU}[t]
        Q[idx[m], idx[m2]] += rate
    np.fill_diagonal(Q, -Q.sum(axis=1))
    A = np.vstack([Q.T, np.ones(len(states))])
    pi = np.linalg.lstsq(A, np.r_[np.zeros(len(states)), 1], rcond=None)[0]
    return float(sum(pi[idx[m]] for m in states if m[places.index("Session")]))


def draw_reachability(reservation=False, path=None):
    """Reachability graph for N = 2 computers."""
    import matplotlib.pyplot as plt
    net = build(2, reservation)
    G = reachability(net)
    if reservation:
        pos = {(2,0,1,0,1,0): (0, 2), (1,1,1,0,1,0): (1, 2), (0,2,1,0,1,0): (2, 2),
               (2,0,1,0,0,1): (0, 1), (1,1,1,0,0,1): (1, 1), (0,2,1,0,0,1): (2, 1),
               (0,0,0,1,0,0): (-1, 1.5)}
    else:
        pos = {(2,0,1,0): (0, 0), (1,1,1,0): (1, 0), (0,2,1,0): (2, 0), (0,0,0,1): (-1, 0)}
    fig, ax = plt.subplots(figsize=(11, 5.5 if reservation else 3))
    for a, b, d in G.edges(data=True):
        u, v = np.array(pos[a], float), np.array(pos[b], float)
        ax.annotate("", xy=v, xytext=u, arrowprops=dict(
            arrowstyle="->", connectionstyle="arc3,rad=0.22", shrinkA=34, shrinkB=34))
        w = v - u
        x, y = (u + v) / 2 + 0.11 * np.array([w[1], -w[0]])
        ax.text(x, y, d["t"], fontsize=9, ha="center", va="center",
                bbox=dict(fc="white", ec="none", pad=1))
    for i, m in enumerate(G):
        ax.text(*pos[m], f"M{i}\n{m}", ha="center", va="center", fontsize=9, zorder=5,
                bbox=dict(boxstyle="round,pad=0.5", fc="#cfe3ff", ec="black"))
    ax.set_xlim(-1.4, 2.4)
    ax.set_ylim((0.6, 2.4) if reservation else (-0.4, 0.4))
    ax.axis("off")
    ax.set_title(("With booking: " if reservation else "Base model: ")
                 + "marking = (" + ", ".join(net[0]) + ")", fontsize=10)
    name = path or f"reachability_{'booking' if reservation else 'base'}.png"
    fig.savefig(name, dpi=150, bbox_inches="tight")
    return fig


if __name__ == "__main__":
    for res in (False, True):
        net = build(2, res)
        places, names, Pre, Post, m0 = net
        print(f"\n=== N=2, booking={res} ===\nPlaces {places}\nTransitions {names}\nM0 {m0}")
        print("Pre\n", Pre, "\nPost\n", Post, "\nC\n", Post - Pre)
        for m, m2, d in reachability(net).edges(data=True):
            print(f"  {m} --{d['t']}--> {m2}")
        print(properties(net))
        draw_reachability(res)
        print("N=30 :", properties(build(30, res)))
        print(f"Fraction of time in session (N=30) : {session_fraction(30, res):.4%}")

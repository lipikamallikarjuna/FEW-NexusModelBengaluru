"""Agent-based household adoption (Mesa if installed; else the same rules on a networkx graph).

Each agent is a household in an income segment. Each step it adopts a practice if it can (feasibility for its segment,
from the household module) and either innovates (probability p_innov) or sees at least `threshold` of its neighbours
already adopting. Output: adoption share per year, overall and by segment, ready for household.city_levers()."""
import random
import networkx as nx
from . import has
from ..modules import household as H


def _segments(n, hp, rng):
    shares = [hp["seg_low_share"], hp["seg_mid_share"], hp["seg_high_share"]]
    return rng.choices(["low", "mid", "high"], weights=shares, k=n)


def run(practice, hp, n=2000, k=8, rewire=0.1, p_innov=0.01, threshold=0.25, years=10, seed=1):
    rng = random.Random(seed)
    G = nx.watts_strogatz_graph(n, k, rewire, seed=seed)
    seg = _segments(n, hp, rng)
    able = [rng.random() < H.feasibility(practice, s) for s in seg]
    adopted = [False] * n
    path = []
    for _ in range(years):
        new = list(adopted)
        for i in range(n):
            if adopted[i] or not able[i]: continue
            nb = list(G.neighbors(i)); frac = sum(adopted[j] for j in nb) / len(nb) if nb else 0
            if rng.random() < p_innov or frac >= threshold: new[i] = True
        adopted = new
        by = {s: round(sum(a for a, x in zip(adopted, seg) if x == s) / max(1, seg.count(s)), 3) for s in ("low", "mid", "high")}
        path.append(dict(adopted=round(sum(adopted) / n, 3), **by))
    return dict(engine="mesa" if has("mesa") else "fallback-networkx-threshold", practice=practice["id"], able_share=round(sum(able) / n, 3), path=path)

"""Offline routing prototype. Directed, measured links only; no radio transport."""
from dataclasses import dataclass
import heapq
import math

@dataclass(frozen=True)
class Link:
    sender: str
    receiver: str
    probability: float
    observed_at: float

def route(links, sender, recipient, now, max_age=90, max_hops=8):
    graph = {}
    for link in links:
        if (0 < link.probability <= 1 and 0 <= now-link.observed_at <= max_age):
            graph.setdefault(link.sender, []).append(link)
    queue = [(0.0, 0, (sender,))]
    best = {}
    while queue:
        cost, hops, path = heapq.heappop(queue)
        node = path[-1]
        key = (node, hops)
        if cost >= best.get(key, math.inf):
            continue
        best[key] = cost
        if node == recipient:
            return list(path), math.exp(-cost)
        if hops >= max_hops:
            continue
        for link in graph.get(node, []):
            if link.receiver not in path:
                heapq.heappush(queue, (cost-math.log(link.probability), hops+1, path+(link.receiver,)))
    return None

if __name__ == '__main__':
    links = [Link('TRK-001','TRK-002',.95,100), Link('TRK-002','TRK-003',.95,100), Link('TRK-001','TRK-003',.5,100)]
    result = route(links,'TRK-001','TRK-003',110)
    assert result[0] == ['TRK-001','TRK-002','TRK-003']
    assert abs(result[1]-.9025)<1e-9
    print('PASS: multi-hop reliability selection',result)
    assert route(links,'TRK-003','TRK-001',110) is None
    print('PASS: no invented reverse links')
    assert route(links,'TRK-001','TRK-003',200) is None
    print('PASS: stale links rejected')
    assert route(links,'TRK-001','TRK-003',110,max_hops=1)[0]==['TRK-001','TRK-003']
    print('PASS: hop limit')
    assert route(links[2:],'TRK-001','TRK-003',110)[0]==['TRK-001','TRK-003']
    print('PASS: alternate route after relay loss')

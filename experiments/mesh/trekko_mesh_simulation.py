"""Deterministic desktop mesh simulation; not a radio protocol."""
import heapq
import math
from collections import defaultdict
from dataclasses import dataclass

@dataclass(frozen=True)
class Packet:
    id: str
    sender: int
    recipient: int
    emergency: bool = False

class Mesh:
    def __init__(self):
        self.links = defaultdict(dict)
        self.offline = set()
        self.queue = []
        self.delivered = set()
        self.sequence = 0
        self.acks = set()

    def route(self, start, end, max_hops=8):
        if start in self.offline or end in self.offline:
            return None
        heap = [(0., 0, start, (start,))]
        best = {}
        while heap:
            cost, hops, node, path = heapq.heappop(heap)
            if (node,hops) in best and best[node,hops] <= cost:
                continue
            best[node,hops] = cost
            if node == end:
                return path, math.exp(-cost)
            if hops >= max_hops:
                continue
            for peer,p in self.links[node].items():
                if peer not in self.offline and peer not in path and 0 < p <= 1:
                    heapq.heappush(heap,(cost-math.log(p),hops+1,peer,path+(peer,)))
        return None

    def submit(self, packet):
        self.sequence += 1
        heapq.heappush(self.queue,(not packet.emergency,self.sequence,packet))

    def flush(self):
        pending=[]
        events=[]
        while self.queue:
            item=heapq.heappop(self.queue)
            packet=item[2]
            if packet.id in self.delivered:
                events.append((packet.id,'duplicate ignored'))
                continue
            route=self.route(packet.sender,packet.recipient)
            if route is None:
                pending.append(item)
                events.append((packet.id,'queued'))
                continue
            self.delivered.add(packet.id)
            # Idealized delivery: reachable paths succeed in this simulation.
            if self.route(packet.recipient,packet.sender):
                self.acks.add(packet.id)
            events.append((packet.id,'acknowledged' if packet.id in self.acks else 'delivered without ack'))
        for item in pending:
            heapq.heappush(self.queue,item)
        return events

def main():
    m=Mesh()
    for i in range(1,51):
        for j in range(i+1,min(51,i+9)):
            m.links[i][j]=m.links[j][i]=.95-.025*(j-i-1)
    route=m.route(1,50)
    assert route and len(route[0])-1<=8
    print('PASS: 50-node multi-hop route',route)
    m.offline.add(route[0][1]); assert m.route(1,50)
    print('PASS: alternate route after relay loss')
    m.submit(Packet('normal',1,50));m.submit(Packet('sos',1,50,True))
    assert m.flush()[0][0]=='sos' and 'sos' in m.acks
    print('PASS: SOS priority and simulated acknowledgement')
    m.submit(Packet('normal',1,50));assert m.flush()==[('normal','duplicate ignored')]
    print('PASS: duplicate suppression')
    m.offline.add(50);m.submit(Packet('later',1,50));assert m.flush()==[('later','queued')]
    m.offline.remove(50);assert m.flush()==[('later','acknowledged')]
    print('PASS: queued delivery after reconnection')
    m.links[51][52]=.9;m.submit(Packet('oneway',51,52));assert m.flush()==[('oneway','delivered without ack')]
    print('PASS: no invented reverse acknowledgement (separate two-node fixture)')

if __name__=='__main__':main()

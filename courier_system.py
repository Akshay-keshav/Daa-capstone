"""Smart courier delivery: sorting, packing, routing and performance testing."""
import heapq
import random
import time
import csv
from pathlib import Path
from statistics import median
from itertools import combinations

ROOT = Path(__file__).resolve().parent
PARCELS = [
    ('P1', 4, 8, 2, 'A'), ('P2', 3, 6, 1, 'B'),
    ('P3', 5, 10, 3, 'C'), ('P4', 2, 5, 1, 'D'),
    ('P5', 6, 12, 4, 'E'), ('P6', 1, 3, 2, 'F')
]

EDGES = [('Hub','A',4), ('Hub','B',6), ('A','B',2), ('A','C',5),
         ('B','D',4), ('C','D',3), ('C','E',6), ('D','E',2),
         ('D','F',5), ('E','F',4)]


def make_graph(nodes, edges):
    graph = {node: {} for node in nodes}
    for a, b, weight in edges:
        graph[a][b] = weight
        graph[b][a] = weight
    return graph


GRAPH = make_graph(['Hub','A','B','C','D','E','F'], EDGES)


def parcel_key(parcel):
    return parcel[3], -parcel[2]


def merge_sort(parcels):
    
    if len(parcels) <= 1:
        return parcels[:]
    mid = len(parcels) // 2
    left = merge_sort(parcels[:mid])
    right = merge_sort(parcels[mid:])
    result = []
    i = j = 0
    while i < len(left) and j < len(right):
        if parcel_key(left[i]) <= parcel_key(right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    return result + left[i:] + right[j:]


def knapsack(parcels, capacity):
    
    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]
    for i, parcel in enumerate(parcels, 1):
        weight, priority = parcel[1:3]
        for w in range(capacity + 1):
            dp[i][w] = dp[i-1][w]
            if weight <= w:
                dp[i][w] = max(dp[i][w], priority + dp[i-1][w-weight])
    selected = []
    w = capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i-1][w]:
            selected.append(parcels[i-1])
            w -= parcels[i-1][1]
    return selected[::-1], dp[n][capacity], dp


def dijkstra(graph, source):
    
    dist = {node: float('inf') for node in graph}
    parent = {source: None}
    dist[source] = 0
    queue = [(0, source)]
    while queue:
        d, node = heapq.heappop(queue)
        if d != dist[node]:
            continue
        for neighbor, weight in graph[node].items():
            new = d + weight
            if new < dist[neighbor]:
                dist[neighbor] = new
                parent[neighbor] = node
                heapq.heappush(queue, (new, neighbor))
    return dist, parent


def shortest_paths(graph, destinations):
    return {node: dijkstra(graph, node) for node in sorted(set(destinations) | {'Hub'})}


def nearest_neighbor(paths, destinations):

    remaining = set(destinations) - {'Hub'}
    route = ['Hub']
    total = 0
    while remaining:
        current = route[-1]
        next_stop = min(remaining, key=lambda x: (paths[current][0][x], x))
        total += paths[current][0][next_stop]
        route.append(next_stop)
        remaining.remove(next_stop)
    total += paths[route[-1]][0]['Hub']
    route.append('Hub')
    return route, total


def expand_route(paths, route):
    
    walk = [route[0]]
    for a, b in zip(route, route[1:]):
        segment = [b]
        while segment[-1] != a:
            segment.append(paths[a][1][segment[-1]])
        walk.extend(segment[-2::-1])
    return walk


def display(parcels):
    print(f"{'ID':<6}{'Weight':>8}{'Priority':>10}{'Deadline':>10}{'Destination':>14}")
    for pid, weight, priority, deadline, dest in parcels:
        print(f'{pid:<6}{weight:>8}{priority:>10}{deadline:>10}{dest:>14}')


def demo():
    print('PHASE 1 | Original parcels')
    display(PARCELS)
    print('\nPHASE 2 | Sorted parcels')
    ordered = merge_sort(PARCELS)
    display(ordered)
    selected, value, dp = knapsack(ordered, 10)
    print('\nDP table (columns = capacity 0 through 10)')
    print('Item ' + ' '.join(f'{w:>3}' for w in range(11)))
    for i, row in enumerate(dp):
        label = '-' if i == 0 else ordered[i-1][0]
        print(f'{label:<5}' + ' '.join(f'{v:>3}' for v in row))
    print('\nSelected parcels:')
    display(selected)
    print('Vehicle capacity: 10 kg')
    print('Total weight:', sum(p[1] for p in selected), 'kg')
    print('Maximum priority:', value)
    print('\nPHASE 3 | Dijkstra shortest distances from Hub')
    destinations = {p[4] for p in selected}
    paths = shortest_paths(GRAPH, destinations)
    for node, distance in paths['Hub'][0].items():
        print(f'{node}: {distance} km')
    route, total = nearest_neighbor(paths, destinations)
    walk = expand_route(paths, route)
    print('Delivery stops:', ' -> '.join(route))
    print('Actual road walk:', ' -> '.join(walk))
    print('Total route distance:', total, 'km')
    assert value == 22 and total == 30
    assert sum(GRAPH[a][b] for a,b in zip(walk,walk[1:])) == total
    print('Sample correctness checks: PASS')


def generate_case(n, rng):
    nodes = ['Hub'] + [f'C{i}' for i in range(1, max(5, n//5))]
    edges = [(nodes[i], nodes[(i+1)%len(nodes)], rng.randint(1,15)) for i in range(len(nodes))]
    for _ in range(2*len(nodes)):
        a,b = rng.sample(nodes,2)
        edges.append((a,b,rng.randint(1,15)))
    parcels = [(f'P{i+1}',rng.randint(1,10),rng.randint(1,20),rng.randint(1,7),rng.choice(nodes[1:])) for i in range(n)]
    return parcels, make_graph(nodes,edges), 2*n


def measure(function, *args):
    
    times = []
    for _ in range(3):
        start = time.perf_counter()
        result = function(*args)
        times.append((time.perf_counter()-start)*1000)
    return result, median(times)


def benchmark():
    rng = random.Random(42)
    rows = []
    print('PHASE 4 | Performance testing (median of 3 runs, ms)')
    print('Parcels Nodes Capacity     Sort       DP  Dijkstra      TSP  Check')
    for n in [10,50,100,200,500]:
        parcels, graph, cap = generate_case(n,rng)
        ordered, sort_ms = measure(merge_sort, parcels)
        (selected, value, dp), dp_ms = measure(knapsack, ordered, cap)
        destinations = {p[4] for p in selected}
        paths, dij_ms = measure(shortest_paths, graph, destinations)
        (route,total), tsp_ms = measure(nearest_neighbor, paths, destinations)
        walk = expand_route(paths,route)
        assert ordered == sorted(parcels,key=parcel_key)
        assert sum(p[1] for p in selected) <= cap
        assert sum(p[2] for p in selected) == value
        assert set(route[1:-1]) == destinations and route[0] == route[-1] == 'Hub'
        assert sum(graph[a][b] for a,b in zip(walk,walk[1:])) == total
        if n == 10:
            best = max(sum(p[2] for p in subset) for k in range(n+1) for subset in combinations(parcels,k) if sum(p[1] for p in subset)<=cap)
            assert best == value
        rows.append([n,len(graph),cap,sort_ms,dp_ms,dij_ms,tsp_ms,'PASS'])
        print(f'{n:7} {len(graph):5} {cap:8} {sort_ms:8.4f} {dp_ms:8.4f} {dij_ms:9.4f} {tsp_ms:8.4f}  PASS')
    with open(ROOT/'runtime_results.csv','w',newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Parcels','Vertices','Capacity','Merge Sort ms','Knapsack ms','Dijkstra ms','TSP ms','Check'])
        writer.writerows(rows)
    try:

        import matplotlib.pyplot as plt
        for index, label in [(3,'Merge Sort'),(4,'Knapsack'),(5,'Dijkstra (all selected sources)'),(6,'Nearest Neighbor')]:
            plt.plot([r[0] for r in rows],[r[index] for r in rows],marker='o',label=label)
        plt.yscale('log')
        plt.xlabel('Number of parcels')
        plt.ylabel('Median runtime (ms, log scale)')
        plt.title('Courier algorithm performance')
        plt.grid(True,alpha=.25)
        plt.legend()
        plt.tight_layout()
        plt.savefig(ROOT/'runtime_comparison.png',dpi=180)
        plt.close()
        print('Runtime chart saved: runtime_comparison.png')
    except ImportError:
        print('Install matplotlib to generate the runtime chart.')
    print('All correctness checks passed.')


def main():
    while True:
        print('\nSMART COURIER DELIVERY SYSTEM')
        print('1. Display parcels\n2. Sort parcels\n3. Generate delivery plan\n4. Performance testing\n5. Exit')
        choice = input('Enter choice: ')
        if choice == '1': display(PARCELS)
        elif choice == '2': display(merge_sort(PARCELS))
        elif choice == '3': demo()
        elif choice == '4': benchmark()
        elif choice == '5': break
        else: print('Invalid choice.')


if __name__ == '__main__':
    main()

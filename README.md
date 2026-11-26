# Smart Courier Delivery and Route Optimization

This project plans a courier delivery trip. It sorts parcels, selects a load that fits the vehicle and finds a delivery route.

## Algorithms

- Merge Sort: arrange parcels by deadline and priority.
- 0/1 Knapsack: select parcels with the highest total priority.
- Dijkstra: find shortest distances between locations.
- Nearest-neighbor TSP: plan a round trip.

## How to run

Open the project folder in VS Code and run:

```bash
python -m pip install -r requirements.txt
python courier_system.py
```

Choose option 3 to generate a delivery plan or option 4 to test performance. Choose 5 to exit.

## Sample result

- Selected parcels: P2, P4, P1 and P6
- Total weight: 10 kg
- Total priority: 22
- Delivery distance: 30 km

## Testing

The program tests 10, 50, 100, 200 and 500 parcels and saves median execution times from three runs in `runtime_results.csv` and `runtime_comparison.png`. Times vary by computer. The output images are rendered from actual captured program output; raw traces are included.

## Limitations

Roads are undirected with positive distances. Deadlines are used for sorting only. Nearest-neighbor is an approximation, so the route may not be globally optimal.

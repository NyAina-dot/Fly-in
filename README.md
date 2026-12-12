*This project has been created as part of the 42 curriculum by nyrajaon.*

# Fly-in

## Description

Fly-in is a Python simulation that routes a fleet of drones through a network of
connected zones. Its goal is to deliver every drone to the destination in as few
simulation turns as possible while respecting zone and connection capacities.

The map is an undirected graph. Zones can be normal, priority, restricted, or
blocked; entering a zone determines the movement cost. Drones can move
simultaneously, and the simulator checks each turn for capacity conflicts. A
Pygame window displays the map, zone capacities, and animated drone positions.

The project uses Python 3.10 or later and does not rely on a graph-processing
library.

## Instructions

### Requirements

- Python 3.10+
- [uv](https://docs.astral.sh/uv/)

### Install and run

Install the dependencies:

```bash
uv sync
```

Run the application with one of the maps in `maps/`:

```bash
uv run python -m src --map maps/easy/01_linear_path.txt
```

The `make` target is also available:

```bash
make run ARGS="--map maps/easy/01_linear_path.txt"
```

The terminal prints the complete turn-by-turn result and the final turn count.
The graphical window then replays the simulation.

### Controls

- `SPACE`: pause or resume the animation
- `R`: restart the visual simulation
- `Q`: quit the application
- Arrow keys: pan the map
- Close the window to exit

### Map format

The first instruction sets the number of drones. Declare the start and end
zones, any intermediate zones, then the connections between zones:

```text
nb_drones: 2
start_hub: start 0 0
hub: middle 1 0 [zone=normal color=blue max_drones=2]
end_hub: goal 2 0
connection: start-middle [max_link_capacity=2]
connection: middle-goal [max_link_capacity=2]
```

Zone metadata is optional. `zone` defaults to `normal`, `color` is used by the
graphical display, and `max_drones` defaults to 1 for intermediate zones.
Connection capacity defaults to 1. Start and end zones have no occupancy limit.
Lines beginning with `#` are comments. See [the map catalog](maps/README.md)
for the supplied challenges.

## Algorithm and implementation

### Pathfinding

The map is represented by `Zone` and `Connection` objects, with each zone
storing its adjacent connections. The pathfinder implements Dijkstra's
algorithm directly; it does not use a graph library.

The cost of entering a zone is:

- `normal`: 1
- `priority`: 0.5, so priority routes are preferred when they reduce total cost
- `restricted`: 2
- `blocked`: inaccessible

The pathfinder reconstructs all minimum-cost paths. Drones are distributed
round-robin across those paths. The current Dijkstra implementation scans the
unvisited zones to select the next one, giving a worst-case complexity of
`O(V^2 + E)` for `V` zones and `E` connections. Reconstructing all tied
minimum-cost paths can itself require exponential space when a map contains
many equally optimal routes.

### Turn scheduling

At each simulation turn, active transits advance and eligible drones propose
their next move. A move into a restricted zone occupies its connection for two
turns; other moves take one turn. The scheduler first filters proposals that
exceed connection capacity, then uses a recursive, branch-and-bound search to
choose the largest feasible subset of the remaining proposals. Feasibility
checks account for current occupants, arrivals, departures, in-transit
reservations, and zone capacities. Start and end zones are exempt from zone
capacity limits.

The search can be exponential in the number of simultaneous proposals in the
worst case. Its pruning rules reduce unnecessary branches, but the scheduler
optimizes the current turn's accepted moves rather than proving a globally
optimal schedule across the entire simulation.

### Output and visual representation

Each terminal line represents a simulation turn. A movement to a normal,
priority, or end zone is printed as `D<ID>-<destination>`. A movement toward a
restricted zone is printed as `D<ID>-<origin>-<destination>`. While a drone
remains in transit toward a restricted zone, its connection is printed again
on each turn. Drones that are neither moving nor in such transit are omitted.

The Pygame view shows the zone graph, zone names and capacities, and drones
moving along connections. Movement durations correspond to the simulation's
one-turn and two-turn transit costs. A short pause at zones makes arrivals
easier to follow.

For the example map above, the expected terminal output is:

```text
D1-middle D2-middle
D1-goal D2-goal

Simulation completed in 2 turns.
All drones arrived: True
```

## Resources

- Fly-in project subject (the attached specification) - requirements for the routing challenge.
- [Python documentation](https://docs.python.org/3/)
- [Pygame documentation](https://www.pygame.org/docs/)
- [Dijkstra's algorithm](https://cp-algorithms.com/graph/dijkstra.html)

AI tools were used during development to help investigate simulation and
animation synchronization, refine terminal output and HUD behavior, and improve
documentation and lint/type-check compliance. Their suggestions were checked
against the project code and runtime behavior; the project author is
responsible for reviewing and understanding the final implementation.

## Development checks

Run the standard lint and type checks:

```bash
make lint
```

Run the stricter checks:

```bash
make lint-strict
```
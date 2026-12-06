import sys

from .parsing import MapParser
from .pathfinding import Pathfinding
from .simulation import Simulation


def main() -> None:
    try:
        if len(sys.argv) != 2:
            raise ValueError(
                "Usage: uv run python -m src <map_path>"
            )

        map_path = sys.argv[1]

        parser = MapParser(map_path)
        map_data = parser.load_map_file()
        parser.parse_map(map_data)

        if parser.start_hub is None or parser.end_hub is None:
            raise ValueError("Start or end hub is missing")

        if parser.nb_drones is None:
            raise ValueError("Number of drones is missing")

        pathfinder = Pathfinding()
        simulation = Simulation(parser, pathfinder)

        simulation.initialize(
            parser.nb_drones,
            parser.start_hub,
            parser.end_hub
        )

        print(f"Map: {map_path}")
        print(f"Number of drones: {len(simulation.drones)}")
        print("\nStarting simulation...")

        simulation.run_simulation()

        print(
            f"\nSimulation completed in "
            f"{simulation.turn} turns."
        )

        print(
            f"All drones arrived: "
            f"{simulation.all_drones_arrived}"
        )

    except KeyboardInterrupt:
        print("\nSimulation interrupted.")
    except Exception as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()
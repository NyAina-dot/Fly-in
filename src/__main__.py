from .parsing import ArgumentsParser, MapParser
from .pathfinding import Pathfinding
from .simulation import Simulation
from .display import Display


def main() -> None:
    try:
        args = ArgumentsParser().parse_args()
        map_path = args.map
        if not map_path:
            print(
                "Error: Missing map file.\n"
                "Usage: make run ARGS=\"--map <map_path>\""
            )
            raise(SystemExit(1))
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

        visual_simulation = Simulation(parser, pathfinder)

        visual_simulation.initialize(
            parser.nb_drones,
            parser.start_hub,
            parser.end_hub
        )

        display = Display(
            parser.zones,
            parser.connections,
            visual_simulation.drones,
            visual_simulation
        )

        display.run()

    except KeyboardInterrupt:
        print("\nSimulation interrupted.")
    except Exception as error:
        print(f"Error: {error}")


if __name__ == "__main__":
    main()

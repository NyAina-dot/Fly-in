"""Command-line entry point for the Fly-in simulation."""

from contextlib import redirect_stdout
from io import StringIO
from .parsing import ArgumentsParser, MapParser
from .pathfinding import Pathfinding
from .simulation import Simulation
from .display import Display


def main() -> None:
    """Run the simulation and launch its graphical display."""
    try:
        args = ArgumentsParser().parse_args()
        map_path = args.map
        if not map_path:
            print(
                "Error: Missing map file.\n"
                "Usage: make run ARGS=\"--map <map_path>\""
            )
            raise SystemExit(1)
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

        turn_output = StringIO()
        with redirect_stdout(turn_output):
            simulation.run_simulation()
        print(turn_output.getvalue(), end="")

        if simulation.all_drones_arrived:
            print(
                f"\nSimulation completed in "
                f"{simulation.turn} turns."
            )
        else:
            print(f"\nSimulation stopped at turn {simulation.turn}.")

        print(
            f"All drones arrived: "
            f"{simulation.all_drones_arrived}"
        )

        simulation.initialize(
            parser.nb_drones,
            parser.start_hub,
            parser.end_hub
        )

        display = Display(
            parser.zones,
            parser.connections,
            simulation.drones,
            simulation
        )

        display.run()

    except KeyboardInterrupt:
        print("\nSimulation interrupted.")

    except FileNotFoundError as error:
        print(f"Map file not found: {error.filename}")

    except PermissionError as error:
        print(f"Permission denied: {error.filename}")

    except UnicodeDecodeError:
        print("Error: Map file contains invalid characters.")

    except ValueError as error:
        print(f"Invalid map configuration: {error}")

    except OSError as error:
        print(f"System error: {error}")

    except Exception as error:
        print(f"Unexpected error: {error}")


if __name__ == "__main__":
    main()

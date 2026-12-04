from .parsing import MapParser
from .pathfinding import Pathfinding
from .simulation import Simulation


if __name__ == "__main__":
    try:
        map_path = "maps/hard/01_maze_nightmare.txt"

        parser = MapParser(map_path)
        map_data = parser.load_map_file()
        parser.parse_map(map_data)

        if parser.start_hub is None or parser.end_hub is None:
            raise ValueError("Start or end hub is missing")

        pathfinder = Pathfinding()
        simulation = Simulation(parser, pathfinder)

        simulation.initialize(
            parser.nb_drones,
            parser.start_hub,
            parser.end_hub
        )

        for drone in simulation.drones:
            print(
                f"{drone.drone_id}: "
                f"{drone.current_zone.name}"
            )

    except Exception as e:
        print(f"Error: {e}")

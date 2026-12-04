from .models import Drone, Zone, Connection, MoveProposal
from .parsing import MapParser
from .pathfinding import Pathfinding


class Simulation:
    def __init__(
        self,
        parser: MapParser,
        pathfinder: Pathfinding
    ) -> None:
        self.zones: dict[str, Zone] = parser.zones
        self.connections: list[Connection] = parser.connections
        self.drones: list[Drone] = []
        self.pathfinder: Pathfinding = pathfinder
        self.turn: int = 0

    def create_drones(
        self,
        nb_drones: int,
        path: list[Zone]
    ) -> list[Drone]:

        for i in range(nb_drones):
            drone_id = f"drone_{i + 1}"
            drone = Drone(drone_id, path.copy())
            self.drones.append(drone)

        return self.drones

    @property
    def all_drones_arrived(self) -> bool:
        return all(drone.has_arrived for drone in self.drones)

    def initialize(
        self,
        nb_drones: int,
        start: Zone,
        end: Zone
    ) -> None:
        path = self.pathfinder.dijkstra(start, end, self.zones)

        if path is None:
            raise ValueError(
                "No path found between start and end zones"
            )

        self.create_drones(nb_drones, path)

    def get_next_zone(self, drone: Drone) -> Zone | None:
        if drone.has_arrived or drone.is_in_transit:
            return None

        return drone.path[drone.zone_index + 1]

    def create_move_proposal(
        self, drone: Drone
    ) -> MoveProposal | None:
        if drone.has_arrived or drone.is_in_transit:
            return None

        origin = drone.current_zone
        destination = self.get_next_zone(drone)

        if origin is None or destination is None:
            return None

        connection = origin.get_connection_to(destination)

        if connection is None:
            return None

        return MoveProposal(drone, origin, destination, connection)

    def count_drones_on_connection(
        self,
        connection: Connection
    ) -> int:
        return sum(
            1 for drone in self.drones
            if drone.current_connection == connection
        )

    def can_use_connection(
        self,
        connection: Connection,
        proposals: list[MoveProposal]
    ) -> bool:
        current_usage = self.count_drones_on_connection(connection)

        proposed_usage = sum(
            1 for proposal in proposals
            if proposal.connection == connection
        )

        return (
            current_usage + proposed_usage
            < connection.capacity
        )

    def move_drone(self, drone: Drone) -> bool:
        pass

    def simulate_turn(self) -> None:
        pass
